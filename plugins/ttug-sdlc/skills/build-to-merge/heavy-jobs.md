<!-- Part of ttug-sdlc:build-to-merge. Read when SKILL.md points here. -->

# Heavy jobs on a shared machine

Applies when a settings file (`Cap:`, `Heavy:`, `Peers:`) or the user's memory names a memory cap or a machine shared with other sessions. A heavy job is a command `Heavy:` lists, or anything as large (a full test suite, a native build, e2e). Otherwise run the command directly.

1. Tell any live peer session what will run and wait for its go. One heavy job at a time.
   While you wait, the owner may hand this run to a cloud session instead: its own VM (4 vCPU, 16 GB RAM, per the [cloud-environments docs](https://code.claude.com/docs/en/cloud-environments.md)), no peers, and the same build-to-merge, drafts and admin merges included. Whichever comes first, the peer's go or the owner's answer, decides; once the heavy job has started, the offer lapses.
   - **Offer it only when:** no step 5 check this change needs runs only on this machine (a device, a local browser, a local backend, a secret only this machine holds), and the push is light. A move pushes the branch, which runs the repo's pre-push hook; if that hook runs a `Heavy:` command or a suite, the push waits for the peer too, and the move gains nothing.
   - **The route:** commit and push, then the owner runs `claude --cloud "<prompt>"` in an interactive terminal (not a Bash call), from the worktree. Write the prompt for them to copy. It is the owner's new call, so it carries everything this run holds:
     - the build-to-merge call with its mode words (`admin`, "take to completion");
     - the branch, the step to continue at, and the fences;
     - every line of a settings file the cloud can't read: a repo file not committed on `origin/<default>`, and the repo's local file, minus machine keys (`Cap:`, `Heavy:`, `Ports:`, `Logs:`, `Peers:`, `Browser:`, `Videos:`, `Rig:`);
     - an ask to write a plain `Cloud branch: claude/<slug>` line in the PR body, with no backticks or bold.
   - **Measured 2026-12-10 UTC, testbed PR #5:** the cloud session started at the pushed commit, on a branch of its own (`claude/<slug>`, listed as `origin/claude/<slug>` in its own clone), with the run's branch beside it. It opened the PR from the run's branch and ran to the merge. Desktop's "Continue in cloud" is not this route yet: the app refuses it from a WSL or SSH session ("Moving to the cloud is only available from a session on this computer, not an SSH or WSL session"), and from an `EnterWorktree` worktree it is unmeasured.
   - **Handing off:** tell each peer that was asked that the job won't run here. Stop this change's servers and watchers. Leave the worktree as clean-up.md step 5's first move says. Then this run stops for good: never push to the branch or touch the PR again.
   - **Once the PR is merged,** a local session cleans this machine with clean-up.md steps 1, 2 and 4 to 8, then its final check. Step 2 differs: the cloud may have added commits, so check that the local branch's tip is one of the PR's commits (`gh api --paginate <R>/pulls/<PR>/commits -q '.[].sha'`). With step 7, the cloud's own branch, if it was pushed (a cloud session can't delete branches, and delete-on-merge takes only the PR's head):
     - **Its name:** the PR body's `Cloud branch:` line (`gh api <R>/pulls/<PR> -q .body`), with any backticks stripped. Act only on a `claude/*` name that is neither the default branch nor the PR's head.
     - **Is it on origin:** `git -C "$MAIN" ls-remote --exit-code origin refs/heads/<name>`. Exit 2: it isn't, nothing to do.
     - **Delete it only if it holds no unmerged work:** the sha that `ls-remote` printed is one of the PR's commits, or `gh api <R>/compare/<default>...<sha> -q .ahead_by` reads `0`. Then use step 7's call and re-check as step 7 says.
     - **Anything else** (no line, another name, unmerged commits, another exit code, a refused delete): skip the delete, carry on with the clean-up, and name the branch in the final report. Like a remote branch step 7 could not delete, it is the one exception to a clean final check.
     - **Seen after testbed PR #5:** when the local clean-up ran, the branch was not on origin, and no step had deleted it. It may never have been pushed: the cloud's clone may show it through the cloud's git proxy. Unmeasured.
2. Check free memory covers the cap.
3. Run under the cap, logging to a file outside `/tmp`. The `bash -c` keeps a chained or env-prefixed command wholly inside the cap:
   ```
   systemd-run --user --scope -q -p MemoryMax=<cap> -p MemorySwapMax=0 \
     bash -c '<command>' > <log> 2>&1; echo "exit $?"
   ```
4. Read the result from the log and that exit line. A pipe into `tail` or `head` reports the pipe's exit code, not the command's.
