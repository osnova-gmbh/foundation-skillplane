import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import validate_skill  # noqa: E402

VALID_DESCRIPTION = (
    "Do one specific thing for the repository. Use when the user asks for that thing."
)


def write_skill(root: Path, name: str, body: str) -> Path:
    folder = root / name
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(body, encoding="utf-8")
    return folder


def frontmatter(name: str, description: str = VALID_DESCRIPTION, extra: str = "") -> str:
    return f"---\nname: {name}\ndescription: {description}\n{extra}---\n\nBody.\n"


class ParseFrontmatterTests(unittest.TestCase):
    def test_plain_fields(self):
        fm = validate_skill.parse_frontmatter(frontmatter("alpha"))
        self.assertEqual(fm["name"], "alpha")
        self.assertEqual(fm["description"], VALID_DESCRIPTION)

    def test_folded_block_scalar_joins_with_spaces(self):
        text = "---\nname: alpha\ndescription: >-\n  first line\n  second line\n---\n"
        fm = validate_skill.parse_frontmatter(text)
        self.assertEqual(fm["description"], "first line second line")

    def test_literal_block_scalar_keeps_newlines(self):
        text = "---\nname: alpha\ndescription: |\n  first\n  second\n---\n"
        fm = validate_skill.parse_frontmatter(text)
        self.assertEqual(fm["description"], "first\nsecond")

    def test_missing_frontmatter_returns_none(self):
        self.assertIsNone(validate_skill.parse_frontmatter("# no frontmatter\n"))


class ValidateSkillTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_valid_skill_has_no_errors(self):
        folder = write_skill(self.root, "alpha", frontmatter("alpha"))
        self.assertEqual(validate_skill.validate_skill(folder, {"alpha"}), [])

    def test_missing_skill_file(self):
        folder = self.root / "alpha"
        folder.mkdir()
        errors = validate_skill.validate_skill(folder)
        self.assertEqual(len(errors), 1)
        self.assertIn("missing SKILL.md", errors[0])

    def test_name_must_match_folder(self):
        folder = write_skill(self.root, "alpha", frontmatter("beta"))
        errors = validate_skill.validate_skill(folder)
        self.assertTrue(any("does not match folder name" in e for e in errors))

    def test_description_bounds_and_trigger(self):
        folder = write_skill(self.root, "alpha", frontmatter("alpha", "Too short."))
        errors = validate_skill.validate_skill(folder)
        self.assertTrue(any("minimum is" in e for e in errors))
        self.assertTrue(any("no trigger phrase" in e for e in errors))

        long_description = "Use when " + "x" * 1100
        folder2 = write_skill(self.root, "gamma", frontmatter("gamma", long_description))
        errors2 = validate_skill.validate_skill(folder2)
        self.assertTrue(any("maximum is" in e for e in errors2))

    def test_nested_skill_file_is_an_error(self):
        folder = write_skill(self.root, "alpha", frontmatter("alpha"))
        nested = folder / "assets" / "deep" / "SKILL.md"
        nested.parent.mkdir(parents=True)
        nested.write_text(frontmatter("something-else"), encoding="utf-8")
        errors = validate_skill.validate_skill(folder, {"alpha"})
        self.assertEqual(len(errors), 1)
        self.assertIn("assets/deep/SKILL.md", errors[0])
        self.assertIn("separate skill", errors[0])

    def test_unresolved_skill_reference_is_an_error(self):
        body = frontmatter("alpha") + "\n1. Follow `does-not-exist`.\n2. Use `beta-two`.\n"
        folder = write_skill(self.root, "alpha", body)
        errors = validate_skill.validate_skill(folder, {"alpha", "beta-two"})
        self.assertEqual(len(errors), 1)
        self.assertIn("`does-not-exist`", errors[0])

    def test_reference_detection_ignores_commands_and_flags(self):
        text = (
            "Use `gh pr merge --merge`. Run `npm run build`. Follow `safe-commit`.\n"
            "Use `--plugin-dir`. A `needs-human` evaluation opens a draft.\n"
            "Hand must-fix items to `fix-reviewed-issues` or `fix-pr-review`.\n"
        )
        self.assertEqual(
            validate_skill.referenced_skills(text),
            {"safe-commit", "fix-reviewed-issues"},
        )

    def test_root_validation_warns_on_missing_evals_and_fails_when_required(self):
        write_skill(self.root, "alpha", frontmatter("alpha"))
        folder = write_skill(self.root, "beta", frontmatter("beta"))
        (folder / "evals.yaml").write_text("triggers:\n  - a\ndistractors:\n  - b\n")
        errors, warnings, count = validate_skill.validate_skills_root(self.root)
        self.assertEqual(count, 2)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("alpha", warnings[0])

        errors, warnings, _ = validate_skill.validate_skills_root(
            self.root, require_evals=True
        )
        self.assertEqual(warnings, [])
        self.assertEqual(len(errors), 1)

    def test_main_exit_codes(self):
        write_skill(self.root, "alpha", frontmatter("alpha"))
        self.assertEqual(validate_skill.main([str(self.root)]), 0)
        write_skill(self.root, "broken", frontmatter("other"))
        self.assertEqual(validate_skill.main([str(self.root)]), 1)
        self.assertEqual(validate_skill.main([]), 1)
        self.assertEqual(validate_skill.main([str(self.root / "nope")]), 1)


if __name__ == "__main__":
    unittest.main()
