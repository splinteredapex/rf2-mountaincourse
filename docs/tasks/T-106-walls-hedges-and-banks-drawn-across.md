---
id: T-106
title: Walls, hedges and banks drawn across side-road mouths - the 13 places of the triage (groups A and B)
lane: edge
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: mouths-clear
needs_chris:
validated_by: the lap check (walls_on_pad) and film sheets, then Chris's drive
updated: 2026-12-19
---

## Objective

The triage of the edges-on-tarmac check (`docs/walls-on-pad-triage.md`, `data/walls_on_pad_triage.csv`; research session,
19 Dec, MEASURED on the 0.40.4 and 0.40.5 laps) found 20 places still blocking a side road in 0.40.5. Thirteen are the
edge lane's: nine where a survey wall, hedge or bank runs across a mouth (group A: 21,949 R Kirk Michael bridge parapet
3 m into a track mouth, 0.2 m from the course; 13,437-13,458 L hedge and sod bank on the lane beside the course for 22 m;
38,849 R Ramsey garden walls across a mouth; 12,239 R Ballacraine hedge and bank across the cottage's drive, open in the
2022 car film at 754.8 s; 4,227 R; 32,534 R; 52,470 L and the rest in the file) and four mouths the films do not show
(group B: 14,309 L a map track cut through an unbroken bank; 30,885 and 30,896 L two drives under Sulby's unbroken
terrace; 1,193 R; the Cronk-ny-Mona drive). Junctions that read as real junctions are Chris's first priority.

## Start from

`docs/walls-on-pad-triage.md` (groups A and B, with the film times), `data/walls_on_pad_triage.csv`, sheets in
`work/tarmac_triage_t096/sheets/`. Mechanisms: `survey_edge_fixes`, `garden_walls_stop_at_mouths` (extend from front-garden
walls to survey wall rows), the T-098 hedge cut (extend to banks, grass-verge tops, hedges on banks), `mapped_barriers_as`
(a gap or gate where a line crosses side-road tarmac), `junction_fixes` (drop, `mouth_from_m`/`mouth_to_m`). The
low-confidence places (4,227 R, 32,534 R, 52,470 L) need a film frame before any change.

## Acceptance

- Each of the 13 places: film frame beside render, the fix and its switch (false = 0.40.5), or "left, because"
- On the lap, `walls_on_pad` shows none of them blocking; no new row; pier and lone-pier totals explained
- The film check loses no agreeing row except rows that lie in an opening (listed)
- Validated by: the lap check and film sheets, then Chris's drive

## Log

- 2026-12-19: opened by the coordinator from the triage of 19 Dec
- 2026-12-19: claimed by mouths-clear (Opus agent)
- 2026-12-19: merged. 5d7a8b2; 806 passed, 3 skipped. Ten of 13 places fixed behind scenery.mouths_clear_t106 (clear_edges, road_m, shift_m, turn_deg, three drops). Left - Kirk Michael bridge parapet 21,949 R and the fascia quads 407 R, 24,016 L (objects, T-094); Union Mills 4,227 R hidden by sheeting in both films. Lap 0.40.8 must show no walls_on_pad row at the ten places and none new
- 2026-12-19: checked. 0.40.8 lap - edges on side-road tarmac 101 to 76, 0 new, every row at the ten places gone (the map's building wall at 32,534 R stays - not an edge). Film check lost 4 rows inside two openings (13,430-13,450 L, 12,240 R) - the opening at 13,432 L is about 27 m on the lap, width to be checked against the films (T-010)
