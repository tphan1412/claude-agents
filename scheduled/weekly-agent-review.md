# Weekly agent review (scheduled task)

Runs Sundays at 7:13pm Mountain time (`CRON_TZ=America/Denver 13 19 * * 0`). This file is the source of truth for the task's prompt: after changing it, update the scheduled task with the prompt below (`update_trigger`).

It finds agents from the registry (`agents/*/agent.json`), so a new agent is reviewed as soon as it is registered, and an agent repo that was never registered is flagged and gets a proposed registration.

## Prompt

```text
Weekly review of ALL of the user's Claude agents: check that each live agent is in sync with its source and wired to the master rules, then run the reviewer on it for bugs and optimizations. The user approved this to run on its own every Sunday.

RULES (the user's standing preferences): never push to main, never publish or republish an artifact, never update a scheduled task, never write to an artifact's data, never send email or messages. Small fixes go ONLY on a review branch (step 5). Major issues are reported, not fixed. Keep the report short. Never put email addresses, home addresses, account numbers or balances in the report.

1. DISCOVER AGENTS (the registry first, then anything missing from it):
 - add_repo + git clone --depth 1 tphan1412/claude-agents into a workspace folder (e.g. /home/claude). Read its CLAUDE.md: the MASTER rules every agent follows. Its agents/*/agent.json files are the REGISTRY: one directory per agent. "kind": "shared-subagent" entries (the reviewer, agents/reviewer/reviewer.md) are shared tools, not agents to review. Entries with "archived" are retired agents: skip them entirely (no clone, no tests, no review), and never list their repos as unregistered. Image Studio is both an agent to review and a shared subagent (agents/image-studio/image-studio.md) that every agent repo carries.
 - SKIP UNCHANGED REPOS (saves credits): first check each registered repo's last push with gh api repos/<owner>/<repo> --jq .pushed_at. Unless it is the first Sunday of the month or claude-agents itself was pushed in the last 8 days, a repo with no push in the last 8 days is not cloned and its tests are not run (nothing in it changed). Never skip a repo when that call fails, or when it has an unmerged reviewer/weekly-* branch (gh api repos/<owner>/<repo>/branches), so open issues stay in the report. For a skipped repo's live-side check in step 2, read only the files you need with gh api repos/<owner>/<repo>/contents/<path>; if that check finds a mismatch, clone the repo then and treat it as changed in step 3.
 - For each registered agent with a "repo" that is not skipped: add_repo (read access; push access only if step 5 needs a branch), git clone --depth 20 into the same workspace folder, and register_repo_root so its reviewer agent loads. Do not register tphan1412/image-studio's root: its Stop hook pushes to whatever branch is checked out; read its CLAUDE.md directly instead.
 - Registered agents with "repo": null live only as a claude.ai page and scheduled tasks; their source lives in their data store (today: none).
 - UNREGISTERED: list_repos; every repo other than claude-agents that has AGENTS.md, CLAUDE.md or a .claude/ folder and is not in the registry is a new agent: review it like the others and propose its registration (step 5). list_triggers: every enabled scheduled task not named in some agent.json "scheduled_tasks" (ignore this task, Morning brief, Heartbeat and limit_wake tasks) is listed in the report as unregistered.

2. SYNC CHECK (read-only):
 - SHARED WIRING: run python3 claude-agents/scripts/agents.py check --workspace <workspace> (it checks the cloned repos; a skipped repo can't have drifted, since neither it nor the master changed). It reports, per repo, a missing or edited .claude/master-CLAUDE.md, a missing or edited .claude/agents/reviewer.md or .claude/agents/image-studio.md, and a CLAUDE.md that does not import @.claude/master-CLAUDE.md. Any of these is "drift".
 - LIVE SIDE: each repo's CLAUDE.md says which artifact / triggers / data docs it drives. Compare: page HTML (Artifact read with url) vs the repo file, ignoring the platform's <!doctype html>…<body> wrapper; trigger prompts (list_triggers) vs the "## Prompt" block of the repo's tasks/*.md (and claude-agents/scheduled/*.md for this task); Family Hub meta/emailRenderer "py" (ArtifactData get) vs email/render_email.py; Family Financial Planner: the artifact's "files" collection (each doc's "text") vs page/<doc>, and its "datasets" collection vs datasets/<id>.json (its CLAUDE.md has the artifact link).
 - Any trigger whose prompt is in no repo counts as an agent with no source: note it.
 - Record each mismatch and which side looks newer.

3. DECIDE WHAT TO REVIEW (saves credits):
 - Full review for: any repo with commits in the last 8 days, any live-side mismatch from step 2 (shared-wiring drift alone does not need a full review), every unregistered agent, and every agent on the first Sunday of the month.
 - Otherwise just run the agent's tests (the "tests" list in its agent.json) and skip the deep review. Repos skipped in step 1 get neither.
 - Family Financial Planner: review its repo like the others; on non-first Sundays without changes, limit the review to a quick check of the tax and date logic in page/.

4. REVIEW: before running any tests, install each cloned repo's Python packages once (python3 -m pip install -q -r requirements.txt wherever that file exists, plus pytest; and npx playwright install chromium once if any smoke.mjs test will run), so tests don't fail on missing packages and have to run twice. Run tests so they print only a pass/fail summary and the failing lines (e.g. pytest -q --no-header -rf, node tests ... 2>&1 | tail -20). For each agent selected, run the `reviewer` subagent on the Sonnet model (pass model "sonnet" to the Agent tool when it offers that choice; on the first Sunday of the month the full monthly review leaves the model unset), or, if it isn't available, a general-purpose subagent told to follow claude-agents/agents/reviewer/reviewer.md exactly. Pass it the repo path, the repo's CLAUDE.md, the master claude-agents/CLAUDE.md and the step 2 findings. Run independent reviews in parallel. Also run each agent's tests yourself and record pass/fail.

5. SMALL FIXES: in each repo that needs one, put on ONE NEW branch "reviewer/weekly-<YYYY-MM-DD>": (a) shared-wiring drift fixed by running claude-agents/scripts/sync.sh <repo-dir> (the master always wins; never edit the master here), (b) the reviewer's small fixes if that repo's tests pass, and (c) for an unregistered agent: in claude-agents, python3 scripts/agents.py new <repo-name> --display "<name>" --repo <owner/repo> --repo-dir <its clone> (the registry entry goes on the claude-agents branch, the scaffold on the agent repo's branch; never put personal data or private page links in claude-agents, which is public). Commit and push each branch only (git -c push.negotiate=true push -u origin <branch>). Never push to main and never sync the live side; the user merges and syncs after reading the report.

6. REPORT (under 20 lines):
 - Line 1: "All in sync, no issues" or a count of issues.
 - Shared wiring: "every agent reads the master CLAUDE.md and has the reviewer and Image Studio" or which repos drifted (and the branch that fixes them). Name any unregistered agents and the branches that register them.
 - Per agent: sync status, tests pass/fail, small fixes (and the branch name), Needs approval items (severity + one line each).
 - Top 1-3 credit/speed optimizations across all agents.
 - One line of ideas for improving the agents or new features, if the reviewers had any worth the user's time.
```
