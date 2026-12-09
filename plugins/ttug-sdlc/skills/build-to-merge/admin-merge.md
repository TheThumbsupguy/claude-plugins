<!-- Part of ttug-sdlc:build-to-merge. Read when SKILL.md points here. -->

# Admin merge

**`admin`** on the call (`/ttug-sdlc:build-to-merge reviews 3 admin <scope>`) is the owner's word for an admin merge on this run's PR, given up front. A repo allows admin merges only with an `Admin merge:` line in its repo file that names every check the branch requires (`Admin merge: allowed on <owner>'s word · required checks: <name>, <name>`): an admin merge goes past the branch's own list, so this line is the list the run trusts. Without that line `admin` is ignored: say so in one line at the start and run as if it were not on the call. With it, `admin` is either/or: step 8 merges as admin and never tries a normal merge first; without `admin`, step 8 tries only a normal merge, and `blocked` or a refusal is a stop. Where the repo file's merge fence names the owner's admin word as a release, `admin` on the call is that word; it lifts no other fence, no failed check and not `ask`. The PR body's mode line says which (SKILL.md, PR body). That line is a record only: a resumed run (a compaction, a new session) gets an admin merge only from the owner's word, given again.

Never merge as admin unless the repo file has an `Admin merge:` line and the owner said so for this PR: `admin` on the call, or their word for this PR given during the run (after the normal merge stops at `blocked` or is refused, as a merge-fence release, or again on a resumed run); from then on step 8 is either/or as with `admin`. Nothing else on the call counts as that word.

**How**, with the calls in SKILL.md's GitHub calls:

1. The checks read on the PR's head. Every row must be done and green as GitHub calls defines it: an admin merge goes past what `mergeable_state` reports, so a red or pending check that `blocked` hides is caught only here. And every check the `Admin merge:` line names must have a row reading `success`; missing, pending, skipped or neutral is not passed. Anything short of that: stop.
2. The PR read, just before the merge: `head` must still be the sha step 1 read, and `mergeable_state` must be `blocked`, `clean` or `has_hooks` (`unknown`: re-read as in GitHub calls). Every other state is still a stop. A moved head: back to step 1.
3. The merge call, with `sha` set to that head. Any refusal (a `405`, a `403`): report its `message` word for word and stop. A token without admin rights, a merge method the repo does not allow and a rule that holds admins all refuse this way.
4. The PR read shows `merged: true`.

**What `admin` goes past:** whatever `blocked` stands for: a missing or code-owner review, an unresolved conversation, a required deployment, signed commits, or a required check GitHub has not seen pass. Measured 2026-12-04 under classic protection without admins enforced: a REST merge went past a missing required review. The `Admin merge:` line is the repo's consent to that. Step 1 is what keeps CI from being skipped: never merge as admin on red or pending CI. Checks match by name, as `gh pr checks` did: a same-named check from another app counts.

Measured from a cloud session too, 2026-12-09, on TheThumbsupguy/ttug-plugin-testbed (PR #4): classic protection with one required review and admins not enforced, no review given. The PR read showed `mergeable_state: blocked`, and the merge call as the owner went through: `{"merged":true,"message":"Pull Request successfully merged"}`, exit 0. So the cloud's GitHub proxy passes an admin merge as REST, the same as a local session. A refusal there is still the stop in step 3.
