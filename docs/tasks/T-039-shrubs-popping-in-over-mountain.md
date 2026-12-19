---
id: T-039
title: Shrubs popping in over the Mountain
lane: far
sections: [4A, 4B, 4C]
priority: 1
status: dropped
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive over the Mountain
updated: 2026-12-18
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
- 2026-12-18: merged. Merged e15236a with T-029. Moor plants drawn to 400-460 m (were 80-240 m) with a one-card far level; tools/popin_check.py on the built section: nearest switch-in ahead 311 m (0.36.0: 48 m); plant triangles changing per 10 m, 95th percentile, 750 (was 2,352). Cost: plant triangles in view mean 18,669 (was 13,713), objects 84 (was 30). Verge tufts (edge lane) still drawn to 100 m; most are under 0.3 m. Open: 1 % low over the Mountain above 130, and Chris's drive
- 2026-12-18: checked. In lap build 0.37.0 (18 Dec, not exported): tests 457, pre-flight 0, film check 97.3 / 88.4 / 20, reviewed in docs/reviews/review-v0.37.0.md. Not validated: needs Chris's drive.
- 2026-12-18: dropped. Chris's drive of 0.39.1, 18 Dec - 'Remove shrubs over the mountains they're popping in too much and not adding much value'. The longer draw distance did not carry it. Replaced by T-076 (remove them over the Mountain; pop-in on the rest of the lap).
