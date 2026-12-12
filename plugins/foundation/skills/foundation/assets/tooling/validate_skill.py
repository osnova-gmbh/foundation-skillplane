#!/usr/bin/env python3
"""Validate SKILL.md files in the skills directory.

Checks:
  - SKILL.md exists in each skill folder
  - Frontmatter has required fields: name, description
  - Folder name matches the name field
  - Description is 30–1024 chars
  - Description contains at least one trigger phrase (heuristic: "Use when" or "when the user")
  - No SKILL.md exists below the top level of a skill folder (asset trees must
    not leak extra skills into consumer catalogs)
  - Every skill invoked from a SKILL.md ("follow `x`", "use `x`", ...) exists
  - Warns (does not fail) when a skill has no evals.yaml

Usage:
  validate_skill.py <skills_directory> [--require-evals]
"""

import re
import sys
from pathlib import Path

REQUIRED_FIELDS = {"name", "description"}
DESC_MIN = 30
DESC_MAX = 1024
TRIGGER_PATTERNS = [
    r"[Uu]se when",
    r"when the user",
    r"when asked to",
    r"when someone",
    r"[Uu]se for",
    r"[Uu]se if",
    r"[Uu]se to",
]
# A backticked kebab-case token directly after one of these verbs is treated as
# a reference to another skill. Single words (`gh`, `main`) never match because
# a hyphen is required, and tokens containing spaces or flags never match.
SKILL_REFERENCE = re.compile(
    r"\b(?:[Ff]ollow|[Uu]se|[Ii]nvoke|[Rr]e-run|[Rr]un|[Hh]and(?:\s+\S+){0,3}\s+to|"
    r"[Ff]rom|[Nn]ot|[Uu]nder|[Ff]ollows|[Aa]lso\s+asks\s+for|[Aa]sks?\s+for)"
    r"\s+`([a-z][a-z0-9]*(?:-[a-z0-9]+)+)`"
)


def parse_frontmatter(text: str) -> dict[str, str] | None:
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return None

    fields: dict[str, str] = {}
    lines = match.group(1).splitlines()
    index = 0

    while index < len(lines):
        line = lines[index]
        if ":" in line:
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip()

            if value in {">", ">-", "|", "|-"}:
                chunks: list[str] = []
                index += 1
                while index < len(lines) and (
                    not lines[index].strip() or lines[index][0].isspace()
                ):
                    if lines[index].strip():
                        chunks.append(lines[index].strip())
                    index += 1
                separator = " " if value.startswith(">") else "\n"
                fields[key] = separator.join(chunks)
                continue

            fields[key] = value
        index += 1

    return fields


def has_trigger_phrase(description: str) -> bool:
    return any(re.search(p, description) for p in TRIGGER_PATTERNS)


def nested_skill_files(skill_dir: Path) -> list[Path]:
    """SKILL.md files anywhere below the skill folder's top level."""
    top = skill_dir / "SKILL.md"
    return sorted(
        path
        for path in skill_dir.rglob("SKILL.md")
        if path != top and path.is_file()
    )


def referenced_skills(text: str) -> set[str]:
    return {match.group(1) for match in SKILL_REFERENCE.finditer(text)}


def validate_skill(skill_dir: Path, known_skills: set[str] | None = None) -> list[str]:
    errors: list[str] = []
    skill_file = skill_dir / "SKILL.md"

    if not skill_file.exists():
        errors.append(f"{skill_dir.name}: missing SKILL.md")
        return errors

    for nested in nested_skill_files(skill_dir):
        relative = nested.relative_to(skill_dir).as_posix()
        errors.append(
            f"{skill_dir.name}: nested {relative} would be discovered as a separate "
            f"skill; rename bundled documentation (for example to README.md)"
        )

    text = skill_file.read_text(encoding="utf-8")
    if known_skills is not None:
        for name in sorted(referenced_skills(text)):
            if name not in known_skills:
                errors.append(
                    f"{skill_dir.name}: references skill `{name}` which does not exist"
                )
    fm = parse_frontmatter(text)

    if fm is None:
        errors.append(f"{skill_dir.name}: SKILL.md has no YAML frontmatter (---)")
        return errors

    missing = REQUIRED_FIELDS - fm.keys()
    if missing:
        errors.append(f"{skill_dir.name}: missing frontmatter fields: {', '.join(sorted(missing))}")
        return errors

    if fm["name"] != skill_dir.name:
        errors.append(
            f"{skill_dir.name}: name field '{fm['name']}' does not match folder name '{skill_dir.name}'"
        )

    desc = fm["description"]
    if len(desc) < DESC_MIN:
        errors.append(
            f"{skill_dir.name}: description is {len(desc)} chars, minimum is {DESC_MIN}"
        )
    if len(desc) > DESC_MAX:
        errors.append(
            f"{skill_dir.name}: description is {len(desc)} chars, maximum is {DESC_MAX}"
        )

    if not has_trigger_phrase(desc):
        errors.append(
            f"{skill_dir.name}: description has no trigger phrase "
            f"(expected one of: {', '.join(TRIGGER_PATTERNS)})"
        )

    return errors


def validate_skills_root(
    skills_root: Path, require_evals: bool = False
) -> tuple[list[str], list[str], int]:
    """Validate every skill folder. Returns (errors, warnings, skill_count)."""
    skill_dirs = sorted(d for d in skills_root.iterdir() if d.is_dir())
    known_skills = {d.name for d in skill_dirs}

    errors: list[str] = []
    warnings: list[str] = []
    for skill_dir in skill_dirs:
        errors.extend(validate_skill(skill_dir, known_skills))
        if not (skill_dir / "evals.yaml").exists():
            message = f"{skill_dir.name}: no evals.yaml (trigger behaviour is untested)"
            (errors if require_evals else warnings).append(message)
    return errors, warnings, len(skill_dirs)


def ensure_utf8_stdout() -> None:
    # Windows consoles default to a legacy code page that cannot print the
    # ✓/✗ markers; without this the validator crashes exactly when it has
    # an error to report.
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    ensure_utf8_stdout()
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(
            "Usage: validate_skill.py <skills_directory> [--require-evals]",
            file=sys.stderr,
        )
        return 1

    skills_root = Path(argv[0])
    require_evals = "--require-evals" in argv[1:]
    if not skills_root.is_dir():
        print(f"Error: {skills_root} is not a directory", file=sys.stderr)
        return 1

    all_errors, warnings, count = validate_skills_root(skills_root, require_evals)
    if count == 0:
        print(f"Warning: no skill folders found in {skills_root}")
        return 0

    for warning in warnings:
        print(f"  ! {warning}")

    if all_errors:
        print(f"FAILED — {len(all_errors)} error(s):\n")
        for e in all_errors:
            print(f"  ✗ {e}")
        return 1

    suffix = f", {len(warnings)} warning(s)" if warnings else ""
    print(f"OK — {count} skill(s) validated{suffix}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
