---
id: T-021
title: Waves of 9-26 m, and short crests about a fifth too strong
lane: road
sections: [all]
priority: 3
status: ready
depends: [T-020]
owner:
branch:
needs_chris:
validated_by: a held-out pass of the recordings
updated: 2026-12-17
---

## Objective

The lanes agree lap-wide on the waves between the 29 bumps (r 0.79), but they are not read. The profile's own short crests are about a fifth too strong, because the car's response is not divided out.

## Start from

- `docs/windows-findings.md`, 17 Dec "0.36.0 built and reviewed"; `tools/car_run_shape.py`, `tools/car_run_bumps.py`

## Acceptance

- [ ] One lane predicts the other's 9-26 m waves on held-out stretches
- [ ] Built against measured 0.9-1.1 in the 8-30 m band, lap-wide
- [ ] Validated by: a held-out pass of the recordings

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: stays at priority 3. Chris, 17 Dec: "the track felt very good after our recent modelling work", nothing immediate to do on the road itself
