---
id: T-081
title: 'Signpost Corner: the give-way triangle and lines overlap and come too late; the Johnny Watterson''s Lane junction'
lane: road
sections: [4D]
priority: 2
status: checked
depends: []
owner:
branch: cronk-ny-mona
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Review giveaway triangle and line markings at signpost roundabout; lots of overlap at the moment, give way line is too late" and "Review junction at the top of Johnny Watterson with TT course, just before signpost corner". Road paint: the reason for each change goes in `docs/windows-findings.md`.

## Start from

- `data/junction_layouts.yaml` "Signpost Corner" (T-036) and T-061 (kerbs there, branch `kerbs-bw`); the paint survey's rows at 58,850-58,920 m may draw the same markings twice
- Johnny Watterson's Lane meets the course at Cronk-ny-Mona (about 58,400 m): 2023 onboard and 2022 car film
- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each

## Acceptance

- [ ] Signpost: each marking drawn once, the give-way line and triangle where the 2022 car film has them
- [ ] Johnny Watterson's Lane: its mouth, markings and edges as the films show
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-18: ready. Signpost part done (not in a lap build): one row of give-way blocks 2.7 m before the disc, no triangle, splitter hatches before and after, oncoming give-way line (ESTIMATED); switch markings.signpost_040; reason in docs/windows-findings.md 18 Dec night; tests/test_t081_signpost_paint.py. Check on the 0.40.0 lap in plan (a section build shows the survey paint 5.8 m early here). Johnny Watterson's Lane (Cronk-ny-Mona, where Chris stopped at lap 58,428) still to do: 2022 car film 3,154-3,160 s shows a bus shelter in the fork, hedges with houses set back and two big hatched islands; the game has a two-storey house on the corner and a lone pier
- 2026-12-18: claimed by cronk-ny-mona (Opus agent)
- 2026-12-18: merged. merged 9be4560 (cronk-ny-mona 47e5fe3, not in a lap build). Layout Cronk-ny-Mona (switch scenery.cronk_ny_mona_layout - widened mouth, 9 m corners, kerbs, footways, give-way line, refuge with keep-left bollard, lamp; right side grass/wall/hedge, the late 2023 mouth and the misplaced shelter dropped, bungalows). Course paint from the 2022 car film (switch markings.cronk_ny_mona_040) because the 2023 rows run about 50 m late here. Reason in docs/windows-findings.md 19 Dec. Section check - per-view max 293 to 298 objects, 330k to 321k triangles; pad_on_road 0. Plan docs/junctions/cronk-ny-mona.md. Open - shelter form, give-way sign, left side, 2023 re-anchor over 58,250-58,520
- 2026-12-19: checked. 0.40.0 - Signpost plan and render show one give-way row before the disc, no triangle; Cronk-ny-Mona render shows the kerbed mouth, refuge and turn lane
