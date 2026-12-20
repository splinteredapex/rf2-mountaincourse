---
id: T-120
title: Roofs drawn by rule - slate and tile shares as the films show
lane: objects
sections: [all]
priority: 2
status: in-progress
depends: []
owner: roofs-rule (Opus agent)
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
