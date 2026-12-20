---
id: T-134
title: The Mountain's verges round 3 - a continuous long-grass band at the tarmac, the Mountain verge on its own material
lane: far
sections: [4A,4B]
priority: 2
status: checked
depends: []
owner:
branch: mountain-verges-3
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

T-130 made the Mountain's verge rough with tufts and a finer ground map. Its own reading: still separate clumps on
smooth turf, where the film's first 1-2 m at the tarmac is a continuous band of long green grass with unbroken straw
beyond. Also its texture reaches the lowland `moor_verge` strips (Brandish, Cronk-y-Voddy, the Bungalow green). Draw
the continuous long-grass band (the fringe ribbons, `moor_cover.v2.fringe.broken.gap_share` 0.45, and the mouth mask
that blanks them on open stretches) and give the Mountain verge its own material so the lowland strips keep theirs.

## Start from

- `pipeline/moor_verge.py`, `pipeline/moorart.py`, `scenery._moor_fringe` (one small call; the edge session is in
  `scenery.py`), `docs/photo-textures.md` "Mountain verges" rounds 1 and 2, sheets `work/mountain_verges2/sheets/`.

## Acceptance

- Sheets at 45,320, 47,250 and 50,620 beside the 2023 film: a continuous grass band at the tarmac, straw beyond.
- The lowland strips byte-identical to lap 0.40.23 with the new material on. Budget at 47,250 stated: no more than
  +0.3 screens of overdraw and +8,000 triangles over T-130. Switches on (false = as lap 0.40.23). Full tests pass.

## Log
- 2026-12-20: claimed by mountain-verges-3 (Opus agent)
- 2026-12-20: merged. Round 3 at ccbd277 merged as 422f902; full suite 1,219 passed, 6 skipped. Sent back for a second pass on the same branch (rows read as terraces, band too lime)
- 2026-12-20: checked. Built in lap 0.40.23; no marked line; read in compare.log and renders; not exported
