---
id: T-121
title: The K tree's field - tall plant cards where the films show mown parkland
lane: far
sections: [3B]
priority: 2
status: checked
depends: []
owner:
branch: ktree-field
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Tall spiky plant cards stand in the field on the left at the K tree and the Conker Fields (seen from about 35,752 L,
beyond the roadside reach). SEEN 2023 onboard 724.9-729.7 s and the 2022 car film 2,021.5-2,038 s: mown grass
under parkland trees, no scrub. T-117 showed the cards are not the objects lane's and not `dressing.py`'s: they are
far vegetation. Chris asked about this very place (the K tree, 19 Dec), so he will look at it.

## Start from

`docs/landmarks/` (the K tree and Conker Fields, T-111), `docs/far-view.md`, the far vegetation in
`pipeline/scenery.py` / `pipeline/farland.py`, `work/review_builds/v0.40.19/` and the lap backup
`out/backup/build_lap_v0.40.19` (find the cards' objects from the camera at 35,752).

## Acceptance

- The cards' source named; the parkland at 35,650-36,100 L drawn as the films show (mown grass, the parkland
  trees kept), behind a switch that ships on; other fields that are parkland or mown in the films listed.
- Before and after renders at 35,752 and 35,880 from the lap backup or a section; triangles and alpha not up;
  the sea and the far coast untouched; tests.

## Log
- 2026-12-20: claimed by ktree-field (Opus agent)
- 2026-12-20: released: Handed back (be293e5, e794fa8) - the cards were far-wood cut-outs (FarWoods, pipeline/horizon.py); parkland_far_woods_t121 leaves far woods off film parkland and pasture within 300 m, six places, 125 cells, -728 triangles
- 2026-12-20: merged. Merged a12fac3 (1,141 tests pass, 6 skipped). Built as lap 0.40.21. Render 35752 35800; horizon_info far_wood_cells_parkland_open about 125
- 2026-12-20: checked. In lap 0.40.21 (built 05.47-06.59 from 20cb768) - stats and renders read, docs/changes/CHANGES_v0.40.21.md
