---
id: T-119
title: QA - map buildings drawn by rule, checked against the films
lane: platform
sections: [all]
priority: 2
status: merged
depends: []
owner:
branch: qa-buildings
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

A read-only QA pass (it writes only its report). Lap 0.40.19 showed two buildings no film shows, found by chance in
ten renders: a grey pebble-dash outbuilding behind the 11th Milestone's wall (18,340 R, the green store drawn twice)
and a cream two-storey house beside the Victory Cafe (49,470 R). Both are map outlines dressed by rule. Find the
rest: every building the model draws near the road from the map alone, where the films show none or something else.

## Start from

`out/backup/build_lap_v0.40.19/buildings.csv` (source column: `rule` means no film row styled it),
`data/marshal_huts.csv`, `config/landmarks.yaml`, `data/roadside_survey.csv`; the films through
`tools/film_survey.py` `Alignment(film).time_at(station)` (observation only). The Mountain (39,300-55,000) first,
then the rule buildings nearest the road in open country.

## Acceptance

- `docs/reviews/qa-buildings-v0.40.19.md`: one row per building checked (station, side, set-back, what is drawn,
  what each film shows with its time, verdict keep / leave out / restyle, confidence), SEEN and ESTIMATED marked,
  ranked by how much it shows from the driver's eye; the method and what was not checked.
- The verdicts become objects-lane work (a follow-up task or T-117), not edits by the QA session.

## Log
- 2026-12-20: claimed by qa-buildings (Opus agent)
- 2026-12-20: released: Report handed back (4eee351) - 107 map outlines checked against three films, 43 drawn wrong (13 high confidence), 41 right, 21 hidden. 37 numbered actions for the objects lane
- 2026-12-20: merged. Merged (docs only; quick tests pass). Report docs/reviews/qa-buildings-v0.40.19.md. Its actions go to T-120's session as a second part
