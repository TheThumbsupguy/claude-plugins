# claude-plugins

TheThumbsupguy's Claude Code plugin marketplace (`thethumbsupguy`): `plugins/ttug-sdlc` and `plugins/ttug-base`, listed in `.claude-plugin/marketplace.json`. What each plugin does and how to install and update it: [README.md](README.md).

## Project memory

Durable facts about this repo go in this file or `docs/`, by PR. Machine-local config goes in the gitignored `CLAUDE.local.md` and `.claude/settings.local.json`.

## Public repo

Treat everything committed here as world-readable: cloud sessions install from this repo. Never commit people's names other than the owner's handle, Slack or Linear IDs, or details of other, private repos. History before 2026-11-20 was dropped when the repo went public, so older PR numbers do not resolve here.

## Rules

In review, these breaks are real bugs: anything the Public repo section forbids, a `version` in a `plugin.json`, a new plugin name without `ttug-`, a plugin with a top-level `bin/`. Other breaks of this file are nits.

- **Versioning is the commit SHA.** Never add `version` to a `plugin.json`: each push to `main` is the new version. With a `version` set, users get an update only when it is bumped. So `claude plugin validate .` warns "No version specified" for each plugin: expected, and it still passes.
- **No top-level `bin/` in a plugin.** claude.ai refuses a plugin that has one, and cloud sessions get plugins from claude.ai: when #41 added `bin/`, claude.ai stopped publishing ttug-sdlc and the cloud kept the version before it (found 2026-12-11, #38). Executables go in `scripts/`, and the plugin's SessionStart hook puts that on the Bash PATH (`CLAUDE_ENV_FILE`).
- **Plugin names keep the `ttug-` prefix.** The plugin name is the slash prefix, so a generic name (the first `sdlc`) shares a namespace with any other marketplace's plugin of that name, silently: the listing shows the name, not its origin.
- **Review rules go here.** build-to-merge step 6 runs `/code-review high`, which applies this file's rules; say which breaks are real bugs. If they outgrow this file, break them out natively, as a nested `CLAUDE.md` beside the code or an `@`-imported file, not a custom file. Both were measured to reach the review; a nested file for a change outside its folder is untested.
- **Dogfood a skill that judges** (a reviewer, a classifier) before shipping it: green checks prove the config is well-formed, never that the judgment works. On a throwaway branch off the feature branch, plant an honest defect of the class it targets (one the code could really have), run it, and confirm it flags the defect with file:line. Dry-run any side effects (filing issues, posting). Delete the branch before opening the PR. Skip it for mechanical changes, where reading the diff is the check.

## Decisions

- **Native over custom.** Where Claude Code has a native mechanism, use it and retire the custom one: review is `/code-review` (the `diff-review` skill and its agent are gone, and so is a `.claude/review-contracts.md` file); step 7 opens the PR itself (the `open-pr` skill is gone); `validate-before-merge` folded into step 5.
- **Verify is the consuming repo's command** (the `Verify:` key in [`settings.md`](plugins/ttug-sdlc/skills/build-to-merge/settings.md)), not an agent or a gate script. No unattended-run scaffolding (leases, in-flight hooks).
- **Local and cloud are one setup.** The owner starts sessions locally or in the cloud for any task, and both follow the same conventions and do the same work end to end. So what should hold in both lives where both load it: a working rule in ttug-base's Brief, a recipe used now and then in a ttug plugin skill, a repo's facts in that repo's `CLAUDE.md`. `~/.claude/rules` and auto-memory hold machine facts and nothing else (Brief's auto-memory rule).
- **One path for local and cloud.** build-to-merge runs the same in both, with no cloud section: GitHub through `gh api` REST, because cloud sessions refuse GraphQL and deleting branches (measured 2026-12-04), and branches removed by the repo's delete-on-merge setting. The Cloud session rules removed in #7 stay gone: they were custom machinery. A run never moves between the two: it goes to the merge where it started, or stops before building and says where to start it. The handoffs (to the cloud on `no room`; back by session card or teleport, #72) were removed 2026-12-18 on the owner's word: clunky. In their place, a repo's `Local only:` line tells the owner where to start a job (SKILL.md, Where can it run). Marking a draft ready has no GitHub REST form: the cloud's GitHub proxy serves `ccr/ready_for_review` in place of GraphQL's `gh pr ready` (GitHub calls, Mark ready; measured 2026-12-09).
- **The browser is ttug-sdlc's own MCP server** (`browser`, in `.mcp.json` beside the plugin's `scripts/`), not a per-repo `.mcp.json` or a user-scope server: headless Chrome by default (Chromium from the npm registry on an x64 Linux machine with no Chrome), and a machine launcher at `~/.claude/bin/ttug-browser-mcp` takes over where one exists, so browser checks run the same in local and cloud sessions with no per-repo or per-machine rule (#38).
- **Heavy-job admission is `ttug-memcap`** (ttug-sdlc's `scripts/`, on the Bash PATH through the plugin's SessionStart hook): systemd's per-job `MemoryMax` does the capping natively; the script adds only what systemd has no form of, a locked check-and-start against the machine's free memory, so sessions never ask each other for a go (#36). It keeps its own peaks and needs no settings, notes or per-machine setup, and runs the command directly where admission isn't possible, so one rule holds in local and cloud sessions (#42). It wraps any heavy command, not just verify, and holds no lease: a reservation lasts exactly as long as the job's own scope.
- **Testbed:** [TheThumbsupguy/ttug-plugin-testbed](https://github.com/TheThumbsupguy/ttug-plugin-testbed) (public) takes throwaway PRs for tests that need a real repo: cloud runs, GitHub routes, branch protection. Read its protection (`gh api repos/TheThumbsupguy/ttug-plugin-testbed/branches/main/protection`) and its `.claude/build-to-merge.md` before a test: both change per test.
