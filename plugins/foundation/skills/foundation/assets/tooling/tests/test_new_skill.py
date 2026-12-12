import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval_skills  # noqa: E402
import new_skill  # noqa: E402
import validate_skill  # noqa: E402

VALID_DESCRIPTION = (
    "Do one specific thing for the repository. Use when the user asks for that thing."
)


class NewSkillTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def _argv(self, name: str = "demo-skill", **overrides: object) -> list[str]:
        argv = [
            "--name",
            name,
            "--description",
            overrides.pop("description", VALID_DESCRIPTION),
            "--skills-root",
            str(overrides.pop("skills_root", self.root)),
        ]
        for key, value in overrides.items():
            if key == "force" and value:
                argv.append("--force")
            elif key == "triggers":
                for trigger in value:
                    argv.extend(["--trigger", trigger])
            elif key == "distractors":
                for distractor in value:
                    argv.extend(["--distractor", distractor])
        return argv

    def test_success_creates_files_and_passes_validation(self):
        code = new_skill.main(self._argv())
        self.assertEqual(code, 0)

        skill_dir = self.root / "demo-skill"
        skill_md = skill_dir / "SKILL.md"
        evals_yaml = skill_dir / "evals.yaml"
        self.assertTrue(skill_md.is_file())
        self.assertTrue(evals_yaml.is_file())
        self.assertEqual(
            validate_skill.validate_skill(skill_dir, {"demo-skill"}),
            [],
        )

    def test_invalid_name_exits_2(self):
        code = new_skill.main(self._argv(name="Bad_Name"))
        self.assertEqual(code, 2)
        self.assertFalse((self.root / "Bad_Name").exists())

    def test_duplicate_folder_without_force_exits_2_and_leaves_files(self):
        skill_dir = self.root / "demo-skill"
        skill_dir.mkdir()
        original = "keep this content"
        (skill_dir / "SKILL.md").write_text(original, encoding="utf-8")

        code = new_skill.main(self._argv())
        self.assertEqual(code, 2)
        self.assertEqual((skill_dir / "SKILL.md").read_text(encoding="utf-8"), original)
        self.assertFalse((skill_dir / "evals.yaml").exists())

    def test_force_overwrites_existing_folder(self):
        skill_dir = self.root / "demo-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text("old content", encoding="utf-8")

        code = new_skill.main(self._argv(force=True))
        self.assertEqual(code, 0)
        text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: demo-skill", text)
        self.assertNotEqual(text, "old content")
        self.assertTrue((skill_dir / "evals.yaml").is_file())

    def test_too_short_description_exits_2(self):
        code = new_skill.main(self._argv(description="Too short."))
        self.assertEqual(code, 2)
        self.assertFalse((self.root / "demo-skill").exists())

    def test_description_without_trigger_phrase_exits_2(self):
        description = "x" * 40
        code = new_skill.main(self._argv(description=description))
        self.assertEqual(code, 2)
        self.assertFalse((self.root / "demo-skill").exists())

    def test_custom_triggers_and_distractors_are_quoted_in_evals(self):
        triggers = ["load demo skill now", "start demo workflow"]
        distractors = ["run the server", "create a demo class"]
        code = new_skill.main(
            self._argv(triggers=triggers, distractors=distractors)
        )
        self.assertEqual(code, 0)

        evals_text = (self.root / "demo-skill" / "evals.yaml").read_text(
            encoding="utf-8"
        )
        for item in triggers + distractors:
            self.assertIn(new_skill.yaml_double_quote(item), evals_text)

        data = eval_skills.parse_yaml_simple(evals_text)
        self.assertEqual(
            eval_skills.validate_eval_data(data, "demo-skill"),
            [],
        )
        self.assertEqual(data["triggers"], triggers)
        self.assertEqual(data["distractors"], distractors)


if __name__ == "__main__":
    unittest.main()
