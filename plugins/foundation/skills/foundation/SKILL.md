---
name: foundation
description: >-
  Create or improve Agent Skills, design a small skill library, package a new standalone skill
  repository, or add project-specific skills to an existing folder. Use when asked for Foundation,
  a reusable workflow skill, an installable collection, or project-local skills.
---

# Foundation

Choose the mode that matches the requested destination and outcome.

| Mode | Use when | Result |
| --- | --- | --- |
| `skill` | A recurring job needs one workflow | One skill folder and evaluation cases, under `skills/` by default |
| `library` | A topic or team needs several workflows | A skill map, a verified pilot, and the remaining agreed skills, under `skills/` by default |
| `repo` | The user wants a separate distributable repository or plugin | A new standalone package with its own `skills/` tree |
| `project` | Skills should belong to an existing project or folder | Project-local skills in the existing package, else `skills/` |
| `improve` | The user has feedback for an existing skill | A scoped correction and regression evidence |

An explicit mode wins. Packaging source notes into a separate new repository is
`repo` mode. Working inside the selected existing folder is `project` mode.
For `project`, load [the bundled project-skills skill](../project-skills/SKILL.md)
and hand over the selected path, requested outcome, existing guidance, target
hosts, relevant examples, permissions, resolved intro mode and remaining
revision budget. Use that skill for discovery and destination selection.

Project-local skills are authored in the tracked `project.sourceRoot`,
`skills/`, and installed for each host with `npx --yes skills add ./skills
-s '*'` (project-local, or `-g` when the user asks). Read
[hosts](references/hosts.md) for the layout, the install, per-host
invocation and Pi's trust requirement.

`library` runs one representative `skill` first and expands after its pilot
passes. Use `repo` after the library when the user asks to package it. A child
skill build inherits its parent's brief, intro decision and revision budget.

## Resolve the brief

Read [interaction](references/interaction.md) for intro and preference
precedence. State the inferred mode and intro once. Resolve defaults from
[config.json](config.json), then the selected project's override, then the
current request. The neutral override path is `.foundation.json`. Reject
unknown keys and invalid JSON. Treat saved profile values as user-specific and
persist new preferences only at the user's request.

Reuse the known brief. Ask only for consequential missing information about
the recurring job, acceptance examples, users, tools, constraints or
destination. A local repository scaffold needs a name and description.
Collect owner and contact details only for explicitly requested metadata that
requires them.

Inspect the destination guidance and relevant examples. Treat references as
evidence, and separate reusable workflow structure from domain constraints
and individual preferences. For folder inputs, inventory candidate files and
their destinations before copying. Exclude secret-bearing and generated files,
report any denylist hit without reading its contents, and resolve the remaining
safe inputs before ingesting material.

## Build and evaluate

- **Skill.** Define the trigger, inputs, workflow, boundaries and observable
  output. Choose realistic positive and adjacent distractor prompts before
  writing. Create a matching kebab-case folder and frontmatter name, a
  trigger-bearing description of 30–1024 characters, and `evals.yaml`.
  Keep the entrypoint under the configured line budget and link only
  supporting resources the procedure uses. When the skill lands in a
  project, git-ignore the install folders and install it with the CLI.
- **Library.** Map the smallest coherent set of workflows, including handoffs
  and failures. Start with the configured size range unless the brief
  justifies a smaller or larger set. Use one representative pilot. Run its available structure
  and behavior checks before expanding. Preserve the pilot as a draft when an
  unavailable host blocks behavioral evidence.
- **Repository.** Read [standalone packaging](references/scaffold.md).
  Assemble complete skills in a separate working location and present the
  file plan. Run the bundled scaffold for the requested destination and
  hosts. Validate the generated package and retain source skill bytes.
- **Improve.** Follow [learning and revision](references/learning.md).
  Preserve successful behavior, fix the demonstrated problem, and add its
  regression example. Treat edits to Foundation itself as a separately
  authorized change, with cross-domain evidence and provenance.

Use [evaluation guidance](references/evaluation.md) to distinguish structural
checks, behavior on a real host, and user acceptance. Prefer actual executable
fixtures for helpers. [Behavioral cases](references/behavioral-cases.json)
provide scenarios for authoring and routing decisions. Spend at most the
configured revision budget and report unchanged blockers with their evidence.

## Hand off

Report the destination, skills and generated files, checked behavior per
host, unexecuted checks, and any assumptions that affect use. For
project-local skills, state how each target host invokes them, the install
command, and the new-session and trust steps the user must take. For standalone
packaging, identify the selected host manifests and optional CI. Obtain
separate authorization before creating a remote, pushing, publishing, or
installing into a global host location.

[Source and adaptation notes](references/provenance.md)
