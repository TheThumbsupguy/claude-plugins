#!/usr/bin/env python3
"""Mechanical half of ttug-base:audit-setup. Reads only; prints facts, never verdicts.

usage: sweep.py --owner <github login> [--home <dir>] <repo dir>...

--home   the Claude config folder, or a checkout of its backup (default ~/.claude)
--owner  repos of this GitHub owner are "own"; in any other, only untracked files are read
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import time

ap = argparse.ArgumentParser()
ap.add_argument("--owner", required=True)
ap.add_argument("--home", default=os.path.expanduser("~/.claude"))
ap.add_argument("repos", nargs="+")
args = ap.parse_args()
HOME = os.path.expanduser("~")
CLAUDE = os.path.abspath(os.path.expanduser(args.home))
# In a cloud session ~ is the VM's: its ~/.claude, ~/.cache and ~/ paths say nothing about the owner's machine.
REMOTE = os.environ.get("CLAUDE_CODE_REMOTE") == "true"
DEFAULT = os.path.realpath(CLAUDE) == os.path.realpath(os.path.expanduser("~/.claude"))
LIVE = DEFAULT and not REMOTE and os.path.isdir(CLAUDE)
if DEFAULT and not LIVE:
    CLAUDE = os.path.join(CLAUDE, "not-reached")


def git(repo, *cmd):
    r = subprocess.run(["git", "-C", repo, *cmd], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def short(path):
    return "~" + path[len(HOME):] if path == HOME or path.startswith(HOME + os.sep) else path


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def section(title, lines, empty="none"):
    print(f"\n## {title}")
    print("\n".join(lines) if lines else empty)


repos, skipped = [], []
for r in args.repos:
    r = os.path.abspath(os.path.expanduser(r))
    (repos if git(r, "rev-parse", "--git-dir") else skipped).append(r)
if not repos:
    sys.exit("sweep: no git repo among the arguments")


def owner_of(repo):
    m = re.search(r"[:/]([^/:]+)/[^/]+$", git(repo, "remote", "get-url", "origin"))
    return m.group(1) if m else ""


own = {r: owner_of(r).lower() == args.owner.lower() for r in repos}

# --- repos -----------------------------------------------------------------
lines, worktree_names, branches = [], set(), set()
for r in repos:
    branch = git(r, "branch", "--show-current") or "detached"
    dirty = len(git(r, "status", "--porcelain").splitlines())
    track = re.search(r"\[.*\]", (git(r, "status", "-sb").splitlines() or [""])[0])
    trees = [l[9:] for l in git(r, "worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ")]
    heads = git(r, "for-each-ref", "refs/heads", "--format=%(refname:short)").splitlines()
    branches.update(h.replace("/", "-") for h in heads)
    branches.update(heads)
    worktree_names.update(os.path.basename(t) for t in trees[1:])
    has = [f for f in ("CLAUDE.md", "CLAUDE.local.md", ".claude/rules", ".claude/skills", ".claude/settings.json",
                       ".claude/settings.local.json", ".claude/build-to-merge.md", ".claude/build-to-merge.local.md")
           if os.path.exists(os.path.join(r, f))]
    lines.append(f"{os.path.basename(r)} ({'own' if own[r] else 'team'}): {branch}, {dirty} uncommitted"
                 f"{', ' + track.group(0) if track else ''}; extra worktrees {len(trees) - 1}; "
                 f"other branches {[h for h in heads if h != branch]}; has {', '.join(has) or 'nothing'}")
section("Repos", lines)
if skipped:
    section("Not a git repo, skipped", [short(s) for s in skipped])


# --- the files to compare --------------------------------------------------
def md(pattern):
    return sorted(p for p in glob.glob(pattern, recursive=True) if os.path.isfile(p))


files = md(f"{CLAUDE}/rules/**/*.md") + md(f"{CLAUDE}/build-to-merge*.md") + md(f"{CLAUDE}/build-to-merge/*.md")
files += md(f"{CLAUDE}/CLAUDE.md") + md(f"{CLAUDE}/projects/*/memory/*.md")
HOME_IS_REPO = os.path.realpath(git(CLAUDE, "rev-parse", "--show-toplevel") or "/") == os.path.realpath(CLAUDE)
# what the folder's own git ignores (skills synced from elsewhere) is not the owner's to edit
files += [p for p in md(f"{CLAUDE}/skills/**/*.md") if not (HOME_IS_REPO and git(CLAUDE, "check-ignore", "--", p))]
for r in repos:
    local = [p for p in (f"{r}/CLAUDE.local.md", f"{r}/.claude/build-to-merge.md", f"{r}/.claude/build-to-merge.local.md")
             if os.path.exists(p)]
    if own[r]:
        files += md(f"{r}/*.md") + local + md(f"{r}/docs/**/*.md") + md(f"{r}/plugins/**/*.md")
        files += [p for d in ("agents", "commands", "rules", "skills") for p in md(f"{r}/.claude/{d}/**/*.md")]
    else:
        files += [p for p in local if not git(r, "ls-files", "--", p)]
seen, uniq = set(), []
for p in files:  # a symlinked settings file counts once, at its source
    real = os.path.realpath(p)
    if real not in seen and "/history/" not in real and "/node_modules/" not in real:
        seen.add(real)
        uniq.append(real)
files = uniq
text = {p: read(p) for p in files}
state = "read live" if LIVE else f"read from the copy at {short(CLAUDE)}" if os.path.isdir(CLAUDE) else "NOT REACHED"
print(f"\n{len(files)} files read; the owner's ~/.claude: {state}")

# --- build-to-merge keys side by side ----------------------------------------
rows = {}
for r in repos:
    for name in ("build-to-merge.md", "build-to-merge.local.md"):
        p = f"{r}/.claude/{name}"
        if not os.path.exists(p) or (not own[r] and git(r, "ls-files", "--", p)):
            continue
        # only the form the skills read: a plain `Key: value` line above the first heading
        keys = re.findall(r"^([A-Z][A-Za-z -]*(?: \([^)]*\))?): ", read(p).split("\n## ")[0], re.M)
        rows[f"{os.path.basename(r)}/{name}"] = keys
p = f"{CLAUDE}/build-to-merge.local.md"
if os.path.exists(p):
    rows["machine file"] = re.findall(r"^([A-Z][A-Za-z -]*):(?: |$)", read(p), re.M)
section("Build-to-merge keys per file", [f"{k}: {', '.join(v) or '(no Key: value lines)'}" for k, v in rows.items()])

# --- notes: names, indexes, links -------------------------------------------
dirs = sorted({os.path.dirname(p) for p in files if os.path.basename(p) == "MEMORY.md"}
              | {d for r in repos if own[r] for d in glob.glob(f"{r}/docs/notes")})
notes = {os.path.basename(p)[:-3] for d in dirs for p in md(f"{d}/*.md")}
lines = []
for d in dirs:
    index = [p for p in (f"{d}/MEMORY.md", f"{d}/README.md", f"{d}/INDEX.md", f"{d}/../README.md") if os.path.exists(p)]
    itext = "".join(read(p) for p in index)
    if not index:
        lines.append(f"no index: {short(d)}")
    for p in md(f"{d}/*.md"):
        b, t = os.path.basename(p)[:-3], read(p)
        if b in ("MEMORY", "README", "INDEX"):
            continue
        m = re.search(r'^name:\s*"?([^"\n]+)', t, re.M)
        if not t.startswith("---"):
            lines.append(f"no frontmatter: {short(p)}")
        elif not m or m.group(1).strip() != b:
            lines.append(f"name is not the file name: {short(p)}")
        if not re.fullmatch(r"[a-z0-9-]+", b):
            lines.append(f"file name not kebab-case: {short(p)}")
        if index and b not in itext:
            lines.append(f"not in its index: {short(p)}")
        lines += [f"dead [[{l}]]: {short(p)}" for l in sorted(set(re.findall(r"\[\[([^\]|#]+)", t))) if l not in notes]
section("Notes and memories", lines)

# --- references that no longer resolve ---------------------------------------
lines = []
for p, t in text.items():
    for ref in sorted(set(re.findall(r"`(~/[^`\s<>*$…]+)`", t)) | set(re.findall(r"\]\((~?[^)#\s:<>]+\.md)", t))):
        target = os.path.expanduser(ref) if ref.startswith("~") else os.path.join(os.path.dirname(p), ref)
        if "..." in ref or ref.startswith("~/.cache/") or (ref.startswith("~") and not LIVE):
            continue
        if not os.path.exists(re.sub(r":\d+(-\d+)?$", "", target)):
            lines.append(f"missing {ref}: {short(p)}")
    for ref in sorted(set(re.findall(r"[\w./-]*(?:CLAUDE|SKILL|build-to-merge[\w.-]*)\.md:\d+", t))):
        lines.append(f"pins a line number, {ref}: {short(p)}")
section("References", lines)

# --- commands a cloud session refuses ----------------------------------------
lines = []
for p, t in text.items():
    hits = re.findall(r"\bgh (?:issue|project|pr|repo view)\b(?: [a-z]+)?|\bgh api graphql", t)
    if hits:
        count = ", ".join(f"{h} x{hits.count(h)}" for h in sorted(set(hits)))
        lines.append(f"{short(p)}: {count}")
section("GitHub GraphQL commands (cloud sessions refuse them)", lines)

# --- the same sentence in two files -------------------------------------------
where = {}
for p, t in text.items():
    for s in re.split(r"(?<=[.!?:])\s+|\n", re.sub(r"```.*?```", "", t, flags=re.S)):
        k = re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()
        if len(k) >= 70:
            where.setdefault(k, {}).setdefault(p, s.strip())
dupes = [(k, v) for k, v in where.items() if len(v) > 1]
section("Same sentence in more than one file",
        [f"{' | '.join(short(p) for p in v)}: {next(iter(v.values()))[:140]}" for _, v in dupes])

# --- machine leftovers, live folder only ----------------------------------------
if LIVE:
    lines = []
    for d in sorted(glob.glob(f"{HOME}/.cache/*-logs")):
        kids = sorted(os.listdir(d))
        if not any(os.path.isdir(f"{d}/{k}") for k in kids):
            lines.append(f"{'loose files, no branch folder' if kids else 'empty'}: {short(d)}")
            continue
        for k in kids:
            if k not in branches and k not in worktree_names:
                age = (time.time() - os.path.getmtime(f"{d}/{k}")) / 86400
                lines.append(f"no branch or worktree named for it, {age:.0f} days old: {short(d)}/{k}")
    section("Logs", lines)
    used = "\n".join(text.values()) + "".join(read(p) for p in glob.glob(f"{CLAUDE}/bin/*") if os.path.isfile(p))
    callers = [f"{CLAUDE}/settings.json", f"{HOME}/.bashrc", f"{HOME}/.profile", f"{HOME}/.zshrc"]
    callers += glob.glob(f"{HOME}/.config/systemd/user/*.*") + glob.glob(f"{HOME}/Library/LaunchAgents/*.plist")
    used += "".join(read(p) for p in callers if os.path.isfile(p))
    lines = [f"{short(p)}" for p in sorted(glob.glob(f"{CLAUDE}/bin/*"))
             if os.path.isfile(p) and len(re.findall(re.escape(os.path.basename(p)), used)) <= read(p).count(os.path.basename(p))]
    section("Machine scripts nothing mentions", lines)
else:
    section("Logs, and machine scripts nothing mentions", ["not checked: this is not the owner's machine"])

# --- what changed lately: the first place to look for text left behind -----------
lines = []
for r in repos + ([CLAUDE] if HOME_IS_REPO and CLAUDE not in repos else []):
    if r == CLAUDE or own.get(r):
        log = git(r, "log", "--since=14 days ago", "--format=%h %cs %s", "-n", "8", "--extended-regexp",
                  "--invert-grep", "--grep=[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]+Z")  # not automatic, time-stamped commits
        lines += [f"{os.path.basename(r)} {l}" for l in log.splitlines()]
section("Changed in the last 14 days", lines)
