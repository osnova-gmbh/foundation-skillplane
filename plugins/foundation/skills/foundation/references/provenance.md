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

Project-local skills are authored in a tracked `skills/` source folder and
installed with the universal Skills CLI (`npx skills add`), following the
Core Skillplane pattern. A local verification on Windows in the
`printerfuck` project showed Skills CLI 1.10.1 copying the skills to
`.agents/skills` and linking them into `.claude/skills` without
administrator rights, after which Codex `exec`, trusted Pi and Claude Code
each quoted an installed skill's description. An earlier revision of this
branch shipped custom `.claude/skills` link helpers; they were removed in
favour of the CLI.

- **Prompt and documentation.** `SKILL.md`, the host guide, the evaluation
  guide and the project-skills procedure name the source folder, the CLI install, per-host
  invocation, Pi's trust requirement and content-based discovery checks.
- **Code.** The project inventory recognizes a tracked `.claude/skills` as
  a skill root and skips git-ignored installed copies.
- **Configuration.** `config.json` gains `project.sourceRoot`,
  `project.installCommand`, `project.installRoots` and `project.hosts`. Standalone `repo` packaging is
  unchanged.

The source has no tracked root license. This document records attribution
and source history without making a new licensing claim.
