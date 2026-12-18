---
id: T-070
title: Walls the model builds lower than the films (46 cells)
lane: edge
sections: [all]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: the height check on a lap build, and the frames
updated: 2026-12-18
---

## Objective

With the wall measure fixed (T-004), the height check on 0.39.1 still reads 46 wall and parapet cells below what the films show. These are no longer a fault of the measure, so each is the model built low, a survey row that is wrong, or a second artefact. Sort them and fix what is real. MEASURED on the 0.39.1 lap (mesh heights); the film side is the survey's class or note.

- Start line, left: 110-190 m (a stone wall of about 1 m, built 0.3-0.6 m and 4-7 m back)
- Braddan Bridge parapet, right: 2,690-2,740 m (about 0.8 m, built 0.32-0.45 m)
- The long white painted wall at 9,990-10,040 L (class high, built 1.2 m)
- Walls with a hedge or fence on top that read 0.5-0.7 m: 10,750 L, 13,990-14,010 R, 22,980 L, 39,190 R, 8,900 R
- Culvert wall 43,040-43,060 L (one cell reads below zero: a second artefact, look at it first)
- The rest, one or two cells each: 1,130 L, 1,490 R, 1,760 R, 2,390 L, 4,170 R, 4,500 L, 9,420 R, 13,180 R, 13,380 R, 15,450 R, 23,770 R, 28,210 R, 30,730 R, 32,880 R, 37,080 R, 37,810 L, 38,550-38,580 R, 54,580 R, 58,330 L, 58,410 L

## Start from

- `python tools/film_check.py --heights-only` on the newest lap build; `heights.csv` rows with verdict `below`
- `film_check.CELL_TAP` gives a cell's vertices as measured (how T-004 found its cause)
- `docs/stone-walls.md`; the films at each place

## Acceptance

- [ ] Each group above: the frame, and whether the model, the survey row or the measure was wrong
- [ ] The real ones built to the film's height; walls reading below under 10 on a lap build
- [ ] Validated by: the height check on a lap build, and the frames

## Log

- 2026-12-18: opened by the coordinator from T-004
