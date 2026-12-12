# Project-local skills across hosts

Shared by `skill`, `library` and `project` modes. A project-local skill is
written once under `.agents/skills/<name>/` and reaches Claude Code, Codex
and Pi from there. Use another root only when the project already has an
established skill package or the user selects one.

## Layout

```text
<project>/
  AGENTS.md                 # names the skills and the link step; loads in every host
  .agents/skills/<name>/    # SKILL.md, evals.yaml, references/, scripts/
  .claude/skills            # git symlink -> ../.agents/skills (mode 120000)
  link-skills.cmd           # Windows: replaces git's placeholder with a junction
  link-skills.sh            # POSIX: re-creates the symlink when needed
  .gitattributes            # *.sh eol=lf, *.cmd eol=crlf
```

| Host | Reads | Invoke a skill as | Notes |
| --- | --- | --- | --- |
| Claude Code | `.claude/skills` only | Skill tool, or `/<name>` | Needs the `.claude/skills` link. `claude -p` hides skills under `--tools ""`; pass `--tools Skill` (plus any tool the skill needs). |
| Codex | `.agents/skills` | `$<name>` | `codex exec` discovers repo skills. |
| Pi | `.agents/skills` in trusted projects | `/skill:<name>` | See the trust note below. |

**Pi trust.** Pi loads `.agents/skills` only after the project is trusted:
accept its trust prompt once, or start it with `pi -a`. `AGENTS.md` loads
without trust, so a session that seems to know a skill's name may still lack
the skill. Tell users of Pi to trust the project, and never trust a project
on the user's behalf outside a disposable evaluation workspace.

## The Claude Code link

Commit `.claude/skills` as a symbolic link to `../.agents/skills`. Where the
working tree cannot hold a symlink (Windows with `core.symlinks=false`),
record it in the index directly:

```sh
mkdir -p .claude
git update-index --add --cacheinfo "120000,$(printf '../.agents/skills' | git hash-object -w --stdin),.claude/skills"
```

On such a checkout Git writes `.claude/skills` as a 17-byte text file. Copy
the helpers from [`assets/links/`](../assets/links/) to the project root and
tell users to run the one for their system once after cloning and again after
moving the repository. Both are idempotent and:

- create the link when nothing is there;
- leave a correct link alone;
- replace a stale or broken link (removing only the link, never its target);
- replace only Git's small placeholder file that names `.agents`;
- refuse, without changes, a real `.claude/skills` folder or any other file;
- on Windows, use a directory junction (`mklink /J`, no administrator rights)
  and mark the path `git update-index --skip-worktree` so Git does not report
  the junction as a change.

`link-skills.sh` stops under Git Bash, MSYS and Cygwin, whose `ln -s` may copy
instead of linking; use `link-skills.cmd` there.

## Existing projects

- `.claude/skills` is a real folder: keep it as the package unless the user
  asks to move it. Moving is a separate, authorized change: `git mv` the skill
  folders to `.agents/skills/`, delete the empty folder, add the link, then
  re-run discovery on every host.
- Another established root (`skills/`, a plugin's `skills/`): use it and say
  which hosts will not discover it.
- Add a short `## Skills` section to `AGENTS.md` naming each skill, its use,
  the per-host invocation and the link step. Do not paste skill bodies there.

## Packaged repositories

`repo` mode keeps the plugin layout: skills live under `skills/` and host
manifests point there. Hosts install the package rather than reading a
project folder, so it gets no `.agents/skills` copy or link. Codex reads a
local marketplace catalog at `.agents/plugins/marketplace.json`; generate one
only when the user asks for a marketplace entry.
