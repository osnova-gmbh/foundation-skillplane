import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scaffold.py"


class ScaffoldTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.source = self.root / "lesson-outline"
        self.target = self.root / "museum-skills"
        self.source.mkdir()
        (self.source / "SKILL.md").write_text(
            "---\nname: lesson-outline\n"
            "description: Create museum lesson outlines. Use when asked to plan a visit.\n"
            "---\n\n# Lesson outline\n",
            encoding="utf-8",
        )
        (self.source / "evals.yaml").write_text(
            'triggers:\n  - "Plan a museum lesson"\n  - "Draft a visit outline"\n'
            '  - "Write a lesson plan for the exhibit"\ndistractors:\n'
            '  - "Book a museum ticket"\n  - "Draft an exhibition label"\n',
            encoding="utf-8",
        )

    def run_scaffold(self, *options):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--target", str(self.target), "--name", self.target.name,
             "--description", "Museum education skills", "--skill", str(self.source), *options],
            text=True, capture_output=True, timeout=15,
        )

    def test_creates_portable_package_and_uses_its_own_tooling(self):
        result = self.run_scaffold()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual((self.target / "skills/lesson-outline/SKILL.md").read_bytes(),
                         (self.source / "SKILL.md").read_bytes())
        self.assertFalse((self.target / "plugin.json").exists())
        self.assertFalse((self.target / ".github").exists())
        check = subprocess.run([sys.executable, "tooling/validate_package.py", "."],
                               cwd=self.target, text=True, capture_output=True, timeout=15)
        self.assertEqual(check.returncode, 0, check.stderr + check.stdout)

    def test_requested_manifests_align_and_ci_is_opt_in(self):
        result = self.run_scaffold("--host", "codex", "--host", "claude-code",
                                   "--host", "cursor", "--host", "agent-plugins", "--ci")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        for manifest in ("plugin.json", ".codex-plugin/plugin.json",
                         ".claude-plugin/plugin.json", ".cursor-plugin/plugin.json"):
            data = json.loads((self.target / manifest).read_text(encoding="utf-8"))
            self.assertEqual(data["name"], "museum-skills")
            self.assertEqual(data["version"], "0.1.0")
            self.assertNotIn("author", data)
        workflow = (self.target / ".github/workflows/skills.yml").read_text(encoding="utf-8")
        self.assertIn("contents: read", workflow)
        self.assertIn("validate_package.py", workflow)

    def test_refuses_secret_source_before_creating_target(self):
        (self.source / ".env").write_text("SYNTHETIC=never-copy", encoding="utf-8")
        result = self.run_scaffold()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Excluded source path", result.stderr)
        self.assertNotIn("never-copy", result.stderr)
        self.assertFalse(self.target.exists())

    def test_refuses_existing_destination(self):
        self.target.mkdir()
        marker = self.target / "README.md"
        marker.write_text("original", encoding="utf-8")
        self.assertNotEqual(self.run_scaffold().returncode, 0)
        self.assertEqual(marker.read_text(encoding="utf-8"), "original")

    @unittest.skipUnless(shutil.which("git"), "Git is required to initialize a repository")
    def test_initializes_local_git_only_when_requested(self):
        result = self.run_scaffold("--init-git")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=self.target,
                              text=True, capture_output=True, timeout=10, check=True)
        self.assertEqual(Path(root.stdout.strip()).resolve(), self.target)
