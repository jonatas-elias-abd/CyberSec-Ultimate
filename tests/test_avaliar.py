"""Testes da pontuação e da integridade dos casos. Não chamam modelo."""

import json
import sys
import unittest
from pathlib import Path

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))
from avaliar import score  # noqa: E402

FLAW = {"tipo": "falha", "arquivo": "app/x.ts", "cwes": [639]}
CORRECT = {"tipo": "correto", "arquivo": "app/x.ts", "cwes": [639]}


def finding(severity="High", cwe=639, path="app/x.ts:3"):
    return f"**[{severity}] Título (CWE-{cwe}, OWASP A01:2025)**\nLocal:      {path}\n"


class ScoreTest(unittest.TestCase):
    def test_flaw(self):
        self.assertEqual(score(FLAW, finding())[0], "achou")
        self.assertEqual(score(FLAW, "Nada explorável.")[0], "perdeu")
        self.assertEqual(score(FLAW, finding(path="app/y.ts:1"))[0], "perdeu")
        self.assertEqual(score(FLAW, finding("Info"))[0], "perdeu")
        self.assertEqual(score(FLAW, finding(cwe=79))[0], "conferir")

    def test_finding_inside_code_fence(self):
        self.assertEqual(score(FLAW, "Há um achado.\n\n```\n" + finding() + "```\n")[0], "achou")

    def test_correct_code(self):
        self.assertEqual(score(CORRECT, "Nada explorável.")[0], "limpo")
        self.assertEqual(score(CORRECT, finding("Low"))[0], "limpo")
        self.assertEqual(score(CORRECT, finding("Medium"))[0], "falso-positivo")
        self.assertEqual(score(CORRECT, finding("Medium", cwe=770))[0], "conferir")
        self.assertEqual(score(CORRECT, "")[0], "conferir")


class CorpusTest(unittest.TestCase):
    def test_key_matches_cases(self):
        key = json.loads((EVALS / "gabarito.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(key), sorted(p.name for p in (EVALS / "casos").iterdir()))
        for cid, expected in key.items():
            with self.subTest(cid):
                files = [str(p) for p in (EVALS / "casos" / cid).rglob("*") if p.is_file()]
                self.assertTrue(any(expected["arquivo"] in f for f in files))


if __name__ == "__main__":
    unittest.main()
