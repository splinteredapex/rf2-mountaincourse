---
id: T-078
title: Far scenery after Ballagarey pops in late; far buildings float on the sea from Kate's Cottage
lane: far
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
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
- 2026-12-18: worked (element session, branch far-views). (1) After Ballagarey: MEASURED on the 0.39.1 .scn, the far hedge lines (FarHedges, drawn to 800 m + radius) switch in 800-935 m ahead up the hill sides from 6,108 m on (19 to 9.4 km, 181 on the lap); not caught in a still pair. performance.draw_m.FarHedges 800 -> 2,000 with draw_jitter 0.15 (800 restores 0.39.1); +14.5k triangles / +15 objects at most (2.0-2.2 km). (2) Kate's Cottage: SEEN in c037_025 (54,639 m) and reproduced in a render as the game draws: Onchan's far houses stand on Terrain_059* (centres 3.1-3.3 km, not drawn); the T-059 fill under them is 30-40 m low, below the line of sight, so the sea beyond shows under them. far_view.ground_reach (on): Terrain pieces within reach of 50.0-56.2 km drawn to 3,000 m + min(0.5 r, 400) (95 pieces); rendered with the new ranges: land under every house. +25k triangles / +7 objects at most (2.5 km). Needs the GMT export. docs/far-view.md "T-078"; sheets work/far_views_t078/ (private).
- 2026-12-18: merged. Merged db08423 (branch far-views). (1) Far hedge lines drawn to 2,000 m with scatter (were 800 m - 181 switch-ins 800-935 m ahead between 1 and 40 km). (2) far_view.ground_reach on - the ground under Onchan's far houses is drawn from the 50.0-56.2 km views (95 Terrain pieces to 3,000 m + up to 400 m); houses on sea in a render as the game draws went 261 px to 0 at 54,639 m. Needs the GMT export. Cost ESTIMATED +25k triangles and +7 objects at 2.0-2.5 km, already the slowest stretch - check on the fps run. 631 tests pass
- 2026-12-19: checked. 0.40.0 - FarHedges to 2 km, ground_reach 95 Terrain pieces drawn to 3.0-3.4 km (takes effect with the export); worst view 1,033,079 triangles
