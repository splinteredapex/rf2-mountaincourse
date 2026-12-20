---
id: T-139
title: The Mountain's verge band second pass - no terraced rows, a deeper green with straw through it
lane: far
sections: [4A,4B]
priority: 1
status: checked
depends: []
owner:
branch: mountain-verges-3
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

T-134's long-grass band (`scenery.mountain_band`) is a clear gain beside the film but still gives itself away (coordinator's
read of `work/mountain_verges3/sheets/47250_h12.jpg` and `45320_h12.jpg`, 20 Dec): the six rows read as stepped parallel
ridges with level tops, like terraces, and the green is lime against the film's deeper green with straw through it.

## Start from

- Branch `mountain-verges-3` (the same session and worktree), `pipeline/moor_verge.py` `band()`, `docs/photo-textures.md`
  "Round 3". Find whether the terrace comes from the card geometry, the atlas cell's level top or the ground tint.

## Acceptance

- No row or step lines in the band from eye 1.2 m and 0.9 m at 47,250, 45,320, 50,620 and one station not tuned on.
- Colour toward the film (darker, less yellow, straw mixed in at 47,250 L). Budget as T-134; lowland strips byte-identical.
- Sheets beside the film, full tests, docs. Switch kept.

## Log
- 2026-12-20: claimed by mountain-verges-3 (Opus agent)
- 2026-12-20: released: Second pass handed back at f7979f1; short slanted pieces, no terraces
- 2026-12-20: merged. Merged as 6f82de7; full suite with the kerb paint merge
- 2026-12-20: checked. Built in lap 0.40.23; no marked line; read in compare.log and renders; not exported
