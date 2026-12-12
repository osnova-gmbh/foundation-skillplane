# Cogit repository bootstrap and ownership

Use this for execution or when authoring a project execution skill. Product
scope and deployment choices come from the supplied specification.

## Sources to inspect

| Component | Authoritative source and purpose |
| --- | --- |
| Template | [cogit-agent-template](https://github.com/osnova-gmbh/cogit-agent-template): skeleton, bootstrap script, manifest, package configuration, checks and inherited workflows. |
| SDK | [cogit-agent-sdk](https://github.com/osnova-gmbh/cogit-agent-sdk): portable types, lifecycle, actions/tools, model adapters and the single agent loop. |
| Runtime | [cogit-runtime](https://github.com/osnova-gmbh/cogit-runtime): composition, HTTP serving, authentication and persistence/worker adapters. |
| agent.db | [agent-db](https://github.com/osnova-gmbh/agent-db): governed definition identity and durable coordination; read its active build specification, API/client contract and release/setup instructions. |
| Optional capabilities | [cogit-library](https://github.com/osnova-gmbh/cogit-library): reuse an actual compatible package/asset; a proposed package is not a published dependency. |
| Optional product interface | [Cogit CLI](https://github.com/osnova-gmbh/cogit-cli): inspect the installed version's commands and contracts if using it to scaffold, validate or operate the selected product profile. |

Resolve default branches and record immutable revisions. Apply the identity
rules below with the selected component contract and current product guidance.

## Resolve routine setup without another permission round

Use explicit user/spec values first, then an existing assigned repository's
configuration. For an official OSNOVA definition without another owner choice,
use `osnova-gmbh`, private repository visibility and publisher key `osnova`.
Customer-owned publication needs the customer's chosen owner; keep building
locally if that publication detail is still missing.

Use the assigned empty destination as-is. Otherwise create a named child of
the requested parent; if no location was given, use the current workspace when
empty or a new child there. Derive the display name, slug and Python identifiers
from the product brief using the template's validated conventions. Allocate a
new stable key once from the selected AgentDB contract if none is assigned.
These routine allocations are bootstrap work, not unanswered business choices.

A requested local build includes project dependencies, setup/start scripts,
fresh project-local service state and ignored local development configuration
for the chosen profile. Generate project-local development keys as needed.
Use a supplied external service only within the task's authority; never treat
an existing production instance or unrelated database as disposable setup.
When the user selects an existing AgentDB installation, inspect its supported
contract and add only the required agent, tenant and related records through
its administration APIs. Apply requested table changes only through supported
schema mechanisms; do not write directly to protected `core` tables or recreate
the installation. When the user requests a new independent AgentDB setup,
provision its supported database, migrations and services alongside the agent,
then verify the required registration and Runtime integration. If the prompt
does not establish which installation to use, ask that narrow question before
doing work that depends on the answer.
Missing provider credentials or unavailable host facilities may prevent a
specific live operation; continue work that does not require them and report
that exact gap. Do not ask the user to preconfigure a local service the task
assigns you to set up.

## Definition identity

One repository represents one agent-definition lineage. A process, customer
installation or execution does not independently create a code repository.
The official naming rule is `agent-<stable-key>-<slug>`. Resolve the authorized
publisher and allocate the key once, unless this lineage has an assigned
identity. A similar existing agent is not permission to reuse its key.

Distinguish repository name, display label, Python distribution/package/class,
Runtime manifest ID, external publisher/stable-key pair and AgentDB-returned
UUIDs. Validate key encoding and uniqueness against the selected API;
historical examples do not override its current schema. Never weaken validation
or invent a UUID to make bootstrap proceed.

Allocate and persist a contract-valid stable key locally when the lineage
needs one. Bootstrap the repository with that key; a running registry is not
required to begin. Verify uniqueness and obtain database UUIDs during actual
registration. Record registration as pending until then.

Use supported AgentDB administration/bootstrap APIs to resolve the governed
publisher and definition. Record returned IDs. Create versions, installations
and other records only when required by the specified profile, with real
source/manifest commitments and supported credentials. Renaming a template
does not also register it with AgentDB.

Use manifest fields supported by the selected SDK. Informational `metadata`
may record external identity when dedicated fields are absent, but confers no
authority. Do not invent top-level fields. An unavailable registry is a setup
gap, not permission to create shadow canonical identity tables.

## Destination and template

Inspect the destination. For a nonempty parent folder, create the correctly
named child repository there. For a truly empty directory, clone the official
template there at a recorded revision. If Git metadata or handoff documents
already exist, clone into task-owned staging and copy reviewed template files,
excluding `.git`, credentials and local state. Preserve the destination's
remote/history and supplied documents.

If the assigned agent is already bootstrapped, inspect and continue it. Do not
run the one-time rename script again, replace its source with the template or
create a second lineage. The local folder name may differ from the remote name.

When publication is requested, give the new agent its own authorized remote.
A remote is not required for local development. Rename a cloned template
`origin` to a read-only reference before assigning the destination remote;
keep the template read-only. The agent is a standalone repository.

Inspect `bootstrap.py` and run its supported arguments. The observed bootstrap
accepts `--package`, `--agent-id`, `--agent-name` and `--class-name`; recheck at
the selected revision. Review imports, distribution name, wheel inclusion,
entry points, manifest, fixtures and docs after renaming. Replace synthetic
domain behavior with the specified behavior.

Before publishing, inspect inherited workflows and remove parent dispatch or
deployment behavior outside this project's scope. Keep applicable checks;
template production examples do not authorize a deployment program.

## Standalone dependencies and service profile

Use compatible immutable package/wheel releases or exact source commits and a
committed lock. Inspect template `tool.uv.sources` and check/build scripts for
sibling editable paths. Replace monorepo assumptions in the generated agent;
prove a clean clone installs and runs without the umbrella or siblings. Do not
publish unrelated dependency work as part of that fix.

Use AgentDB's authoritative client matching the selected API. Familiar names
or old Cogit rehearsal clients are not compatibility evidence. Verify
SDK/Runtime/client/service contracts when selecting pins and a profile. Set up
the specified local services within the implementation assignment and verify
them with a small real integration during the build. Do not require the user
to supply a running local registry before planning or implementing independent
domain behavior. Real integration is required before claiming the complete
workflow works.

AgentDB is a separate service, not simply a Python module or stock PostgreSQL
container. Prefer its supported packaging. When building from source, document
actual Node/package-manager/database prerequisites. Distinguish a PostgreSQL-
only Compose profile from a complete service bundle. Do not claim readiness
from fake-backed contracts.

Read deferrals at their stated scope. For example, a deferral of per-tenant
domain schemas or tenant module execution does not defer the AgentDB `core`
schema, migrations, tenant records or agent registration when the selected
profile requires them. If a requested table or API is unsupported, identify
that exact unmet requirement and continue independent setup work. An unresolved
gap keeps the dependent outcome incomplete; it does not change the user's
requested completion point or justify omitting other supported components.

Verify the requested authentication and durable persistence. For a Runtime
static-key profile, the observed `COGIT_DEV_MODE=1` bypasses key checks; a
development-mode smoke test cannot prove authenticated operation. For an
AgentDB Runtime profile, check whether that release rejects simultaneous
Runtime `DATABASE_URL`. Separate domain storage settings from canonical Runtime
persistence when needed. A missing local adapter does not authorize SSO, cloud
infrastructure or a second canonical state store.

## Ownership and completion

- SDK owns portable contracts and the one model/tool loop.
- Runtime owns hosting, execution, auth enforcement and adaptation.
- AgentDB owns protected identity, core state and durable coordination.
- The agent owns domain behavior, prompts, actions, tests and assets. Domain
  storage belongs only in the location/profile authorized by its specification.
- The library supplies optional reusable capabilities, not a second Runtime.

Preserve reused invariants even when the product excludes new tenancy or user
management. Keep privileged credentials out of user skills and fixtures.
Generic upstream defects belong to separate owner-repository changes; report
the smallest reproducer and decision rather than absorbing a platform program
into the agent scope.

Try supported configuration, compatible pins and adapters within agent
ownership before declaring an upstream blocker. An unresolved service/adapter
gap blocks its dependent operations, not every implementation assignment.
Continue independent work and identify the precise incomplete integration;
do not hide it behind fabricated IDs or claim a fake-backed run is real.

Demonstrate the actual dialogue/tool bridge, actions, persistence,
authentication, restart behavior and representative outputs required by the
specification. Echo fallback, canned outputs and template tests do not prove
domain functionality. Record missing customer inputs and capabilities without
fabricating completion or commercial commitments.
