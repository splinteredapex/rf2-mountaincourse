---
id: T-130
title: The Mountain's verges round 2 - rough, not mown - tussock and rush tufts and a coarser ground from the road's edge to the fence
lane: far
sections: [4A,4B]
priority: 1
status: checked
depends: []
owner:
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
- 2026-12-20: released: Handed back (mountain-verges-2 6e34159, merged de94a65; its suite 1,186 passed) - scenery.mountain_tufts (tussock and rush cards from veg_moor on 42,700-55,950, densest in the first 1.2 m, no shadow or collision, kept off tarmac and 0.4 m clear of fences) and texture_budget.items.moor_verge_rough (moor_verge on its own 64 m mosaic at 2048 px; the old 512 px overlay was about 50 cm a texel, which is why the verge looked mown). At 47,250 objects 8 to 30, triangles plus 17,490, leaf overdraw 0.04 to 0.94 screens; at 45,320 plus 12,468 and 0.06 to 0.47; plus 10.9 MB. Needs the export. Coordinator's reading of sheet 47,250 - a clear gain, the verge reads rough to the fence on both sides; still separate clumps on smooth turf, not the film's continuous long grass in the first metre. The texture also reaches the lowland moor_verge strips (Brandish 56,736-57,080, Cronk-y-Voddy 16,825-17,150, the Bungalow green) - accepted for the drive, the film shows rough dry grass there; a separate Mountain material is the clean fix (platform). Left - a continuous long-grass band at the tarmac (fringe gap_share), pop-in at 60-90 m and fps on the Mountain to judge in the game. Briefs - edge - scenery.mouth over-marks mapped tracks within 9 m (blanks the fringe at 47,230-47,330 R); fence posts' size and tone are code in scenery.py
- 2026-12-20: merged. Full suite to run. For lap 0.40.23
- 2026-12-20: merged. Full suite on fb95ece 1,211 passed, 6 skipped
- 2026-12-20: checked. Built in lap 0.40.23; no marked line; read in compare.log and renders; not exported
