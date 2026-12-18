---
id: T-002
title: Frame rate at 2.0-2.5 km and 13-14 km
lane: edge
sections: [1A, 2A]
priority: 1
status: ready
depends: [T-015]
owner:
branch:
needs_chris:
validated_by: fps run in the game
updated: 2026-12-18
---

## Objective

Bring the two stretches under the 110 fps floor (1 % low, test PC, Full) back over it without a visible loss. 0.36.0 on 17 Dec, MEASURED: 13.5-14.0 km 93 (0.35.1: 83), 13.0-13.5 km 106 (121), 2.0-2.5 km 95 (101), 57.5-58.0 km 108.

## Start from

- `out/capture/drive_20261217_1952_20261217_1952/fps_by_km.csv` against `out/capture/fps_full_20261215_2000`
- 13-14 km is fill-bound: `fill_rate.deep_crowns` at 45 m, then `near_clusters` (`config/course.yaml`, `docs/performance.md`)
- 2,250 m has the most triangles (1,410,714): take `card_hull` off TreesFar (about -35k), bring stone copings to LOD1 nearer (about -40 to -60k), `docs/reviews/review-v0.36.0.md` 3
- `pipeline/trees.py`, `pipeline/scenery.py`, `tools/view_budget.py`, `tools/alpha_cost.py`

## Acceptance

- [ ] Worst view at or under 1.35 M triangles; fill at 13,850 m lower than 0.36.0 (`tools/alpha_cost.py`)
- [ ] Offline renders at 2,250 and 13,850 m beside 0.36.0 show no visible loss
- [ ] In the game: 1 % low of 110 or more in every 500 m of 2-3 km and 13-14.5 km
- [ ] Validated by: fps run in the game

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: after T-015: the tree remodel changes the same triangles and fill, so tune once. Still pass or fail before any release
- 2026-12-18: ready. 18 Dec: leaf area at 13,850 m is 14.12 screens in 0.38.0 (0.37.0 12.96, 0.36.0 21.50, which ran at 93 fps); the cause is the woods reshuffling between builds (T-065), not the conifers (T-060). Three levers measured in T-060, together -0.59 screens. The draw budget overstated ground in every build; the game draws it to 3 km only (T-059).
