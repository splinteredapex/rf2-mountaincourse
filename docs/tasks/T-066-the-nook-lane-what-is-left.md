---
id: T-066
title: 'The Nook lane, what is left: planted island, fences, roundabout arms, film anchor'
lane: road
sections: [4D]
priority: 2
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive through it
updated: 2026-12-18
---

## Objective

T-037 moved the course onto the lane and drew the A18 beside it. What the films show there and the model still lacks:

1. The kerbed planted island between the lane and the A18 near the roundabout, with rhododendrons and a black-and-white kerb (SEEN 2023 onboard 1,238.5 s, about 59,820 m), and the black-and-white kerb along the lane's left edge from about 59,590 m (SEEN 2023 at 59,600). Now the strip is plain ground with the surveyed shrubs.
2. The dark timber fence and field gate on the lane's right at about 59,570-59,610 m (SEEN 2023), and the post-and-rail fence on the A18's east side (SEEN 2022 car film 59,510-59,530).
3. The roundabout's other arms: the A18's two-lane entry with arrows and splitter island, Governor's Road's divided entry, the 95 m of Glencrutchery Road to the mini roundabout (MAP; brief ranks 3 and 4).
4. Station data the T-037 session was unsure of: the 2023 film anchor at the Nook (1,229.6 s = 59,527 in `data/film_anchors.csv`) looks 25-30 m early; the painted-kerb row 59,452-59,500 L may need the same shift; the 2025 film's red-white blocks and marshals at 59,581-59,613 L (low confidence); 12 rows of `subaru_2011_speed` inside the span (check how they are used).

## Start from

- `work/junction_briefs/nook-governors.md` (private) and its frames; `work/nook_lane_t037/render/sheet.jpg` (film beside the model as merged)
- `data/junction_layouts.yaml` "The Nook and Bemahague Road"; `config/course.yaml` `road.reroutes` and `scenery.nook_lane`
- `docs/landmarks/signpost-to-governors.md`; T-028 (the approach's boards and trees) and T-061 (black-and-white kerbs) touch the same place
- The lane's width (6.0 m), heights and crossfall are ESTIMATED until a pass is recorded on it (`docs/real-world-data-plan.md` B5): leave them alone here

## Acceptance

- [ ] The island, its kerb and planting read as the 2023 film at 59,820 m; the lane's left kerb as at 59,600 m
- [ ] The fences stand where the films show them, per side
- [ ] The roundabout no longer floats: each arm runs on as the map and films show
- [ ] The four station questions answered, each with the frame that settles it
- [ ] Triangles and objects within budget; behind `scenery.nook_lane` or its own switch
- [ ] Validated by: Chris's drive through it

## Log

- 2026-12-18: opened by the coordinator from the T-037 hand-over
