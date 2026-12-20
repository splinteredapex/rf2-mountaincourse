---
id: T-102
title: Corner planting drawn as a faceted lump - Cronk-ny-Mona's lawn shrub and Governor's island
lane: objects
sections: [4D]
priority: 1
status: checked
depends: []
owner:
branch: corner-planting
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-19
---

## Objective

Review of 0.40.4 (finding 3): two shapes that would embarrass the track. SEEN in lap renders: a faceted "gem" shrub on
open lawn at 58,335 L (Cronk-ny-Mona), and one dark faceted mass filling Governor's island at 59,840. The 2023 onboard
(1,238.8 s) shows a bed of pink-flowered shrubs and a lit keep-left bollard at Governor's; the 2022 car film (3,153.2 s)
shows lawn and a hedge at Cronk-ny-Mona. Find what draws these lumps, draw the films' planting instead, and audit the lap
for the same primitive.

## Start from

`docs/reviews/review-v0.40.4.md` sections 2 and 7 (renders in `work/review_v0.40.4/`); `docs/landmarks/signpost-to-governors.md`
(T-066's island); `pipeline/landmarks.py`, `pipeline/dressing.py`; the garden-shrub rule in `docs/hedges.md`.

## Acceptance

- Renders 58,330 and 59,825 beside 2022 3,153.2 s and 2023 1,238.8 s
- A count of that primitive lap-wide, before and after
- Leaf cost at 59,700 not up
- Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.4 (plan item 5)
- 2026-12-19: claimed by corner-planting (Opus agent)
- 2026-12-19: released: merged (corner-planting f39144a, eae04ba, tests running; for lap 0.40.11) - switch scenery.corner_planting_t102 (false = lap 0.40.10). Governor's nose - the lump was the lone end of the survey's right hedge bank at 59,835 R, cleared by map point (landmark type corner_nose); the 'blue board on end' was RaceDay_240_race_pad, film_padding's pole sleeve for the 2023 row 'blue sheeted pad at wall end beside white pillar' standing alone on the lawn - replaced by a 2.0 x 0.8 x 1.2 m blue padded block 4.2 m past the pillar (the film has it against the pillar; road.islands clears race-day objects within 2.5 m). The pink shrub bed of the review is the Nook island opposite, already drawn. Cronk-ny-Mona - five clipped conifers 2.5-3.4 m behind the wall at 58,341-58,361 L (SEEN 2023 1,196.9 s, car 3,153.2 s; count and sizes ESTIMATED). Lap audit - 2,895 garden-shrub domes (six sides, pointed, flat-lit) all drawn now as an eight-sided rounded smooth-lit shrub (40 triangles for 18, opaque; about +64,000 triangles lap-wide, worst forward view +7,900 at 38,340); one guarded line in pipeline/hedges_r2.py (edge lane) hands the drawing over. ONLY THE LAP CAN PROVE the hedge clear and the pad at Governor's. Lap must show - no lump or blue upright at 59,825-59,860, the block beyond the pillar, conifers at 58,330-58,365 L, round shrubs at Bray Hill and Kirk Michael, leaf cost at 59,700 not over 17.51. LEFT - the block has no print and the white wall stub is missing; the wall gap at 58,320-58,340 L (edge); shrubs are still low-poly up close
- 2026-12-19: merged. Merged as eae04ba - 907 passed, 4 skipped - lap 0.40.11 must show the Governor's nose clear, the padded block beyond the pillar, the conifers at 58,330-58,365 L and leaf cost at 59,700 no higher than 17.51
- 2026-12-19: checked. Lap 0.40.11 - Governor's island clear of the lump and the blue upright, blue block beyond the pillar (renders 59,815, 59,840), conifers at 58,325, leaf cost at 59,700 17.38. Left - two large shrubs on Governor's left island still cut like gems; the pillar drawn square
