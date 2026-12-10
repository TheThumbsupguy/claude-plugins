<!-- Part of ttug-sdlc:build-to-merge. Read when SKILL.md points here. -->

# Heavy jobs on a shared machine

Applies when a settings file (`Cap:`, `Heavy:`, or a retired `Peers:` line) or the user's memory names a memory cap or a machine shared with other sessions. A heavy job is a command `Heavy:` lists, or anything as large (a full test suite, a native build, e2e, a push whose hook runs one). Otherwise run the command directly.

Sessions never ask each other for a go or wait on one. Each heavy job reserves memory from one budget for the whole machine, and starts at once when its reservation fits.

1. **Reserve** the job's measured peak from `Heavy:` (`yarn e2e (peak 5.1G)`) plus a quarter, rounded up to the next half gigabyte. No measured peak yet: the `Cap:`. A `Peers:` line in an older settings file is retired: it still marks a shared machine, and asks for nothing.
2. **Run it through `ttug-heavy`**, a command this plugin puts on the PATH. Run a long job in the background. The log goes outside `/tmp` (`Logs:`):
   ```
   ttug-heavy <reserve> <log> -- <command> [args...]
   ttug-heavy <reserve> <log> -- bash -c '<chained or env-prefixed command>'
   ```
   In one step, under a lock so two sessions can't both take the last room, it checks the reservation against the budget minus what running jobs reserve, and against the memory the machine really has free, then starts the job. Memory here is what a job holds: its usage less reclaimable page cache, which fills any cap and is given back on demand. The log holds the command's output, then `peak_MiB <n>`, the most it held, sampled each second. Read the outcome from its last stderr line starting `ttug-heavy:`, not from the exit code alone, since the command may exit 75 or 2 itself:
   - **`exit <rc>, peak <n>M held (<m>M with cache) of <r>M reserved, oom_kill <k>`:** the job ran; `<rc>` is the command's own exit code. The held peak is the one to record; the one with cache reaches the reservation whenever the cap was hit.
   - **`no room: …`** (exit 75): nothing started. Don't wait: do the steps that need no heavy job, then try again, or hand the run to a cloud session (below).
   - **`no budget: …`** (exit 2): the machine has none set. Stop and give the owner the command the message prints. The size is the owner's: the machine's memory minus what runs outside heavy jobs (sessions, dev servers, databases).
   - **`never fits`, `bad size`, `can't write log`** (exit 2): fix the call. A reservation over the whole budget can't run on this machine: lower it if the measured peak allows, or hand the run to a cloud session.
   - **`setup: …`** (exit 2): nothing ran. Report the message; the machine needs the unified cgroup v2 hierarchy and a systemd that takes `OOMPolicy` on a scope (255 measured).
   - **`exit 137` with `oom_kill` above 0 and the peak with cache at the reservation:** the job outgrew it. Raise the reservation and run again.
   - **`exit 137` with `oom_kill` above 0 and the peak with cache below it:** the machine ran out of memory outside the budget, from something not run through `ttug-heavy`. Say so in the report. A heavy job run any other way reserves nothing and can take the machine down: never run one that way.
   - **`exit 137` with `oom_kill 0`:** something else killed it (a timeout, a stopped task), not memory.
3. **Record the peak.** A peak above the one on the `Heavy:` line, or a command without one: write it into the repo's local file as `<command> (peak <n>G, measured <date>)`. Sampling each second can miss a short spike; the quarter in step 1 is for that.
4. **A daemon keeps its reservation.** A process that outlives the command (a Gradle or Kotlin daemon) stays in the job's scope, and the reservation stays taken until it exits. Turn the daemon off for the job (`--no-daemon`), or stop it as part of the command.

## Handing the run to a cloud session

When a heavy job finds no room, the owner may hand this run to a cloud session instead: its own VM (4 vCPU, 16 GB RAM, per the [cloud-environments docs](https://code.claude.com/docs/en/cloud-environments.md)), and the same build-to-merge, drafts and admin merges included. Whichever comes first, a retry that finds room or the owner's answer, decides; once the heavy job has started, the offer lapses.

- **Offer it only when:** no step 5 check this change needs runs only on this machine (a device, a local browser, a local backend, a secret only this machine holds), and the push is light. A move pushes the branch, which runs the repo's pre-push hook; if that hook runs a `Heavy:` command or a suite, the push needs room too, and the move gains nothing.
- **The route:** commit and push, then the owner runs `claude --cloud "<prompt>"` in an interactive terminal (not a Bash call), from the worktree. Write the prompt for them to copy. It is the owner's new call, so it carries everything this run holds:
  - the build-to-merge call with its mode words (`admin`, "take to completion");
  - the branch, the step to continue at, and the fences;
  - every line of a settings file the cloud can't read: a repo file not committed on `origin/<default>`, and the repo's local file, minus machine keys (`Cap:`, `Heavy:`, `Ports:`, `Logs:`, `Browser:`, `Videos:`, `Rig:`);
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

Measured 2026-12-10 on a WSL2 VM with systemd 255, with a 1 GB budget: a job reads its own peak from inside its scope (a 600 MiB allocation logged 605 MiB); without the lock, two jobs checked at the same moment, both started, and one was killed; with it, the second exited 75 at once while the first ran. When the budget is overrun, the kernel kills the largest job in it, not the newest: a 700 MiB job died when a 400 MiB one joined. That is why every heavy job goes through the one lock. The budget only bounds jobs inside it, so admission also reads the machine's free memory: a session, server or job outside the budget still counts.
