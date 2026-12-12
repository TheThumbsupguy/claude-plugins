---
name: audit-setup
description: Audits where the owner's Claude setup keeps things, across all their repos at once — CLAUDE.md files, `~/.claude` rules, skills and auto-memory, private notes, build-to-merge settings, leftover logs and worktrees — for duplicates, text a later change left behind, and the one repo that breaks the pattern the others follow. Reports first, fixes on the owner's word, and says "clean" when nothing matters. Use when the owner says "audit our setup", "audit our rules and memories", "deduplicate" or "streamline" their Claude files, and after a plugin or workflow change that several repos follow. For the wording of one repo's instruction files, the native `/doctor prompt-audit` is enough.
effort: max
---

# Audit the setup

The native `/doctor prompt-audit` reads instruction files (CLAUDE.md, rules, skills, output styles) for outdated, conflicting or dead text. This skill covers what it doesn't: the same fact kept in two stores, a store that holds the wrong kind of fact, settings compared across repos, and what is left on the machine. Don't redo the native audit; name it when the trouble is one file's wording.

Read-only until the owner answers the report.

## 1. Reach

Name every store this session can read, and every one it can't: an audit that skipped a store must say so.

- **Repos:** every git checkout beside this one (the folder that holds the owner's repos; the sweep skips linked worktrees), or the repos this session was given. `gh api user -q .login` is the owner's login; where that read fails, take it from the owner's own repos' `origin`.
- **Machine files:** `~/.claude` on the owner's machine. In a cloud session (`CLAUDE_CODE_REMOTE` is `true`) that folder is the VM's, not the owner's: if a checkout holds a backup of it (`rules/`, `skills/`, `projects/*/memory/`), pass that as `--home`; otherwise report the machine files as not reached.
- **A repo the owner has but this session doesn't**, such as a notes repo a CLAUDE.md names: list it as not reached. Whether a cloud session can clone a repo outside its environment is unmeasured.

## 2. Sweep

```
python3 ${CLAUDE_SKILL_DIR}/scripts/sweep.py --owner <login> [--home <dir>] <repo dir>...
```

It prints facts only. Lines numbered `L1`, `L2`, … are leads: settings keys out of step, notes whose name or index is off, references that don't resolve, auto-mode lists that replace the built-in rules, plugin descriptions kept twice, heavy commands that skip `ttug-memcap`, scripts naming a memory that is gone, permission rules for an MCP server that is gone, GitHub commands a cloud session refuses, sentences kept in two files, leftover logs, scripts nothing mentions. The rest is context: each repo's state, and every commit of the last 14 days (`--days` widens it). A lead is not a finding: a history note may name a deleted path on purpose, and a file may quote a refused command to warn about it.

In a team repo it reads only the owner's untracked files. Never propose changes to a team's tracked files from here.

## 3. Judge

One read of this much text finds a sample, not everything. Measured 2026-12-11 on one setup, two fresh runs each: without this step, 6 and 7 findings at `high` effort, 3 of them shared, and 14 and 13 at `max`, 9 shared; with this step, at `high`, 11 and 8, 8 shared. Effort finds what takes reading; the leads and their verdicts make what a script can list dependable. The skill uses both, hence its `effort: max`. So account for the work instead of listing what stood out. Keep a verdict file in the scratchpad, one line each, and don't report until every line is filled:

- **Every lead,** by its number: `finding`, or `fine` and why in a few words. Leads with the same answer share a line.
- **Every recent commit that replaced something** (a key, a command, a step, a section, a folder): the old way's words, and what searching every store for them found.
- **Every build-to-merge file, rule, memory and machine skill,** by name: read whole, and checked against the list below.

What a script can't see:

- **Left behind by a change.** The most common kind: text that still tells a session to do it the old way, in the old words or others.
- **The odd one out.** Where most repos do a thing one way, the one that doesn't: a key the others set (the list and its defaults: ttug-sdlc's build-to-merge `settings.md`), a missing section, another folder name. A key that only repeats the default is one too.
- **A setting where its reader won't look.** A file that holds a fact as prose, in a bullet or under a heading, while the key for it is unset leaves the skill that reads the key on its default, and nothing errors.
- **Described but gone.** A file that says what another file holds: open that file and check it still does.
- **Two copies.** The same rule or fact in two stores, even in other words. Keep the one at its source and delete the other, or cut it to a pointer. Updating both leaves two to drift.
- **Wrong store.** Where each kind of fact goes is the Brief style's auto-memory and copy rules; don't restate them in the report.

**Prove each finding** before reporting it: open both sides and quote the lines. A finding says what would go wrong if it stayed. Drop anything that fails one of these:

- It would mislead a session, break a run, or let two copies drift apart.
- It is still true right now, on the default branch.
- The fix makes something smaller or more alike, not only different.

A deliberate exception with its reason written beside it is not an outlier.

## 4. Report

Nothing left after that: say "Clean", name the stores read and not reached, and stop. Don't fill a report with polish; a run that finds nothing is the goal.

Otherwise, one line with the counts (leads, findings, fine), then one table, the worst first: the outlier with its file, the pattern, the fix, and where the fix lands (a PR, a direct commit, this machine). Then one line for the stores not reached. Ask once which fixes to apply.

**A thorough audit,** when the owner asks for one: have a fresh subagent run this skill, told nothing of your findings, and merge the two reports, proving each finding only one of them has. A second look in the same context mostly repeats the first. Little overlap means another run will find more. Much overlap does not mean nothing is left: two runs share blind spots (the two runs above that shared all 8 of the shorter list both missed findings other runs had made).

## 5. Fix

On the owner's word, each by its repo's own flow:

- **A repo:** a PR through `ttug-sdlc:build-to-merge`, or straight to the default branch where its CLAUDE.md says so.
- **`~/.claude` on the owner's machine:** edit in place and commit only your files where it is backed up by git. A script that other sessions run gets tested after the edit.
- **`~/.claude` from a cloud session:** never push to its backup repo: the live folder is the source, and a push from elsewhere can make its next backup fail. File the fix as an issue where the owner's open work goes.
- **Deleting** a log, a memory or a script: only one the report named. Check first that no live session is using it.

Then run the sweep again and confirm that each lead you fixed is gone.

**Make the next run find it for sure.** A finding that came from reading, and that a script could have caught, is a gap in `sweep.py`: offer that check as a PR to the plugin's repo.
