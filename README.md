# foundation.skillplane

Foundation is a standalone library for authoring agent skills, with Python
validation and evaluation tooling.

## What to ask for

| Ask your agent | Result |
| --- | --- |
| “Use Foundation to make a standalone skill repository for our support playbooks.” | A new local folder with validated skill folders, a README, and packaging for the hosts you choose. |
| “Use Project Skills to scan this repository and make a skill for its release checks.” | Evidence from the project and a skill in its existing skill package, or in `skills/`, installed with the Skills CLI, when there is no package yet. |

Start with [Foundation](plugins/foundation/skills/foundation/SKILL.md) to create
or improve a skill. Use [Project Skills](plugins/foundation/skills/project-skills/SKILL.md)
for an existing project.

## Local use

You can point your assistant at a `SKILL.md` in this checkout. For repeated
use in Codex, add this checkout as a local marketplace and choose
**foundation.skillplane** in Plugins.

```powershell
codex plugin marketplace add (Get-Location).Path
```

The Claude and Cursor marketplaces point to the same
`plugins/foundation/skills/` package. Portable Agent Skills hosts can consume
the individual skill folders. The authoring and project workflows use local
files, Python and Git.

## Skills for Claude Code, Codex and Pi

Skills that Foundation adds to a project are authored in a tracked
`skills/<name>/` folder and installed with the universal Skills CLI:

```sh
npx --yes skills add ./skills -s '*' -a claude-code -a codex -a pi -y
```

The CLI copies them to `.agents/skills/`, which Codex and Pi read, and links
them into `.claude/skills/` for Claude Code. Both folders are git-ignored;
`skills-lock.json` is committed. Use `-g` to install for every project.
Start a new agent session after installing.

| Host | Invoke | Note |
| --- | --- | --- |
| Claude Code | Skill tool or `/<name>` | Reads `.claude/skills`. |
| Codex | `$<name>` | |
| Pi | `/skill:<name>` | Loads `.agents/skills` only in a trusted project (`pi -a` or accept the prompt). |

See the [host guide](plugins/foundation/skills/foundation/references/hosts.md).
Standalone repositories that Foundation scaffolds keep the plugin layout under
`skills/`.

If you already have complete skill folders, the
[scaffolder](plugins/foundation/skills/foundation/scripts/scaffold.py)
packages them directly. Run it with `--help` for host options. The
[project inventory command](plugins/foundation/skills/project-skills/scripts/inventory.py)
prints a read-only view of a project and points the author to its existing
skill folders.

## Verify

```powershell
python tooling/check.py
```

This runs offline packaging checks, validates both skills and their evaluation
fixtures, and runs all bundled tooling, scanner and scaffolding regression
tests. Fixture validation is separate from an assistant actually using a skill.

## License

Licensed under the [MIT License](LICENSE). Copyright (c) 2026 OSNOVA GmbH.
