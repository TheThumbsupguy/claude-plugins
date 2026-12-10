<!-- Part of ttug-sdlc:build-to-merge. Read when SKILL.md points here. -->

# Heavy jobs on a shared machine

Applies when a settings file (`Cap:`, `Heavy:`, `Peers:`) or the user's memory names a memory cap or a machine shared with other sessions. A heavy job is a command `Heavy:` lists, or anything as large (a full test suite, a native build, e2e). Otherwise run the command directly.

1. Tell any live peer session what will run and wait for its go. One heavy job at a time.
   While you wait, offer the owner the other choice: move this run to a cloud session. A cloud session has its own VM (4 vCPU, 16 GB RAM, per the [cloud-environments docs](https://code.claude.com/docs/en/cloud-environments.md)) and no peers, and build-to-merge runs the same there. Drafts and admin merges were both measured to work there.
   - **Before offering,** name what won't run there: a step 5 check that needs this machine (a device, a local browser, a local backend, a secret only this machine holds).
   - **Desktop:** only from a session that runs on the computer itself. From a WSL or SSH session the app refuses the move ("Moving to the cloud is only available from a session on this computer, not an SSH or WSL session", 2026-12-10). There: commit, then the title bar's "Continue in cloud". `move_to_cloud` does the same, but only on the owner's word. The app pushes the branch, starts a cloud session with a summary of this conversation, and archives this session. Put the mode, the fences and the step reached in the move's summary. Which branch it carries from an `EnterWorktree` worktree is unmeasured.
   - **CLI, and from WSL:** commit and push the branch, then the owner runs `claude --cloud "<prompt>"` in a terminal, from the worktree. It needs an interactive terminal, not a Bash call. The prompt is a new call, so it says everything this run knows: the build-to-merge call with its mode words (`admin`, "take to completion"), the branch, the step to continue at, and the fences.
     - **Measured 2026-12-10, on TheThumbsupguy/ttug-plugin-testbed PR #5:** the cloud session started at the pushed commit, on a branch of its own (`claude/<slug>`), with the run's branch beside it. It opened the PR from the run's branch and ran to the merge.
     - **What it leaves:** its own branch on GitHub, and this machine's worktree and branches. Step 9 there cleans only the cloud copy, so run clean-up.md steps 5 and 6 here once the PR is merged.
   - **Who decides:** the owner. Without an answer, keep waiting for the peer.
2. Check free memory covers the cap.
3. Run under the cap, logging to a file outside `/tmp`. The `bash -c` keeps a chained or env-prefixed command wholly inside the cap:
   ```
   systemd-run --user --scope -q -p MemoryMax=<cap> -p MemorySwapMax=0 \
     bash -c '<command>' > <log> 2>&1; echo "exit $?"
   ```
4. Read the result from the log and that exit line. A pipe into `tail` or `head` reports the pipe's exit code, not the command's.
