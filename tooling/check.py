"""Run the Foundation Skillplane's offline maintainer checks."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = Path("plugins/foundation/skills")
FOUNDATION = SKILLS / "foundation"
ASSETS = FOUNDATION / "assets/tooling"


def main() -> int:
    checks = (
        ("tooling/validate_package.py",),
        (ASSETS / "validate_skill.py", SKILLS, "--require-evals"),
        (ASSETS / "eval_skills.py", SKILLS, "--validate-only"),
        ("-m", "unittest", "discover", "-s", ASSETS / "tests"),
        ("-m", "unittest", "discover", "-s", FOUNDATION / "scripts/tests"),
        ("-m", "unittest", "discover", "-s", SKILLS / "project-skills/tests"),
    )
    for arguments in checks:
        result = subprocess.run([sys.executable, *map(str, arguments)], cwd=ROOT, check=False)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
