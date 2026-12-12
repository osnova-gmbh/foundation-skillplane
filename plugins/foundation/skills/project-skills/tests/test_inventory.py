from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
try:
    from evidence import Excluded, MAX_FILE, read_text
    from inventory import InventoryError, _trusted_git_directories, inventory, main
finally:
    sys.path.remove(str(SCRIPTS))


class InventoryTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="project-skills-tests-")
        self.addCleanup(temporary.cleanup)
        self.outer = Path(temporary.name).resolve()
        self.root = self.outer / "project"
        self.root.mkdir()

    def write(self, name: str, content: str | bytes) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
        return path

    def git(self, *args):
        env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=self.root, env=env,
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)

    @unittest.skipUnless(shutil.which("git"), "Git is required for worktree discovery fixtures")
    def test_git_uses_worktree_tracked_and_nonignored_paths(self):
        self.git("init", "-q")
        self.write(".gitignore", "docs/ignored.md\ndocs/retained.md\n")
        self.write("AGENTS.md", "Run python -m unittest before handoff.\n")
        self.write("docs/retained.md", "Retained tracked guidance.\n")
        self.write("docs/ignored.md", "Ignored local note.\n")
        self.git("add", ".gitignore", "AGENTS.md")
        self.git("add", "-f", "docs/retained.md")
        self.write("skills/checks/SKILL.md", "# Checks\n")
        self.write("src/service.py", "def check(): return True\n")
        report = inventory(self.root, ["AGENTS.md", "docs/ignored.md"])
        files = {file["path"]: file["role"] for file in report["files"]}
        self.assertEqual(report["mode"], "git")
        self.assertEqual(report["skills_roots"], ["skills"])
        self.assertEqual(files, {"AGENTS.md": "guidance", "docs/retained.md": "documentation",
                                 "skills/checks/SKILL.md": "skill", "src/service.py": "source"})
        self.assertEqual(report["evidence"], [{
            "path": "AGENTS.md", "text": "Run python -m unittest before handoff.\n", "truncated": False,
        }])
        self.assertEqual(report["evidence_unavailable"], 1)
        self.assertEqual(inventory(self.root)["evidence"], [])

    @unittest.skipUnless(shutil.which("git"), "Git is required for worktree discovery fixtures")
    def test_nested_project_inventory_does_not_read_the_parent_repository(self):
        self.git("init", "-q")
        self.write("README.md", "Parent project only.\n")
        self.write("nested/README.md", "Selected child project.\n")
        self.write("nested/src/module.py", "x = 1\n")
        report = inventory(self.root / "nested", ["README.md", "../README.md"])
        self.assertEqual({entry["path"] for entry in report["files"]}, {"README.md", "src/module.py"})
        self.assertIn("Selected child project", json.dumps(report))
        self.assertNotIn("Parent project only", json.dumps(report))

    def test_directory_fallback_reports_roles_and_existing_plugin_layout(self):
        self.write("README.md", "Run python -m unittest.\n")
        self.write("plugins/demo/skills/check-change/SKILL.md", "# Check change\n")
        self.write("plugins/demo/skills/check-change/evals.yaml", "triggers: []\n")
        self.write(".agents/skills/local-check/SKILL.md", "# Local check\n")
        self.write("random/private/note.md", "Unrelated deeply nested material.\n")
        first = inventory(self.root)
        self.assertEqual(first, inventory(self.root))
        self.assertEqual(first["mode"], "directory")
        self.assertEqual(first["skills_roots"], [".agents/skills", "plugins/demo/skills"])
        self.assertEqual({entry["role"] for entry in first["files"]}, {"guidance", "skill", "skill_eval"})
        self.assertNotIn("note.md", json.dumps(first))

    def test_protected_names_detected_content_binaries_and_oversized_files_are_never_emitted(self):
        self.write("docs/credentials.json", '{"example":"synthetic fixture only"}\n')
        self.write("docs/guide.md", 'token: "synthetic-value-only"\n')
        self.write("docs/data.md", b"text\x00binary\n")
        self.write("docs/oversized.md", b"x" * (MAX_FILE + 1))
        self.write("README.png", "Text cannot bypass the extension policy.\n")
        self.write(".env", "DEMO=synthetic_fixture_only\n")
        self.write("README.md", "Safe guide.\n")
        report = inventory(self.root, ["docs/guide.md", "docs/data.md", "docs/credentials.json"])
        self.assertEqual([entry["path"] for entry in report["files"]], ["README.md"])
        self.assertEqual(report["evidence"], [])
        self.assertEqual(report["evidence_unavailable"], 3)
        self.assertEqual(report["omitted"], {"binary": 1, "oversized": 1, "sensitive_or_generated": 3,
                                              "suspected_secret": 1})
        self.assertNotIn("synthetic", json.dumps(report))
        for name in ("credentials", "guide.md", "data.md", "oversized.md", "README.png", ".env"):
            self.assertNotIn(name, json.dumps(report))

    def test_hardlinks_are_rejected_before_reading(self):
        outside = self.outer / "outside.md"
        outside.write_text("Outside selected project.\n", encoding="utf-8")
        try:
            os.link(outside, self.root / "README.md")
        except OSError as error:
            self.skipTest(f"Hardlink fixture unavailable ({type(error).__name__})")
        self.assertEqual(inventory(self.root, ["README.md"])["evidence"], [])
        self.assertNotIn("README.md", json.dumps(inventory(self.root)))

    def test_file_and_directory_symlinks_are_rejected(self):
        outside = self.outer / "unrelated"
        outside.mkdir()
        (outside / "README.md").write_text("Outside selected project.\n", encoding="utf-8")
        try:
            (self.root / "AGENTS.md").symlink_to(outside / "README.md")
            (self.root / "docs").symlink_to(outside, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"Symlink fixture unavailable ({type(error).__name__})")
        report = inventory(self.root, ["AGENTS.md", "docs/README.md"])
        self.assertEqual(report["evidence"], [])
        self.assertEqual(report["files"], [])
        with self.assertRaises(Excluded):
            read_text(self.root, "docs/README.md")

    def test_real_claude_skills_folder_is_an_existing_package(self):
        self.write(".claude/skills/lint-check/SKILL.md", "# Lint check\n")
        report = inventory(self.root)
        self.assertEqual(report["skills_roots"], [".claude/skills"])

    def test_claude_skills_link_to_agents_skills_is_not_a_second_package(self):
        self.write(".agents/skills/release-check/SKILL.md", "# Release check\n")
        (self.root / ".claude").mkdir()
        link = self.root / ".claude" / "skills"
        if os.name == "nt":
            made = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(self.root / ".agents" / "skills")],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            if made.returncode:
                self.skipTest("Junction fixture unavailable")
        else:
            link.symlink_to("../.agents/skills", target_is_directory=True)
        report = inventory(self.root)
        self.assertEqual(report["skills_roots"], [".agents/skills"])
        self.assertEqual([entry["path"] for entry in report["files"]], [".agents/skills/release-check/SKILL.md"])

    def test_bounded_excerpts_and_invalid_requests(self):
        self.write("README.md", "x" * 5000 + "\n" + "another line\n" * 80)
        report = inventory(self.root, ["README.md"])
        self.assertEqual(len(report["evidence"][0]["text"]), 4000)
        self.assertTrue(report["evidence"][0]["truncated"])
        with self.assertRaises(InventoryError):
            inventory(self.root, ["a", "b", "c", "d"])
        for path in (".", "../other.md", "C:\\outside.md", "/outside.md", "docs//guide.md"):
            with self.subTest(path=path), self.assertRaises(Excluded):
                read_text(self.root, path)

    def test_excluded_file_reads_are_charged_to_the_total_budget(self):
        self.write("AGENTS.md", 'password: "synthetic-example-value"\n')
        self.write("README.md", "A safe note but too large for the remaining budget.\n")
        with patch("inventory.MAX_READ_BYTES", 56):
            report = inventory(self.root)
        self.assertEqual(report["files"], [])
        self.assertEqual(report["omitted"], {"read_budget": 1, "suspected_secret": 1})
        self.assertTrue(report["truncated"])

    def test_unknown_git_ownership_fails_closed_and_cli_hides_raw_names(self):
        self.write(".git", "Unrecognized worktree metadata.")
        with patch.object(sys, "argv", ["inventory.py", str(self.root)]), \
                patch("inventory.shutil.which", return_value=None), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as outcome:
            main()
        self.assertEqual(outcome.exception.code, 2)
        self.assertIn("Git is required", err.getvalue())
        self.assertNotIn(str(self.root), err.getvalue())

    def test_only_exact_host_injected_worktree_trust_is_preserved(self):
        self.write(".git", "Synthetic marker.")
        nested = self.root / "nested"
        nested.mkdir()
        settings = [
            ("safe.directory", "*"),
            ("safe.directory", str(self.outer)),
            ("safe.directory", str(self.root)),
            ("safe.directory", str(nested)),
            ("safe.directory", f"{self.root}/*"),
            ("core.fsmonitor", "untrusted executable"),
            ("safe.directory", "unrelated/relative"),
        ]
        environment = {"GIT_CONFIG_COUNT": str(len(settings))}
        for index, (key, value) in enumerate(settings):
            environment[f"GIT_CONFIG_KEY_{index}"] = key
            environment[f"GIT_CONFIG_VALUE_{index}"] = value
        with patch.dict(os.environ, environment, clear=True):
            self.assertEqual(_trusted_git_directories(nested), [self.root, nested])

    def test_embedded_scanner_cli_leaves_no_bytecode_in_the_project(self):
        scripts = self.root / "skills" / "project-skills" / "scripts"
        shutil.copytree(SCRIPTS, scripts, ignore=shutil.ignore_patterns("__pycache__"))
        self.write("README.md", "Safe project evidence.\n")
        result = subprocess.run([sys.executable, str(scripts / "inventory.py"), str(self.root)],
                                check=True, capture_output=True, timeout=15)
        self.assertEqual(json.loads(result.stdout)["files"][0]["path"], "README.md")
        self.assertFalse((scripts / "__pycache__").exists())


if __name__ == "__main__":
    unittest.main()
