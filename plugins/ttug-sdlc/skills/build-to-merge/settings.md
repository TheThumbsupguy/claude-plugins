<!-- Part of ttug-sdlc:build-to-merge. The settings format every repo uses. -->

# Settings format

Each settings file is a list of `Key: value` lines, one per setting, holding only what differs from the defaults. A value names the tool to use when there is one. A value too long for one line points to a `## <Heading>` further down the same file, where the long form lives. To write a fence, end the value in `fence: <who>`. Some keys are fences by themselves: `Merge: ask`, `Mockups: on` and `Code tour: on`. What a fence does is in SKILL.md's stop table.

```
# Build to merge — <repo>

Code tour: on
Verify: yarn verify
Check for real (gameplay): play-test after the PR opens · fence: <who> · see Play-test
Merge: ask

## Play-test
<the long form>
```

## Keys — `.claude/build-to-merge.md` (the repo's rules)

Every ttug-sdlc skill reads its settings from these files; this is the one list of keys. The Step column names the build-to-merge step, or the skill that reads the key.

| Key | Step | Example | Default |
| :-- | :-- | :-- | :-- |
| `Scope:` | 1 | `a GitHub issue with a label` | an issue, or the owner's own words |
| `Mockups:` | 1b | `on · 960×540 · canvas saved to <path>` | off |
| `Worktree:` | 2 | `~/dev/<repo>-wt-<name>, branch feat/<slug>` | in-repo `.claude/worktrees/<name>` |
| `Build:` | 3 | `spec and code commits separate` | the repo's own commit style |
| `Verify:` | 4 | `yarn verify` | a `verify` script, else lint + typecheck + tests |
| `Check for real (<type>):` | 5 | `Check for real (UI): device walk on staging` | none |
| `Reviews:` | 6 | `3` | 2 (a repo may set 1, never 0; a call's `reviews <n>` can raise it) |
| `Code tour:` | 6b | `on` | off |
| `PR:` | 7 | `draft`, or `draft · ready after the play-test` | ready for review; a draft is marked ready once the body is right |
| `CI:` | 7 | `wait 5 minutes for checks` | read from workflow files |
| `Merge:` | 8 | `ask`, or `second approver · fence: <who>` | straight after green CI |
| `Admin merge:` | 8 | `allowed on <owner>'s word · required checks: validate, audit` | not allowed |
| `Record:` | 9 | `follow-ups updated` | none |
| `Fence:` | any | `step 3 waits for <who>` | none |
| `Environments:` | 5 | `see Environments` (each one: what it has for real, what it lacks, how to reach it; cheapest first; and which steps need the owner: shared backends, secrets, production writes) | none: report what the tests faked, touch nothing |
| `Readout:` | drive-browser, video-evidence | `window.__game.debug()` | none: read the page |

## Keys — `.claude/build-to-merge.local.md` (this repo on this machine) and `~/.claude/build-to-merge.local.md` (every repo on this machine)

| Key | Example |
| :-- | :-- |
| `Browser:` | `chrome-profile start e2e 9222` (drive-browser, on a machine whose `~/.claude/bin/ttug-browser-mcp` attaches to its own browser: the launcher and its port) |
| `Videos:` | `~/.cache/<repo>-logs/<branch>/videos/` (video-evidence: raw videos only; frame sheets go where the repo keeps evidence) |
| `Ports:` | `main checkout 5173 · iPhone Metro 8090` (only ports something holds fixed; a worktree's server picks a free one, see One-instance resources) |
| `Logs:` | `~/.cache/<repo>-logs/<branch>/` |
| `Rig:` | `<path to the device-walk rig file>` |

## One-instance resources

Things that exist once, and how sessions share them without waiting on each other (#40). Measured 2026-12-11 UTC on a WSL2 box (mirrored networking, 31.7 GB host, a 20 GB VM).

| Resource | Answer | How |
| :-- | :-- | :-- |
| **Ports** | Parallel | A worktree's dev server takes a port the OS picks at start: two `vite --port 0 --strictPort` started at once each printed a different free port, and Windows reached both at `localhost`. A tool that needs the port before it starts (Playwright's `webServer`) gets one the same way: `python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])'`. `Ports:` names only a port something holds fixed: the main checkout's, a fixed URL's |
| **Browser** | Parallel | Each session works in its own tab (`drive-browser`). The plugin's headless Chrome is the session's own; a machine launcher (`Browser:`) may share one Chrome per project folder, and a session then stops it only when no other live session uses it. Never two controllers on one Chrome |
| **Emulator** | Parallel, admitted by the free memory where it runs | One per session (`device-walk`). An emulator on another OS (Windows, under WSL) is outside `ttug-memcap`'s reach: boot one only while that OS has the emulator's hold plus a fifth of its memory free. Measured: a Pixel 7 API 35 AVD set to 2 GB RAM held about 4 GB on Windows, and two booted and ran side by side. The WSL VM can still grow into that room up to its own cap. No emulator in a cloud session (no KVM, #47) |
| **Phone** | Kept: one device | Used only for the rows an emulator cannot walk (a real card reader, the store build, real hardware); a session asks live peers before taking it |
| **Play-test** | Kept: the owner's hands | What it plays is parallel: each PR's build on its own worktree port, so several can be played side by side. A run done in a cloud session is played from a local worktree of its branch: no route from the cloud VM to the owner's browser is known. A public tunnel (a quick Cloudflare tunnel) reaches any device but publishes the build, so it runs only on the owner's go; unmeasured from the cloud |
