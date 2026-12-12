# Validation

| Check | Evidence |
| --- | --- |
| Package and fixtures | The local package validator accepted all five skills and their resource links. The trigger fixture checker accepted all five eval suites. |
| Windows and Linux | 49 tests passed on Windows and one filesystem symlink case was skipped because the process lacked symlink privileges. All 50 tests passed in network-disabled Linux, including that case. |
| Codex package discovery | A read-only Codex App Server `plugin/read` call returned all five skills from the Foundation marketplace. |
| Existing Factory repository | The scanner found the existing `skills/` tree and 82 eligible files. It classified the chat skill as instructions, the Compose file as a manifest, chat Python as source and remote-worker qualification notes as documentation. The scan was read-only. |
| Embedded authoring | A disposable project fixture gained just a skill and its eval cases and passed its prescribed unittest command. A separate agent scanned a disposable Factory copy, added only `skills/factory-controller-ops/SKILL.md` and `evals.yaml`, and validated the result. The existing ticket skill and reference retained their original hashes. The preceding nested Windows CLI attempt timed out. |
| Cross-host project install | In a Windows project with three skills in a tracked `skills/` folder, Skills CLI 1.10.1 (`npx --yes skills add ./skills -s '*' -a claude-code -a codex -a pi -y`) copied them to `.agents/skills/`, linked them into `.claude/skills/` without administrator rights and wrote `skills-lock.json` with the relative source `./skills`. `claude -p --tools Skill`, `codex exec` and `pi -a -p` each listed the skills and quoted an installed description; Codex's list truncated the long description. |
| Cogit evaluation | A fresh Codex session evaluated a synthetic resident-agent fixture. It held the release and marked unavailable authentication, restart and hash checks as unrun. The preceding run's unsupported hash claim became a regression case in the evaluator. |

The test subjects were local skill packages, a disposable project and synthetic
resident evidence. Full model-trigger evaluation across hosts, the new
cross-host behavioral cases and a live Cogit resident service are separate
qualification work.
