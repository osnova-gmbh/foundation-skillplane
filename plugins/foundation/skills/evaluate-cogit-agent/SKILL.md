---
name: evaluate-cogit-agent
description: Evaluate an implemented Cogit resident agent against its specification, source and execution receipts. Use for Cogit agent acceptance, release readiness, or verification of real intake, actions, permissions, persistence and model behavior.
---

# Evaluate a Cogit resident agent

Use the accepted specification, exact implemented revision and available
receipts to determine which resident-agent requirements passed. A request to
define agent behavior belongs to the agent specification workflow. A request
to create or implement the agent belongs to the bootstrap workflow. Use
general project assessment for software without a Cogit resident contract.

## Establish the evaluation

1. Identify the specification and acceptance IDs, repository and full
   revision, resident identity and target profile. Bind evidence to the
   manifest, component versions and actual environment. Call out a dirty
   revision or missing receipt rather than guessing what ran.
2. Map each in-scope requirement to its observable result and evidence. Read
   the source that owns the behavior, including configuration and prompts.
   Distinguish inspected source, supplied receipts, local checks run now and
   real executions observed now. A supplied receipt counts at its actual
   target and revision only when it can be corroborated. Cite the actual tool
   output or independent record for a hash, identity match or readback that
   you claim to have verified. If the host blocks the comparison, label the
   value as supplied and the comparison unrun.
3. Read the [evidence procedure](references/resident-evidence.md). Prefer
   existing, scoped evidence and authorized, bounded checks. Keep work
   read-only by default. A live submission, registration, grant, restart or
   external state change requires authority for the exact action and target.
   When a required check is blocked, name the input or authority needed and
   continue evaluating independent criteria.
4. Evaluate the actual entry point and requested business effects. Check
   typed action and manifest parity, installed dependency compatibility,
   principal and data boundaries, model/provider behavior where required,
   retained state after an ordinary restart and real user-facing outputs.
   Exercise representative negative cases for the target profile.
5. Score the evidence and apply the gate in the
   [rubric](references/resident-evidence.md#score-and-gate). Critical gaps
   remain visible even when unrelated checks passed.

## Report

Give the revision, target profile and gate outcome. For each requirement
provide its observed result, proof level, and exact source or receipt. Include
the domain scores, blocking failures or missing evidence, and the smallest
checks that can resolve them. Distinguish configuration, prompts and code
when attributing findings. Report the exact versions, commands, model and
reasoning settings for runs you actually performed. Keep secrets and raw
private payloads out of the report.

Return the evaluation in chat unless a report path was requested. Keep
repairs, provisioning and publication in separately authorized work.

Use [evaluation cases](references/evaluation.md) when checking this skill's
routing or evaluation behavior.
