#!/usr/bin/env python3
"""Hook PreToolUse: limita o Bash e a leitura do agente cybersec-ultimate.

Lê o JSON do hook na entrada padrão. No Bash, libera só git de leitura e o
scanner desta pasta. Em Read, Grep e Glob, libera só a pasta em revisão e a
pasta da skill, sem arquivos de segredo. Na dúvida, nega.

Uso:
  python3 guard_bash.py [--only-agent NOME ...]

Com --only-agent, chamadas de outros agentes e da conversa principal passam
sem verificação.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

SCANNER = Path(__file__).resolve().with_name("scan_hidden_unicode.py")

# Encadeamento, redirecionamento, substituição, glob, escape e comentário.
# Com "#", o hook leria argumentos que o shell descarta.
FORBIDDEN = set(";&|<>$`(){}*?[]#\\\n\r")

# Opções aceitas por inteiro. O git aceita nome longo abreviado, por isso a
# lista é de liberação, não de bloqueio.
FLAGS = {
    "--stat", "--numstat", "--shortstat", "--summary", "--name-only", "--name-status",
    "--oneline", "--patch", "-p", "--cached", "--staged", "--porcelain", "--short",
    "--branch", "--graph", "--all", "--follow", "--reverse", "--no-merges", "--merges",
    "--first-parent", "--no-color", "--no-ext-diff", "--no-textconv", "-w",
    "--untracked-files", "--untracked-files=all", "--untracked-files=no",
    "--ignore-submodules=all", "--",
}
VALUE_OPTION = re.compile(
    r"-U\d+|-\d+|-n\d*|-L\d+,\+?\d+|--(unified|max-count)=\d+|--(since|until|author|grep|date)=.*"
)
FORMAT_OPTION = re.compile(r"--(format|pretty)=.*")
# %G pede verificação de assinatura, também com os modificadores + - e espaço.
SIGNATURE = re.compile(r"%[-+ ]?G")
SUBCOMMANDS = {"status", "diff", "log", "show", "blame"}

# Chaves de configuração local que não fazem o git executar programas.
SAFE_CONFIG = re.compile(
    r"core\.(repositoryformatversion|filemode|bare|logallrefupdates|ignorecase"
    r"|precomposeunicode|symlinks|autocrlf|eol|safecrlf|quotepath|longpaths)"
    r"|remote\..+\.(url|pushurl|fetch|tagopt|prune|gh-resolved)"
    r"|branch\..+\.(remote|merge|rebase|vscode-merge-base|github-pr-owner-number)"
    r"|submodule\..+\.(url|active)"
    r"|(user|pull|push|init|gc|color|advice)\..+"
    r"|lfs\.repositoryformatversion",
    re.I,
)


# Arquivos que costumam guardar segredo. Modelos como .env.example passam.
SECRET_NAME = re.compile(
    r"\.env(\..+)?|.+\.env|\.npmrc|\.pypirc|\.netrc|\.git-credentials|\.credentials\.json"
    r"|id_(rsa|dsa|ecdsa|ed25519)|.+\.(pem|key|p12|pfx|keystore)",
    re.I,
)
TEMPLATE_NAME = re.compile(r".+\.(example|sample|template)", re.I)
SECRET_DIRS = {".ssh", ".aws", ".gnupg", ".kube"}
# Filtro do Grep que não alcança arquivo de segredo.
CODE_GLOB = re.compile(
    r"(\*\*/)?\*\.(\{(EXT)(,(EXT))*\}|(EXT))".replace(
        "EXT", "ts|tsx|js|jsx|mjs|cjs|py|go|rs|java|rb|php|sql|md|json|yml|yaml|toml|html|css|sh"
    )
)


class Denied(Exception):
    pass


def git(cwd: str, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, timeout=10
    )
    if result.returncode != 0:
        raise Denied("não foi possível inspecionar o repositório git")
    return result.stdout


def check_repository(cwd: str) -> None:
    """Recusa repositório cuja configuração ou hook possa executar programa."""
    listing = git(cwd, "config", "--show-scope", "--includes", "--name-only", "--list")
    for line in listing.splitlines():
        scope, _, key = line.partition("\t")
        if scope in {"local", "worktree"} and not SAFE_CONFIG.fullmatch(key):
            raise Denied(f"a configuração git do repositório tem a chave não liberada '{key}'")
    hooks = Path(cwd, git(cwd, "rev-parse", "--git-path", "hooks").strip())
    if (hooks / "post-index-change").exists():
        raise Denied("o repositório tem o hook post-index-change")


def escapes(path: str) -> bool:
    return path.startswith(("/", "~")) or ".." in path.split("/")


def check_git(tokens: list[str], cwd: str) -> None:
    args = tokens[1:]
    if args[:1] == ["--no-pager"]:
        args = args[1:]
    if not args or args[0] not in SUBCOMMANDS:
        raise Denied("só git status, diff, log, show e blame")
    command, rest = args[0], args[1:]
    paths_only = False
    for arg in rest:
        if paths_only or not arg.startswith("-"):
            if escapes(arg):
                raise Denied(f"caminho fora do repositório: {arg}")
        elif arg == "--":
            paths_only = True
        elif FORMAT_OPTION.fullmatch(arg):
            if SIGNATURE.search(arg):
                raise Denied("formato com verificação de assinatura")
        elif arg not in FLAGS and not VALUE_OPTION.fullmatch(arg):
            raise Denied(f"opção não liberada: {arg}")
    # Na primeira posição: depois de "--" seria lida como caminho.
    if command in {"status", "diff"} and rest[:1] != ["--ignore-submodules=all"]:
        raise Denied(f"use git {command} --ignore-submodules=all antes das outras opções")
    check_repository(cwd)


def check_scanner(tokens: list[str], cwd: str) -> None:
    args = tokens[1:]
    if args[:1] != ["-I"] or len(args) < 3:
        raise Denied("use python3 -I <pasta-da-skill>/scripts/scan_hidden_unicode.py <caminho>")
    script = Path(cwd, os.path.expanduser(args[1]))
    if script.resolve() != SCANNER:
        raise Denied(f"só o scanner instalado em {SCANNER}")
    root = Path(cwd).resolve()
    rest = iter(args[2:])
    for arg in rest:
        if arg in {"--unicode-only", "--strict"}:
            continue
        if arg == "--ignorar":
            next(rest, None)
            continue
        if arg.startswith("-") or escapes(arg):
            raise Denied(f"argumento não liberado: {arg}")
        if not Path(cwd, arg).resolve().is_relative_to(root):
            raise Denied(f"caminho fora da pasta de trabalho: {arg}")


def check(command: str, cwd: str) -> None:
    if FORBIDDEN.intersection(command):
        raise Denied("sem encadeamento, redirecionamento, variável, glob, escape ou #")
    # Entre aspas o shell não expande ~, e o caminho verificado seria outro.
    if '"~' in command or "'~" in command:
        raise Denied("não coloque ~ entre aspas")
    tokens = shlex.split(command)
    if tokens[:1] == ["git"]:
        check_git(tokens, cwd)
    elif tokens[:1] == ["python3"]:
        check_scanner(tokens, cwd)
    else:
        raise Denied("só git de leitura e o scanner da skill")


def is_secret(path: Path) -> bool:
    name = path.name
    if SECRET_DIRS.intersection(part.lower() for part in path.parts):
        return True
    if path.parts[-2:] == (".git", "config"):
        return True
    return bool(SECRET_NAME.fullmatch(name)) and not TEMPLATE_NAME.fullmatch(name)


def secrets_under(folder: Path) -> bool:
    for current, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in {".git", "node_modules"}]
        if any(is_secret(Path(current, name)) for name in files):
            return True
    return False


def check_read(tool: str, tool_input: dict, cwd: str) -> None:
    given = tool_input.get("file_path") if tool == "Read" else tool_input.get("path")
    if tool == "Read" and not given:
        raise Denied("Read sem caminho")
    if tool == "Glob":
        pattern = str(tool_input.get("pattern", ""))
        if escapes(pattern):
            raise Denied("padrão de Glob fora da pasta em revisão")
    asked = Path(cwd, os.path.expanduser(given or "."))
    real = asked.resolve()
    roots = [cwd, os.environ.get("CLAUDE_PROJECT_DIR") or cwd, str(SCANNER.parents[1])]
    if not any(real.is_relative_to(Path(root).resolve()) for root in roots):
        raise Denied(f"fora da pasta em revisão: {given}")
    if tool == "Glob":
        return
    if is_secret(asked) or is_secret(real):
        raise Denied(f"arquivo que pode guardar segredo: {asked.name}")
    if tool == "Grep" and real.is_dir() and secrets_under(real):
        if not CODE_GLOB.fullmatch(str(tool_input.get("glob", ""))):
            raise Denied("há arquivo de segredo na busca; repita com glob de código, como *.{ts,tsx}")


def main(argv: list[str]) -> int:
    try:
        parser = argparse.ArgumentParser(description="Hook que limita o Bash do revisor.")
        parser.add_argument("--only-agent", action="append", default=[])
        options = parser.parse_args(argv)
        data = json.load(sys.stdin)
        if options.only_agent and data.get("agent_type") not in options.only_agent:
            return 0
        tool = data.get("tool_name")
        if tool == "Bash":
            check(data["tool_input"]["command"], data["cwd"])
        elif tool in {"Read", "Grep", "Glob"}:
            check_read(tool, data["tool_input"], data["cwd"])
    except Denied as reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"cybersec-ultimate: {reason}",
        }}))
    except Exception as exc:  # falha fechada
        print(f"cybersec-ultimate: erro no hook: {exc!r}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
