---
name: device-walk
description: Validates a change on a real Android phone or emulator, driven end to end by the agent over adb — every changed user path walked on the device, with the external systems (store, payments, server) read and changed by API so each step is checked on both sides. Plans the walk from the change's acceptance criteria, runs it, records evidence, resumes. Use for a build-to-merge "check for real" step on a mobile app, after a feature is built or merged and before calling it done, or when the owner says "walk it on the phone". Not a substitute for the test suites.
argument-hint: [plan|run|resume] <record folder, PR number, or feature name>
---

# Device walk

The agent drives everything: the phone, the backend, and any third party the feature talks to. A person only unlocks what the agent cannot (a device port, a password-manager session) and rules on anything that writes to production.

## 0. Load the rig

The rig is one file of this machine's facts for this repo. The repo's untracked `.claude/build-to-merge.local.md` names its path as `Rig: <path>`; read it from the main checkout (a worktree does not have it), or use the copy build-to-merge already read. Read it first, and the memories it links when their row matters. No rig, or the rig does not cover something: stop and ask. Never guess a device, a backend or a credential route. When a walk learns something, update the rig (§6).

**Which device.** The rig names it. Where the emulator runs outside `ttug-memcap`'s reach (Windows, under WSL), the machine has one, taken in turn without asking: run the `Emulator:` command from the local settings files (the repo's `.claude/build-to-merge.local.md`, then `~/.claude/build-to-merge.local.md`) with the rig's AVD, and keep the serial and PID it prints. The phone is only for the rows an emulator can't walk. A phone the rig marks `Test phone: yes` is taken the same way, without asking: the `Phone:` command from the same files, `take <rig's serial>`, then pass the serial it prints to every `adb -s` (over wireless it differs from the rig's); `check` and `release` take the rig's serial. Any other phone is taken on the owner's go. Taken, or no room: do the steps that need no device, wait in a background loop on the command's `check` form, and take it in the foreground; a take that loses the race starts the loop again, and 30 minutes from the first try still taken is a stop. `not ready: <why>` from the phone: ask the owner at once, giving that why. How: build-to-merge's `settings.md`, One-instance resources.

## 1. Plan — `plan`

1. **Scope from the change, not from memory.** Read the issue's or spec's acceptance criteria, the PR body and the diff. List every user path the change adds or alters, plus paths it depends on that no device has proven yet (search earlier walks and reviews; say what you searched).
2. **Drop what is already proven** on a device, citing where. Mark what this rig cannot drive and name the suite that covers it instead.
3. **Pick the backend per phase** from the rig. A shared backend has merged code only if something deploys it: never hand-push unmerged migrations or functions to it. Production is read-only unless the owner rules on a named step.
4. **Write `DEVICE-WALK.md` in the record folder** the rig names: a rig summary, a read-only preflight, one table per phase with a row per path — **path · agent does · expect on the phone · expect in the external system or server · AC** — then teardown and a "not walked, and why" list. A row that only looks at the screen is incomplete.
5. **Name test data** so it can be found and torn down (`DW <date> <n>`), and plan its teardown.

Before a phase that writes anywhere shared, check each write it plans against the rig's Backends and External systems rows. When every one is a write the rig allowed for a walk before this walk began (fixture data on staging, a test-mode payment, say), record the plan and go on. A walk never widens the writes its rig allows: adding one needs the owner's go, and until then that write waits. Production writes always wait for the owner's ruling (1.3). Any other write waits: show the owner the phases and the "not walked" list first.

## 2. Run — `run`

1. **Preflight** exactly as written; any failure stops the phase.
2. **Build and install** per the rig. Prove the install by the package's `lastUpdateTime` (`dumpsys package`), never by the installer's exit code.
3. **Per step:** act on the phone → `screencap` → read the external system and the server → record the row in `<record folder>/evidence/device/<date>/RESULTS.md`, never in the worktree (pass or fail · screenshot path · the readings). A screenshot is the truth when a `uiautomator dump` disagrees. A step whose result unfolds over time (submit → loading → navigation, a sync, a reported flash) gets a video, since screenshots miss a screen that lasts under 2 s; it is read as frame sheets with `ttug-sdlc:video-evidence`; the repo settings name where videos go.
4. **On a failure:** stop the phase, keep the state, report it with its evidence. Never re-run a step until it passes without saying so: a flaky pass is a finding.
5. **Teardown** as planned, the video on the phone included; list anything that could not be removed. Stop an emulator the walk took, a failed phase's too, with the rig's adb (`<adb> -s <serial> emu kill`), and check that its PID is gone: the machine has one, and a resume takes it again. Give back a test phone the walk took with the `Phone:` command's `release <rig's serial>`. A failed phase keeps it until its failure is reported with its evidence (2.4), then gives it back; a resume takes it again. Its claim ends with the session in any case.

## 3. Driving rules

- Tap at coordinates read off a fresh `uiautomator dump`; re-read after every keyboard or screen change. Press-and-hold is `input swipe x y x y 1500`.
- A walk script stops at its first failed step, and after each step checks for a frozen device: `timeout 10 <adb> -s <serial> shell dumpsys window`, where a timeout or a line with `Application Not Responding` is a failed step (`…: system` is the device itself). One script ran on for about 10 minutes against a frozen emulator.
- No blind BACK or ESC: either can close a custom tab or sheet.
- Type with `input text` (spaces as `%s`); never focus-type into a window that could take a keystroke as a command.
- Secrets travel in process memory only — piped from the password manager, never echoed, logged or written to a file the transcript can see.
- Personal data shown on screen stays out of published evidence.

## 4. Report

One table: phase · steps · pass · fail · not walked. Link `RESULTS.md` and the evidence folder. Each failure: the step, what was expected, what the screenshot and readings show.

## 5. Resume — `resume`

Read `RESULTS.md`, re-run the preflight, continue from the first step that failed or has no result.

## 6. Writing a rig

| Section | Answers |
| :-- | :-- |
| Device | Which phone or emulator, whether the phone is a test phone (`Test phone: yes`), how to connect (and what a person must read off the device), the adb binary |
| Build | How to build an installable app per backend (env, command, output path, package id), and which build types work on this machine |
| Accounts | Test accounts per backend and what each may do |
| Backends | How to read (and, where allowed, write) each backend; which writes need the owner |
| External systems | How to reach each third party (API, credential route, test mode); which writes a walk may make without the owner |
| Record + evidence | The record folder for `DEVICE-WALK.md` and `evidence/`, frame-sheet `tile` |
| Not drivable | Paths this rig cannot drive, and why |
| Traps | Known false greens and hazards, each with its check |
