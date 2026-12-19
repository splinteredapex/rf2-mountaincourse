---
id: T-007
title: Visible faults from the 0.36.0 review
lane: edge
sections: [1B, 1C, 2A, 3B]
priority: 2
status: checked
depends: []
owner:
branch: small-faults
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-18
---

## Objective

Put right the faults the review saw in places Chris is asked to look at.

## Start from

- `docs/reviews/review-v0.36.0.md` finding 4, 4.1, 5 and plan items 7 and 8
- 13,721-13,745 L: a sheer flat brown face; the film shows a sloping green fern bank with pale stones
- Hillside ahead from 14,060 m: four flat-topped green boxes on the field
- 9,856 L: the stone wall starts as a square block taller than the hedge before it. Same rule wherever a wall starts behind a hedge
- 6,430 L, 34,410 R, 35,670 R: the hedge on the wall lost its bank

## Acceptance

- [ ] Renders at 9,830, 13,720 and 14,060 m beside the 2023 frames: each fault gone
- [ ] The wall-end rule is applied lap-wide, with the count of ends changed
- [ ] Film check: the three hedge cells agree again and nothing else regresses
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: lowered: not on Chris's list of 17 Dec, but the green boxes are in his stills at 14,184 and 15,841 m
- 2026-12-18: ready. From T-054 and T-056 (18 Dec): data/raceday_survey.csv row 38,119-38,263 R crowd_barrier_yellow (low confidence) draws barriers where the 2023 onboard shows the Swan's wall and footway; trim to 38,217-38,263 (through race_day.mouth_fixes, not the CSV). Ballacraine: the HONDA fence at 12,279-12,312 is not drawn because the hotel's footprint reaches the road edge. Quarterbridge: beige paving west of the Peel Road mouth reads pale.
- 2026-12-18: claimed by small-faults agent
- 2026-12-18: merged. Merged by the coordinator (18 Dec 09:10; goes into 0.39.0). Fixed: Laurel Bank 13,708-13,748 L now a sod bank, not a sheer shale face (still lower than the film's 3 m; ESTIMATED height); the hillside boxes from 14,060 were short far hedge lines, gone with horizon.hedge_lines.min_run_m: 40 (0 = as 0.38; check lowland far hedges lap-wide in the 0.39.0 build); wall ends beside a hedge ramp up over 6 m (scenery.wall_end_under_hedge, about 183 ends lap-wide); Ballacraine approach wall 12,162-12,211 L back (four 2023 rows restationed by the 2022 film); a fence along the Ballacraine hotel (race_day.survey_barriers.against_buildings), drawn in the partner print, not white HONDA (objects lane: open); Quarterbridge forecourt grey tarmac; the Swan row trimmed. NOT fixed: 6,430 L and 35,670 R are real hedge ends at mouths (no fault); 34,410 R needs a rule for a hedge behind a lay-by (to T-010). Sheets work/small_faults_t007/s_*.jpg checked (14,060 and 12,195). Ballacraine section film check 85.3 -> 91.2 %. Tests 528 pass.
- 2026-12-18: checked. 18 Dec, coordinator. In builds 0.39.0 and 0.39.1 (not exported). Checks pass, see docs/changes/CHANGES_v0.39.0.md, CHANGES_v0.39.1.md and docs/reviews/review-v0.39.0.md. Not seen in the game.
