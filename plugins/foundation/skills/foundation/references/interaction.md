# Interaction and intro modes

Shared by every Foundation mode.
Resolve these paths relative to the `foundation` skill folder, not the user's
working directory.

## Resolve mode once per invocation

Use this precedence:

1. The current user's explicit `intro=on` or `intro=off`, including a clear
   natural-language equivalent. If values conflict, use the latest unambiguous
   correction; ask only if the conflict remains unresolved.
2. A parent handoff's resolved mode. When `library` mode builds a child skill
   it passes `intro=off` with `onboarding_handled=true` after handling its own
   introduction.
3. A confirmed setting in the current user's explicitly selected profile,
   within its recorded scope. Do not search unrelated users' or global files.
4. If onboarding already happened in this conversation for this authoring
   task, use `intro=off`.
5. Otherwise the configured `intro` default applies: `auto` means `intro=on`
   for a first encounter. Announce the chosen mode briefly; do not ask the user
   to choose a mode before proceeding.

An existing skill folder is not proof that this user has been onboarded.
Neither mode requires a configuration file. Invalid explicit values need one
concise correction; do not silently reinterpret them or start a questionnaire.

## intro=on — guided, not bureaucratic

Give a short introduction: a skill is a reusable workflow with a clear trigger,
inputs, procedure, output, and boundaries; a repository groups related skills
and, when distributed, carries manifests, validators, and CI. Explain the next
small deliverable and that `intro=off` skips future guidance.

Reuse everything the conversation and selected profile already establish.
Ask at most three high-information questions in one batch, only for missing
information that affects the result:

- What repeated job should this improve, and for whom?
- What does a good result look like? An accepted/rejected example is useful.
- Which tools, constraints, or decisions require approval?

If the brief is complete, give the introduction and build without questions.
If the user cannot describe a style preference, offer a small comparison, not
an exhaustive survey. Do not collect biography or unrelated personal data.
Do not impose another onboarding gate when the user has asked you to build.

## intro=off — execute from context

Skip the tutorial, preference survey, and previously answered questions.
Summarize the inferred contract and assumptions in a few lines, then build.
Use reversible defaults for non-blocking gaps and label them as assumptions.
Ask only a blocking question about scope, destination, correctness, or authority
when proceeding would otherwise be unsafe or materially wrong.

This mode does not skip discovery of relevant files, evaluations, required
approvals, or protection of existing work. It is not an autonomy escalation.

## Remembering the setting

Within this conversation, reuse the resolved mode; do not ask it again on every
skill. Persist a mode or preference only when the user asks to remember it or
has explicitly authorized profile updates. Use the selected profile and its
existing format, merge only the intended setting, and preserve unrelated data.
If no storage location or scope is established, ask once before writing it.
Keep personal profiles out of shared/published repositories unless explicitly
approved. Without persistence, do not claim the setting survives a new session.

The repository override file (`override` in `config.json`, default
`.foundation.json`) is for team defaults such as hosts, packaging, or
revision budget — not for personal preferences.

## Parent-to-child handoff (library → skill)

`library` mode supplies to each child `skill` build:

- `intro=off`, `onboarding_handled=true`;
- topic, intended user, target host, and explicit destination;
- the agreed single-skill contract and relevant confirmed preferences;
- unresolved assumptions, examples, evaluation criteria, and permission limits;
- existing dependency skills and the remaining revision budget.

The child consumes this context instead of interviewing the user again. A new
explicit user request for onboarding still takes precedence. If required
information is missing, return one focused blocker rather than restarting the
entire library discovery process. A child never starts a new `library` or
`repo` run.
