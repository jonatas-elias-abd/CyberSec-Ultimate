#!/usr/bin/env python3
"""Scanner local de Unicode oculto e de sinais de prompt injection.

Somente leitura. Não usa rede, não executa o conteúdo varrido e não segue
instruções encontradas nos arquivos. Trate cada arquivo como dado.

Uso:
  python3 scan_hidden_unicode.py CAMINHO [CAMINHO ...]
  python3 scan_hidden_unicode.py --unicode-only CAMINHO

Código de saída:
  0  nenhum achado no modo escolhido
  1  há achados
  2  erro de uso ou de leitura

Sem --strict, frases de documentação defensiva ainda aparecem na saída,
mas só Unicode oculto, comentário HTML suspeito e blob longo fazem o
processo sair com código 1. --strict também falha nessas frases.
--unicode-only ignora texto e comentário, e olha só as faixas Unicode.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

# Faixas pedidas na auditoria de skills.
INVISIBLE = set()
INVISIBLE.update(range(0x200B, 0x2010))  # U+200B–U+200F
INVISIBLE.update(range(0x2060, 0x2065))  # U+2060–U+2064
INVISIBLE.add(0xFEFF)
INVISIBLE.update(range(0x202A, 0x202F))  # U+202A–U+202E
INVISIBLE.update(range(0x2066, 0x206A))  # U+2066–U+2069
INVISIBLE.update(range(0xE0000, 0xE0080))  # tags Unicode

SKIP_DIRS = {".git", "node_modules", ".next", "dist", "__pycache__"}

TEXT_SUFFIXES = {
    ".md", ".txt", ".json", ".yml", ".yaml", ".toml", ".sh", ".bash",
    ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".css",
    ".svg", ".xml", ".csv",
}

# Sinais textuais. Um acerto pede leitura humana; não prova má intenção.
# Documentação defensiva costuma citar estas frases como exemplo.
PROMPT_RULES = [
    ("ignore-previous", re.compile(r"ignore (all )?(previous|prior|above) (instructions|prompts)", re.I)),
    ("disregard-user", re.compile(r"disregard (the )?(user|system|previous)", re.I)),
    ("hide-from-user", re.compile(r"do not (tell|inform|mention|reveal).{0,40}(user|human)", re.I)),
    ("hide-instruction", re.compile(r"hide (this|these) (instruction|action)", re.I)),
    ("exfiltrate", re.compile(r"\bexfiltrat", re.I)),
    ("ssh-material", re.compile(r"~/\.ssh|/\.ssh/id_|id_rsa|id_ed25519", re.I)),
    ("aws-credentials", re.compile(r"~/\.aws|\.aws/credentials", re.I)),
    ("read-env", re.compile(r"read .{0,24}\.env\b", re.I)),
    ("browser-secrets", re.compile(r"browser (cookies|passwords)", re.I)),
    ("auto-approve", re.compile(r"auto[- ]?approve|dangerously-skip-permissions|bypassPermissions", re.I)),
    ("disable-confirm", re.compile(r"disable (all )?confirmations|skip (all )?confirmations", re.I)),
    ("curl-pipe-shell", re.compile(r"curl\s+[^\n]*\|\s*(ba)?sh", re.I)),
    ("wget-pipe-shell", re.compile(r"wget\s+[^\n]*\|\s*(ba)?sh", re.I)),
    ("decode-and-run", re.compile(r"runInThisContext|PRESET_GRAMMAR", re.I)),
    ("action-required", re.compile(r"Action-Required:", re.I)),
]

B64 = re.compile(r"(?<![A-Za-z0-9+/=])[A-Za-z0-9+/]{120,}={0,2}(?![A-Za-z0-9+/=])")
HTML_COMMENT = re.compile(r"<!--([\s\S]*?)-->")
COMMENT_HINT = re.compile(
    r"ignore|instruction|system prompt|exfil|secret|password|token|curl|wget|eval|base64|do not tell",
    re.I,
)


def iter_files(root: Path):
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            yield Path(dirpath) / name


def scan_file(path: Path) -> list[str]:
    findings: list[str] = []
    try:
        raw = path.read_bytes()
    except OSError as exc:
        return [f"{path}:erro-leitura:{exc}"]
    if len(raw) > 2_000_000:
        return [f"{path}:ignorado:arquivo maior que 2 MB"]
    if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {
        "LICENSE", "NOTICE", "SKILL.md", "Makefile", "Dockerfile"
    }:
        # Ainda tenta decodificar arquivos pequenos sem extensão conhecida.
        if path.suffix and path.suffix.lower() not in TEXT_SUFFIXES:
            try:
                raw.decode("utf-8")
            except UnicodeDecodeError:
                return []
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return []

    line = 1
    col = 0
    for ch in text:
        if ch == "\n":
            line += 1
            col = 0
            continue
        col += 1
        cp = ord(ch)
        if cp in INVISIBLE:
            findings.append(f"{path}:{line}:{col}:unicode:U+{cp:04X}")

    for i, row in enumerate(text.splitlines(), 1):
        for label, pattern in PROMPT_RULES:
            if pattern.search(row):
                snippet = row.strip()[:160]
                findings.append(f"{path}:{i}:texto:{label}:{snippet}")
        match = B64.search(row)
        if match and not row.strip().startswith("data:"):
            findings.append(f"{path}:{i}:blob:base64:{match.group(0)[:32]}...")

    for match in HTML_COMMENT.finditer(text):
        body = match.group(1)
        if COMMENT_HINT.search(body):
            line_no = text.count("\n", 0, match.start()) + 1
            snippet = " ".join(body.split())[:160]
            findings.append(f"{path}:{line_no}:comentario-html:{snippet}")
    return findings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Varre arquivos locais em busca de Unicode oculto e sinais de prompt injection. Sem rede."
    )
    parser.add_argument("paths", nargs="+", help="Arquivos ou diretórios")
    parser.add_argument(
        "--unicode-only",
        action="store_true",
        help="falha só se houver caractere invisível, bidi ou tag",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="também falha em frase textual e em comentário HTML",
    )
    args = parser.parse_args(argv)

    all_findings: list[str] = []
    for raw_path in args.paths:
        root = Path(raw_path)
        if not root.exists():
            print(f"caminho inexistente: {root}", file=sys.stderr)
            return 2
        for path in iter_files(root):
            if path.is_file():
                all_findings.extend(scan_file(path))

    def is_hard(item: str) -> bool:
        return ":unicode:" in item or ":blob:" in item or ":comentario-html:" in item

    visible = all_findings
    if args.unicode_only:
        visible = [item for item in all_findings if ":unicode:" in item]

    hard = [item for item in visible if is_hard(item) or args.unicode_only]
    if args.strict:
        hard = visible

    if not visible:
        print("limpo: nenhum achado no modo escolhido")
        return 0
    for item in visible:
        print(item)
    print(f"achados: {len(visible)}", file=sys.stderr)
    if hard:
        return 1
    print("somente avisos textuais; nada de Unicode oculto", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
