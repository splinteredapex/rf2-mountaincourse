---
id: T-066
title: 'The Nook lane, what is left: planted island, fences, roundabout arms, film anchor'
lane: road
sections: [4D]
priority: 2
status: checked
depends: []
owner:
branch: nook-rest
needs_chris:
validated_by: Chris's drive through it
updated: 2026-12-19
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
- The lane's width (6.0 m), heights and crossfall are ESTIMATED, and no car pass can measure them (closed to the public, Chris 18 Dec; `docs/real-world-data-plan.md` B5): leave them alone here

## Acceptance

- [ ] The island, its kerb and planting read as the 2023 film at 59,820 m; the lane's left kerb as at 59,600 m
- [ ] The fences stand where the films show them, per side
- [ ] The roundabout no longer floats: each arm runs on as the map and films show
- [ ] The four station questions answered, each with the frame that settles it
- [ ] Triangles and objects within budget; behind `scenery.nook_lane` or its own switch
- [ ] Validated by: Chris's drive through it

## Log

- 2026-12-18: opened by the coordinator from the T-037 hand-over
- 2026-12-18: ready. Coordinator, from the 0.39.0 lap build. (a) The pillar island at the hairpin now pulls the road's edge in 0.94 m over 22 rows (width 6.2 to 5.25 m); in 0.38.0 it was 0.42 m over 20 rows (6.1 to 5.68 m). The line moved towards the island with the lane's new entry, the island did not move. Check against the films whether the island should follow, and tell Chris the hairpin is 0.4 m narrower there. (b) The T-037 section build gave 1.4 m (6.29 to 4.89 m) at the same place, so a section and the lap do not draw the same hairpin: the evidence renders of T-037 show the section's. (c) The first 0.39.0 lap build died at the junction step: the pad's grow-and-shrink returned nothing for the 285 m A18 pad (fixed, close_slivers checks its result). The Nook pad is two pieces on the lap, 1,867 and 8.5 m2: see what the small one is.
- 2026-12-18: review-v0.39.0 and the coordinator, for 0.39.1. DONE in 0.39.1 (config only): the hairpin held to the 0.38.0 line (rejoin_before_m 32; road 5.81 m at the pillar island, 0.38.0 5.68 m), the stray pad piece (the A18 arm's tail crossed the course into the hairpin; run_m 288), and the turn onto the lane eased from 18.7 m to 46 m radius (from_m 59,546.66; reason in docs/windows-findings.md). ADDED from the review, finding 2.4: the Arai boards row 59,829-59,867 R drew 17 m in 0.38.0 and nothing in 0.39.0 (boards total down 16 m; cause not traced, not in the cleared files); restore it and extend it to what the 2023 film shows along the whole approach (59,800-59,846 R), and the hedge on the right at 59,820-59,830. Also the black-and-white kerb on the lane's left from 59,590 (with T-061).
- 2026-12-18: Chris, 18 Dec: he cannot drive the Nook lane or Governor's Bridge, they are closed to the public. So no car pass will ever measure the lane: its width, heights, camber and mouth stay ESTIMATED from the films and the height model until the large-scale map (T-027) or another source. The comments in config/course.yaml (road.reroutes, scenery.nook_lane) and docs/changes that say a recorded pass is wanted are out of date: correct the config comments when this task next touches that file.
- 2026-12-18: claimed by nook-rest (Opus agent)
- 2026-12-18: nook-rest (Opus agent) hands over. Done behind scenery.nook_island, nook_fences, nook_boards (all on): the planted kerbed island 59,797-59,840 L with black-and-white kerb, planting and keep-left bollard; raised black-and-white kerbs on the lane 59,600-59,675; the dark timber fence, field gate, sod bank and post-and-rail on the right 59,581-59,669; post-and-rail on the A18's east side; the Arai boards from 59,824 R (the film's start, not 59,800). Section figures +3.8 k faces, +1 object. The four station questions answered in docs/landmarks/signpost-to-governors.md (anchor 1,229.6 s about 23 m early; not applied). Not done: the roundabout's other arms (needs the roundabout as a layout of its own; a new task). Tests tests/test_t066_nook_rest.py.
- 2026-12-18: merged. Merged 18 Dec (a314419), 567 tests. Island, raised black-and-white kerbs, dark fence, post-and-rail, field gate, A18 fence, Arai boards from 59,824; switches nook_island, nook_fences, nook_boards. Coordinator's check on the lap's own course arrays - the island is one piece of 127.5 m2, 0.05 m clear of the course, no overlap; the Nook pad still one piece (1,941.57 m2); the other seven pads unchanged. NOT built - the roundabout's own arms (T-071). Station answers not applied - the 2023 anchor move is T-072. Not yet through a lap build, the film check or the export (first Walls object in bld_timber). To check on the lap - the TT board at 59,805 now stands on the island.
- 2026-12-19: checked. 0.40.0 - the Nook's island, fences and arms in the lap; the east fence no longer crosses the side lane's mouth (walls_on_pad)
