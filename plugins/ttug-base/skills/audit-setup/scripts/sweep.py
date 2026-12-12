#!/usr/bin/env python3
"""Mechanical half of ttug-base:audit-setup. Reads only; prints facts, never verdicts.

usage: sweep.py --owner <github login> [--home <dir>] [--days <n>] <repo dir>...

Lines numbered L1, L2, ... are leads: each needs a verdict. The rest is context.

--home   the Claude config folder, or a checkout of its backup (default ~/.claude)
--owner  repos of this GitHub owner are "own"; in any other, only untracked files are read
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import time

ap = argparse.ArgumentParser()
ap.add_argument("--owner", required=True)
ap.add_argument("--home", default=os.path.expanduser("~/.claude"))
ap.add_argument("--days", type=int, default=14)
ap.add_argument("repos", nargs="+")
args = ap.parse_args()
HOME = os.path.expanduser("~")
CLAUDE = os.path.abspath(os.path.expanduser(args.home))
# In a cloud session ~ is the VM's: its ~/.claude, ~/.cache and ~/ paths say nothing about the owner's machine.
OWN_CLAUDE = os.path.join(HOME, ".claude")
MACHINE = os.environ.get("CLAUDE_CODE_REMOTE") != "true" and os.path.isdir(OWN_CLAUDE)
LIVE = os.path.realpath(CLAUDE) == os.path.realpath(OWN_CLAUDE)
if LIVE and not MACHINE:
    LIVE, CLAUDE = False, os.path.join(CLAUDE, "not-reached")


def git(repo, *cmd):
    r = subprocess.run(["git", "-C", repo, *cmd], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def short(path):
    return "~" + path[len(HOME):] if path == HOME or path.startswith(HOME + os.sep) else path


unread = set()


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except FileNotFoundError:
        return ""
    except OSError:
        unread.add(path)
        return ""


leads = 0


def section(title, lines):
    print(f"\n## {title}")
    print("\n".join(lines) if lines else "none")


def lead_section(title, lines):
    global leads
    first, leads = leads + 1, leads + len(lines)
    section(title, [f"L{i} {l}" for i, l in enumerate(lines, first)])


repos, skipped, common = [], [], {}
for r in sorted((os.path.abspath(os.path.expanduser(r)) for r in args.repos),
                key=lambda r: not os.path.isdir(f"{r}/.git")):  # main checkouts before linked worktrees
    g = git(r, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not g:
        skipped.append(f"not a git repo: {r}")
    elif g in common:
        skipped.append(f"a worktree of {os.path.basename(common[g])}: {r}")
    else:
        common[g] = r
        repos.append(r)
repos.sort()
if not repos:
    sys.exit("sweep: no git repo among the arguments")


def owner_of(repo):
    remotes = git(repo, "remote").splitlines()
    if not remotes:
        return ""
    m = re.search(r"[:/]([^/:]+)/[^/]+$", git(repo, "remote", "get-url", "origin" if "origin" in remotes else remotes[0]))
    return m.group(1) if m else "unknown"


# no remote at all: nobody else's, so the owner's
own = {r: owner_of(r).lower() in ("", args.owner.lower()) for r in repos}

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
    lines.append(f"{os.path.basename(r)} ({'team' if not own[r] else 'own' if owner_of(r) else 'own, no remote'}): {branch}, {dirty} uncommitted"
                 f"{', ' + track.group(0) if track else ''}; extra worktrees {len(trees) - 1}; "
                 f"other branches {[h for h in heads if h != branch]}; has {', '.join(has) or 'nothing'}")
section("Repos", lines)
if skipped:
    section("Skipped", [s.replace(HOME + os.sep, "~/") for s in skipped])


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
        # untracked or ignored, so the owner's and not the team's; a nested worktree lists as a folder
        others = git(r, "ls-files", "--others", "--", ".claude", "CLAUDE.local.md").splitlines()
        files += [f"{r}/{o}" for o in others if o.endswith(".md") and os.path.isfile(f"{r}/{o}")]
found = {}  # a symlinked settings file counts once, at its source; the folder it was found in resolves its links
for p in files:
    real = os.path.realpath(p)
    if "/history/" not in real and "/node_modules/" not in real:
        found.setdefault(real, set()).add(os.path.dirname(p))
files = list(found)
text = {p: read(p) for p in files}
state = "read live" if LIVE else f"read from the copy at {short(CLAUDE)}" if os.path.isdir(CLAUDE) else "NOT REACHED"
print(f"\n{len(files)} files read; the owner's ~/.claude: {state}")

# --- build-to-merge keys side by side ----------------------------------------
KEY = r"([A-Z][A-Za-z-]*(?: [a-z]+){0,3})(?: \([^)]*\))?"
machine_file = f"{CLAUDE}/build-to-merge.local.md"
bases = [os.path.basename(r) for r in repos]
settings = {f"{short(r) if bases.count(os.path.basename(r)) > 1 else os.path.basename(r)}/{n}": f"{r}/.claude/{n}" for r in repos
            for n in ("build-to-merge.md", "build-to-merge.local.md") if os.path.exists(f"{r}/.claude/{n}")
            and (own[r] or not git(r, "ls-files", "--", f"{r}/.claude/{n}"))}
if os.path.exists(machine_file):
    settings["machine file"] = machine_file
# the keys and their defaults, from build-to-merge's own list: an owner's checkout of it, else the installed plugin
lists = [p for r in repos if own[r] for p in glob.glob(f"{r}/plugins/*/skills/build-to-merge/settings.md")]
lists += sorted(glob.glob(os.path.expanduser("~/.claude/plugins/**/skills/build-to-merge/settings.md"), recursive=True),
                key=os.path.getmtime, reverse=True)
defaults, has_default = {}, False
for line in read(lists[0]).splitlines() if lists else []:
    cells = [c.strip() for c in line.strip("| ").split(" | ")]
    if cells[0] == "Key":
        has_default = cells[-1] == "Default"  # the machine keys' table has none, only examples
    m = re.match(r"`([A-Z][^`:(]*?)(?: \([^`]*)?:`$", cells[0])
    if m:
        defaults[m.group(1)] = re.split(r"[;(]| in a repo", cells[-1])[0].strip(" `") if has_default else ""
rows, lines = {}, []
for name, p in settings.items():
    t = read(p)
    # the form the skills read: a plain `Key: value` line; a repo file keeps them above its first heading
    rows[name] = dict(re.findall(rf"^{KEY}: *(.*)$", t if p == machine_file else re.split(r"\n#+ ", t)[0], re.M))
    for k in sorted(set(re.findall(rf"^\s*[-*] [*`]*{KEY}[*`]*:", t, re.M))):
        if k in defaults and k not in rows[name]:
            lines.append(f"{k} is written as a bullet, not as a key: {name}")
    for k, v in rows[name].items():
        if defaults and k not in defaults:
            lines.append(f"{k} is not a key build-to-merge knows: {name}")
        if v and v.strip(" `") == defaults.get(k):
            lines.append(f"{k}: {v} only repeats the default: {name}")
kinds = {n: "local" if n.endswith(".local.md") or n == "machine file" else "repo" for n in rows}
for k in sorted({k for v in rows.values() for k in v} if not defaults else set(defaults)):
    has = [n for n in rows if k in rows[n]]
    lacks = [n for n in rows if k not in rows[n] and kinds[n] in {kinds[h] for h in has} and n != "machine file"]
    if has and lacks and "machine file" not in has:  # a key the machine file sets holds for every repo
        lines.append(f"{k} is set in {', '.join(has)}; not in {', '.join(lacks)}")
section("Build-to-merge keys per file", [f"{n}: {', '.join(v) or '(no Key: value lines)'}" for n, v in rows.items()]
        + ([] if lists else ["the list of keys and defaults was not found, so neither was checked"]))
lead_section("Build-to-merge keys out of step", lines)

# --- notes: names, indexes, links -------------------------------------------
dirs = sorted({os.path.dirname(p) for p in md(f"{CLAUDE}/projects/*/memory/*.md")}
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
        front = re.match(r"---\n(.*?)\n---", t, re.S)
        name = re.search(r"^name:\s*(.+?)\s*$", front.group(1), re.M) if front else None
        if not front:
            lines.append(f"no frontmatter: {short(p)}")
        elif not name:
            lines.append(f"no name in its frontmatter: {short(p)}")
        elif name.group(1).strip("\"'") != b:
            lines.append(f"name is not the file name: {short(p)}")
        if not re.fullmatch(r"[a-z0-9-]+", b):
            lines.append(f"file name not kebab-case: {short(p)}")
        if index and not re.search(rf"(?<![\w-]){re.escape(b)}(?![\w-])", itext):
            lines.append(f"not in its index: {short(p)}")
        lines += [f"dead [[{l}]]: {short(p)}" for l in sorted(set(re.findall(r"\[\[([^\]|#]+)", t))) if l not in notes]
lead_section("Notes and memories", lines)

# --- references that no longer resolve ---------------------------------------
lines = []
for p, t in text.items():
    for ref in sorted(set(re.findall(r"`(~/[^`\s<>*$…]+)`", t)) | set(re.findall(r"\]\((~?[^)#\s:<>]+\.md)", t))):
        ref = re.sub(r":\d+(-\d+)?$", "", ref)
        if "..." in ref or ref.startswith("~/.cache/"):
            continue
        if ref.startswith("~"):
            targets = [os.path.expanduser(ref)] if MACHINE else []
            # off the machine, a backup copy answers for the kinds of file it holds
            if not MACHINE and os.path.isdir(CLAUDE) and re.match(r"~/\.claude/(rules|skills|bin|projects/[^/]+/memory)/", ref):
                targets = [CLAUDE + ref[9:]]
        elif ref.startswith("/"):  # GitHub resolves a leading slash from the repo's root
            targets = [git(os.path.dirname(p), "rev-parse", "--show-toplevel") + ref, ref]
        else:
            targets = [os.path.join(d, ref) for d in found[p] | {os.path.dirname(p)}]
        if targets and not any(os.path.exists(x) for x in targets):
            lines.append(f"missing {ref}: {short(p)}")
    for ref in sorted(set(re.findall(r"[\w./-]*(?:CLAUDE|SKILL|build-to-merge[\w.-]*)\.md:\d+", t))):
        lines.append(f"pins a line number, {ref}: {short(p)}")
    real_home = os.path.realpath(CLAUDE)
    if "build-to-merge" in os.path.basename(p) or p.startswith((f"{real_home}/build-to-merge/", f"{real_home}/rules/")):  # read as instructions, so a moved line misleads
        for ref in sorted(set(re.findall(r"[\w./-]+\.(?:[cm]?[jt]sx?|py|sh|ya?ml|json|sql):\d+(?:-\d+)?", t))):
            lines.append(f"pins a line number, {ref}: {short(p)}")
lead_section("References", lines)

# --- settings that drift or drop protection --------------------------------------


def config(path):
    try:
        data = json.loads(read(path))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


# auto mode never reads its rules from a repo's settings files (auto-mode-config docs, 2026-12-11)
auto = config(f"{CLAUDE}/settings.json").get("autoMode")
lines = [f"autoMode.{k} has no \"$defaults\", so it replaces the built-in entries: {short(CLAUDE)}/settings.json"
         for k, v in (auto if isinstance(auto, dict) else {}).items() if isinstance(v, list) and "$defaults" not in v]
for r in repos:
    entries = config(f"{r}/.claude-plugin/marketplace.json").get("plugins") if own[r] else None
    for e in [e for e in entries if isinstance(e, dict)] if isinstance(entries, list) else []:
        source = e.get("source")
        if e.get("description") and isinstance(source, str) and config(f"{r}/{source}/.claude-plugin/plugin.json").get("description"):
            lines.append(f"{e.get('name')}'s description is in marketplace.json and in its plugin.json: {short(r)}")
# a heavy command in a machine note's code, or in a machine script, on a line that doesn't name ttug-memcap
HEAVY = (r"(?:^|&& |; |\| )(?:(?:exec|env|then|timeout \S+) |[A-Z_0-9]+=\S+ )*"
         r"(npx (?:jest|tsc|vitest|playwright test|expo run)|(?:\./)?gradlew (?!--stop)"
         r"|(?:npm|yarn|pnpm) (?:run |exec )?(?:test|verify|typecheck|build|jest|tsc|vitest)\b)")
scripts = {p: read(p) for p in sorted(glob.glob(f"{CLAUDE}/bin/*")) if os.path.isfile(p)}
for p, t in list(text.items()) + list(scripts.items()):
    if p in scripts or p.startswith(os.path.realpath(CLAUDE) + os.sep):
        hits, fenced = set(), p in scripts
        for line in re.sub(r"\\\r?\n(?!\s*(?:```|~~~))", " ", t).splitlines():
            if p not in scripts and line.strip().startswith(("```", "~~~")):
                fenced = not fenced
            elif "ttug-memcap" not in line:
                for code in [line.strip()] if fenced else re.findall(r"`([^`]+)`", line):
                    hits.update(h.strip() for h in re.findall(HEAVY, code))
        if hits:
            lines.append(f"heavy command without ttug-memcap, {', '.join(sorted(hits))}: {short(p)}")
memories = {os.path.basename(p)[:-3] for p in md(f"{CLAUDE}/projects/*/memory/*.md")}
for p, t in scripts.items() if memories else ():  # a backup without the memories can't say one is gone
    lines += [f"names a memory that is gone, {m}: {short(p)}" for m in
              sorted(set(re.findall(r"\bmemory:? `?([a-z0-9]+(?:-[a-z0-9]+){2,})", t))) if m not in memories]
lead_section("Settings and machine files", lines)

# --- permission rules for an MCP server that is gone ------------------------------

if MACHINE:
    mine = config(f"{HOME}/.claude.json")
    servers = set(mine.get("mcpServers") or {})
    for project in (mine.get("projects") or {}).values():
        servers |= set(project.get("mcpServers") or {})
    for r in repos:
        servers |= set(config(f"{r}/.mcp.json").get("mcpServers") or {})
    lines = []
    for p in [f"{CLAUDE}/settings.json"] + [f"{r}/.claude/{n}" for r in repos for n in ("settings.json", "settings.local.json")
                                            if own[r] or not git(r, "ls-files", "--", f"{r}/.claude/{n}")]:
        rules = config(p).get("permissions") or {}
        named = [x.split("__")[1] for k in ("allow", "ask", "deny") for x in rules.get(k) or [] if x.startswith("mcp__")]
        # a plugin's, a claude.ai connector's or the app's own servers are in no file here
        lines += [f"a permission rule names {s}, a server in no config read: {short(p)}" for s in sorted(set(named))
                  if s not in servers and not re.match(r"plugin_|claude_ai_|ccd_|claude-", s)]
    lead_section("Permission rules for MCP servers", lines)
else:
    section("Permission rules for MCP servers", ["not checked: this is not the owner's machine"])

# --- commands a cloud session refuses ----------------------------------------
lines = []
for p, t in text.items():
    hits = re.findall(r"\bgh (?:issue|project|pr|repo view)\b(?: [a-z]+)?|\bgh api graphql", t)
    if hits:
        count = ", ".join(f"{h} x{hits.count(h)}" for h in sorted(set(hits)))
        lines.append(f"{short(p)}: {count}")
lead_section("GitHub GraphQL commands (cloud sessions refuse them)", lines)

# --- the same sentence in two files -------------------------------------------
where = {}
for p, t in text.items():
    for s in re.split(r"(?<=[.!?:])\s+|\n", re.sub(r"```.*?```", "", t, flags=re.S)):
        k = re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()
        if len(k) >= 70:
            where.setdefault(k, {}).setdefault(p, s.strip())
dupes = [(k, v) for k, v in where.items() if len(v) > 1]
lead_section("Same sentence in more than one file",
             [f"{' | '.join(short(p) for p in v)}: {next(iter(v.values()))[:140]}" for _, v in dupes])

# --- machine leftovers, live folder only ----------------------------------------
if MACHINE:
    lines = []
    names = branches | worktree_names
    for d in sorted(glob.glob(f"{HOME}/.cache/*-logs")):
        kids = [k for k in sorted(os.listdir(d)) if os.path.isdir(f"{d}/{k}")]
        if len(kids) < len(os.listdir(d)) or not kids:
            lines.append(f"{'loose files beside the branch folders' if os.listdir(d) else 'empty'}: {short(d)}")
        for k in kids:
            if any(b.startswith(k + "/") for b in branches):  # <branch> with a slash nests: look one level down
                kids += [f"{k}/{g}" for g in sorted(os.listdir(f"{d}/{k}")) if os.path.isdir(f"{d}/{k}/{g}")]
            elif k not in names:
                age = (time.time() - os.path.getmtime(f"{d}/{k}")) / 86400
                lines.append(f"no branch or worktree named for it, {age:.0f} days old: {short(d)}/{k}")
    loose = [p for p in glob.glob(f"{HOME}/.cache/*.log") if os.path.isfile(p)]
    if loose:
        lines.append(f"{len(loose)} loose .log files in ~/.cache, the newest "
                     f"{(time.time() - max(map(os.path.getmtime, loose))) / 86400:.0f} days old")
    lead_section("Logs", lines)
    callers = [f"{HOME}/{f}" for f in (".claude.json", ".bashrc", ".bash_profile", ".profile", ".zshrc", ".zprofile")]
    callers += [p for d in [OWN_CLAUDE] + [f"{r}/.claude" for r in repos] for p in glob.glob(f"{d}/settings*.json")]
    callers += [f"{r}/.mcp.json" for r in repos] + glob.glob(f"{OWN_CLAUDE}/bin/*")
    callers += glob.glob(f"{HOME}/.config/systemd/user/*.*") + glob.glob(f"{HOME}/Library/LaunchAgents/*.plist")
    callers += [p for p in glob.glob(f"{OWN_CLAUDE}/skills/**/*", recursive=True) if not p.endswith(".md")]
    used = dict(text)
    used.update({p: read(p) for p in callers if os.path.isfile(p)})
    cron = subprocess.run("crontab -l", shell=True, capture_output=True, text=True).stdout
    lines = [f"{short(p)}" for p in sorted(glob.glob(f"{OWN_CLAUDE}/bin/*")) if os.path.isfile(p)
             and os.path.basename(p) not in cron and not any(os.path.basename(p) in t for q, t in used.items() if q != p)]
    lead_section("Machine scripts not mentioned in any file read (something else may still call one)", lines)
else:
    section("Logs, and machine scripts nothing mentions", ["not checked: this is not the owner's machine"])

# --- what changed lately: the first place to look for text left behind -----------
lines = []
for r in repos + ([CLAUDE] if HOME_IS_REPO and CLAUDE not in repos else []):
    if r == CLAUDE or own.get(r):  # not automatic, time-stamped commits
        log = git(r, "log", f"--since={args.days} days ago", "--format=%h %cs %s", "--extended-regexp",
                  "--invert-grep", "--grep=[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]+Z")
        lines += [f"{os.path.basename(r)} {l}" for l in log.splitlines()]
section(f"Changed in the last {args.days} days", lines)
if unread:
    section("Could not be read", [short(p) for p in sorted(unread)])
print(f"\n{leads} leads")
