"""Check the local Foundation plugin manifests and their skill resources."""

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "./plugins/foundation"
MARKDOWN_LINK = re.compile(r"\]\(([^)\s]+)\)")
VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def catalog_entry(root: Path, filename: str) -> tuple[dict, dict]:
    catalog = load(root / filename)
    plugins = catalog["plugins"]
    if catalog["name"] != "foundation-skillplane" or len(plugins) != 1:
        raise ValueError(f"{filename} must list one Foundation Skillplane plugin")
    return catalog, plugins[0]


def validate_manifests(root: Path) -> None:
    plugin = root / SOURCE
    portable = load(plugin / "plugin.json")
    claude = load(plugin / ".claude-plugin/plugin.json")
    _, claude_entry = catalog_entry(root, ".claude-plugin/marketplace.json")
    cursor, cursor_entry = catalog_entry(root, ".cursor-plugin/marketplace.json")
    _, codex = catalog_entry(root, ".agents/plugins/marketplace.json")
    keys = ("name", "version", "description")
    identity = tuple(portable[key] for key in keys)
    if identity[0] != "foundation" or not VERSION.fullmatch(identity[1]) or not identity[2].strip():
        raise ValueError("Portable plugin identity is invalid")
    for manifest in (claude, claude_entry, cursor_entry):
        if tuple(manifest[key] for key in keys) != identity:
            raise ValueError("Plugin names, descriptions and versions must agree")
    if any(entry["source"] != SOURCE for entry in (claude_entry, cursor_entry)):
        raise ValueError("Marketplace entries must use the local Foundation plugin")
    if cursor["metadata"]["version"] != identity[1]:
        raise ValueError("Cursor marketplace version differs from Foundation")
    if codex["name"] != identity[0] or codex["source"] != {"source": "local", "path": SOURCE}:
        raise ValueError("Codex marketplace must use the local Foundation plugin")


def validate_resources(root: Path) -> int:
    skills = root / SOURCE / "skills"
    folders = sorted(path for path in skills.iterdir() if path.is_dir())
    if not folders:
        raise ValueError("Foundation package contains no skills")
    for folder in folders:
        files = [folder / "SKILL.md", *sorted((folder / "references").glob("*.md"))]
        for file in files:
            for link in MARKDOWN_LINK.findall(file.read_text(encoding="utf-8")):
                target = link.split("#", 1)[0]
                if target and ":" not in target:
                    resolved = (file.parent / target).resolve()
                    if not resolved.is_relative_to(root) or not resolved.exists():
                        raise ValueError(f"Missing packaged resource {target!r} in {file.relative_to(root)}")
    return len(folders)


def main() -> int:
    try:
        validate_manifests(ROOT)
        count = validate_resources(ROOT)
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(f"Foundation package: {error}", file=sys.stderr)
        return 1
    print(f"Foundation plugin manifests agree and {count} skills have reachable resources.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
