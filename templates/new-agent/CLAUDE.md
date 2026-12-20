@.claude/master-CLAUDE.md

> Shared setup (synced from tphan1412/claude-agents): the line above loads the master rules, and the repo rules below add to them. If your session did not start inside this repo, that line and the subagents in `.claude/agents/` were not loaded for you: read `.claude/master-CLAUDE.md`, `.claude/agents/reviewer.md` and `.claude/agents/image-studio.md` (where it exists) now and follow them. Every icon, picture or illustration comes from Image Studio.

# {{DISPLAY}}

## What this repo is
- One or two lines on what the agent does and where it runs (a claude.ai page, a scheduled task, a local app).

## Keep this repo in sync with the live agent
- Say what to republish or update when each file changes, and whether the owner has pre-approved pushes for this repo.

## Review every change
- The shared subagents' master copies live in tphan1412/claude-agents (`agents/reviewer/reviewer.md`, `agents/image-studio/image-studio.md`). Never edit `.claude/agents/*.md` or `.claude/master-CLAUDE.md` here; change the master, then run its `scripts/sync.sh`.
- After changing anything, run the `reviewer` subagent on the diff before publishing or pushing, then re-run the tests listed in this agent's `agent.json`.

## Images
- Every icon, picture, illustration or drawn graphic this agent shows comes from Image Studio: its `image-studio` skill if your skill list has it, otherwise `.claude/agents/image-studio.md`. Keep its credit with each image.
