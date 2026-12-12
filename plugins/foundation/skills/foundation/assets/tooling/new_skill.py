#!/usr/bin/env python3
"""Scaffold a convention-compliant skill folder under a skills root.

Creates SKILL.md (frontmatter + section skeleton) and evals.yaml, then runs
validate_skill on the result.

Usage:
  python new_skill.py --name my-skill \\
    --description "Do one thing. Use when the user asks for that thing." \\
    [--skills-root skills] \\
    [--trigger "phrase that should load the skill"]... \\
    [--distractor "phrase that should not load the skill"]... \\
    [--force]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate_skill  # noqa: E402

NAME_PATTERN = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")


def yaml_double_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def format_frontmatter_description(description: str) -> str:
    if any(ch in description for ch in '":\n'):
        return yaml_double_quote(description)
    return description


def build_skill_md(name: str, description: str) -> str:
    desc_field = format_frontmatter_description(description)
    return (
        f"---\n"
        f"name: {name}\n"
        f"description: {desc_field}\n"
        f"---\n"
        f"\n"
        f"TODO: Describe what `{name}` does and when to use it.\n"
        f"\n"
        f"## Process\n"
        f"\n"
        f"1. TODO: First step placeholder.\n"
        f"2. TODO: Second step placeholder.\n"
        f"3. TODO: Third step placeholder.\n"
        f"\n"
        f"## Hard rules\n"
        f"\n"
        f"- TODO: Add hard rules for this skill.\n"
    )


def build_evals_yaml(name: str, triggers: list[str], distractors: list[str]) -> str:
    if not triggers:
        triggers = [
            f"TODO trigger: describe a request that must load {name}",
            f"TODO trigger: second request that should load {name}",
            f"TODO trigger: third request that should load {name}",
        ]
    if not distractors:
        distractors = [
            f"TODO distractor: similar request that must not load {name}",
            f"TODO distractor: second request that must not load {name}",
        ]

    lines = ["triggers:"]
    lines.extend(f"  - {yaml_double_quote(item)}" for item in triggers)
    lines.append("distractors:")
    lines.extend(f"  - {yaml_double_quote(item)}" for item in distractors)
    return "\n".join(lines) + "\n"


def sibling_skill_names(skills_root: Path, exclude: str | None = None) -> set[str]:
    if not skills_root.is_dir():
        return set()
    return {
        path.name
        for path in skills_root.iterdir()
        if path.is_dir() and path.name != exclude
    }


def validate_name(name: str) -> str | None:
    if not NAME_PATTERN.fullmatch(name):
        return (
            f"Error: invalid skill name '{name}' "
            f"(expected kebab-case matching {NAME_PATTERN.pattern})"
        )
    return None


def validate_description(description: str) -> str | None:
    if len(description) < validate_skill.DESC_MIN:
        return (
            f"Error: description is {len(description)} chars, "
            f"minimum is {validate_skill.DESC_MIN}"
        )
    if len(description) > validate_skill.DESC_MAX:
        return (
            f"Error: description is {len(description)} chars, "
            f"maximum is {validate_skill.DESC_MAX}"
        )
    if not validate_skill.has_trigger_phrase(description):
        return (
            "Error: description has no trigger phrase "
            f"(expected one of: {', '.join(validate_skill.TRIGGER_PATTERNS)})"
        )
    return None


def scaffold_skill(
    skills_root: Path,
    name: str,
    description: str,
    triggers: list[str],
    distractors: list[str],
    force: bool,
) -> tuple[Path, Path] | str:
    name_error = validate_name(name)
    if name_error:
        return name_error

    desc_error = validate_description(description)
    if desc_error:
        return desc_error

    if not skills_root.is_dir():
        return f"Error: skills root {skills_root} is not a directory"

    skill_dir = skills_root / name
    if skill_dir.exists():
        if not force:
            return f"Error: skill folder already exists: {skill_dir} (use --force to overwrite)"
        if not skill_dir.is_dir():
            return f"Error: {skill_dir} exists and is not a directory"

    skill_dir.mkdir(parents=True, exist_ok=True)

    skill_md = skill_dir / "SKILL.md"
    evals_yaml = skill_dir / "evals.yaml"
    skill_md.write_text(build_skill_md(name, description), encoding="utf-8")
    evals_yaml.write_text(
        build_evals_yaml(name, triggers, distractors),
        encoding="utf-8",
    )
    return skill_dir, evals_yaml


def main(argv: list[str] | None = None) -> int:
    validate_skill.ensure_utf8_stdout()

    parser = argparse.ArgumentParser(
        description="Scaffold a convention-compliant skill folder."
    )
    parser.add_argument("--name", required=True, help="Skill folder name (kebab-case)")
    parser.add_argument(
        "--description",
        required=True,
        help="SKILL.md description (30–1024 chars with a trigger phrase)",
    )
    parser.add_argument(
        "--skills-root",
        default="skills",
        help="Directory containing skill folders (default: skills)",
    )
    parser.add_argument(
        "--trigger",
        action="append",
        default=[],
        dest="triggers",
        help="Trigger query for evals.yaml (repeatable)",
    )
    parser.add_argument(
        "--distractor",
        action="append",
        default=[],
        dest="distractors",
        help="Distractor query for evals.yaml (repeatable)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing skill folder",
    )
    args = parser.parse_args(argv)

    skills_root = Path(args.skills_root)
    result = scaffold_skill(
        skills_root,
        args.name,
        args.description,
        args.triggers,
        args.distractors,
        args.force,
    )
    if isinstance(result, str):
        print(result, file=sys.stderr)
        return 2

    skill_dir, evals_path = result
    known_skills = sibling_skill_names(skills_root) | {args.name}
    errors = validate_skill.validate_skill(skill_dir, known_skills)
    if errors:
        print("Validation failed after scaffold:", file=sys.stderr)
        for error in errors:
            print(f"  ✗ {error}", file=sys.stderr)
        return 1

    skill_md = skill_dir / "SKILL.md"
    print(f"Created {skill_md}")
    print(f"Created {evals_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
