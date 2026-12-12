"""Check a standalone skill package and any selected plugin manifests."""

import argparse
import json
from pathlib import Path
import re

import eval_skills
import validate_skill

SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")
AGENT_PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
MANIFESTS = {
    "agent-plugins": Path("plugin.json"),
    "claude-code": Path(".claude-plugin/plugin.json"),
    "codex": Path(".codex-plugin/plugin.json"),
    "cursor": Path(".cursor-plugin/plugin.json"),
}


def validate(root: Path) -> int:
    skills = root / "skills"
    if not skills.is_dir() or not any(path.is_dir() for path in skills.iterdir()):
        print("Package must contain at least one skill folder under skills/")
        return 1
    identities = set()
    for host, path in MANIFESTS.items():
        if not (root / path).exists():
            continue
        try:
            data = json.loads((root / path).read_text(encoding="utf-8"))
            identity = tuple(data[key] for key in ("name", "version", "description"))
            name, version, description = identity
            if (
                not isinstance(name, str) or not SLUG.fullmatch(name)
                or not isinstance(version, str) or not VERSION.fullmatch(version)
                or not isinstance(description, str) or not description.strip()
                or (host == "agent-plugins" and data.get("$schema") != AGENT_PLUGIN_SCHEMA)
                or (host == "codex" and data.get("skills") != "./skills/")
            ):
                raise ValueError("invalid identity, schema or skills path")
            identities.add(identity)
        except (ValueError, KeyError, TypeError, OSError) as error:
            print(f"{path}: {error}")
            return 1
    if len(identities) > 1:
        print("Plugin manifests disagree on name, version or description")
        return 1
    return validate_skill.main([str(skills), "--require-evals"]) or eval_skills.main(
        [str(skills), "--validate-only"],
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path.cwd())
    return validate(parser.parse_args().root)


if __name__ == "__main__":
    raise SystemExit(main())
