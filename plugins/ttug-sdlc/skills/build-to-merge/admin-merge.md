<!-- Part of ttug-sdlc:build-to-merge. Read when SKILL.md points here. -->

# Admin merge

**`admin`** on the call (`/ttug-sdlc:build-to-merge reviews 3 admin <scope>`) is the owner's word for an admin merge on this run's PR, given up front. A repo allows admin merges only with an `Admin merge:` line in its repo file that names at least one required check (`Admin merge: allowed on <owner>'s word · required checks: <name>, <name>`). Without that line `admin` is ignored: say so in one line at the start and run as if it were not on the call. With it, `admin` is either/or: step 8 merges as admin and never tries a normal merge first; without `admin`, step 8 tries only a normal merge, and a refusal is a stop. Where the repo file's merge fence names the owner's admin word as a release, `admin` on the call is that word; it lifts no other fence, no failed check and not `ask`. The PR body's mode line says which (SKILL.md, PR body). That line is a record only: a resumed run (a compaction, a new session) gets an admin merge only from the owner's word, given again.

Never merge as admin unless the repo file has an `Admin merge:` line and the owner said so for this PR: `admin` on the call, or their word for this PR given during the run (after a refusal, as a merge-fence release, or again on a resumed run); from then on step 8 is either/or as with `admin`. Nothing else on the call counts as that word.

**How**, with the calls in SKILL.md's GitHub calls, the same in local and cloud sessions:

1. The PR read: note `head` and `mergeable_state`.
2. The checks read on that head. Every check the `Admin merge:` line names, and every check the branch requires, must have a row that is done and green (GitHub calls). Missing, pending or skipped is not passed: stop. The required checks are those of `gh api <R>/branches/<default>/protection/required_status_checks -q '.checks[].context'` (a 404 means classic protection requires none) and of `gh api <R>/rules/branches/<default> -q '.[] | select(.type=="required_status_checks") | .parameters.required_status_checks[].context'` (rulesets).
3. The merge call, with `sha` set to that head. Of the states the normal merge stops on, an admin merge goes on only at `blocked`: that is what it is for (a required review missing, measured 2026-12-04). Every other state is still a stop. A `405` means the branch rule holds admins to it too: stop and report.
4. The PR read shows `merged: true`.

An admin merge goes past required reviews, never past red or pending CI: step 2 is what keeps it from merging on red.
