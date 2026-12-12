# Package a standalone skill repository

Use this procedure for a new, separately distributable collection. For skills
that belong to an existing project, follow the bundled project-local workflow.

## Inputs and layout

Select a new destination with an existing parent, a kebab-case package name,
a one-line description and one or more completed skill folders. Confirm the
destination separately from any source folders. Review source rights and
remove secrets or generated material from the selection. Leave each source
folder intact.

The default is portable Agent Skills under `skills/<name>/SKILL.md`. A
package is installed, not read as a project folder, so it gets no installed
`.agents/skills` or `.claude/skills` copies; users install it with a host's
plugin system or `npx skills add`. See [hosts](hosts.md) for project-local
skills.
The scaffold copies complete skill folders and their resources, adds a README,
Git ignore rules and offline validation tooling with unit tests. It rejects
existing destinations and linked, generated or denylisted source paths. If a
new skill needs authoring, build and evaluate it before packaging.

Select only requested host manifests. Repeat `--host` to support several hosts.

| Option | Manifest |
| --- | --- |
| `--host agent-plugins` | Portable `plugin.json` at the package root |
| `--host codex` | Compatibility `.codex-plugin/plugin.json` with `./skills/` |
| `--host claude-code` | `.claude-plugin/plugin.json` |
| `--host cursor` | `.cursor-plugin/plugin.json` |

All generated manifests share the supplied name, description and version.
The local initial version defaults to `0.1.0`; use `--version` when requested.
Add `--ci` only for an explicitly requested GitHub Actions validation workflow.
It runs offline checks on pushes and pull requests, with read-only repository
permissions. Marketplace catalogs and publication have separate authorization.
Use `--init-git` when the requested deliverable is a local Git repository.

```sh
python <foundation-skill>/scripts/scaffold.py \
  --target ./museum-skills --name museum-skills \
  --description "Reusable museum education workflows" \
  --skill ./reviewed/lesson-outline --host claude-code --init-git
```

The script checks structure, evaluation fixtures and any manifests before
writing the destination. The generated README provides maintainer checks.
Run them from the target repository.

```sh
python -m unittest discover -s tooling/tests
python tooling/validate_package.py .
```

Use `tooling/new_skill.py --help` for later local skill creation. Validate and
exercise new behavior with the intended host before reporting it as verified.
The fixtures validate structure; real host behavior needs a separate run.

Host packaging references

- [Portable and Codex plugin package](https://developers.openai.com/plugins/build/plugins)
- [Claude Code plugin layout](https://code.claude.com/docs/en/plugins)
- [Cursor plugin manifests](https://cursor.com/docs/reference/plugins)
