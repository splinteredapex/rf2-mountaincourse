---
id: T-006
title: Road width for the whole lap
lane: road
sections: [all]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris: Tape or laser widths at 5 to 8 safe places (plan step B3); the work can start without them
validated_by: tape widths at 5 to 8 places, then Chris's drive
updated: 2026-12-17
---

## Objective

Replace class widths with a width per station read from the films, lap-wide. Width is ESTIMATED nearly everywhere, and every wall, hedge and kerb is placed from the road's edge, so this comes before more trackside work.

## Start from

- Plan step A4 and "Width table" in part D of `docs/real-world-data-plan.md`
- Eight places known 0.6-1.4 m out: `docs/reviews/road-shape-v16s.md` 3. The Mountain's 6.6 m is settled there
- 2022 road-car film (slow, level, aligned to 10 m): scale each frame by the painted lines. `docs/film-2022-car.md`
- `data/road_width.csv` (27 roof-camera rows, all before 16.1 km), `road.width_sections`, `pipeline/build_track.py` `road_width`

## Acceptance

- [ ] A width with source and error for each 100 m, or marked as a rule
- [ ] Two films agree within their error where both can be read; misfits listed
- [ ] Paint keeps to the edge and centre; film check edges no worse than the build before
- [ ] Reason in `docs/windows-findings.md`; a switch restores the old widths
- [ ] Validated by: tape widths at 5 to 8 places, then Chris's drive

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: lowered to priority 3. Chris, 17 Dec: "the track felt very good after our recent modelling work", nothing immediate to do on the road itself
