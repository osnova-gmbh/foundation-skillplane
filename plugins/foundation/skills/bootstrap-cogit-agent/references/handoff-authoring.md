# Author a portable implementation handoff

Read this when preparing files for a receiving coding agent. Preserve the
user's chosen locations and filenames. A practical default is:

```text
<proposal-or-handoff-directory>/
  IMPLEMENTATION-SPEC.md
  <project-execution-skill>/
    SKILL.md
```

The generated skill links to the supplied specification, using a relative
link when co-located and a clearly resolved supplied path otherwise. The
bootstrap skill provides the method. The generated skill specializes it for
the selected product. Do not require the receiving agent to
reconstruct decisions from an old chat or private proposal paths.

## Implementation specification

Write settled requirements, necessary implementation choices and material open
decisions. Reuse an adequate existing specification. Use the companion
`spec-agent` or the sections below for missing Cogit agent requirements.

- **Purpose and authority:** Business objective, intended users, source
  precedence, phase boundaries and what the receiving task is to implement.
- **Repository and identity:** Definition lineage, authorized owner, display
  name, product slug, Python package/class/distribution, manifest ID and
  canonical external/AgentDB identities. Unallocated values remain explicit;
  never fabricate a database UUID or customer repository owner.
- **Execution brief:** Carry over the resolved parent/destination paths,
  owner/visibility, stopping point and local setup authority. State whether
  the receiving agent uses an existing authorized AgentDB installation or sets
  up a new independent one, which services/configuration it must create, and
  which inputs must actually come from the user. Leave the installation choice
  open only when the supplied information cannot resolve it; direct the
  receiver to ask that specific question. Reuse an existing assigned bootstrap
  instead of creating a duplicate.
- **Dependencies and architecture:** Template/SDK/Runtime/AgentDB/library
  sources, supported profile, persistence ownership, callable interfaces and
  prerequisites. Separate required components from optional reuse; explain
  necessary exceptions to the usual boundaries.
- **Behavior:** The complete journey, inputs/outputs, typed actions,
  validation, human decisions, retained state, errors and restart behavior.
- **Deliverables and limits:** Exactly what is delivered and excluded,
  including customer responsibilities. Preserve supplied estimates as
  estimates; do not infer prices or contractual acceptance.
- **Evidence:** Meaningful tests, real integration, representative outputs
  and what still needs customer material or a dependency capability.

Extract the current scope instead of copying every discussion or superseded
proposal. Product examples must not add reference deliverables, providers,
formats or phases.

Verify operational claims against component code/contracts. A Compose example
may contain only PostgreSQL, a flag may bypass authentication, or a client may
be provisional. Record those distinctions and the smallest compatibility
decision. A fixture-backed demo does not prove the target profile usable.

Do not turn service readiness or integration evidence into a blanket gate
before development. Plan local setup as implementation work, allow independent
domain work alongside it, and require real integration for functional
completion. Keep external publication prerequisites separate from local build
requirements. Pending registration uses a real locally allocated stable key
and explicit pending status, never fabricated database UUIDs.
Name each genuinely missing input and defer only the operations that depend on
it. Record unsupported requested capabilities as unmet requirements. Do not
turn a narrow component deferral into a smaller project scope or describe
unfinished required integration as a completed local profile.

## Project execution skill

Use YAML frontmatter with a lowercase hyphenated `name`, matching its folder,
and a specific trigger-bearing `description`. Keep one top-level `SKILL.md`;
supporting documents use other filenames.

The body must let the receiving agent:

1. Find and read the implementation specification.
2. Use the supplied destination, owner/visibility, setup authority and
   completion point without reconstructing the original chat; ask only for
   consequential facts that remain genuinely missing.
3. Locate authoritative Cogit sources and naming rules; record identity and
   dependency provenance.
4. Clone/adapt the template safely, including an initialized empty repository
   or a parent folder containing unrelated projects.
5. Establish compatible standalone dependencies and set up the specified
   profile as part of the build, alongside independent domain work.
6. Plan dependencies, assign independent work, implement, test, review
   security boundaries and publish only up to the authorized stopping point.
7. Demonstrate the actual product and report unfinished inputs truthfully.

Specialize routine defaults into concrete values where the brief permits.
When the user assigns this generated skill to build, its instructions should
start the assigned bootstrap and implementation without another permission
round for local repository/service setup. Distinguish this invocation from
merely authoring the files. An existing bootstrap is continued; a missing
remote or pending registration does not become a blanket stop condition.

Include the necessary guidance from `cogit-bootstrap.md` in the generated skill
or its own referenced files. Include the necessary planning and build procedure
so the bundle works on its own. Link canonical product repositories and use
available host tools. If the user limits operations to Cogit CLI, document the
supported product commands and hold only the exact steps that lack a public
CLI surface. Report any unavailable verification.

During preparation, describe the future workflow. Do not create execution
plans, tickets or implementation branches for the receiving repository unless
that planning was also requested.

## Optional pointer

The caller chooses the folder and filename. `init.md` is a convention, not a
universal default. Resolve its absolute path and verify the generated execution
skill exists before writing it. The payload is exactly that skill's absolute
file path, with at most a final newline.

The new repository may be a child of the intended parent; the pointer's parent
is not automatically the implementation directory. Keep that instruction in
the execution skill because the pointer carries no other context. The pointer
is a single-machine communication mechanism, not portable configuration or
authority to execute commands.

Verify pointer-to-skill and skill-to-specification resolution. Do not replace
another project's pointer just because it has the same conventional filename.
