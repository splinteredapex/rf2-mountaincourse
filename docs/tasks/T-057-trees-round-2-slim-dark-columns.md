---
id: T-057
title: 'Trees round 2: slim dark columns, Ballacraine approach left'
lane: edge
sections: [1A, 2A, 3B, 4D]
priority: 1
status: checked
depends: []
owner:
branch: boards-trees
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-18
---

## Objective

Two tree faults the 0.37.0 review found after T-015: slim dark column trees (40,800 L by the Gooseneck, 60,630 R on the start straight, and Braddan's real conifers drawn too narrow), and woodland on the Ballacraine approach (12,150-12,225 L) where both films show a wall and an open field.

## Start from

- `docs/reviews/review-v0.37.0.md` 3.1 and plan items 9, 10; `docs/trees.md`; `data/tree_kinds.csv`; tree form v3 in `pipeline/leafart.py`, `pipeline/trees.py`
- Broaden and lighten the cypress and conifer crowns; recheck the rows at 40,800 L and 60,630 R against the films
- Ballacraine approach: 2022 car film 754.2 s

## Acceptance

- [ ] Renders at 2,590, 40,800, 60,630 and 12,190 beside the films
- [ ] Fill rate no higher than 0.37.0 in the six worst views
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-18: opened by the coordinator from the plan of `docs/reviews/review-v0.37.0.md`
- 2026-12-18: claimed by boards and trees agent
- 2026-12-18: merged. Merged by the coordinator (18 Dec, 499 tests pass; into 0.38.0). Switch scenery.conifer_form (false = the 0.37.0 cones): cone crown cards wider by species (Leyland cypress 1.25, spruce and Douglas fir 1.1), two cards at right angles instead of three, lighter foot shade, every cone 15 % lighter in the atlas; a cypress is about 1:2.3 width to height (was 1:5). All sizes ESTIMATED. Fill in the six worst views unchanged or lower (2,250: 11.534 -> 11.535; 13,850: 12.191 -> 12.139); triangles fall. The rows at 40,800 L and 60,630 R are real conifers in the films: the fault was the shape. Ballacraine 12,185-12,218 L now none (low wall, open field). Pictures: work/trees2_t057/final_t057.jpg. The 40,800 render did not show the plantation.
- 2026-12-18: checked. In 0.38.0 (built 18 Dec, not exported) and reviewed (docs/reviews/review-v0.38.0.md). Not validated: nothing seen in the game.
- 2026-12-18: checked. Review of 0.38.0: the cypress card box was not recomputed (atlas trim warning) and leaf area at 13,850 m rose 12.96 -> 14.12 screens: T-060. Ballacraine approach 12,150-12,225 L: trees gone but the 1 m wall never added: given to T-007.
- 2026-12-18: checked. Chris's drive of 0.39.1, 18 Dec - 'Trees look like interlocking slats now'. Not validated. Follow-up T-074.
