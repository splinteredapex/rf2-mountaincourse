---
id: T-063
title: 'Hedges round 3: tops, growth breaking through, blossom'
lane: edge
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: hedges-r3
needs_chris: his drive of 0.38.0 or later, to see the hedges and the sea in the game
validated_by: sheets beside the films, then Chris's drive
updated: 2026-12-19
---

## Objective

After two rounds the hedges are still a plain mass up close. Round 3, once Chris has seen rounds 1 and 2 in the game:
light on the hedge tops, trees and thorn breaking through the line, blossom in season, the seam at Glen Vine and the
dark card at 5,150 R put right, better shapes for the garden shrubs (they read as small green cones at Bray Hill).

## Start from

- `docs/reviews/review-v0.38.0.md` section 6 and plan item 11; `docs/hedges.md` (rounds 1 and 2); the T-058 log
- Open from T-058: ivy-clad banks such as 24,810 R not raised; the note at 15,875 L to check

## Acceptance

- [ ] Sheets at the 10 places of T-014 beside the 2023 and 2022 frames
- [ ] Leaf area and triangles in the six worst views no higher than round 2
- [ ] Validated by: sheets beside the films, then Chris's drive

## Log

- 2026-12-18: opened from the review of 0.38.0
- 2026-12-18: review-v0.39.0 plan 11. Hedge faces still a plain dark mass. Light on top, thorn and trees breaking through, blossom. Handley's right as the first test.
- 2026-12-18: ready. Chris's drive of 0.39.1, 18 Dec - 'Hedges generally look too blocky and underdeveloped, especially Vs road'. Two rounds have not carried them - raised to priority 1. Look at his stills (out/capture/drive_20261218_2056_20261218_2056) beside the films before drawing anything.
- 2026-12-18: claimed by hedges-r3 (Opus agent)
- 2026-12-18: merged. merged aed5f58 (hedges-r3 0b9225f). Causes from Chris's 0.39.1 stills beside both films - face an extruded slab, straight level foot on the bank, smooth top with nothing through. Switch scenery.hedges_r3 (bush_face, soft_foot, breakers), on. Section costs - alpha -1.6 % to +0.3 %, triangles +0.1 % to +1.1 %, Hedges triangles unchanged. Sheets in work/hedges_r3_t063/sheets. Coordinator added collision.hedge_leaf_inset_m 0.3 so the leaning bushes do not move the soft collision toward the road. Blossom and 1 m spacing not done. Needs Chris's drive
- 2026-12-19: checked. 0.40.0 - 70,142 m of hedge face as bushes, renders at 7,640 and 18,470 read as bushes; 8 hedge objects lean over the edge line on narrow stretches (visual, to judge in game)
