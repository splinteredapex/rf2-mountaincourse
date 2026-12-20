---
id: T-120
title: Roofs drawn by rule - slate and tile shares as the films show
lane: objects
sections: [all]
priority: 2
status: checked
depends: []
owner:
branch: roofs-rule
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Where neither a film row nor the map names a roof, a rule picks it (`pipeline/styles.py`, about line 515: slate 5,
grey tile 2, brown tile 2, red tile 1). T-117 counted 321 tiled roofs on the lap that come from that rule (105 with
the wall from the rule too, 216 with a film wall and the rule's roof), 140 of them within 25 m of the edge. Manx
roofs are mostly grey slate; tiles belong to particular streets of 20th-century houses. Set the rule's shares, by
kind of building and place, from what the films show, so no stretch reads as a street of orange roofs it is not.

## Start from

`pipeline/styles.py` (the roof pick), `pipeline/house_types.py`, `pipeline/film_buildings.py`,
`data/building_fronts.csv`, a lap backup's `buildings.csv` and `film_styled_buildings.csv`; T-117's count in
`docs/windows-findings.md` (20 Dec, T-117). Sample the rule-tiled roofs nearest the road against two films each.

## Acceptance

- A sample of at least 60 rule-tiled roofs within 25 m of the edge read in the films (station, side, film, time,
  what the roof is), SEEN marked; the rule's shares set from it, by kind and by town or country, behind a switch
  that ships on (false restores today's pick); film rows and hand rows untouched.
- Where the films show a run of roofs (a terrace, an estate), rows appended to `data/building_fronts.csv`.
- Before and after counts of roofs by look, lap-wide and within 25 m; sheets at five places; tests; no change in
  triangles or objects.

## Log
- 2026-12-20: claimed by roofs-rule (Opus agent)
- 2026-12-20: released: Handed back (302a089) - roof_rule_t120 (44 rule-tiled roofs read in films, 10 really tiled; tiled rule roofs 410 to 196 lap-wide, 182 to 87 within 25 m; Ramsey edge zone tiled), qa_buildings_t120 (QA actions 1-19 and 23-34), barn_fix_t120 (25 barns become houses). Left - actions 20 21 22 29 31 35 36 37 (low confidence), the film-row-copies-a-neighbour fault, tile_red too orange (T-123)
- 2026-12-20: merged. Merged 363963b (1,136 tests pass, 6 skipped). Built as the lap after 0.40.20. Render 58700 58377 38950 46170 47468 50792 54251 30719 42039 35371 54590. Check on the lap that no shelter is drawn twice (glazed_hut registers as a marshals' hut)
- 2026-12-20: checked. In lap 0.40.21 (built 05.47-06.59 from 20cb768) - stats and renders read, docs/changes/CHANGES_v0.40.21.md
