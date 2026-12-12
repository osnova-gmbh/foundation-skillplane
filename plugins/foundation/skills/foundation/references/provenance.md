# Foundation provenance

The active Core Skillplane source is
`plugins/core/skills/foundation/` at commit
`3075b2c3723659438aae6bd5647fbee8128461b2`. Core previously extracted its
active plugin from Osnova Skillplane at
`cbe1c474228e18ae125630ab0de8a08a9eeb1e52`.
[Core Skillplane source](https://github.com/osnova-gmbh/core-skillplane/tree/3075b2c3723659438aae6bd5647fbee8128461b2/plugins/core/skills/foundation)

The installed Foundation entrypoint, configuration, behavioral cases and
interaction, learning and evaluation guides matched the committed active
source after line-ending normalization. This extraction used committed Git
blobs as the copy source. The original entrypoint's SHA-256 was
`4e91cc1fa450279a4181a953b6bb2053070266046b9f683ebc1a269703a45a0b`.

- **Prompt and documentation.** The original single-skill, library,
  standalone repository and improvement modes carry forward. The new project
  mode routes to the bundled sibling. The standalone guide and affected
  fixtures describe the current local scaffolder.
- **Code.** The reusable skill validator, single-skill scaffold, evaluation
  runner and their fixtures came from the active source. The scaffold now
  defaults to `skills/`. The new standalone scaffolder and package validator
  replace the Core-specific template stack.
- **Configuration.** The override now uses `.foundation.json`. Standalone
  packages use portable skills by default, with host manifests and CI selected
  separately. Inherited organizational contacts, CODEOWNERS and Factory CI
  are outside the extracted package.

## Cross-host project skills

Project-local skills default to `.agents/skills/`, with a `.claude/skills`
link for Claude Code. The layout, host behavior and link helper follow a
local verification on Windows in the `printerfuck` project at commits
`63db95a` and `21ff463`, where Codex `exec`, trusted Pi and Claude Code
loaded the same `.agents/skills` folder.

- **Prompt and documentation.** `SKILL.md`, the host guide, the evaluation
  guide and the project-skills procedure name the new default, per-host
  invocation, Pi's trust requirement and content-based discovery checks.
- **Code.** `assets/links/link-skills.cmd` is that project's tested
  `link-skills.cmd` with an extended header. `link-skills.sh` is a new POSIX
  equivalent. The project inventory also recognizes `.claude/skills` as a
  skill root.
- **Configuration.** `config.json` gains `project.skillRoot`,
  `project.claudeLink` and `project.hosts`. Standalone `repo` packaging is
  unchanged.

The source has no tracked root license. This document records attribution
and source history without making a new licensing claim.
