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
| `Scope:` | 1 | `a Linear ticket` | an issue, or the owner's own words |
| `Mockups:` | 1b | `on · 960×540 · canvas saved to <path>` | off |
| `Worktree:` | 2 | `~/dev/<repo>-wt-<name>, branch feat/<slug>` | in-repo `.claude/worktrees/<name>`; the branch as SKILL.md's Names says |
| `Build:` | 3 | `spec and code commits separate` | commits as SKILL.md's Names says |
| `Verify:` | 4 | `yarn verify` | a `verify` script, else lint + typecheck + tests |
| `Check for real (<type>):` | 5 | `Check for real (UI): device walk on staging` | none |
| `Local only:` | 1 | `phone screens and offline sync (walked on the emulator)`: the types of work that can't finish in a cloud session, each with why, in words the owner can match against a job before starting a session. Keep it where a cloud session reads it: committed, or where the owner's instructions point | none named; a step that needs something only the owner's machine has (What a cloud session has, below) is still local |
| `Prepare:` | 1 | `the story folder's README, linked from the ticket`: where a prepared job's `## Ready` section is saved | a comment on the issue, with the status `Todo` (a `ready` label where a status can't be set) |
| `Reviews:` | 6 | `3` | 2 (a repo may set 1, never 0; a call's `reviews <n>` can raise it) |
| `Code tour:` | 6b | `on` | off |
| `PR:` | 7 | `draft`, or `draft · ready after the play-test` | ready for review; a draft is marked ready once the body is right |
| `CI:` | 7 | `wait 5 minutes for checks` | read from workflow files |
| `Play-test:` | 7 | `bulk`, with `· walk: <skill>` when a skill walks the items first `· record in <owner>/<repo>` when nothing may be written to the repo played, and `· from <sha>` for where the first play-test starts (the owner plays merged changes in bulk with `ttug-sdlc:playtest`; each PR body gets a `Play-test:` line; replaces a fenced step 5 play-test, whose line is removed, along with `ready after the play-test` in `PR:`) | none: a play-test, if any, is a step 5 check the repo names |
| `Merge:` | 8 | `ask`, `straight after green CI`, or `second approver · fence: <who>` | straight after green CI |
| `Admin merge:` | 8 | `allowed on <owner>'s word · required checks: validate, audit`, or `default · required checks: …` (the owner's standing word, see `admin-merge.md`) | not allowed |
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
| `Emulator:` | `Emulator: <command>`: the command that takes the machine's one emulator (device-walk, where the emulator runs outside `ttug-memcap`: checks and boots under one lock, see One-instance resources). Called `<command> <rig's AVD>` to take it, `<command> check` to read whether one could be taken now (none running, and room), booting nothing |
| `Phone:` | `Phone: <command>`: the command for a phone the rig marks `Test phone: yes` (device-walk, see One-instance resources). Called with the rig's serial: `<command> take <serial>` claims, connects, wakes and unlocks it and prints the adb serial to use (another one over wireless); `<command> release <serial>` gives it back; `<command> check <serial>` reads whether it is free |

## One-instance resources

Things that exist once, and how sessions share them (#40). Measured 2026-12-11 UTC on a WSL2 box (mirrored networking, a 31.7 GB host, a VM capped at 20 GB at the time).

| Resource | Answer | How |
| :-- | :-- | :-- |
| **Ports** | Parallel, where nothing needs a fixed origin | A worktree's dev server takes a port the OS picks at start: two `vite --port 0 --strictPort` started at once each printed a different free port, and Windows reached both at `localhost`. Note the port it printed where clean-up and the owner will find it (the `Logs:` folder, and the play-test URL). A tool that needs the port before it starts (Playwright's `webServer`) gets one picked just before: `python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])'`. That port is only likely still free, so such a run sets `reuseExistingServer: false`, and a taken port then fails it instead of testing another branch's server. A port changes the origin: saved browser state does not carry over, and a repo whose backend, sign-in or bundler allows only a fixed origin or port keeps a fixed port per worktree. `Ports:` names those fixed ports |
| **Browser** | Parallel | Each session works in its own tab (`drive-browser`). The plugin's headless Chrome is the session's own. A machine launcher (`Browser:`) may give sessions in one project folder one shared Chrome, each with its own MCP server; a shared one is left running for the owner to stop. Never a Playwright CDP run on a Chrome an MCP server drives |
| **Emulator** | Outside the VM: one, taken in turn. Inside it: through `ttug-memcap` (unmeasured) | On Windows under WSL, `ttug-memcap` can't admit an emulator, so the machine keeps room for one and runs one at a time. Measured on that box: a Pixel 7 API 35 AVD set to 2 GB RAM held about 4 GB on Windows, and Windows' own use was 9.2–9.5 GB of 31.7 GB; with the VM capped at 18 GB that leaves about 4.2–4.5 GB, computed, not measured beside a full VM. A session takes it without asking, with the machine file's `Emulator:` command: under one lock it counts emulator processes on the host (adb doesn't list them all) and the host's free memory, and boots only with none running and room. Taken or no room: do the steps that need no emulator, then wait in a background loop that only reads (the command's `check` form, every 60 s) and take it in the foreground once it reads free; a loop never boots one, so a run that stopped meanwhile leaves nothing running. A foreground take that still reads taken or no room (another session got there first) starts the loop again, inside the same 30 minutes from the first try. Still taken after 30 minutes: a check that cannot run (build-to-merge's stop). Not in a cloud session: none has an emulator. Measured: two sessions taking at once, with different AVDs, got one emulator and one `taken`; a fixed `-port` is no claim (a second emulator started on the taken port and held memory, and adb never listed it). Several at once need admission that counts the host, plus a device, a serial and a bundler port per session (unmeasured). No emulator in a cloud session (no KVM, #47) |
| **Phone** | A test phone: taken in turn. Any other: kept on the owner's go | One device, used only for the rows an emulator can't walk (hardware an emulator lacks, a store build). A phone the rig marks `Test phone: yes` (one the owner keeps only for testing) is taken without asking, with the machine file's `Phone:` command: it claims the phone for the session, finds it over USB or over Wireless debugging by mDNS (no address to read off the phone), wakes it and dismisses the lock screen, and keeps the screen on until it is given back. Give it back with the release form on every exit, a failed phase's too; a session that ends without it frees the claim and puts the screen setting back anyway (measured). Anything else that puts a build on it (a play-test) takes it the same way. Taken: wait as for the emulator, with the `check` form. `not ready: <why>` from any take (unplugged, unauthorized, locked with a PIN) names what the owner must do: ask at once, with that why, never wait it out; that is the one ask. The claim lasts as long as the session that took it, so a session that hands the phone to the owner (a play-test) stays open until they are done. Measured 2026-12-11 on a test phone over USB: taken from sleep twice, a second session read `taken`, and the release, or the session ending, restored the screen setting; with Wireless debugging on, mDNS listed it and adb connected by itself. Not measured: a PIN lock, and wireless with USB unplugged |
| **Play-test** | Kept: the owner's hands, or in bulk off the merge path (`Play-test: bulk`, `ttug-sdlc:playtest`) | What it plays is parallel: each PR's build on its own worktree port, so several can be played side by side. A run done in a cloud session is played from a local worktree of its branch: no route from the cloud VM to the owner's browser is known. A public tunnel (a quick Cloudflare tunnel, no account) reaches any device but publishes the build, so it runs only on the owner's go. Measured on that box: a game's page and its 1.5 MB bundle each loaded through one in under a second, and the link went dead (530) when the tunnel stopped. A new tunnel's host does not resolve at once, and a lookup through the machine's own resolver too early cached "no such name" there for minutes, while 1.1.1.1 resolved it. So check it only through a public resolver, never the local one (no browser either): `curl -sL --max-time 10 -o /dev/null -w '%{http_code}' --doh-url https://1.1.1.1/dns-query https://<host>/`, every few seconds in a background until-loop. Any status but 000 or 530 means it is up; still not up after two minutes is a stop to report. Hand out the link after that, and stop the tunnel when the play-test ends. Unmeasured from the cloud |

## What a cloud session has

What to hold a job against when the owner asks where it can run (SKILL.md, Where can it run). Measured 2026-12-11 UTC (#37, #38, #47).

- **Has:** 4 CPUs, 16 GB of memory, no swap, about 60 GB of free disk. Chrome (`CHROME_PATH`) and Playwright's Chromium, Postgres 16 and Redis 7 come installed; `drive-browser` and `video-evidence` run there on the plugin's own headless Chrome. Docker is installed with its daemon stopped; it starts by hand, and a local backend on Docker images then ran. `ttug-memcap` runs commands directly (no systemd). The clone is shallow: step 4's `git fetch --unshallow` applies. How to start Docker there, and each repo's numbers: #37.
- **Set per cloud environment, by the owner:** which hosts it reaches (the one measured refused `dl.google.com`: no Android SDK, so no native Android build, until that is allowed), its secrets, its repos, its connectors.
- **Only on the owner's machine:** a phone, an Android emulator (no `/dev/kvm` there), a backend not started from Docker images, that machine's data, sign-ins and uncommitted files.
