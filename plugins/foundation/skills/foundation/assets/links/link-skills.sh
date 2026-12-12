#!/bin/sh
# Make the agent skills in .agents/skills visible to Claude Code as .claude/skills.
# Git stores .claude/skills as a symbolic link to ../.agents/skills. With
# core.symlinks=false git checks it out as a small text file; this replaces that
# placeholder with the link and tells git to leave the path alone.
# Run it again after moving the repo: it re-creates a link that points elsewhere.
# It never deletes a real folder or an unrelated file. Place it at the project root.
# Windows (Git Bash, MSYS, Cygwin) uses link-skills.cmd instead. Source: Foundation assets/links.
set -eu

case "$(uname -s 2>/dev/null || echo unknown)" in
  MINGW*|MSYS*|CYGWIN*)
    echo "On Windows run link-skills.cmd: it creates a directory junction." >&2
    exit 1 ;;
esac

cd "$(dirname "$0")"
LINK=.claude/skills
WANT=../.agents/skills

if [ ! -d .agents/skills ]; then
  echo "$(pwd)/.agents/skills is missing." >&2
  exit 1
fi

if [ -L "$LINK" ]; then
  CURRENT=$(readlink "$LINK")
  if [ "$CURRENT" = "$WANT" ] && [ -d "$LINK" ]; then
    echo ".claude/skills already points to .agents/skills."
    exit 0
  fi
  # A link to another path or a broken link: rm removes only the link.
  echo "Replacing the stale link .claude/skills ($CURRENT)."
  rm "$LINK"
elif [ -d "$LINK" ]; then
  echo ".claude/skills is a real folder, not a link. Left it alone." >&2
  echo "Move its contents away, delete the folder, then run link-skills.sh again." >&2
  exit 1
elif [ -e "$LINK" ]; then
  # Only the placeholder git writes: a small text file naming .agents.
  SIZE=$(wc -c < "$LINK" | tr -d ' ')
  if [ "$SIZE" -lt 100 ] && grep -q '\.agents' "$LINK"; then
    rm "$LINK"
  else
    echo ".claude/skills is a file that is not git's link placeholder. Left it alone." >&2
    echo "Move it away, then run link-skills.sh again." >&2
    exit 1
  fi
fi

mkdir -p .claude
ln -s "$WANT" "$LINK"
# With core.symlinks=false git would report the link as a change to its placeholder.
if [ "$(git config --get core.symlinks 2>/dev/null || echo true)" = "false" ]; then
  git update-index --skip-worktree "$LINK" 2>/dev/null || true
fi
echo "Linked .claude/skills to .agents/skills."
