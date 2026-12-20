---
id: T-038
title: Flashing trees
lane: platform
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch:
needs_chris: Where the trees flash, set shadows to Low in the game and say whether the flashing stops
validated_by: Chris sees no flashing in the next drive
updated: 2026-12-19
---

## Objective

Chris, 17 Dec: "Trees are flashing (possibly shadows flickering on/off?)" Find the cause before the foliage is remodelled.

## Start from

- Cause not known. To test: shadow hulls by kind (`config/track.yaml` `shadows`, TreeDapple), the change from near leaf clusters to crown cards at 350 m (`TreesNear`), `draw_jitter`, overlapping cards fighting
- Stills are 2 s apart and cannot show it: use frames from a short capture of the game, or `windows/layout_only.py` variants that switch one suspect off at a time

## Acceptance

- [ ] The cause shown by one switch that stops it
- [ ] Fixed, with the fps cost stated
- [ ] Validated by: Chris sees no flashing in the next drive

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-18: ready. Lead from T-015 (offline renders, not the game): the dapple shadow hulls (TreeDapple) map their leaf-gap texture from above, so it smears into streaks down their steep sides and falls on every crown card in their shadow; the streaks go at render shadows Low, which drops TreeDapple. Ruled out: coplanar crown cards (one overlapping pair in 91,712 leaf faces). Test in the game: set shadows to Low where the trees flash; if it stops, the hulls are the cause. Other untested candidates: near trees switching at 350 m, bark's draw limit at 600 m, TreeDapple's shadow limit at 500 m. docs/trees.md
- 2026-12-18: ready. Chris's drive of 0.39.1, 18 Dec - 'Shade on trees still flickering'. Still needs his test with shadows at Low.
- 2026-12-18: ready. Cause found offline and changed (not yet seen in the game): each crown's invisible shadow caster was a closed blob round the crown, so the crown's own leaf cards were shaded inside it along straight lines. Renders of a 13.4-14.1 km section at 13,850 m, switch off and on (work/tree_shade_t038, private): the dark wedges and diagonal streaks on the crowns are gone, the verge's shade stays. Now two flat sheets under the crown (scenery.tree_shade_sheet, on; false = the 0.39.1 blobs); caster triangles unchanged (14,846 in the section either way); tests/test_t038_tree_shade_sheet.py. Edge-lane file touched by the coordinator - scenery._tree_hull only. Whether this is the flicker Chris sees is ESTIMATED until his drive
- 2026-12-19: checked. 0.40.0 - tree_shade_sheets 25,103 in the lap; that they cure the flicker is ESTIMATED until the drive
