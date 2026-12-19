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
updated: 2026-12-19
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
- 2026-12-18: review-v0.39.0 plan 2. On the next fps run measure first 2.0-2.5 km and 13.5-14.0 km, then 37.5-40.5 km and the Nook lane 59.5-60.0 km, then again at 2.0-2.5 km with TreesNear cut to 200 m. Leaf area in 0.39.0 (screens). 2,250 m 11.88, 13,500 m 14.16, 13,850 m 13.33, 59,700 m 17.14 (the A18 there was 18.53 and 0.36.0 held 116 fps). The budget count now matches what the exporter writes. It does not count shadow passes or three screens drawn separately.
- 2026-12-18: ready. Chris's drive of 0.39.1, 18 Dec, fps on the test PC (out/capture/drive_20261218_2056_20261218_2056/fps_report.md) - lap 238 avg, 1 % low 144 (0.36.0 - 225, 140). 13.5-14.0 km now 112 (was 93) and 13.0-13.5 km 112 (106) - PASS. 2.0-2.5 km 99 (was 95) - still SHORT, the only half-kilometre under 110. Next lowest - 34.5-35 and 35.5-36 km at 111. So the work left is 2.0-2.5 km (leaf area 11.0 screens at 2,250 m), and T-074 must not raise it.
- 2026-12-19: review-v0.40.0 plan 1 - on the drive of 0.40.1 capture fps for the lap, then 2.0-2.5 km again with TreesNear at 200 m and with FarHedges at 1500, so the near-tree and far-hedge costs are measured; 0.40.0 carries 2.2 % more triangles there (1,033,079 and 728 objects)
- 2026-12-19: ready. review-v0.40.4 (finding 9, plan 1) - 2.0-2.5 km is probably NOT limited by leaf overdraw - leaf cover there is 7.8-10.3 screens, below 13,500 m (14.5) and 59,700 m (17.5), which ran faster in 0.39.1. It has the most objects and shadow casters - 819 drawn and 105 casting at 2,250 against 608 and 62 at 13,720. First measurement on the next drive - Shadows at Chris's setting against Low over 2.0-2.5 km (this also answers the slats, T-092), then TreesNear at 200 m and FarHedges at 1,500 m. Until then, count shadow casters per view as a build check
