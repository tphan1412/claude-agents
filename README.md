# claude-agents

The **master directory** for all of my Claude agents. It holds:

- `CLAUDE.md`: the **master rules** every agent reads.
- `agents/<name>/`: **one directory per agent**, each with an `agent.json` manifest (repo, live surface, scheduled tasks, tests). This is the registry the reviewer uses for its weekly review.
- `agents/reviewer/reviewer.md`: the master copy of the shared **reviewer** subagent.
- `agents/image-studio/image-studio.md`: the master copy of the shared **Image Studio** subagent, which every agent calls for images.
- `templates/new-agent/` and `scripts/agents.py`: scaffolding so every new agent gets the master rules, the reviewer and Image Studio.
- `scheduled/weekly-agent-review.md`: the prompt of the Weekly agent review task.

This repo is public: it holds no personal data and no links to private pages. Each agent's code stays in its own private repo.

## Agents

| Directory | Agent | Code lives in |
|---|---|---|
| `agents/reviewer/` | Reviewer (shared subagent) | here |
| `agents/clear-desk/` | Clear Desk (archived Dec 2026) | `tphan1412/clear-desk` |
| `agents/family-hub/` | Family Hub | `tphan1412/family-hub` |
| `agents/image-studio/` | Image Studio (master image generator) | `tphan1412/image-studio` |
| `agents/email-agent/` | Mailroom and Email Agent (archived Dec 2026) | `tphan1412/email-agent` |
| `agents/financial-planner/` | Family Financial Planner | `tphan1412/financial-planner` |
| `agents/house-inventory/` | House Inventory | `tphan1412/house-inventory` |
| `agents/desk-sweep/` | Desk Sweep (desktop app for Mac and Windows) | `tphan1412/desk-sweep` (not created yet) |

`python3 scripts/agents.py list` prints the same list from the manifests.

## How every agent reads the master CLAUDE.md
Claude Code only reads `CLAUDE.md` files inside the folder it runs in (and its parents), and cloud sessions clone each repo on its own. So each agent repo keeps a **synced copy**, and its own `CLAUDE.md` imports it on the first line:

```
<agent repo>/
  CLAUDE.md                    starts with: @.claude/master-CLAUDE.md
  .claude/master-CLAUDE.md     synced copy of this repo's CLAUDE.md
  .claude/agents/reviewer.md   synced copy of agents/reviewer/reviewer.md
  .claude/agents/image-studio.md  synced copy of agents/image-studio/image-studio.md
```

Every agent.json with `subagent_file` and `sync_to` is shared this way with every other agent repo, so a new agent gets the reviewer and Image Studio as soon as it is registered. The image-studio repo doesn't get a copy of its own subagent.

Those files load only when a Claude Code session starts inside the agent's repo. A session that starts elsewhere (the Claude app, claude.ai, a project thread) and clones the repo later gets none of it automatically, so the note under each repo's import line tells it to read the master copy and both subagent files itself. For Image Studio to show up in every session without any repo, add it to your Claude account as a skill: upload a zip of `skills/image-studio/` from `tphan1412/image-studio` in Claude's settings under Skills.

Never edit a synced copy. Edit the master here, then sync every repo you have cloned:

```bash
scripts/sync.sh ../family-hub ../clear-desk ../image-studio ../email-agent ../financial-planner ../house-inventory
# or, with every agent repo cloned next to this one:
scripts/sync.sh --workspace ..
python3 scripts/agents.py check --workspace ..   # reports drift, changes nothing
```

The sync adds the import line to a repo's `CLAUDE.md` if it is missing, and puts the current shared-setup note under it (replacing an older note). It copies only: review the diff in each repo, then commit and push.

## Weekly review
The **Weekly agent review** scheduled task (Sundays, 7:13pm Mountain time) reads `agents/*/agent.json`, checks every agent's wiring with `scripts/agents.py check`, compares each live agent with its source, and runs the reviewer. It also flags any agent repo that is missing from the registry and proposes its registration. Fixes go on a `reviewer/weekly-<date>` branch for you to merge. Its prompt lives in `scheduled/weekly-agent-review.md`.

## Adding a new agent
1. Create its own private repo and clone it next to this one.
2. Register and scaffold it:
   ```bash
   python3 scripts/agents.py new my-agent --display "My Agent" --repo tphan1412/my-agent --repo-dir ../my-agent
   ```
   This creates `agents/my-agent/agent.json` here and, in the new repo, a `CLAUDE.md` (from `templates/new-agent/`) that imports the master, an `AGENTS.md` stub, the synced master copy, the reviewer and Image Studio.
3. Fill in `tests` in `agent.json`, then commit both repos.

## Use the reviewer on your own machine
```bash
mkdir -p ~/.claude/agents && cp agents/reviewer/reviewer.md ~/.claude/agents/
```
