---
id: T-065
title: 'Stable woods: tree placement with its own per-place random numbers'
lane: edge
sections: [all]
priority: 2
status: checked
depends: []
owner:
branch: stable-woods
needs_chris:
validated_by: two lap builds with an unrelated change between them place the same trees
updated: 2026-12-19
---

## Objective

Stop unrelated changes from reshuffling the woods. Canopy tie-breaks and thinning draw from the scenery's shared random
stream (`pipeline/scenery.py`), so any change earlier in the lap moves the trees downstream. Between 0.37.0 and 0.38.0
about 80 % of the leaf area in view at 13,850 m came from trees at new positions, and the fill there rose from 12.96 to
14.12 screens while 13,500 m fell from 15.87 to 14.76 (T-060; ESTIMATED that this explains the whole difference). Frame
rate at 13-14 km is the lap's weakest place (T-002), so its trees must not move by accident, and a tree Chris has got
used to should stay where it is.

## Start from

- `docs/tasks/T-060-*.md` log; `work/conifers_t060/alpha_table.txt`, `td_*.csv`; `docs/trees.md`
- Give each tree decision a random number seeded by its place (cell or station and side), not by the order of calls
- It reshuffles the lap once: behind a switch, on, with a comment that `false` restores the shared stream

## Acceptance

- [ ] Two section builds with an unrelated scenery change between them place the same trees (a test)
- [ ] Leaf area at 13,500 and 13,850 m (`tools/alpha_cost.py`) reported after the one reshuffle; no worse than 0.37.0's
      15.87 / 12.96, using the fill levers of T-060 if needed
- [ ] Validated by: two lap builds with an unrelated change between them: same trees

## Log

- 2026-12-18: opened from T-060
- 2026-12-18: review-v0.39.0 plan 3, rank 3 of the delta. Do this before any more tree or fps tuning. The woods moved again in 0.39.0. 2,250 m rose from 9.70 to 11.88 screens, nearly all trees within 50 m, at a place that already failed in 0.36.0 (95 fps 1 % low against 110). The Glen Vine cypresses at 5,920 m that showed the T-060 fault are gone in 0.39.0, so that fix cannot be confirmed at its own test place. Done when a change before 13 km moves no tree after it and the alpha figures at 2,250 and 13,850 m are the same across two builds.
- 2026-12-18: claimed by stable-woods (Opus agent)
- 2026-12-18: built on branch stable-woods (element session). Which draws hung on call order: scenery._tree (size, turn, lean, limbs, crown, lift; the tree-kinds branch took one number from the shared stream too), _tree_hull, _clump and the canopy squares' tie-break noise all drew from Scenery.rng; the thinning sorted equal heights with quicksort (order changed with the list's length); max_trees cut at the 40,000th tree (a lap-wide line); _tufts (one stream for the lap), hedgerow.place (one stream through the edge log), _shrubs (default_rng(7) in station order) and dressing.woodland understorey (default_rng(21)) ran in call order. MEASURED, tools/plant_diff.py on the lap backups: 0.39.0 -> 0.39.1 (road change at 59.5 km only) kept 162 of 1,274 stems at 2,250 m and 358 of 1,198 at 13,850 m in place; 0.38.0 -> 0.39.0 kept 24 and 33. Now each decision has a generator seeded by its place (scenery._prng: sha1 of the decision and the place to 0.1 m; styles.place_uniform for grids; per station point and side; per edge ends), the canopy noise is fixed per raster cell, the thinning sort is stable, and scenery.stable_woods.trees_reach_m 79.2 replaces the max_trees count. Switch scenery.stable_woods (on; false = as 0.39.1, checked: a section built with it off is byte-identical to the 0.39.1 code's). Section builds 1.6-3.4 km with canopy trees dropped at 3,100-3,300 m: on, every plant within 200 m of 1,850 and 2,250 m identical (vertices 100 %, stems 1,467/1,467 and 1,654/1,654); off, 47 and 41 stems of about 1,700 stayed. Road output byte-identical. Leaf area after the one reshuffle, section builds with the lap's 79.2 m reach, off -> on: 2,000 m 10.24 -> 10.88, 2,250 m 10.37 -> 10.80, 13,500 m 14.96 -> 15.19, 13,850 m 11.98 -> 13.18 (one re-draw of the same rules; not tuned). Two more draws of each mode at 13,500 / 13,850: off 13.26 / 12.85 and 13.12 / 13.34, on 15.05 / 13.27 and 13.48 / 13.01: the draw alone swings about 2 and 1.4 screens, so no bias shown. The per-station plants (tufts, roadside gorse, understorey) go by the row number, not the row's place, so a lap-length change does not re-draw them. Lap figures wait for the coordinator's lap build. Moor cover left on its own per-feature streams (unchanged 0.39.0 -> 0.39.1). Tests tests/test_t065_stable_woods.py (the section-build test runs with RUN_SECTION_BUILDS=1).
- 2026-12-18: merged. Merged 18 Dec (701ed76). 555 tests pass. Switch scenery.stable_woods on. Lap validation still to do after the 0.39.1 export: plant_diff of build A against 0.39.1 (the one re-draw), then build B with an unrelated change against A (must be identical), and alpha_cost at 2000, 2250, 13500, 13850.
- 2026-12-19: checked. 0.40.0 - per-place tree placement in the lap (23,465 trees), this build is the one-off reshuffle
