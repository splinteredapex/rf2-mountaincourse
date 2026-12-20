---
id: T-127
title: The Mountain's verges as moor, not lawn - olive tussock, peat and heather from the road's edge to the fence
lane: far
sections: [4A,4B]
priority: 1
status: checked
depends: []
owner:
branch: mountain-verges
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

The QA of lap 0.40.20 (`docs/reviews/qa-lap-v0.40.20.md`, far action 1) found the Mountain's verges drawn as a bright,
even lawn at 42,264, 43,010, 45,320, 47,250, 48,375 and 50,620, where both films show straw-olive tussock, rush, peat,
heather, bracken and gorse right up to the road's edge. The coordinator's reading of the sheet at 47,250 agrees: the
hill beyond the fence is olive (T-114's moor from photographs) but the strip from the road's edge to the fence, and
some way beyond it, is lawn green; the fence posts read thick, tall and regular beside the film's thin grey ones.
The Mountain's views are Chris's third priority and this ground fills the lower half of the screen for 15 km.

## Start from

- Find which material and colour draw the verge on the Mountain (41,500 to 56,000): `pipeline/moorart.py`, the verge
  and moor plants in `pipeline/scenery.py` (agree edits with the edge session: one call to a new module), `docs/photo-textures.md`
  "The Mountain (T-114)" with its audit, items and briefs (`moor_bankgrass`, `macro_moor_mosaic`).
- Films: 2023 onboard 889.6 s, 945.0 s, 980.3 s, 1,047.6 s; the 2022 car film is in fog on much of the Mountain.
- The offline render's colour is ESTIMATED against the game; keep the change switchable.

## Acceptance

- The verge from the road's edge to the fence, and the ground behind it, read as the moor at the six stations: colour,
  grain and tufts as the 2023 film, with no seam where the verge meets T-114's moor. Sheets beside the film.
- The road's edge line, the road surface and paint untouched. The marker posts and fences stay where they are (T-084);
  post thickness and tone may be brought to the film if it is a config value, noted for the edge lane otherwise.
- Behind a switch, on (false = as lap 0.40.21). Worst view's triangles and objects within 1 %; texture MB stated;
  leaf overdraw (`tools/alpha_cost.py`) not worse at 42,264 and 47,250. Full tests pass.

## Log
- 2026-12-20: claimed by mountain-verges (Opus agent)
- 2026-12-20: released: Handed back (mountain-verges 607767c, merged 85d260a; its suite 1,165 passed) - the lawn was vertex colour, not a texture - within 20 m of the road moor_verge and moor_grass get no measured pattern and the made-up green flushes show. scenery.mountain_verges moves their hue 0.9 of the way to the film's straw-olive over 42,700-55,950 within 20 m; no triangles, objects or MB; needs the export (vertex colour). Two lines in build_track.py and vcol.py (a configure call and an apply call) - checked by the coordinator, nothing of the road changes. 42,264 left as it is (the 2023 film shows green grass and gorse there). Coordinator's reading of sheet 47,250 - less green and no seam, a modest gain; the ground is still a smooth mown lawn against the film's rough straw tussock, so the look is not yet the film's. Left - tussock and rush tufts and a coarser ground in the 0-5 m band (T-130); thinner grey fence posts (edge lane, set in code in scenery.py)
- 2026-12-20: merged. Full suite to run on 85d260a. For lap 0.40.22
- 2026-12-20: merged. Full suite on 85d260a - 1,181 passed, 6 skipped
- 2026-12-20: checked. Built in lap 0.40.22; read in compare.log and renders; not exported
