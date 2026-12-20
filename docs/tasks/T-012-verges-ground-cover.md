---
id: T-012
title: Verges and ground cover
lane: edge
sections: [all]
priority: 1
status: checked
depends: [T-015]
owner:
branch: verges-2
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-20
---

## Objective

The strip at the tarmac's edge is in view for most of the lap, and plain: grass, long grass, weeds, dirt, broken edges.

## Start from

- `docs/focus-areas.md` ring 2; `docs/scenery.md` "Rough verges"; `pipeline/rough_verges.py`

## Acceptance

- [ ] Verge kind per run and side from the films, the rest by rule and marked
- [ ] Renders at 8 places beside the film
- [ ] 1 % low no worse than the build before by more than 3 fps in any 500 m
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: no longer waits for the road width work (T-006, lowered)
- 2026-12-19: ready. Chris, 19 Dec, asked what the 2018 official game's lap video does well (docs/game-video-2018-technique.md) - the biggest single lesson is a continuous strip of long grass and white umbellifers, 0.5-1.5 m, that hides the join of tarmac, verge and hedge or wall on every rural frame. Check it against the films per run (summer films show it, the April car film does not) and against the leaf-overdraw limit. Raised to priority 1, next in the edge lane after T-091
- 2026-12-19: ready. review-v0.40.4 (finding 5, plan 4) - bank faces are flat textured planes - Glen Helen 15,300 L reads as a painted wall, the Nook lane 59,610 L as a lawn with flat cut-out clumps, where both films show deep fern and bracken. Scope - a continuous 0.5-1.5 m strip of long grass, fern and umbellifer cards at hedge, bank and wall feet, fern cover on the bank faces at Glen Helen, the Nook lane, Laurel Bank; two-level LOD within 160 m; alpha_cost at the five places, rise stated
- 2026-12-19: claimed by verges (Opus agent)
- 2026-12-19: released: First part merged 19 Dec 20:30 (ca58f98, 980 tests) - scenery.verge_foot (grass and fern cards at hedge, bank and wall feet; data/verge_survey.csv 560 film rows; 5,127 m of strip over 17.2 km of sides in nine sections, 58 % from a film row; no cards on tarmac, pavement, mouths, signs, 2,000-2,500 or the Mountain), fern banks Glen Helen 15,230-15,440 L (+2.1 screens, accepted) and the Nook 59,590-59,720 L (thinned to +0.19 at 59,700, barely shows), rough_verges_survey.lush.sward.ragged (the boards at 57,000). Found - no umbellifers in race fortnight (hawthorn blossom); Laurel Bank is ivy and moss, not fern. Lap estimate +160k triangles, +160 objects. Lap 0.40.15 must show - verge_foot stats in_guard 0, pipeline/verge_foot.py check build/lap passing, alpha at 13,850, 15,300, 59,700, 59,850, NearTufts counts, renders 15,300 L, 59,610 L, 18,500 R, 13,450 L, 57,000. Left - hedges at the kerb get no strip (grass skirt on the hedge's lower face), 18,500 R reads as clumps not a band, fern banks darker than the films
- 2026-12-19: claimed by verges-2 (Opus agent)
- 2026-12-19: released: Part 2 merged 19 Dec (31004d9, 988 tests) - skirt of long-grass cards on the lower face of a hedge or hedge bank at the kerb (scenery.verge_foot.skirt) and SEEN long-grass verges as a continuous band (verge_foot.band, its sod ground strip off). Sections - alpha 18,500 +0.284, 33,300 +0.122, at most +0.004 at the Nook and 13,500-13,850; track.obj and collision unchanged. Waits for lap 0.40.16. LEFT - the mown metre beside the edge line at 18,500 R where the film's grass reaches the tarmac; edge data at 59,480 L (film gorse to the kerb, model a stone-faced bank behind a footway); the skirt follows survey rows 250 m apart; the panel look of the hedge body is T-091's
- 2026-12-20: checked. lap 0.40.16 - part 2 in the lap - 113,762 verge-foot cards (band 24,557, skirt 1,567), check passes; render 18,500 shows the band; alpha at the five check stations unchanged (59,700 17.58). Waits for the drive - natural or too much at 18,300-18,700 and 33,200-33,900
