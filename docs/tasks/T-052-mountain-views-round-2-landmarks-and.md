---
id: T-052
title: 'Mountain views, round 2: landmarks and the sea in view'
lane: far
sections: [4A, 4B, 4C]
priority: 1
status: checked
depends: []
owner:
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
- 2026-12-18: merged. Merged by the coordinator (18 Dec, 480 tests pass; into 0.38.0). Why the sea was missing: the far clip was 13 km and Douglas Bay and the sea horizon lie 18-40 km away; at the Verandah the sea is 66-117 degrees left, outside the three screens until the road turns. Added, each with its own switch: far_view (far clip 40 km, horizon to 41 km), far_marks.masts (5 masts, 120 triangles), far_marks.mountain_railway and poles (4,936 triangles), far_marks.coasts (land across the sea, 922 triangles), far_land.mountain_haze. No new textures. Worst Mountain view 557,226 triangles / 340 objects. Far land saturation at 8 km 0.38-0.41 -> 0.16-0.20 (film about 0.2). From the review: moor_verge without the warm tone, film_tone_near 0.5; sea_rgb 38, 70, 124 (hue 207, film 208-210). Sheets: work/mountain_views_t052/sheets/ (13 places). To see in the game: no flicker at the far coast with the 40 km clip; sea darker than the sky (offline it renders as a bright strip at the horizon); fps over the Mountain. Not done: Laxey Wheel and Douglas sea front from afar; walls and fences on far slopes; North Barrule's tan (measured satellite colour of 16 May); orange patches in the moor bank's own texture (edge lane). ESTIMATED: mast heights; Carnane and Beary Park masts' presence (sight lines, not seen).
- 2026-12-18: checked. In 0.38.0 (built 18 Dec, not exported) and reviewed (docs/reviews/review-v0.38.0.md). Not validated: nothing seen in the game.
- 2026-12-18: checked. Chris's drive of 0.39.1, 18 Dec - 'Sea colour and horizon looks brilliant on drive into Kirk Michael'. But far buildings float on the sea from Kate's Cottage and far scenery pops in after Ballagarey (T-078), and the inside of the Gooseneck is see-through (T-077).
