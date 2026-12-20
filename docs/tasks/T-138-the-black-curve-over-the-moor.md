---
id: T-138
title: The black curve over the moor at 44,300-44,810 and the yellow-orange field at 52,839
lane: far
sections: [4A,4B]
priority: 2
status: merged
depends: []
owner:
branch: far-colours
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Two things on the Mountain that both QA rounds saw and nobody has traced: a black curve across the moor seen from 44,301
and 44,810, and a yellow-orange field at 52,839. Find what draws each and put it right. Also carried here: the wall drawn
4-8 m back at 53,469 L and the far valley's drop at 44,301 (round 1).

## Start from

- `docs/reviews/qa-lap-v0.40.21.md` (QA round 2, lap 0.40.21, eye 1.2 m; sheets `work/qa_lap2/sheets/`) and `docs/reviews/qa-lap-v0.40.20.md`.
- After T-134 (the same lane). Likely a far-land seam, a road or stream polygon, or a field colour class.

## Acceptance

- Each traced to its generator and fixed or explained, with a render before and after at eye 1.2 m.
- Full tests pass.

## Log
- 2026-12-20: ready. Traced by mountain-verges-3 - the black curve is Walls_181_wall_moor (and 183, 185), a mapped hill wall 400-1,400 m away drawn black, edge lane shared wall code; the orange field is the far land's May 2025 image, wants a hue clamp in pipeline/farland.py
- 2026-12-20: claimed by far-colours (Opus agent)
- 2026-12-20: released: Handed back at d928282; far-land fields out of season mapped to June greens, far hill walls no longer black
- 2026-12-20: merged. Merged as 04ebf1e; full suite passed with it
