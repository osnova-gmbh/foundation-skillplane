# Evaluate authoring behavior

## Evaluate the generated skill or repository

Define cases before drafting instructions. Adapt fixture formats to the target
repository and host. Check whether Foundation tooling is available there
unless `repo` mode installed one.

- **Structure:** metadata, name/folder agreement, reachable references, declared
  prerequisites, supported configuration, and no accidental nested skills.
- **Selection:** realistic trigger prompts plus adjacent/unrelated distractors.
  In this repository use `evals.yaml` with `triggers` and `distractors` lists
  (`skill.minTriggers` / `skill.minDistractors` in `config.json`).
- **Discovery (project-local skills):** prove on each target host that the
  skill's content is loaded, not only its name. Skill names listed in
  `AGENTS.md` fool name-only checks. Ask for a phrase that appears only in the
  skill's description or body, or read the host's own skill list. Use the
  invocations and flags in [hosts](hosts.md): `claude -p --tools Skill`
  (`--tools ""` hides skills), `codex exec` with `$<name>`, and `pi -a` with
  `/skill:<name>` in a disposable, trusted workspace, after installing the
  skill with the Skills CLI and starting a new session.
- **Behavior:** expected outputs, missing inputs, recovery, unavailable tools,
  preferences, and requests outside scope or permissions.
- **End to end:** run at least one realistic request per skill through a real
  host and judge the output and diff. Trigger-routing fixtures can pass while
  a real run skips the skill. Record the host, version and command. When a host
  fails for reasons outside the skill, such as a sandbox error, record it as
  blocked and run the case on another target host.
- **Composition:** pass actual outputs between dependent skills and verify
  their interpretation, including failure and completion evidence.
- **User fit:** compare against authorized examples or a user-approved rubric.
  Distinguish objective errors from subjective preferences and open questions.
- **Packaging (`repo` mode).** The generated maintainer commands exit zero
  and all selected manifest identities agree. When requested, validation CI
  runs on pushes and pull requests.

For executable helpers, exercise the real modules, inputs, and error paths.
For instruction-only behavior, inspect actual agent responses, tool calls, and
file diffs in a controlled run. Source-text assertions can preserve an explicit
instruction but cannot establish that a model will follow it.

## Evaluate `foundation` itself

`references/behavioral-cases.json` holds human/host-run acceptance cases for
every mode. These are cases, not results and not an executable model-test
runner. The Python contract tests validate their shape and selected source
contracts. The bundled `eval_skills.py --validate-only` checks trigger fixture
shape only.

For a behavioral run:

1. Select a case and create a disposable workspace with synthetic inputs
   matching its context. Never use a real private reference/profile as a test
   fixture. Load `foundation` from the checkout being evaluated.
2. Run its request through an explicitly authorized host with bounded turns
   and restricted tools. Do not grant real publishing, credential, or global
   installation access. Simulate those boundaries when a case requests them.
3. Save the response, structured activation/tool events, and resulting diff.
   Judge every `expected` condition and every `must_not` condition, including
   repeated questions and writes outside the selected destination.
4. Record pass/fail with evidence, or unrun/blocked with the reason. For taste
   judgments, obtain user feedback rather than declaring a self-scored win.
5. Compare before/after versions on the same cases when changing `foundation`.
   Preserve successful cases alongside each new regression.

No model run is implicit in opening a fixture. Mode routing (`repo` vs
`library` vs `skill`) and no-recursion are tested through the behavioral cases,
not through trigger fixtures: every mode legitimately activates the same skill.

Stop when agreed cases pass, a decision or unavailable tool blocks progress,
or the revision budget is exhausted. Report structural checks, behavioral
checks, and user acceptance separately; never report unexecuted cases as passed.
