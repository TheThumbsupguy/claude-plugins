# claude-plugins

TheThumbsupguy's personal [Claude Code](https://claude.com/claude-code) plugin marketplace.

## Install

```
/plugin marketplace add TheThumbsupguy/claude-plugins
/plugin install ttug-sdlc@thethumbsupguy
/plugin install ttug-base@thethumbsupguy
```

For cloud sessions, add the marketplace and plugins at claude.ai/customize/plugins. Desktop ignores that synced copy, so also install at user scope locally.

## Plugins

### ttug-sdlc

Agentic SDLC tooling.

- `/ttug-sdlc:build-to-merge` — takes one change from a scope to merged and cleaned up: a check that this session can finish the job, before anything is built (one that can't says so and where to start it; nothing hands a run from one to the other); worktree, build, verify, a real-system check (step 5: what did the tests fake, checked in the cheapest environment that has it for real), review (Claude Code's `/code-review`, which applies the review rules in the repo's CLAUDE.md), PR, merge, then cleanup (worktree, local and remote branch, main pulled). Runs the same in local and cloud sessions: GitHub steps use `gh api` REST, and the remote branch goes with the repo's delete-on-merge setting, so turn that on. In a cloud session a draft is marked ready through the cloud's own `ccr/ready_for_review` route, since GraphQL is refused there; a branch the setting did not remove is left; an admin merge there went past a missing required review under classic protection, as it does locally (measured 2026-12-09). Every call runs to the merge by default, in your own repos and a team's ("open a PR" keeps the merge for you). Add `ask` to confirm the scope and the merge yourself, `draft` to stop at a draft PR for someone else to review, `reviews <n>` for more than the default two review rounds, `admin` to merge as admin on green CI with no normal merge tried first, in a repo whose `.claude/build-to-merge.md` has an `Admin merge:` line (ignored elsewhere; `Admin merge: default` does it on every run, with the limits in `admin-merge.md`). Reads a `.claude/build-to-merge.md` in the consuming repo for that repo's own commands, rules and fences (plus an untracked `.claude/build-to-merge.local.md` for one machine's limits), written as `Key: value` lines — the keys are in `skills/build-to-merge/settings.md`; without one it uses defaults. To know where to start a job, read that file's `Local only:` line (the types of work that need your machine), or ask any session "where can this run?" for one word per job: `Either`, `Local` or `Not yet`. To leave a run nothing to ask, `/ttug-sdlc:build-to-merge prepare <issues>` settles its choices, mockups and keys ahead of time and sets the issue to `Todo` (`Draft` while a question is open; a `ready` label where a status can't be set). Optional steps: mockups (1b) and a code tour (6b), each switched on in that file.
- `ttug-memcap <log> -- <command>` — a command on the Bash PATH while the plugin is enabled (its SessionStart hook adds the plugin's `scripts/`; a top-level `bin/` would stop claude.ai publishing the plugin to cloud sessions), for heavy jobs (builds, test suites, typechecks). On a machine several sessions share, it caps the job's memory at the most that command held there before plus a quarter, and starts it at once if the machine has room, else exits 75 at once: sessions never wait on each other. It learns each command's peak itself; no settings, no setup. Admission needs Linux with systemd user sessions (255 measured) and the unified cgroup v2 hierarchy. Where there is no systemd (a container, a cloud VM, macOS) it runs the command directly; where systemd runs but cannot cap, it stops rather than run uncapped. build-to-merge's `heavy-jobs.md` reads its outcomes.
- `browser` — the plugin's own MCP server (chrome-devtools-mcp), started wherever the plugin is enabled. It launches its own headless Chrome, so browser checks need no setup where node and Google Chrome are installed, as in a cloud session (measured, #38). An x64 Linux machine with no Chrome gets Chromium from the npm registry instead, for sandboxes that refuse Google's download host. A machine that drives a browser of its own puts a launcher at `~/.claude/bin/ttug-browser-mcp`, and the server hands over to it.
- `/ttug-sdlc:drive-browser` — drives a real browser page through the plugin's `browser` server to check a change: your own tab, the cheapest read that answers the question (script, then snapshot, then screenshot), held keys for games, nothing left behind.
- `/ttug-sdlc:device-walk` — walks a change on an Android phone or emulator over adb, checking each step on the phone and in the backend or third party. Plan, run, report, resume; the machine's facts come from a rig file the repo settings name.
- `/ttug-sdlc:playtest` — the owner's bulk play-test, off the merge path: builds and serves the default branch once, turns the `Play-test:` lines of every PR merged since the last `playtested/*` tag into a checklist issue, files a linked issue per failure, and tags the commit played. A repo opts in with `Play-test: bulk`; options on that line have a skill walk the items first (a phone app), or keep the whole record in another repo (a team's repo).
- `/ttug-sdlc:video-evidence` — records what a change does on screen (Android device, browser page, Playwright run) and reads it back as numbered frame sheets. Numbers first, video for visual questions. The consuming repo's settings name where videos go.

### ttug-base

Base config that loads the same in local and cloud sessions (cloud tested 2026-12-02: synced from claude.ai, a temporary SessionStart hook fired, Brief active; the hook was then removed).

- Output style **Brief**, forced on wherever the plugin is enabled (it forks the built-in Concise style) — the writing rules: lead with the result, short by default, say what a claim rests on, never infer a date or time, brevity on every surface. Plus working rules (prove the mechanism first, check the source, prefer native, and others).
- `/ttug-base:read-session` — reads what another session did (prompt, each tool call, final report) with the native tool each side has: `RemoteTrigger`'s `get_run_log` from a local session, the built-in `claude-code-remote` tools from a cloud one, Desktop's session tools in Desktop. Outside Desktop's own tools, a local session is readable only with Remote Control on: Desktop's "Connect new sessions to Remote Control" setting, or `claude --remote-control` for a CLI session. The skill lists the routes measured and the ones untested.
- `/ttug-base:audit-setup` — audits where the owner's Claude setup keeps things across all their repos (CLAUDE.md files, `~/.claude` rules, skills and auto-memory, notes, build-to-merge settings, leftover logs): duplicates, text a later change left behind, and the repo that breaks the others' pattern. A read-only sweep script finds leads, Claude proves each one, and nothing changes until the owner says so. It covers what the native `/doctor prompt-audit` doesn't. In a cloud session it audits the repos that session has and names what it couldn't reach.

## Updating

To pick up new versions:

```
/plugin marketplace update thethumbsupguy
```

Versioning is commit-SHA based (no semver yet), so each push is a new version.
