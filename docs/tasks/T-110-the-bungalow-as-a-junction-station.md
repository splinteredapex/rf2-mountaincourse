---
id: T-110
title: The Bungalow as a junction - station forecourt, Sulby Glen Road's wide arm and hatched merge, the tarmac strip on the left
lane: road
sections: [4B]
priority: 1
status: in-progress
depends: []
owner: bungalow-layout (Opus agent)
branch: bungalow-layout
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-19
---

## Objective

With T-104's paint in, the Bungalow has the right lines on the wrong place: the films show a very wide paved crossing
(SEEN: April 2025 360 lap 3,142-3,151 s, June 2025 Mountain film 313-320 s, 2022 car film 2,741-2,746 s, 2023 onboard
1,027-1,030 s) and the model is a 6.6 m road with grass on both sides. Build the junction, without touching the
course's line, heights, width or camber:

- the station forecourt on the right, about 49,560-49,640, tarmac to the building, with its own edge line, the yellow
  box over the rails and its lettering;
- Sulby Glen Road as an acute, wide arm at about 49,664-49,712, with the hatched triangle, its give-way and triangle;
- the tarmac strip left of the edge line from 49,650, and the tramway's own bed either side of the road.

## Start from

- `docs/road-paint.md` "The Bungalow tram crossing (T-104)"; `docs/windows-findings.md` 19 Dec 18:24; sheets in
  `work/bungalow/sheets/` (private)
- `data/junction_layouts.yaml` (no Bungalow entry yet; Governor's and Cronk-ny-Mona are the models), `docs/junction-layouts.md`, `docs/junctions/`
- The map's tramway, station and Sulby Glen Road (A14); a section build runs about 6 m off the lap's stations here

## Acceptance

- [ ] `track.obj`'s course surface byte-identical with the switch off; with it on, the course's own mesh unchanged
- [ ] Forecourt, Sulby arm, hatching and left strip beside film frames at four stations (49,600, 49,634, 49,650, 49,680)
- [ ] No pad proud of the road, no edge or fence on the new tarmac (`pad_on_road`, `walls_on_pad`)
- [ ] Briefs left for the objects lane: signals at 49,622 L, 49,655 L and 49,660 R; the blocks and bales across the forecourt
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-19: opened from T-104's hand-back (the paint now matches, the junction still does not feel like the films)
- 2026-12-19: claimed by bungalow-layout (Opus agent)
