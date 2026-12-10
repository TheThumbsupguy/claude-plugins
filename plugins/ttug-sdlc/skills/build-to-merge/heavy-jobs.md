<!-- Part of ttug-sdlc:build-to-merge. Read when SKILL.md points here. -->

# Heavy jobs on a shared machine

Applies when a settings file (`Cap:`, `Heavy:`, `Peers:`) or the user's memory names a memory cap or a machine shared with other sessions. A heavy job is a command `Heavy:` lists, or anything as large (a full test suite, a native build, e2e). Otherwise run the command directly.

1. Tell any live peer session what will run and wait for its go. One heavy job at a time.
   While you wait, offer the owner the other choice: hand this run to a cloud session. A cloud session has its own VM (4 vCPU, 16 GB RAM, per the [cloud-environments docs](https://code.claude.com/docs/en/cloud-environments.md)) and no peers, and build-to-merge runs the same there, drafts and admin merges included. Without an answer, keep waiting for the peer.
   - **What won't move:** a step 5 check that needs this machine (a device, a local browser, a local backend, a secret only this machine holds). Name it when offering.
   - **The push:** a move pushes the branch, and a push runs the repo's pre-push hooks. Where those are heavy (the machine file counts "a git push with hooks"), the push itself waits for the peer, and the move gains nothing: say so instead of offering it.
   - **The route:** commit and push, then the owner runs `claude --cloud "<prompt>"` in an interactive terminal (not a Bash call), from the worktree. Write the prompt for them to copy. It is the owner's new call, so it carries everything this run holds: the build-to-merge call with its mode words (`admin`, "take to completion"), the branch, the step to continue at, the fences, and any `Verify:` or `Check for real` line from the local settings files, which the cloud never sees.
     - **Measured 2026-12-10 UTC, testbed PR #5:** the cloud session started at the pushed commit, on a branch of its own (`claude/<slug>`), with the run's branch beside it. It opened the PR from the run's branch and ran to the merge.
     - **Desktop's "Continue in cloud" (`move_to_cloud`):** not this route yet. The app refuses it from a WSL or SSH session ("Moving to the cloud is only available from a session on this computer, not an SSH or WSL session", 2026-12-10 UTC), and from an `EnterWorktree` worktree, which every run is in, it is unmeasured.
   - **After the hand-off,** this run stops for good. A later go from the peer changes nothing: never push to the branch or touch the PR again. Tell the owner what the cloud leaves for this machine once the PR is merged.
     - **To clean here:** clean-up.md steps 1 to 8, from any local session. In step 2, the local branch must be an ancestor of the merged head (the cloud may have added commits), not equal to it.
     - **The cloud's own branch:** delete `claude/<slug>` with step 7's call. A cloud session can't delete branches, and delete-on-merge takes only the PR's head.
2. Check free memory covers the cap.
3. Run under the cap, logging to a file outside `/tmp`. The `bash -c` keeps a chained or env-prefixed command wholly inside the cap:
   ```
   systemd-run --user --scope -q -p MemoryMax=<cap> -p MemorySwapMax=0 \
     bash -c '<command>' > <log> 2>&1; echo "exit $?"
   ```
4. Read the result from the log and that exit line. A pipe into `tail` or `head` reports the pipe's exit code, not the command's.
