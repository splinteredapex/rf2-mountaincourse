# Hillberry and Cronk-ny-Mona: the two houses the rider knows (about 57,850 and 58,320 m, left)

Review, research and remodel, 15 Dec 2026 (landmark pass D). Switch: `scenery.remodel_hillberry_cnm` in
`config/course.yaml` (true = this remodel; false = 0.30.0, the film-row and rule styles).

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = judgement or a size scaled by eye.

## Which two

From the 2023 onboard sheets 57,770-59,000 m (`film/sheet_hb1-3.jpg`) the two buildings a regular names are:
1. **The Cronk-ny-Mona house**: the cream house on the stone wall on the left at the start of the Cronk-ny-Mona
   straight, with its bay and white conservatory (map f526a493, 98 m2, 18 m from the edge, 58,322 m).
2. **The Hillberry bungalow**: the long cream bungalow facing the road just past the Duke Hillberry stand (map
   8c78471f, 312 m2, 13 m from the edge, 57,853 m; the film is registered 70-90 m late here).
Signpost Corner itself has no roadside building the rider sees (hedges, the scoreboard-style boards).

## Faults in 0.30.0 (renders `before/b_cnm.png`, `b_cnm2.png`, `b_hb2.png`, `b_57770`-`b_58310`)

- Cronk-ny-Mona house: a plain cream two-storey gabled block, a regular grid of sashes. Missing: the dark grey plinth,
  the hipped single-storey bay on the north side, the big upper window, the conservatory and the lower white wing,
  the stone window surrounds and the name plaque on the road gable.
- Hillberry bungalow: a single-storey cream block under a GREY METAL roof with a red door; the film shows a tan-brown
  tile roof, a gabled wing brought forward with a stack, a verandah along the right-hand range.

## Research (sources)

- **Film, primary:** 2023 onboard 1195.4-1196.0 s (Cronk-ny-Mona, close frame `film/c_cnm1.jpg` at 1195.9 s),
  1187.0-1187.3 s (Hillberry, `film/c_hb1.jpg`); the Harrison onboard 989.1 s ("cream/yellow rendered house above the
  stone wall, slate roof, 2 storeys"). Film rows quoted in the entries.
- No web photograph was used (Geograph search refused automated fetches).

## Remodel

- Both `model: blocks` (`pipeline/landmark_pubs.py`), the frames given in the entries' comments.
- Cronk-ny-Mona house: the house (eaves 5.4 m, gable to the road, two stacks, magnolia over a 0.9 m dark grey
  plinth), the hipped bay (2.9 m) with its big window, a big first-floor window and a narrow ground-floor window on the
  north side, two pairs of windows in stone surrounds and a name plaque on the road gable, the lower white flat-roofed
  wing and the white glazed conservatory in the footprint's notch.
- Hillberry bungalow: the main range (eaves 2.7 m, hipped tan-brown tile), the gabled wing 2 m forward with a stack
  and a wide window, the verandah canopy (12 m, teak fascia), windows and a door, the back outshot.
- SEEN: as listed. ESTIMATED: heights and pitches, window places on walls the film hides, the verandah's length (its
  posts are not drawn), the conservatory's glazing bars.

## Cost

Measured with `tools/view_budget.py <section> --step 25` on section builds with the switch on and off (15 Dec; section 57.5-58.6 km): the build 508,152 -> 508,122 triangles (-30), objects 471 both; per view median 391,403 -> 391,569 (+166), busiest view (57,575 m) 396,746 -> 396,912. No new texture.

## Renders and sheets (scratch, not in the repo)

`C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksD/`: `sheet_cronk_ny_mona.jpg`
(film 1195.9 s | before | after), `sheet_hillberry.jpg` (film 1187.0 s | before | after, 5 m up with trees hidden),
`cmp_cnm2.jpg`, `before/b_cnm.png`, `after/a_cnm.png`, `before/b_hb2.png`, `after/a_hb2.png`.

## Pass E (15 Dec): Cronk-ny-Mona house nearer the road

- `scenery.cnm_house_to_road`: the house (map f526a493) moves 13 m toward the road (`move_to_road`, new in
  `pipeline/landmarks.py`), onto the wall top where the 2023 survey has it (58,342-58,356 L, set back 2 m, "at wall
  top"); the map has it 18.2 m from the edge. SEEN: the film puts the house with its conservatory just above the low
  stone road wall. ESTIMATED: the 13 m, from the film; the map outline is moved whole.
- The Hillberry bungalow's roof takes `tile_dark_brown` (see ramsey-hairpin.md, `scenery.tile_dark_brown`).
- Cost (e_cnm on vs off): -1,024 triangles, objects unchanged (the cause of the drop was not traced).
- Sheet: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksE/cmp_cnm.jpg`; film `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksE/film/s_gu_cnm.jpg`.

## Open

- The neighbours at 58,350-58,370 m also look nearer the road in the film than on the map; check them against
  aerial imagery before moving them.
- At rider height the Hillberry bungalow is mostly hidden by trees and the bank in the build.
