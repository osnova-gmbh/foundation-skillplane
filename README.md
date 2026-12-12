# Foundation Skillplane

Foundation is a standalone library for making agent skills and preparing or
assessing Cogit resident agents.

## What to ask for

| Ask your agent | Result |
| --- | --- |
| “Use Foundation to make a standalone skill repository for our support playbooks.” | A new local folder with validated skill folders, a README, and packaging for the hosts you choose. |
| “Use Project Skills to scan this repository and make a skill for its release checks.” | Evidence from the project and a skill in its existing skill package, or in `.agents/skills/` with a `.claude/skills` link when there is no package yet. |
| “Use Spec Agent to define a Cogit agent from this brief.” | A specification that states the workflow, scope, contracts and acceptance criteria. |
| “Use Bootstrap Cogit Agent to prepare a build handoff from this spec.” | A portable specification and execution skill. The bootstrap can also build an agent when asked to execute the handoff. |
| “Use Evaluate Cogit Agent to check whether this resident agent is ready.” | Findings grounded in the specification, implementation, and actual test and runtime evidence. |

Start with [Foundation](plugins/foundation/skills/foundation/SKILL.md) to create
or improve a skill. Use [Project Skills](plugins/foundation/skills/project-skills/SKILL.md)
for an existing project. The Cogit workflows are
[Spec Agent](plugins/foundation/skills/spec-agent/SKILL.md),
[Bootstrap Cogit Agent](plugins/foundation/skills/bootstrap-cogit-agent/SKILL.md),
and [Evaluate Cogit Agent](plugins/foundation/skills/evaluate-cogit-agent/SKILL.md).

## Local use

You can point your assistant at a `SKILL.md` in this checkout. For repeated
use in Codex, add this checkout as a local marketplace and choose
**Foundation Skillplane** in Plugins.

```powershell
codex plugin marketplace add (Get-Location).Path
```

The Claude and Cursor marketplaces point to the same
`plugins/foundation/skills/` package. Portable Agent Skills hosts can consume
the individual skill folders. The authoring and project workflows use local
files, Python and Git. The Cogit workflows inspect the target agent's authorized
CLI and service contracts as needed.

## Skills for Claude Code, Codex and Pi

Skills that Foundation adds to a project go in `.agents/skills/<name>/`.
Codex and Pi read that folder. Claude Code reads `.claude/skills`, which
Foundation adds as a link to it, with helpers to repair the link on Windows
and POSIX checkouts.

| Host | Invoke | Note |
| --- | --- | --- |
| Claude Code | Skill tool or `/<name>` | Needs the `.claude/skills` link. |
| Codex | `$<name>` | |
| Pi | `/skill:<name>` | Loads `.agents/skills` only in a trusted project (`pi -a` or accept the prompt). |

See the [host guide](plugins/foundation/skills/foundation/references/hosts.md)
and the [link helpers](plugins/foundation/skills/foundation/assets/links/).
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

This runs offline packaging checks, validates the skills and their evaluation
fixtures, and runs the scanner and scaffolding regression tests. A fixture
check is separate from an assistant actually using the skill and from live
tests of a Cogit resident agent.

See [source provenance](docs/PROVENANCE.md) for the relationship to Core
Skillplane and Cogit CLI, and [validation](docs/VALIDATION.md) for the checks
that ran.
