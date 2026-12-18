---
id: T-037
title: The Nook and Governor's Bridge
lane: road
sections: [4D]
priority: 2
status: validated
depends: [T-009]
owner:
branch: nook-lane
needs_chris:
validated_by: Chris's drive through it
updated: 2026-12-18
---

## Objective

Chris, 17 Dec: "We drive down through the Nook but turn off for the Nook is actually off the A18 road at the moment (but it feels like that doesn't exist!)" The main road must be there, with the Nook leaving it.

## Start from

- SEEN: Chris's drive of 17 Dec, still `c035_013.jpg` in `out/capture/drive_20261217_1952_20261217_1952` (59,550 m): woodland where the 2023 film has a wide junction with the main road going on
- T-028 (the approach's boards and trees) is part of the same place: do them together
- `docs/landmarks/signpost-to-governors.md`
- The method and module from T-009
- **The road felt very good on 17 Dec: keep the driven line, heights and camber.** Change the line only where the plan layout proves it wrong, with the reason in `docs/windows-findings.md`

## Acceptance

- [ ] The A18 is visible as the main road, with the Nook as the turn off it
- [ ] A remodelled junction must read as the real one at walking pace: kerb lines, islands, every arm running on level or as the ground does, signals, signs, markings of the right type, and what stands on each corner.
- [ ] Side by side with the films from three points on the approach
- [ ] Triangles and objects within budget; one switch
- [ ] Validated by: Chris's drive through it

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-17: ready. MAP (same extract; plans nook.png and governors-bridge.png): the A18 meets a full roundabout at about 59,850 m; the course leaves it for the old hairpin road, closed with bollards at 59,873 m and 59,982 m, and joins Glencrutchery Road at a mini roundabout at about 60,007 m. Glencrutchery Road itself runs straight between the two roundabouts, about 95 m, above the dip. Governor's Road leaves south at the mini roundabout. Check first whether the model has that road: it may be why the A18 'feels like it doesn't exist'
- 2026-12-17: ready. Photos: four, 2012 to 2015 (work/refpack/photos/nook-governors), one of the mini roundabout on Glencrutchery Road. The films are the source here
- 2026-12-18: ready. Brief by a research session, checked by the coordinator: work/junction_briefs/nook-governors.md (private; frames beside it). MAIN FINDING, SEEN in the 2023 onboard (59,530 and 59,820 m), the 2022 car film (59,510-59,530) and the map sheets work/refpack/lap/59500.png and 59750.png: from the Nook (about 59,560 m) to the Governor's roundabout (about 59,845 m) our centre line is OSM's A18 Bemahague Road. The real course turns right off the A18 at the Nook onto the lane OSM calls Old Bemahague Road, 6 to 25 m west of our line, with a kerbed planted island between the two; the lane has edge lines, no centre line, and is narrower (ESTIMATED 5.5-6.5 m; we build 7.3 m with a crown). So 'the A18 feels like it doesn't exist' because the course is drawn on it. Two ways: A draw a second road east of the course as the A18 (no line change, but both roads then sit about 6-25 m east of the truth); B move the course onto the lane for about 290 m (line and heights change; Chris's car runs very likely drove the A18, so nothing is measured on the lane). Road-line change: Chris decides; nothing changed meanwhile. Also: mini roundabout at 60,007 m and the roundabout's arms are thin or missing.
- 2026-12-18: ready. DECIDED by Chris on a card, 18 Dec: move the course onto the lane (Old Bemahague Road), about 59,560-59,845 m. His car laps of 13 and 16 Dec drove the main road (A18) there, so the measured heights and camber in data/road_profile.csv for that stretch belong to the A18: do not carry them onto the lane; build the lane's heights from the height model and the films and list it for a recorded pass. A road-line change: runs alone, reason in docs/windows-findings.md, stations after 59,560 m may shift (check every station-indexed data file beyond it).
- 2026-12-18: claimed by nook-lane (Opus agent)
- 2026-12-18: built on branch nook-lane (section build only, not exported), switch scenery.nook_lane (on; false = 0.37). The course runs on the OSM lane from 59,563.78 to 59,853.83 (config/course.yaml road.reroutes, spliced into the lap's line; the map line is not edited). Line outside 59,524-59,928 identical to 0.37; stations kept (lap 60,790.103 m, no data file re-stationed; the lane's true path is 7.07 m longer); largest offset 25.3 m at 59,638; hairpin 7.9 m radius against 8.0. Lane 6.0 m wide (ESTIMATED), heights bridged straight between measured ends (A18 logged heights and 19 crossfall rows left out), 0 to 1.5 m below the A18. A18 drawn as a rejoining layout arm (data/junction_layouts.yaml, 7.3 m, centre dashes, kerbs, east footway, 8 lamps). Race-day closure moved 27 m to the A18 mouth (race_day.mouth_fixes, switch nook_lane). Worst view +6 objects, +12.5 k triangles. Needs a recorded pass on the lane. Evidence in work/nook_lane_t037 (private). Not done: roundabout arms, mini roundabout 60,007, explicit kerbed island
- 2026-12-18: merged. 18 Dec, coordinator. Merged (nook-lane e2dcbd1). Course on the lane 59,564-59,854 via road.reroutes, map line not edited, switch scenery.nook_lane (false gives the 0.37 course). Largest offset 25.3 m at 59,638. Line identical to 0.37 outside 59,524-59,928 (section build; to prove on the 0.39.0 lap build against 0.38.0 centreline.csv). Stations kept (measured along the old line), no data file restationed, true path 7.07 m longer. Lane 6.0 m ESTIMATED, heights bridged between the measured ends, 0-1.5 m under the A18, ESTIMATED, logged heights and 19 crossfall rows of the span left out (they are the A18's). Hairpin moves up to 1.7 m, tightest radius 7.9 m against 8.0. A18 drawn 7.3 m with dashes, kerbs, footway, 8 lamp columns, race-day closure moved 27 m to its mouth (ESTIMATED). Mini disc at 60,005. Cost +6 objects, +12.5k triangles. Sheets reviewed, work/nook_lane_t037 (plan_sheet.png, heights_nook.png, render/sheet.jpg, closure_sheet.jpg). Reads as the 2023 film at the turn-off and the closure. Not built, see T-066. kerbed planted island with black-and-white kerb, timber fence right at 59,600, A18 fences, roundabout arms. 545 tests pass.
- 2026-12-18: checked. 18 Dec, coordinator. In builds 0.39.0 and 0.39.1 (not exported). Checks pass, see docs/changes/CHANGES_v0.39.0.md, CHANGES_v0.39.1.md and docs/reviews/review-v0.39.0.md. Not seen in the game.
- 2026-12-18: validated. Chris, card after his drive of 0.39.1, 18 Dec - the Nook as a bend onto the lane and the hairpin looked right. The lane's width, heights and camber stay ESTIMATED (closed to the public).
