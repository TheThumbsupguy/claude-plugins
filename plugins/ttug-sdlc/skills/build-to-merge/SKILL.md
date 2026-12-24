---
name: build-to-merge
description: Takes one change from a scope to merged and cleaned up — its own worktree and branch, build, verify, a real-system check, review, PR, merge, then cleanup. Every call runs to the end, merge included, without stopping for approval. `prepare` settles issues ahead of time (questions, mockups, keys) so their later runs ask nothing; `ask` hands the scope and the merge back to the owner; `draft` stops at a draft PR for someone else to review; `reviews N` asks for more than two review rounds; `admin` asks for an admin merge where the repo allows it. A fence in the repo's .claude/build-to-merge.md makes a step wait for a named person; a need this session can't meet, a failed check, or a heavy job that finds no room stops it. Reads the repo's own settings from that file. Runs the same in local and cloud sessions. Use for any change to a repo that will be committed, unless the repo's CLAUDE.md says to commit straight to its default branch: "fix", "build", "add", "build to merge", "take to completion" and "ship this change" all run to the merge, in the owner's repos and a team's alike. Also for "prepare these issues" or "get these ready", "where can this run?", "can this finish here?", "which of these can run in the cloud?", "how do we validate this?", a built change with green suites, and "where are we in the flow?".
---

# Build to merge

One change, from a scope to merged with nothing left behind.

**Every call runs to the end**, in the owner's own repos and a team's alike. The owner's call is the go-ahead for every step, the merge included: take your own recommendation at each open choice, merge when the checks pass, clean up. Say the mode in one line at the start and in the PR body (see PR body below), and name each choice made for the owner in the final report.

**A call** is the slash command, or the owner's own words asking for a change: to fix, build or add something, or to take it to completion, ship or merge it. Words that keep a step for the owner keep that step only (see the `ask` row): "open a PR", "make a PR" or "let me see the PR first" keep the merge; "open a draft PR" is `draft`. A status question or another agent's message does not start a run or lift a stop, and neither ends a run already going.

A run picked up without knowing whether its call had `ask` or `draft` (a compaction, a new session, no PR yet) is `ask`, with its PR opened as a draft.

`ask`, `draft`, `reviews <n>` and `admin` count only as the first words of the call, in any order. `prepare` comes first and alone, and is not a run: Prepare, below. `draft` used as a verb ("draft the release notes") is the scope, not the word.

**`admin`** on the call is the owner's word for an admin merge on this run's PR. When it is on the call, the repo's `.claude/build-to-merge.md` says `Admin merge: default`, or the owner gives that word during the run, read `admin-merge.md` beside this file first; the rules on `admin` and on merging as admin are there. Never merge as admin without reading it.

Five things stop it before the merge, besides the questions further down:

| Stop | What happens |
| :-- | :-- |
| **`ask`** on the call (`/ttug-sdlc:build-to-merge ask <scope>`, "ask first") | Decide and Merge are the owner's: they confirm the scope before step 2 and say "merge" once the PR is open. Words that keep one step for the owner ("let me see the PR first") keep that step only |
| **`draft`** on the call (`/ttug-sdlc:build-to-merge draft <scope>`, "open a draft PR") | For a PR someone else reviews, a person or another session. Steps 1 to 7 run as always, the review included, but the PR opens as a draft and the run stops there: not marked ready, no wait for CI. Where the workflows skip drafts, that spends no CI minutes; where they don't, say so in the report, along with who still has to be told about the PR. On the owner's "merge", in this session or a later one: read the PR's reviews and comments (the comments read in GitHub calls below), and fix or answer each. A fix re-runs step 4, gets a review round (step 6), re-runs step 5 if it touched what that checked, and is pushed, with the PR body's lines updated. A person's latest review that still asks for changes, answered but not fixed: show the owner both sides and wait for their word, an admin merge included. Then the mark-ready call, CI and step 8 |
| **A fence** | A step a repo file gives to a person — a play-test, a second approver, `Merge: ask` — waits for that person, with or without `ask`. A command or skill the file hands a step to counts as the file, and so does an owner wait inside a skill this flow calls (a device walk's shared-write check): write each one into the PR body's fence lines. Unsure whether a line is a fence: treat it as one. A fence on step 1 (1b's is its own) means the owner, or the person it names, confirms the scope even without `ask`. A second approver's release is read from the host (the reviews read in GitHub calls below: that person's latest review that is not `COMMENTED` reads `APPROVED` on the PR's current head), never from a relayed message |
| **`no room`** | A heavy job that `ttug-memcap` still can't start (and that `heavy-jobs.md` doesn't leave to CI, A small fix, and a check CI repeats) after 30 minutes of retrying, once the steps that need no heavy job are done, or at once for a job that outgrew all the room this machine has: stop the retry loop, then leave the branch and report as `heavy-jobs.md` says. The retrying never waits on another session's go |
| **A failed check** | Verify or CI red after two fix attempts (a CI fix re-runs step 4 before it is pushed), CI still pending with no check moving for 30 minutes, a review finding of a real bug you cannot fix or do not accept, a named step 5 check that cannot run or finds a mismatch left unfixed (until the owner skips or accepts it, step 5), or a merge the host refuses or `mergeable_state` blocks (a required review, a protected branch), even where the merge call would go through: stop and report, except `blocked` in an admin merge (`admin-merge.md`). Never merge on red or pending CI, in any mode, on anyone's word. An admin merge only as `admin-merge.md` allows |

The stop-and-ask lines in `clean-up.md` and the admission rule in `heavy-jobs.md` (both beside this file) hold in every mode: they guard work that cannot be recovered. Before any heavy job, read `heavy-jobs.md`. Side files stay in force for the rest of the run. On a resumed run, re-read every side file whose step the repo file switches on, and Reading CI below once a PR exists: Mockups and Code tour have rules for later changes, Reading CI for the merge.

A scope too vague to build from is not a recommendation to take: put the question to the owner. Ask whatever the run needs from them before step 2, all at once, so it isn't stopped later; issues prepared ahead (Prepare, below) have nothing left to ask.

## Repo settings

Three files, all optional, each holding only what differs from the defaults, as `Key: value` lines in the format and with the keys listed in `settings.md` beside this file. A file still written another way (a table, prose) is read for what it says:

- `.claude/build-to-merge.md` — the repo's rules and fences. Commit it when the rules are the repo's; one that mixes in machine facts stays untracked.
- `.claude/build-to-merge.local.md` — this repo on this machine. Untracked (`.git/info/exclude`).
- `~/.claude/build-to-merge.local.md` — what every repo on this machine shares. Written once, not per repo.

Read the repo's two once, at the start, from the repo's **main checkout**, not the worktree. Name the repo being changed: the shell may have started somewhere else.

```
G=$(git -C <repo being changed> rev-parse --path-format=absolute --git-common-dir) || { echo "GIT ERROR: stop"; exit 1; }
MAIN=$(dirname "$G"); echo "MAIN=$MAIN"
test -d "$MAIN/.git" || { echo "NO MAIN CHECKOUT: stop"; exit 1; }
git -C "$MAIN" fetch -q origin || echo "FETCH FAILED: the origin copy may be stale"
for f in build-to-merge.md build-to-merge.local.md; do
  if git -C "$MAIN" cat-file -e "origin/<default>:.claude/$f" 2>/dev/null; then
    echo "== $f (committed, from origin/<default>)"; git -C "$MAIN" show "origin/<default>:.claude/$f"
  elif [ -f "$MAIN/.claude/$f" ]; then echo "== $f (untracked, from disk)"; cat "$MAIN/.claude/$f"
  else echo "== $f: absent"; fi
done
f=~/.claude/build-to-merge.local.md; [ -f "$f" ] && { echo "== machine file"; cat "$f"; } || echo "== machine file: absent"
```

**No file** means the `MAIN=` line names the repo being changed and both repo files read `absent` (the machine file may be present): read the repo file from where the owner's instructions say it is kept, when they do; else use the defaults and say so once. `GIT ERROR`, `NO MAIN CHECKOUT` (a bare repo, a submodule, not a repo at all) or anything else is not "no file": stop and ask where the files are.

An untracked file is read from the main checkout's disk (a worktree does not have it); a committed one from `origin/<default>`, so a stale checkout cannot hide a fence and an unmerged edit cannot lift one. The fences found at the start hold for the whole run, whatever happens to the files after: a change cannot remove a fence and then merge itself past it.

What the files say wins over this file, step by step. On machine settings (ports, paths) the repo's local file wins over the machine file, and both win over the repo file; elsewhere the repo file wins. Either local file can add a fence, never remove one. A file may move a step (a play-test after the PR opens): its order wins too. A step none mentions uses the default below.

## The flow

| # | Step | Default | Done means |
| :-- | :-- | :-- | :-- |
| 1 | **Decide** the scope | An issue (GitHub, or another tracker read through its own tool), by number or link, or the owner's request in their own words. A prepared one: Prepare, below. The call confirms it. Then check that this session can finish it: Where can it run, below. `ask`, or a fence on step 1: plan mode (`EnterPlanMode`) — each open choice put to the owner through the question prompt, one at a time, with a recommendation; the plan states the problem, what done means, and the steps. No plan mode (a headless run): the same plan in chat, and wait for the owner's word | Scope stated back in one line, then the line from Where can it run, below. `ask`, or a fence on step 1: the owner approved the plan, and it becomes the PR summary |
| 1b | **Mockups** | None. When the repo file switches it on: read `mockups.md` | Each screen built was approved by id |
| 2 | **Branch** in its own worktree | Claude Code's own worktree, inside the repo — see Worktree below | Work happens there; the main checkout stays on the default branch. Where Issue status, below, applies, the issue reads `In progress` |
| 3 | **Build** | Commits as Names (under Worktree, below) says | The change is committed; each new guard was seen to fail against a planted defect |
| 4 | **Verify** | The repo's documented check command (`verify` script, else lint + typecheck + tests), through `ttug-memcap`, as `heavy-jobs.md` says. A shallow clone (`git rev-parse --is-shallow-repository` prints `true`): `git fetch --unshallow origin` first, since a history-reading check fails on one | Green, read from its own exit code, or one job left to CI as `heavy-jobs.md` allows (A small fix, and a check CI repeats). No check command found: say so, do not invent one |
| 5 | **Check for real** | None: say so | The check the repo file names for this change's type of work, run as named (a device walk, a play-test, a staging read); how to pick and run it is Check for real below. A change that could be several types runs each; unsure whether a type applies: run it. Each other type the repo file names a check for is decided here too: `not this change` (PR body below) or run. Before step 7, unless the repo file places it later. A fix it leads to re-runs step 4 and gets a review round (step 6). Never optional: a named check that cannot run, or a mismatch left unfixed, is a stop until the owner's own word, given after the call, skips or accepts it. Its lines go in the PR body (see PR body below), added with the body update (GitHub calls below) when the check comes after the PR |
| 6 | **Review** | Claude Code's `/code-review high`, up to two rounds — more with `reviews <n>`, see Review rounds below. Run each round as a fresh session from the worktree, as a background job with a 15-minute timeout: `cd <worktree> && git fetch -q origin && B=$(git merge-base HEAD origin/<default>) && claude -p --append-system-prompt "Review exactly this change: the diff $B...HEAD in this worktree plus any uncommitted changes. Apply the repo's CLAUDE.md rules." "/code-review high"`. The stated range keeps a stale local default branch, or a pushed branch, from changing what it reviews. Review rules go in the repo's CLAUDE.md, saying which breaks are real bugs | A round counts only when the command exits 0 and prints its findings list (an empty list is clean); anything else is a re-run, then a stop. Each real bug fixed or taken to the owner, never dismissed; then step 4 re-run, and step 5 too if the fix touches what it checked; every other finding fixed, or listed in the PR body with why it is not a bug |
| 6b | **Code tour** | None. When the repo file switches it on: read `code-tour.md` | The owner said `tour done` or `skip tour` before the PR, or no code path (skipped) |
| 7 | **PR**, then CI | From the worktree: `git push -u origin <branch>` (refused — auth, a hook: stop and report; `--no-verify` only where a repo file says so), then open it with the create call in GitHub calls below (a draft with `draft` on the call or where the repo file says), a conventional-commit title, and the body below (see PR body), read back with the PR read. A draft: the mark-ready call in GitHub calls below, once the body is right (a repo file may say later; with `draft` on the call, stop here until the owner's "merge"). Then CI, as in Reading CI below | PR open with the PR body lines, ready for review unless the repo file marks it ready later, CI green. Where Issue status, below, applies, the issue reads `In review`. With `draft`: the draft open with those lines |
| 8 | **Merge** | Straight after step 7. First read the mode, fences and step 5's lines back from the PR body (a missing step 5 line, including one for a type the repo file names, or `none named` for such a type: back to step 5; each `not this change` re-checked against the PR's changed files, and a path that now reaches that type, or a fenced type without that person's word: back to step 5; `after PR open`: run step 5 now; a `Stopped at step` line: back to that step; a `Verify:` line: the check it names must read `success` on the current head, `skipped` is a stop; with step 6b on, a missing `Code tour:` line: back to step 6b): the stricter of that and what you hold wins, and no mode line reads as `ask`. `ask`, `draft`, or a fence on the merge: wait for the person it names. A fence on an earlier step waits there, not here. A PR still a draft (one the repo file marks ready later): the mark-ready call first. `Mode: draft` waits only until the owner's "merge": then do the `draft` row of the stop table once, and go on to the merge call. Merge with the merge call in GitHub calls below, which touches no local checkout; the method is one the repo allows, squash when several. A session that entered with `EnterWorktree` stays in the worktree: step 9 removes it. An admin merge only as `admin-merge.md` allows | The PR read shows `merged: true`; an issue left open has its status set (Issue status, below) |
| 9 | **Clean up** | All of `clean-up.md`, in order, as soon as the PR is merged | Its final check reads clean, as `clean-up.md` defines it |

**Progress.** At the start of a run, put the flow's steps in the native task list (`update_plan` in Desktop; the CLI's task tools): 1–9, plus 1b and 6b when the repo file switches them on. Advance it as each step is done. The turn that ends the run, at the merge or at a stop, closes with the native wrap-up (`wrap_up` in Desktop): the final report in its recap, a stop's question in its ask. No native list or wrap-up (a headless run, a subagent): the same, as lines in chat.

A shell or agent outside the worktree sees the wrong branch — that is why step 6 starts its session in the worktree and step 7 runs from it.

**Review rounds.** Up to two by default. `reviews <n>` on the call (`/ttug-sdlc:build-to-merge reviews 3 <scope>`, and it combines with `ask`) or a count in the repo file asks for up to n; the larger of the two wins, so the call can raise a repo's count, not lower it. Never fewer than one: in a repo with no CI the reviewer is the only independent check. Each round after the first is a fresh session on the whole change as it stands after the last round's fixes, never given the earlier findings — an unanchored read is the point, which is why a round is a new `claude -p` and not a call from this session. Fix what it finds as in step 6. A round that finds no real bug ends the reviewing, so a clean first round is the only round: extra rounds re-read a change after its fixes. The rounds go in the PR body.

## Prepare (ahead of time)

`prepare` as the first word of the call (`/ttug-sdlc:build-to-merge prepare #12 #15`), or the owner's own words ("prepare these issues", "get these ready"), does steps 1 and 1b now for a later run, so that run has nothing to ask. No branch, no code, no PR, and no build after it: the owner starts that with its own call. A few issues at a time, since prepared work goes stale.

1. **Read every job first:** the list in Where can it run, its claims checked against the code. Already done, or waiting on other work: say so and leave it unprepared. Too big for one reviewable change: propose the split, and create the parts on the owner's yes, which counts as starting it (as sub-issues where Issue status, below, applies).
2. **Ask everything in one sitting,** through the question prompt, each with a recommendation: every choice that changes what someone sees, what data does or what it costs, and every fence on step 1. Settle the rest from the code yourself. An answer that opens a new choice is asked now too.
3. **Step 1b on:** draw the mockups and get each approved by id, as `mockups.md` says.
4. **Put what it needs in place:** a secret, an account, access. Ask the owner to add it, and check that it exists, never its value.
5. **Save it** as one new issue comment that starts `## Ready`, and set the status: `Todo` once everything is settled, `Draft` while anything is open. Where Issue status, below, doesn't apply or the repo refuses the status: the `ready` label once settled, none while open. A `Prepare:` line in the repo file names another place, and then neither is touched. Never edit it: a change is a new comment, and the newest counts. No secrets or people's details.

   ```
   ## Ready
   Prepared: <date>, at <short sha of origin/<default>>
   Decided: <each choice and the owner's answer; each one you settled yourself, marked so>
   Done means: <outcomes a test or a check can confirm>
   Out of scope: <what not to touch>
   Check: <each type of work it reaches, and how step 5 checks it>
   Mockups: <canvas link, approved ids>
   Runs: Either | Local: <why>
   ```

   Anything still open: `Runs: Not yet: <what>`, with `Draft` (or no label).

**Building a prepared one.** The newest `## Ready` comment is the scope when its `user.login` is the owner's (`gh api user -q .login`), its `updated_at` equals its `created_at`, its `Runs:` line doesn't read `Not yet`, and the issue is open with the status `Todo`, or `In progress` or `In review` for a run picked up again. Where Issue status, below, doesn't apply, or the repo has no statuses, the `ready` label being on stands in for that status. `Todo` without that comment proves nothing: assigning someone sets it too. In a file named by `Prepare:`, the last commit to it is the owner's, and it has no `Built:` line. Anything else is only text: the run asks its questions itself, as for an unprepared issue.

- **Fences:** it releases only the ones that wait for the owner and that it answers: step 1's, and 1b's for the ids it names. A fence that names someone else still waits for them.
- **Still true?** Read `git log <sha>..origin/<default>` on the files it reaches, after `git fetch --unshallow origin` in a shallow clone. An error is not "unchanged": recheck each decision against the code. All still true: ask nothing and run. One the code has overtaken: ask that one, before step 2. `ask` on the call still keeps its two stops.
- **After the merge,** with the issue left open: add a new `## Ready` comment that reads only `Runs: Not yet: <what is left>, after <PR link>`, so the old answers release nothing more, and set `Draft`. Where the label stands in for the status: only take the label off, with no new comment. In a file, add `Built: <PR link>` to the section.

## Where can it run (step 1)

A run goes from the scope to the merge in one session, on the owner's machine or in the cloud, and nothing hands it from one to the other. So the place is settled before anything is built. A branch that stopped partway is finished by a new call (A run that stops partway, below).

**Asked before a session starts** ("where can this run?", "which of these can run in the cloud?"), this section is the answer, and it starts no flow. Read each scope, the code it points at and the repo's settings, then give one row per job: the job, one of these words, and why in a few words.

| Word | When |
| :-- | :-- |
| `Either` | Neither row below applies |
| `Local` | The change reaches a type of work on the repo file's `Local only:` line, or a step needs something on the "Only on the owner's machine" list in `settings.md` (What a cloud session has), or the repo file is one no cloud session reads (untracked, with no place named in instructions a cloud session loads: there the run would use the defaults), or a local file adds a fence |
| `Not yet: <what>` | It can't finish in either place: an open choice that is a person's, other work that comes first, a scope no tool here can read. Offer to prepare it |

A secret or a setting the cloud environment lacks but the owner can add keeps `Either`, with `add <what> first` in the why. Read these from what is recorded, and say so; anything not recorded either way is `(unchecked: <what>)`.

**At the start of a run,** test it here:

1. **List what the job needs,** for every step to the merge, the switched-on ones (1b, 6b) included. Read the scope in whatever form it came (an issue in any tracker with its comments, or the owner's words), the code it points at, and the repo settings when there are any. Check its claims against the code as it is now: tickets go stale. A ticket number no tool here can read is a missing scope, whatever else mentions it: ask for its text.
   - Decide: a choice the scope or a repo file marks as a person's or as not made yet ("undecided", "not ready"); one it doesn't mention is yours to take, and so is a marked one where a repo file hands such choices to you. Other work it waits on: read that work's state now, since a "blocked" note goes stale. Someone else already building it counts too.
   - Build and Verify: the repos, tools, services and secrets it takes.
   - Check for real: what the check for this type of work runs on (a device, an emulator, a browser, a backend, a third party's test account), and any check the scope itself asks for. Which types apply follows the Step 5 rule in PR body below.
   - PR, Merge and Record: the right to push, this session's own limits on branches or repos, the people the fences and the host's merge rules name, any other repo or tracker the settings write to.
2. **Look for each thing, here and now,** with a quick read; take, boot and install nothing. `Local only:` is the one thing read from the kind of session: in a cloud session (`CLAUDE_CODE_REMOTE` is `true`), a type of work it names can't finish here. Everything else gets the same test in both places. For example: the machine's `Emulator:` or `Phone:` command in its `check` form (`settings.md`), and only without one `adb devices` and `/dev/kvm`; `docker info`; `git ls-remote <repo>`; `gh api repos/<owner>/<repo> -q .permissions.push`; a tool by its name, the deferred ones included (`ToolSearch`); a secret by whether its file or variable exists, never its value. Installed but stopped, busy, or installed by the repo's own setup counts as here.
3. **Say one line, then act on it.** Several things missing: name each; the lowest row of the table that applies decides what happens.

   | Line | When | Then |
   | :-- | :-- | :-- |
   | `Finishes here` | Nothing is missing | Run |
   | `Waits at step <n> for <who>: <what>` | A person's step: a fence (one on step 1 included), a check the repo file gives to a person, with everything else it needs here, a merge someone else approves | Run; the step waits for them as it always does |
   | `Can't finish here: <what>` | Any step lacks a thing, other work comes first, a choice is a person's with no fence for it, or there is no change to a repo to make | Stop before step 2, with nothing built. Something the owner can give this session (a choice, a secret, access; on their own machine, a phone plugged in or a tool started): ask for it, and run once it is here. A secret or setting saved in a cloud environment may reach only a new session: look again once it is added, and if it isn't here, say to start a new one and end. In a cloud session, something only the owner's machine has: add `start it locally`, and end. Nothing to change: say so and end |

   What you couldn't test goes at the end of the line, `(unchecked: <what>)`, and changes nothing else. A part of the scope that is no change to a repo (a console setting, a production write), or a record that can't be written from here (a scope page or a follow-up list in another repo, a tracker's status), holds nothing up: add `leaves <part> for <who>` and repeat it in the final report. With part of the scope left, the issue stays open: no closing keyword in the PR (PR body below) or a commit, and after the merge read the issue or ticket and reopen it if the merge closed it. This holds over a repo file's own closing or done rule, which is for a finished scope.
4. **Check the line again once the change is built** (the flow's step 3), against the files that changed: a scope can undersell its work. A new need gets the same test, and a changed line is said again; one that now reads `Can't finish here` is asked for, or stops the run as below. A resumed run tests again too.

**A run that stops partway** (`no room`, or a need found only once the change was built) keeps its branch. First do the steps that don't need the missing thing: for a device, verify and the review; for `no room`, only steps with no heavy job. Open no PR. Add an empty commit (`git commit --allow-empty`) whose message holds what only this session knows, then push (`heavy-jobs.md` says when a `no room` stop leaves it unpushed): `Stopped at step <n>: <why>`, `<n>` being the first step not done, the scope or its link, any check the scope asks for, the call's words (`ask`, `draft`, `reviews <n>`, any that keep the merge; never `admin`, which the owner gives again), the mode, the fences, the review rounds done and the mockups approved by id. No people's details or secrets in it. Where a PR is already open, the PR body's `Stopped at step` line says it instead. The report names the branch, what it lacks and, from a cloud session that lacks something only the owner's machine has, that it finishes there. End there: start, propose or hand over to no other session.

A run asked to finish a branch reads that commit first, or the PR body's `Stopped at step` line where a PR is open, then works in the branch's worktree where this machine has one (`git worktree list`), else in a new one from it (`git fetch origin`, then `git worktree add <path> <branch>`, run in the main checkout; `<path>` from the repo file's `Worktree:` line, else `.claude/worktrees/<name>`), and carries on at that step.

## Check for real (step 5)

Loaded outside a run ("how do we validate this?", or a built change with green suites), this section is the answer, and it starts no flow. Step 5 runs on every change the repo names a check for: this section picks how to check, never whether, and a check or environment the repo file names is run as named.

**What did the tests fake?** Every suite stands in for something: a mocked backend, a fixture response from a third party, an admin client where users have roles, an always-online device. Check *that thing* for real, once, in the cheapest environment that has the real one.

Why: a change once passed eleven review rounds, CI and a mutation-tested suite, then failed on its first real third-party token, because the fixture listed a permission scope the real API never returned. One real round-trip found it.

1. List what the tests faked for this change: mocks, fixtures, roles, connectivity.
2. Pick the cheapest environment that has each of them for real, among those the repo file leaves open; a check it names for this type of work runs as named, except as walked once below. The repo's settings name its environments, cheapest first (`Environments:`), and the check per type of work (`Check for real (<type>):`), read as in Repo settings above (from the main checkout and `origin`, never the branch's copy). A change that spans types takes each row it touches, but **each app screen is walked once**: when one row needs a device or an emulator anyway, every changed screen of that app is walked there, in each state its own row asks for, and not again in a browser build that only stands in for the app (a web build its users get keeps its own check). That counts as the other row's check, and its PR body line says so; a fence on that row still waits for its person. What the device can't show, and pages that are not the app's, keep their own check. No settings: report what the tests faked and touch no environment.
3. On an Android phone: `ttug-sdlc:device-walk`; on an iPhone, the owner walks it per the repo settings. In a browser: `ttug-sdlc:drive-browser`. Server-only: query it as the real roles, the denial path too, and keep the output. Machine routes (devices, credentials) go in the device-walk rig (`Rig:`).
4. For a third-party call the change adds or alters, put the real response next to the test fixture and diff them.
5. A mismatch is a finding: fix it before merge, or take it to the owner; in a run, one left unfixed is a stop until the owner accepts it. Never re-run until green without saying so.
6. In a run, the evidence goes in the PR body (a link to the record is fine). Asked on its own: in the record folder, or in the answer.

Traps that fake a pass:

- Suites that skip without credentials still read green. Read the skipped count.
- A green suite can be vacuous: plant a defect and watch it fail.
- An open screen shows stale server state until its next refresh.
- An installer can exit 0 on failure: prove an install by the package's timestamp.

## PR body

A short summary of the change, then the issue, then one line each. The issue: `Closes #<n>` for a GitHub issue in this repo, `Closes <owner>/<repo>#<n>` for one in another, the ticket's link for another tracker (never `#<n>`). Part of it left over (Where can it run): `Part of` in place of `Closes`. This is the one list; side files say when a line applies.

- **Mode:** `Mode: runs to the end`, or `Mode: ask — merge waits for <who>` (`ask` on the call, or words that keep the merge), or `Mode: draft — merge waits for <who>`. A `Mode: to the PR` line on a PR opened before this rule reads as `ask`. For an admin merge, add `admin on the call`, `admin by the repo file` or `admin ignored: no Admin merge line` (`admin-merge.md`).
- **Fences:** `Fence: <step> waits for <who>`, one per fence found, and one per fence added during the run (`mockups.md`).
- **Step 5:** one per type of work this change reaches, and one per other type the repo file names a check for, its evidence beside it (a link to the record is fine): `Step 5 (<type>): passed` · `passed, on the device with <other type>` (walked once, Check for real) · `none named` · `after PR open` (until the evidence is in) · `skipped: <reason>, <owner's word>` · `mismatch accepted: <what>, <owner's word>` · `not this change: <why>` — a named type the change doesn't reach. A change to dependencies, build or bundler config, or code shared with that type reaches it; the why names the changed paths. Unsure: it reaches, run the check. Decide it before trying the check: once the check was tried, `not this change` is gone, and a check that cannot run is a stop. A type whose check carries a fence adds that person's own word, given after the call; without it the fence waits. A type placed after the PR opens reads `after PR open` until decided.
- **Play-test** (a repo file with `Play-test: bulk`): `Play-test: <what to try>`, one sentence the owner can act on in the build, from the acceptance criteria and the review findings; or `Play-test: nothing to play` for a change no player would see. `ttug-sdlc:playtest` collects these.
- **A run that stopped with the PR open** (Where can it run): `Stopped at step <n>: needs <what>`, or `Stopped at step <n>: no room for <job>` (`heavy-jobs.md`), `<n>` being the step whose job found no room (4 for a CI fix's verify), plus `, commits not pushed` when some wait on the machine that stopped (no machine name). The run that carries on starts at that step, and takes the line out once the step has passed and those commits are pushed. Never merge while it stands.
- **A verify job left to CI** (`heavy-jobs.md`, A small fix, and a check CI repeats): `Verify: <job> not run at <head sha>, no room; passed at <sha>; CI's <check> is the gate`. Taken out once the job passes here at the head.
- **Review:** how many rounds ran, and the findings left unfixed. Fixes after the last round: say verify alone covers them.
- **Step 6b on:** `Code tour: done, <owner's word>` · `Code tour: skipped, <owner's word>` · `Code tour: no code path, skipped`, with the tour verbatim or its link when one was written.
- **Step 1b on:** the canvas link.

## Reading CI

Two reads say which kind of repo this is:

```
git -C "$MAIN" ls-tree -r --name-only origin/<default> -- .github/workflows
git diff --name-status --diff-filter=A "$(git merge-base HEAD origin/<default>)" HEAD -- .github/workflows   # in the worktree
```

- **No CI** — both print nothing and the repo file has no `CI:` line. Say so, do the checks read once, and with no rows step 7 is done at PR open: no wait, no watch. A row there is CI, whatever the files say.
- **Checks from an app**, with no workflow file — the repo file says `CI: wait <n> minutes for checks`. That is a setting, not a fence: it names no person. Wait n minutes from PR open, then read the rows. Rows: from here it is a repo with CI. Still none: stop and report, since the repo said checks would come.
- **CI** — anything else. Repeat the checks read every 30 seconds in a background loop that exits when at least one row exists, every check-run row reads `completed` and no status row reads `pending`, or after 30 minutes (the pending stop). Green is read from the rows, not an exit code, and read once more just before merging, against the PR's current head. No rows yet, or every check skipped, means nothing has run: wait and re-read; still so 5 minutes after PR open, or after the mark-ready call for a PR that was a draft, stop and report.

## GitHub calls

Every GitHub step uses `gh api` REST, so a run takes the same calls locally and in a cloud session, where GraphQL (`gh pr create`, `view`, `merge`, `checks`, `gh repo view`) is refused and so is deleting a branch. Marking a draft ready has no REST form of its own: see Mark ready. `<R>` is `repos/<owner>/<repo>`.

- **Create:** `gh api <R>/pulls -f base=<default> -f head=<branch> -f title=<title> -F body=@<body file> -q .number`; a draft adds `-F draft=true`.
- **Mark ready:** `gh pr ready <PR> -R <owner>/<repo>` (GraphQL). Where it fails for any reason: `gh api -X POST <R>/pulls/<PR>/ccr/ready_for_review`, a route only a cloud session's GitHub proxy serves, in place of the GraphQL that proxy refuses (locally it is a 404). It prints `{"draft":false}`, and GitHub's timeline records a real `ready_for_review` event (measured 2026-12-09). Then the PR read decides: `draft: false` is done. Still `draft: true`: run both once more, then stop and ask the owner to mark it ready, and carry on once the PR read shows `draft: false`. The PR read itself failing (auth, network): stop and report that, not a draft.
- **PR read:** `gh api <R>/pulls/<PR> -q '{state, merged, draft, mergeable_state, head: .head.sha, body}'`.
- **Body update:** `gh api -X PATCH <R>/pulls/<PR> -F body=@<body file>`.
- **Reviews read:** `gh api --paginate <R>/pulls/<PR>/reviews -q '.[] | "\(.user.login) \(.state) \(.commit_id) \(.submitted_at)"'`; a person's latest review is their row with the latest `submitted_at`, skipping `COMMENTED` rows, which leave an approval standing.
- **Comments read:** review text `gh api --paginate <R>/pulls/<PR>/reviews -q '.[] | "\(.user.login) \(.state) \(.body)"'`, inline `gh api --paginate <R>/pulls/<PR>/comments -q '.[] | "\(.id) \(.user.login) \(.path):\(.line) \(.body)"'`, conversation `gh api --paginate <R>/issues/<PR>/comments -q '.[] | "\(.user.login) \(.body)"'`. Answer an inline one with `gh api -X POST <R>/pulls/<PR>/comments/<id>/replies -F body=@<file>`, any other with `gh api -X POST <R>/issues/<PR>/comments -F body=@<file>`.
- **Changed files:** `gh api --paginate <R>/pulls/<PR>/files -q '.[].filename'`.
- **Checks read**, for the PR's head sha: `gh api --paginate <R>/commits/<sha>/check-runs -q '.check_runs[] | "\(.name) \(.status) \(.conclusion)"'` and `gh api --paginate <R>/commits/<sha>/status -q '.statuses[] | "\(.context) \(.state)"'`. Done and green: every check-run is `completed` with `success`, `skipped` or `neutral`, and every status is `success`. Every row skipped means nothing ran (Reading CI). The combined status reads `pending` when there are no statuses at all: read the rows, never that field.
- **Issues,** in the owner's own repos (Issue status, below). Measured 2026-12-24 UTC on personal repos, public and private, from a local session; unmeasured from a cloud one. Statuses are a public preview.
  - Create: `gh api <R>/issues -f title=<title> -F body=@<file> -f type=<Bug|Feature|Task> -f status=<status> -q '"\(.number) \(.type.name) \(.status.name)"'`. The statuses: `Draft`, `Backlog` (the default), `Todo`, `In progress`, `In review`, `Done`, `Not planned`, `Duplicate`.
  - Change: `gh api -X PATCH <R>/issues/<n> -f status='In progress'` (`-f type=` the same way). Setting `Done` closes the issue; closing it, by a merged PR too, sets `Done` or `Not planned`; reopening sets `Backlog`; assigning someone to a `Backlog` issue sets `Todo`.
  - Sub-issue: `gh api -X POST <R>/issues/<parent>/sub_issues -F sub_issue_id=<id>`. Blocked by: `gh api -X POST <R>/issues/<n>/dependencies/blocked_by -F issue_id=<blocker's id>`. Both take the REST id, not the number: `gh api <R>/issues/<n> -q .id`.
  - List: `gh api --paginate '<R>/issues?state=open&per_page=100' -q '.[] | select(.pull_request | not) | "\(.status.name) \(.type.name) #\(.number) \(.title)"'`. Pick the status from the rows: a `status=` in the URL is ignored with no error (`type=` works). `null` is an issue older than statuses and not touched since: count it as `Backlog`.
  - A `422` names the field it refused, and nothing was created or changed. A name spelled as above and still refused, or one that reads back `null` right after it was set: the repo doesn't have it. Go on without that field, say so once, and put no label in its place, except `prepare`'s `ready` (Prepare, step 5).
- **Merge methods:** `gh api <R> -q '{squash: .allow_squash_merge, merge: .allow_merge_commit, rebase: .allow_rebase_merge}'`. A token without admin rights reads `null` for all three: use squash, and a `405` from the merge call is a stop.
- **Merge:** `gh api -X PUT <R>/pulls/<PR>/merge -f merge_method=<method> -f sha=<head sha>`. The `sha` makes it refuse if the branch moved since the checks were read. Merge only when the PR read's `mergeable_state` is `clean` or `has_hooks`; `unknown`: read again, up to three times over a minute, then stop and report. Anything else (`blocked`, `behind`, `dirty`, `unstable`) is a merge the host refuses: stop, except `blocked` in an admin merge (`admin-merge.md`). This read is the guard: under classic branch protection that does not enforce admins (its default; rulesets unmeasured), REST merges an admin's PR past a missing required review, while `mergeable_state` reads `blocked` (measured 2026-12-04).

## Worktree

Worktrees live inside the repo at `.claude/worktrees/<name>`, so nothing is left beside it. This skill is the instruction to work in one.

```
EnterWorktree({ name: "<name>" })     # makes .claude/worktrees/<name> off origin/<default>, moves the session in
git checkout -b <branch>              # the tool's own branch is worktree-<name>
```

`EnterWorktree` not available (a headless run, a subagent): same place by hand —

```
git -C "$MAIN" fetch
git -C "$MAIN" worktree add --no-track "$MAIN/.claude/worktrees/<name>" -b <branch> origin/<default>
```

`--no-track` matters: without it the new branch tracks the default branch, and a bare `git push` aims there.

- A fresh worktree has no installed dependencies; install them before building.
- Keep the folder out of git: `git -C "$MAIN" check-ignore -q .claude/worktrees/x || echo '.claude/worktrees/' >> "$MAIN/.git/info/exclude"`.
- A test runner or bundler started in the main checkout can crawl a nested worktree. Where that bites, the repo file names a path outside the repo instead.

**Names.** In the owner's own repos: branch `type/short-name`, commits `type: short description`, with a conventional-commit type (`feat`, `fix`, `docs`, `chore`); a scope is fine, never required. What the repo's `CLAUDE.md`, its settings file or a user rule says wins. In anyone else's repo: that repo's own style, from its files, else from its recent commits and branches.

## Issue status

Only when the scope is a GitHub issue, and both its repo and the repo being changed are the owner's own (`<owner>` is `gh api user -q .login`), unless the repo's `CLAUDE.md` or a user rule says otherwise. Anywhere else a run changes no type or status: a tracker a repo file names keeps that file's rules. Set `In progress` at step 2 and `In review` once the PR is open; the merge closes the issue, which sets `Done`. An issue left open with part of its scope to do goes to `Todo` when that part is ready to start, `Draft` when it still has a question or was a prepared one (Prepare). A run that stops leaves the status as it is: its branch or PR is work in flight. A refused status never stops a run. The calls: Issues, in GitHub calls.

## Where are we?

Read `git log origin/<default>..HEAD` in the worktree, the PR read and checks read (GitHub calls above), and the repo's record. Read the mode, the fences, step 5's lines and any `Stopped at step` line from the PR body, as in step 8. Answer in the turn's wrap-up recap (lines in chat without one), naming the next step and whose it is; no hand-built table. In a run, also bring the native task list's statuses up to date (see Progress above). Neither ends the run, and outside a run neither creates a task list. This section is a report: it never starts or continues the flow.
