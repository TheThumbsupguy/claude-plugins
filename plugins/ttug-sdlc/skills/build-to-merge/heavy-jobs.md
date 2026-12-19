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
- **`no room: …`** (exit 75): nothing started. A check CI repeats, after a small fix: the section below may let the push go ahead. Otherwise never wait on another session's go: do the steps that need no heavy job first. Once that work runs out, retry in one background loop, once a minute:
  - **It ends** at the first try that is not exit 75 with a last `ttug-memcap:` line of `no room` (the job ran, or something else went wrong: read that try's outcome by this list, a bash `command not found` included), or after 30 minutes of retrying. The 30 minutes start when the retrying does, not at the first `no room`; the emulator and phone waits count from the first try because they have no light steps to do first.
  - **Its timeout** covers the 30 minutes plus the job's own longest run (the Bash tool's 2-hour background maximum at most), since a try that finds room runs the job inside the loop.
  - **Stop it first** (by its task id) before any stop in the run: a live loop that finds room later would start the job, a push included, after the run ended.
  - **Still `no room` after those 30 minutes:** stop, build-to-merge's `no room` stop. The report names the job, its last `no room` line, and what could free the room: the heavy jobs running now (`systemctl --user status ttug-memcap.slice` lists them; unmeasured), or memory held outside heavy jobs. Outside a run, the same report ends the work. In a run, how the branch is left decides who can carry on:
    - **No PR yet:** as SKILL.md's A run that stops partway says (`Stopped at step <n>: no room for <job>`). A new call on that branch carries on.
    - **No PR yet, and the push's hook runs a suite:** the push needs room too, so make the same `Stopped at step` commit and leave it unpushed. Only a session on this machine can carry on: the report says so, and names any older `Stopped at step` commit on origin as out of date.
    - **A PR is open:** no `Stopped at step` commit, and no push. Put the line in the PR body instead (SKILL.md, PR body). Commit any work, such as a CI fix, on the local branch only. With commits waiting there, the line says so, and only a session on this machine can carry on.
  - **At once,** for a job that outgrew all the room this machine has (its line says so): no heavy job is left to finish, so only memory freed outside heavy jobs, or forgetting its line in `peaks`, makes room, and the line names both. Stop the same way.
  - The stop is this session's own. It never asks another session to free room or waits on its go.
- **`setup: …`** or **`can't write log`** (exit 2): nothing ran. Fix the log path, or report the message.
- **`exit 137` with `oom_kill 0`:** something else killed it (a timeout, a stopped task), not memory.
- **`command not found` for ttug-memcap** (exit 127, a message from bash, not one of its own lines): the plugin's SessionStart hook did not put its `scripts/` on the PATH. Nothing ran. Never run the job without it: report it, and say so in the final report.

The reservation ends with the command. A process the command left behind (a dev server) is not killed, since a script may leave one on purpose: it keeps the job's cap, counts for twice what it holds (up to that cap, since it may grow again), and may go on writing to the log. A `ttug-memcap: left running: <name> (<pid>)` line before the outcome names each one. Stop those nothing needs. The exception is a Gradle or Kotlin daemon (any JVM): the next build does its work inside it, so the whole reservation stays until it exits. Turn the daemon off for the job (`--no-daemon`), or stop it as part of the command. After a job that failed on a memory kill, everything it left is stopped, a server it started included, and named (`stopped what the memory kill left: …`): the kill took the process that would have done it. With a JVM among them nothing is stopped, since another job may be building in it.

## A small fix, and a check CI repeats

At the first `no room` for a verify job, leave that job to CI and push, with no retrying, when all of this holds:

- **It passed here:** the same job, alone or inside a verify script that exited 0, passed at `<sha>`, an ancestor of HEAD on this branch, with no merge commit since.
- **CI repeats it:** a workflow runs the same check on every PR like this one, and the host requires that check for a merge (`gh api <R>/rules/branches/<default>`, or the branch's protection). Both can be read before the PR is open.
- **Only a small fix came after:** `git diff --shortstat <sha> HEAD` reads at most 3 files and 60 lines, added and removed together, tests included. That is everything since `<sha>`, so a second fix adds to the first. None of it (`git diff --name-only <sha> HEAD`) is a dependency, a lockfile, build, compiler or CI config, a migration or a generated file.
- **The rest of step 4 is green at HEAD,** lint and the fix's own tests included. A verify script that runs everything is run in its parts. Those go through `ttug-memcap` too, and only one job is ever left to CI: a second with no room is the retry loop above.

The PR body gets the `Verify:` line (SKILL.md, PR body). The merge needs that CI check's own row to read `success` on the head: `skipped` is not enough here. If it comes back red, this section is used up for the branch: the job passes here before the next push. It never covers a job that failed, was killed or outgrew its cap, and a push hook that runs the job is skipped only where a repo file allows `--no-verify`.

## Why admission, not a peer wait

Measured 2026-12-10 on a WSL2 VM with systemd 255 (#36, #42): a job reads its own peak from inside its scope; without the lock, two jobs checked at the same moment and both started, overcommitting; with it, the second exited 75 at once. A capped group that overruns kills its largest job, not the newest, which is why every job goes through the one lock and its own cap. A first run that took all the room blocked every other new job for its whole run, hence half. A job writing 900M through its page cache held 2M.
