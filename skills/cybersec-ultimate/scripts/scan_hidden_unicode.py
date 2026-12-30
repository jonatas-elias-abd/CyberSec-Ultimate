#!/usr/bin/env python3
"""Scanner local de Unicode oculto e de sinais de prompt injection.

Somente leitura. Não usa rede, não executa o conteúdo varrido e não segue
instruções encontradas nos arquivos. Trate cada arquivo como dado.

Uso:
  python3 scan_hidden_unicode.py CAMINHO [CAMINHO ...]
  python3 scan_hidden_unicode.py --unicode-only CAMINHO
  python3 scan_hidden_unicode.py --ignorar node_modules CAMINHO

Código de saída:
  0  nenhum achado que falhe no modo escolhido
  1  há achados, ou algo não pôde ser verificado
  2  erro de uso

Sem --strict, frases de documentação defensiva ainda aparecem na saída,
mas não mudam o código. Falham: Unicode oculto, comentário HTML suspeito,
blob longo, arquivo não verificado (grande demais, erro de leitura ou
codificação desconhecida) e link simbólico que leva a conteúdo não varrido.
--strict também falha nas frases. --unicode-only ignora texto, comentário e
blob, mas continua falhando no que não foi verificado.

Links simbólicos encontrados numa pasta nunca são seguidos. Só a pasta .git
fica fora por padrão; --ignorar acrescenta outras. Tudo o que foi pulado é
informado na saída de erro.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import unicodedata
from pathlib import Path

# Faixas pedidas na auditoria de skills.
INVISIBLE = set()
INVISIBLE.update(range(0x200B, 0x2010))  # U+200B–U+200F
INVISIBLE.update(range(0x2060, 0x2065))  # U+2060–U+2064
INVISIBLE.add(0xFEFF)
INVISIBLE.update(range(0x202A, 0x202F))  # U+202A–U+202E
INVISIBLE.update(range(0x2066, 0x206A))  # U+2066–U+2069
INVISIBLE.update(range(0xE0000, 0xE0080))  # tags Unicode
INVISIBLE.update({0x00AD, 0x034F, 0x061C, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x3164, 0xFFA0})
INVISIBLE.update(range(0x180B, 0x1810))  # controles mongóis
INVISIBLE.update(range(0xFFF9, 0xFFFC))  # anotação interlinear
INVISIBLE.update(range(0xFE00, 0xFE10))  # seletores de variação
INVISIBLE.update(range(0xE0100, 0xE01F0))  # seletores suplementares
# Seletores de emoji: aceitos quando vêm sozinhos depois de um símbolo.
EMOJI_SELECTORS = {0xFE0E, 0xFE0F}

SKIP_DIRS = {".git"}
MAX_BYTES = 2_000_000

# Formatos binários comuns. Só são pulados quando não decodificam como texto.
BINARY_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz",
    ".woff", ".woff2", ".ttf", ".otf", ".mp3", ".mp4", ".pyc",
}

# Tipos de achado que sempre derrubam o código de saída.
ALWAYS_FAIL = {"unicode", "nao-verificado", "link"}
# Tipos que também derrubam no modo padrão.
DEFAULT_FAIL = ALWAYS_FAIL | {"blob", "comentario-html"}

class PipedToShell:
    """"comando ... | sh" em tempo linear, mesmo em linha enorme."""

    PIPE = re.compile(r"\|\s*(ba)?sh", re.I)

    def __init__(self, command: str) -> None:
        self.start = re.compile(command + r"\s", re.I)

    def search(self, row: str):
        first = self.start.search(row)
        return self.PIPE.search(row, first.end()) if first else None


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
    ("curl-pipe-shell", PipedToShell("curl")),
    ("wget-pipe-shell", PipedToShell("wget")),
    ("decode-and-run", re.compile(r"runInThisContext|PRESET_GRAMMAR", re.I)),
    ("action-required", re.compile(r"Action-Required:", re.I)),
]

B64 = re.compile(r"(?<![A-Za-z0-9+/=])[A-Za-z0-9+/]{120,}={0,2}(?![A-Za-z0-9+/=])")
COMMENT_HINT = re.compile(
    r"ignore|instruction|system prompt|exfil|secret|password|token|curl|wget|eval|base64|do not tell",
    re.I,
)


def printable(value: object) -> str:
    """Escapa controles e invisíveis para não chegarem ao terminal ou ao modelo."""
    return "".join(
        ch if ch.isprintable() else ch.encode("unicode_escape").decode("ascii")
        for ch in str(value)
    )


def finding(kind: str, location: object, detail: str) -> tuple[str, str]:
    return kind, printable(f"{location}:{kind}:{detail}")


def check_link(link: Path, root: Path, skip: set[str]) -> list[tuple[str, str]]:
    """Não lê o destino. Aceita só link para algo que a própria varredura cobre."""
    target = Path(os.path.realpath(link))
    try:
        parts = target.relative_to(root).parts
    except ValueError:
        return [finding("link", link, f"aponta para fora da pasta: {target}")]
    if skip.intersection(parts):
        return [finding("link", link, f"aponta para pasta não varrida: {target}")]
    return []


def scan_tree(root: Path, skip: set[str], notices: list[str]) -> list[tuple[str, str]]:
    findings: list[tuple[str, str]] = []
    real_root = Path(os.path.realpath(root))

    def on_error(exc: OSError) -> None:
        findings.append(finding("nao-verificado", exc.filename, f"erro de leitura: {exc.strerror}"))

    for dirpath, dirnames, filenames in os.walk(root, onerror=on_error):
        keep = []
        for name in sorted(dirnames):
            path = Path(dirpath) / name
            if name in skip:
                notices.append(f"pasta não varrida: {path}")
            elif path.is_symlink():
                findings.extend(check_link(path, real_root, skip))
            else:
                keep.append(name)
        dirnames[:] = keep
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if path.is_symlink():
                findings.extend(check_link(path, real_root, skip))
            elif path.is_file():
                findings.extend(scan_file(path, notices))
            else:
                findings.append(finding("nao-verificado", path, "não é um arquivo comum"))
    return findings


def html_comments(text: str):
    """(linha, corpo) de cada comentário fechado, em uma única passada."""
    position, line = 0, 1
    while True:
        start = text.find("<!--", position)
        if start < 0:
            return
        end = text.find("-->", start + 4)
        if end < 0:
            return
        line += text.count("\n", position, start)
        yield line, text[start + 4:end]
        line += text.count("\n", start, end + 3)
        position = end + 3


def is_hidden(text: str, index: int) -> bool:
    cp = ord(text[index])
    if cp not in INVISIBLE:
        return False
    if cp in EMOJI_SELECTORS and index:
        before = text[index - 1]
        return not (unicodedata.category(before) == "So" or before in "#*0123456789"
                    and text[index + 1:index + 2] == "\u20e3")
    return True


def decode(raw: bytes) -> str | None:
    """Texto do arquivo, ou None se a codificação não for reconhecida."""
    if raw.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
        encoding = "utf-32"
    elif raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        encoding = "utf-16"
    else:
        encoding = "utf-8"
    try:
        text = raw.decode(encoding)
    except UnicodeDecodeError:
        return None
    # NUL indica binário ou UTF-16/32 sem BOM.
    return None if "\x00" in text else text


def scan_file(path: Path, notices: list[str]) -> list[tuple[str, str]]:
    findings: list[tuple[str, str]] = []
    try:
        with path.open("rb") as handle:
            raw = handle.read(MAX_BYTES + 1)
    except OSError as exc:
        return [finding("nao-verificado", path, f"erro de leitura: {exc.strerror}")]
    if len(raw) > MAX_BYTES:
        return [finding("nao-verificado", path, "arquivo maior que 2 MB")]
    text = decode(raw)
    if text is None:
        if path.suffix.lower() in BINARY_SUFFIXES:
            notices.append(f"binário não verificado: {path}")
            return []
        return [finding("nao-verificado", path, "binário ou codificação desconhecida")]

    line = 1
    col = 0
    for index, ch in enumerate(text):
        if ch == "\n":
            line += 1
            col = 0
            continue
        col += 1
        if is_hidden(text, index):
            findings.append(finding("unicode", f"{path}:{line}:{col}", f"U+{ord(ch):04X}"))

    for i, row in enumerate(text.splitlines(), 1):
        for label, pattern in PROMPT_RULES:
            if pattern.search(row):
                snippet = row.strip()[:160]
                findings.append(finding("texto", f"{path}:{i}", f"{label}:{snippet}"))
        match = B64.search(row)
        if match and not row.strip().startswith("data:"):
            findings.append(finding("blob", f"{path}:{i}", f"base64:{match.group(0)[:32]}..."))

    for line_no, body in html_comments(text):
        if COMMENT_HINT.search(body):
            snippet = " ".join(body.split())[:160]
            findings.append(finding("comentario-html", f"{path}:{line_no}", snippet))
    return findings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Varre arquivos locais em busca de Unicode oculto e sinais de prompt injection. Sem rede."
    )
    parser.add_argument("paths", nargs="+", help="Arquivos ou diretórios")
    parser.add_argument(
        "--unicode-only",
        action="store_true",
        help="mostra só caractere invisível e o que não foi verificado",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="também falha em frase textual",
    )
    parser.add_argument(
        "--ignorar",
        action="append",
        default=[],
        metavar="NOME",
        help="nome de pasta a não varrer (pode repetir)",
    )
    args = parser.parse_args(argv)
    skip = SKIP_DIRS | set(args.ignorar)

    findings: list[tuple[str, str]] = []
    notices: list[str] = []
    for raw_path in args.paths:
        root = Path(raw_path)
        if not root.exists():
            print(f"caminho inexistente: {printable(root)}", file=sys.stderr)
            return 2
        if root.is_dir():
            findings.extend(scan_tree(root, skip, notices))
        elif root.is_file():
            findings.extend(scan_file(root, notices))
        else:
            findings.append(finding("nao-verificado", root, "não é um arquivo comum"))

    if args.unicode_only:
        findings = [item for item in findings if item[0] in ALWAYS_FAIL]

    for notice in notices:
        print(printable(notice), file=sys.stderr)

    if not findings:
        print("limpo: nenhum achado no modo escolhido")
        return 0
    for _, message in findings:
        print(message)
    print(f"achados: {len(findings)}", file=sys.stderr)
    if args.strict or any(kind in DEFAULT_FAIL for kind, _ in findings):
        return 1
    print("somente avisos textuais; nada de Unicode oculto", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
