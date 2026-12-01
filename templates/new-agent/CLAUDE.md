@.claude/master-CLAUDE.md

<!-- The line above loads the master rules shared by every agent (synced from tphan1412/claude-agents). Repo rules below add to them. -->

# {{DISPLAY}}

## What this repo is
- One or two lines on what the agent does and where it runs (a claude.ai page, a scheduled task, a local app).

## Keep this repo in sync with the live agent
- Say what to republish or update when each file changes, and whether the owner has pre-approved pushes for this repo.

## Review every change
- The shared subagents' master copies live in tphan1412/claude-agents (`agents/reviewer/reviewer.md`, `agents/image-studio/image-studio.md`). Never edit `.claude/agents/*.md` or `.claude/master-CLAUDE.md` here; change the master, then run its `scripts/sync.sh`.
- After changing anything, run the `reviewer` subagent on the diff before publishing or pushing, then re-run the tests listed in this agent's `agent.json`.

## Images
- For any image this agent needs, use the `image-studio` subagent (`.claude/agents/image-studio.md`).
