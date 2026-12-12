# Cogit agent contract

Use the sections that change implementation decisions. Scale the document to
the assigned agent; this is a coverage guide, not a requirement for a long
document. Put business purpose and workflow before deployment mechanics.

## Business purpose and workflow

State the problem, actors, value, entry point and phase boundary. Describe the
journey from supplied sources/requests through agent actions and human
decisions to retained results. Explain uncertainty, correction and ordinary
restart where relevant. Preserve customer responsibilities and agreed
reference deliverables; an illustrative process does not increase the scope.

## Execution brief and identity

Carry over destination/parent paths, repository owner/visibility, existing
bootstrap or lineage, authorized setup work and the requested stopping point.
Separate local implementation from GitHub publication and hosted deployment.
The receiving agent must not need the original chat to recover these choices.

Record or define allocation rules for:

| Identity | Meaning |
| --- | --- |
| Display name and slug | Product label and readable identifier. |
| Publisher and stable key | External definition lineage; allocate the key once against the selected contract and retain it. |
| Repository | `agent-<stable-key>-<slug>` for that lineage, separate from the template and framework repositories. |
| Python distribution/package/class | Installable code and entry point; names follow current template validation. |
| Manifest ID and version | Runtime descriptor and version values supported by the selected SDK. |
| AgentDB UUIDs | Service-returned definition/version/installation IDs when required; leave unallocated values explicit. |
| Additional repositories | Skills/assets repositories only when included in the brief; state the agreed count and role. |

Read the current API schema before choosing key encoding. A historical
underscore example may be incompatible with a later API. Do not fabricate
UUIDs, weaken validation, reuse an unrelated definition or treat metadata as
publication authority. Local key allocation can precede live registration.

## Cogit bindings and interfaces

Record authoritative sources/revisions and intended roles:

- Template: starting skeleton and bootstrap conventions.
- SDK: agent lifecycle/types, typed actions/tools and the single model loop.
- Runtime: composition, serving, authentication and execution/persistence adapters.
- AgentDB: canonical identity and the selected supported durable coordination.
- Agent: domain behavior, prompts, deterministic validation, schema and assets.
- Library: optional existing reusable capabilities with verified compatibility.

For each important action describe inputs, output/artifact contract, retained
effects, relevant preconditions, human decisions and error behavior. Distinguish
model reasoning from deterministic checks and external tool effects. Specify
provider/model requirements only to the extent the brief settles them; product
UI model labels are not necessarily API model identifiers.

Explain the actual dialogue/tool bridge and what access it needs. A skill
document alone does not prove the selected user application can call an API
or read a local file. Identify the smallest supported integration in scope.

## Data and operating profile

Describe durable sources, records, revisions and artifacts, their ownership,
relationships and lifecycle. State which component owns core state and where
domain data belongs. Domain SQL, when part of the selected profile, stays
within the agent-owned schema; it does not replace protected AgentDB tables.

Explain the chosen local/hosted profile, authentication, secret inputs,
persistence and ordinary restart. Local service setup can be assigned to the
receiving agent; a running service is not a prerequisite for independent
development. Record real client/API/Runtime compatibility decisions and exact
gaps. Reused internal tenancy/RLS does not imply a new tenant-management product.

## Scope, deliverables and evidence

List delivered behavior/assets and exclusions as concrete items. Include
setup/documentation only at the agreed operating level. Preserve supplied
commercial estimates as estimates; do not invent a fixed price or contractual
acceptance gate.

Give each completion criterion a stable ID with a trigger and observable
outcome. Name the real environment/input needed when unit tests cannot prove
it. Cover representative business outputs, invalid inputs, required auth,
retained state after restart and human review boundaries where applicable.
Distinguish routine setup still to be performed, missing customer inputs and
proven upstream capability gaps. Do not call an unrun live path complete.
