---
id: T-130
title: The Mountain's verges round 2 - rough, not mown - tussock and rush tufts and a coarser ground from the road's edge to the fence
lane: far
sections: [4A,4B]
priority: 1
status: in-progress
depends: []
owner: mountain-verges-2 (Opus agent)
branch: mountain-verges-2
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

T-127 brought the Mountain's verge colour toward the film's straw-olive and removed the seam with the hill. The
coordinator's reading of its sheet at 47,250: still a smooth, even, mown surface, where the 2023 film (980.3 s) shows
rough tussock grass in straw and green clumps, rush, and dark peat showing through, from the white line outwards. The
verge fills the lower half of the screen for 13 km. Make it rough: denser low tussock and rush tufts in the 0-5 m band
and a coarser ground pattern (straw clumps, peat patches) with real grain at 2-10 m.

## Start from

- `pipeline/moor_verge.py`, `scenery.mountain_verges` (T-127), `pipeline/moorart.py` (`moor_cover`), the moor plants in
  `pipeline/scenery.py` (`_moor_tint`; one small call, the edge session is in that file), `docs/photo-textures.md`
  "The Mountain (T-114)" and "Mountain verges (T-127)".
- Section builds show the colour pattern in a different phase than the lap (local coordinates): T-127 recoloured the lap
  backup's ground for its sheets. Sheets `work/mountain_verges/sheets/`.

## Acceptance

- Sheets at 43,010, 45,320, 47,250, 48,375 and 50,620 beside the 2023 film: the verge reads rough, with tufts of mixed
  height and tone and no regular spacing, no cards standing in the road or through the fence.
- Leaf overdraw (`tools/alpha_cost.py`) and triangles stated before and after at 45,320 and 47,250; the worst view of
  the lap unchanged; tufts fade or thin with distance so the Mountain stays cheap. Collision: tufts do not collide.
- Behind a switch, on (false = as lap 0.40.22). Full tests pass.

## Log
- 2026-12-20: claimed by mountain-verges-2 (Opus agent)
