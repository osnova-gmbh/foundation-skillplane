# Project-local skills across hosts

Shared by `skill`, `library` and `project` modes. A project-local skill is
authored once in a tracked source folder, `skills/<name>/` by default
(`project.sourceRoot`), and installed into each host's folder with the
universal Skills CLI. Use another source root only when the project already
has an established skill package or the user selects one.

## Layout

```text
<project>/
  AGENTS.md                 # names the skills and the install step; loads in every host
  skills/<name>/            # source: SKILL.md, evals.yaml, references/, scripts/
  skills-lock.json          # written by the CLI; commit it
  .agents/skills/<name>/    # installed copy (Codex, Pi); git-ignored
  .claude/skills/<name>     # installed link to the copy (Claude Code); git-ignored
```

Install from the project root, naming the hosts the user works with:

```sh
npx --yes skills add ./skills -s '*' -a claude-code -a codex -a pi -y
```

The CLI copies each skill to `.agents/skills/<name>/`, which Codex and Pi
read directly, and links it into `.claude/skills/<name>` for Claude Code. On
Windows it needs no administrator rights. Add both install folders to
`.gitignore`. Commit `skills-lock.json`: it records the relative source and
a hash per skill, and `npx --yes skills install` restores from it. With
`-g` the CLI installs for every project of the user instead; that is a
global change, so do it only when the user asks.

Installed copies do not follow edits to the source. After changing a skill,
run the install again, then start a new agent session: running sessions do
not reload skills.

| Host | Reads | Invoke a skill as | Notes |
| --- | --- | --- | --- |
| Claude Code | `.claude/skills` only | Skill tool, or `/<name>` | `claude -p` hides skills under `--tools ""`; pass `--tools Skill` (plus any tool the skill needs). |
| Codex | `.agents/skills` | `$<name>` | `codex exec` discovers repo skills. Its skill list may truncate long descriptions. |
| Pi | `.agents/skills` in trusted projects | `/skill:<name>` | See the trust note below. |

**Pi trust.** Pi loads `.agents/skills` only after the project is trusted:
accept its trust prompt once, or start it with `pi -a`. `AGENTS.md` loads
without trust, so a session that seems to know a skill's name may still lack
the skill. Tell users of Pi to trust the project, and never trust a project
on the user's behalf outside a disposable evaluation workspace.

## Existing projects

- Skills already tracked in `.agents/skills/` or `.claude/skills/`: keep
  them as the package unless the user asks to move them. Moving is a
  separate, authorized change: `git mv` the skill folders to `skills/`,
  remove any old link, git-ignore the install folders, install with the CLI,
  then re-run discovery on every host. A tracked `.claude/skills` is not
  discovered by Codex or Pi; say so.
- Another established root (a plugin's `skills/`): use it as the source and
  pass it to `npx skills add`.
- Add a short `## Skills` section to `AGENTS.md` naming each skill, its use,
  the per-host invocation, the install command and Pi's trust step. Do not
  paste skill bodies there.

## Packaged repositories

`repo` mode keeps the plugin layout: skills live under `skills/` and host
manifests point there. Users install the package through a host's plugin
system or with `npx skills add <path or URL>`, so the package itself gets no
installed copies. Codex reads a local marketplace catalog at
`.agents/plugins/marketplace.json`; generate one only when the user asks for
a marketplace entry.
