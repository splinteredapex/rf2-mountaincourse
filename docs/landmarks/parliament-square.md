# Parliament Square, Ramsey (about 38,100-38,250 m)

Review, research and remodel, 15 Dec 2026 (landmark pass D). Switch: `scenery.remodel_parliament_square` in
`config/course.yaml` (true = this remodel; false = the 0.30.0 square, whose entries stay in `config/landmarks.yaml`
under `switch: "!remodel_parliament_square"`).

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = judgement or a size scaled by eye.

## Where

- Ramsey Town Hall (map footprint "Ramsey Town Hall"), left of the course at the square's south-east corner; its long
  front curves round the corner from Parliament Street into the square. The shops west of it (Top 2 Toe) are a second
  footprint (about 305 m2) under the same front.
- The square's exit towards Bowring Road / the Mooragh (38,180-38,235 m, left): Kestrel Insurance in a grey
  three-storey block, a low white shop on the next corner, white two-storey corner houses, white rows behind.
- 2023 onboard (`work/video_2023`): Freemasons Hall 773.9 s, the Central / Swan 774.9 s, the Town Hall 775.5 s, the
  exit 776.6-778.6 s.

## Faults in 0.30.0 (renders `before/b_th.png`, `b_th2.png`, `b_ex.png`, `b_38100`-`b_38160`)

1. The Town Hall was the generic `inn` model: a straight two-tone block with gabled dormers and a central gable. The
   real building's front is CURVED, rendered warm white over a rusticated buff ground storey, with round-headed
   first-floor windows on small iron balconies, a mansard slate roof with dormers, and a projecting clock bay with a
   pediment and a round-headed doorway (SEEN, 775.5 s).
2. The shops west of the hall were a separate block in another colour; the film shows them under the same front.
3. Pastel rule colours (pink, blue, green, red, yellow) on the houses behind the square and at its exit; the film
   shows white and cream render there (SEEN, 776.6-778.6 s).
4. Kestrel Insurance's grey three-storey block was a dark Manx-stone pub with a black fascia of blank block letters,
   a pastel green three-storey behind it; the film shows grey render and a red fascia with KESTREL INSURANCE in white.

## Research (sources)

- **Film, primary:** 2023 onboard 773.9-778.6 s (crops `film/c_townhall.jpg`, `c_central.jpg`, `c_ex1-3.jpg`).
  SEEN: the curved Town Hall front, colours (sampled: ground storey 198,176,160, upper wall 246,239,220), the clock
  face in the pediment, balconies, the dormer row; the exit frontages and the red Kestrel fascia; a white two-storey
  corner house with maroon sashes; "the hutch." cafe hut (not drawn).
- **Ramsey Town Commissioners (ramsey.gov.im) and Wikipedia "Ramsey, Isle of Man":** the Town Hall opened in 2002,
  architects Cornerstone (Gordon Clark), builders McArd; the clock over the main entrance; a datestone AD 2002.
  Read as data; no image copied.
- Branding: the Kestrel Insurance fascia is drawn by our own code (`config/branding.yaml` panel `ps_kestrel`, sans
  bold white on red #c41e2d sampled from the film) under the project's branding exception; source the 2023 onboard.

## Remodel

- New builder `model: outline` (`pipeline/landmark_fronts.py`): walls on every edge of the mapped outline, so a curved
  or angled front is drawn as mapped. Front edges by `front_near` (BNG points) or by facing the road; a two-tone wall
  (`ground: {look, h}`), bands and cornices, a frieze of panels, floors of windows / arched windows (with recess and
  balcony) / arcades / shopfronts / doors in bays, a mansard roof mitred round the outline with a flat top, dormers,
  and a projecting centre bay with a pediment, clock face and hands, arched window and door.
- Ramsey Town Hall: `outline` with eave 7.4 m, warm white over a 3.6 m buff rusticated ground storey
  (`render_stone_buff`, a new family-only look), five rustication lines, string course, frieze with square panels,
  cornice; ground-floor windows, first-floor round-headed windows with buff recesses and black balconies; mansard
  (inset 1.3, rise 2.9) with dormers; clock bay 6.2 m wide on the south front near the corner (SEEN face on).
- The shops west of it: the same front (YAML anchor) with a ground-floor arcade of arches and no clock bay.
- Exit: Kestrel Insurance (grey-beige render, three storeys, shopfront, red fascia with our panel), the low white
  corner shop (flat felt roof), white two-storey corner houses (hipped slate), a cream three-storey shop east of the
  square, white houses behind Kestrel and on the rows north of the square.
- SEEN: shape of the front (map outline), every element listed above, colours. ESTIMATED: heights (eave 7.4 m, ground
  storey 3.6 m, clock bay top 10.6 m), bay spacing 3.6 m, mansard inset and rise, window sizes, the clock bay's exact
  place (3.5 m west of the south-east corner), which houses behind are white or cream.

## Cost

Measured with `tools/view_budget.py <section> --step 25` on section builds with the switch on and off (15 Dec; section 37.85-38.45 km): the build 472,215 -> 475,534 triangles (+3,319), objects 320 -> 321 (+1); per 180-degree view median 439,591 -> 442,910 (+3,319), busiest view (38,175 m) 449,413 -> 452,870; objects per view 282 -> 283. Well inside the 1.5 M triangle and 1,200 object budgets. No new texture: every look is an atlas cell or a family tint; one branding panel (`ps_kestrel`) joins the existing brand atlas (41 panels, 2048 px).

## Renders and sheets (scratch, not in the repo)

`C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksD/`: `sheet_ps_townhall.jpg`
(film 775.5 s | before | after), `sheet_ps_exit.jpg` (film 777.2 s | before | after), `before/b_th2.png`,
`after/a_th2.png`, `before/b_ex.png`, `after/a_ex.png`, `film/c_townhall.jpg`.

## Pass E (15 Dec)

- `scenery.ps_swan_wall`: the Swan's corner wall (38,146-38,169 R) is white-painted render 1.2 m high with the
  LEZAYRE ROAD street plate (white board, black letters, 1.15 x 0.32 m at 38,153 R); the edge rule's grey wall there
  becomes pavement only (survey_edge_fixes 38,140-38,170 R). SEEN 2023 onboard 775.3-775.8 s (whitewashed rubble,
  the plate). ESTIMATED: the wall's line and height.
- `scenery.ps_hall_no_wall`: no low wall in front of the Town Hall (38,126-38,192 L pavement only); the film shows
  yellow barriers only (773-779 s).
- Cost (e_ps on vs off): -1,624 triangles in the build, objects unchanged; the busiest view +2 objects median.
- Sheet: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksE/cmp_ps.jpg`.

## Open

- The Kestrel fascia panel needs the texture step's brand atlas (a full build); section renders with the 0.30
  textures show the red band without the lettering.
- Some pastel houses on the streets north-east of the square remain (outside the matched stretch).
- ~~The Swan's wall is drawn smooth white render; the film shows whitewashed rubble.~~ Done 15 Dec (white walls v2,
  `scenery.swan_wall_rubble`): drawn in `wall_white`, whitewashed rubble with a flat top.

## The Swan (T-068, 18 Dec 2026, `scenery.ps_swan_front`)

What three films show (reference only; nothing copied into the track):

- **2023 onboard** (`video_2023`, sunny): 775.0 s the tall gable block on the pavement of Lezayre Road, its gable to the
  road: a four-light window low over a black plinth, two upper windows at different heights, a black swan painted high in
  the gable; left of it the front stands back behind the low white wall, THE SWA showing. 775.5 s (the best view) the
  front: eaves to the road, three upper casements, THE SWAN in black serif capitals on a long cream band over the door,
  a small window left and a larger one right of the door, a black pub flag on a bracket, lamps over the windows, people on
  the paved strip between the wall and the front. 776.3-776.6 s the east end after the corner: sashes, a door under a
  small slate porch roof, then a single-storey canted bay with its own roof, planters and a low wall in front.
- **2022 road-car film** (`video_car2022`, overcast): 2168-2170 s the gable block next to Freemasons Hall, cream, its
  big ground-floor window; the white wall starts at its corner. The wall reads 177, 178, 172 (B/R 0.97), a near-white.
- **2025 onboard** (`video_harrison`): 632.4 s the cream gable block on the right after the blue Freemasons Hall;
  633.0 s THE SWAN over the white wall with the LEZAYRE ROAD plate.

What the model does: `model: blocks` on the map outline (778ba19d, 296 m2), whose wing on the pavement and front 4 m
behind it agree with the films. Five blocks: the gable block (u 4.5-9.3, gable to the road), the front (v 4.0, the
name band, door and windows), the range behind with the canted bay on the east end, the west range and a low back range.
The walls `render_warm_white` (very pale warm cream). Lettering and the swan are our own panels in
`config/branding.yaml` (`swan_name`, `swan_emblem`). The low white wall now starts at the gable's corner (38,123 m; it ran
from 38,108 m through the gable). `false` = the 0.39.0 Swan (the `inn` model, render_cream, block letters).

ESTIMATED: the gable block 4.8 m wide (map 4.1 m), heights and pitches, the openings, the rear ranges, the east side's
porch and bay places, the albedo. Not drawn: the pub flag on its bracket, the lamps over the windows, the planters on
the east side. The east side stays where the map has it, about 10 m from the edge at 38,165-38,175 m (the film check's
"pub frontage at pavement" rows there read 2.5 m; the 2023 frames at 776.3-776.6 s show a wide paved strip, a porch and
planters before the wall, nearer 5 m by eye): not moved.

Cost (section 37.9-38.4 km, switch on against off; `tools/view_budget.py --step 25`): 314,067 -> 313,271 triangles in
the build (-796), objects 196 -> 196; per 180-degree view median 295,439 -> 294,643. Textures: two panels in the brand
atlas, which stays 2048 x 2048 (5.6 MB DXT5 with mips, as before; 56 panels): the packer
(`pipeline/branding.py atlas`) now falls back to first-fit shelves when that keeps the atlas a power of two lower.
`tools/sign_lettering_check.py`: 52 of 56 panels compared, 0 differ; 28 brand triangles, 0 faults.
Sheets (private): `work/swan_front_t068/final_sheet.jpg` (films beside the model), `before_after.jpg`.

## The open roof behind the Swan (T-094, 19 Dec 2026)

review-v0.40.0 found "a pale grey curved roof-like shape behind the houses at about 38,200 R". It was the map's 96 m2
five-sided outline 14 m behind the Swan's corner (Overture id ec54de77, mapped as an open roof: OSM building=roof,
subtype outbuilding), claimed by "ranges behind the Swan" and drawn as a solid one-storey cream range with a gabled roof;
on a five-sided plan the ridge runs off-centre, so from the road the roof reads as a bent grey hull. SEEN 2023 onboard
777.5 s (38,190): behind the low cream wall a tree, planting and the crowd, with the low slate-roofed range beyond; no
building with that roof. Now not drawn: the entry "Parliament Square, open roof behind the Swan (right; not drawn)"
(`omit: true`) claims the outline first, behind `scenery.swan_canopy_omit` (false = drawn as 0.40.2). The 63 m2 range
stays. ESTIMATED: that the open roof is a light canopy hidden from the road by the tree and wall (not modelled).
Section p094a (37.8-39.1 km): scenery triangles 634,403 -> 634,332. Sheet (private): `work/piers_r2_t094/sheet_38200R_swan.jpg`.

## T-100 (19 Dec 2026): the cream corner building at the pavement

The cream two-storey building after the low white shop on the left (38,217-38,238 L) stood 6-10 m back behind a grass
strip; the films show it on the narrow pavement. Its two mapped footprints are squared to the road at 2.0 m by
`data/building_fronts.csv` (switch `scenery.fronts_at_pavement_t100`). Details: `fronts-at-pavement-t100.md`.

## T-094 (19 Dec 2026): the corner building stops at the one-way street (`scenery.objects_off_roads_t094`)

T-100's `square` row (data/building_fronts.csv, ea51f461, 38,226-38,238 L) drew the corner building's front through the
one-way street that leaves the square's exit on the left (map, 38,233 L): lap 0.40.7 `walls_on_pad` Buildings_153,
4.7 m on the street's tarmac, 1.5 m deep, 1.8 m from the course. SEEN 2022 car film 2176.9-2179.1 s: no-entry signs at
the cream house's corner, the street open behind them; 2023 onboard 779.4-779.7 s (lap 38,232-38,238): the street,
double yellow lines and terraces, leaving left right after the corner house. The row now runs 38,226-38,230 (a copy
of T-100's row with its own switch term; `false` = T-100's row). On the lap's geometry the squared front is 2.0 m
clear of the street's tarmac (12.6 m2 on it before). ESTIMATED: the end (+-2 m); the films' alignments differ by about
6 m here (the car film puts the corner later), the map's street decides.
