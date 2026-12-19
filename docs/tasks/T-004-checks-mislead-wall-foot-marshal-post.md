---
id: T-004
title: 'Checks that mislead: wall foot and marshal-post barriers'
lane: platform
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch:
needs_chris:
validated_by: mesh heights measured in the build
updated: 2026-12-19
---

## Objective

The film check reads 116 stone-wall cells too low because it misses the foot of a leaning wall. Fix the measure, so a high or low score can be trusted.

## Start from

- `docs/reviews/review-v0.36.0.md` 4.3 and plan items 3 and 9; `tools/film_check.py`, `tests/test_film_check_heights.py`
- Example: 36,880 L checks at 0.60 m and stands 1.14 m
- Marshal-post barriers at 40,030 L, 47,910 L and 55,350 L went with race-day life: keep them, or stop the check expecting them

## Acceptance

- [ ] Stone walls reading "below" back near 5 (0.35.1), with the mesh heights in a test
- [ ] Re-run on 0.36.0: no other class moves by more than 0.2 points, or the reason is given
- [ ] Validated by: mesh heights measured in the build

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-18: ready. Review-v0.37.0 7: the walls-read-low artefact is still in the film check (wall:mid 63 below, wall:note 59 below); three survey rows are stale after the junction work (in T-055).
- 2026-12-18: ready. Review of 0.38.0, plan item 8: the film check should read race_day.mouth_fixes; rows 1,970 R, 1,980 L and R, 12,270 R and 58,890 L are stale (the new placing is right by the 2023 frames); at Ballacraine the 2023 film's stations run 40-50 m late against the 2022 film.
- 2026-12-18: review-v0.39.0 plan 14. Add the Nook rows (59,540 and 59,550 L, 59,830 R) once T-066 settles the 2023 film's 25-30 m station offset there.
- 2026-12-18: merged. Wall measure fixed by the coordinator, 18 Dec (tools/film_check.py WALL_FOOT_LOWEST; False restores the old measure). Cause, MEASURED on the 0.39.1 lap - a stone-by-stone wall's few foot vertices are outnumbered on its road face, so the 5th percentile landed on the first course (36,880 L has 201 face vertices and read 0.60 m; 36,870 L, the same wall with 34, read 1.21 m). Now the third lowest face vertex. 0.39.1 - wall cells below 144 to 46, wall mid within 91.0 to 97.7 %, note 89.4 to 95.7 %, frame 77.1 to 91.4 %, all 95.8 to 97.0 %; no hedge or bank class moves, no verdict moves to above. 0.36.0 - the same (mid 91.8 to 98.6 %). Not back to 5 - the 46 left are the model, the survey or a second artefact (T-070). The marshal-post barriers and the stale rows went to T-069. Tests in tests/test_film_check_heights.py.
- 2026-12-19: checked. 0.40.0 - the checks ran on the lap with the corrected rules (film check, walls_on_pad, feet_on_pad)
