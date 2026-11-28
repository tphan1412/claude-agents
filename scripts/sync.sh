#!/usr/bin/env bash
# Copy every master agent into each agent repo's .claude/agents/.
# Usage: scripts/sync.sh <repo-dir> [<repo-dir> ...]
# Copies only; review the diff in each repo, then commit and push yourself.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
[ $# -gt 0 ] || { echo "usage: $0 <repo-dir>..." >&2; exit 1; }
for repo in "$@"; do
  [ -d "$repo/.git" ] || { echo "skip $repo: not a git repo" >&2; continue; }
  mkdir -p "$repo/.claude/agents"
  for f in "$here"/agents/*.md; do
    cp "$f" "$repo/.claude/agents/$(basename "$f")"
  done
  git -C "$repo" status --short .claude/agents
done
