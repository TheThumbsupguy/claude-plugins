<!-- Part of ttug-sdlc:build-to-merge. Read when SKILL.md points here. -->

# Clean up (step 9)

This is the step that gets skipped. Run all of it, in order, as soon as the PR is merged. `$MAIN` is the path the Repo settings read printed (`MAIN=`); shell variables do not carry between calls, so write the path into each command.

1. Confirm the merge landed: the PR read (SKILL.md, GitHub calls) must show `merged: true`; anything else, stop. (A PR closed unmerged gets this cleanup only on the owner's word that the branch is not needed.)
2. Confirm nothing is unpushed: `git rev-parse <branch>` must equal that read's `head`. If it differs, the branch holds commits the PR never had: stop and ask.
3. Stop every dev server, watcher and background job this change started.
4. In the worktree: `git status --porcelain --ignored`. Tracked or untracked changes: stop and ask. Ignored files that exist nowhere else (env files, build folders, generated notes) are deleted with the worktree, silently: copy them to the main checkout or ask first.
5. Remove the worktree, in two moves.
   - **Leave it.** A session that entered it with `EnterWorktree` and is still in it (step 8 stays there) calls `ExitWorktree({ action: "keep" })`. This moves the session back to the main checkout and asks nothing. For any other worktree (a resumed session, one made by hand or by an earlier session), the tool reports no worktree session and does nothing. Then run a bare `cd <MAIN path>` on its own, so the shell is not standing in the folder it removes. A headless run without the tool does only the `cd`. A subagent, whose shell returns to the worktree on every call, hands steps 5 to 9 back to its caller: git will not delete a branch a worktree still has checked out. Never `remove` here. After a squash merge, the branch always holds commits the session's starting commit lacks, and `remove` then stops at a permission prompt that waits for a person: seen in a cloud session at 2026-12-09 23:53 UTC (#30). `keep` followed by the bare git removal below ran with no prompt in a cloud session at 2026-12-10 00:03 UTC.
   - **Remove it.** `git -C "$MAIN" worktree remove <path>`, a bare command, not chained to a `cd`: a compound with `cd` can raise a permission prompt of its own. If git says the worktree is locked, run `git -C "$MAIN" worktree unlock <path>` first. Without `--force`, git refuses a worktree with tracked or untracked changes, which is the backstop behind step 4, and any worktree with checked-out submodules: stop and ask. Never `--force` past tracked changes.
   - Desktop's clean-up of inactive worktrees is not this step. It takes only sessions idle for 30 days or more, keeps their branches, and is unavailable over WSL.
6. `git -C "$MAIN" branch -D <branch>`, and `worktree-<name>` if `git -C "$MAIN" branch --list 'worktree-<name>'` shows it (`keep` leaves it behind for an `EnterWorktree` session). Steps 1 and 2 are what make the force safe; `-d` is no guide here, since it compares against the branch's upstream, not the default branch.
7. The remote branch goes with the repo's delete-on-merge setting, which GitHub applies a few seconds after the merge. If `git -C "$MAIN" ls-remote origin refs/heads/<branch>` still lists it, delete it: `gh api -X DELETE repos/<owner>/<repo>/git/refs/heads/<branch>`. A ref delete pushes no code, so it does not need the pre-push hook that `git push --delete` would run. Refused or not found: run `ls-remote` again; only a branch still listed goes in the final report, with a suggestion to turn the setting on when `gh api repos/<owner>/<repo> -q .delete_branch_on_merge` does not read `true` (`null`: a token without admin rights).
8. Main checkout on `<default>`: `git -C "$MAIN" pull --ff-only --prune`. On another branch: `git -C "$MAIN" fetch --prune origin <default>:<default>`, and say so.
9. Update whatever record the repo file names (follow-ups, retro, release notes).

Final check, and report its output:

```
git -C "$MAIN" worktree list --porcelain | grep -Fx -e 'branch refs/heads/<branch>' -e 'branch refs/heads/worktree-<name>'
git -C "$MAIN" branch --list '<branch>' 'worktree-<name>'
git -C "$MAIN" ls-remote origin 'refs/heads/<branch>'
ls -d <worktree path>
```

The first three print nothing and `ls` reports no such directory: clean. A remote branch step 7 could not delete, named in the final report, is the one exception.
