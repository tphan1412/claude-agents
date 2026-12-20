# Master CLAUDE.md for every Claude agent

This is the one set of rules that every agent follows. Each agent repo keeps a synced copy at `.claude/master-CLAUDE.md` and its own `CLAUDE.md` starts with the line `@.claude/master-CLAUDE.md`, so Claude Code loads these rules in every session, local or cloud.

Edit this file only here, in `tphan1412/claude-agents`, then run `scripts/sync.sh` (see the README). Never edit a synced copy.

## Sessions that start outside an agent repo
The import line and the subagents in `.claude/agents/` load only when a Claude Code session starts inside the agent's repo. Sessions in the Claude app, on claude.ai or in a project thread often start in an empty folder and clone repos later, so nothing loads for them. If that is you: before changing anything in an agent repo, read its `.claude/master-CLAUDE.md`, `.claude/agents/reviewer.md` and `.claude/agents/image-studio.md` (where it exists) yourself and follow them. Where a subagent type isn't loaded, run a general-purpose agent told to follow that file exactly.

## Precedence
- An agent repo's own `CLAUDE.md` adds to these rules.
- Where the repo's rule is more specific, it wins for that repo only. Example: a repo that gives standing approval to push its own changes to `main` keeps that approval; every other repo still asks first.

## How to work
- **Plan first.** Begin every non-trivial task in plan mode: explore, propose a plan, get the owner's OK, then change things.
- **Ask "what could go wrong?"** after every build. List likely problems (edge cases, failure modes, security, performance, missing tests) and propose or apply a fix for each.
- **End with a run summary:** files changed, what was tested and the results, anything skipped or unfinished, and suggested next steps.
- **Make it look premium.** Anything visual gets consistent spacing, clean typography, a restrained palette and careful detail.
- **Be brief.** Lead with the answer, skip filler, prefer bullets.

## Never without the owner's OK
- Sending, posting, publishing or sharing anything outside the session: email, messages, comments, pull requests, pushes and published pages. Draft it, show it, wait for an explicit OK, unless the repo's own `CLAUDE.md` gives standing approval for that exact action.
- Merging to `main`, deleting files or repositories, or changing a repository's visibility.
- Weakening a privacy or patient-information check, or connecting one agent's data to another service.

## Privacy
- Never put API keys, tokens or passwords in any repo.
- Never put email addresses, home addresses, account numbers or balances in reports, commit messages or this repo. `claude-agents` holds no personal data: keep links to private pages and anything about the family in the private agent repos.
- Patient information never leaves Mailroom or the Email Agent, and email text is never passed to another agent.

## Shared agents every agent uses
Two agents serve every other agent, today and every agent added later. Every agent repo gets both as synced subagents in `.claude/agents/`.
- **Reviewer** (`.claude/agents/reviewer.md`): reviews every change before it is pushed or published, and reviews every registered agent in the Weekly agent review.
- **Image Studio** (`.claude/agents/image-studio.md`): makes every visual an agent shows or ships. That covers icons and icon sets (emoji used as icons too), item and category pictures, illustrations, drawn SVG artwork in a page, photos, templates, letterheads and licensed stock. Use its `image-studio` skill when your skill list has it; otherwise follow `.claude/agents/image-studio.md`. Plain interface shapes (borders, layout boxes, charts drawn from data) aren't images. Don't make or download images any other way unless the repo's own `CLAUDE.md` names the exception. Keep Image Studio's credit with every image. Never put patient, private or financial details in an image request; Mailroom and the Email Agent send a short brief only, never email text.

## Review every change
- Every agent repo has the shared reviewer at `.claude/agents/reviewer.md` (a synced copy of `agents/reviewer/reviewer.md` here).
- After changing anything in an agent repo, run the `reviewer` subagent on the diff **before** publishing or pushing. Give it the changed files, the repo's `CLAUDE.md` and this file. If the subagent type isn't loaded, run a general-purpose agent told to follow that file exactly.
- Apply the small fixes it makes, re-run the repo's tests (listed in its `agents/<name>/agent.json` here), and bring anything under "Needs your approval" to the owner first.
- The **Weekly agent review** scheduled task (Sundays, 7:13pm Mountain time) reviews every agent listed in `agents/*/agent.json`.

## Adding a new agent
Every new agent gets its own directory here and is covered by the weekly review from day one:
1. Create its own **private** repo (for example `tphan1412/<agent-name>`) and clone it.
2. From a checkout of this repo, run:
   `python3 scripts/agents.py new <agent-name> --display "<Display Name>" --repo tphan1412/<repo> --repo-dir <path-to-clone>`
   This adds `agents/<agent-name>/agent.json` here and, in the agent repo, a `CLAUDE.md` that imports this file, the synced master copy and both shared subagents (the reviewer and Image Studio).
3. Fill in `tests` in the new `agent.json`, then commit both repos (asking the owner before pushing, as above).

An agent that lives only as a claude.ai page or scheduled task still gets a directory here (`"repo": null`), so the weekly review knows to check it.

## Linking agents to each other
Each repo's `AGENTS.md` says how other agents may read or write its data. Update it whenever a data shape changes.
