---
id: T-014
title: Hedges and shrubbery
lane: edge
sections: [all]
priority: 1
status: checked
depends: [T-015]
owner:
branch: hedges
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-18
---

## Objective

The most common edge on the lap (45 km), often a flat wall of leaves.

## Start from

- `docs/focus-areas.md` ring 3; `docs/scenery.md` "Near-field hedgerow foliage" and "Manx banks"; `pipeline/hedgerow.py`, `pipeline/hedgeart.py`

## Acceptance

- [ ] What is wrong is written down from renders beside films before anything changes
- [ ] Renders at 10 places beside the film
- [ ] Fill rate no higher than the build before in the six worst views
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: raised: part of the foliage upgrade Chris asked for on 17 Dec; after the trees
- 2026-12-18: claimed by hedges agent
- 2026-12-18: merged. Round 1 merged by the coordinator (18 Dec, 471 tests pass; into 0.38.0). scenery.hedges_v2 (billow: crowned tops 2.5-5.5 m apart; depth; clipped_ends: square cut ends where the film says clipped; tint) and texture_budget.items.hedge_face_v3 (face lit in masses 0.45-1.8 m, +0 MB). No face, object or alpha added: six worst views within 0.005 points of before. Plant guard: cards only; solid hedge, bank and verge set back 3 cm behind the board face (keep_barriers_clear.solid: setback; barrier_setback.csv). Warm hedge cast came from manx_banks.leaf_tint, now 0.84/0.86/0.80. Glen Vine 5,908-5,945 L survey row corrected. Sheets: work/hedges_t014/sheets/s_<station>.jpg. Coordinator's view of the sheets: a modest step; the larger gaps are in T-058. Watch for black holes in hedge faces (darkest texels back at the pre-v2 level). Unexplained: tree vertices moved up to 0.15 m between off and on section builds.
- 2026-12-18: checked. In 0.38.0 (built 18 Dec, not exported) and reviewed (docs/reviews/review-v0.38.0.md). Not validated: nothing seen in the game.
- 2026-12-18: checked. Chris's drive of 0.39.1, 18 Dec - 'Hedges generally look too blocky and underdeveloped, especially Vs road'. Not validated. Follow-up T-063.
