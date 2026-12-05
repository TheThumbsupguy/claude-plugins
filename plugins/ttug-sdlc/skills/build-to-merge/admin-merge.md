<!-- Part of ttug-sdlc:build-to-merge. Read when SKILL.md points here. -->

# Admin merge

**`admin`** on the call (`/ttug-sdlc:build-to-merge reviews 3 admin <scope>`) is the owner's word for an admin merge on this run's PR, given up front. A repo allows admin merges only with an `Admin merge:` line in its repo file that names at least one required check (`Admin merge: allowed on <owner>'s word · required checks: <name>, <name>`). Without that line `admin` is ignored: say so in one line at the start and run as if it were not on the call. With it, `admin` is either/or: step 8 merges as admin and never tries a normal merge first; without `admin`, step 8 tries only a normal merge, and a refusal is a stop. Where the repo file's merge fence names the owner's admin word as a release, `admin` on the call is that word; it lifts no other fence, no failed check and not `ask`. The PR body's mode line says which (SKILL.md, PR body). That line is a record only: a resumed run (a compaction, a new session) gets an admin merge only from the owner's word, given again.

Never merge as admin unless the repo file has an `Admin merge:` line and the owner said so for this PR: `admin` on the call, or their word for this PR given during the run (after a refusal, as a merge-fence release, or again on a resumed run); from then on step 8 is either/or as with `admin`. Nothing else on the call counts as that word.

**How**, with the calls in SKILL.md's GitHub calls:

1. The PR read: note `head` and `mergeable_state`.
2. The checks read on that head, just before the merge. Every row must be done and green as GitHub calls defines it: an admin merge goes past what `mergeable_state` reports, so a red or pending check that `blocked` hides is caught only here. And every check the `Admin merge:` line names or the branch requires must have a row reading `success`; missing, pending, skipped or neutral is not passed. Anything short of that: stop. The branch's required checks:
   - Classic protection: `gh api <R>/branches/<default>/protection/required_status_checks -q '.checks[].context'`. It requires none only when the reply is 404 "Branch not protected" or "Required status checks not enabled", or 403 "Upgrade to GitHub Pro…" (a private repo on a plan without protection; measured 2026-12-04). Any other 404 or 403 (a token that can't read protection): stop.
   - Rulesets: `gh api --paginate <R>/rules/branches/<default> -q '.[] | select(.type=="required_status_checks") | .parameters.required_status_checks[].context'`.
3. The merge call, with `sha` set to that head. Of the states the normal merge stops on, an admin merge goes on only at `blocked`. Every other state is still a stop. Any refusal (a `405`, a `403`): report its `message` word for word and stop. A token without admin rights, a merge method the repo does not allow and a rule that holds admins all refuse this way.
4. The PR read shows `merged: true`.

**What `admin` goes past:** everything `blocked` stands for: missing or code-owner reviews, unresolved conversations, required deployments, signed commits, and required checks as far as GitHub is concerned (measured 2026-12-04, classic protection without admins enforced: a missing review and a required check both). The `Admin merge:` line is the repo's consent to that. Step 2 is what keeps CI from being skipped too: never merge as admin on red or pending CI.

Measured from a local session. From a cloud session it is untested; the cloud token read the repo's admin-only merge settings on 2026-12-04, but whether it may merge past `blocked` is not known, and a refusal is the stop in step 3.
