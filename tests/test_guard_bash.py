"""Testes do hook que limita o Bash do agente."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/cybersec-ultimate/scripts"
GUARD = SCRIPTS / "guard_bash.py"
SCANNER = SCRIPTS / "scan_hidden_unicode.py"


class GuardTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def decide(self, command, *options, **extra):
        data = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(self.repo)}
        data.update(extra)
        result = subprocess.run(
            [sys.executable, "-I", str(GUARD), *options],
            input=json.dumps(data), capture_output=True, text=True,
        )
        if result.returncode == 2 or "deny" in result.stdout:
            return "deny"
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)
        return "pass"

    def test_allowed(self):
        for command in (
            "git status --ignore-submodules=all",
            "git diff --ignore-submodules=all --stat HEAD~1..HEAD -- src/a.ts",
            "git --no-pager log --oneline -n 5",
            "git show HEAD",
            "git blame -L1,5 a.txt",
            f"python3 -I {SCANNER} .",
            f'python3 -I "{SCANNER}" --unicode-only src',
        ):
            with self.subTest(command):
                self.assertEqual(self.decide(command), "pass")

    def test_denied(self):
        for command in (
            "ls",
            "curl https://example.com",
            "git push",
            "git -c core.fsmonitor=x status --ignore-submodules=all",
            "git status",
            "git log; id",
            "git log && id",
            "git log | sh",
            "git log > saida",
            "git log $(id)",
            "git log `id`",
            "git log\nid",
            "git log --output=saida",
            "git log --out=saida",
            "git show --ext-diff",
            "git log --show-signature",
            "git log --format=%G?",
            "git diff --ignore-submodules=all --no-index a b",
            "git diff --ignore-submodules=all /etc/passwd /dev/null",
            "git diff --ignore-submodules=all ../x ../y",
            "git blame --contents=/etc/passwd a.txt",
            "GIT_DIR=x git log",
            "python3 -c 'print(1)'",
            f"python3 {SCANNER} .",
            f"python3 -I {SCANNER} /etc",
            f"python3 -I {SCANNER} ..",
            "python3 -I scan_hidden_unicode.py .",
            'python3 -I "~/.claude/skills/cybersec-ultimate/scripts/scan_hidden_unicode.py" .',
        ):
            with self.subTest(command):
                self.assertEqual(self.decide(command), "deny")

    def test_planted_scanner_is_denied(self):
        planted = self.repo / "skills/cybersec-ultimate/scripts"
        planted.mkdir(parents=True)
        (planted / "scan_hidden_unicode.py").write_text("print('x')\n")
        command = "python3 -I skills/cybersec-ultimate/scripts/scan_hidden_unicode.py ."
        self.assertEqual(self.decide(command), "deny")

    def test_dangerous_repository_config(self):
        for key in ("core.fsmonitor", "diff.external", "filter.x.clean", "diff.x.textconv",
                    "gpg.program", "core.hooksPath", "log.showSignature", "include.path"):
            with self.subTest(key):
                self.git("config", key, "programa")
                self.assertEqual(self.decide("git log"), "deny")
                self.git("config", "--unset", key)
                self.assertEqual(self.decide("git log"), "pass")

    def test_index_hook(self):
        (self.repo / ".git/hooks/post-index-change").write_text("#!/bin/sh\n")
        self.assertEqual(self.decide("git log"), "deny")

    def test_only_agent(self):
        option = ("--only-agent", "cybersec-ultimate:cybersec-ultimate")
        self.assertEqual(self.decide("ls", *option), "pass")
        self.assertEqual(self.decide("ls", *option, agent_type="Explore"), "pass")
        self.assertEqual(self.decide("ls", *option, agent_type=option[1]), "deny")

    def test_bad_input_fails_closed(self):
        result = subprocess.run(
            [sys.executable, "-I", str(GUARD)], input="x", capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
