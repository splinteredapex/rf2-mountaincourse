---
id: T-058
title: 'Hedges round 2: bank plants, tall hedge heights, garden shrubs, wrong edges seen in the sheets'
lane: edge
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: hedges-2
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-18
---

## Objective

Round 1 (T-014) gave hedges crowned tops, deeper faces and square clipped ends at no cost. What it left, from its own fault list (`docs/hedges.md`) and the coordinator's look at its sheets: plants on banks are single cards that read as stickers; tall farm hedges are too low; there are no garden shrubs; overgrown hedges with trees in them (Ballahutchin 5,150 R) are an olive mound where the films show a tall lush hedge.

## Start from

- `docs/hedges.md` faults 4 to 6 and "what is left"; sheets `work/hedges_t014/sheets/` (private)
- SEEN by the coordinator in `s_18470.jpg` (Handley's, 18,470 m L): the films show a low grass bank and an open view over the valley; the model has a dark flat-topped block and a large tree. Check the survey rows there
- SEEN in the same sheet: the verge renders ochre-brown on both sides where both films have green grass (vertex colour drift or the verge material; compare the review's note on the moor verge)
- Fill rate is the limit: 2.0-2.5 km and 13-14 km are short of the fps floor (T-002)

## Acceptance

- [ ] Renders at 10 places beside the film, three screens
- [ ] Fill rate and triangles no higher than the build before in the six worst views
- [ ] One switch per feature
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-18: opened by the coordinator when T-014 round 1 was merged
- 2026-12-18: claimed by hedges 2 agent
- 2026-12-18: merged. Merged by the coordinator (18 Dec 06:20, after the 0.38.0 build: goes into the build after). Switch scenery.hedges_r2 (each part switchable; false = round 1). Sheets work/hedges2_t058/s_*.jpg checked: 18,470 m a clear step (left open grass with the hedge from 18,545, the verge green, the right hedge 3 m); 5,150 m and 200 m little change (garden shrubs read as small green cones: worth a better shape in a later round). Six worst views all slightly lower in fill and triangles; Bray Hill +2 % fill. The verge below the moor line is now driven as grass, not rough grass: reason in docs/windows-findings.md. Open: ivy-clad banks such as 24,810 R not raised; 15,875 L note to check; hedge faces still a plain mass. Tests 512 pass.
- 2026-12-18: checked. 18 Dec, coordinator. In builds 0.39.0 and 0.39.1 (not exported). Checks pass, see docs/changes/CHANGES_v0.39.0.md, CHANGES_v0.39.1.md and docs/reviews/review-v0.39.0.md. Not seen in the game.
- 2026-12-18: checked. Chris's drive of 0.39.1, 18 Dec - 'Hedges generally look too blocky and underdeveloped, especially Vs road'. Not validated. Follow-up T-063.
