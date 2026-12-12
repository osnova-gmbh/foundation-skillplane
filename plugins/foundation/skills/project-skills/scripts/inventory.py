"""Inventory the selected project's useful paths without executing project code."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import islice
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import threading

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from evidence import Excluded, check_relative, plain_directory, read_text


MAX_GIT_BYTES = 1_000_000
MAX_DIRECTORY_ENTRIES = 256
MAX_DIRECTORY_SCANS = 64
MAX_CANDIDATES = 400
MAX_RECORDS = 240
MAX_READ_BYTES = 3_000_000
MAX_EVIDENCE = 3
MAX_EXCERPT_CHARS = 4_000
MAX_EXCERPT_LINES = 60
GUIDES = {"agents.md", "claude.md", "gemini.md", "contributing.md", "development.md", "runbook.md"}
MANIFESTS = {
    "pyproject.toml", "package.json", "cargo.toml", "go.mod", "gemfile", "makefile",
    "justfile", "taskfile.yml", "taskfile.yaml", "plugin.json", "marketplace.json",
    "deno.json", "tox.ini", "pytest.ini", "uv.lock", "requirements.txt", "dockerfile",
    "compose.yml", "compose.yaml", "docker-compose.yml", "docker-compose.yaml",
}
SOURCE_SUFFIXES = {
    ".py", ".ps1", ".sh", ".rb", ".ts", ".tsx", ".js", ".mjs", ".jsx", ".go",
    ".rs", ".java", ".kt", ".cs", ".ex", ".exs", ".swift", ".c", ".cpp",
}
TEXT_SUFFIXES = {".md", ".rst", ".txt", ".json", ".yaml", ".yml", ".toml"}
ROLE_ORDER = {
    name: index for index, name in enumerate(
        ("guidance", "skill", "skill_eval", "manifest", "validation",
         "deployment", "documentation", "example", "automation", "source"),
    )
}
SKILL_ROOTS = {("skills",), (".agents", "skills"), (".claude", "skills"), (".codex", "skills")}


class InventoryError(Exception):
    """Discovery could not safely identify the selected project."""


def _git_output(command: list[str], root: Path, limit: int) -> tuple[int, bytes, bool]:
    env = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_OPTIONAL_LOCKS="0")
    with subprocess.Popen(command, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, env=env) as process:
        assert process.stdout is not None
        buffers = []
        reader = threading.Thread(target=lambda: buffers.append(process.stdout.read(limit + 1)),
                                  daemon=True)
        reader.start()
        reader.join(timeout=5)
        if reader.is_alive():
            process.kill()
            raise InventoryError("Git inventory exceeded its deadline")
        if not buffers:
            process.kill()
            raise InventoryError("Git inventory could not read its bounded output")
        data = buffers[0]
        if len(data) > limit:
            process.kill()
            return 0, data[:limit], True
        try:
            return process.wait(timeout=1), data, False
        except subprocess.TimeoutExpired:
            process.kill()
            raise InventoryError("Git inventory exceeded its deadline") from None


def _trusted_git_directories(root: Path) -> list[Path]:
    """Carry forward exact host-provided trust for this worktree only."""
    count = os.environ.get("GIT_CONFIG_COUNT", "0")
    if not count.isascii() or not count.isdecimal() or len(count) > 3:
        return []
    candidates = {root, *(path for path in root.parents if os.path.lexists(path / ".git"))}
    trusted = set()
    for index in range(min(int(count), 128)):
        if os.environ.get(f"GIT_CONFIG_KEY_{index}", "").casefold() != "safe.directory":
            continue
        value = os.environ.get(f"GIT_CONFIG_VALUE_{index}", "")
        if not value or "*" in value or "\0" in value:
            continue
        path = Path(value)
        if path.is_absolute() and path in candidates:
            trusted.add(path)
    return sorted(trusted)


def _git_paths(root: Path) -> tuple[set[str], bool] | None:
    executable = shutil.which("git")
    marker_exists = any(os.path.lexists(directory / ".git") for directory in (root, *root.parents))
    if executable is None:
        if marker_exists:
            raise InventoryError("Git is required to respect this project's ignore rules")
        return None
    git = [executable, "-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false",
           "-c", f"core.excludesFile={os.devnull}", "-c", f"core.hooksPath={os.devnull}"]
    for directory in _trusted_git_directories(root):
        git.extend(("-c", f"safe.directory={directory.as_posix()}"))
    status, output, truncated = _git_output([*git, "rev-parse", "--is-inside-work-tree"], root, 32)
    if status or output.strip() != b"true" or truncated:
        if marker_exists:
            raise InventoryError("Git could not identify the selected worktree safely")
        return None
    status, paths, truncated = _git_output(
        [*git, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--"], root, MAX_GIT_BYTES,
    )
    if status:
        raise InventoryError("Git could not inventory the selected worktree")
    # A bounded read can end in the middle of a path. Keep complete records.
    return {os.fsdecode(path) for path in paths.split(b"\0")[:-1]}, truncated


def _directory_paths(root: Path) -> tuple[set[str], bool]:
    """Inspect bounded conventional locations when no Git ignore rules exist."""
    truncated = False
    scans = 0

    def entries(relative: str) -> list[str]:
        nonlocal truncated, scans
        directory = root
        for part in PurePosixPath(relative).parts:
            directory /= part
            if not plain_directory(directory):
                return []
        if scans >= MAX_DIRECTORY_SCANS:
            truncated = True
            return []
        scans += 1
        try:
            with os.scandir(directory) as records:
                names = [item.name for item in islice(records, MAX_DIRECTORY_ENTRIES + 1)]
        except OSError:
            return []
        if len(names) > MAX_DIRECTORY_ENTRIES:
            truncated = True
            return []
        return sorted(names)

    paths = set(entries(""))
    for directory in ("docs", ".github/workflows", "tests", "src", "deployment"):
        paths.update(f"{directory}/{name}" for name in entries(directory))
    plugin_roots = [f"plugins/{name}/skills" for name in entries("plugins")
                    if re.fullmatch(r"[a-zA-Z0-9_.-]+", name) and name not in (".", "..")]
    roots = ["/".join(parts) for parts in sorted(SKILL_ROOTS)] + plugin_roots
    for skills in roots:
        for name in entries(skills):
            if re.fullmatch(r"[a-zA-Z0-9_-]+", name):
                paths.update(f"{skills}/{name}/{child}" for child in entries(f"{skills}/{name}")
                             if child in ("SKILL.md", "evals.yaml", "evals.yml", "evals.json"))
    return paths, truncated


def role_for(name: str) -> str | None:
    path = PurePosixPath(name)
    parts = path.parts
    leaf = path.name.casefold()
    if leaf in GUIDES or leaf == "readme" or leaf.startswith(("readme.", "readme-")):
        return "guidance"
    skills = parts[:-2]
    if skills in SKILL_ROOTS or len(skills) == 3 and skills[0] == "plugins" and skills[-1] == "skills":
        if leaf == "skill.md":
            return "skill"
        if leaf in {"evals.yaml", "evals.yml", "evals.json"}:
            return "skill_eval"
    if leaf in MANIFESTS:
        return "manifest"
    suffix = path.suffix.casefold()
    if parts[:2] == (".github", "workflows") and suffix in {".yml", ".yaml"}:
        return "validation"
    if parts[0] in ("test", "tests") and suffix in SOURCE_SUFFIXES:
        return "validation"
    if parts[0] == "deployment" and suffix in TEXT_SUFFIXES | SOURCE_SUFFIXES:
        return "deployment"
    if parts[0] == "docs" and suffix in TEXT_SUFFIXES:
        return "documentation"
    if parts[0] in ("example", "examples") and suffix in TEXT_SUFFIXES | SOURCE_SUFFIXES:
        return "example"
    if parts[0] in ("scripts", "tools", "tooling") and suffix in SOURCE_SUFFIXES:
        return "automation"
    if suffix in SOURCE_SUFFIXES and (len(parts) == 1 or parts[0] in ("app", "lib", "src")):
        return "source"
    return None


def inventory(root: Path, requested: list[str] | None = None) -> dict:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise InventoryError("Select an existing project directory")
    requested = requested or []
    if len(requested) > MAX_EVIDENCE or len(set(requested)) != len(requested):
        raise InventoryError("Select at most three distinct evidence paths")
    git = _git_paths(root)
    paths, truncated = _directory_paths(root) if git is None else git
    omitted: Counter[str] = Counter()
    candidates = []
    for name in paths:
        try:
            check_relative(name)
        except Excluded as error:
            omitted[error.reason] += 1
            continue
        role = role_for(name)
        if role is not None:
            candidates.append((name, role))
    candidates.sort(key=lambda pair: (pair[0] not in requested, ROLE_ORDER[pair[1]], pair[0]))
    truncated |= len(candidates) > MAX_CANDIDATES
    files = []
    excerpts = []
    skills_roots = set()
    budget = MAX_READ_BYTES
    for name, role in candidates[:MAX_CANDIDATES]:
        if len(files) >= MAX_RECORDS or budget <= 0:
            truncated = True
            break
        try:
            text, used = read_text(root, name, budget)
        except Excluded as error:
            omitted[error.reason] += 1
            budget -= error.inspected_bytes
            truncated |= error.reason == "read_budget"
            continue
        budget -= used
        files.append({"path": name, "role": role, "bytes": used})
        if role == "skill":
            skills_roots.add(PurePosixPath(name).parent.parent.as_posix())
        if name in requested:
            excerpt = "".join(text.splitlines(keepends=True)[:MAX_EXCERPT_LINES])[:MAX_EXCERPT_CHARS]
            excerpts.append({"path": name, "text": excerpt, "truncated": len(excerpt) < len(text)})
    return {
        "schema": 1, "mode": "git" if git is not None else "directory",
        "truncated": truncated, "files": files, "skills_roots": sorted(skills_roots),
        "omitted": dict(sorted(omitted.items())), "evidence": excerpts,
        "evidence_unavailable": len(requested) - len(excerpts),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--evidence", action="append", default=[], metavar="PROJECT_PATH")
    args = parser.parse_args()
    try:
        report = inventory(args.project, args.evidence)
    except InventoryError as error:
        parser.exit(2, f"{error}.\n")
    except OSError:
        parser.exit(2, "Could not safely open the selected project.\n")
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
