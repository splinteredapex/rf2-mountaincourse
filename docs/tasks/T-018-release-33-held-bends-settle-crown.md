---
id: T-018
title: Release the 33 held bends and settle the crown
lane: road
sections: [all]
priority: 3
status: blocked
depends: []
owner:
branch:
needs_chris: 'Record: slow circles in an empty car park, and parked in both headings'
validated_by: a second recording, then Chris's drive
updated: 2026-12-17
---

## Objective

33 bends were measured but not built, because the car's body roll is not pinned. Circles in a car park and parked readings pin it. They also settle Selborne Drive (0.46 % built, 3.6-3.9 % measured).

## Start from

- `docs/car-run-20261216.md` "What to record next"; `docs/crossfall.md` (gates); `docs/capture-guide.md`
- Desk work that can be done first: read circle and parked recordings in `tools/car_run_crossfall.py`; fix the half-lap wrap in `tools/car_run_compare.py` and `tools/car_run_report.py`

## Acceptance

- [ ] Body roll as a figure with an error
- [ ] Each held bend built, or kept held with the reason
- [ ] Reason in `docs/windows-findings.md`
- [ ] Validated by: a second recording, then Chris's drive

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: blocked. Waits for the recordings; the desk work can be split off as its own task
- 2026-12-17: lowered to priority 3. Chris, 17 Dec: "the track felt very good after our recent modelling work", nothing immediate to do on the road itself
