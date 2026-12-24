---
name: playtest
description: Runs the owner's bulk play-test of a repo's default branch, off the merge path. It builds and serves one commit, lists every PR merged since the last play-tested commit (the newest `playtested/*` tag), and turns each PR's "Play-test:" line into a checklist issue. It then records the owner's verdict per item, files a linked issue for each failure, and tags the commit played. Use when the owner says "play-test", "let's play main", "walk what's merged", "what's changed since I last played", or before promoting a build to live.
---

# Play-test

The owner plays many merged changes at once, instead of one fenced play-test per PR. Merges don't wait for the owner: build-to-merge's step 5 keeps its automated check, and each PR records what to try in its `Play-test:` line (build-to-merge's PR body). This skill collects those lines for the owner. A repo opts in with `Play-test: bulk` in its repo file (build-to-merge's `settings.md`), which replaces a fenced step 5 play-test: remove that line, or its fence still holds every PR.

It runs the same in a local or a cloud session. One step differs: nothing a cloud session serves is reachable (`settings.md`, One-instance resources, Play-test), so in step 4 a cloud session asks the owner to play `HEAD_SHA` from a local copy, and the rest goes on. The tag push from a cloud session is unmeasured.

**Two options on the `Play-test:` line:**

- **`record in <owner>/<repo>`** (a team's repo, where the play-test is the owner's alone): the checklist and the failure issues go in that repo, as `<R>` in the issue calls below, and the repo played gets no tag, issue or comment. The checklist's title starts `Play-test <repo played> <short HEAD_SHA>:`. (`<repo played>` is its name, no owner). At the close, on the owner's word (step 6), its body gets `Baseline: <HEAD_SHA>` and `Carried over: <PR links>`. The newest closed checklist for that repo with a `Baseline:` line stands in for the base tag everywhere below, its body for the tag's, and an open one is unfinished. Find it with `gh api --paginate '<R>/issues?state=closed&per_page=100' -q '.[] | select(.pull_request | not) | select(.title | startswith("Play-test <repo played> ")) | select((.body // "") | test("(^|\n)Baseline: ")) | "\(.closed_at) \(.number)"' | sort | tail -1`; its `Baseline:` is `BASE_SHA`. PRs are written as full links. A PR someone else opened (its `user.login` is not the owner's, `gh api user -q .login`) is off the checklist: count those in one line.
- **`walk: <skill>`** (a phone app: `ttug-sdlc:device-walk`): that skill walks the items before the owner plays (step 4).

Shell variables don't carry from one Bash call to the next. Write the commits from step 1 into the checklist issue, and paste the literal values into every later command. GitHub goes through `gh api` REST, never `gh issue` (GraphQL, which cloud sessions refuse); `<R>` below is `repos/<owner>/<repo>`. In the owner's own repo, without `record in`, issues get a type and status when created: the checklist `-f type=Task -f status='In progress'`, a failure `-f type=Bug -f status=Backlog` (a refused one: Issues, in build-to-merge's GitHub calls). With `record in`, or in a team's repo: neither.

## 1. The range

Read the repo file as build-to-merge's Repo settings does: `.claude/build-to-merge.md` on `origin/<default>`, else untracked on the main checkout's disk, else where the owner's instructions say it is. With no `Play-test: bulk` line, say the repo hasn't opted in and ask the owner before going on.

```
git rev-parse --is-shallow-repository      # true: git fetch -q --unshallow origin first
git fetch -q --tags origin
git tag -l 'playtested/*' --sort=-creatordate | head -1     # the base tag
git rev-parse "<base tag>^{commit}"                         # BASE_SHA
git rev-parse --short=7 origin/<default>                    # short HEAD_SHA, the same length everywhere
git rev-parse origin/<default>                              # HEAD_SHA
```

A shallow clone lists only part of the range in step 2, with no error, so unshallow it first.

- `HEAD_SHA` is fixed now: it is the commit the owner plays and the one tagged at the end, even if more PRs merge meanwhile.
- No `playtested/*` tag yet (or, with `record in`, no closed checklist): start from the commit the repo file names (`from <sha>`), else ask the owner where to start (the last release tag, or a date), and resolve it to a commit: `git rev-parse "<tag>^{commit}"`, or for a date `git rev-list -1 --first-parent --before=<date> origin/<default>`. Never start from the repo's first commit.
- `BASE_SHA` equals `HEAD_SHA`: nothing new has merged. If the base tag has a `Carried over:` line (step 2), the checklist is just those items; with none, say there's nothing to play and stop.

## 2. What changed

Every commit in the range on the default branch, with the PR that merged it, or `none`:

```
for c in $(git rev-list --first-parent <BASE_SHA>..<HEAD_SHA>); do
  echo "$c $(gh api "repos/<owner>/<repo>/commits/$c/pulls" -q '[.[] | select(.merged_at and .base.ref == "<default>") | .number] | first // "none"')"
done
```

A PR rebase-merged with several commits prints its number once per commit: keep each PR once. For each PR, read its body and title (`gh api repos/<owner>/<repo>/pulls/<n> -q '{title, body}'`) and take its `Play-test:` line:

- `Play-test: nothing to play`: leave it off the checklist, and list it under "not played" with that reason.
- No line (a PR from before the line existed, or one opened outside build-to-merge): add it with its title and "no notes: try what the title says".
- A commit with `none`: list it under "not played" by its subject, so the owner knows an unreviewed change is in the build.
- Items the last play-test carried over: the `Carried over:` line in its tag's body (`git tag -l --format='%(contents:body)' <base tag>`; plain `%(contents)` also prints a signed tag's signature). Add them again, marked carried over.

## 3. The checklist issue

Look for an open checklist first:

```
gh api --paginate '<R>/issues?state=open&per_page=100' \
  -q '.[] | select(.pull_request | not) | select(.title | test("^Play-test [0-9a-f]{7}:")) | "\(.number) \(.title)"'
```

With `record in`, the title test is `startswith("Play-test <repo played> ")` instead.

- One for this short `HEAD_SHA`: resume it, keeping its ticks.
- One for another commit: its verdicts belong to that build. Ask the owner whether to close it (its untried items carry into this checklist) or to finish it at its own commit instead.
- None: create one (`gh api <R>/issues -f title='<title>' -F body=@<file>`, with the type and status above where they apply); edit its body later with `gh api -X PATCH <R>/issues/<n> -F body=@<file>`.


- **Title:** `Play-test <short HEAD_SHA>: <n> changes since <base tag or start commit>`, where `<n>` counts PRs and `none` commits
- **Body:**
  - The commit played, and how to play it (step 4's URL).
  - A task list with one item per PR: `- [ ] #<n> <title>: <what to try>`.
  - "Not played" items, with the reason for each.

Give the owner the issue's link. They tick items off from any device, or tell you their verdict per item.

## 4. Build and serve

- A detached worktree at `HEAD_SHA`, never the main checkout: `git worktree add --detach <path> <HEAD_SHA>`, then install the dependencies.
- The build is a heavy job: through `ttug-memcap` (build-to-merge's `heavy-jobs.md`).
- Serve it with the repo's own command for a played build (its preview script, else its dev server; ask the owner when neither is clear), on a port the OS picks (One-instance resources, Ports). Note the URL in the checklist issue.
- Play from another device: the quick tunnel, only on the owner's go, checked as `settings.md`'s Play-test row says. Stop it when the play-test ends.
- A repo whose play needs a device (a phone app): the build goes on the device the rig names, taken as `ttug-sdlc:device-walk` says (a test phone with the `Phone:` command, so no walk takes it mid-play), and the owner plays it there. The claim lasts as long as this session: keep it open until the verdicts are in, then give the phone back.

- With `walk: <skill>`: run it on the build of `HEAD_SHA`, with the checklist's items as its scope, one row per item. A pass ticks the item with a link to its evidence; a failure is filed as step 5 says, from the walk's evidence in place of the owner's words. A cloud session has no device: it leaves the walk to a local session, and says so. What it can't drive or judge (feel, another kind of phone) stays unticked for the owner, named as theirs.

## 5. Verdicts

Per item, from the owner's tick or their own words:

- **Pass:** tick it.
- **Fail:** file an issue in the repo (`gh api <R>/issues -f title=… -F body=@<file>`, as type Bug where types apply, above), in the owner's words. It gives what they did, what happened, the commit played and `Regressed in #<n>` when the item is a PR. Mark the item failed, linking the new issue (`- [ ] ~~#<n> …~~ Failed: #<issue>`). The issue tracks it from here, so a failure doesn't carry over. A failure the owner can't pin to one PR is filed against the commit played.
- **Not tried:** leave it unticked. It carries over to the next play-test (step 6).

Never tick an item that neither the owner nor the named walk passed.

## 6. Close

When the owner says the play-test is done:

- **Tag the commit played** (with `record in`: no tag, a `Baseline:` line in the checklist's body instead, on the same word from the owner), append-only, never moved or forced:

  ```
  git tag -a playtested/<YYYY-MM-DD>-<short HEAD_SHA> <HEAD_SHA> \
    -m "Play-tested by the owner: <checklist issue URL>" -m "Carried over: #<n> #<n>"
  git push origin refs/tags/playtested/<YYYY-MM-DD>-<short HEAD_SHA>
  ```

  Tag only on the owner's word that this commit is the new baseline, failures filed or not. Without it, the next play-test starts from the old tag again.

- **Carry over** the items not tried (not the failed ones): their PR numbers go in the tag's `Carried over:` line (leave the line out when there are none) and in the closing comment, so the next play-test lists them again.
- **Close the checklist issue** with a one-line summary: passed, failed (with issue links), carried over (`gh api <R>/issues/<n>/comments -f body=…`, then `gh api -X PATCH <R>/issues/<n> -f state=closed -f state_reason=completed`).
- **Clean up:** stop the server and any tunnel, then remove the worktree (`git worktree remove <path>`).

## Promoting to live

A repo that releases cuts a release only from a `playtested/*` commit (with `record in`, the newest closed checklist's `Baseline:` commit), or names its own rule in its repo file. A repo with no releases treats the newest `playtested/*` tag as its live line.
