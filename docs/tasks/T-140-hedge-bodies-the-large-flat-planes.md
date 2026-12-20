---
id: T-140
title: Hedge bodies - the large flat planes left on uncut hedges below the crown, clipped slabs, the faceted bank ends
lane: edge
sections: [all]
priority: 1
status: merged
depends: []
owner:
branch: hedge-bodies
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
- **First, two plain faults** (from T-138's sheets, 20 Dec): a large black rectangle in the left bank at about 44,301 (a
  dark quad on the bank face beside the road; trace and remove it); the wall at 53,469 L (`Walls_213`, `Walls_215`) drawn
  11-15 m back with its top 3-4 m above the road where the 2023 film shows it nearer and lower. Also dark wall faces under
  150 m seen from far ahead (`Walls_007` on the skyline at 44,810 L, two lines at 41,500, a segment at 55,000): T-138's
  `pipeline/far_walls.py` softens only walls beyond 150 m.
- Left by T-136: the survey's tree row 55,795-55,963 R drawn 7-12 m tall where the films show 3-5 m wind-bent hawthorns;
  the slim conifers at 40,680 L (source not found); continuous gorse belts on bank tops (41,617 L, 55,010); the rough
  verge at 18,265 L; the verge crest hiding the valley at 44,301 R from a 1.2 m eye.
- Budget: leaf overdraw at 59,700 is the lap's highest (T-133 added 0.36 %); nothing may make it worse.

## Acceptance

- Before and after beside both films at eye 1.2 m and 0.9 m at ten of the stations above: no flat plane wider than about
  1.5 m on an uncut hedge's face, no pale slashes, clipped hedges with a clean but not ruler-straight top.
- Triangles, objects and leaf overdraw at 2,000, 13,500 and 59,700 not worse. Film check heights not worse.
- Behind switches, on. Full tests pass.

## Log
- 2026-12-20: claimed by hedge-bodies (Opus agent)
- 2026-12-20: released: Handed back at e8e7796; merged at the commit below; steps 3 and 4 not started on Chris's word
- 2026-12-20: merged. Step 1 (wall_faults_t140 - peat foot 44,301 L, wall 53,469 L, mid walls) fixed in renders. Step 2 (hedge_bodies_t140) changes only 19,010 L visibly - acceptance for hedge bodies NOT met; what is left is tone and survey rows calling wild hedges clipped (22,300 L, 57,025 R); follow-up needed. Full tests pass on the merge
