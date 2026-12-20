---
id: T-049
title: Hedges and plants through the race barriers, lap-wide; the Conker Fields' edges
lane: edge
sections: [all]
priority: 1
status: checked
depends: [T-042]
owner:
branch: hedges-barriers
needs_chris:
validated_by: reviewer
updated: 2026-12-20
---

## Objective

Hedges, hedge fringes and hedge shrubs that stand inside the race-week barriers, and the Conker Fields' edges.

1. **Hedges inside barriers.** Race-week dressing is on wherever the films confirm it (Chris, 19 Dec). `scenery.py` draws
   hedges, their fringes and hedge shrubs before the dressing, so they pass through air fences, bales, blocks and printed
   boards. Race-dressing slice 4's footprint test on lap 0.40.14 found foliage inside barriers at 57 places, up to 1.0 m
   inside (33 `Hedges_hedge`, 20 `Shrubs_hedge_edge` clusters after its own shrubs were kept out). The coordinator's
   render of lap 0.40.15 at 59,854 shows an air fence at about 59,860-59,875 L with the hedge through it.
2. **The Conker Fields' edges** (T-111's brief, `docs/landmarks/k-tree.md`): 35,679-36,016 R a low ivy-and-stone bank
   about 1.0 m with post-and-wire on top (drawn as a 1.5 m clipped hedge); 35,720-35,795 L dark iron estate railings
   about 1.1 m; 35,797-36,061 L timber post-and-rail (both drawn as post-and-wire).

## Start from

- `docs/race-dressing.md` "Shrubs kept out of the race barriers" (the list of places and the footprint test) and "Left"
- `docs/landmarks/k-tree.md` "Brief for the edge lane"; `docs/hedges.md`
- Lap 0.40.16's render at 59,854 (`work/review_builds/v0.40.16/r_59854.png`) when it is built

## Acceptance

- [ ] The footprint test on section builds: no `Hedges_*` or `Shrubs_hedge*` vertex below a barrier's top inside its footprint at the listed places
- [ ] The hedge still reads as a hedge behind the barrier (no bare gap, no cut face showing); renders beside the film at four places
- [ ] The Conker Fields' edges per side as the two films, renders at 35,752 and 35,960
- [ ] Switches restore the base lap; RaceSurface and collision reported
- [ ] Validated by: reviewer

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-19: claimed by hedges-barriers (Opus agent)
- 2026-12-20: released: merged (hedges-barriers bb262f1, 1,036 tests) - scenery.hedges_behind_barriers (Hedges and Shrubs corners inside a barrier footprint moved behind it, tapering above its top; no face cut, triangles and alpha unchanged; sections - Governor's 76 to 0, Greeba 159 to 0, Milntown 56 to 0, 39.2-40.0 455 to 2); conker_edges_t049 (right bank with growth, black railings and timber post-and-rail left); bishopscourt_edges_t049 (open rails for the brown slab, wall 1.1 m, glen wall on the piers' line); newer_film_keeps_look (lap-wide - a newer film's fence row keeps its own look, 13 rows, 615 m, mostly railings now in their filmed paint). tools/hedge_barrier_check.py. Coordinator's reading - the Conker Fields' right bank shows dark upright cards and reads rougher than the 2023 film's neat leafy top - to refine. Lap 0.40.17 must show hedge_barrier_check near 0, renders 9,338, 39,845, 25,190, 25,350, 35,752, 35,960 and the railings at 1,101, 2,872, 27,485, 37,984, 38,470
- 2026-12-20: claimed by hedges-barriers (Opus agent)
- 2026-12-20: released: round 2 merged (hedges-barriers bcd6ed9, 1,046 tests expected) - scenery.conker_bank_neat_t049 (the right bank's loose dark cards gone - stone face, ivy over 85 per cent, clipped top at 1.2 m, fence posts clear at 1.4-1.5 m; 7,400 fewer triangles in the worst view at 35,550) and bishopscourt_edges_r2_t049 (one fence line 25,107-25,194 L, the 0.9 m lawn wall carried on to the drive's piers). Lap 0.40.18 renders 35,752, 35,960, 25,150, 25,350. Left - the ivy's darker tone against the top, a few woodland-edge scrub cards from dressing.py at 35,790
- 2026-12-20: checked. Lap 0.40.18 - round 2 shown - the Conker Fields' right bank neat at 35,752 and 35,960; Bishopscourt's fence one line at 25,150; hedge_barrier_check 6 vertices in 2 clusters as 0.40.17
