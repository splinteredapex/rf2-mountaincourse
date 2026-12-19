---
id: T-091
title: Hedges round 4 - bushes with their own form on the narrow roads, the foot seam, tops kept off the edge line
lane: edge
sections: [all]
priority: 1
status: in-progress
depends: []
owner: hedges-r4 (Opus agent)
branch: hedges-r4
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, driving 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". Round 3 (T-063, in
0.40.0) pushed the old 2 m points of each hedge in and out; the review of 0.40.0 found that this does not yet answer
him on the narrow roads. SEEN in offline renders of 0.40.0 (`work/review_v0.40.0/reviewer/`): the bushes are big faceted
lumps with straight ridges (`v_33300.png`, `v_18500.png`); 9,590 R is still a smooth slab (`v_9590.png`); the Nook lane
at 59,580 L has a level seam between bank and hedge (`v_59580.png`). The hedge triangles did not change (562,834
against 563,318). MEASURED from the OBJs: hedge tops lean 0.16-0.27 m over the edge line, 0.7-2.5 m up, at 9,594 R
and 32,704-34,324 R (worst 0.27 m at 34,106). Kerrowmoar 32,900-33,050 R measures 1.3-1.4 m where the film says 2.75 m
(`height_misses.csv`; it may be the check reading the leaning top).

Do: (1) the road face of an uncut hedge as rounded bushes with their own form (shells or leaf clusters on a hidden
core, about 1 m apart), not displaced 2 m points; (2) the foot seam hidden under growth on every bank, the Nook lane
first; (3) leaves within 0.1 m of the edge line where the road is under 7.5 m wide; (4) settle Kerrowmoar's height
against the 2023 frames. Wait for Chris's verdict on round 3 in the drive of 0.40.1 before the big change in (1) if he
has driven by then; (2) to (4) do not depend on it.

## Start from

`docs/hedges.md` (rounds 1 to 3); `pipeline/hedges_r3.py`, `pipeline/scenery.py` `_wall`; `config/course.yaml`
`scenery.hedges_r3`; `docs/reviews/review-v0.40.0.md` section 3; the 2022 car film and the 2023 onboard at 9,590,
18,500, 33,300 and 59,580. Collision: `config/track.yaml` `collision.hedge_leaf_inset_m`.

## Acceptance

- Sheets at 9,590, 18,500, 33,300 and 59,580: film frame beside render, before and after
- `Hedges` triangles in the worst view and alpha cover at the five standard places not up by more than 2 %
- A test that no hedge vertex is more than 0.1 m inside the edge line where the road is under 7.5 m wide
- Film check `height_misses` at 32,900-33,050 R cleared or explained
- Validated by: Chris's drive

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.0 (plan items 2 and 4)
- 2026-12-19: claimed by hedges-r4 (Opus agent)
