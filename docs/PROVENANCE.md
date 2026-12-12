# Source provenance

Foundation Skillplane is a separate distribution built from the active
`plugins/core/skills/` tree of
[Core Skillplane](https://github.com/osnova-gmbh/core-skillplane) at
`3075b2c3723659438aae6bd5647fbee8128461b2`. The source revision and original
authors remain recorded in that repository. The Core archive served as
provenance and the active committed skills served as extraction sources.

| Material | Source and adaptation |
| --- | --- |
| Foundation | `plugins/core/skills/foundation/` at the Core revision above. Retains skill, library, repository and improvement workflows. Adds project-mode routing, local scaffolding and Foundation-owned packaging. |
| Bootstrap Cogit Agent and Spec Agent | Same Core revision, from the corresponding active skill folders. Keep the Cogit handoff and product contract procedures. General planning and validation guidance works locally, with optional specialist workflows when available. |
| Project Skills | New skill and scanner for grounding an embedded skill in the host project's code, prompts, configuration and docs. |
| Evaluate Cogit Agent | New evaluation workflow informed by Cogit CLI's bundled `cogit-develop` and `cogit-operate` skills, evaluation fixtures and runtime commands. |
| Package | Adapts Core's separate plugin and marketplace layout. Cogit CLI's per-skill `SKILL.md`, `references/` and `evals.yaml` structure informed the portable folder layout. |

Cogit CLI was inspected at `52edf3843040eafd698a288c57deb42dd95a059d`
in `C:/cogit/cogit-core/cogit-cli`. Its `skills list`, `skills show`, and
`skills install` commands are a reference for how one distribution ships its
own skills. Foundation publishes its own manifests and uses its own scaffolder.

Core's source tree and existing worktree edits were preserved. Source package
metadata did not provide a tracked root license. This extraction records
provenance and makes no additional licensing claim.
