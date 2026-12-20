# 0.40.10: patch on 0.40.9 (the films re-anchored to the map, the speed-sign level limit)

Built 19 Dec 2026 (15:04 to 16:03, checks and renders to 16:14) from `staging-0.40` at `a3cc32a`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.9
(`docs/changes/CHANGES_v0.40.9.md`) plus the two changes below. The road's line, heights, width, camber and surface are
unchanged; road paint that came from a film moved with its film (reason and list: `docs/film-anchors-applied.md` and
the 19 Dec film-anchor section of `docs/windows-findings.md`). It does **not** hold the hedge skyline, Governor's
paint, the eight mouths or the corner planting: those are built together as 0.40.11.

## What changed since 0.40.9

- **The films re-anchored to the map** (T-108, with T-089's Cronk-ny-Mona re-anchor inside it; Chris: "how can we have junctions in the wrong
  place when we have accurate mapping data?"): 50 anchors added where a film passes a mapped junction, bridge or
  building (each read twice), 10 old ones retired. Everything placed from a film moved with it: 2,011 roadside rows,
  630 race-day rows and 635 paint rows by more than 10 m, plus 638 keyed data entries and 79 config numbers. The
  largest moves are at Cronk-ny-Mona (37 to 63 m), Quarry Bends, Lezayre and Glencrutchery Road. Way back:
  `tools/film_rekey.py undo`, the old anchors file and the three survey files of `cc2393e`.
- **Speed-sign pairs level** (`config/signs.yaml` `pair_level.max_raise_m` 0.8 to 1.0; 0.8 = as 0.40.9).

## Checks against 0.40.9 (`tools/build_compare.py`; logs `out/logs/build_v0.40.10/`)

| | 0.40.9 | 0.40.10 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,028,613 / 730 | 1,029,531 / 734 |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Scenery objects | 12,690 | 12,686 |
| Collision, triangles / objects / without outline | 220,765 / 621 / 0 | 220,740 / 620 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.27 / 9.91 / 14.27 / 12.98 / 17.51 | 10.66 / 9.70 / 14.27 / 12.98 / 17.38 |
| Edges standing on side-road tarmac, objects | 69 | 69 (5 new, 5 gone) |
| Piers / film piers / not joined to a wall | 284 / 23 / 1 | 287 / 24 / 2 |
| Speed-sign pairs not level (over 0.05 m) | 2 | **0** (24 pairs, largest difference 0.00 m) |
| Film check, all station-sides (corrected 19 Dec 17:30: 97.31 was the like-for-like figure) | 97.16 % | 97.15 % |
| Film check, like for like (same film row in both, 11,006 cells) | 97.36 % | 97.31 % (10 fixed, 15 regressed) |
| Film check, height misses / runs of 30 m not agreeing | 21 / 20 | 22 / 22 |
| Fence doubles, left / right (m) | 148 / 114 | 178 / 114 |

**The marked lines, each traced:**

- **A fault: Glen Auldyn Road's mouth at Milntown is walled across** (36,870-36,892 R; `Walls_147_bld_stone`,
  `Walls_147_bld_wall`, banner `RaceDay_148_ad_10`; open in 0.40.9: renders `work/review_builds/v0.40.10/extra/`).
  The 2022 car film's new anchor (2081.39 s = 36,890, the mouth's centre) is right, but that film's estate-wall row
  begins at 2080.2 s, a row boundary noted about a second early, so the wall now begins at 36,866, before the mouth
  (it began at 36,904 by luck before). The 2023 onboard has no anchor between 36,396 and 37,600 and still reads the
  mouth ("open space with yellow barriers and white board") 18 m late at 36,897-36,919. To fix in the next T-108
  slice: a 2023 anchor at the mouth, and the car row split at the mouth's two corners (the landmark note from the 2025
  film: the near wall ends square at the mouth, the estate wall curves round the far corner).
- **Film check: 55 station-sides left "agree" in all, 40 of them where the film row itself moved.** Overall agreement
  is level (97.16 to 97.15 %); like for like it fell 0.05 point, inside the half point the session forecast. The clusters, all for
  the next T-108 slice to read against the frames: 2,950-3,160 R, 4,260-4,270 L (the filling station), 5,220-5,230 R,
  10,700-10,820, 11,380-11,760 L, 12,610-12,940 L, 27,520-27,850, 28,580-28,610 L (a stone outbuilding's gable lost),
  29,460-29,620 L, 34,140 L, 36,580 L, 36,900 R (the fault above), 38,590-38,740 R, 57,890 L, 58,280-58,390 (Cronk-ny-
  Mona, forecast), 60,040-60,210. Each is a place where a keyed fix or a locked row did not move with the film, or
  moved when it should not have.
- **Edges on side-road tarmac, 5 new and 5 gone:** new are the Milntown fault, `Walls_155_wall_white` 38,842-38,843 R
  (forecast, Parliament Square approach) and two rows that only changed material at the same place (4,921 R,
  60,452 R); gone are hedge ends at 4,921 R, 12,940 L and 29,098 L.
- **Piers not joined to a wall 1 to 2:** 19,995 L (old; removed by the mouths slice in 0.40.11) and a pair at
  28,706 R now against a hedge only (a film gate moved with its film; its wall did not).
- **Fence doubles, left, 148 to 178 m:** a new 30 m double at 58,290-58,320 L (Cronk-ny-Mona, set-backs 1.3 and 6.0 m).
- **Leaf overdraw at 2,000 m 10.27 to 10.66 screens:** ESTIMATED cause, not traced: tree rows before Quarterbridge moved with the film (2,250 m fell by 0.20).

**Proofs asked of this lap:** the road surface and the AI lap are unchanged; all 24 speed-sign pairs are level (render
at 8,790: the Crosby 50 pair). The render at 58,380 shows Cronk-ny-Mona's hatching ahead of the junction. Not proven
here: the give-way lines on Glencrutchery Road's avenues (the renders at 60,194 and 60,349 show no line at the right
mouths; the paint holds of 14 Dec there were not moved: T-108's next slice).

## What to check in the game (when a later build is exported)

Junction paint and openings should now sit at their junctions: Cronk-ny-Mona, Quarry Bends, Lezayre, Glencrutchery
Road. Say where a gate, a wall end or an arrow is still a car's length or more from where it belongs.
