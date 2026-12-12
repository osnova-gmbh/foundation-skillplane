#!/usr/bin/env python3
"""Evaluate skill trigger matching via evals.yaml files.

For each skill with an evals.yaml, runs trigger and distractor queries against
`claude --print --output-format stream-json --tools Skill` with the checkout's
plugin loaded through `--plugin-dir`, and asserts that triggers activate the skill while
distractors do not.

Activation is detected from structured evidence only: an assistant `tool_use`
block for the `Skill` tool whose input names the skill. Free text is never
used, so a reply such as "I did not load assess-repo" cannot count as a load.

Any CLI failure (non-zero exit, `is_error` result, timeout, unparseable
output) is an evaluation error and counts as a failure for that query. It never
counts as a passing distractor.

Requires: `claude` CLI available on PATH and authenticated.
Use `--validate-only` in untrusted CI to check fixture structure without model
invocation, authentication, or installed-plugin state.

Exit codes:
  0 — all evals passed (or no evals found)
  1 — one or more evals failed
  2 — usage error
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore[assignment]

DEFAULT_TIMEOUT_SECONDS = 120
DEFAULT_MAX_TURNS = 3
SKILL_TOOL_NAME = "Skill"
NAME_SEPARATORS = re.compile(r"[^a-z0-9-]+")


def _bare_scalar(raw: str) -> object:
    """Interpret an unquoted YAML scalar the way PyYAML would.

    The fallback parser must not silently turn `null`, `false`, or `42` into
    strings, otherwise a malformed fixture passes validation only when PyYAML
    is absent.
    """
    lowered = raw.lower()
    if lowered in {"null", "~", ""}:
        return None
    if lowered in {"true", "yes", "on"}:
        return True
    if lowered in {"false", "no", "off"}:
        return False
    if re.fullmatch(r"[-+]?\d+", raw):
        return int(raw)
    if re.fullmatch(r"[-+]?(\d+\.\d*|\.\d+|\d+)([eE][-+]?\d+)?", raw):
        return float(raw)
    return raw


def parse_yaml_simple(text: str) -> dict:
    """Minimal YAML-subset parser for when PyYAML is not installed.

    Handles the flat structure used by evals.yaml:
      triggers:
        - "query one"
        - "query two"
      distractors:
        - "query three"
    """
    result: dict[str, list[object]] = {}
    current_key: str | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        key_match = re.match(r"^(\w+):\s*$", stripped)
        if key_match:
            current_key = key_match.group(1)
            result[current_key] = []
            continue
        if current_key and stripped.startswith("- "):
            raw = stripped[2:].strip()
            if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
                result[current_key].append(raw[1:-1])
            else:
                result[current_key].append(_bare_scalar(raw))
    return result


def load_evals(evals_path: Path) -> dict:
    text = evals_path.read_text(encoding="utf-8")
    if yaml is not None:
        return yaml.safe_load(text)
    return parse_yaml_simple(text)


def validate_eval_data(data: object, skill_name: str) -> list[str]:
    if not isinstance(data, dict):
        return [f"{skill_name}: evals.yaml must contain a mapping"]

    errors: list[str] = []
    for key in ("triggers", "distractors"):
        values = data.get(key)
        if not isinstance(values, list) or not values:
            errors.append(f"{skill_name}: {key} must be a non-empty list")
            continue
        if any(not isinstance(value, str) or not value.strip() for value in values):
            errors.append(f"{skill_name}: {key} must contain only non-empty strings")
    return errors


@dataclass
class ClaudeRun:
    events: list[dict] = field(default_factory=list)
    exit_code: int | None = None
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None


def parse_stream_json(stdout: str) -> list[dict]:
    events: list[dict] = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            events.append(value)
    return events


def classify_run(stdout: str, exit_code: int) -> ClaudeRun:
    events = parse_stream_json(stdout)
    run = ClaudeRun(events=events, exit_code=exit_code)
    if exit_code != 0:
        run.error = f"claude exited with status {exit_code}"
        return run
    results = [event for event in events if event.get("type") == "result"]
    if not results:
        run.error = "claude produced no result event"
        return run
    final = results[-1]
    if final.get("is_error") is True or final.get("subtype") not in (None, "success"):
        run.error = f"claude reported an error result: {final.get('result') or final.get('subtype')}"
    return run


def run_claude(
    query: str,
    plugin_dir: Path,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
    max_turns: int = DEFAULT_MAX_TURNS,
) -> ClaudeRun:
    command = [
        "claude",
        "--print",
        "--output-format",
        "stream-json",
        "--verbose",
        "--max-turns",
        str(max_turns),
        # Routing needs only the Skill tool. An empty tool list hides skills.
        "--tools",
        "Skill",
        "--plugin-dir",
        str(plugin_dir),
        query,
    ]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except FileNotFoundError:
        print("Error: `claude` CLI not found on PATH", file=sys.stderr)
        sys.exit(2)
    except subprocess.TimeoutExpired:
        return ClaudeRun(error=f"claude timed out after {timeout}s")
    return classify_run(completed.stdout, completed.returncode)


def _names_in(value: object) -> set[str]:
    names: set[str] = set()
    if isinstance(value, str):
        for token in NAME_SEPARATORS.split(value.lower()):
            if token:
                names.add(token)
    elif isinstance(value, dict):
        for item in value.values():
            names |= _names_in(item)
    elif isinstance(value, list):
        for item in value:
            names |= _names_in(item)
    return names


def skill_invoked(events: list[dict], skill_name: str) -> bool:
    """True only when a `Skill` tool_use block names the skill.

    Plugin skills may be addressed as `name`, `plugin:name`, or `/name`; all
    reduce to the bare name after separator splitting.
    """
    wanted = skill_name.lower()
    for event in events:
        if event.get("type") != "assistant":
            continue
        content = event.get("message", {}).get("content", [])
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            if block.get("name") != SKILL_TOOL_NAME:
                continue
            if wanted in _names_in(block.get("input")):
                return True
    return False


def eval_skill(
    skill_dir: Path, plugin_dir: Path, timeout: int, max_turns: int
) -> tuple[int, int]:
    """Run evals for a single skill. Returns (passed, failed) counts."""
    evals_path = skill_dir / "evals.yaml"
    if not evals_path.exists():
        return 0, 0

    skill_name = skill_dir.name
    data = load_evals(evals_path)
    triggers = data.get("triggers", [])
    distractors = data.get("distractors", [])
    passed = 0
    failed = 0

    for kind, queries, expect_loaded in (
        ("trigger", triggers, True),
        ("distractor", distractors, False),
    ):
        for query in queries:
            run = run_claude(query, plugin_dir, timeout, max_turns)
            if not run.ok:
                failed += 1
                print(f"  ✗ {kind}: {query!r} — evaluation error: {run.error}")
                continue
            loaded = skill_invoked(run.events, skill_name)
            if loaded == expect_loaded:
                passed += 1
                print(f"  ✓ {kind}: {query!r}")
            else:
                failed += 1
                verdict = "NOT loaded" if expect_loaded else "was loaded (should not be)"
                print(f"  ✗ {kind}: {query!r} — skill '{skill_name}' {verdict}")

    return passed, failed


def validate_fixtures(skill_dirs: list[Path]) -> int:
    validation_errors: list[str] = []
    suite_count = 0
    for skill_dir in skill_dirs:
        evals_path = skill_dir / "evals.yaml"
        if not evals_path.exists():
            continue
        suite_count += 1
        try:
            data = load_evals(evals_path)
        except Exception as error:
            validation_errors.append(f"{skill_dir.name}: cannot parse evals.yaml: {error}")
            continue
        validation_errors.extend(validate_eval_data(data, skill_dir.name))

    if validation_errors:
        print(f"FAILED — {len(validation_errors)} eval validation error(s):")
        for error in validation_errors:
            print(f"  - {error}")
        return 1

    print(f"OK — {suite_count} eval suite(s) validated without model invocation")
    return 0


def _option(argv: list[str], name: str, default: str) -> str:
    prefix = f"{name}="
    for arg in argv:
        if arg.startswith(prefix):
            return arg[len(prefix) :]
    return default


def ensure_utf8_stdout() -> None:
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    ensure_utf8_stdout()
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(
            "Usage: eval_skills.py <skills_directory> [--validate-only] "
            "[--plugin-dir=PATH] [--timeout=SECONDS] [--max-turns=N]",
            file=sys.stderr,
        )
        return 2

    skills_root = Path(argv[0])
    options = argv[1:]
    validate_only = "--validate-only" in options
    if not skills_root.is_dir():
        print(f"Error: {skills_root} is not a directory", file=sys.stderr)
        return 2

    skill_dirs = sorted(d for d in skills_root.iterdir() if d.is_dir())

    if validate_only:
        return validate_fixtures(skill_dirs)

    plugin_dir = Path(_option(options, "--plugin-dir", str(skills_root.resolve().parent)))
    if not plugin_dir.is_dir():
        print(f"Error: plugin dir {plugin_dir} is not a directory", file=sys.stderr)
        return 2
    try:
        timeout = int(_option(options, "--timeout", str(DEFAULT_TIMEOUT_SECONDS)))
        max_turns = int(_option(options, "--max-turns", str(DEFAULT_MAX_TURNS)))
    except ValueError:
        print("Error: --timeout and --max-turns must be integers", file=sys.stderr)
        return 2

    total_passed = 0
    total_failed = 0

    for skill_dir in skill_dirs:
        if not (skill_dir / "evals.yaml").exists():
            continue
        print(f"\n── {skill_dir.name} ──")
        p, f = eval_skill(skill_dir, plugin_dir, timeout, max_turns)
        total_passed += p
        total_failed += f

    if total_passed == 0 and total_failed == 0:
        print("No evals.yaml files found — nothing to evaluate")
        return 0

    print(f"\nResults: {total_passed} passed, {total_failed} failed")
    return 1 if total_failed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
