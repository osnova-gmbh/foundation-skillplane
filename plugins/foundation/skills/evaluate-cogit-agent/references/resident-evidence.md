# Resident evidence and acceptance rubric

## Establish evidence identity

Record the approved spec revision, full code SHA, descriptor digest or
installed artifact identity, and exact SDK/Runtime/CLI/cohort versions. Record
the agreed operating profile and the relevant publisher/stable key, runtime
entry point, agent installation, tenant or other scoped identities. Use
redacted stable labels if the values are private. Record the real provider,
model, reasoning effort and request path for model cases. Correlate tickets,
executions, outputs and effects. A receipt from another commit, target,
provider or tenant may inform diagnosis, but leaves this gate unproven.

Use the following evidence levels in the report.

| Level | Establishes |
| --- | --- |
| Inspected | A requirement, source/configuration contract, proposed command or fixture definition is present. |
| Local executed | A named local command, deterministic test or mock/fixture ran on the recorded revision. Report its outcome and fixture boundaries. |
| Target observed | The real installed resident, ordinary intake or an owning backend produced a correlated result in the approved profile. State whether observed directly or established from a checked receipt. |
| Unrun | Evidence is absent, stale, incomparable or blocked. State exactly what is missing. |

In CLI-only mode, use the installed Cogit CLI for project and platform
operations. The published Cogit CLI is an optional product tool. Its bundled
product instructions can be inspected with `cogit skills show cogit-develop`
or `cogit skills show cogit-operate`. Follow installed help for the selected
version. If an exact action or readback has no allowed CLI surface, report
that check unrun instead of going around the constraint.

## Read the source and run only authorized checks

- Inspect the manifest (typically `cogit.yaml`), installed code, dependency
  lock, action implementation, prompts, tests and relevant receipts. Check
  which component owns each effect. The SDK owns portable types and the
  model/tool loop, Runtime hosts and enforces the selected execution profile,
  AgentDB owns governed identity and core coordination when selected, and the
  agent owns domain decisions and authorized domain effects. Check the
  installed component contract for exceptions.
- Confirm installed manifest/typed-action parity, input and output schemas,
  entry points and expected preconditions. Where supported, inspect
  `cogit agent show --project PATH`, `cogit doctor --project PATH` and
  `cogit agent validate --project PATH`. Doctor reports configuration
  readiness. Manifest validation can check bindings without opening storage.
  Run approved project checks and tests, with no repair flags for an
  evaluation-only assignment. Treat project code as executable and use the
  approved local isolation and test environment.
- For live testing, first prove one ordinary request in the selected target.
  Then send synthetic cases using fresh tickets or sessions through the
  documented normal entry point. Include successful work, ambiguity, invalid
  input and instruction overrides as appropriate. Keep expected outputs,
  evaluation markers and private scoring out of the resident's input. Verify
  the actual model/provider/effort and preserve the requested combination.
  An unsupported requested combination leaves those cases unrun.
- For an authorized Runtime HTTP suite, inspect installed help for
  `cogit eval --project PATH --suite NAME --endpoint URL`. Use
  `--require-assertions` when that version supports it. Otherwise inspect
  actual assertion evidence or hold that assertion-enforcing check.
  Independently read back required effects through the owning surface.
  HTTP success and CLI summary alone establish transport or suite execution.
  Keep other intake surfaces on their real contracts, including AgentDB work
  when selected.
- Verify the permitted principal and scope, denied or absent grant, and the
  lack of unauthorized effects. A recorded grant proves the backend policy
  state. Actual access requires an invocation or access check at the target.
  Authentication bypass, a mock registry or direct changes to protected
  storage cannot establish the intended profile. Use disposable scoped data,
  protect credentials and preserve the installed system.
- Check state and outputs before and after an ordinary authorized restart
  when required. Confirm identity, durable state, artifact contents, and
  retry/replay behavior where the specification promises it. If restart or
  state mutation is outside the evaluation authority, inspect supplied
  receipts and name the precise missing target check.

## Score and gate

Score each applicable row from **0** to **2**. Use **0** for missing,
contradictory or failed evidence, **1** for partial evidence, and **2** for
evidence appropriate to the approved profile. Use **N/A** only when the
specification excludes the row. In particular, a local deterministic test can
fully establish a deterministic local requirement and only partially establish
a target integration requirement.

| Dimension | Evidence to assess |
| --- | --- |
| Spec and identity | The behavior, exact revision, runtime identity and installed dependency profile agree. |
| Runtime and actions | The real entry point and typed actions return correct results and effects. |
| Permissions and isolation | The intended principal succeeds and disallowed access or effects fail. |
| Model and business behavior | Representative cases match the domain contract through the intended model/tool path when required. |
| State and recovery | Required durable effects, restart and replay behavior are proven within scope. |
| Outputs and reproducibility | Users get the required artifacts or replies with evidence another evaluator can reproduce. |

Report each row, evidence and total across applicable rows. Apply the gate
independently of the total.

- **Pass** when all mandatory requirements passed at the required proof level.
  State which profile is qualified.
- **Fail** when a mandatory requirement is contradicted by evidence, including
  a forbidden effect or an ineffective permission boundary.
- **Held** when a required result has insufficient evidence, authorization or
  compatible tooling and no established mandatory failure. List the smallest
  remaining checks.

The rubric was grounded in Cogit CLI commit
`52edf3843040eafd698a288c57deb42dd95a059d`. Consult installed contracts
before executing commands or applying version-specific behavior.

- [Component ownership and contracts](https://github.com/osnova-gmbh/cogit-cli/blob/52edf3843040eafd698a288c57deb42dd95a059d/docs/contracts.md)
- [Model evaluation procedure](https://github.com/osnova-gmbh/cogit-cli/blob/52edf3843040eafd698a288c57deb42dd95a059d/src/cogit_cli/skills/cogit-develop/references/model-evaluation.md)
- [Operator guidance and permission receipts](https://github.com/osnova-gmbh/cogit-cli/blob/52edf3843040eafd698a288c57deb42dd95a059d/src/cogit_cli/skills/cogit-operate/references/operations.md)
- [Historical resident evidence example](https://github.com/osnova-gmbh/cogit-cli/blob/52edf3843040eafd698a288c57deb42dd95a059d/docs/resident-support-triage-luna-max.md)
