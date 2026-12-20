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
updated: 2026-12-19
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
- 2026-12-18: ready. 18 Dec, on Chris's card: removed 7 merged, clean worktrees with the tool (5 old agent ones, build-0.35.1, crossfall; private folders unchanged) and the 9 leftover test folders in .claude/worktrees (fs_*, ra_before, tf_out, tn_*: frames, logs, test OBJs, generated textures, renders; checked first, no links). 30 GB freed, 391 GB free. Still open: 4 agent worktrees with one changed tracked file each, old bulk in out/, the 9 old pull requests, the main branch.
- 2026-12-19: ready. 19 Dec card - Chris - remove the four old agent worktrees. Three removed with the tool (temporary test sections discarded); agent-a9357f9292412dd45 left because the tool's private-folder count tripped while three sessions wrote scratch frames in work/ (checked, nothing lost - docs/windows-findings.md '19 Dec, 09:20'). Remove it when no session is writing. Still open - old bulk in out/ (renders 9.1 GB, SnaefellMountain 8.1 GB, film_check 3.1 GB, mtn_mile_tex 3.0 GB, staged 2.5 GB), the 9 old pull requests, main
- 2026-12-19: ready. 19 Dec 17:35, Chris's cards - eight stale pull requests closed (#1-#7, #13), #8 kept; main stays until 1.0; out/renders, out/staged, out/mtn_mile_tex deleted (14.6 GB; 365 GB free). Left - merged worktrees to remove when no session writes to work/, merged branches, other old render folders in out/ (not asked)
