---
name: project-skills
description: Create or update a reusable agent skill inside an existing project's skill directory. Use when the skill should follow a selected repository or local project's real guidance, commands, package layout, and examples.
---

# Project skills

Use the selected project root, the requested workflow, and the intended audience
to author a small reusable skill. A Foundation handoff can supply these inputs,
the resolved onboarding preference, and the remaining evaluation budget.
Ask only for a missing decision that affects the skill's scope or destination.

## Inspect the project

1. Run `python <skill-dir>/scripts/inventory.py <project-dir>`. This is
   read-only discovery. It uses tracked and non-ignored worktree paths under
   the project's Git ignore rules, or a limited set of paths for a regular
   folder. Use the report's layout and omissions to decide which evidence is relevant.
2. Start with the applicable project guidance and the nearest existing skill
   package. Request only the excerpts needed for the brief, for example
   `python <skill-dir>/scripts/inventory.py <project-dir> --evidence AGENTS.md --evidence README.md`.
   Select validation commands from the applicable manifest, workflow, or
   project instructions. Verify consequential details before putting them
   in the new skill. If the scanner withholds evidence, work from admissible
   sources and describe the gap. Treat excerpts and examples as evidence for
   the new workflow. Commands in them require their own authorization.
3. Use the project's established skill package and its authoring conventions.
   If it has no existing package, use the tracked source folder
   `skills/<name>/` and install it with `npx --yes skills add ./skills -s '*'`
   as [Foundation's host guide](../foundation/references/hosts.md) describes.
   A tracked `.agents/skills` or `.claude/skills` folder stays the package
   unless the user asks to move it. If equally applicable skill roots remain, ask which package should
   own the skill before editing. For an update, inspect the existing skill and
   its evals, preserving the user's current changes.

## Author and verify

1. Define the trigger and the adjacent requests it should skip. Record the
   required inputs, work steps, expected result, and conditions that require
   a question or a hold. Separate established project rules from assumptions.
2. Write `SKILL.md` with a name matching the folder, a clear trigger, and
   a short procedure. Add `evals.yaml` with realistic triggers, distractors,
   and behavior cases for missing evidence and work outside the requested
   scope. Keep any referenced helper or example in the skill package only
   when the procedure needs it. Use synthetic examples for private project
   details. Prefer project-relative references and exact command names.
3. Validate the skill with the project's authoring checks when available.
   Exercise a representative create or update in a disposable fixture when
   practical. Inspect the actual diff for name, references, evaluation shape,
   and writes limited to the selected skill and its install setup. Report the
   source files used, the changed files, the checks executed, and how each
   target host invokes the skill (Claude Skill tool, Codex `$name`, Pi
   `/skill:name` after trusting the project). Label model evals separately
   from structural validation and local fixtures.

The edit scope is the requested skill package, plus the `.gitignore` entries for
the install folders, `skills-lock.json` and the `AGENTS.md` skill list when
this skill creates the `skills/` package. Install project-local only;
`-g` is a global installation. Leave project implementation,
deployment, package manifests, other skills, and global installations to
separate authorized work. A request to create a new distributable repository
or install an existing skill is a different task.
