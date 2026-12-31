#!/usr/bin/env python3
"""Manage the Claude agents registry and keep every agent repo wired to it.

Every agent has its own directory, agents/<name>/, with an agent.json manifest.
Agent repos get these synced files from this repo:
  .claude/master-CLAUDE.md     copy of ./CLAUDE.md (imported by the repo's CLAUDE.md)
  .claude/agents/<subagent>.md copy of each shared subagent: every agent.json with
                               "subagent_file" and "sync_to" (today: the reviewer and
                               Image Studio). An agent's own repo doesn't get its own subagent.
and their CLAUDE.md must start with the import line below, followed by the shared-setup NOTE.

Commands
  list                               print every registered agent
  sync  <repo-dir> [...]             copy the shared files into each repo, add the import line and note
  check <repo-dir> [...]             report drift (exit 1 if any), changes nothing
  sync|check --workspace <dir>       act on every registered repo cloned as <dir>/<repo-name>
  new <name> --display "Name" [--repo owner/repo] [--repo-dir <path>] [--description "..."]
                                     register a new agent (and scaffold its repo when --repo-dir is given)

Copies only: review the diff in each repo, then commit and push yourself.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = ROOT / "agents"
MASTER = ROOT / "CLAUDE.md"
TEMPLATES = ROOT / "templates" / "new-agent"
MASTER_COPY = ".claude/master-CLAUDE.md"
IMPORT_LINE = "@" + MASTER_COPY
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")


def load_registry():
    agents = []
    for manifest in sorted(AGENTS_DIR.glob("*/agent.json")):
        data = json.loads(manifest.read_text())
        if data.get("name") != manifest.parent.name:
            sys.exit(f"{manifest}: name must match its directory ({manifest.parent.name})")
        agents.append(data)
    return agents


def repo_name(a):
    return a["repo"].split("/")[1] if a.get("repo") else None


def github_repo(repo: Path):
    """owner/repo from the clone's origin remote (lowercase), or None."""
    try:
        url = subprocess.run(["git", "-C", str(repo), "remote", "get-url", "origin"],
                             capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    m = re.search(r"github\.com[:/]+([^/]+/[^/]+?)(?:\.git)?/?$", url)
    return m.group(1).lower() if m else None


def shared_files(agents, repo=None):
    """(source in this repo, destination inside an agent repo) pairs for the repo at `repo`.

    Every agent with "subagent_file" and "sync_to" is shared with every other agent repo,
    so a newly registered agent gets all of them. A repo is not sent its own subagent.
    """
    pairs = [(MASTER, MASTER_COPY)]
    full = github_repo(Path(repo)) if repo else None
    folder = Path(repo).resolve().name.lower() if repo else None

    def is_own(a):
        if not repo or not a.get("repo") or a.get("kind") == "shared-subagent":
            return False
        if full:  # trust the remote; fall back to the folder name only without one
            return a["repo"].lower() == full
        return repo_name(a).lower() == folder

    for a in agents:
        if not (a.get("subagent_file") and a.get("sync_to")) or is_own(a):
            continue
        pairs.append((AGENTS_DIR / a["name"] / a["subagent_file"], a["sync_to"]))
    return pairs


def has_import(claude_md: Path) -> bool:
    if not claude_md.exists():
        return False
    return any(line.strip() == IMPORT_LINE for line in claude_md.read_text().splitlines())


OLD_NOTE = ("<!-- The line above loads the master rules shared by every agent "
            "(synced from tphan1412/claude-agents). Repo rules below add to them. -->")
NOTE = ("> Shared setup (synced from tphan1412/claude-agents): the line above loads the master rules, and the repo rules below add to them. "
        "If your session did not start inside this repo, that line and the subagents in `.claude/agents/` were not loaded for you: "
        "read `.claude/master-CLAUDE.md`, `.claude/agents/reviewer.md` and `.claude/agents/image-studio.md` (where it exists) now and follow them. "
        "Every icon, picture or illustration comes from Image Studio.")


def add_import(claude_md: Path):
    text = claude_md.read_text() if claude_md.exists() else ""
    claude_md.write_text(f"{IMPORT_LINE}\n\n{NOTE}\n\n" + text)


NOTE_PREFIX = NOTE.split(":", 1)[0]  # "> Shared setup (synced from tphan1412/claude-agents)"


def update_note(claude_md: Path) -> bool:
    """Make the note under the import line the current NOTE. True if changed.

    Replaces the old HTML note or an earlier wording of NOTE; adds NOTE under the
    import line when there is no note at all, so `sync` fixes every drift `check` reports.
    """
    if not claude_md.exists():
        return False
    text = claude_md.read_text()
    if NOTE in text:
        return False
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.strip() == OLD_NOTE or line.startswith(NOTE_PREFIX):
            lines[i] = NOTE + "\n"
            break
    else:
        i = next(i for i, line in enumerate(lines) if line.strip() == IMPORT_LINE)
        rest = "".join(lines[i + 1:]).lstrip("\n")
        lines[i:] = [IMPORT_LINE + "\n\n", NOTE + "\n\n", rest]
    claude_md.write_text("".join(lines))
    return True


def repo_dirs(args, agents):
    if args.workspace:
        ws = Path(args.workspace)
        dirs = []
        for a in agents:
            if a.get("kind") == "shared-subagent" or not a.get("repo") or a.get("archived"):
                continue
            d = ws / repo_name(a)
            if d.is_dir():
                dirs.append(d)
            else:
                print(f"missing clone: {a['repo']} (expected at {d})", file=sys.stderr)
        return dirs
    if not args.repos:
        sys.exit("give one or more repo dirs, or --workspace <dir>")
    return [Path(r) for r in args.repos]


def cmd_list(args):
    for a in load_registry():
        repo = a.get("repo") or "(no repo)"
        print(f"{a['name']:<20} {a.get('kind', 'agent'):<16} {repo:<28} {a.get('display', '')}" + (" (archived)" if a.get("archived") else ""))


def cmd_sync(args):
    agents = load_registry()
    for repo in repo_dirs(args, agents):
        if not (repo / ".git").exists():
            print(f"skip {repo}: not a git repo", file=sys.stderr)
            continue
        for src, dest in shared_files(agents, repo):
            target = repo / dest
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, target)
        claude_md = repo / "CLAUDE.md"
        if not has_import(claude_md):
            add_import(claude_md)
            print(f"{repo}: added '{IMPORT_LINE}' to CLAUDE.md")
        elif update_note(claude_md):
            print(f"{repo}: updated the shared-setup note in CLAUDE.md")
        print(f"{repo}: synced")


def drift(repo: Path, agents):
    problems = []
    for src, dest in shared_files(agents, repo):
        target = repo / dest
        if not target.exists():
            problems.append(f"missing {dest}")
        elif target.read_bytes() != src.read_bytes():
            problems.append(f"{dest} differs from master")
    if not has_import(repo / "CLAUDE.md"):
        problems.append(f"CLAUDE.md does not import {MASTER_COPY}")
    elif NOTE not in (repo / "CLAUDE.md").read_text():
        problems.append("CLAUDE.md lacks the current shared-setup note")
    return problems


def cmd_check(args):
    agents = load_registry()
    bad = 0
    for repo in repo_dirs(args, agents):
        problems = drift(repo, agents)
        if problems:
            bad += 1
            for p in problems:
                print(f"{repo}: {p}")
        else:
            print(f"{repo}: ok")
    sys.exit(1 if bad else 0)


def cmd_new(args):
    if not NAME_RE.match(args.name):
        sys.exit("name must be lowercase letters, digits and dashes")
    agent_dir = AGENTS_DIR / args.name
    if (agent_dir / "agent.json").exists():
        sys.exit(f"{args.name} is already registered")
    manifest = json.loads((TEMPLATES / "agent.json").read_text())
    manifest.update(name=args.name, display=args.display, repo=args.repo,
                    description=args.description or manifest["description"])
    agent_dir.mkdir(parents=True)
    (agent_dir / "agent.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"registered agents/{args.name}/agent.json")

    if args.repo_dir:
        repo = Path(args.repo_dir)
        claude_md = repo / "CLAUDE.md"
        if not claude_md.exists():
            text = (TEMPLATES / "CLAUDE.md").read_text().replace("{{DISPLAY}}", args.display)
            claude_md.write_text(text)
            print(f"{repo}: created CLAUDE.md from the template")
        agents_md = repo / "AGENTS.md"
        if not agents_md.exists():
            agents_md.write_text((TEMPLATES / "AGENTS.md").read_text().replace("{{DISPLAY}}", args.display))
            print(f"{repo}: created AGENTS.md from the template")
        args.repos, args.workspace = [str(repo)], None
        cmd_sync(args)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    for name, fn in (("sync", cmd_sync), ("check", cmd_check)):
        s = sub.add_parser(name)
        s.add_argument("repos", nargs="*")
        s.add_argument("--workspace")
        s.set_defaults(fn=fn)
    n = sub.add_parser("new")
    n.add_argument("name")
    n.add_argument("--display", required=True)
    n.add_argument("--repo")
    n.add_argument("--repo-dir")
    n.add_argument("--description")
    n.set_defaults(fn=cmd_new)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
