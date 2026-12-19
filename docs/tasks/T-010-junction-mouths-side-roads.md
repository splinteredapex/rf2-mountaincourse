---
id: T-010
title: Junction mouths and side roads
lane: edge
sections: [all]
priority: 2
status: in-progress
depends: [T-009]
owner: mouths-2 (Opus agent)
branch: mouths-2
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-19
---

## Objective

About 160 side roads open straight off the course, with corner shapes set by a rule. Give them the shape, surface and view beyond that the films show.

## Start from

- `docs/focus-areas.md` ring 2; `docs/scenery.md` "Junctions and side roads"
- Openings in `data/roadside_survey.csv`; `data/give_way_width.csv`

## Acceptance

- [ ] Each mouth has a shape marked SEEN or ESTIMATED in one data file
- [ ] Renders of 10 mouths chosen across the sections beside the film
- [ ] Triangles and objects within budget
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: no longer waits for the road width work (T-006, lowered)
- 2026-12-18: ready. From T-007 (18 Dec): at 34,410 R a lay-by opening cuts a 15 m gap in the hedge; the hedge stands behind the lay-by in the film (2023 696.0 s). Rule needed: at a lay-by the edge is set back, not cut.
- 2026-12-18: ready. Chris's drive of 0.39.1, 18 Dec - stray stone piers at side-road entrances not joined to a wall, lap-wide. T-083.
- 2026-12-18: ready. From T-080 (tools/pad_on_road.py on 0.39.1; the same in 0.36.0) - old side-road mouths whose road_mouth tarmac lies 2-4 cm above the course inside its edge - 806-894 R (3.9 cm, up to 2.2 m inside), 1,692 L (2.0 cm), 33,029 L (4.1 cm), 55,428-55,429 L (2.3 cm, 2.6 m inside; the Creg-ny-Baa back road, see T-085). Small bumps or flicker; lower them under the course or stop them at its edge.
- 2026-12-19: ready. 19 Dec, from laps 0.40.8 and 0.40.9 and T-094's report - (1) the openings cleared by T-106 at 13,432 L (about 27 m on the lap, three film rows read bank inside it) and 12,247 R (film row 12,240 R reads hedge) - check their widths against the films; (2) Ballaugh, the rubble wall still on Station Road's tarmac at 27,507-27,508 L; (3) the service mouth at 21,934 R under a wall the films show unbroken; (4) the arm at 37,663 R not in the films; (5) the red phone box at 32,722 R from an old roadside_reference row, none in the films; (6) the lone pier at 19,995 L; (7) Signpost 58,920 R, the film's fence 5.5 m back not built; (8) T-091's film notes - end the tall hedge at about 58,820 L and draw a 1 m grass bank 58,830-58,880 L (2022 car film 3,183-3,188 s), Ballacraine 12,235 R a 1.0 m clipped hedge (car film 755-758 s)
- 2026-12-19: claimed by mouths-2 (Opus agent)
