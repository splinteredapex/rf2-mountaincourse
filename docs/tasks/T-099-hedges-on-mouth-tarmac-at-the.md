---
id: T-099
title: Hedges on mouth tarmac at the course's edge - 15 places the mouth-cut rule leaves alone
lane: edge
sections: [1A,1B,2A,2C,3B,4C,4D]
priority: 3
status: checked
depends: []
owner:
branch: bray-hill-mouths
needs_chris:
validated_by: measurement
updated: 2026-12-19
---

## Objective

Found by the T-098 session (19 Dec) on the 0.40.1 lap: hedges standing on a side road's or drive's `road_mouth` tarmac
1.5-3.5 m past the course's edge, where `scenery.hedges_r4.mouth_cut` (which acts over 4 m back) leaves the mouth rows
and `junction_fixes` to decide: 563-737 R, 1,661 L, 4,921 R, 7,940 L (3.7 m up), 12,235-12,243 R, 12,940 L, 13,435 L,
14,298-14,306 L, 24,755, 25,303 R, 29,098 L, 38,921-38,931 R, 41,001 L, 56,392 L, 59,985-59,999 L (`junction_fixes`
keeps the film's ivy hedge to 60,000 but the Glencrutchery Road piece runs under it). At each, against the film: either
the bellmouth's flare is too wide or the hedge's end is too late. Also: a section that ends on a main road lays that
road back along the course as a "side road", so `walls_on_pad.py` on a section lists hedges the lap does not have; fix
it in the section builder or have the check ignore a section's last 300 m.

## Start from

`docs/hedges.md` "Round 4: hedge ends at mouths, T-098"; `tools/walls_on_pad.py build/lap --kinds Hedges` on the newest
lap; `config/course.yaml` `scenery.junction_fixes`; `data/roadside_survey.csv`.

## Acceptance

- `tools/walls_on_pad.py --kinds Hedges` on a lap: none of the places above, no new one
- A sheet for each place changed: film frame beside render
- Validated by: measurement

## Log

- 2026-12-19: opened by the coordinator from the T-098 hand-back
- 2026-12-19: claimed by hedge-mouths (Opus agent)
- 2026-12-19: ready. Four places merged 19 Dec 06:51 (fb38e43, 735 tests; in no build yet - 0.40.4). Switch scenery.hedge_mouths_t099 - four junction_fixes drops where the films show no opening - Barrule Park's north arm 38,914 R, the tracks at 7,937 L and 25,300 R, the service way at 56,438 L (at_m 56,418, near_tol 22). Section hedge vertices on tarmac 184, 50, 26, 24 all to 0. Cause - a slanted way's ribbon runs under the hedge beyond its mouth rows; a trim cannot fix it. LEFT - 563-737 (front-garden pieces across three real roads, walls too), 14,298 L, 12,235 R (Ballacraine layout), 13,435 L (end the 2023 row at 13,425), six small ones, 59,985-59,999 L. A general rule - no hedge on a side way's own ribbon at any depth - would clear most; decide after the 0.40.4 lap.
- 2026-12-19: claimed by bray-hill-mouths (Opus agent)
- 2026-12-19: ready. Part 2 merged 19 Dec 07:19 (9d58aa9, 741 tests; NOT in 0.40.4 - next build). Switch scenery.garden_walls_stop_at_mouths - front-garden hand pieces are cut at side-road mouths with a pier at each cut end - High View Road 565 R and 803 R, Inner Circle 672 R, Hildesley Road 737 L; section walls on tarmac 12 to 8 objects, hedges 1 to 0, pier total unchanged. The mouths stay at the map's stations (the 20 m disagreement was interpolated frame labels). To prove on a lap - garden_walls_mouth_cuts (4 at Bray Hill; check any others against the films), walls_on_pad 400-1000. LEFT - corner returns into High View Road and Hildesley Road, 13,435 L, 14,298 L, 12,235 R, the small ones, 59,985-59,999 L.
- 2026-12-19: ready. 0.40.4 lap - hedge objects on tarmac 15 to 11; 38,921 R, 7,940 L, 25,303 R, 56,392 L gone. Part 2 (garden walls at Bray Hill's mouths) is in 0.40.5
- 2026-12-19: checked. 0.40.5 lap (second part) - Hedges_003 and three Walls_003 objects gone from side-road tarmac at 563-737 m; piers 283 unchanged; film rows 560 R and 670 R left agree because they lie in the opened mouths (accepted). For Chris's drive
