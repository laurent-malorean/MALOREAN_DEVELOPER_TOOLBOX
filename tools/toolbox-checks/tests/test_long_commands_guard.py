"""Tests de la garde des commandes longues. Lancer : python3 -m unittest discover tools/toolbox-checks/tests"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parent.parent / "long_commands_guard.py"
LONG = ["./scripts/ci.sh --full", "npm run test:mutation"]
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def git(cwd, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
         "-c", "core.hooksPath=/dev/null", *args],
        cwd=cwd, capture_output=True, text=True, check=True, env=ENV,
    )


class GuardTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve() / "projet"
        (self.root / "scripts").mkdir(parents=True)
        (self.root / "ui").mkdir()
        (self.root / "scripts/ci.sh").write_text("#!/bin/sh\n", encoding="utf-8")
        self.configure({"long_commands": LONG})
        git(self.root, "init", "-q")
        git(self.root, "checkout", "-q", "-b", "main")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "v1")
        self.feature = self.root / "workingtree/export"
        self.fix = self.root / "workingtree/total"
        git(self.root, "worktree", "add", "-q", str(self.feature), "-b", "change/export")
        git(self.root, "worktree", "add", "-q", str(self.fix), "-b", "fix/total")

    def tearDown(self):
        self._tmp.cleanup()

    def configure(self, data):
        (self.root / "toolbox-checks.json").write_text(json.dumps(data), encoding="utf-8")

    def run_guard(self, text):
        return subprocess.run([sys.executable, str(GUARD)], input=text, capture_output=True, text=True, env=ENV)

    def answer(self, command, cwd=None):
        result = self.run_guard(json.dumps({"tool_input": {"command": command}, "cwd": str(cwd or self.root)}))
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["hookSpecificOutput"] if result.stdout else None

    def assertRefused(self, command, cwd=None):
        answer = self.answer(command, cwd)
        self.assertIsNotNone(answer, command)
        self.assertEqual(answer["permissionDecision"], "deny")
        self.assertEqual(answer["hookEventName"], "PreToolUse")

    def assertAllowed(self, command, cwd=None):
        self.assertIsNone(self.answer(command, cwd), command)

    def test_long_commands_are_refused_where_fixes_are_made(self):
        for folder in (self.root, self.fix):
            for command in LONG:
                self.assertRefused(command, folder)

    def test_long_commands_are_allowed_on_a_feature_branch(self):
        for command in LONG:
            self.assertAllowed(command, self.feature)

    def test_the_reason_names_the_branch_and_the_command(self):
        reason = self.answer(LONG[0], self.fix)["permissionDecisionReason"]
        self.assertIn("fix/total", reason)
        self.assertIn(LONG[0], reason)

    def test_every_way_of_launching_is_seen(self):
        for command in (
            "scripts/ci.sh --copy --full > ci.log 2>&1; echo $?",
            f"{self.root}/scripts/ci.sh --full",
            "FAST=1 bash scripts/ci.sh --full",
            "git status\n(./scripts/ci.sh --full) &",
            "true || ./scripts/ci.sh --full",
            "if true; then ./scripts/ci.sh --full; fi",
            "echo l'essai\n./scripts/ci.sh --full",
        ):
            self.assertRefused(command)

    def test_quoting_or_running_a_shorter_command_is_allowed(self):
        for command in (
            "./scripts/ci.sh",
            "./scripts/ci.sh; grep -- --full README.md",
            "grep -n -- --full scripts/ci.sh",
            "pgrep -f './scripts/ci.sh --full'",
            'git commit -m "docs: ./scripts/ci.sh --full"',
            "npm run test",
        ):
            self.assertAllowed(command)

    def test_the_folder_of_the_command_decides(self):
        self.assertAllowed("cd workingtree/export && ./scripts/ci.sh --full")
        self.assertAllowed("workingtree/export/scripts/ci.sh --full")
        self.assertRefused("cd .. && ./scripts/ci.sh --full", self.root / "ui")
        self.assertRefused(f"cd {self.root}; ./scripts/ci.sh --full", self.feature)

    def test_branches_are_configurable(self):
        self.configure({"long_commands": LONG, "long_commands_branches": ["trunk"]})
        self.assertAllowed(LONG[0])

    def test_nothing_is_refused_without_configuration(self):
        self.configure({})
        self.assertAllowed(LONG[0])
        (self.root / "toolbox-checks.json").unlink()
        self.assertAllowed(LONG[0])
        self.assertAllowed(LONG[0], self._tmp.name)
        self.assertAllowed("cd absent; ./scripts/ci.sh --full")

    def test_unreadable_input_or_configuration_is_said_and_refuses_nothing(self):
        result = self.run_guard("illisible")
        self.assertEqual((result.returncode, result.stdout), (0, ""))
        self.assertIn("illisible", result.stderr)
        (self.root / "toolbox-checks.json").write_text("{", encoding="utf-8")
        self.assertAllowed(LONG[0])


if __name__ == "__main__":
    unittest.main()
