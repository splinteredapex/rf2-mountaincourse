---
id: T-082
title: 'Ballacraine: race barriers sunk into the ground'
lane: objects
sections: [1C]
priority: 2
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive
updated: 2026-12-18
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Barriers are sunk into ground at ballacraine junction". The race barriers moved with T-056 (`race_day.mouth_fixes`) and now stand on the junction's new pad (T-009): they take their height from the old ground, not the pad.

## Start from

- `pipeline/raceday.py`, `config/dressing.yaml` `race_day.mouth_fixes`; `pipeline/junction_layouts.py` (the pad's own heights)
- Check the other five junction pads for the same fault

## Acceptance

- [ ] Every barrier at the six junction layouts stands on the surface under it (foot within 3 cm), measured on a lap build
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
