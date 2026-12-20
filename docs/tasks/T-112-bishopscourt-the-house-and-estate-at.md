---
id: T-112
title: Bishopscourt - the house and estate at the roadside, about 25,300-25,600 m
lane: objects
sections: [2C]
priority: 1
status: checked
depends: []
owner:
branch: bishopscourt
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-20
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "famous house missing on way to Ramsey"; 19 Dec, 22:30, with a map screenshot
(observation only): "the famous house/estate i was referring to was at Bishopscourt Glen". Bishopscourt, the former
bishop's palace, stands close to the road on the left between Kirk Michael and Ballaugh, with the glen on the right.
Lap 0.40.14 at 25,300-25,400 m shows a wooded lane, a stone wall on the left, a black-and-white kerb and a timber
building on the right: nothing reads as the house. `config/landmarks.yaml` has "Bishopscourt" only as a generic
`church` style with an ESTIMATED castellated tower. Build the house and its roadside as the films show them: the
house's road-facing ranges, tower and chapel, the boundary wall, gate piers and lodge, the estate trees.

## Start from

- `config/landmarks.yaml` "Bishopscourt"; `data/film_anchors.csv` (2022 car film 1,471.9 s = 25,370, "stone gate piers
  on the right abeam"); `data/roadside_survey.csv` and `data/building_fronts.csv` rows 25,200-25,700; the map footprints.
- Films: 2022 car about 1,462-1,485 s, 2023 onboard, the 2025 360 lap (look left), Harrison, Hickman 2023, Higgins.
- The method of `docs/landmarks/` (the Raven, Sulby crossroads): blocks in the footprint's frame, per-face openings.

## Acceptance

- [ ] The house visible from the road where the films show it, its main ranges, tower and chapel recognisable; SEEN and ESTIMATED marked
- [ ] Boundary wall, gate piers, lodge and estate trees as the films, per side
- [ ] Renders at three stations beside the film frames; switches restore the base lap; triangles and alpha reported
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-19: opened by the coordinator. Chris named the house (it had been deferred since 19 Dec morning)
- 2026-12-19: claimed by bishopscourt (Opus agent)
- 2026-12-19: released: merged (bishopscourt 935f5d5, 1,022 tests) - switches scenery.bishopscourt_t112 (the pale grey castellated house, tower and stone chapel in the mapped footprint 25,238-25,282 L, 35 m back; Higgins 2016 573.9 s is the only film without scaffolding), bishopscourt_grounds_t112 (lawn cleared, three specimen trees), bishopscourt_glen_gate_t112 (cream piers 25,367 R). Section - road identical, scenery -3,599 triangles, alpha down 0.6 to 1.7 screens. Heights, battlements and window counts ESTIMATED. Left for the edge lane (sent to T-049) - brown slab for a post-and-rail fence 25,170-25,200 L, the wall 1.3 m where the films show 0.9 m, the open apron at 25,343-25,386 R. Left objects - the post box set in the wall's pier at 25,200 L. Lap 0.40.17 renders 25,190, 25,210, 25,235, 25,270, 25,350
- 2026-12-20: checked. lap 0.40.17 - the house over the wall at 25,190, the glen piers at 25,350 (a wall-end pier close beside them). Six film-check cells read the stale 2023 rows (T-069). Waits for the drive
