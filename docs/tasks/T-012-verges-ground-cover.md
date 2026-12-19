---
id: T-012
title: Verges and ground cover
lane: edge
sections: [all]
priority: 1
status: ready
depends: [T-015]
owner:
branch:
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-19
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
