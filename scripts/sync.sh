#!/usr/bin/env bash
# Copy the master CLAUDE.md and every shared subagent (the reviewer, Image Studio) into
# each agent repo, and make sure its CLAUDE.md imports the master copy.
# Usage: scripts/sync.sh <repo-dir> [<repo-dir> ...]
#        scripts/sync.sh --workspace <dir>   (every registered repo cloned under <dir>)
# Copies only; review the diff in each repo, then commit and push yourself.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
[ $# -gt 0 ] || { echo "usage: $0 <repo-dir>... | --workspace <dir>" >&2; exit 1; }
exec python3 "$here/agents.py" sync "$@"
