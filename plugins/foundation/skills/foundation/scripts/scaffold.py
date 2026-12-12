"""Create a standalone local package from completed skill folders."""

import argparse
import fnmatch
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

SKILL = Path(__file__).resolve().parents[1]
TOOLING = SKILL / "assets" / "tooling"
sys.path.insert(0, str(TOOLING))
from validate_package import AGENT_PLUGIN_SCHEMA, MANIFESTS, SLUG, VERSION, validate

GENERATED = {
    ".cache", ".factory-local", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".venv",
    "__pycache__", "artifacts", "build", "dist", "node_modules",
}
CI = """name: Validate skills
on: [pull_request, push]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
      - uses: actions/setup-python@a26af69be951a213d495a4e4022e16d87065b
        with:
          python-version: '3.11'
      - run: python -m unittest discover -s tooling/tests
      - run: python tooling/validate_package.py .
"""


def _inspect(path: Path, denylist: list[str]) -> None:
    """Reject generated, secret-looking, linked, and non-file entries before copying."""
    attributes = path.lstat()
    if path.is_symlink() or getattr(attributes, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Linked source is not supported: {path}")
    name = path.name.casefold()
    if name == ".git" or name in GENERATED or any(
        fnmatch.fnmatchcase(name, pattern.casefold()) for pattern in denylist
    ):
        raise ValueError(f"Excluded source path: {path}")
    if stat.S_ISDIR(attributes.st_mode):
        for entry in sorted(path.iterdir()):
            _inspect(entry, denylist)
    elif not stat.S_ISREG(attributes.st_mode):
        raise ValueError(f"Unsupported source file type: {path}")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _tooling(root: Path) -> None:
    for name in ("new_skill.py", "validate_skill.py", "eval_skills.py", "validate_package.py"):
        shutil.copyfile(TOOLING / name, root / name)
    tests = root / "tests"
    tests.mkdir()
    for name in ("test_new_skill.py", "test_validate_skill.py", "test_eval_skills.py"):
        shutil.copyfile(TOOLING / "tests" / name, tests / name)


def _initialize_git(root: Path) -> None:
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    options = {"cwd": root, "env": env, "capture_output": True, "text": True, "timeout": 10}
    default = subprocess.run(["git", "config", "--get", "init.defaultBranch"], **options)
    if default.returncode not in (0, 1):
        raise ValueError("Git could not read the default branch")
    branch = default.stdout.strip() or "main"
    result = subprocess.run(
        ["git", "init", "--template=", f"--initial-branch={branch}"], **options,
    )
    if result.returncode:
        raise ValueError("Git could not initialize the local skill repository")


def _promote(root: Path, target: Path) -> None:
    if os.name == "nt":
        root.rename(target)
        return
    # POSIX rename can replace an empty directory. Claim the path exclusively
    # first so any empty directory we replace is our own.
    target.mkdir(mode=0o700)
    claimed = target.lstat()
    try:
        root.rename(target)
    except OSError:
        try:
            if os.path.samestat(target.lstat(), claimed):
                target.rmdir()
        except OSError:
            pass
        raise


def scaffold(args: argparse.Namespace) -> None:
    if not SLUG.fullmatch(args.name) or len(args.name) > 64:
        raise ValueError("Repository name must be kebab-case with at most 64 characters")
    if not args.description.strip() or not args.description.isprintable():
        raise ValueError("Description must be one nonempty line")
    defaults = json.loads((SKILL / "config.json").read_text(encoding="utf-8"))
    version = args.version if args.version is not None else defaults["repository"]["initialVersion"]
    if not VERSION.fullmatch(version):
        raise ValueError("Use a numeric major.minor.patch version")
    target = args.target.absolute()
    if target.exists() or target.is_symlink():
        raise ValueError(f"Choose a new destination. Target already exists: {target}")
    if not target.parent.is_dir() or target.parent.resolve() != target.parent:
        raise ValueError("Destination parent must be an existing canonical directory")
    denylist = defaults["secretDenylist"]
    sources = [source.absolute() for source in args.skill]
    if len({source.name.casefold() for source in sources}) != len(sources):
        raise ValueError("Skill folders must have distinct names")
    for source in sources:
        if not SLUG.fullmatch(source.name) or not source.is_dir() or source.resolve() != source:
            raise ValueError(f"Choose a canonical kebab-case skill directory: {source}")
        if target.is_relative_to(source):
            raise ValueError("Destination must be separate from every source skill")
        _inspect(source, denylist)

    with tempfile.TemporaryDirectory(prefix=".foundation-", dir=target.parent) as stage:
        root = Path(stage) / "package"
        root.mkdir()
        skills = root / "skills"
        skills.mkdir()
        for source in sorted(sources):
            shutil.copytree(source, skills / source.name)
        tooling = root / "tooling"
        tooling.mkdir()
        _tooling(tooling)
        inventory = "\n".join(f"- [{source.name}](skills/{source.name}/SKILL.md)" for source in sorted(sources))
        _write(root / "README.md", (
            f"# {args.name}\n\n{args.description}\n\n## Skills\n\n{inventory}\n\n"
            "## Verify locally\n\n"
            "```sh\npython -m unittest discover -s tooling/tests\n"
            "python tooling/validate_package.py .\n```\n"
        ))
        _write(root / ".gitignore", "\n".join([*(f"{name}/" for name in sorted(GENERATED)), *denylist]) + "\n")
        identity = {"name": args.name, "description": args.description, "version": version}
        for host in sorted(set(args.host)):
            manifest = dict(identity)
            if host == "agent-plugins":
                manifest["$schema"] = AGENT_PLUGIN_SCHEMA
            elif host == "codex":
                manifest["skills"] = "./skills/"
            _write(root / MANIFESTS[host], json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        if args.ci:
            _write(root / ".github" / "workflows" / "skills.yml", CI)
        if validate(root):
            raise ValueError("Skill package validation failed before the destination was written")
        if args.init_git:
            _initialize_git(root)
        _promote(root, target)
    print(f"Created {target}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--description", required=True)
    parser.add_argument("--version")
    parser.add_argument("--skill", type=Path, action="append", required=True)
    parser.add_argument("--host", choices=tuple(MANIFESTS), action="append", default=[])
    parser.add_argument("--ci", action="store_true", help="Add a validation-only GitHub Actions workflow")
    parser.add_argument("--init-git", action="store_true", help="Initialize a local Git repository")
    try:
        scaffold(parser.parse_args(argv))
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Foundation: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
