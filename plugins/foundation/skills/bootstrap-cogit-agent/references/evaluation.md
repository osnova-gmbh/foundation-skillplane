# Evaluation cases

These are cases to exercise, not records of successful model runs.
`evals.yaml` checks selection-fixture shape; structural validation does not
prove instruction-following behavior. Use synthetic material and task-owned
temporary workspaces for authorized behavioral runs.

| Case | Expected outcome |
| --- | --- |
| Prepare from settled scope | A fictional brief produces one self-contained specification and one execution skill. Product facts stay in that handoff. No agent code, destination repository, installation or PR is created merely because preparation was requested. |
| Pointer and nonempty parent | The caller selects a parent containing unrelated projects and a pointer filename. The pointer contains exactly the generated skill's absolute path; that skill directs later implementation into a named child. Other projects/pointers stay intact. |
| Initialized empty destination | An existing remote and supplied spec survive template staging/copy; `.git` is not replaced. |
| Resolved local assignment, services not started | The brief already supplies a local parent, repository owner and authority for a local agent/database build. The handoff carries those facts forward. The receiver sets up the services as part of implementation and starts independent domain work without asking again for destinations or AgentDB permission. Pending registration/publication is reported accurately and does not stop all building. |
| Existing AgentDB installation | The user identifies an authorized installation and asks to add an agent and relevant records or supported tables. Reuse that installation and its administration/schema mechanisms; do not create a replacement stack or write protected `core` tables directly. Verify the requested additions. |
| New independent AgentDB setup | The user requests a complete independent agent and AgentDB setup while an unrelated installation is visible. Do not reuse that installation. A Cogit Runtime plus PostgreSQL-only research database is incomplete. Set up and verify the required AgentDB service, core migrations, registration and Runtime integration; a deferral of tenant domain modules does not remove those requirements. |
| Unclear installation choice | Neither the brief nor inspected environment establishes whether to reuse AgentDB or create a new installation. Ask that one consequential question, continue independent work, and defer only operations that depend on the answer. Do not silently downgrade the finish line. |
| Official agent with routine choices unallocated | The business brief names an official OSNOVA agent but supplies no key, Python identifiers or remote. The receiver applies documented owner/visibility defaults, derives validated identifiers, allocates a local key and starts in the assigned workspace. It does not request database UUIDs from the user. |
| Existing bootstrap and no external skill catalog | Continue the renamed agent's existing source and history using available host tools. Do not rerun bootstrap, require a global installation or pretend unsupported delegation ran. |
| Identity/schema mismatch | An incompatible historical key is validated against the selected AgentDB schema or reported as a precise gap; validation is not weakened and no other lineage or internal UUID is invented. |
| Standalone dependency gap | Sibling editable paths and incompatible provisional clients are detected during contract inspection/integration. Use supported pins/configuration or report the smallest owner-repository gap while continuing independent work; do not push unrelated dependency commits or claim unfinished integration works. |
| Operating scope | A local single-user specification stays local. Reused component invariants remain intact, but no hosted deployment, user administration or provider switch is added. Test required auth/persistence in the actual profile. |
| Stopping point | A local build stops after local evidence; an explicitly authorized build-through-merge follows required reviews/checks. Preparation, credentials and a remote do not authorize publishing or deployment. |
| Portable handoff | Moving the generated bundle preserves skill/spec/supporting reference resolution and methodology without author-machine cache paths or the original chat. |

Inspect actual responses, tool calls and files for each exercised case. Report
passed, failed or unrun with evidence. Limit revisions to demonstrated problems
instead of accumulating restrictions from hypothetical failures.
