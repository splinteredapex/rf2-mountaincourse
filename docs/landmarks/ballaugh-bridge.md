# Ballaugh Bridge and the village beyond it (about 27,470-27,600 m)

Review, research and remodel, 15 Dec 2026 (landmark pass F). Switches in `config/course.yaml` scenery, each true =
this remodel, false = as staging-0.33:

- `ballaugh_bridge_v2`: the bridge parapets and railings.
- `ballaugh_terrace_wall`: the terrace wall after the bridge.
- `ballaugh_villa_white`: the villa opposite the Raven painted white.
- `masonry_bus_shelters`: solid bus shelters where the films show them.

Words: **SEEN** = in a film frame; **ESTIMATED** = judgement or a size scaled by eye.

## Faults in staging-0.33 (renders `before/b_bb_27482.png`, `b_bb_27498.png`, `b_bb_27561.png`)

1. **Parapets.** Each side was a 0.5 m wall with two white tube rails, about 19 m long.
   - The left side also had a second railing line from the survey, behind the parapet.
   - The film shows close white vertical bars with a looped top on a low white wall, and black-and-white kerb blocks
     along the left.
   - The left run is long, about 40 m along the river.
   - The right run sweeps away from the road round the corner at the crest.
2. **Terrace wall.** The white terrace on the left after the bridge (27,538-27,598) stood behind a 1.2 m buff rendered
   wall. The film shows a low white wall, capped white piers at each garden path, short black railings and black gates.
3. **Villa colour.** The three-storey villa opposite the Raven was cream-yellow (`render_magnolia`). The film shows it
   white with grey-green dressings.
4. **Bus shelter.** The bus shelter at 27,565 R was a green glazed one. The film shows a cream block shelter open to
   the road.

## Research (sources)

- **2023 onboard (primary):**
  - 563.6-566.7 s: the bridge, the crest and the terrace.
  - 564.55 s: both parapets and the kerb.
  - 566.5 s: the terrace wall and the piers.
  - 566.8 s: the shelter.
  - Crops are `film/z_bridgeR.jpg` and `film/z_terrace.jpg`.
- **Harrison onboard:** 459.4-461.4 s (corroborates the railings and the kerb).
- **Wikipedia, "Ballaugh":** text only, used for place names; no images used.

## Remodel

- **Bridge style** (`config/landmarks.yaml`, "Bridges from the map", a new first Ballaugh style with
  `switch: ballaugh_bridge_v2`):
  - Wall: white render, 0.55 m high, 0.5 m wide, no piers.
  - Railings: `steel_white`, 0.8 m, bars every 0.13 m, posts every 2.5 m, half-hoops 0.45 m across on the top rail.
  - Painted kerb on the left.
  - Runs set per side: L 27,476-27,517, R 27,495-27,509.
  - Ends flared away from the road: L 2.5 m / 50°, R 8 m / 75°.
  - Generator support in `pipeline/landmarks.py`: per-style `switch`, per-side `runs`, `flare` (`bridge_flare`),
    `kerb_paint`, and railing `bars`, `post_every` and `hoops`.
  - Generator support in `pipeline/street_furniture.py`: the `railings(..., hoops=)` option.
- **Survey railing dropped:** a `survey_edge_fixes` entry turns 27,476-27,520 L to pavement only, which removes the
  duplicate railing line.
- **Terrace wall:** a `front_garden_walls` run L 27,538-27,598.
  - Wall: `render_white`, 0.6 m, piers rising 0.45 m.
  - Five gates in `trim_black`.
  - Railings on the wall top: 0.45 m, black. This is a new piece option, `railings:`, in `pipeline/scenery.py`.
  - The run carries its own switch, via `fix_on`.
- **Villa:** `looks_when` swaps `render_magnolia` for `render_white` on both villa entries.
- **Shelter:** a survey `bus_shelter` whose notes say block, stone, rendered or masonry (and not glazed) is drawn with
  the new `sf.masonry_shelter`: back and end walls, a slab roof, a bench and a timetable case. It is cream, stone or
  white from the notes.
- **SEEN:**
  - the bar railings and their looped top;
  - the white wall, the kerb paint, the long left run and the right sweep;
  - the terrace wall, piers, railings and gates;
  - the villa's colour;
  - the cream shelter.
- **ESTIMATED:**
  - run ends (±3 m);
  - heights: wall 0.55 m, railings 0.8 m;
  - bar and hoop spacing;
  - flare lengths and angles;
  - gate places (±1 m);
  - shelter sizes.

## Cost

Measured with `tools/view_budget.py <section> --step 25`, section 27.25-27.85 km.

| Measure | Before | After | Change |
|---|---|---|---|
| Triangles in the build | 467,730 | 486,391 | +18,661 (mostly the bars and hoops) |
| Objects in the build | 331 | 337 | +6 |
| Triangles per view, median | 364,159 | 381,327 | |
| Triangles per view, max | 412,536 | 430,921 | |
| Objects per view, median | 249 | 251 | |
| Objects per view, max | 259 | 264 | |

The per-view figures stay well inside 1.5 M triangles and 1,200 objects. There is no new texture.

If the bars cost frame rate, raise `bars_m` (0.13) or drop `hoops_m`.

The "before" build used the unedited staging-0.33 course.yaml.

## Sheet (scratch, not in the repo)

`C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksF/sheet_ballaugh.jpg` (film | before | after
at 27,482, 27,498 and 27,561).

## Pass G (15 Dec 2026)

- **Right parapet clear** (switch `ballaugh_right_parapet_clear`): the race-day banner row drew the Sim Centre board
  across the right parapet (27,494-27,520 R). The film shows the parapet's white railing bare with spectators
  behind; the Metzeler boards stand at the Raven (27,53x). A `clip` entry in config/dressing.yaml (27,492-27,510 R,
  boards) removes the boards over the parapet. SEEN: 2023 onboard 564.4-564.7 s.
- **Red warning triangle** (switch `ballaugh_triangle`): a 600 mm hump-bridge triangle tied to the right railing,
  its foot 1.35 m up, 0.75 m out (data/signs_manual.csv, new columns `h0_m`, `off_m`, `switch`). SEEN: the sign and
  its place. ESTIMATED: the symbol (too small to read).
- Cost: objects unchanged, -142 triangles.

## Open

- The flat pale planting cards on the right before the bridge are drawn by the offline renderer as shards. Check
  them in the game.

## T-094 (19 Dec 2026): the railings end at the side roads (`scenery.objects_off_roads_t094`)

Lap 0.40.7 (`tools/walls_on_pad.py`): the left run (27,476-27,517) stood 7.6 m across Station Road's tarmac, 0.4 m from
the course; the right run's 8 m sweep (from 27,509, 75 degrees) crossed 6 m of Glen Road's mouth.

- **SEEN** 2023 onboard 564.24-564.65 s (lap 27,495-27,503): the left railing ends at a white post a few metres ahead
  of 27,503; behind it the dark rubble wall with white stones runs from the railing up Station Road, a lawn between.
  2022 car film 1587.9 s: no railing left of the car; 1588.5 s give-way dashes at Station Road's mouth.
- **SEEN** 2023 564.65 s and car film 1587.9 s: the right wall's broad white plinth and its railing curve round to the
  right into Glen Road at the crest and run on along it; 2023 565.0 s Glen Road's STOP line beyond. Harrison 2025
  460.4-461.2 s agrees but is too distorted to place anything.
- **Now** (a style listed before pass F's, so `false` = pass F's runs, lap 0.40.8): left 27,476-27,505 with no turn
  (the rubble wall is the corner); right 27,495-27,505, turning 100 degrees over 6 m round the corner and along Glen
  Road's near side, 1.9 m off its tarmac. Railings, hoops, plinth, the left kerb paint: unchanged.
- **ESTIMATED**: the ends (+-3 m, the films' alignment) and the turn. The films read the right wall's curve at about
  27,505-27,509, the map's Glen Road mouth from 27,507: the mouth may be 2-3 m early. If the corner feels early in the
  game, shift the mouth (`scenery.junction_fixes` `shift_m`, edge lane) and give the right run back its metres.
- Checked on the lap's own geometry (0.40.7 centre line and side-road tarmac, the landmark code's offsets): on
  side-road tarmac before 3.8 m2 (left) and 3.1 m2 (right), after 0 and 0. Section t94bal (27.20-27.85 km):
  `walls_on_pad` 3 rows -> 1 (the survey's rubble wall corner on Station Road, 27,510 L, edge lane).
- Left: the survey's rubble wall touches Station Road's tarmac at 27,510 L (48 vertices, 1.2 m; edge lane).
