---
id: T-083
title: Stray gate piers at side-road mouths, brown field gates, the gate at the Black Hut
lane: edge
sections: [all]
priority: 2
status: in-progress
depends: []
owner: piers-gates (Opus agent)
branch: piers-gates
needs_chris:
validated_by: Chris's drive
updated: 2026-12-18
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Random stone wall columns at side road entrances throughout course not connected to a wall", "Random brown roadside gates need reviewing", "Review gate on inside of left hand band at Black Hut". Find the rule that stands a pier or a gate at an opening and make it follow the films: a pier only at the end of a wall, a gate only where a film shows one and of the kind it shows.

## Start from

- `pipeline/scenery.py` openings (`OPENING_M`, field_gate, drive, junction_lane), gate piers and five-bar gates; `data/roadside_survey.csv` `opening` rows
- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each; the Black Hut is at about 49.5 km
- T-010 (junction mouths)

## Acceptance

- [ ] Count of piers not joined to a wall on a lap build: zero, or each one traced to a film frame
- [ ] Every gate traced to a film frame or removed; the Black Hut gate as the films show it
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-18: ready. Evidence from tools/walls_on_pad.py on 0.39.1 (18 Dec) - 70 Walls, 15 Hedges and 45 Buildings objects have vertices on side-road or junction tarmac (work/walls_on_pad/v0.39.1.txt), for example 27,507-27,515 (3,718 vertices of bld_wall), 563-737 hedge and concrete wall, 38,921-38,931 hedge 2.4 m, 13,440-13,462 bank, 59,842-59,853 stone wall. Start the stray piers and walls across mouths from that list.
- 2026-12-18: claimed by piers-gates (Opus agent)
