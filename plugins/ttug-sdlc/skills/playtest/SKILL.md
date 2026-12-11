---
name: playtest
description: Runs the owner's bulk play-test of a repo's default branch, off the merge path. It builds and serves one commit, lists every PR merged since the last play-tested commit (the newest `playtested/*` tag), and turns each PR's "Play-test:" line into a checklist issue. It then records the owner's verdict per item, files a linked issue for each failure, and tags the commit played. Use when the owner says "play-test", "let's play main", "what's changed since I last played", or before promoting a build to live.
---

# Play-test

The owner plays many merged changes at once, instead of one fenced play-test per PR. Merges don't wait for the owner: build-to-merge's step 5 keeps its automated check, and each PR records what to try in its `Play-test:` line (build-to-merge's PR body). This skill collects those lines for the owner. A repo opts in with `Play-test: bulk` in its repo file (build-to-merge's `settings.md`).

Run it in a local session, where the owner can reach the build. A cloud session can prepare the checklist, but nothing it serves is reachable (`settings.md`, One-instance resources, Play-test).

## 1. The range

```
git fetch -q --tags origin
BASE=$(git tag -l 'playtested/*' --sort=-taggerdate | head -1)
HEAD_SHA=$(git rev-parse origin/<default>)
```

- `HEAD_SHA` is fixed now: it is the commit the owner plays and the one tagged at the end, even if more PRs merge meanwhile.
- No `playtested/*` tag yet: ask the owner where to start (the last release tag, or a date). Never start from the repo's first commit.
- `BASE` equals `HEAD_SHA`: nothing new to play. Say so and stop.

## 2. What changed

The PRs merged in the range, one per merge commit on the default branch:

```
for c in $(git rev-list --first-parent "$BASE..$HEAD_SHA"); do
  gh api "repos/<owner>/<repo>/commits/$c/pulls" -q '.[] | select(.merged_at) | .number'
done | sort -un
```

For each PR, read its body and title (`gh api repos/<owner>/<repo>/pulls/<n> -q '{title, body}'`) and take its `Play-test:` line:

- `Play-test: nothing to play`: leave it off the checklist, and list it under "not played" with that reason.
- No line (a PR from before the line existed, or one opened outside build-to-merge): add it with its title and "no notes: try what the title says".
- A commit in the range with no PR: list it under "not played" by its subject.
- Items the last play-test carried over: the `Carried over:` line in its tag's body (`git tag -l --format='%(contents:body)' "$BASE"`; plain `%(contents)` also prints a signed tag's signature). Add them again, marked carried over.

## 3. The checklist issue

Search the repo's open issues for a `Play-test` title first, and update a match rather than opening a second one. Otherwise create one:

- **Title:** `Play-test <short HEAD_SHA>: <n> changes since <BASE or the start>`
- **Body:**
  - The commit played, and how to play it (step 4's URL).
  - A task list with one item per PR: `- [ ] #<n> <title>: <what to try>`.
  - "Not played" items, with the reason for each.

Give the owner the issue's link. They tick items off from any device, or tell you their verdict per item.

## 4. Build and serve

- A detached worktree at `HEAD_SHA`, never the main checkout: `git worktree add --detach <path> "$HEAD_SHA"`, then install the dependencies.
- The build is a heavy job: through `ttug-memcap` (build-to-merge's `heavy-jobs.md`).
- Serve it with the repo's own command for a played build: its preview or dev server, on a port the OS picks (One-instance resources, Ports). Note the URL in the checklist issue.
- Play from another device: the quick tunnel, only on the owner's go, checked as `settings.md`'s Play-test row says. Stop it when the play-test ends.
- A repo whose play needs a device (a phone app): the build goes on the device the rig names, as `ttug-sdlc:device-walk` says, and the owner plays it there.

## 5. Verdicts

Per item, from the owner's tick or their own words:

- **Pass:** tick it.
- **Fail:** file an issue in the repo, in the owner's words. It gives what they did, what happened, the commit played and `Regressed in #<n>` when the item is a PR; it is unticked, and the checklist item links the new issue. A failure the owner can't pin to one PR is filed against the commit played.
- **Not tried:** leave it unticked. It carries over to the next play-test (step 6).

Never tick an item the owner didn't pass.

## 6. Close

When the owner says the play-test is done:

- **Tag the commit played**, append-only, never moved or forced:

  ```
  git tag -a "playtested/$(date -u +%F)-$(git rev-parse --short "$HEAD_SHA")" "$HEAD_SHA" \
    -m "Play-tested by the owner: <checklist issue URL>" -m "Carried over: #<n> #<n>"
  git push origin "refs/tags/playtested/<that name>"
  ```

  Tag only on the owner's word that this commit is the new baseline, failures filed or not. Without it, the next play-test starts from the old tag again.

- **Carry over** unticked items: their PR numbers go in the tag's `Carried over:` line (leave the line out when there are none) and in the closing comment, so the next play-test lists them again.
- **Close the checklist issue** with a one-line summary: passed, failed (with issue links), carried over.
- **Clean up:** stop the server and any tunnel, then remove the worktree (`git worktree remove <path>`).

## Promoting to live

A repo that releases cuts a release only from a `playtested/*` commit, or names its own rule in its repo file. A repo with no releases treats the newest `playtested/*` tag as its live line.
