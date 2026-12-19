---
id: T-049
title: Hedges and plants through the race barriers, lap-wide; the Conker Fields' edges
lane: edge
sections: [all]
priority: 1
status: in-progress
depends: [T-042]
owner: hedges-barriers (Opus agent)
branch: hedges-barriers
needs_chris:
validated_by: reviewer
updated: 2026-12-19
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
