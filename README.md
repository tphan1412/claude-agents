# claude-agents

The **master copy** of shared Claude Code subagents used by all of my agent repos. Edit agents here only.

| Agent | File | What it does |
|---|---|---|
| `reviewer` | `agents/reviewer.md` | Reviews other agents' work: fixes small bugs, lists major ones for approval, checks images, workflow and docs freshness, suggests credit and speed savings, and recommends improvements. |

## How agent repos use it
Claude Code only loads subagents from a repo's `.claude/agents/` folder (or `~/.claude/agents/`), so each agent repo keeps a **synced copy**:

- `family-hub/.claude/agents/reviewer.md`
- `clear-desk/.claude/agents/reviewer.md`
- any new agent repo

Never edit a synced copy directly; its README points back here. To update every repo after editing the master, run `scripts/sync.sh <repo-dir> [<repo-dir> ...]` with the paths of your local clones (e.g. `scripts/sync.sh ../family-hub ../clear-desk`). The **Weekly agent review** scheduled task (Sundays, 7:13pm Mountain time) also checks that every copy matches this master, and puts updates on a `reviewer/weekly-<date>` branch.

## Use on your own machine
```bash
mkdir -p ~/.claude/agents && cp agents/*.md ~/.claude/agents/
```

## New agent repo checklist
1. Copy `agents/reviewer.md` to `<repo>/.claude/agents/reviewer.md` (or run `scripts/sync.sh`).
2. Add a "Review every change" section to the repo's `CLAUDE.md` (see family-hub for the wording).
