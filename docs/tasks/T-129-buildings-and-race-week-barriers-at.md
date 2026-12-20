---
id: T-129
title: Buildings and race-week barriers at the QA's stations - Glen Vine, Rhencullen, Sulby, Ballaugh, the air fences' print and ends
lane: objects
sections: [all]
priority: 2
status: in-progress
depends: []
owner: objects-qa (Opus agent)
branch: objects-qa
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

The QA of lap 0.40.20 (`docs/reviews/qa-lap-v0.40.20.md`, objects actions 1 to 3). Buildings: Glen Vine's cottages
(6,612 R: a plain two-storey white terrace where the films show low whitewashed cottages with big chimney stacks),
the sky-blue house and picket fence at Rhencullen (23,928 R: a dark slate terrace and white cottages), Sulby's
bungalow colour and roof (32,080), the cream house at the road edge leaving Ballaugh (28,003), the white box in the
field at 7,636 L (`fd2a6568`), the houses too close at Snugborough (3,750). Race-week barriers in the right form: the
air fence at Gorse Lea drawn as a plain rust slab and past its 2023 end (11,458-11,594), Churchtown's air fence
(35,133), Ballaspur's run (12,580), Greeba Castle's blue fence texture (9,650), the Creg's boards (55,380). Stray
objects: lone blocks and cubes at 22,860, 26,984, 60,599, the green box on the hedge top at 32,950, the grey panel by
the Swan (38,140), the bench and grit bin at 37,171, the bush and sign in place of the green hut at 54,640.

## Start from

- T-123's log (what round 3 left), `data/building_fronts.csv`, `pipeline/film_buildings.py`, `pipeline/raceday.py`,
  `config/dressing.yaml` `race_day` (rows pinned by line: append), `docs/race-dressing.md`.
- Sheets `work/qa_lap/sheets/<station>.jpg`; both films at the seconds the report gives.

## Acceptance

- Each place on a before/after sheet beside both films; SEEN and ESTIMATED marked in the data notes.
- Switches on, false = as lap 0.40.21. Objects and triangles of the worst view within budget. Full tests pass.

## Log
- 2026-12-20: claimed by objects-qa (Opus agent)
