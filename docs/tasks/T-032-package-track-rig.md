---
id: T-032
title: Package the track for a rig
lane: platform
sections: [all]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris: 'MAS2 has no command line: about 15 minutes with the session at the PC'
validated_by: clean load from the package
updated: 2026-12-17
---

## Objective

No `.rfcmp` package has been made, and an install through ModMgr has not been tried. Both are needed before 1.0.0.

## Start from

- `docs/windows-findings.md` "Not done yet"; `docs/release.md`; `tools/release_check.py`

## Acceptance

- [ ] A package made and installed on this PC through ModMgr, and the lap loads in the normal game
- [ ] `release_check.py` passes: nothing private inside
- [ ] Validated by: clean load from the package

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
