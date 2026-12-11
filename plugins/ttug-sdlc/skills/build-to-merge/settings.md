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
| `Ports:` | `main checkout 5173` (only ports something holds fixed; a worktree's server picks a free one, see One-instance resources) |
| `Logs:` | `~/.cache/<repo>-logs/<branch>/` |
| `Rig:` | `<path to the device-walk rig file>` |

## One-instance resources

Things that exist once, and how sessions share them (#40). Measured 2026-12-11 UTC on a WSL2 box (mirrored networking, a 31.7 GB host, a VM capped at 20 GB then, 18 GB since to leave room for an emulator).

| Resource | Answer | How |
| :-- | :-- | :-- |
| **Ports** | Parallel, where nothing needs a fixed origin | A worktree's dev server takes a port the OS picks at start: two `vite --port 0 --strictPort` started at once each printed a different free port, and Windows reached both at `localhost`. Note the port it printed where clean-up and the owner will find it (the `Logs:` folder, and the play-test URL). A tool that needs the port before it starts (Playwright's `webServer`) gets one picked just before: `python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])'`. That port is only likely still free, so such a run sets `reuseExistingServer: false`, and a taken port then fails it instead of testing another branch's server. A port changes the origin: saved browser state does not carry over, and a repo whose backend, sign-in or bundler allows only a fixed origin or port keeps a fixed port per worktree. `Ports:` names those fixed ports |
| **Browser** | Parallel | Each session works in its own tab (`drive-browser`). The plugin's headless Chrome is the session's own. A machine launcher (`Browser:`) may give sessions in one project folder one shared Chrome, each with its own MCP server; a shared one is left running for the owner to stop. Never a Playwright CDP run on a Chrome an MCP server drives |
| **Emulator** | One, taken in turn | Where it runs outside the VM (Windows, under WSL), `ttug-memcap` can't admit it, so the machine keeps room for one emulator and runs one at a time. Measured: a Pixel 7 API 35 AVD set to 2 GB RAM held about 4 GB on Windows, and Windows' own use was about 9.2 GB of the 31.7 GB host, so with the VM capped at 18 GB one fits beside a full VM. A session boots the AVD the rig names, without asking, when `adb devices` lists no emulator. One listed is taken: do the steps that need no emulator, then look again, as with `no room`, and ask the owner only when nothing else is left. Two sessions booting the same AVD at once can't both get it: the second boot fails (`Running multiple emulators with the same AVD`, exit 1). Whoever booted it stops it when the walk ends (`adb -s <serial> emu kill`). Two at once fit only while the VM is small: not a rule. No emulator in a cloud session (no KVM, #47) |
| **Phone** | Kept on the owner's go | One device, which the owner connects: used only for the rows an emulator can't walk (hardware an emulator lacks, a store build) |
| **Play-test** | Kept: the owner's hands | What it plays is parallel: each PR's build on its own worktree port, so several can be played side by side. A run done in a cloud session is played from a local worktree of its branch: no route from the cloud VM to the owner's browser is known. A public tunnel (a quick Cloudflare tunnel, no account) reaches any device but publishes the build, so it runs only on the owner's go. Measured on that box: a game's page and its 1.5 MB bundle each loaded through one in under a second, and the link went dead (530) when the tunnel stopped. A new tunnel's host does not resolve at once, and a lookup through the machine's own resolver too early cached "no such name" there for minutes, while 1.1.1.1 resolved it. So check it only through a public resolver, never the local one (no browser either): `curl -sL --max-time 10 -o /dev/null -w '%{http_code}' --doh-url https://1.1.1.1/dns-query https://<host>/`, every few seconds in a background until-loop. Any status but 000 or 530 means it is up; still not up after two minutes is a stop to report. Hand out the link after that, and stop the tunnel when the play-test ends. Unmeasured from the cloud |
