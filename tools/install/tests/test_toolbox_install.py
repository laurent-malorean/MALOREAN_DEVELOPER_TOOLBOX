"""Tests de l'installation. Lancer : python3 -m unittest discover tools/install/tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import toolbox_install as ti  # noqa: E402

TOOLBOX_FILES = {
    "README.md": "# Boîte à outils\n",
    "CHANGELOG.md": "# Journal\n",
    "CLAUDE.md": "# Instructions de la boîte à outils, jamais copiées\n",
    "developer/flux.md": "# Flux\n[agents](../tools/agents/README.md)\n",
    "design/ux-ui/lois.md": "# Lois\n",
    "tools/agents/README.md": "# Agents\n",
    "tools/agents/judge.md": "---\nname: judge\n---\nJuge.\n",
    "tools/commands/change.md": "Commande.\n",
    "tools/templates/change/review.md": "# Revue\n",
    "tools/templates/project/CLAUDE.md": "# Manifeste à remplir\n",
    "tools/templates/project/toolbox-checks.json": '{"test_paths": ["tests"]}\n',
    "tools/templates/project/settings.json": '{"hooks": "long_commands_guard.py"}\n',
    "tools/toolbox-checks/toolbox_checks.py": "print('contrôles')\n",
    "tools/toolbox-checks/pre-commit": "#!/bin/sh\n",
    "tools/toolbox-checks/tests/test_x.py": "pass\n",
}


def git(cwd, *args):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
         "-c", "core.hooksPath=/dev/null", *args],
        cwd=cwd, capture_output=True, text=True, check=True,
    ).stdout.strip()


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        base = Path(self._tmp.name).resolve()
        self.toolbox, self.project = base / "toolbox", base / "projet"
        self.project.mkdir()
        for rel, content in TOOLBOX_FILES.items():
            self.write_toolbox(rel, content)
        (self.toolbox / "tools/toolbox-checks/pre-commit").chmod(0o755)
        (self.toolbox / "notes-privees.md").write_text("non suivi\n", encoding="utf-8")
        git(self.toolbox, "init", "-q")
        git(self.toolbox, "add", "-A", ":!notes-privees.md")
        git(self.toolbox, "commit", "-q", "-m", "v1")
        git(self.toolbox, "tag", "v1.0.0")

    def tearDown(self):
        self._tmp.cleanup()

    def write_toolbox(self, rel, content):
        path = self.toolbox / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def release(self, tag):
        git(self.toolbox, "add", "-A", ":!notes-privees.md")
        git(self.toolbox, "commit", "-q", "-m", tag)
        git(self.toolbox, "tag", tag)

    def install(self, **kwargs):
        return ti.install(self.toolbox, self.project, today="2026-12-04", **kwargs)


class InstallTest(Base):
    def test_files_land_in_their_places(self):
        self.install()
        p = self.project
        self.assertTrue((p / ".claude/agents/judge.md").exists())
        self.assertFalse((p / ".claude/agents/README.md").exists())
        self.assertTrue((p / ".claude/commands/change.md").exists())
        self.assertTrue((p / "doc/changes/_templates/review.md").exists())
        self.assertTrue((p / "tools/toolbox-checks/toolbox_checks.py").exists())
        self.assertTrue((p / "tools/toolbox-checks/tests/test_x.py").exists())
        self.assertTrue((p / "doc/toolbox/developer/flux.md").exists())
        self.assertTrue((p / "doc/toolbox/tools/agents/README.md").exists())
        self.assertTrue((p / "doc/toolbox/README.md").exists())

    def test_relative_links_of_copied_sheets_still_resolve(self):
        self.install()
        sheet = self.project / "doc/toolbox/developer/flux.md"
        self.assertTrue((sheet.parent / "../tools/agents/README.md").resolve().exists())

    def test_toolbox_instructions_and_untracked_files_are_not_copied(self):
        self.install()
        self.assertFalse((self.project / "doc/toolbox/CLAUDE.md").exists())
        self.assertFalse((self.project / "doc/toolbox/notes-privees.md").exists())
        self.assertFalse((self.project / "doc/toolbox/tools/templates/project/CLAUDE.md").exists())

    def test_hook_stays_executable(self):
        self.install()
        self.assertTrue((self.project / "tools/toolbox-checks/pre-commit").stat().st_mode & 0o111)

    def test_manifest_records_revision_and_hashes(self):
        self.install()
        manifest = json.loads((self.project / ti.MANIFEST).read_text(encoding="utf-8"))
        self.assertEqual(manifest["revision"], "v1.0.0")
        self.assertEqual(manifest["installed"], "2026-12-04")
        self.assertIn(".claude/agents/judge.md", manifest["files"])
        self.assertNotIn("CLAUDE.md", manifest["files"])

    def test_project_templates_are_created_once_and_never_overwritten(self):
        report = self.install()
        self.assertEqual(sorted(report["created"]), [".claude/settings.json", "CLAUDE.md", "toolbox-checks.json"])
        (self.project / "CLAUDE.md").write_text("# Mon projet\n", encoding="utf-8")
        report = self.install()
        self.assertEqual(report["created"], [])
        self.assertEqual((self.project / "CLAUDE.md").read_text(encoding="utf-8"), "# Mon projet\n")

    def test_existing_settings_are_kept_and_the_missing_guard_is_seen(self):
        settings = self.project / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text("{}\n", encoding="utf-8")
        self.install()
        self.assertEqual(settings.read_text(encoding="utf-8"), "{}\n")
        self.assertFalse(ti.guard_is_connected(self.project))
        settings.unlink()
        self.assertFalse(ti.guard_is_connected(self.project))
        self.install()
        self.assertTrue(ti.guard_is_connected(self.project))

    def test_dirty_toolbox_is_refused(self):
        self.write_toolbox("developer/flux.md", "# Flux modifié\n")
        with self.assertRaises(ti.InstallError):
            self.install()
        self.install(allow_dirty=True)
        manifest = json.loads((self.project / ti.MANIFEST).read_text(encoding="utf-8"))
        self.assertTrue(manifest["revision"].endswith("-dirty"))

    def test_missing_project_is_refused(self):
        with self.assertRaises(ti.InstallError):
            ti.install(self.toolbox, self.project / "absent")


class UpdateTest(Base):
    def test_update_reports_changes_and_removes_withdrawn_files(self):
        self.install()
        self.write_toolbox("tools/agents/judge.md", "---\nname: judge\n---\nJuge v2.\n")
        self.write_toolbox("tools/agents/qa.md", "---\nname: qa\n---\nQA.\n")
        git(self.toolbox, "rm", "-q", "tools/commands/change.md")
        self.release("v1.1.0")
        report = self.install()
        self.assertIn(".claude/agents/judge.md", report["updated"])
        self.assertIn(".claude/agents/qa.md", report["added"])
        self.assertIn(".claude/commands/change.md", report["removed"])
        self.assertFalse((self.project / ".claude/commands/change.md").exists())
        self.assertIn("Juge v2.", (self.project / ".claude/agents/judge.md").read_text(encoding="utf-8"))

    def test_locally_modified_copy_blocks_update(self):
        self.install()
        (self.project / ".claude/agents/judge.md").write_text("modifié dans le projet\n", encoding="utf-8")
        with self.assertRaises(ti.InstallError) as ctx:
            self.install()
        self.assertIn(".claude/agents/judge.md", str(ctx.exception))
        self.install(force=True)
        self.assertIn("Juge.", (self.project / ".claude/agents/judge.md").read_text(encoding="utf-8"))

    def test_deleted_copy_blocks_update(self):
        self.install()
        (self.project / "doc/toolbox/developer/flux.md").unlink()
        with self.assertRaises(ti.InstallError):
            self.install()


class CheckTest(Base):
    def test_fresh_install_is_clean(self):
        self.install()
        state = ti.check(self.toolbox, self.project)
        self.assertEqual(state["installed"], "v1.0.0")
        for key in ("modified", "missing", "outdated", "new", "withdrawn"):
            self.assertEqual(state[key], [], key)

    def test_check_sees_local_changes_and_toolbox_evolutions(self):
        self.install()
        (self.project / "doc/toolbox/README.md").write_text("modifié\n", encoding="utf-8")
        self.write_toolbox("developer/flux.md", "# Flux v2\n")
        self.write_toolbox("developer/nouvelle.md", "# Nouvelle\n")
        self.release("v1.1.0")
        state = ti.check(self.toolbox, self.project)
        self.assertEqual(state["modified"], ["doc/toolbox/README.md"])
        self.assertEqual(state["outdated"], ["doc/toolbox/developer/flux.md"])
        self.assertEqual(state["new"], ["doc/toolbox/developer/nouvelle.md"])
        self.assertEqual(state["available"], "v1.1.0")

    def test_check_without_install_is_an_error(self):
        with self.assertRaises(ti.InstallError):
            ti.check(self.toolbox, self.project)

    def test_cli_check_fails_on_local_modification(self):
        import contextlib
        import io

        self.install()
        args = ["--toolbox", str(self.toolbox), "check", str(self.project)]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ti.main(args), 0)
        (self.project / ".claude/agents/judge.md").write_text("x\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(ti.main(args), 1)
        self.assertIn("copie modifiée : .claude/agents/judge.md", out.getvalue())


if __name__ == "__main__":
    unittest.main()
