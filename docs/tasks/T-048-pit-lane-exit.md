---
id: T-048
title: Pit lane exit
lane: road
sections: [1A]
priority: 2
status: ready
depends: []
owner:
branch:
needs_chris: 'Say what looks wrong at the pit exit, if you can: its shape, surface, markings or the wall'
validated_by: Chris's drive
updated: 2026-12-17
---

## Objective

Chris, 17 Dec: "Pit lane exit doesn't look correct."

## Start from

- SEEN: `c004_010.jpg` (60,798 m) and `c036_006.jpg` (18 m): a dark strip along a stone wall
- `sections.lap.pit.exit_lane` in `config/course.yaml` narrowed it on 15 Dec from the 2023 film (11.3-15.1 s)

## Acceptance

- [ ] The exit lane's line, surface, markings and wall beside two films
- [ ] AI and pit exit still work (`windows/race_test.py`)
- [ ] Validated by: Chris's drive

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
