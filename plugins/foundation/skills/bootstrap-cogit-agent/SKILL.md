---
name: bootstrap-cogit-agent
description: >-
  Bootstrap and build a standalone Cogit resident agent from a specification,
  or prepare its specification-plus-execution-skill handoff. Use when the user
  asks to build a new Cogit agent repository, prepare another agent to build it,
  generalize a Cogit agent handoff, or initialize an agent from the Cogit template.
---

# Bootstrap a Cogit agent

Turn a bounded product definition into a portable implementation handoff,
or execute an existing handoff in a separate agent repository.

## Choose the mode

- **Prepare:** The user wants a specification and instructions for another
  coding agent. Produce the handoff files; do not bootstrap or implement the
  product during preparation.
- **Execute:** The user asks this agent to initialize/build the product from
  an existing specification. Bootstrap the repository and implement only the
  assigned scope.

Infer the mode from the requested outcome and state it briefly. Authoring a
skill or writing a pointer completes preparation. Execute that handoff only
when requested. A general skill-library request, a requested wait, or
evaluation of an implemented agent is a separate workflow.

## Establish the brief

Reuse the user's decisions and source documents. Resolve:

- product purpose, users, required workflow, outputs and phase boundaries;
- agent identity, intended repository owner/visibility and naming authority;
- dependency sources, persistence/authentication profile and ownership;
- whether to use an existing authorized AgentDB installation or set up a new
  independent one, and what registration or data work the agent requires;
- handoff-file location and implementation destination;
- requested completion point: files, local implementation, PR or merge.

Distinguish the handoff location, the parent folder for new repositories and
the actual new repository directory. A nonempty experiments folder is a
parent, not an empty repository to overwrite. Preserve existing projects and
unrelated work. Ask only when a consequential input cannot be inferred.

Take the AgentDB installation choice from the user's request and supplied
specification, then inspect the selected environment for compatibility. The
mere presence of another installation is not authorization to use it. An
existing installation may need only agent registration, tenant records or
supported domain data changes; it does not need another stack. A requested
independent full setup needs the services, database and integration required by
that setup. If the choice remains unclear and changes what would be built, ask
whether to use an existing installation or create a new one. Continue work
that does not depend on the answer. Do not
silently choose a smaller completion target.

Apply the defaults in [cogit-bootstrap.md](references/cogit-bootstrap.md) for
routine setup choices. An assigned bootstrap includes creating its local
repository, project dependencies, ignored development configuration and the
services required by the chosen profile. Repository access lets you inspect
and clone dependencies; it is not permission to change their repositories or
deploy a hosted service. Keep publication separate from local implementation.

Carry resolved destinations, owner/visibility, completion point and setup
authority into a generated handoff. Do not make the receiving agent ask again
for decisions already supplied. Distinguish local repository/service setup
that the agent will perform from credentials or infrastructure the user must
actually supply. Missing publication access does not block a local build.

Read applicable repository guidance. The latest explicit user decisions and
supplied product specification control product scope. Component source and
supported contracts control compatibility; historical proposals do not add
tenancy, cloud deployment, provider choice or other product requirements.

Keep customer names, commercial estimates, reference-process counts, document
templates and machine paths in that project's specification or execution
skill. Do not promote them into defaults for every Cogit agent.

## Prepare the handoff

Read [handoff-authoring.md](references/handoff-authoring.md) and
[cogit-bootstrap.md](references/cogit-bootstrap.md).

1. Verify the relevant sources and separate observed capabilities from design
   requirements. Record exact source revisions and concrete compatibility gaps.
2. Reuse an adequate supplied spec. For a missing or incomplete Cogit
   contract, use the companion `spec-agent` when available or write the
   applicable sections in the handoff guide. A broader product or feature
   spec is optional when the agent brief is sufficient.
3. Write one self-contained implementation specification and one project
   execution skill. The specification says what to build; the execution skill
   explains how to bootstrap, plan, build, verify and hand it over. The receiving
   agent must be able to operate without the original chat or incubator checkout.
4. Include the applicable Cogit bootstrap/ownership guidance in the generated
   execution skill. Put its own product facts in the linked specification.
   Include enough procedure for the receiving host to plan, build and check
   the assigned agent without the author's skill installation.
5. If requested, create the pointer file at the user-selected location after
   validating the generated files. Its entire content is one absolute path to
   the generated execution `SKILL.md`, optionally followed by a newline. It
   contains no implementation command, timing instructions or extra prose.

Writing `init.md` does not authorize starting a watcher, publishing changes,
creating the destination repository or editing an already configured consumer.
An existing pointer or handoff file is updated only within the requested scope.

## Execute the handoff

Read the supplied specification and [cogit-bootstrap.md](references/cogit-bootstrap.md).
Bootstrap from the official template, allocate/reuse the local lineage key and
select dependencies from inspected contracts. Set up the destination remote
when publication is requested; it is not needed to begin. Copy the supplied
specification into the new repository with its content and provenance intact.

Inspect the template and component contracts, select an initial work profile
without changing the requested end state, then begin planning and
implementation. Service setup, registration and real
compatibility verification are work packages, not prerequisites the user must
complete. Sequence truly dependent operations while independent domain work
proceeds; a pending registry or destination remote does not halt all building
but cannot count as completed integration.

1. Read repository guidance and record ownership, scope and supported profile
   in the new agent's concise guidance.
2. For parallel work, use `CONTEXT.md` and `TASKS.md` to give one to four
   coherent assignments a common contract. Agree typed interfaces first.
   Give shared files one owner and keep integration with the coordinator.
3. Dispatch independent assignments through the host's subagent interface
   when available. Keep dependent work serial and respect host capacity.
   Work serially when no subagent interface is available.
4. Plan, implement, test and review each slice. Verify the applicable
   security boundaries with an independent review where available. Stop
   at the requested local, PR or merge milestone. Push, merge or deploy only
   within the user's authorization.
5. The coordinator integrates results, verifies the real end-to-end path and
   reports evidence. Keep changes in the assigned agent/skill repositories;
   separately scope generic defects in SDK, Runtime, AgentDB or library owners.

Use available host tools for planning, implementation, review and evidence.
Report any required gate the host cannot exercise. When the brief requires
Cogit CLI-only work, consult its installed help and bundled development or
operations guidance. Hold only the work that lacks an authorized command.

Resolve the actual default and target branches before Git operations. Review
and stage only task paths, honor required checks and reviews, and use the
authorized repository merge strategy if the assignment includes a merge.
Preserve unrelated work, local configuration and recovery references. Never
force-push, bypass protections or run umbrella synchronization as a shortcut.

## Validate and report

Use [evaluation.md](references/evaluation.md) for representative boundary and
handoff cases. Validate frontmatter, reachable references, supported commands,
dependency evidence and agreement between specification and execution skill.
Separate structural checks from actually exercised model/agent behavior.

Compare the delivered service and data profile with the user's requested end
state. If information is genuinely missing, defer only the work that depends
on it, name that work, and continue independent work. Treat an unsupported
requested capability as an unmet requirement, not an agent-chosen deferral. A
component specification's deferral of one feature does not defer its other
required features. Do not rewrite a full setup as a smaller local profile or
claim the requested integration is complete while required work remains
pending.

For preparation, report the specification, skill and optional pointer paths,
their scope, verification and concrete unresolved inputs. For execution,
report the target repository, identity mapping, dependency pins, real workflow
evidence, PR/merge status and outstanding gaps. A template smoke test is not
proof of the requested product, and a prepared handoff is not an implemented
agent. Refresh installed global skills only when requested.
