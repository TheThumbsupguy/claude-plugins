<!-- Part of ttug-sdlc:build-to-merge. Read when SKILL.md points here. -->

# Heavy jobs on a shared machine

Applies when a settings file (`Cap:`, `Heavy:`, `Peers:`) or the user's memory names a memory cap or a machine shared with other sessions. A heavy job is a command `Heavy:` lists, or anything as large (a full test suite, a native build, e2e). Otherwise run the command directly.

1. Tell any live peer session what will run and wait for its go. One heavy job at a time.
   While you wait, offer the owner the other choice: move this run to a cloud session. A cloud session has its own VM (4 vCPU, 16 GB RAM, per the [cloud-environments docs](https://code.claude.com/docs/en/cloud-environments.md)) and no peers, and build-to-merge runs the same there. Drafts and admin merges were both measured to work there.
   - **Before offering,** name what won't run there: a step 5 check that needs this machine (a device, a local browser, a local backend, a secret only this machine holds).
   - **Desktop:** commit, then the title bar's "Continue in cloud". `move_to_cloud` does the same, but only on the owner's word. The app pushes the branch, starts a cloud session with a summary of this conversation, and archives this session. Put the mode, the fences and the step reached in the move's summary, so the run continues as it was.
   - **CLI:** commit and push, then run `claude --cloud "<scope>"` in a terminal. It needs an interactive one, not a Bash call. The new session doesn't know this run's mode, so it runs as `ask`.
   - **Who decides:** the owner. Without an answer, keep waiting for the peer.
2. Check free memory covers the cap.
3. Run under the cap, logging to a file outside `/tmp`. The `bash -c` keeps a chained or env-prefixed command wholly inside the cap:
   ```
   systemd-run --user --scope -q -p MemoryMax=<cap> -p MemorySwapMax=0 \
     bash -c '<command>' > <log> 2>&1; echo "exit $?"
   ```
4. Read the result from the log and that exit line. A pipe into `tail` or `head` reports the pipe's exit code, not the command's.
