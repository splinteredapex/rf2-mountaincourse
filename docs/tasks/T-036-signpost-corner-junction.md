---
id: T-036
title: Signpost Corner junction
lane: road
sections: [4D]
priority: 2
status: validated
depends: [T-009]
owner:
branch: signpost
needs_chris:
validated_by: Chris's drive through it
updated: 2026-12-18
---

## Objective

Chris, 17 Dec, names Signpost Corner among the junctions that feel like race-track corners.

## Start from

- SEEN: Chris's drive of 17 Dec, still `c035_004.jpg` in `out/capture/drive_20261217_1952_20261217_1952` (58,918 m)
- `docs/landmarks/signpost-to-governors.md`
- The method and module from T-009
- **The road felt very good on 17 Dec: keep the driven line, heights and camber.** Change the line only where the plan layout proves it wrong, with the reason in `docs/windows-findings.md`

## Acceptance

- [ ] A remodelled junction must read as the real one at walking pace: kerb lines, islands, every arm running on level or as the ground does, signals, signs, markings of the right type, and what stands on each corner.
- [ ] Side by side with the films from three points on the approach
- [ ] Triangles and objects within budget; one switch
- [ ] Validated by: Chris's drive through it

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-17: ready. MAP (same extract; plan signpost.png): one mini roundabout at about 58,902 m. Hillberry Road runs straight on to the south-east, the course turns right into Bemahague Road; a crossing at about 58,913 m. Footways both sides, a hedge on the far corner
- 2026-12-17: ready. Photos: only three, all 2014 (work/refpack/photos/signpost): the wall, the corner and the bus stop. The films are the source here
- 2026-12-18: ready. Brief: work/junction_briefs/signpost.md (private). Painted mini roundabout; course paint already right. Biggest differences (SEEN in the films): no kerbed islands or lit yellow keep-left bollards; the A39 straight on is a plain map ribbon without its island, give-way line or grass triangle; stone walls and two-storey houses tight to the corner where the films show grass banks and set-back bungalows. Needs kerbed islands in pipeline/junction_layouts.py (also wanted at Parliament Square and Governor's). The splitter island may lie inside the course's own carriageway: paint plus a bollard, not a raised island, unless a film shows otherwise. No road change proposed. Research session's advice: build this one first after Quarterbridge and Braddan (smallest, and it builds the parts the others need).
- 2026-12-18: claimed by signpost agent
- 2026-12-18: merged. Merged by the coordinator (18 Dec, after 0.37.0 was built: goes into 0.38.0). A39 as a level arm moved 2 m north, 40 m and 8 m kerb radii, splitter island with a white bollard, give-way line, pelican crossing, dry-stone wall, lamp column, grit bin, the blue disc sign, bungalows on the left. Pictures: work/signpost_t036/final_films.jpg, final_overhead.jpg. To check on the next lap build: material grass_verge on the layout's kerb verge (lime in section renders: borrowed textures). Open: the approach island is recorded as lifted for racing; the disc stays 3 m (2022 film suggests about 4 m); the black bale run at 58,885-58,899 L draws as one long dark block (race-day dressing, objects lane); two-storey houses at 58,968-58,995 R not checked.
- 2026-12-18: checked. In 0.38.0 (built 18 Dec, not exported) and reviewed (docs/reviews/review-v0.38.0.md). Not validated: nothing seen in the game.
- 2026-12-18: checked. Chris's drive of 0.39.1, 18 Dec - give-way triangle and lines overlap at the roundabout, the give-way line too late. Follow-up T-081.
- 2026-12-18: validated. Chris, card after his drive of 0.39.1, 18 Dec - the junctions read as real junctions. Follow-up - give-way markings overlap and come late (T-081).
