---
id: T-069
title: 'Film check: race-day rows it still expects, stale rows, the Nook'
lane: platform
sections: [all]
priority: 2
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: the film check's lists read against the frames
updated: 2026-12-20
---

## Objective

The film check's accuracy lists still hold rows that are not faults of the model, so a real regression hides among them. Split off T-004 (whose wall measure is fixed):

1. Marshal-post barriers at 40,030 L, 47,910 L and 55,350 L went with race-day life (off by default, Chris 15 Dec). Stop the check expecting them while that switch is off.
2. The check should read `race_day.mouth_fixes` (`config/dressing.yaml`): rows 1,970 R, 1,980 L and R, 12,270 R and 58,890 L are stale, the new placing is right by the 2023 frames (review-v0.38.0 plan 8).
3. At Ballacraine the 2023 film's stations run 40-50 m late against the 2022 film (review-v0.38.0).
4. The Nook: rows 59,540 L, 59,550 L, 59,560 L, 59,820 L and 59,830 R regressed with the move onto the lane (0.39.0, 0.39.1). Settle them once T-066 has answered the 2023 film's 25-30 m station offset there (review-v0.39.0 plan 14).

## Start from

- `tools/film_check.py` (`accuracy`, `regressions`), `out/film_check/v0.39.1/` in the main checkout
- T-066's hand-over (the four station answers); `docs/reviews/review-v0.38.0.md` plan 8, `review-v0.39.0.md` plan 14

## Acceptance

- [ ] Each row above is either right in the model, or no longer expected, with the frame that settles it
- [ ] Re-run on the newest lap build: the edge and building shares, with the reason for each row that moved
- [ ] Validated by: the film check's lists read against the frames

## Log

- 2026-12-18: opened by the coordinator when T-004's wall measure was done
- 2026-12-19: review-v0.40.0 plan 13 - add the Nook rows 59,580-59,610 R once T-072 re-anchors; the Creg's rows 55,400-55,420 L run 20-40 m late
- 2026-12-19: ready. 19 Dec - film rows found misplaced by the T-090 and T-100 sessions, to correct with placed hand - 2023 row 20,900 R parapet (about 15 m late), 23,290 R (20-25 m early), 2,927-2,945 R (should end 2,938), 24,584-24,613 R (end 24,605), 24,856-24,884 R (end 24,878), 2023 and Harrison rows 31,665 L (start 31,673). Each moves what the model draws there - do it as its own change with renders.
- 2026-12-19: ready. From T-047 (19 Dec) - the survey rows at 36,880-36,990 R sit 30-40 m late (the estate wall and the white estate board are logged at 36,904 R, the mapped mouth is at 36,890), and the 2022 car film's anchor at 2083.0 s (36,962) is about 25 m late. Also sign_junctions.csv 36,895 R draws a green direction board on a red post at the Glen Auldyn Road mouth that no film shows (films - a blue no-through-road sign at the far corner and a brown fingerpost on the left by the lodge)
- 2026-12-19: ready. 0.40.5 - film rows 560 R (wall) and 670 R (hedge) on Bray Hill lie in the mouths of High View Road (565) and Inner Circle (672) - they should read as openings
- 2026-12-20: ready. Lap 0.40.22 - 8 more stale rows where T-128 corrected the edge from both films (4,840-4,890 R, 21,700 R, 34,110 L)
