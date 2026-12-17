---
id: T-012
title: Verges and ground cover
lane: edge
sections: [all]
priority: 2
status: ready
depends: [T-015]
owner:
branch:
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-17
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
