# Parliament Square, Ramsey: junction plan (T-035)

**Record, 18 Dec 2026.** A signalled four-arm junction opening onto a town square (map node 283494345, on our line at
38,143.9 m). The course comes east along Lezayre Road (A3) and turns right about 90 degrees into Parliament Square
(A18) towards May Hill. Bowring Road (A9) leaves north-west past The Central; Parliament Street leaves east past the
Town Hall, one-way away from the junction; the square's open tarmac lies between Parliament Street and the exit, with
the cast-iron lamp on its island and blue bollards linked by chains along the course. Layout `Parliament Square` in
`data/junction_layouts.yaml`, behind its own switch `scenery.parliament_square_layout` (false restores the 0.37.0
square) and `scenery.junction_layouts`. Method: `docs/junction-layouts.md`. The buildings of the square:
`docs/landmarks/parliament-square.md`.

![Plan](parliament-square-plan.png)

Plan drawing from the section build (north up, metres from the map node; dark grey the course, light grey the pad,
orange the corner fillets, green the lamp island, red the signal poles). Lines from OpenStreetMap, (c) OpenStreetMap
contributors, ODbL.

Sources: SEEN = 2022 car film (open roads, April 2022) 2,164-2,182 s (its placing runs 15-25 m late in the square),
2023 onboard (race day) 772.8-779.8 s (frames at 38,080-38,210 m in `work/junction_briefs/parliament-square/frames`,
private), photos 2012-2023 named in the brief (reference only, nothing copied). MAP = OpenStreetMap extract of
17 Dec 2026. ESTIMATED = rule or judgement.

## What was wrong in 0.37.0

- Bowring Road and Parliament Street were the map's ribbons with rule bellmouths; a rule give-way line ran along the
  course's edge across Bowring Road's mouth at a signalled junction.
- Two signal heads, where the films show poles on both sides of the approach, at the Swan's corner and on the exit,
  and the map has signals on Bowring Road and on the exit.
- No lamp island and no blue chained bollards in the square; the landmark lamp stood 13.7 m right of the course (the
  Swan's side), where the map and the films have it in the square on the left.

## The arms

| Arm | Width | Modelled | Level at the course edge | At 60 m | Steepest | Stop line | Footways | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bowring Road A9 (north-west) | 7.0 m ESTIMATED (MAP primary, 2 lanes) | 241 m | 6.15 | 5.75 (0.4 m down) | 1.8 % | 17.8 m, the pelican's approach stop line (studs at 14.7 m) | 2.0 m both sides | MAP ways 40701737, 436655772; crossing 10867731363, signal 10867731362; widths ESTIMATED |
| Parliament Street (east, one-way away) | 5.5 m ESTIMATED (MAP unclassified, 20 mph) | 246 m | 6.13 | 6.36 (0.2 m up) | 1.6 % | none (no traffic towards the square) | 2.0 m north, 1.8 m south | MAP way 25988130, sidewalk 1198113820; photo 2012 |

## Square, island, bollards, signals

| Item | Value | Source |
| --- | --- | --- |
| The square's open tarmac | one sheet with the pad from the exit's left edge to 2-3 m outside the service road (38,146-38,184 m) | SEEN 2023 775.3-778.5 s, 2022 frames 38,170-38,210; MAP service road 25986908, parking 103085532; edge ESTIMATED |
| Lamp island | kerbed, paved top, 0.12 m kerb, 7.2 by 5.5 m with rounded corners, 38,151-38,156.5 m, 5.3-12.5 m left | SEEN 2022 frames 38,170-38,190, 2023 776-777 s; MAP lamp node and the crossing's footway over it (way 1198113827); outline ESTIMATED |
| Lamp standard | dark blue cast column, three arms and lanterns, 5.2 m, on the MAP point (38,153.9 m, 8.9 m left) | MAP node 12163835409; SEEN 2022 frame 38,190; size ESTIMATED. The landmark lamp (on the wrong side) is off while the layout is on |
| Chained bollards | nine dark blue bollards 2.5 m apart with black chains, 5 m left of the line from the island to the service road's mouth (38,158-38,178 m) | SEEN 2022 frames 38,190-38,210, photos 2023; line and spacing ESTIMATED |
| Signal 38,128 L | faces the approach (green) | MAP 1732876913; SEEN 2022 frame 38,110, 2023 774.9 s |
| Signal 38,147 R | faces the approach (green) and the exit's northbound traffic (red) | SEEN 2023 776.1 s (pole at the Swan's wall); faces ESTIMATED |
| Signal on the island's west end | faces the approach (green): the primary for the exit's crossing (MAP 283514149) | SEEN 2022 frame 38,170 (a green head on the left before the Town Hall); place ESTIMATED |
| Signal 38,167 R | faces northbound traffic on the A18 (red) | MAP 1747483681; side ESTIMATED |
| Bowring Road 18.2 m R and 11 m L | towards the square (red); the far-side head for traffic leaving (green) | MAP 10867731362; photo 2023 (poles both sides); the far side ESTIMATED |
| Corners | The Central 4 m, the Town Hall 3 m | MAP footway corners; radii ESTIMATED |

Race day (ESTIMATED as at Ballacraine): the course's heads green, the closed side roads' red.

**Race-day kit** (coordinator's review, 18 Dec; Chris 15 Dec: race-day barriers, boards and padding stay), switch
`scenery.parliament_square_race_barriers` (on; false = the open square, as on open roads):

| Item | Value | Source |
| --- | --- | --- |
| Yellow barrier panels along the square's front | the survey's run (38,082-38,207 L, "along forecourt and square, on pavement edge") kept across the layout's mouth from 38,145 to 38,186 (`race_day.keep_barriers`), in front of the bollards | SEEN 2023 onboard 772.9-778.3 s (`data/raceday_survey.csv`, high), frames 38,150-38,170 (775.3-777.5 s); ends ESTIMATED +-5 m |
| Blue padded covers round the lamp | a ring of blue padded blocks 3.6 by 2.4 m, 1.1 m high, on the island's top (`race_day.covers`, the race-day wall builder) | SEEN 2023 onboard 776-777 s, 2022 car film 38,170-38,190 frames; size ESTIMATED |

## New in the junction system (T-035)

- `furniture` kind `lamp_standard` (the three-armed cast lamp, `look`), and `at: point` with `point: [lat, lon]` for
  furniture and signal poles off any arm (on an island in a square). Furniture inside a kerbed island stands on its top.
- `bollard_runs: [{line, spacing_m, look, chain, height_m, sag_m}]`: a row of cast bollards, chained when `chain` is set.
  Switch `scenery.junction_layouts.bollard_runs` (false: none drawn).
- `race_day: {switch, keep_barriers: [{side, from_m, to_m}], covers: [{around, size_m, height_m, depth_m, look}]}`:
  the films' race barrier runs kept across the layout's mouth (dressing cuts barrier runs at junction mouths), and
  padded covers round a point; both off with the switch.
- `switch: <scenery key>` on a layout entry: the layout is drawn only while that key is on (default on when unset).

## Course paint

The rule give-way line along the course's edge at Bowring Road (38,142, basis rule) is gone: the junction is signalled.
Nothing else on the course changed. Reasons: `docs/windows-findings.md`, 18 Dec, Parliament Square.

## Budget

Section build 37.60-38.70 km, per 180-degree view every 50 m (`tools/view_budget.py`): before max 332 objects and
458,838 triangles; after max 336 objects and 463,479 triangles (+4 objects, +4,641 triangles). The whole section:
438 to 442 objects, 719,026 to 723,727 triangles.

## Acceptance (T-035)

| Item | State | Evidence |
| --- | --- | --- |
| Layout, arms, signals, crossings, island, bollards | done, open the course's own crossings | above |
| Side by side with films | done | `work/parliament_t035/final_films.jpg` (38,110-38,190 m; 2022 car film, 2023 onboard, render), `render/b2_close.png`, private |
| Overhead beside the map plan | done | `work/parliament_t035/final_overhead.jpg` (map plan, the base build, the layout), private |
| Shopfronts (Town Hall, the Central, Kestrel, the hutch, the Trawlerman) | built (T-054), not driven | "Buildings" below |
| Within budget, switches | met | above |
| Chris's drive | open | |

## Open

- **Shopfronts**: built in T-054 ("Buildings" below); what is left is listed there.
- **The course's own crossings** at 38,133 and 38,155 (MAP, signalled): no studs or zig-zags on the course in the 2022,
  2023 and 2025 films, so none drawn. The signal stop line at 38,140 is drawn since T-061 (19 Dec; switch
  `markings.parliament_stop_line_t061`; docs/windows-findings.md 19 Dec 21:52). Also course paint: double yellow lines drawn on the left
  through the square where the 2022 car film reads none from 38,140.
- **Race barriers**: kept as the 2023 onboard shows them (switch above). A card for Chris (the coordinator's): the
  square open as on open roads, or with its race-day barriers (as now, and as at Ballacraine).
- Parliament Street's zebra (35 m along), its "20" roundel and the one-way and no-entry signs; the square's parking
  bay lines; the Millennium Stone and benches; the island's blue covers: not drawn.
- The car2022 placing is 15-25 m late in the square: signal places read from it are ESTIMATED.

## Buildings (T-054, 18 Dec 2026)

Switch `scenery.ps_shopfronts` (`config/course.yaml`, on; false = the square's buildings as 0.38.0). Entries in
`config/landmarks.yaml` (the T-054 block before the 15 Dec "frontages"), panels in `config/branding.yaml`
(`ps_*`, our own drawing of the lettering). Films: 2022 car film (c22, its placing 15-35 m late here) and the 2023
onboard (v23). Map ids are the footprint ids in the landmark notes. Pictures (private): `work/shopfronts_t054/render/final_*.jpg`
(film | 0.38.0 | T-054).

| Building (side, m) | Films show (SEEN) | Model before | Now | ESTIMATED |
| --- | --- | --- | --- | --- |
| Kestrel Insurance + boutique (R, 38,150-38,165; 78c6cd14) | c22 2174-2178, v23 777-778: two single-storey shops under a cool grey three-floor house, gable to the square, French windows with rails; Kestrel red fascia, white "Kestrel Insurance", "Tel: 818072", red-framed window, red door, cream wall | white and green rule terraces; Kestrel drawn at the exit kerb (72b90f6f) | grey gabled house over a shop strip, Kestrel fascia `ps_kestrel_fascia`, boutique pale front | house depth and pitch; boutique name (not legible) |
| LUXE (R, 38,160-38,176; b70f6778) | single-storey white shop, navy fascia, pale "LUXE" box | "cream three-storey shop" | single storey, navy band, `ps_luxe` | depth, window count |
| the hutch (R, 38,170-38,180; 5ed7535b) | grey timber plank fascia, black "the hutch." with a burger mark | rule terrace | `ps_hutch` fascia, black door and window | mark drawn simply |
| Low white shop + pale yellow house (R, 38,183-38,198; 72b90f6f) | low white flat-roofed shop with brown frames; pale yellow two storeys and attic, sash windows | Kestrel (wrong place) | as the films | rear depth, rooflight |
| Grey range, white block behind LUXE (375c636f, 6c8d1645) | grey two-storey; flat white block | rule colours | grey render; flat white | from the map and one frame |
| The Ramsey Trawlerman (L, Parliament Street, 38,140-38,152; 63143d5f) | cream, quoins, slate, three first-floor windows, canted west corner; white fascias, dark lettering: "Fish & Chips" on the cant and over the door, "The Ramsey Trawlerman" on the front | white rule terrace | `ps_trawlerman`, two `ps_fishchips`, cant, quoins, chimneys | letter colour (a 2012 photo had red), rear range |
| Ramsey Town Hall entrance (L, 38,110-38,125) | tall round-headed window about 3.6 m wide over glazed doors, navy name board | small arch, no board | 3.6 x 3.0 m arch, doors, `ps_townhall` board (new `sign` key in `landmark_fronts._centre`) | board wording laid out from the film, size |
| The Central gable (L, 38,100) | "THE" over an arched "CENTRAL" in red, red tower emblem, painted on the gable | block letters across a window | `ps_central_gable` painted panel under the ridge (`gable_sign` `image`, `foot_eave`) | emblem drawn simply |

**Budget** (`tools/view_budget.py`, section 37.9-38.4 km, step 25 m): 0.38.0 200 objects, 325,525 triangles; per
180-degree view 179 objects, 303,067. T-054: 201 objects, 324,191; per view 180, 301,733 (1,334 fewer triangles,
one more object). Textures: the brand atlas stays 2048 x 2048 (54 panels), no new material, 0 MB added.
`tools/sign_lettering_check.py`: 50 of 54 panels compared, 0 differ (the four gh_* need a font not installed here);
24 brand triangles, 0 faults.

**Vertex colour**: the walls (grey house `render_cool_grey`, new in `pipeline/styles.py`; yellow house
`render_cream`; Trawlerman pale cream; whites) are bld_render tinted by vertex colour (AlbedoMultiply, not yet seen
in the game). Fascias, signs, doors and frames are in the textures (brand atlas, flat cells).

**Left open**
- A yellow race barrier on the right through 38,140-38,217: `data/raceday_survey.csv` row 38119-38263 R
  `crowd_barrier_yellow` (low, video_harrison); the 2023 onboard (high) shows the pub wall, planters and footway.
  Suggest trimming it to 38,217-38,263 (race-day data; not changed here).
- Some rule "white" houses render green or olive offline (e.g. behind the yellow house): vertex tint, check in game.
- Not changed: the Swan, the Parliament Street terraces beyond the Trawlerman, the corner houses (7581a22e), the
  white two-storey behind the hutch (a0bd3dd4).
