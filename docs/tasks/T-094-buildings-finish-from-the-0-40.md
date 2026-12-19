---
id: T-094
title: Buildings finish from the 0.40.0 review - Ramsey school's range, the Black Dub's sheeted building, the Crosby corner, the pier at 38,859
lane: objects
sections: [1B,2A,3B]
priority: 2
status: checked
depends: []
owner:
branch: objects-off-roads
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

What the review of 0.40.0 found left over on the buildings Chris named (T-086, T-045):
- **Ramsey Grammar School, 37,700:** the long range is a bright, even red-brick block, more prominent than the film's
  low brown-buff range; the corner has a white rubble wall where the film shows a dark pier and a hedge
  (`work/buildings_r2_t086/school/sheet_school_small.jpg`).
- **The Black Dub, 14,500 R:** the film's grey sheeted building with its own board is a dark stepped stand in the model.
- **The Crosby, 7,650 R:** a stone stub stands alone on the grass at the side road's corner (in 0.39.1 too); the grey
  palisade has 14 vertices on the side road's tarmac at 7,665 (`walls_on_pad.py`).
- **38,859 L:** a rubble pier taller than the grey rendered wall it ends (`work/review_v0.40.0/reviewer/v_38859.png`);
  19,995 L is the other pier `lone_piers.py` still lists.
- **A pale grey curved roof-like shape** behind the houses at about 38,200 R, not identified (`v_38150.png`).
- **"Famous house missing on way to Ramsey":** waits on Chris naming it.

## Start from

`config/landmarks.yaml` (the entries behind `ramsey_school_r2`, `black_dub_house`, `crosby_pub_r2`);
`docs/landmarks/`; the sheets in `work/buildings_r2_t086/` and `work/black_dub_t045/`; `docs/piers-and-gates.md`.

## Acceptance

- A sheet for each place: film frame beside render
- `tools/lone_piers.py` 0 not joined; `tools/walls_on_pad.py` nothing at 7,665
- Section triangles not up
- Validated by: Chris's drive

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.0 (plan items 10)
- 2026-12-19: claimed by buildings-r3 (Opus agent)
- 2026-12-19: ready. items 1 to 3 merged (buildings-r3 449e1b5, 693 tests), each behind a new switch (false = 0.40.1) - ramsey_school_r3 (the range one tall storey with a low set-back upper floor in mauve-brown brick, the hall's dark gate piers, a low stone wall and a hedge at the corner; the white wall there came from a 2023 row about 40 m late); black_dub_sheeted (the grey sheeted block with its theblackdub board on the map outline; the tall stand was a hand-set landmark, redrawn as the 2023 film's low timber terrace); crosby_corner_r3 (no rubble returns at the side road's corners via scenery.junction_return_drops, the palisade from 7,676 - its 22 vertices on tarmac gone). Section triangles down a few hundred each. LEFT - item 4 (piers 38,859 L and 19,995 L, Walls_155_bld_render at 38,851), item 5 (the curved grey shape at 38,200 R), the famous house (waits on Chris). To prove on a lap
- 2026-12-19: claimed by piers-r2 (Opus agent)
- 2026-12-19: merged. Items 4-5 merged 19 Dec 05:32 (eb6d998, 709 tests). Switches piers_gates.final_check (a pier with no wall within join_m after the walls are cut is taken out), piers_gates.pier_over_wall_m 0.3 (ESTIMATED, lowers rule piers lap-wide - look for gateways now too low), swan_canopy_omit (the grey curved roof at 38,200 R was the map's open roof drawn as a solid range). The lone-pier fault only shows on the lap - prove on 0.40.3 that lone_piers reads 0 and piers_gates.pruned about 2. Walls_155 at 38,851 R left (film shows pillars above the wall). LEFT - the famous house (waits on Chris).
- 2026-12-19: ready. 0.40.3 lap - items 1-3 and the Swan's roof render right (37,650, 14,470, 7,640, 38,180); the Crosby's palisade off the tarmac. Items 4 - WRONG on the lap - final_check pruned 22 piers, 21 of them piers a film names; 38,859 L gone, 19,995 L still alone. Fixed for 0.40.4 by final_check_spares_film plus piers_final_check.csv (what held each pier). Film check lost 37,650-37,660 R (the school's corner against a 2023 row - T-069). LEFT - prove the pier fix on 0.40.4, the famous house (Chris deferred it, 19 Dec).
- 2026-12-19: ready. 0.40.4 lap - piers 283, film piers 21, 38,859 L gone. 19,995 L still alone and NOT in piers_final_check.csv - it is not a pier of the piers-and-gates rule (Walls_079_bld_stone), so find what draws it (a house or garden-wall pier?)
- 2026-12-19: ready. review-v0.40.4 - the lone pier at 19,995 L is drawn by the wall maker (_wall - Walls_079_bld_stone is in the same group as that run's wall, bank and verge), not by a landmark or the piers rule. Also plan 13 - 3,860 R hedge built at 0 m, heights at 18,390 R and 38,580 R, Mooragh Park's gate at 38,497 R (T-069)
- 2026-12-19: ready. 19 Dec triage (docs/walls-on-pad-triage.md group C, objects lane) - Ballaugh Bridge's left parapet runs 7.6 m across Station Road (27,510 L, 0.4 m from the course) and the right parapet's sweep 6 m across Glen Road (27,513 R); a building closes the one-way alley at Parliament Square's exit (38,236 L, open in the 2022 car film 2176.6 s and 2023 778.5 s); the start tower stands on the service road at 0 R (its notes place it 140 m later); Cronk-ny-Mona's drive runs through the house (58,324 L); pieces at 37,663 R, 400 R, 32,722 R
- 2026-12-19: ready. from T-106 - Kirk Michael, Douglas Road bridge 21,949 R - the landmark parapet stands on the side road (shorten runs R of the bridge at station_ref 21943 to about 21,946); shop fascia panels flagged on tarmac at 407 R and 24,016 L
- 2026-12-19: claimed by objects-off-roads (Opus agent)
- 2026-12-19: released: objects-off-roads 5cd9227 handed back - switch scenery.objects_off_roads_t094 (false = lap 0.40.8) - Ballaugh Bridge left railing ends at 27,505 and the right turns into Glen Road, Kirk Michael parapet 21,939-21,945 R, Parliament Square corner house squared only to 38,230 L, start tower moved to station 10 R. Side-road tarmac under each 0 m2 on the lap geometry. LEFT in other lanes - rubble wall 27,510 L, service mouth 21,934 R, arm 37,663 R, phone box row 32,722 R, pier 19,995 L (edge); group D map-building clips and the Ballacraine pad (road or edge); walls_on_pad to skip filling-station loops and print map stations (platform). To prove on a lap - no walls_on_pad row at 27,507-27,517, 21,947-21,950 R, 38,229-38,238 L, 60,782-60,789 R
- 2026-12-19: checked. 0.40.9 lap - side-road rows gone at Ballaugh (both railings), Kirk Michael 21,947-21,950 R, Parliament Square 38,229-38,238 L and the start tower; left at Ballaugh the rubble wall 27,507-27,508 L (edge lane). One film row left agree, 27,510 L (the left railing's new end at 27,505, good to 3-4 m). Other-lane leftovers stay in the log above
