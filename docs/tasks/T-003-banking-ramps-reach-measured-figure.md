---
id: T-003
title: Banking ramps that reach the measured figure
lane: road
sections: [1C, 2A, 2B, 3B, 4A, 4B, 4C, 4D]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: built against measured, then Chris's drive at Creg-ny-Baa, Windy Corner, Brandish and Hillberry
updated: 2026-12-17
---

## Objective

The tilt ramps inside each bend, so its mean is 64 % of the measured figure (median of 25). Start the ramp before the bend so the measured span carries the figure.

## Start from

- `docs/reviews/review-v0.36.0.md` 2.2 and plan item 4; `docs/car-run-20261216.md`
- `data/crossfall_bends_20261216.csv`, `road.crossfall_bends` in `config/course.yaml`, `pipeline/road_crossfall.py`
- Rate limit 0.15 %/m. Neighbouring bends with opposite tilt need a shared ramp

## Acceptance

- [ ] Mean tilt over each measured span within 10 % of the figure, or the bend is listed with the reason
- [ ] No step in the road; paint, verges and kerbs follow (`tools/road_clear_check.py`)
- [ ] Reason written in `docs/windows-findings.md`; a switch restores 0.36.0
- [ ] Validated by: built against measured, then Chris's drive at Creg-ny-Baa, Windy Corner, Brandish and Hillberry

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: lowered to priority 3. Chris, 17 Dec: "the track felt very good after our recent modelling work", nothing immediate to do on the road itself
