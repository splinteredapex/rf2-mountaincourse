---
id: T-007
title: Visible faults from the 0.36.0 review
lane: edge
sections: [1B, 1C, 2A, 3B]
priority: 2
status: in-progress
depends: []
owner: small-faults agent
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
