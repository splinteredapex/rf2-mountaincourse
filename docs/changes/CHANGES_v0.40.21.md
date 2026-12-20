# 0.40.21: patch on 0.40.20 (objects follow-ups, hedges round 5, buildings by rule and round 3, the K tree's field, grey fences)

Built 20 Dec 2026 (05:47 to 06:59, checks and renders to 07:19) from `staging-0.40` at `20cb768`. **Not exported,
not installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.20
(`docs/changes/CHANGES_v0.40.20.md`) plus the changes below, each behind its own switches. The road's line, heights,
width, camber, surface and paint are unchanged. It does **not** hold the bank run-outs, photo textures round 5, the
Mountain's verges, the edge heights or the buildings and barriers of the lap QA (merged 06:19 to 07:13): those are
built as 0.40.22.

## What changed since 0.40.20

- **Objects follow-ups** (T-117): the EVF filling station at Bray Hill (canopy, red-brick shop with a red fascia,
  totem, paved forecourt; `scenery.bray_evf_t117`); five houses at Crosby in white render and slate
  (`crosby_roofs_t117`); the map outline behind the 11th Milestone's wall left out (`milestone11_omit_t117`); the
  cream house beside the Victory Cafe drawn as a low clad block (`victory_annex_t117`); Glen Tramman's store,
  Milntown's sheeting, the Bedstead's false scaffold gone (`race_day.t117`).
- **Hedges, round 5** (T-091; `scenery.hedges_r5`): the leaning sprays' tone and normals (the dark band at 33,300 R),
  the hedge's foot on a set-back bank (32.7 km), **clipped hedges on their own material `hedge_clipped`** (8.0 km),
  the Conker bank's stone darker.
- **Buildings by rule** (T-120, after `docs/reviews/qa-buildings-v0.40.19.md`: 43 of 107 map outlines drawn wrong):
  slate and tile shares as 44 roofs read in the films (`roof_rule_t120`: rule-tiled roofs 410 to 196), 31 of the QA's
  37 actions (`qa_buildings_t120`: the Signpost bungalows, six Mountain shelters as glazed stone huts, Kate's
  outbuilding), 25 barns drawn as houses (`barn_fix_t120`). **Round 3** (T-123): a film row styles only its own
  building (`film_match_t123`, 9 outlines), the houses behind the Old Courthouse in white render
  (`qa_buildings_t123`), the red tile as the films' red-brown (`tile_red_t123`).
- **The K tree's field** (T-121; `scenery.parkland_far_woods_t121`): no far-wood cut-out cards on film parkland and
  pasture; 125 cells, six places.
- **Timber fences and small edges** (T-122; `scenery.fences_t122`): grey close-board 386 m and stained 34 m, grey
  post-and-rail 622 m, Ballaugh's fence lower and set back, the white-capped fence at 33,260 R, Bishopscourt's post
  box in its pier. Bray's brick wall is built and left off.

## Checks against 0.40.20 (`tools/build_compare.py`; logs `out/logs/build_v0.40.21/`)

| | 0.40.20 | 0.40.21 |
| --- | --- | --- |
| Worst view, triangles / objects (2,000 m) | 1,035,891 / 736 | 1,036,303 / 737 |
| Textures | 670 DDS, 2,164.7 MB | 679 DDS, **2,216.7 MB** |
| Scenery objects | 12,996 | 13,060 |
| Collision, triangles / objects / without outline | 220,536 / 622 / 0 | 220,470 / 622 / 0 |
| Marker posts, left / right | 78 / 766 | 78 / 766 |
| Fence doubles, left / right (m) | 134 / 34 | 134 / 34 |
| Fence open gaps, left / right (m) | 126 / 108 | 126 / 108 |
| Film check, agreement | 97.18 % | 97.18 % |
| Film check, height misses | 22 | 22 |
| Pop-in, triangles switching in (p95) | 1,613 | 1,613 |
| Leaf overdraw at 59,700 (screens) | 17.58 | 17.58 |

**Four marked lines, none a new fault: each is an object that was on that tarmac before, under a new name.**
- `Buildings_001` `bld_wall` and `bld_brand` at 391-406 R (43 and 4 vertices): the Bray Hill filling station's shop
  on the crossroads' side-road tarmac. It was `Walls_001` there before (69 and 4 vertices).
- `Walls_157_fence_grey` at 39,111 L (6 vertices; was `fence`, 2): the same fence in the grey material.
- `Hedges_240_hedge_clipped` at 59,985-59,999 L (127 vertices, as before under `hedge`).

**Not marked:** textures +52.0 MB in nine DDS, more than the sessions' +30.4: `hedge_clipped` writes both a colour map
and the game's albedo at 22.4 MB each (`c_hedge_clipped`, `smc_hedge_clipped_Alb`); the fences' six maps are 1.4 MB
each. The lap stays under the 3 GB a view budget; the double map goes to T-118. Fence gaps and height misses are
0.40.20's (the run-outs' fix is in 0.40.22). `far_wood_cells_parkland_open` 125, as the session measured.

**Seen in renders** (`work/review_builds/v0.40.21/`, private):
- 395: the filling station reads as one: canopy, red-brick shop, red fascia over a glazed front.
- 18,330: the 11th Milestone's wall with only the green store behind it; the grey outbuilding is gone.
- 33,300: the dark band on the right is gone; the left clipped hedge is even (the hard-edged patches on it are tree
  shade). The bank's top on the right still carries faceted lumps (the lap QA's edge action 2).
- 46,170: the Mountain Box's four black bales read from the approach as one black ball beside the road (their round
  faces to the driver); the notes say they stand on end. A brief for the objects lane.
- No Mountain shelter is drawn twice: the three new glazed huts (50,792 R, 54,251 R, 58,377 R) have no marshals' hut
  row within 60 m on their side.

## What to check in the game (when a later build is exported)

Clipped hedges in the villages (Sulby, Kirk Michael): even, or mottled? The filling station at Bray Hill. Roofs through
Crosby, Kirk Michael and the edge of Ramsey: mostly slate. The Mountain shelters. Grey fences at Ballaugh and 33,260 R.
