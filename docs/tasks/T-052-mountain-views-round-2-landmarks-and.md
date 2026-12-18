---
id: T-052
title: 'Mountain views, round 2: landmarks and the sea in view'
lane: far
sections: [4A, 4B, 4C]
priority: 1
status: in-progress
depends: []
owner: mountain views 2 agent
branch: mountain-views-2
needs_chris:
validated_by: Chris's drive over the Mountain
updated: 2026-12-18
---

## Objective

Chris, 17 Dec: distant views over the Mountain are "critical for immersion" and "far too basic". T-029 fixed the moor's colour, the sea's colour and the plants' pop-in. It added nothing to what stands in the view. This round: the things a regular knows are there.

## Start from

- T-029's ten sheets (`work/mountain_views_t029/sheets`, `tools/mountain_views.py`) and `docs/far-view.md` "The Mountain"
- SEEN in the 2023 film frame at 48,347 m: masts on the skyline to the right; sea at the left edge of the view. At 52,212 m: sea to the left, a hazy blue-green plain with a far ridge to the right. Neither sheet's render shows the sea, and the far land renders bright green
- For each of the ten viewpoints, list from the films what stands in the view and is missing from the model: masts, the mountain railway and its poles, the summit buildings, walls and fences running up the slopes, plantations, reservoirs, tracks, the Bungalow buildings
- Render the three-screen view (180 degrees), as Chris sees it on the rig, not one screen
- Land across the sea: `work/refpack/dem`, and the T-029 log. Last, behind its own switch
- If T-053 finds the game ignores vertex colour on IBL, the far land's colour may be affected too

## Acceptance

- [ ] A table per viewpoint: what the films show, what the model has, what was added (SEEN or ESTIMATED)
- [ ] Three-screen renders beside the film at the ten viewpoints, with the sea where the film has it
- [ ] Far land colour within the film's range at 3, 5 and 8 km (`docs/far-view.md` has the measured colours)
- [ ] Triangles and objects in the worst Mountain view within budget
- [ ] Validated by: Chris's drive over the Mountain

## Log

- 2026-12-18: opened by the coordinator after reviewing T-029
- 2026-12-18: claimed by mountain views 2 agent
