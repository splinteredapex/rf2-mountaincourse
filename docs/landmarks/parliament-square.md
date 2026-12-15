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
