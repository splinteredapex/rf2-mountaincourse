---
id: T-082
title: 'Ballacraine: race barriers sunk into the ground'
lane: objects
sections: [1C]
priority: 2
status: checked
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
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
- 2026-12-18: merged. On grip-and-events (coordinator, 18 Dec). Cause MEASURED in 0.39.1 with tools/feet_on_pad.py - the ground model under a junction pad lies 0.28 m below the tarmac (level.sink_m) and barriers took their feet from it; Ballacraine's yellow barriers 12,246-12,277 stood 0.11-0.40 m into the pad (median 0.29). Lap-wide 7 of 66 RaceDay objects on tarmac, 12 of 28 Furniture, 2 of 4 Signs, 1 of 4 Poles had feet more than 5 cm low. Fix - scenery.junction_layouts.barriers_on_pads (on) - race barriers, crowd barriers and sign posts on a pad stand on it (Layouts.stand, scenery.OnPads). Not covered - Furniture and Poles placed by the scenery rules (12 and 1 low), and barriers on plain side-road ribbons that float 0.05-0.2 m (15,449-15,483 median +0.21). To measure on the lap build - feet within 3 cm at the six layouts.
- 2026-12-19: checked. 0.40.0 - feet_on_pad at Ballacraine - yellow barriers median -0.25 and -0.29 m in 0.39.1, +0.01 and -0.02 m here
