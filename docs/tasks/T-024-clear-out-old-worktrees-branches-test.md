---
id: T-024
title: Clear out old worktrees, branches and test output
lane: coordination
sections: [all]
priority: 2
status: ready
depends: []
owner:
branch:
needs_chris: Answer the housekeeping card when it comes
validated_by: file counts before and after
updated: 2026-12-17
---

## Objective

49 GB of worktrees, 193 merged branches, 9 open pull requests from before 15 Dec, loose logs and test folders. `main` holds only the first commit, and it is what visitors to the public repo see.

## Start from

- `python tools/worktree.py list`, then `remove`; CLAUDE.md "Housekeeping" says what needs a card
- Ask on a card: leftover folders in `.claude/worktrees`, four worktrees with changed files, old bulk in `out/`, closing the old pull requests, bringing `main` up to date
- `data/road_profile.png`, `sv0.34.1.log` and `.claude/worktrees/*.log` are untracked leftovers

## Acceptance

- [ ] Only live worktrees are left; the file counts of the private folders are unchanged
- [ ] What was freed is in the handoff
- [ ] Validated by: file counts before and after

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
