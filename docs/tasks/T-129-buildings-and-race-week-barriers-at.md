---
id: T-129
title: Buildings and race-week barriers at the QA's stations - Glen Vine, Rhencullen, Sulby, Ballaugh, the air fences' print and ends
lane: objects
sections: [all]
priority: 2
status: checked
depends: []
owner:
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
- 2026-12-20: released: Handed back (objects-qa f81c959, merged 81310f6; its suite 1,177 passed) - scenery.qa_buildings_t129 (Glen Vine's four cottages 1.5 storeys in white render and slate, the green steel store at 7,636 L, Sulby's beige bungalow under brown tile), race_day.t129 (Gorse Lea's air fence a 1.1 m cushion ending at 11,539, the Harrison row 11,540-11,594 dropped as the same fence 50 m late; Kate's green cabin dropped, in neither film), pieces_t129 (Milntown's bench and blue grit bin, both real), air_fence_print_t129. Not changed, with film evidence - Rhencullen's house is blue in 2023 and white in 2022; Ballaugh's house stands 3 m from the edge; Snugborough's houses at map distance (trees in front are the edge lane's); Churchtown's blocks the right form. Coordinator - the printed lettering spells nothing and reads as nonsense words in the render at 11,500, so texture_budget.items.air_fence_print_t129 is OFF (plain red cushion) until real lettering is drawn; a card for Chris. The surfaces.yaml line (air_fence_print_red collides soft) is accepted. Three is-last tests loosened by the session, checked. Left - Ballaspur 12,580, Greeba 9,650, the Creg 55,380, the Swan panel 38,140. Briefs - edge - Rhencullen's low wall with railings, Glen Vine's fence and conifers, Snugborough's garden trees, the wall stub 22,860 L, cube 26,984 R, hedge block 32,950 R, pillar 60,599 R; platform - barrier_red_white's white reads grey
- 2026-12-20: merged. Full suite to run. For lap 0.40.22
- 2026-12-20: merged. Full suite on 6b41442 - 1,198 passed, 6 skipped
- 2026-12-20: merged. Chris, 20 Dec 07.35 (card) - the Gorse Lea air fence stays plain red for now
- 2026-12-20: checked. Built in lap 0.40.22; read in compare.log and renders; not exported
