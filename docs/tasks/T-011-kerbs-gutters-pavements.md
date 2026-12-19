---
id: T-011
title: Kerbs, gutters and pavements
lane: edge
sections: [1A, 1B, 1C, 2C, 3A, 3B, 4D]
priority: 1
status: in-progress
depends: [T-009]
owner: pavements (Opus agent)
branch: pavements
needs_chris:
validated_by: Chris's drive through Crosby, Kirk Michael and Ramsey
updated: 2026-12-19
---

## Objective

Every village and Douglas: kerb kinds and heights, dropped and painted kerbs, drains, footways. Kerbs have looked black in the game.

## Start from

- `docs/focus-areas.md` ring 2; plan part 2 item 3 in `docs/real-world-data-plan.md`
- Find the cause of the black kerbs first (material or lighting: T-022)

## Acceptance

- [ ] Kerb kind per run and side in one data file, with film and time
- [ ] No step between road, kerb and pavement in the collision mesh
- [ ] Kerb colour in a game capture close to the film's
- [ ] Validated by: Chris's drive through Crosby, Kirk Michael and Ramsey

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: no longer waits for the road width work (T-006, lowered)
- 2026-12-19: ready. Chris, 19 Dec 08:05 - 'We seem to have an issue with pedestrian pavements rendering as flat green patches between the kerbs and hedges in lots of places. Are we having trouble detecting these from the footage?' Found by the coordinator - the films were never asked. scenery.pavements() decides a pavement from the MAP alone (mapped sidewalks and buildings within 20 m, over a 100 m window, a built-up side copied to the other at 0.7), 18.3 km of side in 0.40.4, always 2.0 m wide; anything else between the road edge and the wall or hedge is grass. The film survey records the edge every 10 m but not the ground strip in front of it - 150 pavement_only rows, and 478 rows that name a pavement or footway in their notes (10.9 km left, 7.3 km right, by 5 km band from the start - 3.8, 2.2, 1.3, 0.4, 2.4, 1.5, 2.7, 3.0 km, then none on the Mountain, 0.5 and 0.7 at the end). Raised to priority 1
- 2026-12-19: claimed by pavements (Opus agent)
