---
id: T-023
title: Logger 1.1.0 into the main branch
lane: platform
sections: [all]
priority: 2
status: merged
depends: []
owner:
branch:
needs_chris: Say yes to merging the logger branch, and confirm which version is on the phone
validated_by: a test recording
updated: 2026-12-20
---

## Objective

The phone logger's 1.1.0 fixes sit on an unmerged branch (pull request 13) and nowhere else in the source.

## Start from

- Branch `origin/claude/project-thread-rqf1li`, one commit of 14 Dec; plan step B1 lists what it should fix
- It also adds `pipeline/check_run.py`: compare with `tools/car_run_check.py` first

## Acceptance

- [ ] The branch is merged into `grip-and-events` by hand (never the pull request), and the app builds
- [ ] A test recording has heights with decimals and the Mark button
- [ ] Validated by: a test recording

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-20: merged. Not merged by the coordinator - the commit 6d09caf (the same patch as pull request 13) was pushed straight to origin/grip-and-events at 05.35 on 20 Dec by a cloud session. Kept and merged in (d61cd35); full suite passes. Chris to confirm it was his word (card in the handoff); the app build and a test recording are still owed
- 2026-12-20: merged. Chris, 20 Dec 06.00 (card) - keep it
