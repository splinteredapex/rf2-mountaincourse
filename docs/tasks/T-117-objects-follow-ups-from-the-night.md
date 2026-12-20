---
id: T-117
title: Objects follow-ups from the night of 19-20 Dec - Bishopscourt's post box and pier, Hailwood's sentry box, roofs at Crosby, the filling station at Bray Hill
lane: objects
sections: [1A,1B,2C,3A,4B,4D]
priority: 2
status: checked
depends: []
owner:
branch: objects-fixes
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Small faults in the objects lane found on the laps and sheets of 19 and 20 Dec, each to be read in the films first:
1. Bishopscourt: the post box stands free at about 25,200 L; the films show it set in the wall's pier.
2. Bishopscourt Glen, 25,350 R: a stone wall-end pier stands close beside the cream glen piers (lap 0.40.17 render).
3. Hailwood's Height: the sentry box is drawn at 50,532 L; the film reads about 50,570.
4. Bedstead: the `film_scaffold` row at 59,135 L is probably the footbridge's stairs.
5. Glen Tramman 35,075 R: a marshals' hut not confirmed (one film). The air fence at 36,615-36,656 L: the 2023 frame at
   742.4 s shows hedge to the kerb.
6. Crosby, 7,560: roofs drawn orange-brown where the films show grey slate (T-115 round 2's sheet).
7. Bray Hill, 400 R: the filling station (red canopy and forecourt in both films) is drawn as a cream box with an
   orange totem (T-115 round 1's sheet).
8. A few woodland-edge scrub cards at 35,790 from `dressing.py`.

## Start from

- `docs/landmarks/bishopscourt.md`, `docs/race-dressing.md`, `config/landmarks.yaml`, `config/dressing.yaml` (rows pinned
  by line inside `race_day`: append only), `pipeline/landmark_models.py`, `pipeline/styles.py`, `pipeline/house_types.py`.
- Sheets: `work/bld_photo/sheets/sheet_400.jpg`, `work/bld_photo2/sheets2/sheet_7560.jpg`; lap renders
  `work/review_builds/v0.40.17/` and `v0.40.18/`.

## Acceptance

- Each item read in two films where two show it (SEEN with film and time), fixed, left with the reason, or handed on.
- Each change behind a switch; off restores the lap before it. Section-build sheets beside the films.
- Triangles and objects reported; tests pass.

## Log
- 2026-12-20: claimed by objects-fixes (Opus agent)
- 2026-12-20: released: Handed back (e711018) - Bray Hill EVF, Crosby roofs, Glen Tramman store, Milntown sheeting, Bedstead scaffold, the 11th Milestone outline, the Victory Cafe's neighbour. Left - Bishopscourt post box and Bray's brick wall (edge lane briefs), Hailwood's sentry box right as drawn, K tree field cards (far lane, T-121)
- 2026-12-20: merged. Merged a792c91 (1,119 tests pass, 6 skipped). Built as the lap after 0.40.20. Render 375 395 7530 25185 35050 36570 59105 18330 49470
- 2026-12-20: checked. In lap 0.40.21 (built 05.47-06.59 from 20cb768) - stats and renders read, docs/changes/CHANGES_v0.40.21.md
