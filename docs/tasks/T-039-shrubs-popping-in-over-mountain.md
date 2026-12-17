---
id: T-039
title: Shrubs popping in over the Mountain
lane: far
sections: [4A, 4B, 4C]
priority: 1
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive over the Mountain
updated: 2026-12-17
---

## Objective

Chris, 17 Dec: "Too much popping in of shrubs over the mountain." He said the same after 0.19.2, and the fix then was not enough.

## Start from

- Moor plants are drawn to 80, 140 or 240 m by size (`docs/performance.md`, `docs/scenery.md` "Pop-in fix"; `pipeline/scenery.py` `_moor_cover_v2`, shared with the edge lane: agree the edit)
- There is frame rate to spend: the lowest 1 % low from 44 to 55.6 km is 157 (`docs/sections.md`)
- Ways: longer reach, a cheap far level, or ground texture that already shows the plants beyond their reach

## Acceptance

- [ ] No plant taller than 0.3 m appears nearer than 300 m on an open slope, worked out from the draw distances
- [ ] 1 % low over the Mountain stays above 130
- [ ] Validated by: Chris's drive over the Mountain

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
