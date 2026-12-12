<!-- Part of ttug-sdlc:build-to-merge. Read when SKILL.md points here. -->

# Heavy jobs

A heavy job is a build, a test suite, a typecheck, e2e, or a push whose hook runs one. Run every one through `ttug-memcap`, a command this plugin puts on the PATH, in local and cloud sessions alike. Run a long job in the background. The log goes outside `/tmp` (`Logs:`):

```
ttug-memcap <log> -- <command> [args...]
ttug-memcap <log> -- bash -c '<chained or env-prefixed command>'
```

It needs no settings and no notes. Where several sessions share a machine, it caps the job's memory at a reservation and starts it at once when the machine has room for it. Sessions never ask each other for a go or wait on one. Where there is no systemd to cap with (a container, a cloud VM, macOS), it runs the command directly. Where systemd runs but can't cap, it stops rather than run the job uncapped.

- **The reservation** is the most this command held on this machine in a run that exited 0, plus a quarter, at least 1G. `ttug-memcap` keeps those peaks itself, per repo and command, in `$XDG_STATE_HOME/ttug-memcap/peaks` (default `~/.local/state`); delete a line there to forget one. A command it has never seen gets half the room there is, and is measured. A job that outgrew its cap gets twice that cap next time, or all the room when that is still more.
- **Room** means the machine, and any limit systemd sets on the user's slice, still has a fifth of its memory free after every running job grows to its reservation. The check and the start happen under one lock, so two sessions can't both take the last room.
- **Memory** is what a job holds: its usage less reclaimable page cache, which fills any cap and is given back on demand. Under a cap, the log ends with `peak_MiB <n>`, the most it held, sampled each second.

Read the outcome from its last stderr line starting `ttug-memcap:`, not from the exit code alone, since the command may exit 75 or 2 itself:

- **`exit <rc>, peak <n>M held (<m>M with cache) of <r>M reserved, oom_kill <k>`:** the job ran; `<rc>` is the command's own exit code. With `oom_kill` above 0, the line ends with which kind:
  - **`it outgrew its cap; the next run gets more`:** run it again. A failed run that held 90% of its cap or more ends the same way: a runtime that sizes itself from the cap (a JVM) may fail at its own limit first, so give it an explicit heap (`-Xmx`, `org.gradle.jvmargs`).
  - **`the machine ran out of memory, not this cap`:** something not run through `ttug-memcap` used it up. Say so in the report. A heavy job run any other way reserves nothing and can take the machine down: never run one that way.
- **`exit <rc>, ran directly (no systemd…)`:** nothing to cap with here (no systemd, or a cloud session's own VM); `<rc>` is the command's.
- **`no room: …`** (exit 75): nothing started. Never wait on another session's go: do the steps that need no heavy job first, or hand the run to a cloud session (below). Once that work runs out, retry in one background loop, once a minute:
  - **It ends** at the first try that is not exit 75 with a last `ttug-memcap:` line of `no room` (the job ran, or something else went wrong: read that try's outcome by this list, a bash `command not found` included), or after 30 minutes of retrying. The 30 minutes start when the retrying does, not at the first `no room`; the emulator and phone waits count from the first try because they have no light steps to do first.
  - **Its timeout** covers the 30 minutes plus the job's own longest run (the Bash tool's 2-hour background maximum at most), since a try that finds room runs the job inside the loop.
  - **Stop it first** (by its task id) before any stop or handoff in the run: a live loop that finds room later would start the job, a push included, after the run ended.
  - **Still `no room` after those 30 minutes,** with no cloud session taking the run (its line there is `Stops` or `Can't start`, or the owner hasn't said to move it): stop, build-to-merge's `no room` stop. The report names the job, its last `no room` line, and what could free the room: the heavy jobs running now (`systemctl --user status ttug-memcap.slice` lists them; unmeasured), memory held outside heavy jobs, or a cloud session where its line and the cases below allow one. Outside a run, the same report ends the work. In a run, how the branch is left decides who can carry on:
    - **No PR yet:** as SKILL.md's Leaving it for another session says (`Stopped at step <n>: no room for <job>`). Once pushed, a new call carries on here or in the cloud.
    - **No PR yet, and the push's hook runs a suite:** the push needs room too, so make the same `Stopped at step` commit and leave it unpushed. Only a session on this machine can carry on: the report says so, and names any older `Stopped at step` commit on origin as out of date.
    - **A PR is open:** no `Stopped at step` commit, and no push. Put the line in the PR body instead (SKILL.md, PR body). Commit any work, such as a CI fix, on the local branch only. With commits waiting there, the line says so, and only a session on this machine can carry on.
  - **At once,** for a job that outgrew all the room this machine has (its line says so): no heavy job is left to finish, so only memory freed outside heavy jobs, or forgetting its line in `peaks`, makes room, and the line names both. Hand it off, or stop the same way.
  - The stop is this session's own. It never asks another session to free room or waits on its go.
- **`setup: …`** or **`can't write log`** (exit 2): nothing ran. Fix the log path, or report the message.
- **`exit 137` with `oom_kill 0`:** something else killed it (a timeout, a stopped task), not memory.
- **`command not found` for ttug-memcap** (exit 127, a message from bash, not one of its own lines): the plugin's SessionStart hook did not put its `scripts/` on the PATH. Nothing ran. Never run the job without it: report it, and say so in the final report.

A process that outlives the command (a Gradle or Kotlin daemon) stays in the job's scope, and the reservation stays taken until it exits. Turn the daemon off for the job (`--no-daemon`), or stop it as part of the command.

## Handing the run to a cloud session

When a heavy job finds no room, the owner may hand this run to a cloud session instead: its own VM (4 vCPU, 16 GB RAM, per the [cloud-environments docs](https://code.claude.com/docs/en/cloud-environments.md); measured below), and the same build-to-merge, drafts and admin merges included. Whichever comes first, a retry that finds room, the owner's answer or the `no room` stop (above), decides; once the heavy job has started or the run has stopped, the offer lapses. A move stops the retry loop first. After the stop, the owner moves the run with a new call from the route below, which reads the `Stopped at step` commit, or the PR body's line; not when the report says only this machine can carry on.

- **What the VM has, measured 2026-12-11 UTC (#37):** 4 CPUs, 16 GB of memory, no swap, about 60 GB of free disk. Chrome (`CHROME_PATH`) and Playwright's Chromium, Postgres 16 and Redis 7 come installed; `drive-browser` and `video-evidence` run there on the plugin's own headless Chrome (#38). Docker is installed with its daemon stopped; it starts by hand, and a local backend on Docker images then ran. No `/dev/kvm` (no Android emulator) and no systemd (`ttug-memcap` runs commands directly). The clone is shallow: step 4's `git fetch --unshallow` applies. Network access is a setting of each cloud environment; the one measured refused `dl.google.com` (no Android SDK until it is allowed), and image registries rate-limited pulls. How to start Docker there, and each repo's numbers against this machine: #37.
- **Offer it only when** the run's line there would be `Finishes here` or `Waits` (SKILL.md, Can it finish here, asked about another place), the push is light, and no work waits for step 4 with the PR open (the move would push it unchecked). Name anything `unchecked` in the offer. Only on this machine: a device, a backend not started from Docker images, this machine's data or secrets, a host the cloud environment's network refuses. A move pushes the branch, which runs the repo's pre-push hook; if that hook runs a suite, the push needs room too, and the move gains nothing.
- **The route:** commit and push, then the owner runs `claude --cloud "<prompt>"` in an interactive terminal (not a Bash call), from the worktree. Write the prompt for them to copy. A prompt sent through Desktop's session start arrives with every `@` as a fullwidth `＠` (U+FF20; #37), which breaks a command in it: use this route (unmeasured for that), or keep `@` out of the prompt. It is the owner's new call, so it carries everything this run holds:
  - the build-to-merge call with its words (`ask`, `draft`, `admin`, `reviews <n>`, and any words that keep the merge), and the run's mode line as written for the PR body;
  - the branch, the step to continue at, and the fences;
  - every line of a settings file the cloud can't read: a repo file not committed on `origin/<default>`, and the repo's local file, minus machine keys (`Ports:`, `Logs:`, `Browser:`, `Videos:`, `Rig:`, `Emulator:`, `Phone:`, and the retired `Cap:`, `Heavy:` and `Peers:`);
  - an ask to write a plain `Cloud branch: claude/<slug>` line in the PR body, with no backticks or bold.
- **Measured 2026-12-10 UTC, testbed PR #5:** the cloud session started at the pushed commit, on a branch of its own (`claude/<slug>`, listed as `origin/claude/<slug>` in its own clone), with the run's branch beside it. It opened the PR from the run's branch and ran to the merge. Desktop's "Continue in cloud" is not this route yet: the app refuses it from a WSL or SSH session ("Moving to the cloud is only available from a session on this computer, not an SSH or WSL session"), and from an `EnterWorktree` worktree it is unmeasured.
- **Handing off:** stop this change's servers and watchers. Leave the worktree as clean-up.md step 5's first move says. Then this run stops for good: never push to the branch or touch the PR again.
- **Once the PR is merged,** a local session cleans this machine with clean-up.md steps 1, 2 and 4 to 8, then its final check. Step 2 differs: the cloud may have added commits, so check that the local branch's tip is one of the PR's commits (`gh api --paginate <R>/pulls/<PR>/commits -q '.[].sha'`). With step 7, the cloud's own branch, if it was pushed (a cloud session can't delete branches, and delete-on-merge takes only the PR's head):
  - **Its name:** the PR body's `Cloud branch:` line (`gh api <R>/pulls/<PR> -q .body`), with any backticks stripped. Act only on a `claude/*` name that is neither the default branch nor the PR's head.
  - **Is it on origin:** `git -C "$MAIN" ls-remote --exit-code origin refs/heads/<name>`. Exit 2: it isn't, nothing to do.
  - **Delete it only if it holds no unmerged work:** the sha that `ls-remote` printed is one of the PR's commits, or `gh api <R>/compare/<default>...<sha> -q .ahead_by` reads `0`. Then use step 7's call and re-check as step 7 says.
  - **Anything else** (no line, another name, unmerged commits, another exit code, a refused delete): skip the delete, carry on with the clean-up, and name the branch in the final report. Like a remote branch step 7 could not delete, it is the one exception to a clean final check.
  - **Seen after testbed PR #5:** when the local clean-up ran, the branch was not on origin, and no step had deleted it. It may never have been pushed: the cloud's clone may show it through the cloud's git proxy. Unmeasured.

## Why admission, not a peer wait

Measured 2026-12-10 on a WSL2 VM with systemd 255 (#36, #42): a job reads its own peak from inside its scope; without the lock, two jobs checked at the same moment and both started, overcommitting; with it, the second exited 75 at once. A capped group that overruns kills its largest job, not the newest, which is why every job goes through the one lock and its own cap. A first run that took all the room blocked every other new job for its whole run, hence half. A job writing 900M through its page cache held 2M.
