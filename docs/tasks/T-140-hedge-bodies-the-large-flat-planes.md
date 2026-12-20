---
id: T-140
title: Hedge bodies - the large flat planes left on uncut hedges below the crown, clipped slabs, the faceted bank ends
lane: edge
sections: [all]
priority: 1
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

T-133 took the pale pyramids off the hedge tops, but the hedge bodies below the crown still show large flat planes and
blocks (the coordinator's and the session's read of `work/hedge_forms/sheets/`): Chris's "hedges look too blocky" of
18 Dec and the QA's most repeated fault (12 of 60 stations in round 2). Make an uncut hedge's face read as foliage with
depth, and a clipped hedge as a clipped hedge, not a slab.

## Start from

- `docs/hedges.md` "T-133" (what drew the pyramids; the switches of `scenery.hedge_forms_t133`), `pipeline/hedge_bushes.py`.
- Left by T-133: non-shaggy uncut hedges get no crown sprays and their bulges show as big planes (19,010 L, 10,640 L:
  sprays cost overdraw, or shallower bulges); the dark soft band half way up at 33,300 R (the face-spray texture); clipped
  walls at 32,950 R and 58,360 L; the faceted near end and sod-bank mound at 56,300 L; spray "shelves" at 3,750 R.
- The QA round 2 stations were not rendered by T-133: 1105, 3210, 6071, 8130, 18265, 19325, 22300, 24324, 33532, 34624,
  36661, 60234 (lumps) and 5190 L, 10145 R, 17160 R, 25475 L, 28512 L, 57025 R (flat walls, pale slashes).
- From lap 0.40.23's renders: regular rows of tufts on the wide verge at 3,100 L; lilac blotches on the tall bank at
  14,400 L (bank ground).
- Budget: leaf overdraw at 59,700 is the lap's highest (T-133 added 0.36 %); nothing may make it worse.

## Acceptance

- Before and after beside both films at eye 1.2 m and 0.9 m at ten of the stations above: no flat plane wider than about
  1.5 m on an uncut hedge's face, no pale slashes, clipped hedges with a clean but not ruler-straight top.
- Triangles, objects and leaf overdraw at 2,000, 13,500 and 59,700 not worse. Film check heights not worse.
- Behind switches, on. Full tests pass.

## Log
