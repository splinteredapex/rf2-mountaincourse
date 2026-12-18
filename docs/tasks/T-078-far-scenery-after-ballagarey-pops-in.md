---
id: T-078
title: Far scenery after Ballagarey pops in late; far buildings float on the sea from Kate's Cottage
lane: far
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

Chris, drive of 0.39.1 (18 Dec): "Distant scenery after ballgareu builds too late, then pops in" and "Buildings look like they're floating on water in distant view from Kate's cottage". (He also said the sea colour and horizon look brilliant on the drive into Kirk Michael: keep that.) First: what pops after Ballagarey (about 6-8 km): far-land tiles, far hedges, woods' canopy shells or buildings with a short range. Second: from Kate's Cottage (about 54.5 km) Douglas's buildings stand with no land under them: the far land or the fill is missing or below the sea there.

## Start from

- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each
- `docs/far-view.md`; `pipeline/horizon.py`, `farland.py`; T-052 (far marks), T-059 (fill), T-064
- The 3,000 m rule for ground pieces; buildings and far marks have their own ranges in the `.scn`

## Acceptance

- [ ] After Ballagarey: what popped, at what distance, and the range that now hides it
- [ ] From Kate's Cottage: land under every building in view, in a render made as the game draws
- [ ] Worst-view objects and triangles stated
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
