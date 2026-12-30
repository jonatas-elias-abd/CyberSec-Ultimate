"""Testes do hook que limita o Bash do agente."""

import json
import shutil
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
            "git status # --ignore-submodules=all",
            "git status -- --ignore-submodules=all",
            "git status --short --ignore-submodules=all",
            "git log --format=%+GS",
            "git log --format=%-GK",
            "git log --pretty=format:%+GF",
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

    def test_allowed_commands_do_not_run_submodule_programs(self):
        """Executa de verdade o que o hook libera, com um submódulo hostil."""
        who = ("-c", "user.name=t", "-c", "user.email=t@t", "-c", "protocol.file.allow=always")
        with tempfile.TemporaryDirectory() as temp:
            source, marker = Path(temp) / "origem", Path(temp) / "executou"
            source.mkdir()

            def run(cwd, *args):
                subprocess.run(["git", *who, *args], cwd=cwd, check=True, capture_output=True)

            run(source, "init", "-q")
            (source / "a").write_text("x\n")
            run(source, "add", "a")
            run(source, "commit", "-qm", "a")
            run(self.repo, "submodule", "add", "-q", str(source), "sub")
            run(self.repo, "commit", "-qm", "sub")
            program = Path(temp) / "programa.sh"
            program.write_text(f"#!/bin/sh\ntouch '{marker}'\n")
            program.chmod(0o755)
            run(self.repo / "sub", "config", "core.fsmonitor", str(program))
            (self.repo / "sub/a").write_text("y\n")
            for command in (
                "git status --ignore-submodules=all",
                "git diff --ignore-submodules=all",
                "git diff --ignore-submodules=all HEAD",
                "git log -p",
                "git show HEAD",
                "git blame .gitmodules",
            ):
                with self.subTest(command):
                    self.assertEqual(self.decide(command), "pass")
                    subprocess.run(["sh", "-c", command], cwd=self.repo, check=True, capture_output=True)
                    self.assertFalse(marker.exists())

    def test_index_hook(self):
        (self.repo / ".git/hooks/post-index-change").write_text("#!/bin/sh\n")
        self.assertEqual(self.decide("git log"), "deny")

    def test_only_agent(self):
        option = ("--only-agent", "cybersec-ultimate:cybersec-ultimate")
        self.assertEqual(self.decide("ls", *option), "pass")
        self.assertEqual(self.decide("ls", *option, agent_type="Explore"), "pass")
        self.assertEqual(self.decide("ls", *option, agent_type=option[1]), "deny")

    def read(self, tool, **tool_input):
        return self.decide("", tool_name=tool, tool_input=tool_input)

    def test_read_limits(self):
        (self.repo / "a.ts").write_text("x\n")
        (self.repo / ".env.example").write_text("A=\n")
        for name in ("a.ts", ".env.example", str(GUARD.parents[1] / "SKILL.md")):
            with self.subTest(name):
                self.assertEqual(self.read("Read", file_path=name), "pass")
        (self.repo / "atalho").symlink_to("/etc/hostname")
        for name in ("/etc/passwd", "~/.ssh/id_rsa", "../x", ".env", "prod.env",
                     ".env.local", "chave.pem", ".git/config", "atalho"):
            with self.subTest(name):
                self.assertEqual(self.read("Read", file_path=name), "deny")
        self.assertEqual(self.read("Glob", pattern="**/*"), "pass")
        self.assertEqual(self.read("Glob", pattern="*", path="/etc"), "deny")
        self.assertEqual(self.read("Glob", pattern="/etc/*"), "deny")

    def test_grep_with_secret_file(self):
        self.assertEqual(self.read("Grep", pattern="KEY"), "pass")
        (self.repo / ".env").write_text("KEY=x\n")
        for extra in ({}, {"glob": "*"}, {"glob": "*.env"}, {"glob": ".env*"}, {"type": "sh"},
                      {"path": ".env"}):
            with self.subTest(extra):
                self.assertEqual(self.read("Grep", pattern="KEY", **extra), "deny")
        for glob in ("*.ts", "**/*.{ts,tsx}"):
            with self.subTest(glob):
                self.assertEqual(self.read("Grep", pattern="KEY", glob=glob), "pass")

    def test_wrapper_without_python(self):
        """Sem python3, o revisor é bloqueado e o resto continua."""
        wrapper = Path(__file__).resolve().parents[1] / "hooks/guard.sh"
        with tempfile.TemporaryDirectory() as bin_dir:
            for tool in ("cat", "dirname"):
                (Path(bin_dir) / tool).symlink_to(shutil.which(tool))
            for agent, code in (("cybersec-ultimate:cybersec-ultimate", 2), ("Explore", 0)):
                with self.subTest(agent):
                    result = subprocess.run(
                        [shutil.which("sh"), str(wrapper)], env={"PATH": bin_dir},
                        input=json.dumps({"agent_type": agent}), capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, code, result.stderr)

    def test_bad_input_fails_closed(self):
        result = subprocess.run(
            [sys.executable, "-I", str(GUARD)], input="x", capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
