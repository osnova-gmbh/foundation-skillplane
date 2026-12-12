---
name: spec-agent
description: Define or revise a Cogit resident-agent specification from a business brief and component contracts. Use when the user asks to spec an agent, define a Cogit agent, or prepare an agent implementation specification before bootstrap and development.
---

# Spec Agent

Define the business behavior and Cogit component contract for one resident
agent. Produce a self-contained specification that a coding agent can use in
a new standalone repository. Specifying alone does not clone a template, start
services, implement code or create tickets.

Broader product scope and single-feature specifications are separate tasks.
Use the supplied agent brief directly when it settles the agent behavior.
Use `bootstrap-cogit-agent` for separately requested execution or a portable
implementation handoff. Use `evaluate-cogit-agent` to assess an existing
implementation and its receipts.

## Work

1. Read the request, applicable repository guidance, settled scope and the
   smallest useful component evidence. Preserve the latest user decisions and
   identify superseded material. Code shows current capability; it does not
   add requirements to the business brief.
2. Establish the objective, users, operating environment, main journey,
   required outputs and phase boundary. Separate confirmed decisions,
   component observations, routine defaults and material open questions.
3. Inspect the accessible Cogit repositories at recorded revisions. Use the
   official [template](https://github.com/osnova-gmbh/cogit-agent-template),
   [SDK](https://github.com/osnova-gmbh/cogit-agent-sdk),
   [Runtime](https://github.com/osnova-gmbh/cogit-runtime) and
   [agent.db](https://github.com/osnova-gmbh/agent-db) contracts; reuse
   [library](https://github.com/osnova-gmbh/cogit-library) capabilities only when
   an actual compatible package fits. Apply the identity and ownership rules
   in the [agent contract guide](references/agent-contract.md) and verify
   them against the selected component releases. Inspect manifests, typed
   actions, client/API schemas and supported setup. When using Cogit CLI,
   verify its installed contracts for the chosen profile.
4. Carry the execution brief into the specification: destination/parent,
   owner/visibility, existing lineage, authorized local setup and intended
   completion point. Apply explicit choices first. For official OSNOVA agents,
   default to `osnova-gmbh`, private visibility and publisher `osnova` unless
   directed otherwise. Derive routine slug/package/class values from the
   agreed name. Stable-key allocation and service setup belong to bootstrap;
   unallocated database UUIDs are not unanswered business requirements.
5. Ask only for consequential business or operating choices that cannot be
   resolved from the request and evidence. Reuse prior authorization instead
   of asking again for local repository/service setup. Draft independent
   sections while required answers are pending. Missing publication details
   or provider secrets do not prevent specifying the local workflow; mark the
   exact affected operation and input without inventing credentials.
6. Write the applicable sections in
   [agent-contract.md](references/agent-contract.md). Define typed actions,
   retained state, data ownership, permissions, failure/recovery behavior,
   model/tool responsibilities and the actual user-to-agent bridge. Explain
   the Cogit bindings sufficiently for implementation, leaving file choices,
   task allocation and command sequencing to planning.
7. Give completion criteria stable IDs and observable outcomes, including
   important negative cases. Specify real target-profile evidence for
   authentication, persistence/restart, integrations and generated artifacts.
   A template smoke test or mocked service does not establish the full agent.
8. Check agreement between the business journey, actions, state, dependencies,
   scope and evidence. A required service is implementation work, not a user
   prerequisite unless the brief explicitly makes it one. Keep independent
   work possible while a particular integration remains unavailable. Preserve
   component invariants without expanding a local MVP into cloud deployment,
   new tenancy, user administration or a platform hardening program.

## Output and handoff

Update an existing authoritative agent specification when possible. Use the
user's requested path or existing repository convention; otherwise save
`docs/specs/<agent-slug>/SPEC.md`. For a portable bootstrap bundle,
`IMPLEMENTATION-SPEC.md` is also appropriate. Present the specification in
chat when there is no requested filesystem destination or repository.

Include status, date, source references, selected component revisions and any
material open decisions. A `ready` specification has settled behavior and
scope. Routine future key/UUID allocation, local setup and exact compatible
dependency pin selection may remain implementation tasks; they do not make
the spec `draft`. An unresolved choice that changes behavior or makes the
target operating profile uncertain does. Identify linked plans/tests that
need reconciliation after a revision; do not create competing authoritative
copies.

Use [evaluation.md](references/evaluation.md) to check representative scope,
identity and handoff cases; distinguish structural checks from exercised
agent behavior.

The handoff to `bootstrap-cogit-agent` contains the business contract, identity
allocation rules, component bindings, scope, setup assignment and evidence.
Create a project execution skill or path-only pointer only when requested;
use the bootstrap skill's preparation workflow for those artifacts. Report
what is specified, assumptions and concrete unresolved inputs. A finished
specification is not an implemented agent.
