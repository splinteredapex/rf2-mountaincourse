---
id: T-076
title: Shrubs pop in around the course; no shrubs over the Mountain
lane: edge
sections: [all]
priority: 1
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive
updated: 2026-12-18
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Shrubs popping in too much around course" and "Remove shrubs over the mountains they're popping in too much and not adding much value". Two parts: (1) over the Mountain the moor shrubs go (his decision, `docs/decisions.md`): switch them off, keep the ground's colour; (2) on the rest of the lap find why shrubs appear late (their draw distance in the `.scn`, how the objects are chunked) and make them appear beyond notice, or thin them where that costs too much.

## Start from

- `config/course.yaml` `scenery.moor_cover` and its `v2`; T-039 (which lengthened the moor plants' draw distance to 400-460 m: not enough); `pipeline/rf2_files.py` LOD ranges
- The moor plants are in `scenery.py`: agree with any far session
- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each

## Acceptance

- [ ] No shrub or clump over the Mountain (above the moor line); the moor reads as before by colour
- [ ] Lap-wide: the nearest shrub switch-in ahead of the car, measured from the `.scn`, with the figure before and after
- [ ] Objects and triangles in the worst view not above 0.39.1's
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-18: ready. Part 1 on grip-and-events (coordinator, 18 Dec): scenery.moor_cover.v2.no_mountain_shrubs true = no plant clumps above the moor line (bands, cut-slope growth, mapped scrub drawn as moor plants, burn rushes); fringe, ground colour and the film-placed patches (Gooseneck, Brandish) stay. In 0.39.1 that was about 100 MoorCover + 40 MoorMid + 20 MoorTall objects and 35,000 faces a km from 42 to 55 km. Not yet in a lap build. Part 2 (lap-wide shrub pop-in) still to do.
