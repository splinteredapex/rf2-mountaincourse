# Automatic scenery layer

Turn it on with a `scenery:` block in the course config (see `config/examples/point-to-point.yaml`).
`build_track.py` then also writes, per section:

| File | What |
| --- | --- |
| `scenery.obj` / `.mtl` | buildings, roofs, walls, hedges, fences, trees, side roads, furniture, markings |
| `scn_scenery.txt` | SCN Instance blocks for every scenery object (paste after the track's) |
| `placements.csv` | every point object by station and offset from the centreline |

and `track.obj` gains ground materials on the verge and terrain faces, plus kerbs and pavements.

## Sources (all free to use with attribution)

| Data | Source | Licence |
| --- | --- | --- |
| Buildings, land use, water, walls, hedges, fences, trees, street furniture, side roads | OpenStreetMap via Overture Maps (`fetch_data.py`) | ODbL 1.0 |
| Land cover fallback | ESA WorldCover via Overture | CC BY 4.0 |
| Ground height | Copernicus GLO-30 | Copernicus licence (attribution) |

Credit line for the track readme: *Map data (c) OpenStreetMap contributors, Overture Maps Foundation;
ESA WorldCover; Copernicus DEM (c) DLR / Airbus, provided under COPERNICUS by the EU and ESA.*

## What is real and what is guessed

| Item | Real | Guessed |
| --- | --- | --- |
| Building footprints | position and shape | height when the map has none (by building type), roof shape (gabled on small rectangular houses) |
| Ground types | where the map has land use / woods / water | ESA 10 m land cover elsewhere |
| Pavements | mapped sidewalks | inferred where buildings line the road; 2 m wide, 0.12 m kerb |
| Walls, hedges, fences | where mapped (patchy) | height and thickness by type |
| Trees | single trees and tree rows where mapped | woods are scattered at about 9 m spacing within 120 m of the road |
| Side roads | position and class | width by class; first 70 m only |
| Furniture | bus stops, signals, lamps, poles, post boxes where mapped | simple shapes |
| Road signs | speed limits, give way/stop, side roads, street and place names (with Manx names), schools, zebras, bus stops | bend/junction warnings, direction-sign destinations, sizes and heights by rule; see docs/signs.md |
| Markings | zebra crossings where mapped as marked | centre line: 3 m dash, 6 m gap throughout |

## Ground height near the road

The 30 m model is a surface model: it includes trees and roofs. Two settings keep that out of the
corridor: `elevation.ground_opening_px` strips features narrower than about 90 m, and
`elevation.max_bank_slope` keeps the ground beside the road within a 1 in 2 bank of the road.
`far_terrain.near_grid_m` makes the ground 10 m resolution within `near_m` of the road.

## rFactor 2 materials (untested)

| Material | Suggested TDF surface | Collision |
| --- | --- | --- |
| road_asphalt, road_mouth, road_side, carpark, road_pitlane | road | yes |
| kerb, pavement, hardstanding | road (or rumble for kerb) | yes |
| grass_verge, field, lawn, grass_terrain | grass | yes |
| woodland, scrub | dry grass / dirt | yes |
| sand | sand | yes |
| water, rock | grass (no water physics) | yes |
| buildings, walls, hedges | none (walls) | yes, not drivable |
| trees, furniture, markings, roofs | none | no |

Markings sit 12 mm above the road and are render-only, so the car never rides on them.

## Trees and hedges from canopy height

`python pipeline/fetch_data.py canopy` (after `route.py`) downloads canopy height within 130 m of the
course into `data/raw/canopy_height.tif` (Meta / WRI global canopy height v2, about 0.7 m on the ground
here, CC BY 4.0). When that file exists the scenery layer uses it instead of mapped trees and woods:

- **Trees:** the canopy is cut into 7.5 m squares; each square with canopy of 5 m or more gets one tree
  at its highest point, at that height. Nearest the road first, up to `scenery.max_trees`.
- **Hedges:** where canopy 1 to 4 m high sits within 6 m of the road edge for 20 m or more, a hedge is
  drawn along the road at that distance. Hedges lower than about 1 m do not show in the data.

Set `scenery.use_canopy: false` to go back to mapped trees only.


## Roadside from the onboard film

`data/roadside_reference.csv` (written by the video reference work) lists what stands beside the road by
stretch and side: walls, hedge banks, earth banks, fences, and race-day items. Where the map and the
canopy data leave a side of the road empty, the scenery layer draws the logged feature along the road
just beyond the edge (beyond the pavement where there is one), at the logged height or a default. The log
gives a stretch and a side, not a position, so these are placed by rule, not measured. Side-road mouths
are left open.

**Race-day items** (straw bales, air fences, yellow crowd-control barriers, banners) are built
by default, in front of the permanent roadside, as their own `RaceDay_*` objects. Set
`scenery.race_day: false`, or leave the `RaceDay_*` instances out of the `.scn`, for the open-road look.

`data/road_width.csv` holds road widths measured from the film; `build_track.py` uses each one at its
station and eases back to the width by road class over `road.width_fade_m`.

Both files are keyed to the first trace of the course (`data/centreline_v1.csv`, named in
`data.station_reference`). `pipeline/restation.py` moves their stations onto the current line, so new
versions of either file can be dropped in unchanged.

### What the film survey's notes and other rows now drive (accuracy pass, 12 Dec 2026)

`data/roadside_survey.csv` (docs/film-survey.md) gives the edge kind per 10 m and side. Its notes, and its building
and tree rows, are read as well; every rule below is general (whole lap) and keyed to the survey's own words.
Seen: that the thing is there. Estimated: sizes, spacing and exact places.

| What | Read from | Drawn as | Knob (`scenery.` in config/course.yaml) |
| --- | --- | --- | --- |
| Buildings: colour, storeys, roof, kind | `building` rows (value and notes) | the mapped building beside the row takes the look; a row with no mapped building gets a plain one of its type (`pipeline/film_buildings.py`, listed in `build/<section>/buildings.csv`) | `film_buildings`, `film_buildings_add`, `film_building_tol_m` |
| Filling stations | `building` rows, value `petrol_station` | a canopy on posts (on the map's `roof` footprint where there is one) and a white flat-roofed shop | as above |
| Trees at the edge | `trees` rows: `canopy_over_road`, `trees_close` | a row of trees 2-5 m from the edge (`_survey_trees`); where no tree row covers a stretch, trees an edge note mentions ("hedge and trees", "trees overhead") | `survey_trees`, `survey_edge_trees`, `survey_tree_every_m`, `survey_tree_over_every_m` |
| White walls | edge notes: white-painted, whitewashed, white rendered, white garden / retaining / low wall (white walls v2) | material `wall_white` | `scenery.white_walls_v2` |
| Edge heights | `edge` rows: `height` class (low under 0.8 m, mid 0.8-1.5, high over 1.5) or a height the note states | hedges, banks and walls at the middle of the class as seen (a hedge's leafy fringe counted in: the body is drawn 0.3 m lower, 0.05 m if clipped), each run varied +-10 %; checked per build by `tools/film_check.py` (heights.csv, `height:` columns in history.csv; review-v16v 4) | `survey_heights` |
| Hedge form | every hedge | a rounded shoulder on the road face and a crown to a wandering ridge, in the hedge's one level (the near-detail LOD0 hedge is off: review-v16v 3) | `hedge_form` |
| Red-and-white painted walls | edge notes: "painted red and white" | red and white blocks | - |
| Railings | edge value `railings`; colour and "on low wall" from the note | posts and rails (was a solid sheet) | - |
| Timber fences | edge value `fence_timber`; "post-and-rail", "rail fence", "picket", "paling" in the note | open posts and rails, or pickets; other timber fences stay boarded | - |
| Hedge behind a fence | "hedge behind" in a fence note | a hedge 1.1 m behind the fence | - |
| Growth on sod banks | sod-bank notes: hedge; gorse, hawthorn, scrub | a hedge on the top, or gorse and scrub over it | `survey_bank_growth` |
| Heights | "~0.9 m", "about 2 m high" in an edge note | that height instead of the low/mid/high class | - |

Sod banks and rock cuttings are rounded (a shoulder at 62 % of the height, turf over the top, ends tapered), a bank
at least 1.25 times as wide as it is tall, with bracken, gorse and heather on the face that looks at the road
(`bank_rounded`, `bank_face_growth`, `bank_face_growth_every_m`). A hedge on a bank is as wide as the bank's shoulder
(`hedge_on_bank_width`). Bridges the films show differently from bare stone are listed under `overrides` of the
"Bridges from the map" entry in `config/landmarks.yaml` (white parapets at Ballig and Barregarrow Bottom, white
railings at Ballaugh).

A race barrier the film saw (`pipeline/dressing.py` `survey_barriers`) is left out only across a real junction mouth,
not beside every mapped path that runs along the course. A scaffold stand (`landmark_models.stand`) keeps its lowest
row just under road level where the ground falls away. Where the survey's stations are off against mapped junctions
and footprints, the correction is an anchor in `data/film_anchors.csv`, applied by `tools/film_survey.py merge`
(docs/film-survey.md, "Alignment"). The sectors' station fixes of 12 Dec (up to +186 m at Barregarrow, +72 to
+135 m from Kirk Michael to Bishopscourt) are anchors there now.
### What the film survey drives beyond the edge type (accuracy pass, 12 Dec 2026)

`data/roadside_survey.csv` (the continuous per-side survey) also sets, each with a knob under `scenery`:

- **Buildings** (`pipeline/film_buildings.py`, `film_buildings`): each `building` row restyles the mapped building
  beside it (wall colour, roof, storeys, kind, read from the row's value and notes), or adds one where the map has
  none (footprint size ESTIMATED by kind, at the row's setback). `build/<section>/film_buildings.csv` lists both.
  One pub, one footprint (14 Dec, `film_buildings.one_pub`, review `docs/reviews/landmarks-top20.md` items 1-2): a
  `pub` or `hotel` row types only the one footprint chosen for it, whatever its film or confidence; within
  `pub_clear_m` (80 m) of a named pub (`pub_landmarks`) it types and adds nothing, and the build prints and lists the
  rows it dropped. No building is added from a row where a landmark's footprint stands (`landmark_blocks_add`). The
  pub audit of the same day re-typed five rows that the frames show are houses or a school, and Kate's Cottage's
  row (logged as the Creg-ny-Baa pub) became the cottage, with its film anchor re-checked (`data/film_anchors.csv`).
- **Hedge bases** (`hedge_bank_from_film`): `hedge_bank` gets a turf bank under the hedge, `hedge` goes down to the
  verge. Before, a random share of hedges stood on a bank.
- **Railings** (`survey_railings`): a `railings` edge is posts and rails in the colour the notes name, on a low wall
  where they say so; a wall whose notes mention railings gets them on top (heights ESTIMATED).
- **Trees** (`film_tree_clear`): where the `trees` rows say `trees_back` or `none`, the canopy map plants nothing
  within `film_trees_back_clear_m` (6 m) or `film_trees_none_clear_m` (20 m) of the road edge on that side.
- **Stations** (`data/film_anchors.csv`, applied by `tools/film_survey.py merge`): one film time to station curve
  per film, corrected by anchors checked against mapped buildings, junctions and bridges; every merge and build
  checks the rows against the map (docs/film-survey.md, "Alignment").

One bridge can be styled apart from the rest under `bridges: styles:` in `config/landmarks.yaml` (Ballaugh Bridge:
white railings on a low white wall). `tools/accuracy_check.py <build> --from --to` scores a section build against
the survey with the same film precedence as the generator.

### Village fronts: paint, frontage and shopfronts (villages pass, 12 Dec 2026)

Found by rendering each village beside the 2023 film at the film's own station (`tools/accuracy_sheet.py` method:
film time from the merged survey, not the first-pass frame label, which is 20 to 135 m out; the "s_23260" frame of the
house-types sheets is really 23,369 m).

- **Painted render is white.** `bld_render` is one texture tinted per house by vertex colour (`styles.FAMILY`). Its
  colour was 200, so a `render_white` house came out at albedo 0.5, as dark as the tarmac. Now 236 (`config/materials.yaml`),
  so white is about 228, cream (made paler) about 222, 216, 194. New looks seen in Kirk Michael: `render_blue_grey`,
  `render_mauve`, `render_teal` ("blue-grey", "grey-mauve", "teal" in a row's notes). ESTIMATED values; check in the game.
- **A `building_front` edge row claims its cells.** The value was not in `SURVEY_EDGE`, so the row was skipped and a
  lower-ranked row, the map or the front-garden rule (`dressing.front_boundaries`, which did not look at `sc.surveyed`)
  put a wall before a house the film has at the kerb. It is now a surveyed-open edge: nothing is drawn, no rule fills it.
- **Houses the film has at the pavement stand there** (`Scenery._fronts_to_pavement`, knob `scenery.fronts_to_pavement`):
  a mapped house 4 to 14 m back moves, with the houses joined to it, to the back of the pavement when its film building
  row has set-back 0 to 2, the best film edge row on at least two thirds of its cells is `building_front`, the row covers half the house's length, no other building
  stands nearer the road on its span, and the moved footprint touches no building or side road. Listed in the build log
  and noted in `buildings.csv`. Most of the 25 houses with a kerb-side row and a front more than 4 m back have a wall
  or hedge row in front (seen in the film), so they stay.
- **Houses matched to the film by hand** (`data/building_fronts.csv`, `Scenery._fronts_by_hand`, knob
  `scenery.building_fronts`; Chris, 12 Dec: "match the film notes to each house by hand in the data"). Film rows sit
  5-15 m along the road from the house they mean, so the rule above misses houses, and loosening it pulled a Crosby house
  to the kerb. One row per house, read frame by frame: `move` a mapped footprint (by its Overture id, 8 characters) to
  `setback_m` from the edge (never onto a drawn pavement; a neighbour overlapping its back is cut away), `keep` it,
  `add` a house the map lacks (8 m deep; film_buildings then styles it and adds no second one), or `clear` the houses
  added from film rows on a stretch. `storeys` and `wall` override the rows' look. Each row says what was seen (film,
  time) and what is estimated (the exact distance, an added footprint). Kirk Michael (22.9-23.7 km) and, 13 Dec, the
  Ballacraine-Ballaugh misses (16.6-27.0 km: barns, bungalows, a kerb-side range at Barregarrow, the Ballaugh approach
  cottages, Kirk Michael north terrace set back behind its gardens); 13 Dec, Ramsey to the Grandstand (Glencrutchery
  Road's north side, which the map lacks: three houses behind the wall and hedge; Ramsey's flats, brick office and
  pebble-dash terraces and the May Hill house recoloured; the Bedstead estate's red-brown roofs) and the house behind
  the hedge at 16,596 L moved back. An added house no film row styles (only a low-confidence row) is drawn as a house
  with windows, not the rule's windowless barn. Crosby builds byte-identical with and without the
  file. Where the 2023 survey row runs 15-35 m late against the mapped house it means (Cronk y Voddy to Bishopscourt),
  the row's stations were moved to the house in `data/roadside_survey.csv`, with the old stations in its notes.
  A survey building row of value `other` must not lie on a hand-added house (film_buildings has no size for it): such
  rows were given the value `garage_workshop` where they are sheds.
- **One-building rows style one building** (`film_buildings.SINGLE`): a chapel, pub, hotel, hall, shop row goes to the
  footprint nearest the road on its span (Kirk Michael: one chapel row made four stone buildings; Ramsey: one row made
  ten yellow pubs). House rows still lend their look to unsurveyed neighbours.
- **Shopfronts from the film.** A building whose film row calls it a house or terrace gets no shopfront (the rule gave
  one town terrace in twelve one); the old full-width pane is drawn in 3.5 m bays.

### Road islands (13 Dec 2026, Chris: "Yes, reshape the road at Braddan")

- `road.islands` (config/course.yaml; `build_track.road_islands`): a kerbed island the course passes on one side. The
  edge on its side is pulled in until it clears the kerb by `clear_m`, eased over `ramp_m`; the road narrows and its
  centre moves away from the island, so the far edge stays where it was. Stations, tangents, heights, the speed
  estimate, the shade test and so the grip groups are taken from the road before the pull; `ease_shift` (the map
  offsets) also excludes it. The island is drawn by the landmark tree with the same `map_tree` (`Landmarks._island`:
  a 45-degree mountable kerb, a paved apron, a grass dome, as SideRoads so it is drivable and collides as ground).
- Jubilee Oak, Braddan Bridge (2,632 m): kerb radius 3.5 m, the road 10.6 -> 5.0 m wide at the island over 29 rows,
  the oak on its map point with its white trunk pad. On its right the junction mouths (the ring's arcs, Braddan Road)
  stay tarmac; a paint-survey row stops the rule's side-road give-way line along the island's kerb.

### Edges after the bend eases and behind measured barriers (12 Dec 2026, review-v16t 4 and 6)

- **The map is read against its own road** (`scenery.map_offset_before_ease`): `build_track.ease_shift` gives, per
  station, how far the eases (`road.smooth_kinks`) moved the centre sideways; `Scenery.map_offset` adds it back before a
  mapped wall, fence or side road is judged to line the road (0-8 m) or meet it (a mouth). Without it the ease below
  Kate's brought a mapped wall from 8-9 m to 3.6-7.9 m off the edge, which then blocked 40 m of the film's bank at
  54,610-54,650 L, and at Kerrowmoar the end of the lane that meets the course on the left crossed the moved centre and
  made a second mouth at 33,026 R, cutting 10 m of the tall hedge. A lap check of the junctions alone: 388 mouths -> 387,
  33,022 R + 33,026 R + 33,028 L -> 33,021 R + 33,027 L (as v16s); the others move by a metre (20,903 R, 20,947 R, 38,555 L).
- **A film bank in front of a mapped wall** (`scenery.film_bank_before_mapped_wall`): a sod bank or rock the film sees at
  set-back 0-2 is drawn where a mapped wall or hedge stands 3-8 m back (and none nearer); the wall runs along its top or
  behind it. Before, such a wall blocked the bank: below Kate's 54,630-54,640 L and the Gooseneck 42,420-42,470 and
  42,660-42,700 L (the 21 such cells in v16t's film check).
- **The edge behind a measured barrier** (`scenery.edge_behind_barrier_fix`): where `config/dressing.yaml`
  `race_day.survey_barriers.setback_fixes` moves a barrier back, a film edge row of lower rank than the 2023 film's best
  (the other film, or the edge `_behind_barriers` infers from the next row) is not drawn nearer than that set-back.
  36,715-36,770 R and 37,712-37,760 R. Only at the fixes: lap-wide, barrier rows measured from the lane line would move
  real walls (Braddan 2,700-2,820 L).

### Banks, hedges and trees from the notes (item 5, 12 Dec 2026)

`pipeline/verdure.py` turns each edge row's note into traits, and `scenery._wall`, `_survey_edges`, `_survey_trees`
and `_tree` shape the stretch from them. SEEN: the words of the note. ESTIMATED: every number they become, and
everything where the note is silent (then the stretch's rule in `config/scenery_style.yaml`). One switch,
`scenery.film_verdure` (true); false draws banks, hedges and trees as before.

| The note says | The build draws |
| --- | --- |
| stone-faced, stone footing, earth-and-stone | the bank's steep lower face in stone (all of it); "stone" alone: about half; nothing said: a patch now and then (`bank_stone_patch_level`, 0.72; 2 = none) |
| mown, short or neat grass | a smoother bank, a clump only every 8 to 20 m |
| gorse, fuchsia, bracken or fern, bramble or ivy, hawthorn, heather, long grass, scrub | those plants on the bank's face and top (75 % between them, the stretch's mix the rest); yellow or flowering gorse in flower |
| dense, overgrown, thick, covered | clumps on the face twice as close |
| clipped, trimmed, neat, privet (hedges) | a nearly level top, upright faces, a short fringe, no sprays, half the hedgerow trees |
| overgrown, ragged, tall, thorn, gappy, with trees (hedges) | a top that swells and dips, gaps, shoots left to grow, a thorn or bramble bush out of the top every 8 to 25 m |
| ash, sycamore, beech, oak, conifers, pines, willow ... (edge and `trees` rows) | those species (70 %), the stretch's mix the rest |
| large, mature, tall, tunnel / small, young, scrubby | trees 1.25 x / 0.75 x the usual height |
| scattered, the odd tree / dense, a line, an avenue | spacing 1.7 x / 0.8 x |

- **Sod hedge section**: foot, a steep lower face to 45 % of the height, a battered upper face, a rounded shoulder
  and a ridge; each line wanders along the bank without repeating and the crest slumps now and then. The far side
  is two plain faces. Long June grass (new), bracken and bramble stand on every face; the top carries gorse,
  fuchsia, bramble, hawthorn and grass by stretch (`gorse_banks`, `exposed`). Shrub atlas `veg_shrubs`: 8 looks,
  two drawings each (grass, fuchsia, bramble and hawthorn added; our own art from the CC0 leaf scans).
- **Hedges**: a random wander in place of two sine waves, on the top, the faces and the leaf colour; the face
  away from the road is one plain face without sprays; clumps of grass, bracken and bramble at the road-side foot.
- **Trees at the road**: a tree the film puts at the edge has the species' full crown on every card, leaves from
  2.5 to 3 m and a stouter trunk. Where the film says the canopy closes over the road (`canopy_over_road`, "trees
  overhead") the trees are 12 to 17 m and their crowns reach past the centre line. A crown over the carriageway
  starts 4.65 m above it; before, `clear_carriageway` deleted any crown card that dipped under 4.2 m over the
  road, so the trees nearest the road lost their crowns. A lifted tree gets low growth round its stem on the
  sides away from the road.
- **Paid for with trunks**: beyond `trunk_full_m` (35 m) from the centre line a trunk is 6 triangles (was 20)
  and the tree has 4 leaf clusters (was 6); only trees within 25 m cast a trunk shadow.
- **Mountain cut slopes** (`_cut_slope`): rough grass tussocks every 2 to 5 m between the heather and gorse.

### Manx banks in place of hedge shells (capture review 0.19.2 WP1, 13 Dec 2026)

The capture review found hedge shells in 43 % of the 500 captures: 2-3 m lime walls where the films mostly show a sod
bank of about 1-1.5 m topped with gorse, bramble and low thorn. One switch, `scenery.manx_banks` (config/course.yaml).
`enabled: false` gives the 0.19.2 drawing. `skip_m` leaves 40.9-49.9 km as before (the Mountain walls work).

| Part | Before | Now |
| --- | --- | --- |
| Height of a "high" film row (over 1.5 m, open-ended) | hedge 2.3 m, hedge bank 2.4 m (29 km of the lap) | 1.8 / 1.9 m (`classes`); a height the note states still wins |
| Unclipped film `hedge_bank` (`scenery._manx_bank`) | a 2.4 m hedge shell grown down over a low turf step | a turfed bank `bank_m` 0.9-1.3 m, its face clothed as every bank, and on top lengths of low hedge (`hedge_piece_m` 6-22 m) with gaps (`gap_share` 0.35, x0.4 where the note says dense or tall) of gorse (15 % in flower), bramble and the odd hawthorn |
| Sod bank the note gives gorse or scrub | the survey's scrub pass (a clump every 1.5-3.5 m, up to 1.5 m) over the bank's own top clumps: a row of 2 m cones (Barregarrow right) | one growth: the top clumps, `bank_top_gap_x` 1.6 further apart, `bank_top_h_x` 0.65 as tall |
| Mapped (OSM) hedge | drawn first; it blocked the film's own edge (59,220-59,480 m L: the 2023 film's gorse-topped bank was the map's 1.7 m shell) | drawn after the film edges, and not where the film drew its own wall, bank or hedge within 4.5 m of the road (`film_before_mapped_hedge`) |
| Leaf colour of film hedges | lime under the legacy shader | vertex colour x `leaf_tint` [0.9, 0.84, 0.78] (body, crown, fringe) |
| A note height after "fence", "board", "post", "gate" | taken as the bank's (58,723 m L: a 1.8 m bank from the fence on top) | ignored; the class height stands |

Clipped hedge banks ("clipped hedge on bank", garden privet) keep the old drawing at the new height. The survey rows
were not re-classed: the `hedge:high` notes mostly describe tall hedges with trees (Bishopscourt, Bray Hill), so the
heights come down in the config, and the notes that state a height keep it.

SEEN: 2023 onboard 412.9 s (Barregarrow), 1171.0 s (Brandish), 1224.2-1226.9 s (Bedstead): banks with gorse, ragged
tops. ESTIMATED: every number above.

Cost (section builds, Full detail, worst 180-degree view, off -> on): Brandish 111,378 -> 111,240 triangles;
Signpost to the Nook 288,706 -> 288,524; Barregarrow 229,277 -> 227,369; Glen Helen 422,102 -> 420,320; Westwood
227,545 -> 227,279; Bishopscourt 234,207 -> 234,733; Ballacrye 289,508 -> 290,718; objects -2 to +1 per view (first
pass, before the sod-bank growth and mapped-hedge parts; final numbers in out/hedges_manx/budget.txt, not committed).
Before/after renders and film sheets: out/hedges_manx/ (not committed).

To check in the game: hedge banks at Bedstead, Barregarrow and Bishopscourt against the films; the gaps' gorse clumps
at speed (Shrubs draw distance); frame rate unchanged.

**By the film's class (0.22.0, review-v0.21.0 finding 1).** 0.21.0 put the gappy, gorse-topped bank on every unclipped
film hedge bank and the lower `classes` heights on every film hedge: 253 station-sides the films class as tall, dense
hedge bank fell under 1.5 m (2,990 L, 26,840 R against the 2023 film). Now each film run gets its form from its own
row (`scenery._manx_form_of`, `manx_banks.by_class`; `enabled: false` = as 0.21.0):

| Form | When (the row's class and note) | Drawn |
| --- | --- | --- |
| gorse | the note names gorse, scrub, bracken, heather or whin, nothing tall or dense, class low or mid | the gappy Manx bank at the `classes` heights; a sod bank so noted: one growth on top |
| tall_gorse | gorse or scrub named, and class high, a `solid` word or a stated height of 1.6 m or more (Bedstead 59,219-59,485 L) | the Manx bank, gaps x `dense_gap_factor`, at the `survey_heights` height |
| solid | no gorse named; class high, or tall, dense, clipped, ivy, trees in the note | the 0.20.0 solid hedge over its bank, at the `survey_heights` height |
| default | nothing said either way | the 0.20.0 form; ESTIMATED |

Bramble alone does not make a gorse bank (the films' "hawthorn and bramble hedgerow" is a hedge). The leaf tint and the
mapped hedges' order stay for every form. Each run's form and basis (SEEN where the class or note decided it, ESTIMATED
for the default) is written to `build/<section>/manx_forms.csv`. The height check (`tools/film_check.py`) now counts
the gorse and scrub clumps in a hedge bank's gaps as the hedge where no hedge body stands in the station
(`--no-growth` = as before); a sod bank's class is the bank's own, so its top growth is not counted.

To check in the game: crowns over the road at 4.65 m from the rider's eye (Glen Helen, Ballacrye, Glen Duff,
Lezayre); the shrub cards on bank faces at speed (pop-in at the Shrubs draw distance); frame rate in the tunnels.

## Near-road trees (14 Dec 2026)

Faults (review-v0.20.0 item 5; capture review 0.19.2 WP8, family D): crown card planes seen edge-on, flat-slab trunks,
regular lime crowns, no dappled shade. `scenery.near_trees` (config/course.yaml); `enabled: false` = as 0.21.0. Each part
applies to trees within `within_m` (30) of the road edge. Each tree uses its own random generator, so switching any part
on or off moves nothing else in the scenery.

| Part | What it does | Cause it fixes (seen in the offline renders) |
| --- | --- | --- |
| `trunk_sides` (8), `trunk_into_crown` (0.3) | A round, smooth-shaded trunk (was 5 sides), with a mid ring so it tapers and bends in two steps. It is carried up 30 % of the crown, past the stem painted on the crown cards | The painted stem stood 1-2 m above the old 0.6 m stub as three flat planks: the "slab" |
| `card_align` | The three crown silhouettes stand at 30/90/150 degrees to the road (was a random turn) | One card in three was within 15 degrees of edge-on on the approach |
| `cluster_face` (1.2) | Leaf clusters are turned toward the rider coming up the road | Clusters at the crown's sides read as pale smeared strips |
| `mirror`, `tint` | Each card's drawing is mirrored at random. A per-tree vertex tint (value 0.78-1.0, a little less yellow) is applied | Neighbouring trees of a species were one drawing, one lime |
| `dapple` | Crown shadow hulls get a leaf-gap cut-out (`shadow_dapple`, `textures.dapple_texture`, 9 m tile, 36 % open per layer), a ragged 9-sided ring, kind `TreeDapple`, `ShadowObject=(Static, Texture)` | The road under a canopy showed a hard hexagonal blob |

**Why not a baked shade decal on the road.** A decal would be a blended layer over the road at the rider's feet, which is
the largest screen area on all three screens: overdraw where it costs most. It would also z-fight with the road, darken
twice where the hull shadows already fall, and stay put as the sun moves. The dapple lives in the shadow pass instead:
about 1,300 hulls per 550 m of wooded road, 18 triangles each, alpha-tested only in the shadow map, never drawn.

Cost (550 m section builds, `tools/view_budget.py --step 25`, the section's worst 180-degree view, switch off then on;
the counts include the shadow-only TreeShadow/TreeDapple hulls, which are never drawn):

| Section | Near-road trees | Triangles, worst view | Objects, worst view |
| --- | --- | --- | --- |
| Union Mills 4.05-4.6 km | 276 | 332,676 -> 344,268 (+11.6 k) | 221 -> 225 |
| Ballacraine to Laurel Bank 12.05-12.7 km | 492 | 349,840 -> 367,702 (+17.9 k) | 222 -> 225 |
| Glen Helen 14.95-15.5 km | 551 | 302,065 -> 325,473 (+23.4 k) | 156 -> 160 |
| Ballacrye 28.55-29.1 km | 355 | 310,730 -> 321,560 (+10.8 k) | 161 -> 165 |
| Milntown 36.3-36.85 km | 293 | 321,526 -> 332,822 (+11.3 k) | 186 -> 189 |
| Governor's 59.5-60.05 km | 559 | 416,830 -> 438,328 (+21.5 k) | 205 -> 208 |

About 40 triangles per near-road tree; most of it is the 8-sided, three-piece trunk (48 triangles, was 20). The lap's
worst view (about 1.21 M) sees at most about 2,000 near-road trees, so it gains up to about 85 k (about 1.29 M, under
the 1.5 M budget; ESTIMATED, check with the next lap build). Objects: +3 to +4 a view (one TreeDapple object a chunk). Leaf
cards: same count and size, so the same alpha overdraw. Turning the clusters toward the rider shows a little more of
each card. Renders and film sheets: `out/trees_near/` (not committed). Braddan (2.2-2.75 km) was not measured: its
section build stops at the Jubilee Oak island cut, with the switch off as well as on.

To check in the game:

- whether `ShadowObject=(Static, Texture)` casts the cut-out. If it is cast as solid, the shade is the old blob (ragged
  now), no worse;
- the sun flecks at Shadows Medium (shadow-map resolution) and whether they shimmer at speed;
- fps in the Glen Helen and Ballacraine tunnels against 0.21.0.

## Tree form v2 (15 Dec 2026)

Fault: in the 0.30.0 renders (Braddan Bridge, Glen Helen, Sarah's Cottage, Greeba Castle, Cronk-y-Voddy) the near trees
read as blobby, evenly lit crowns of leaf cards on thin straight trunks. SEEN in the films (2023 onboard 7,300 m R,
9,000 m Greeba, 15,200 m and 15,900 m Glen Helen to Creg Willey's, 28,800 m and 33,700 m Ballaugh-Sulby tunnels;
Harrison 15,900 m): thick stems that lean, most of them toward the road; ivy up the stem to the fork; a few big limbs
carrying separate masses of leaves with sky and dark limbs between; each mass lit on top and dark beneath; the heart and
underside of the crown near black-olive; dieback ash with bare twig tops. ESTIMATED: every number below.

Two switches, both on:

| Switch | What it does |
| --- | --- |
| `settings.tree_form_v2` (config/materials.yaml; texture step) | `leafart.crown_v2`: each broadleaf crown cell drawn from a branch skeleton per species (`leafart.FORM`): a thick stem to a fork, primary limbs at the species' angle (ash upswept 22-42 degrees, oak spreading 48-78, beech layered and flat masses, sycamore and horse chestnut dense, hawthorn and elder wind-bent: low on the windward side, streaming to leeward), leaf masses spread over the outline and dropped in coherent windows (gap share by species: ash 0.5, oak 0.3, beech 0.18, sycamore 0.16), a limb out to every mass (and to half the dropped ones: bare limbs in the gaps), each mass its own hue; then a crown-scale occlusion (`crown_occlusion`: the heart and the underside darkened from the drawn coverage). `pine_v2`: Scots pine as a grey-brown stem turning orange-red in the crown, 7-10 limbs with flat needle plates lit on top. Leaf clusters (`veg_clusters`): the same occlusion, a lobed outline and windows, whole leaves removed so every edge is leaf-shaped. Same atlases, cells and UVs. Cone species and the cypress keep the v16r drawing |
| `scenery.near_trees.form_v2` (config/course.yaml; scenery build) | Every broadleaf tree leans 1-7 degrees, 60 % of those within 8 m of the edge toward the road, the stem carrying the lean to the crown (a crown not lifted clear of the road is not leaned into it); stronger taper (0.5) and root flare; roadside film trees' stems by species girth (oak 1.3, sycamore and beech 1.2). Ivy: 30 % of near-road broadleaf trees, 85 % where a film note names ivy (`Scenery._ivy_at`), the bark's vertex colour x [0.40, 0.52, 0.30] up 35-90 % of the stem, fading over 1.5 m. Near limbs fork once (+3-sided branch). Crown cards: vertex value 0.70 at the foot to 1.04 at the top; clusters 0.68-1.05 by height in the crown; a per-card hue wander (0.05); the per-tree tint on every tree, not only those within 30 m. Clusters per tree 12 roadside / 9 near (were 14 / 11): pays for the forks in alpha area |

**Vertex colour on the leaf atlases.** `veg_crowns` and `veg_clusters` were IBL materials with VERTEXCOLOR off
(`textures.vertex_colour_ignored` listed both), so the game dropped the 14 Dec per-tree tint: it showed only offline.
`pbr.scenery.materials.veg_crowns/veg_clusters: {vertex_colour: true}` turns it on (veg_shrubs and hedge_edge are
cut-outs drawn with it already). To check in the game: crowns darker beneath, trees not all one green; if the leaves turn
black or white, set both back to `{}` (the vertex shading is then lost, nothing else).

Cost: see the table below (section builds, `tools/alpha_cost.py`, the rig's three screens, switch off then on).
Each tree draws from its own generator, so switching either part moves nothing else in the scenery.

| Section (550 m) | Worst view triangles off -> on (`view_budget.py --step 25`) | Objects | Alpha area at three stations, off -> on (`alpha_cost.py`, foliage kinds) |
| --- | --- | --- | --- |
| Greeba 8.80-9.35 km | 487,171 -> 496,019 (+8.8 k) | 218 -> 219 | 8,950: 12.64 -> 13.31; 9,050: 13.65 -> 13.60; 9,200: 9.30 -> 9.93 |
| Glen Helen 14.95-15.5 km | 355,021 -> 363,323 (+8.3 k) | 188 -> 187 | 15,050: 16.94 -> 16.69; 15,200: 20.26 -> 19.75; 15,350: 16.55 -> 16.26 |
| Creg Willey's 15.7-16.25 km | 363,817 -> 373,693 (+9.9 k) | 189 -> 188 | 15,850: 11.91 -> 11.35; 15,950: 8.26 -> 8.58; 16,050: 6.05 -> 5.92 |
| Ballaugh-Sulby 28.55-29.1 km | 324,262 -> 325,800 (+1.5 k) | 182 -> 182 | 28,700: 10.49 -> 9.23; 28,850: 12.43 -> 12.23; 29,000: 10.55 -> 9.39 |
| Governor's 59.55-60.1 km | 518,734 -> 530,116 (+11.4 k) | 251 -> 250 | 59,900: 23.16 -> 22.02; 59,980: 20.54 -> 20.04; 60,050: 7.62 -> 7.49 |

Alpha area: 12 of 15 stations down (by up to 12 %), Greeba 8,950 and 9,200 up 5-7 % (crowns leaning into the view from
the road side) and 15,950 up 4 %; summed over the 15 stations 200.3 -> 195.8 (-2.3 %). Triangles +0.5-2.7 % of the worst
view (the forked limbs and the trunks' extra flare; the clusters fall); lap-wide ESTIMATED +15-25 k in the worst view.
Textures: no new file, no size change.

### Tree form v2 fixes (15 Dec 2026, review-v0.32.0 finding 4)

Found by rendering 0.32.0 with the crown and cluster atlases replaced one way at a time (`--tex-overlay`: pale texels
removed; every bark map magenta; each crown cell a flat colour; the crown atlas written as its own u, v). Sheets in
the scratchpad `treefix/` (`ba_7280_trees.png`, `ba_7500.png`, `ba_12540.png`, `ba_7280_full_geom.png`).

| Artefact | Cause (SEEN in the test renders) | Fix (switch, on) |
| --- | --- | --- |
| Pale squares on crowns (Crosby 7,280 L, 7,500) | The blossom of elder and horse chestnut (`trees.SPECIES` flowers): `leafart._flowers` stamped solid 4-14 px squares of near-white AFTER `crown_occlusion`, so the darkened heart and underside carried full-white squares (0.92 % of the crown atlas's opaque texels near white). With those texels removed the squares went; not the IBL specular (the leaf metal/rough map is metal 0, and the squares stayed with the same material) | `settings.tree_form_v2_fix.flowers`: `_flower_heads` before the shade, on the front leaves, as loose heads of 1-2 px florets (elder a flat umbel, horse chestnut an upright candle, `flower_form`); near-white 0.92 -> 0.60 % (the rest is birch bark and dieback twigs), clusters 0.89 -> 0.26 % |
| Flat tan box beside a trunk (7,300 L) | A crown card (the cell colours showed it): the stem painted from the card foot to the fork, wider than the 3D trunk's top (about 0.6-0.8 m against 0.4 m) and offset from the leaning 3D stem, on three crossed cards, with per-row banding | `settings.tree_form_v2_fix.stem`: no stem below the fork on the card (drawn on a scratch canvas, so every leaf mass stays as it was); `scenery.near_trees.form_v2.trunk_to_fork`: the broadleaf 3D trunk goes up to the highest fork the drawings can have (`trees.fork_share`; e.g. oak 0.28 of the card on roadside trees, 0.44 where the second drawing is mixed in). Same triangles |
| Pale flat planes overhead (Ballaspur 12,540) | Partly the painted limbs, which took only half the crown shade (0.55 + 0.45 k) and stood out pale against the darkened leaves; mostly crown cards seen nearly edge-on from below (u, v render: mid-cell texels), where the mipmapped leaves average to one flat colour | `settings.tree_form_v2_fix.bark_shade`: the painted limbs take the full shade (not the pine's red stem). The edge-on cards stay: OPEN (an underside card on crowns over the road, at a fill cost to measure) |

The fixes are in the albedo, so they hold on the game's L2IBLSTANDARD foliage as they do offline: the shader multiplies
the albedo by the vertex colour (card_shade) and lights it, and its translucency passes light through the same texels,
so a dark floret or limb stays dark lit from the front and from behind. Florets of 1-2 px also blend into the leaves in
the first mips instead of surviving as blocks, as the 4-14 px squares did. Cost: no triangles, no new texture; the
crown atlas's opaque share 37.8 -> 37.2 % (the stem off the cards). The leaf grade re-levels the atlases after the
change: clusters about 5 sRGB lighter on average, crowns about 1.

## Near-field hedgerow foliage (14 Dec 2026)

Hedges and sod banks within about 20 m of the rider read as textured shapes: a leaf-textured shell with a fringe strip, a
turf bank with a few shrub clumps. The 2023 and 2025 onboards show, at TT time, sprigs and whippy shoots standing out of
every uncut hedge face and top, hawthorn in May blossom (2023 film 418.9 s, Handley's), long grass, cow parsley and red
campion at the feet, ferns and foxgloves on bank faces, gorse on the sod-bank tops (Barregarrow, Sulby 634 s), ivy over
stone walls. `pipeline/hedgerow.py` places them; `pipeline/hedgeart.py` draws them (atlas `veg_hedge`, docs/textures.md
"Hedgerow plants"). Switch: `scenery.near_tufts` (config/course.yaml), **on, lap-wide, at `density: high`** (Chris, 14
Dec: switch everything on; `low` or `enabled: false` after the fps run if it costs).

| Edge (from `Scenery.edge_log`) | Drawn |
| --- | --- |
| Hedge | face sprigs (hawthorn, blossom, bramble, shoots) rooted inside the face, leaning out toward the road; shoots and sprigs out of the top (the silhouette); long grass, cow parsley, campion, nettles at the road-side foot of a hedge on the ground |
| Sod bank (not a Mountain cut slope) | grass, ferns, campion, foxgloves, gorse on the road face (only its low face under a hedge); gorse, grass, foxgloves along the top of a bank with no hedge on it; the foot as a hedge |
| Stone wall | only where the survey notes say ivy or fern: ivy trailing over the top and mats on the face; hart's-tongue ferns |

- **Where:** the edge's road face within `reach_m` (6 m) of the road edge; below `moor_bank_above_m` (230 m: MoorCover
  dresses the Mountain) unless `moor: true`; no card reaches closer than 0.1-0.2 m to the road edge (cards turned toward
  the road's line and narrowed where room is tight; `tests/test_hedgerow.py`); foot plants not on junction-mouth or pit
  tarmac. A hedge that `_wall` logs and then draws as a bank with a hedge (or a Manx bank's pieces and gaps) is skipped:
  its drawn parts are logged again.
- **Density from the film survey** (the best row for the 10 m and side, as `_survey_edges`): clipped, trimmed, privet
  hedges x0.25 on the face and x0.1 on the top; dense, overgrown, tall x1.4 / x1.5; mown banks short and sparse at the
  foot; gorse, bramble, fern, foxglove, ivy, hawthorn, flowers, nettles in the note raise those plants; no row (map or
  rule edges) x`unsurveyed` (0.6). Per metre of edge (`levels`): high 0.9 face, 0.5 top, 1.2 foot, 1.0 ivy; low 0.45,
  0.25, 0.6, 0.5. `build/<section>/near_tufts.csv` lists every tuft (place, plant, part, edge, LOD1).
- **Cost control:** one atlas; kind `NearTufts` in 30 m world cells (`chunk_grid`); two levels (`performance.lod.kinds
  NearTufts: {switch_m: 20}`, `draw_m NearTufts: 45`, both + the cell's radius from its centre): LOD0 every tuft as two
  crossed double-sided cards (8 triangles), LOD1 `lod1_share` (0.3, the tallest first) as one card facing the road (2
  triangles); Full track detail only (`detail: NearTufts: full`, so Track Detail High drops it); no shadow.

SEEN: the plants and where they grow (films; survey notes). ESTIMATED: every rate, size, share and position.

**Measured cost (14 Dec 2026, section builds of 0.32 staging, `tools/alpha_cost.py`: the rider's eye 1.15 m up, the
rig's three screens, the game's draw and LOD rules).** NearTufts per 180-degree view at `high`:

| Spot | Stations | Objects | Triangles | Alpha (screens of overdraw) |
| --- | --- | --- | --- | --- |
| Bray Hill (walls, little hedge) | 250-350 | 0-1 | 0-112 | 0.00-0.02 |
| Glen Vine / Crosby | 6300-7400 | 3-5 | 124-1,396 | 0.00-0.34 |
| Handley's / Barregarrow | 19300-20400 | 3-4 | 1,660-3,632 | 0.25-0.89 |
| Ballaugh approach | 26600-27000 | 3-4 | 1,654-1,910 | 0.32-0.54 |
| Sulby straight | 31200-31800 | 1-4 | 46-1,570 | 0.00-0.28 |

`low` at Handley's: 3-4 objects, 850-1,776 triangles, 0.13-0.39 alpha (about half of `high`). For scale, the trees and
shrubs already there add 1.4-12.5 screens of alpha in the same views; NearTufts adds at most +0.9 (+12 %) at the
densest spot and under +5 % in most. Triangles and objects are far inside the budget (1.5 M, 1,200).
Lap-wide (ESTIMATED from the five sections and the survey: 60.1 km of hedge, bank and ivy-wall sides below 230 m):
about 165,000 tufts at `high` (82,000 at `low`), about 1.3 M LOD0 and 0.1 M LOD1 triangles in the GMTs, and about
2,000 LOD0 + 1,900 LOD1 instances (30 m cells); only the 1-5 nearest are drawn per view. Section build time: about
+1 minute per 1.5 km. To check in game: fps at Handley's and Ballaugh; the LOD pop at 20 m plus the cell radius; whether
sparse atlas cells fill in at low mips (`write_dds` keeps whole-atlas coverage).

### Clipped hedges stay clipped (15 Dec 2026, review-v0.32.0 finding 2)

0.32.0 dressed clipped and trimmed hedges as wild flowering banks (Cronk y Voddy 16,800 L, Kirk Michael 22,960 L, Sulby
30,900 R, the Grandstand 60,560 R). The 2023 frames of those four (358, 479.8, 625.9, 1265.6 s; SEEN) show smooth faces
with nothing standing out, a level top against the sky and a clean foot at the kerb or pavement. Causes (COMPUTED from
0.32.0's `near_tufts.csv`): the clipped factors left a lot (face x0.25, foot x0.6 of long grass, cow parsley, campion
and nettles: 116 tufts on the 110 m at Cronk y Voddy, 79 of them at the foot); "clipped" came from the best row's words
only (where the films disagree the other row could win); the bank face beside or under the hedge kept its flowers; and
upper-face and top sprigs stood up to 1 m over the hedge's top, dark against the sky (`r_10640` L).

Switch `scenery.near_tufts.clipped_v2` (`enabled: false` = as 0.32.0):

| Knob | Default | What |
| --- | --- | --- |
| `any_row` | true | clipped where ANY film edge row covering the 10 m cell (either film, any confidence) says clipped, trimmed, neat, manicured, privet, laurel, conifer (`hedgerow.says_clipped`; not "unclipped", "overgrown", "ragged") |
| `face` | 0.03 | face sprigs on a clipped hedge (x `face_per_m`): short (x0.6) and close in, no blossom |
| `top` | 0.0 | top sprigs on a clipped hedge |
| `foot` | 0.15 | foot plants of a clipped hedge: short grass only, half height |
| `bank_face` | 0.15 | bank-face plants in a clipped cell (the bank under or beside the hedge): grass only |
| `top_above_m` / `wild_top_above_m` | 0.15 / 0.45 | no face or top sprig of a hedge stands more than this over the drawn top (clipped / not) |
| `wild_top_scale` | 0.75 | top sprigs of an unclipped hedge this much shorter |

**`veg_hedge` on the IBL shader.** config/materials.yaml lists `veg_hedge` in the IBL `foliage` group (and `group:
vcol`, which is on), but `pipeline/textures.py` drew it on the legacy shader whatever the selection said (its branch
never wrote the IBL version; the review blamed `vcol_group`, which is on). Now it is written as `hedge_edge` and the tree
atlases are: L2IBLSTANDARD cut-out (`smc_veg_hedge_Alba`, leaf AO/spec and metal/rough) with VERTEXCOLOR on, so the
plants are lit as the IBL hedge faces and crowns around them. Back to legacy: `pbr.scenery.legacy: [veg_hedge]` (then
`textures.py lap --only smc_`), or `windows/ibl_switch.py --legacy foliage` in an installed build. Needs the texture
step of a lap build; the offline renders here used 0.32.0's textures, so they still show the legacy plants.

Measured (15 Dec, section builds against the 0.32.0 lap backup, `near_tufts.csv`, `tools/alpha_cost.py`): tufts on the
clipped hedges Cronk y Voddy 16,760-16,870 L 116 -> 28 (24 of them short grass at the foot), Kirk Michael 22,940-22,980 L
32 -> 7, the Grandstand 60,480-60,625 R 86 -> 26; NearTufts in the view at 16,760: 948 -> 482 triangles, alpha 0.27 ->
0.06 screens. Uncut hedges and banks keep their plants (Cronk y Voddy's gorse bank before 16,768 L).

## Edge faces v2 (15 Dec 2026, review-v0.31.0 delta 3)

review-v0.31.0 ranked third "hedges and banks still read as moss on rock" (220 R Park Avenue, 28,000 Ballaugh, 37,700 L,
59,400 the glazed block). The 0.32.0 hedgerow plants stand in front of the faces; the faces themselves were unchanged.
**What the faces were** (offline renders of 0.31.0 against the 2023 onboard at 220, 3,900, 16,780, 28,000, 32,960,
37,700, 41,500, 59,400):

- **Hedges** (`hedge`, every clipped and uncut hedge, the hedge on a hedge bank): the face map (`leafart.hedge_mass`) drew
  each bough as a lit ball 0.22-0.55 m across over near-black hollows (0.26-0.34 of the darkest green), its front boughs
  with pale yellow tips, and a 0.22 m dome per bough in the normal map. At 5-30 m that is rounded stones outlined in
  black with yellow-gold flecks: moss on rock. SEEN in the films (220 R, 3,880 L, 16,800 R, 28,000 L, 32,960 R, 37,740 L,
  59,420 L): a leafy face, leaves 4-8 cm, light and shade wandering softly over 0.5-2.5 m, shadows a deep but still
  saturated green, no ball outlines. The mean colour was not the problem (render hedge/road 0.60, 0.63, 0.35 against the
  film's 0.61, 0.65, 0.40 at 28,000).
- **Sod banks** (`bank`, the steep lower and battered upper face of every lowland sod and hedge bank; the top is
  `grass_verge`): a 16 m macro with near-black blotches and a teal cast (b_bank, var 0.22, hue 0.08) on a dark olive, the
  turf grain 15 % coursed stone (rock_wall_05 in d_sod), and, where the note says nothing of stone, a run of mossy-green
  `stone_wall` on the lower face along 8 % of the bank (`bank_stone_patch_level` 0.72). At 41,500 L: a dark stony,
  blue-green face where both films show grass, gorse and bracken.
- **The Mountain's cut slopes** (`moor_bank`) are another material and were left alone here (see "Mountain cut-bank
  faces" below).

**Switches (all on; off = 0.32.0):**

| Switch | What | Cost |
| --- | --- | --- |
| `texture_budget.items.hedge_face_v2` (config/materials.yaml) | hedge face map: boughs 0.12-0.34 m in denser layers, hollows at 0.4-0.5 of the dark green (`interior`, `hole`), half the ball shading (`relief`), a soft +-16 % light-and-shade blotch over 0.6-2.5 m (`blotch`, `blotch_m`), leaf sprites x1.25 (`scale`), pale tips 0.25 -> 0.06, domes 0.22 -> 0.08 m, normal 0.8 -> 0.45 | same maps, same sizes: +0 MB |
| `texture_budget.items.bank_face_v2` (config/materials.yaml) | bank face: macro var 0.12, hue 0.04 with the verge's straw-and-green patches; colour [84, 97, 58] -> [92, 104, 60]; stone in 5 % of the turf grain (was 15 %) | +0 MB |
| `scenery.edge_faces` (config/course.yaml) | unnoted stone patches on sod-bank faces: `bank_stone_patch_level` 0.72 -> 0.88 (8 % -> 2.3 % of the length), tinted damp grey slate (`stone_tint`) instead of green. Rows that say stone-faced or stone keep theirs | faces move between `bank` and `stone_wall` in the same chunk: +-0 triangles, at most one object a chunk fewer |

No alpha added (the faces are opaque; `tools/alpha_cost.py` unchanged). The new `hedge_mass` arguments default to the
old drawing, so `hedge_face_v2` off rebuilds the 0.32.0 maps bit for bit. Rebuild: the texture step (`textures.py lap`)
for the maps, the scenery build for `edge_faces`.

SEEN: the kinds of face per place (frames above, survey rows). ESTIMATED: every number. Offline renders and
film | before | after sheets: see the 0.33 findings (scratch, not committed). In the offline renderer the sky-facing crown
of a tall hedge still reads pale grey-green at a grazing angle (59,400 L): that is mostly the renderer's Fresnel sheen
(docs/offline-render.md, "Sheen on legacy materials"; without it the same crown renders leaf-green).
**To check in the game:** hedge faces at 220 R, 3,900 L, 28,000 L, 59,400 L in sun and shade; that the face does not
read as one flat green past 20 m; bank faces at 41,500 L and Glen Helen.

## Mountain cut-bank faces and film hedge heights (15 Dec 2026)

**Cut-bank faces.** The Mountain's cut slopes (`moor_bank`: the face, top and back of every cut slope, and the moor sod
banks above `moor_bank_above_m`) read as a raw cut, grey gravel and cobbles, at 5-30 m (0.31.0 offline renders at
44,500 L, 46,600 L, 52,640 L, 53,000 L). SEEN in the 2023 onboard at 44,500, 46,600, 48,800, 50,950, 52,640, 53,000,
53,600 and 54,400 (and the survey rows 44,170-54,830 L: "grass and heather bank", "grass/gorse", "heather and grass"):
every face grown over, grass and straw falling down it, heather in darker drifts, bilberry and bracken green; bare
earth only in places ("bare earth scars" 44,336-44,629 L, "red earth at foot" on some ison rows, rock at 51,024 L).

Cause (the same way as the edge-faces pass): `moor_bank` drew the ground's maps (`maps_of: scrub`), all made for flat
ground seen at a grazing angle:

- the macro `b_scrub` is the moor mosaic, a top-down view: tussocks as round clumps with dark rims, grey stones, sheep
  paths, peat scars and a blue-grey 7-40 m drift. Stood up on a face seen square-on they are cobbles in a cut;
- the grain `d_moor` (the photo of short grass from above, 2 m tile, luma std 0.23) is pale fibres over dark gaps, and
  with its strong normal map (normal 1.0) a face seen square-on at 3-15 m speckles like gravel. This was most of it;
- not the cause: the mean colour (unchanged, below), the vertex colour (the same moor drifts as the ground), the
  geometry (the six-row profile is smooth; the toe reads darker because it faces down, lighting, not texture), stone
  share (`rock` faces only where a row says rock).

**Switch** `texture_budget.items.moor_bank_face` (config/materials.yaml, on; off = the ground's maps as 0.32.0): `moor_bank`
gets its own maps. Macro `texgen.macro_moor_face` (32 m tile, 2048 px, 1.6 cm a texel): green grass and straw mixed over
0.3-4 m and streaked down the face (`streak` 0.28), heather in soft dark-olive drifts (`heather` 0.22, ragged edges, never
solid), bilberry (0.07) and bracken (0.06) green; no tussock rings, stones, paths or blue drift; `peat` 0 (bare earth
belongs where the notes put it, see "Still open"). Grain `details.moor_face` (`texgen.moor_face`, 2 m tile, 2048 px,
brightness only): blades 8-24 cm laid down the face, gaps a shaded green-brown rather than black, soft tufts 0.12-0.5 m
(`clumps` 0.14), contrast 0.9, normal 0.7. Colour `[94, 91, 78]` as `moor_film`, so `moor_value` and the moor's
brightness are untouched (Chris: judge the brightness in the game).

**Mean colour, before and after** (the maps, sRGB 0-255, base x grain x 2 as the shader draws it): before
(b_scrub x d_moor) 93.8, 91.1, 77.0; after (b_moor_bank x d_moor_face) 93.5, 90.9, 76.8; linear base 0.1157, 0.1076,
0.0767 against 0.1155, 0.1078, 0.0775. The same within 0.3 of 255: structure and pattern only. On screen (offline
render, a box on the left face at 44,500, 46,600, 50,950, 52,640, 53,000, 53,600, 54,400): before 91-121, 96-124, 81-104,
after 87-116, 93-119, 77-96, i.e. 2-5 sRGB darker with the same albedo (the old normal map lit the pale fibres' edges:
speckle), saturation 0.12-0.20 -> 0.17-0.20 (less grey), fine detail (luma minus a 9 px mean, std) 6.3-11.4 -> 5.7-10.6.
48,800 L is a stone wall, not a cut bank (unchanged).

**Cost.** Geometry none (the faces already carried metre UVs): triangles, objects, alpha unchanged. Textures +14.9 MB:
b_moor_bank 5.6, s_moor_bank 0.1, d_moor_face 5.6, n_moor_face 2.8, and for the IBL material the grain's smc_moor_face_Aos
0.7 and _Mr 0.2 (smc_moor_bank_Alb/_Ova were already written per material). Rebuild: the texture step.

**Film hedge heights** (`scenery.film_hedge_heights_v2`, config/course.yaml, on; false = those rows skipped). Lap-wide,
from out/film_check/v0.31.0/heights.csv: hedges built more than 0.6 m under the film's height (a note's number, or a
"high" row whose frame shows far more than 1.8-2 m). Most single-cell "misses" (1,640 L, 3,850 L, 6,430 L, 10,290 L,
10,680 R, 34,130 L) are a gate, drive or junction mouth in the cell, not a low hedge (frames), and were left. Three runs
went into `data/edge_heights_film.csv` with `switch: film_hedge_heights_v2` (a new column; pipeline/scenery.py and
tools/film_check.py skip a row whose switch is off):

| Place | Frame | Was (0.31.0) | Now (section build, film check) |
| --- | --- | --- | --- |
| 205-258 R, Park Avenue: clipped privet | 2023 17.7-18.4 s | 2.0-2.4 m (median 2.1) | 2.36-2.66 m |
| 4,381-4,423 R, Union Mills: tall hedge and ivy on a stone base | 2023 116.3 s | 1.9-2.0 m (film check miss) | 2.25-2.56 m |
| 29,905-30,106 R: tall ivy hedge on a stone-faced bank | 2023 609.4 s, 2025 498.2 s | 1.7-2.3 m (staging-0.33 without the row 2.35-2.75) | 2.85-3.36 m |

SEEN: the hedge and that it stands taller than drawn. ESTIMATED: every height (the rider, about 1.6 m on the bike, for
scale). Looked at and left: 1,040-1,080 L (fence and hedge about 1.8 m, as drawn), 24,760-24,850 R (trees over a bank:
not clear), 35,310-35,380 R (the trimmed hedge is about 1.5 m), 40,720 R and 56,250-56,590 R (1.5-1.8 m, as drawn).
Cost (section 29.7-30.3 km, `tools/view_budget.py`): -132 triangles, 0 objects; `tools/alpha_cost.py` 0.005-0.12 less
alpha area at 29,870-30,030 (the taller hedge hides shrub cards).

**To check in the game:** the cut banks at 44,500 L, 46,600 L, 52,640 L, 53,000 L in sun and shade (grass, not gravel;
no stripes at 20-30 m); the Park Avenue hedge and the 29,905 R hedge. Renders: film | 0.31.0 | after sheets in the
session scratch folder (not committed).

**0.33.0 film-check regressions (15 Dec).** Four station-sides that agreed in 0.32.0 did not in 0.33.0; each is fixed
in data or config, checked on section builds (`tools/film_check.py build/<section> --tag regr33_*`):

| Station | Cause | Fix | Seen |
| --- | --- | --- | --- |
| 200 R | the Park Avenue row (205-258 R) took the whole 200-210 cell (cells are 10 m) | row from 210 | 2023 17.6-17.9 s: the rubble garden wall with its upright coping to about 205, the hedge reaching the pavement where it ends |
| 4,380 R | the Union Mills hedge_bank row drew a leafy ivy face from the ground (`ivy_face`), losing the stone base 0.32.0 had | row redrawn as `stone_wall` 0.5 m, `top: h`, hedge to 2.5 m | 2023 115.6-116.3 s: ivy hedge on a low grey stone base after the dark rubble wall |
| 10,680 R | the Ballacraine row ended at 10,680, 2 m short of the survey row; the 2 m survey stub was not drawn | row to 10,682 | 2023 219.6-220.5 s: the clipped hedge runs from the red gate to the bungalow's drive |
| 60,000 L | the film check counted the hedge row ending at 60,000 for the 60,000-60,010 bin; the generator draws a row's cells to ceil(to/10), so the opening from 60,000 is right | `tools/accuracy_check.py` end-exclusive bins (`--end-inclusive` = as 0.33.0) | 2023 1252.0-1252.4 s: the hedge ends at the opening |

Also: `scenery.junction_fixes` drops the map's service tracks at 10,660 and 10,668 R (no opening in the film between
the gate at 10,650 and the drive at 10,682: 2023 219.6-220.5 s; the film check height miss 10,660 R since 0.31.0);
`look: basis` on the 210, 10,620 and 59,919 rows (clipped, as the survey rows drew them). The end-exclusive bins move
0.32.0's lap score 96.8 -> 97.3 % (55 station-sides to agree, 7 from agree: 370 R, 2,040 L, 9,270 L, 23,100 R,
33,030 L, 49,640 R, 54,680 R, each a row that only touched the bin), so the first build checked with it lists those 7
as regressions. ESTIMATED: the base's 0.5 m, that the 10,660 track is the film's gate.

**Ivy faces on a stone base (15 Dec, after 0.33.0; `scenery.ivy_face.stone_base`, config/course.yaml, on; enabled:
false = as 0.33.0).** Since 0.33.0 `ivy_face` drew every tall hedge whose note names ivy as leaves from the ground, so
the rows whose notes say "stone-faced bank" or "stone base" lost their stone. A generic "keep the bank, hedge on top" came
out 0.5-0.9 m short at 29,905 R and was reverted. Now the frames decide per place: where they show stone at the foot, a
`stone_wall` to that height, set 6 cm behind the leaves, with the ivy face from its top to the same total height
(`data/ivy_stone_base.csv`, one row per stretch, SEEN / ESTIMATED marked). Every ivy-face row lap-wide whose note names
stone, read in the 2023 onboard and the 2025 (Harrison) onboard:

| Place | Frames | Seen | Drawn |
| --- | --- | --- | --- |
| 1,044-1,088 L | 2023 32.9-33.4 s | timber fence, then ivy and hedge to the kerb; no stone face | as 0.33.0 |
| 1,631-1,663 L | 2023 43.6-44.2 s | a grey stone face along the foot, ivy and hedge over it | base 0.8 m (row 1,630-1,670; 1,640-1,660 is a mapped edge, drawn by its own path) |
| 3,863-4,025 L | 2023 102.9-106.4 s | stone at the foot only at about 3,920-3,975; elsewhere ivy to the road | base 0.6 m at 3,920-3,975 |
| 4,381-4,423 R | 2023 115.6-116.3 s | low grey stone base | the `stone_wall` + `top: h` row of edge_heights_film.csv (unchanged) |
| 8,906-8,968 R | 2023 183.9-185.1 s | the slate wall at the foot, the hedge bulging over it | base 0.6 m |
| 24,768-24,856 R | 2023 515.2-516.6 s | a low dark stone foot to about 24,795, a pale rubble face about 1.1 m at 24,815-24,832, ivy to the road between and after | base 0.4 m and 1.1 m on those two stretches |
| 29,905-30,106 R | 2023 609.1-610.9 s, 2025 498.3 s | leaves and weeds to the kerb; no stone face | as 0.33.0 (why the generic fix was short) |

Not ivy faces, so not touched: 2,381 R (its note's 1.3-1.5 m is under `min_h_m`), 28,728 R (the 2023 rows win the cells).
`tools/film_check.py` counts the stone under a hedge as the hedge's toe, as it already did a bank's (only stone in the
hedge's footprint whose top is within 0.3 m of the leaves' foot; `--no-hedge-stone-toe` = as 0.33.0): without it a 3.0 m
ivy face on a 0.6 m base read 2.2-2.6 m. Section builds (on, against off and 0.33.0): 3,860-4,020 L within 3.0 m but one
station (3,950 L, 2.46 m: the hedge's random dip, a new seed where the piece starts), 8,880-8,990 R and 24,740-24,880 R all
within, no new misses. Cost: one stone_wall strip per stretch (240 m lap-wide), in the chunk's Walls object: +0 objects.

**Crosby, Old Church Road (7,500-7,530 L).** The `edge_heights_film.csv` row 7,503-7,529 L put the "curving tall stone
wall about 1.7 m" over the map's 17 m mouth at 7,516, which cut it (built 0.95-1.0 m, two misses). SEEN 2023 163.5-163.6 s
(bike at 7,485-7,490): the tall rubble wall at the pavement after the grey house's garage, curving away into Old Church
Road about 10 m ahead; 163.8 s (7,500): the mouth with yellow barriers across it beside the rider; 164.0 s (7,516): a low
rubble wall about knee high already beside him. So the survey row's stations are late, not the mouth: rows 7,490-7,507 L
(1.7 m) and 7,518-7,530 L (0.8 m), the old row off, and `junction_fixes` closes the mouth at 7,518 (its start stays the
map's 7,507). Section build: 7,490 L 1.68 m, 7,500 L 1.79 m, 7,510 L 0.78 m, 7,520 L 0.90 m, all within. ESTIMATED: the
heights, the ends (the alignment, about +-5 m).

**Still open:** bare earth and red-earth scars where the notes put them (44,336-44,629 L, 51,491-51,850 L, 53,524 L) need
a face material or a vertex mask by station (geometry), not the texture; the shaded hollow toe still reads as a dark band
at 44,500 L (lighting of the profile, offline only so far). Both done in the next section.

## Mountain cut-bank scars and the toe (15 Dec 2026)

**Scars (`scenery.mountain_scars`, config/course.yaml, on; enabled: false = no earth on the faces, as 0.32.0).** Bare
earth on the cut-bank faces where `data/moor_scars.csv` puts it: 16 rows, each from a survey note (bare soil, bare
earth scars, peat, red earth) checked against the frames, with `basis` (SEEN / ESTIMATED) and `source` (film and
seconds or frame stations). What the frames show (2023 onboard unless said):

- 43,917-45,490 L: pale, dry, pinkish-brown earth scars on the grass and bracken face, mostly in its upper half under
  an overhanging turf lip, the toe below them green. Big ones at 44,495-44,527 (933.4 s, sRGB 160, 137, 113 in sun,
  the road 145), 44,590-44,628 (934.9 s), 44,764-44,790 and 44,852-44,872; small patches between (rows with
  `share` < 1). Kind `pale`.
- 44,170-44,342 L: a dark peaty drain at the foot (grate near 44,210); 51,496-51,716 L: an eroded dark peat lip at the
  toe (frame 51,550). Kind `peat`, band `foot`.
- 51,650-51,850 L, 52,562-52,678 L, 53,524-53,784 L, 54,456-54,581 L: "red earth" in the Harrison film, whose grade
  pushes brown to red; the 2023 frames show brown earth among the heather at 52,620 (sRGB 102, 89, 70) and a narrow
  brown earth strip at the foot at 53,550, and a grass bank at 51,780 and 54,500 (those rows at a low share). Kind `red`
  (a warm brown in true light).
- Left out: 46,564-46,755 L "dark peat exposure near 46600" (Harrison only; the 2023 frames 46,550-46,700 show a straw
  grass bank over a pale stony strip, no peat); 44,724-44,780 L scree and 48,991-49,303 R pale rubble (stone, not earth).

How: in `_cut_slope` (merged Mountain strips, stations 2 m apart) the face's toe-to-brow band is cut across at the scar's
lower and upper edges (`lo`, `hi`: shares of that band; band `foot` = down to the toe, and the buried foot band is earth
too), and each scarred 2 m segment is cut in `sub` (4) along so the edges break at 0.5 m, by `fine` x the half-height.
A patch is a rounded blob: its ends taper over `taper_m` (3 m), fuller in the middle, its middle line and edges
wandering over 4-13 m (`ragged` 0.35). `share` < 1 rows get patches `len_m` (4-11 m) over that share, a seeded draw per
row. The earth is its own material, `moor_earth` (config/materials.yaml: colour [172, 148, 130], the pale scar; grain
`details.earth_face`, texgen.earth_face: crumbly clods 2-8 cm, a few slate stones, runnels down the face, rootlets,
brightness only; macro `ground` 32 m), tinted per kind by vertex colour (`kinds`: pale 1, red 0.56/0.48/0.48, peat
0.24/0.22/0.22). No moor plants stand in a scar (`_slope_growth` skips them: 76 in 44.15-44.90 km, 59 in 51.35-51.95, 44 in 53.40-53.90). Smooth normals
welded with `moor_bank` (pipeline/normals.py); a `wall` surface, a `bank` in the film check (tools/material_classes.py,
tools/film_check.py). SEEN: where and what kind (rows above). ESTIMATED: every extent, height on the face, tint, size.

**Toe (`scenery.mountain_toe`, config/course.yaml, on; enabled: false = as 0.32.0).** The dark band at the foot of the
cut banks (44,500 L, 46,600 L) had three causes, measured in section builds:

1. Geometry (most of it): the toe row is lifted clear of the verge (`over()`: the highest ground 1 m round + 0.12 m),
   which made the band from the buried foot to the toe the steepest of the face, 54-56 degrees against 38-39 above it
   (44.15-44.90 km, median): a band turned from the sun along every foot, the opposite of the hollow toe meant. Now
   (`toe_line` 1.15) the toe is set back to where the foot-to-brow line reaches its height, x 1.15: 44-45 degrees under
   45 above, a slightly gentler toe. Rock feet keep theirs.
2. Contact darkening on the face (`contact_ao.objects` Walls: x0.65 at the foot fading to 1 at 1.0 m, a ring at 0.4 m),
   meant for wall feet: now x`face_foot` 0.92 fading over `face_fade_m` 0.5 m, no ring, on `moor_bank` and `moor_earth`.
3. Contact darkening on the ground at the toe (`contact_ao.ground` hedges: x0.45 at the toe, 1.2 m fall-off, out to 7 m):
   `ground: false` = none from a moor cut slope's toe.

SEEN (2023 frames 44,400-44,600 L, 46,550-46,700 L): the toe as light as the face above, a fresh green band or a pale
stony strip by the road; nothing darkens it. Not the cause: vertex colour of the face (0.80-0.85 at every height),
normals smoothing, texture. ESTIMATED: toe_line, face_foot, face_fade_m.

**Measured** (section builds 44.15-44.90, 46.35-46.85, 51.35-51.95, 53.40-53.90 km, before = both switches off =
staging-0.33; offline renders `--draw reach`, textures from 0.31.0 plus the new maps):

- Scar drawn: 232 m of face in 44.15-44.90 km, 156 m in 51.35-51.95, 92 m in 53.40-53.90.
- Colour on screen (sRGB, median box): pale scar at 44,500 153, 133, 95 against the film's 160, 137, 113 (render road
  162-169 against the film's 145); red earth at 51,780 144, 108, 81 (the 2023 brown at 52,620 102, 89, 70: ours a little
  warmer, as the Harrison film's "red"); peat at 51,550 85, 81, 72.
- Toe (luma, sRGB): 46,600 L lower face 92 -> 103 (upper face 141 -> 141), the verge at the toe 127 -> 151 (the film's
  pale strip is lighter than the road, 1.1x; ours now 0.9x the render's road); 44,500 L face below the scar 66 -> 93 (the
  film's green there about 0.95x the face above; ours 0.63x the upper face, the rest is the sun on a 45-degree face).
- Mean colour of the left cut-bank face, 8 views (44,500-53,750 boxes over the whole face, scars and toe included):
  before 92.1, 95.2, 72.9 (luma 92.9), after 112.9, 110.2, 83.0 (luma 108.8). Grass away from the toe and the scars
  unchanged (44,500 upper face 147 -> 148, 46,600 141 -> 141): the moor's brightness and `moor_value` are not touched;
  the `moor_bank` maps and colour are unchanged.

**Cost.** Textures +4.9 MB (b_moor_earth 0.35, s_moor_earth 0.09, d_earth_face 1.40, n_earth_face 0.70, and for the IBL
material smc_moor_earth_Alb 1.40, _Ova 0.35, smc_earth_face_Aos 0.70, _Mr 0.17). Per 180-degree view
(`tools/view_budget.py --step 25`): 44.15-44.90 km median 87,722 -> 89,154 triangles (+1,432), objects 103 -> 105;
51.35-51.95 76,361 -> 76,881 (+520), 118 -> 119; 53.40-53.90 142,150 -> 142,270 (+120), 112 -> 113 (one
`Walls_*_moor_earth` per chunk with a scar). Builds: +1,008, +96, -144 triangles (the contact rings no longer cut into
the moor faces). Alpha (`tools/alpha_cost.py`, 44,300-44,800): 0.316-0.491 -> 0.310-0.497 of the view (the plants taken
out of the scars; no cut-out added). Rebuild: the scenery build, and the texture step for moor_earth.

Sheets film | before | after: session scratch `mountainscars/sheet_scars_1.jpg` and `_2.jpg` (not committed).
**To check in the game:** scars at 44,500 L, 44,600 L, 44,770 L (pale, not orange), 51,780 L and 53,550 L (warm brown,
not red), peat at 44,200 L and 51,550 L; the toe at 44,500 L and 46,600 L in sun and shade (no dark band).
**Still open:** the scars are flush with the face (no overhanging turf lip, no step); lowland earth banks with red earth
(32,703-33,781 R, 41,343-41,581 L, 57,910 R) are sod banks, not cut slopes, and keep their faces; at 44,500 L the face
under the scar is still darker than the film (sun direction and the 45-degree face; check in the game).

## Faces pass (15 Dec 2026, review-v0.33.0 findings 3, 4, 11)

Five switches, each on, each off = as 0.33.0. The texture side (tussock grain, bank face v3, Mountain wall albedo) is in
docs/textures.md "Faces pass". Evidence sheets (film | before | after) were made offline in the session scratchpad.

**Lowland banks off the moor face** (`scenery.rough_verges_survey.lowland_bank_face.enabled`, config/course.yaml;
`rough_verges.lowland_banks`). CAUSE: the rough-verge survey's `bank_moor: true` gave every lowland rough stretch's sod
bank the Mountain's cut-bank face (`moor_bank`); 18 stretches from 6,347 to 36,155 and 56,104-59,219, 11 named by the
review. SEEN (2023 onboard 146.7, 152.7, 171.2, 377.9, 445.6, 474.3, 501.5, 540.7, 589.7, 693.3, 731.4 s): green
long-grass banks, wildflowers, bracken, gorse, hawthorn; no heather. Now a rough patch's bank takes the lowland `bank`
face (turf top `grass_verge`); 19 patches change, the Gooseneck's inside (40,910-41,012 R: gorse, dead bracken, heather
on the Mountain's edge) keeps `moor_bank`. Section build 6,250-6,900: no `moor_bank` object left (0.33.0 had one at
6,374). The long-grass cards stay. Cost: none (material swap).

**Hedge face UVs** (`scenery.hedge_face_uv.enabled`). CAUSE: a hedge's v ran by the height a point stands at, so a face
that is more across than up got too little v: the crown faces took 0.4 m of v (LOD1) or 0.3 m (`_near_hedge`, LOD0)
over up to 1-1.5 m of slope, and the battered shoulder was compressed too; on the tall hedge banks (36,620 R, 3,960 L)
the leaves stretched up the slope. Now v is metres along the section (foot, bulge, shoulder, top edge, crown) in both
the plain hedge and its near LOD0. COMPUTED on the 36,450-36,800 section (v per metre of the face's across-edge, 7,740
quads): sloping faces median 0.90, 10th percentile 0.60 (1.7 x stretch) -> 1.00 / 1.00; steep faces 0.99 / 0.86 -> 1.00 /
1.00. No geometry or texture change. Still open: seen along the hedge at a grazing angle (offline renderer, no
anisotropic filtering) the leaves still read as tall flames, the texture squeezed along u by the view, not the UVs.

**Rock cutting face** (`scenery.rock_cutting_face`: `enabled`, `tint`, `growth.looks/p/spacing_k/from`). CAUSE: a film
`rock_cutting` row drew the rounded sod-bank section in `rock` ([108, 104, 97], pale grey) with the bank's tan earth
blocks (`earth_k`) across its foot (brown vertical slabs) and gorse and heather cards on it. SEEN 2023 onboard 283.4 s
(Laurel Bank 13,760-13,804 L): dark brown-grey layered rock, linear Y 0.041-0.059 against the shaded road's 0.085
(0.5-0.7), sRGB 75, 68, 55 and 58, 58, 38; bare below, ferns and bramble above. Now rings 0-1 take `tint` [0.78, 0.75,
0.66] and no earth blocks; the face growth is bracken, bramble and grass from half the height up, 2.2 x as sparse.
Render 13,735 (section build): the rock box 135, 132, 106 / 107, 102, 70 (0.85 and 0.50 of the road) -> 116, 110, 79 /
108, 104, 76 (0.51 and 0.44), B/G 0.72 (film 0.66-0.81). ESTIMATED: one tint for every cutting (the rows name brown
shale, slate, earth). Cost: none.

**White bags** (`race_barriers.white_bags` in config/dressing.yaml: `enabled`, `match`, `d`, `length`, `max`, `look`).
CAUSE: the race-day row 13,800-13,816 L "about 6 white bags (sandbags or wrapped bales) at foot of rock cutting" is a
straw_bales row 16 m long, so it drew as a continuous wrapped-bale run, and "wrapped" picked the black wrap: the "flat
untextured slab" the review saw at 13,800 (RaceDay_..._bale_black_wrap, 0.9 m high). Now a bales row whose note names
white bags or white (painted) rocks is drawn as the note's count (6) of small smooth white lumps (`bale_white`, 0.5 m x
0.7 m x 0.75-1.25), spread along the row and turned a little. Only that row in the survey matches (57,753 "bales or
sandbags unclear" stays a wrapped run). SEEN 2023 283.4 s. ESTIMATED: sizes. Cost: 6 bales of about 36 triangles in place of a 16 m
run; no alpha.

## Bank faces 0.36 (15 Dec 2026, review-v0.35.0 ranks 4 and 9, plan 8 and 9)

Bank, cutting and hedge faces brought nearer the films. Every item has its own switch in `config/course.yaml` `scenery`
(all on; `enabled: false` = as 0.35.1). Texture side (the `bank_rock` material, the mountain cut-face macro): docs/textures.md
"Bank faces 0.36". Checked in section builds (13.30-15.60, 53.90-54.75, 46.20-46.90, 8.15-8.65, 1.70-2.40 km), switches off
against on, beside the 2023 and 2022 frames at the same stations (sheets in `out/faces036/`, not committed).

| switch | what | stats |
|---|---|---|
| `rock_bank_face` | a sod bank or cutting whose survey note says rock, moss, fern or ivy on the face (`verdure.rock_code`: k = rock/moss face, p = outcrops or patches, f = fern or ivy on the bank) draws its lower faces (rings 0-1) in the new `bank_rock` material (mossy rock, ivy patches): k all of ring 0 and ring 1 where its wander is over `upper_level`; p patches over `patch_level`; f ring 0 patches over `fern_level`, never under a hedge. A cutting whose note says moss, ivy, fern, grass or bracken (`cutting_moss`) gets the mossy rock; a bare cutting ("exposed pale rock face") keeps its shale. A stone face from `car2022_wall_under_growth` keeps the stone. `under_growth`: where the 2022 film (high/med) notes rock on a sod, hedge bank or cutting, the summer bank cell takes that rock code | `rock_bank_face_m`, `rock_bank_under_growth_m` |
| `bank_canopy_shade` | a bank face whose note puts it under trees (`verdure.canopy_code`: under trees, woodland or canopy, trees overhead, tunnel, wooded, deep shade, shaded, dark; not trees only in the distance) is tinted darker and less saturated (`tint` faces, `top_tint` top; x `under_hedge_k` under a hedge): baked shade the offline sun and the game's light do not give a face under a canopy | `bank_canopy_shade_m` |
| `hedge_depth` | plain hedges (LOD1) and near hedges (LOD0) get lumps and hollows at `lump_m` (2.4 and 1.2 m wanders): the face is set in by up to `inset_m` in the hollows, rows of vertex tint from foot to crown (`rows`, `crown`), hollows darker (`hollow_dark`), bulges lit (`lit`); clipped hedges x `clipped_k`, ragged x `ragged_k`. No new objects or cut-outs | `hedge_depth_m` |
| `film.car2022_wall_under_growth_scope` | `all` = as 0.35; `toe` (default) = a sod bank keeps its June turf face and the stone only a band at the toe (`car2022_wall_toe_share` 0.22 of the face); `hedges` = sod banks left out | `car2022_wall_under_growth_cells` |

Evidence (SEEN unless marked):
- Laurel Bank and Glen Helen: the 2023 onboard at 13,720-14,150 and 15,280-15,300 L shows dark green mossy faces
  with ferns and ivy (bank sRGB 51, 54, 30 at 13,720; 29, 42, 25 at 15,280, both in shade); the 2022 car frames show the
  same faces grey-green with rock through the moss. 0.35.1 drew 15,280 L as a brown-olive streaky earth face. In the
  13.30-15.60 build: 823 m of bank face in mossy rock, 500 m of it from the 2022 rows, 1,293 m in canopy shade.
- Render 15,280 L (face box, sRGB median): 0.35.1 114, 105, 69 (G/R 0.92, brown) -> 85, 111, 55 (G/R 1.31); film 29, 42, 25
  (G/R 1.41) in deep shade. Still open: offline the face stands in sun and reads lime with a few pale rock patches;
  the film face is in the cutting's shade (check in game; the canopy tint is the lever).
- The bare cutting 13,721-13,745 L keeps its pale rock (note "exposed pale rock face"); the 2023 frame shows it pale.
- Hedge faces: 0.35.1 drew 32,960 R and 8,400 R as flat leaf walls; the films show bulges, hollows and a lighter crown.
  The rows and lumps are ESTIMATED from those frames.
- Wall under growth audit (review-v0.35.0 plan 9): the rule marked 970 m of cells over 0-8.65 km, mostly hedges and
  hedge banks. The sod-bank cells are R 1,800-1,840, L 1,890, L 4,850-4,860, R 5,190-5,200, R 5,690-5,700, L 8,540-8,550.
  Side views of 0.35.1: L 8,545 drew a bare 0.6 m stone face, where the June 2023 frame (08525) sees only dark growth on
  the bank and the April 2022 frame the stone; R 1,820 shows no stone either way. Hence `toe` (side views
  `out/faces036/audit/`). Hedge-bank cells (Laurel Bank R, Braddan approach) keep the stone; the 2023 frames show it there.

Cost: the bank_rock faces are cut from the bank meshes in their own material: +5 Walls objects over the 2.3 km Laurel Bank section (805 -> 810 objects, triangles 1,159,583 -> 1,159,499; Bray Hill 1.70-2.40 unchanged at 613,223, hedge depth moves vertices only);
alpha measured with `tools/alpha_cost.py`, switches off against on: 13,800 m 21.977 -> 21.977, 2,000 m 15.120 -> 15.120
(no change; the rock and canopy codes do not split edge runs, so trees and hedges are placed as before).

## Earth on lowland sod banks (15 Dec 2026, landmark pass G)

**`scenery.lowland_scars`** (config/course.yaml, on; `enabled: false` = no earth on lowland banks, as staging-0.34).
The survey notes "red earth" on some lowland sod banks; the Harrison film's grade turns brown to red, so the kind is
`red`, drawn as a warm brown (tint 0.56/0.48/0.48 on `moor_earth`, the Mountain scars' material). Rows in
`data/lowland_scars.csv` (side, from/to, kind, band `foot` or `face`, share, basis, source):

- 32,703-32,868 R, 32,891-33,002 R, 33,714-33,781 R (Sulby straight): SEEN brown earth under ivy and grass in the
  Harrison frames 542.8, 546.3 and 559.8 s; the 2023 frames are shaded and green (inconclusive). Band `face`,
  share 0.30-0.45.
- 41,343-41,581 L: `foot`, share 0.15. The 2023 frame shows grass and gorse; low share. This run is drawn by the
  Mountain bank code, not the lowland `bank` faces, so it draws nothing yet (0 m in the section build).
- 57,910-57,948 R: brownish in Harrison, a hedge in 2023; `face`, share 0.35.

How: in `_wall`'s rounded sod bank (`mat == "bank"`), `_lowland_scar_segs` marks each segment's band (0 none, 1 foot,
2 foot and face) from seeded patches `len_m` (3-9 m) long over each row's share; those faces go to a `moor_earth`
mesh instead of turf. Stats: `lowland_scar_m` (32 m in the Sulby section, 14 m at 57.9 km). SEEN: where (rows above).
ESTIMATED: patch places, sizes, the band, the tint. Hedges and bushes on the banks hide much of it. The offline renders
use the 0.32.0 textures, which lack `moor_earth`'s texture: check the colour in the game.

Cost: in the Sulby section, part of +7 k triangles (with the bridge); objects +0 to +1 per section.

## Smooth shading (look pass, 12 Dec 2026)

Chris, 11 Dec: "the polygonal nature of the rendering still makes it feel under-developed".

**What was wrong** (measured, `tools/gmt_normals.py`):

- No OBJ carried a normal. The scenery wrote every face with its own vertices and `s off`: banks, hedges, cut
  slopes, trunks and crowns were lit one flat facet at a time. The track wrote `s 1`, which Blender averages inside
  one object only, so the ground changed shade at every chunk and material boundary.
- **1,388 of the 12,947 GMTs installed as v16r have a zero normal on every vertex** (all Rail, Wires, Bridges,
  TreeShadow; half of Furniture and Poles; a third of RaceDay; a fifth of Buildings and Roofs). The add-on writes
  `MeshLoop.normal`, which Blender 3.6 leaves at (0, 0, 0) until `calc_normals_split()` runs. Meshes with a bump
  shader got it by accident (the add-on computes tangents for them); meshes with the plain shader (the atlases)
  never did. How the game lights a zero normal has not been seen; it cannot be right.

**What is done now**

- `pipeline/normals.py`: a curved surface gets one normal per corner, averaged over the faces that meet there
  **across objects and materials** (points welded to 2 mm), weighted by area. Two faces only share a normal when
  they are within the surface's crease angle, so hard edges stay hard:

  | Surface | Crease | Stays hard |
  | --- | ---: | --- |
  | Verges and terrain (`corridor.smooth_crease_deg`) | 50 | kerb faces, wall-like cuttings |
  | Sod banks, cut slopes, viewing banks | 72 | bank ends |
  | Rock at a cutting's foot | 50 | broken rock |
  | Hedges | 100 | nothing: rounded over the top |
  | Trunks, dome crowns | 100 | |

  Walls, buildings, roofs, kerbs, boards, barriers and paint get no normals and stay faceted. **The road surface
  gets none either**: its GMTs are the same as before to 2 parts in 10 million (float noise), and its collision
  mesh is not touched.
- Leaf, shrub and grass cards: each face keeps its own normal, turned part of the way (`scenery.card_round`, 0.45)
  out from the middle of the crown or clump and up. Tried first with the full "out and up" normal: offline at
  Hillberry every crown card seen at a glancing angle came out as a pale flat board, so the face normal dominates.
- `windows/export_gmt.py`: keeps the OBJ's normals through triangulation and the per-material split
  (`keep_normals`, `apply_normals`) and computes loop normals for every mesh (`calc_normals_split`), so no GMT has
  zero normals any more. Checked on the Mountain section (1,304 scenery meshes, Blender 3.6): GMT normal against
  OBJ `vn` within 0.3 degrees; a building's stay its face normals.
- `tools/render_offline.py` carries `vn` and the `s` flag into the cut OBJ (it dropped both, so every offline
  render to date drew the ground faceted as well; `--faceted` gives the old picture).

**Cost** (Mountain section, 42.4-58.3 km): `scenery.obj` 178 to 206 MB (+16 %), `track.obj` 52 to 63 MB (+22 %);
GMTs unchanged in size (317 MB: the format always had room for a normal); build +7 s; scenery export 594 to 598 s.
No triangles or objects added. `scenery.smooth_normals: false` writes no normals (as before).

**Estimated, to check in the game**: all of it. The offline renderer shows the direction (banks and slopes read
as one surface); how rFactor 2 lights these normals has not been seen. Look at: the ground at chunk boundaries
(no change of shade), hedges (rounded, not striped), tree crowns and shrubs against v16r, and whether the atlas
meshes that had zero normals (rails, wires, poles, furniture) now look different (they should be lit properly
for the first time).

## The Mountain as open moor (look pass, 12 Dec 2026)

Films: 2023 onboard, frames `s_43000` to `s_54600` (pale straw moor grass, darker heather in drifts, green flushes,
a grass verge to the tarmac, banks that are the hillside cut back). Before/after sheets for ten places:
`work/smooth/places/sheets_1.jpg`, `sheets_2.jpg` (film | before | after; not committed).

| What | Before | Now |
| --- | --- | --- |
| Ground material | The satellite land cover calls the open Mountain "grass", drawn as green `field`: every verge and a third of the terrain from Guthrie's to Kate's | Above `horizon.moor_above_m` it is moor unless the map has an enclosed meadow there (`scenery.in_pasture`): `moor_grass` beyond 5 m, `moor_verge` (greener, no heather) beside the road |
| Colour | One green | `moor_patches` in `config/materials.yaml` (`pipeline/vcol.py`): 30 % heather drifts, 13 % green flush, straw between, as vertex colour over one texture |
| Cut slopes (9.3 km) | One piece per film run: a step and a triangular end wall every 10-40 m; dark `bank` face under a `grass_verge` top; the verge mesh cutting through the face in a saw-tooth | Continuous strips (`_cut_slopes_merged`): height and foot line smoothed along, run out over 8 m at the ends; six rows across with a hollow toe and a rounded brow; all in `moor_bank`; lifted clear of the verge |
| Low vegetation | A clump every 20-40 m | `_moor_cover`: 37,500 heather, tussock and bracken clumps in three bands out to 38 m, placed by the same drifts as the colour; kind `MoorCover`, drawn to 200 m, Medium detail and up, never solid |

**Budget** (`tools/view_budget.py`, Mountain section 42.4-58.3 km, worst 180-degree view, before to after):
triangles 467,976 to 474,062 (+1.3 %; median 345,553 to 352,611); objects 261 to 276 (median 112 to 137: one
`MoorCover` object per 250 m in range, and each verge chunk is two materials where it was one). Against 1.5 M and
1,200. Texture memory +4.2 MB (three more base maps). The build takes 35 s longer for this section.

The new ground names keep the way the ground drives (`config/surfaces.yaml`): `moor_grass` and `moor_verge` are
grass (as `field` was), `moor_bank` is a wall (as `bank`), `scrub` stays rough grass where it already was.

**Seen**: the three colours and that they lie in drifts; grass verge to the tarmac; banks tied into the hill;
tussocks and heather to the road's edge. **Estimated**: the shares, where each drift and clump lies, the bank
profile and smoothing lengths.

**Not done** (found comparing the ten places with the film):
- Walls and fences across the moor are drawn where the map has them (`barrier` rows within 400 m) and where the
  survey has them at the roadside. The films' sheep-fence lines further up the hill and the stone wall from Windy
  Corner to Kate's (s_53400, left) were not added: they need survey rows, not a rule.
- The moor texture itself is still soft close up (no tussock relief).
- Guthrie's (43,060 m, right): the film's wall is white-painted on top; ours is plain stone, as before.
- Shallow ditches beside the road: not modelled (the corridor mesh would have to carry them).

## Mountain look v2 (13 Dec 2026)

Chris, 13 Dec: "Over the mountain, the landscape and nearby gorse/shrubbery etc looks underwhelming... we'll need to
improve the quality and textures dramatically." Plan: `docs/reviews/evaluation-20261213.md` items 2, 4, 6 and 8.

| What | v16w | Now | Switch |
| --- | --- | --- | --- |
| Moor ground texture | 1024 px noise macro over 256 m (25 cm a texel), four copies; sRGB 102, 94, 49 (sat 0.52); photo grain with lilac-and-green chroma | One shared 4096 px moor mosaic (`texgen.macro_moor_mosaic`: tussocks, rush, heather, bilberry, sheep paths, peat, 7-40 m drift; 6 cm a texel), luminance-only grain, finished colour ~118, 112, 76 (sat 0.35) | the commented v16w `scrub` line in `config/materials.yaml` |
| Moor plants | `veg_shrubs` leafy blobs and lime grass, 2.2-38 m, drawn to 200 m, none in the first 2.2 m | The moor atlas `veg_moor` (`pipeline/moorart.py`, our own drawing): tussock, rush, heather, bilberry, bracken, gorse; bands 2.5-10 m (3 m2 a plant), 10-25 m (10), 25-50 m (40); each takes the ground patch's colour with a darkened foot; LOD0 two crossed cards to 60 m (+ object radius), LOD1 one card facing the oncoming rider to 250 m | `scenery.moor_cover.v2.enabled` |
| Verge fringe | none on the Mountain | Long straw grass 0-2.5 m from the edge: two ribbon rows of a strip that tiles along the road, and a small tussock every 2.5 m, where the film survey has open moor, grass, a bank or a fence at the side; kind `MoorFringe` (Full, 100 m, no shadow) | `moor_cover.v2.fringe.enabled` |
| Cut-slope faces | a grass card every 2-5 m, a shrub every 6-16 m | Moor plants at 0.5 a m2 of face, what grows read from the film notes (gorse, bracken, heather) | `moor_cover.v2.slope_per_m2: 0` |
| Shrubs above the moor line | flavour heather/bracken and mapped-scrub gorse as `veg_shrubs` blobs (the dark dots on the hill) | The same places as moor plants | `moor_cover.v2.shrubs_above` |
| Mountain walls | lap-wide `stone_wall` (lightened to the lowland films in ea425e6) | `wall_moor` [110, 108, 104] for stone-wall objects above 230 m (films: dark slate, grey rubble no lighter than the road) | `scenery.moor_walls.enabled` |
| White culvert walls, Gooseneck to Bungalow (13 Dec) | grey armco, or a stone bridge parapet with adverts and bale runs, where the survey misread them | 12 whitewashed walls from `data/mountain_white_walls.csv` (`pipeline/mountain_walls.py`): 0.9 m, upright rounded coping stones (LOD0), rounded end blocks, black-yellow-black band near the foot (texture `mtn_white_wall`, material `wall_mtn_white`); all bare on race day (SEEN 2023, 2025, 2017) | `scenery.mountain_white_walls.enabled` (+ the `race_day.survey_barriers.clip` entries of 13 Dec) |
| Hill mist | shells on at Medium and up | off; `variants/mist.scn` | `mist.draw` (track.yaml) |

SEEN (2023 onboard 42.5-54 km): straw tussocks to the verge, long straw grass with seed heads at the tarmac (49,000 R,
53,500 L), heather in patches, rush in wet ground, bracken and gorse on the lower banks, bank faces grown over, dark
slate walls (47,495-48,205 R), clear tops; the film's vegetation colour (measured here, every 500 m: sRGB 122, 117, 84,
saturation 0.31). ESTIMATED: every plant's place, size and density; the ground's level (Loch Drummond's grass Y ~0.16);
the Mountain wall tone. Hill fences: the films' post-and-wire fences (3-5 m back, on bank tops, down the slope) are
already drawn from the survey rows and their notes (`_survey_edges`: "fence behind", "fence on top"); none added.

Cost (section build 41-55 km, which holds nearly all the lap's moor; Full detail, 180-degree views): worst view
521,226 triangles / 191 objects (v16w 507,330 / 191); per 5 km the worst view +14-26k triangles and +2-3 objects
(MoorCover 22.7-44.7k, MoorFringe 2.6-4.6k); meshes +855k triangles in all (both LOD levels); textures +22 MB.

**v16x (review-v16w finding 2: the moor patchy, dark cards on far slopes the films show smooth, 47,500 and 52,120).**
Moor plants cut into 60 m cells (`scenery.chunk_grid: {MoorCover: 60}`) and drawn to about 80 m, one level (the LOD1
card is off: `performance.lod.kinds` MoorCover commented); the 25-50 m band 40 -> 100 m2 a plant; the moor's vertex
colour patches and drifts at 0.45 of their brightness range, hue kept (`moor_patches.tone`, `pipeline/vcol.py`); the
mosaic at contrast 0.75 and its 7-40 m drift at 0.4 in brightness (`macro.contrast`, `macro.drift_tone`). Mean colour
unchanged. Luma spread (std, renderer default mode) on bare hill: 47,500 left 0.066 -> 0.040 (film 0.040), right
0.032 -> 0.019; 52,120 hill ahead 0.097 -> 0.073 (film about 0.10). Near moor with plants, 52,120 right: 0.250 ->
0.174 (film 0.089): the 10-30 m dark clumps are what is left. Section 41-55 km: mesh triangles 2,728,101 -> 2,411,941;
worst views 521k/176, 470k/191, 468k/158 -> 503k/178, 439k/193, 433k/159; MoorCover objects 196 -> 768 (single level,
so GMTs 296 -> 768).

**0.18.0 (review-v16w plan 6, 0.17.0 renders).** Mountain walls `wall_moor` [110, 108, 104] -> [78, 75, 70], measured in
the 2023 onboard: the Verandah's slate retaining wall in shade (47,900 R) linear 0.13 of the sunlit road beside it, the
rubble wall at 53,440 L in sun 0.59; with a shaded face lit about 0.15-0.25 as much as the road, both give an albedo
about 0.6-0.7 of the road's (Chris approved darker). Verge strip (`moor_verge`, the 5 m beside the Mountain road):
grass and flush toward the moor's straw-green, flush share 0.45 -> 0.25 (render G/R 1.11 -> 1.04; film 1.02-1.07 at
47,450-47,500). Turf tops of walls above 230 m in `moor_bank`, not the lowland `grass_verge`. The blue box at
47,500 R was the 2023 film's portaloo (SEEN 984.4 s, at the back of the Black Hut car park at road level), drawn on
the bank behind the wall because the car-park mouth rule moved it: row moved to 47,490, and film things noted in a
car park may now stand in its mouth (`dressing.film_spot(in_car_park)`); the cabin has a skid base, a deeper white top
and a vent pipe.

**Pop-in fix (after the 0.19.2 lap; Chris: "shrubbery pops into view over the mountain").** rF2 draws an instance while
the camera is within its `LODOut` of the object's centre and has no fade, so 0.19.2's 60 m MoorCover cells (drawn to 40 m
+ radius) switched in whole: up to ~800 plants in one 10 m step, the nearest 32-40 m ahead (game stills c026/c027, 45-51
km). Now, every part switchable:
- size kinds (`moor_cover.v2.size_kinds`, `Scenery._moor_kind`): by sqrt(height x width), MoorCover (under 0.6 m) to 80 m,
  MoorMid (0.6-0.85) to 140 m, MoorTall (0.85 up, and `keep_far` 12 % of the rest, picked by place) to 240 m
  (`performance.draw_m`); the moor fills in sparse first, as a fade would;
- cells 40 / 80 / 120 m (`chunk_grid`) and each object's distance scattered +-30 % by its name (`performance.draw_jitter`,
  `rf2_files.jitter_factor`), so no line where everything appears;
- the fringe in 30 m pieces (`fringe.piece_m`) in 90 m cells, drawn to 200 m (was whole 250 m chunks to 100 m).
Section build 44-52 km (out/popin, `popmetric.py`): nearest edge of a switched-in object 32-40 m -> 62-214 m (median 36 ->
110 m); triangles switching in per 10 m p95 3,696 -> 2,449; moor in a view 10.4k -> 15.3k triangles (mean), 6 -> 29 objects;
worst view (Full) 308,312 / 189 -> 314,468 / 215; moor objects 549 -> 1,460 (+0.9 k GMTs in 9 km, about +1.4 k lap-wide:
watch the load time). Not changed: Walls (LOD1 at 250 m) and Hedges (200 m) pairs, Livestock 500 m, Shrubs 450 m.

Not done: the ground on `L2IBLTERRAIN` (evaluation item 5, waits on the Material Editor test); shadows for the moor
plants (darkened feet instead); the lowland verge, pasture, sod and lawn grains still carry the photo's chroma (|R-G|
12.6-13.4, |B-G| 24-25.6 of 255; another stream's materials).

### Moor colour (14 Dec, for 0.28.x; review-v0.26.0 finding 4, review-v0.25.0 finding 6)

Switch: `texture_budget.items.moor_film` in `config/materials.yaml` (`on: false` = the 0.26.0-0.28.0 look). Textures only
(`b_scrub`, `veg_moor`, same sizes): no geometry, no MB.

**Cause.** `b_scrub` is the moor mosaic divided by its own mean per channel and multiplied by `colour`
(`textures.py`: `macro / mean * target`). The mosaic's own mean is already olive (G/R 1.03, B/G 0.73). `moor_olive`'s
`[112, 104, 101]` (G/R 0.93, B/G 0.97, hue 13) raised every layer's blue by 1.33 against green, so **67 % of the texels
came out red, pink or lilac** (hue under 35 or over 300): peat purple, heather lilac-grey, straw beige-pink. The game's
warm light (offline grade: wb 1, 1, 0.8, saturation 1.5) then turned the mean tan. The earlier passes moved the colour
toward blue to undo a tan they saw after the grade, which made the texels pinker. Not the cause: the grain (`d_moor`
mean 127, 127, 127: brightness only), the spec (0.03), the far land (`b_far_land_5x` are green-grey, beyond 2 km), or
the plant atlas (`veg_moor` mean 80, 82, 49).
**Fix.** colour `[94, 91, 78]` (the mosaic's olive kept: 9 % of texels outside hue 35-90, was 67 %; about 15 % darker),
bilberry share 0.05 -> 0.08, and the verge fringe a tenth darker and greener (`moorart` palette `film2`).

**Measured** (sRGB means of vegetation pixels in boxes, 960 x 540; the rider, sky and grey road left out). The 2023
film (sun; its road is neutral, 130-157 grey, so its white balance is close to neutral; the GoPro exposes for the sun
in frame, so levels are ESTIMATED):

| Place | 2023 film | 0.26.0 render | Render with `moor_film` |
| --- | --- | --- | --- |
| near verge | 118-136, 111-128, 76-100; hue 40-61, G/R 0.91-1.01 | 124-184, 132-181, 109-148; G/R 0.94-1.06; road-normalised hue 36-52 | 116-160, 127-157, 99-114; G/R 0.98-1.09, B/G 0.67-0.78; road-normalised hue 48-60 (still 15-25 % too bright in sun) |
| mid moor | 114-151, 113-149, 87-122; hue 45-60, sat 0.20-0.36; G/R 0.93-1.00, B/G 0.69-0.82 | 110-190, 114-179, 100-136; sat 0.12-0.29, B/G 0.76-0.88; road-normalised hue 34-56 | 102-168, 109-167, 91-113; sat 0.16-0.33, G/R 0.99-1.10, B/G 0.68-0.84; road-normalised hue 46-63 |
| shaded cut bank (53,000 L) | (the film has open grass here) | lilac-grey, sat 0.07, road-normalised B/G 0.98 | grey-olive, sat 0.13, B/G 0.87 |
| bilberry bank (49,000 R) | 112, 111, 71; hue 58, sat 0.37 | no render match (bank at another angle) | |

Read: the hue now sits inside the film's range on both readings (raw a little greener, road-normalised a little
browner). The sunlit hillside is still a shade more saturated and yellow than the film's at 49,000 (sat 0.31-0.33
against 0.20-0.25); part of that is the film's haze, which the offline render does not draw. Next, not done here: the
verge strip's brightness is the sunlit flat ground (`moor_verge` vertex colour, a geometry rebuild, so not testable on
texture overlays): `moor_verge.moor_patches.grass_rgb` about 0.88 of today would match the films' 128, 121, 87.
Renders: `tools/render_offline.py out/backup/build_lap_v0.26.0 <station> --tex-overlay <textures with b_scrub and
veg_moor>` at 44,000, 49,000, 53,000, 55,000.

The 2025 Harrison film (Manx GP light, late summer; heavy saturation grade, through the screen) is browner: hill at
49,000 R 109-114, 94-108, 68-75, G/R 0.86-0.95, with russet heather; it is not the target for the TT's June look.
The render's road comes out G/R 1.05 (a slight green cast of the offline light on a slightly blue road map), so
render-against-film is read both raw and road-normalised; the new colour sits between the two.

### Moor value, plant patches, broken fringe, Windy drain (14 Dec; review-v0.28.0 finding 2, plan item 3)

**Value (measured, switch `texture_budget.items.moor_value`, OFF).** Luma (Rec.709 on sRGB) of matched boxes over the
luma of a sunlit road box in the same frame; 2023 film frames by true station (`tools/film_survey.py frame --grab`),
0.28.0 lap renders (`tools/render_offline.py out/backup/build_lap_v0.28.0 <st>`):

| Patch | Film | Render | Patch | Film | Render |
| --- | --- | --- | --- | --- | --- |
| road, raw luma | 0.46-0.58 | 0.63-0.69 | 47,000 verge R | 0.84 | 0.92 |
| 47,950 R bank, sunlit (Verandah) | 0.68 | 0.84 | 47,000 verge L | 0.82 | 0.68 |
| 49,000 R bank, sunlit | 0.84 | 0.99 | 44,000 verge R | 0.95 | 0.86 |
| 44,000 L bank | 0.86 | 0.62 (shade) | 47,950 verge L | 1.02 | 1.05 |
| 55,000 L bank | 0.98 | 0.75 (side light) | 49,000 verge L | 1.00 | 0.95 |
| 55,000 R bank, shade | 0.59 | 0.63 | 52,150 verges L, R | 1.20, 1.03 | 0.82, 0.85 |

Read: raw, the render is 0.15-0.2 lighter everywhere, the road too (the review's 0.52 / 0.33 and 0.65 / 0.39 are raw).
Against the road the sunlit banks are about 1.2 x too light, but the shaded and side-lit banks are too dark, and the
verges are on average a little darker than the film's (0.89 against 0.98). So the moor's albedo is about right; the gap
is the offline render's exposure and its harder sun-to-shade contrast (no IBL probe, no haze). Chris's in-game captures
(0.19.2) read the moor darker than the film. Hue unchanged (render 52-65 against film 48-62 on the same boxes).
The switch is there (`materials.<m>.moor_value` x the moor vertex colour, pipeline/vcol.py) but off: in the section
build 38,558 of the 70,028 cut-slope (`Walls_*_moor_bank`) vertices, the Verandah bank among them, came out the same on
as off, so it does not yet reach every bank face. Find why before using it; check the level in the game first.

**Why (fix32, 15 Dec): the switch was never off.** PyYAML reads a bare `on` key as the boolean True, so
`moor_value: {on: false, ...}` parsed as `{True: False}` and `texbudget.apply` (which asked for `"on"`) applied it:
0.30.0 and staging-0.31 drew every `moor_bank` vertex at 0.85, and the on/off comparison above compared two "on"
builds (section 47.6-48.4 km: 7,192 of 7,192 `moor_bank` vertices identical). `texbudget.item_on` reads either key;
in the same section on against off now differs at 7,192 of 7,192 vertices, by 0.85. The switch stays OFF (Chris), so
from fix32 the Mountain's cut banks are back at 0.29.0's level (1/0.85 lighter than 0.30.0's); on = 0.30.0's banks.

### Rough verges: lush (fix32, 15 Dec; `scenery.rough_verges_survey.lush`, on)

SEEN 2023 onboard 1163.0-1168.8 s (Brandish approach, 56,430-56,790): dense green long grass with seed heads over the
verges and banks. 0.31 drew tan straw tussocks (tint `[1.0, 0.9, 0.66]` on the tawny tussock cells, atlas mean sRGB
104, 97, 65), sparse, on a tan moor-turf bank, and about 90 % of the clumps stood inside or behind the bank (buried or
out of sight). MEASURED per channel against the road in the same frame (patch / road): film sunlit bank 0.83, 0.90,
0.63 (56,550 R, 1166.1 s) and verge 0.91, 0.92, 0.66; staging-0.31 render bank 0.79, 0.74, 0.58 (G/R 0.94: tan); lush
0.74, 0.78, 0.57 with plants in the box (G/R 1.05; film 1.08). On every rough stretch (hand and survey): plant tints
tussock `[0.90, 1.0, 1.0]`, rush `[0.95, 1.0, 0.95]`, bracken untinted (green in June); m2 x 0.85, height_scale 0.9,
width_scale 1.45; a plant whose line to the road crosses a bank is moved onto the bank's road face and top
(`Scenery._lush_onto_banks`; in front of a hedge or wall instead); the ground (`moor_verge` strip, `moor_bank` bank)
x `ground_tint [0.95, 1.10, 1.02]` within 14 m of the centre line (`rough_verges.zone_tint`, read by `vcol.colours`).
Cost, section 56.0-56.95 km: rough clumps 2,044 -> 2,179 (+6.6 %), veg_moor faces 8,176 -> 8,716, scenery faces
58,088 -> 58,628 (+0.9 %). ESTIMATED: sizes, density, the tints' level. enabled: false = staging-0.31.

**Plant patches** (`scenery.moor_cover.v2.patches`, on). The same number of moor plants per band, kept inside patches
covering about 35 % of the ground (`moorart.patch_keep`: plane waves 3-25 m, soft edge), so they stand in groups with
open sward between instead of an even scatter. **Broken fringe** (`v2.fringe.broken`, on): the ribbon rows cut into
runs by an along-road field (45 % open), wandering 0.35 m in and out, their tops rising and falling; the quads saved go
to fringe tussocks every 2.0 m (was 2.5) gathered in patches. Section 43.4-55.6 km: MoorCover 83,885 -> 84,085 plants,
fringe ribbon quads 13,409 -> 3,582, fringe tussocks 6,084 -> 7,607, scenery faces 750,527 -> 747,556 (-0.4 %).
ESTIMATED: every share and wavelength.

**Windy drain and earth strip** (`scenery.verge_strips`, two strips with `material`, on). SEEN 2023 1075.1 s (52,050:
brown wet drain, sRGB 112, 91, 78) and 1077.0 s (52,150: pale bare earth 1.2-1.5 m, 164, 154, 145); survey rows 52,020-
52,070 and 52,060-52,210 L. `verge_ditch` 52,000-52,075 L (1.0 m) and `verge_earth` 52,075-52,230 L (1.3 m): the gravel
grain under their own 256 px macros (+0.3 MB in all). Drawn flat. ESTIMATED: colours, ends, widths. Needs the texture
build (`textures.py <section> --only verge_earth,verge_ditch` for a section).

## Bumps, jumps and surfaces from the film commentary

`data/road_events.csv` lists what the driver says about the road: bumps, crests, compressions, jumps,
bumpy stretches, high-grip surfacing, kerbs used. `build_track.py` adds each bump, crest and jump as a
smooth hump (compressions and dips as a hollow) of the logged length at the middle of its stretch.
Amplitudes are guesses: `elevation.event_scale_short` and `event_scale_long` scale them (long features
start at half, because the logged ride heights already show part of them). Bumpy and high-grip
stretches become their own road material (`tarmac_bumpy`, `tarmac_highgrip`) with their own grip
settings in `config/surfaces.yaml`. Kerb, pavement and wall notes are not built yet.

## Real-world look: building styles, tree species, landmarks

`pipeline/styles.py`, `pipeline/landmarks.py`, `config/scenery_style.yaml` and `config/landmarks.yaml`.

**Buildings.** Every map footprint is kept exactly; the look comes from the map where it says (class,
floors, roof shape, roof and wall colour or material: about 1,800 of 6,500 buildings carry at least one of
these) and otherwise by rule from where the building stands: shared walls (terrace, semi), size and shape,
land use (farmyard barns, industrial sheds), the business inside it (Overture places: pubs, hotels, shops)
and how built-up the area is. Ten kinds (terrace, semi, detached, cottage, apartments, shop, pub, church,
barn, industrial, outbuilding) set storeys, roof shape (gabled, hipped, pyramid, mono-pitch, flat; fitted
over any footprint shape), pitch, wall and roof look. Within 70 m of the road: windows per storey, a
front door facing the road, shop fronts and fascias, pub signs, chimneys. The palette per stretch of course
(Bray Hill semis in render and red brick, Glen Vine bungalows, white Kirk Michael terraces, Ramsey pastel
terraces...) is in `config/scenery_style.yaml`, taken from the 2023 onboard lap notes. Choices are seeded
by the map id, so a rebuild does not repaint a building.

**Roofs and barns by rule, T-120** (20 Dec 2026). Where no map tag, film row, hand row or landmark names a house's roof,
the rule used to make one in two of them red, brown or grey tile. The films show mostly grey slate: of 70 such roofs
within 25 m of the edge, 44 could be read in the April 2022 car film and the 2025 360 lap, and 34 were grey slate,
4 grey concrete tile, 6 red or brown tile (`data/roof_rule_sample.csv`, SEEN). The re-pick (`scenery.roof_rule_t120`)
uses those shares, seeded by the building's id alone, so nothing else moves. The Ramsey edge (38,900-39,600) keeps
mostly red and brown tile, as the films show there. A long footprint in residential land, or one the map calls a house,
is no longer drawn as a farm barn (`scenery.barn_fix_t120`). The QA of lap 0.40.19 (`docs/reviews/qa-buildings-v0.40.19.md`)
put right single buildings by their map id (`map_id:` in `config/landmarks.yaml`, rows in `data/building_fronts.csv`;
`scenery.qa_buildings_t120`): the Mountain shelters are glazed stone huts with dark slate roofs, the estate bungalows
at 58,712-58,755 R white and cream under brown tile. ESTIMATED: the weights, and which outline is which film building.

**A film row on its own building, T-123** (20 Dec 2026). A survey row used to style every outline on its side near its
stations. Now a row about one building at the footway styles nothing 14 m or more back. A row about a portaloo, a tent
or a bus shelter styles no outline over 12 m2. A row about one building styles one outline, with the parts that share
its walls (`scenery.film_match_t123`). So the Old Courthouse's stone left the two houses behind it; these are white
under grey slate, as the films show (`scenery.qa_buildings_t123`). Red tile roofs are drawn in a dull red-brown,
`tile_red_brown`, as the films' concrete tile reads, not orange (`scenery.tile_red_t123`). ESTIMATED: the limits, the albedo.

**House types** (`pipeline/house_types.py`, `scenery.house_types`, 12 Dec 2026). A house whose front wall is within
`reach_m` (60 m) of the road edge and whose footprint fills at least `min_fill` (60 %) of its bounding rectangle is
drawn as a type, not as its extruded footprint: semi pair (two-storey bays, paired doors under a canopy, shared
stack, hipped), terrace (split into houses 4.5 to 6 m wide, each with its own door, colour, eaves and floor, a stack
at each party wall), cottage, bungalow, detached, villa, farmhouse with an outbuilding, shop, pub. The type comes
from the film row beside it (value and notes: SEEN), else from the rule's kind (ESTIMATED); colour, storeys and roof
look as before. Dimensions are estimated from the 2023 film frames named in the module. Within `near_m` (28 m) the
front wall has real openings (glass set back in reveals) and the small parts (sills, surrounds, pots, barge boards,
gutters, downpipes, lettering strokes) are added in the kind `HouseTrim`, drawn to 250 m (`config/track.yaml`), in
atlas colours only: one more object per pair of chunks. Landmarks, flat-roofed blocks, churches, sheds and odd
footprints are drawn as before. `build/<section>/house_types.csv` lists every typed building, its type and the film
row it came from. `enabled: false` switches the types off (the key is not `on`: YAML reads a bare `on` as true).

**Village depth** (13 Dec 2026; review-v16w north star 8, "windows flat"). The worst view is already 1.22 M
triangles, so the depth is painted, not modelled. The window and door atlases (`pipeline/textures.py` `windows()`,
`doors()`) carry a reveal ring round each cell (the head soffit in shadow, the jambs half lit, the sill top lit), a
raised bevelled frame, glazing bars, the glass about 12 cm back with a soft shadow from the head and the left jamb,
net curtains in about half the cells, and the terrace opposite reflected in the glass, each pane at its own slight
tilt. One height field gives the normal maps `n_bld_window` / `n_bld_door` (legacy `sBump` and the IBL normal) and
the IBL AO. Openings with real reveals (house types within `near_m`) take each cell inside its ring
(`styles.window_uv(style, inset=True)`), so the reveal is not drawn twice; shopfront cells have no ring. Geometry:
only a flat hood over about half the near front doors without a porch (`scenery.house_types.door_hoods`, and
`door_hoods` in the scenery defaults for the other buildings; 10 triangles each). Knobs: `config/materials.yaml`
`village_depth` (`enabled: false` = the v16w atlases), ring widths in `styles.WINDOW_RING` / `DOOR_RING`.
SEEN in the 2023 onboard (Kirk Michael 23.3-23.7 km, Ramsey 37.9-38.3 km, Union Mills 4.0-4.3 km): white uPVC or
painted sashes set into rendered walls, slate or concrete sills, some door hoods. ESTIMATED: every size, shade and
share. Cost, measured on section builds (Full detail, 180-degree view, rf2_files): no new objects; the 2,000 m
Douglas view (the lap's worst) +280 triangles (597,960 to 598,240 in a 1-3 km section), Kirk Michael +300, Ramsey
+380, Union Mills +140; 21 + 29 + 12 + 21 hoods in those four sections, so about +5k triangles lap-wide (estimated,
not a lap build). Textures +1.3 MB (n_bld_window 0.35, n_bld_door 0.70, the IBL AO maps 64 px to half size).

**Near detail on houses and walls** (15 Dec 2026; Chris: ruthless realism, every part ON lap-wide, each switchable after
the fps run). No new material, texture or kind; every switch off gives the 0.32 output byte for byte (checked on the
Kirk Michael section: identical `scenery_s0.obj`).
- Houses (`pipeline/house_detail.py`, `scenery.house_types.extras`): on every house type within `near_m` (28 m) of the
  road edge: glazed uPVC porches (share 0.2, houses with a front garden and no porch of their own), lintels over the
  windows of stone and brick fronts, TV aerials on a stack or the ridge end (0.3), satellite dishes on the upper wall
  (0.12), a blank name or number plate by the door (0.6), pots and troughs by the door in a front garden (0.3), one or
  two wheelie bins beside the front in the garden, never on the pavement (0.2; blue, green, black, grey as the films
  show them), and a car nose-in on the drive of detached houses, bungalows, semis and villas with 6.8 m in front
  (0.35; the race-day parked car model, kind Parked). Seeded by each house's place, not its random stream. SEEN: the
  frames named in the module (2023 onboard Kirk Michael 23,240-23,400, Union Mills 4,080-4,240, Crosby 7,320-7,460;
  2025 onboard Kirk Michael 23,360). ESTIMATED: every share and size.
- Walls (`scenery.near_detail.walls.detail_v2`, `Scenery._near_wall`, `_edge_stones`): (a) on-edge coping, the Manx
  "cock and hen" row of upright stones, where a film note names it and on 60 % of the rough tops (SEEN 2023 onboard
  Crosby 7,538-7,570 R; Kirk Michael 23,400 R was named too, but its frames show none); each stone its own thickness (8-22 cm), height (14-30 cm) and lean, road face,
  top and the end the oncoming rider sees (6 triangles); (b) moss: the foot row of stone walls green, of rendered walls
  grimy, 15 % of the on-edge stones mossy (vertex colour; subtle in the offline render, check in the game); (c) village
  walls: rendered, white and brick roadside walls within `reach_m` get a LOD0 like the stone walls (plumb, flat slab
  or rounded cap coping) where they were plain slabs; (d) pier caps: a slab and a shallow pyramid on the film gateposts
  and the front-garden piers (SEEN Crosby 7,300-7,340 R).
- Cost (section builds, collision.py and rf2_files, Full detail, worst 180-degree view of each section):

  | Section | Triangles before -> after | Objects |
  | --- | --- | --- |
  | Douglas 1-3 km (the lap's worst view, 2,000 m) | 595,955 -> 616,103 (+20,148, +3.4 %) | 362 -> 368 |
  | Kirk Michael 22.5-24.1 km | 346,489 -> 374,057 (+27,568, +8.0 %) | 297 -> 299 |
  | Union Mills 3.7-4.5 km | 314,682 -> 342,746 (+28,064, +8.9 %) | 215 -> 216 |
  | Crosby 7.1-7.8 km | 343,023 -> 359,721 (+16,698, +4.9 %) | 183 -> 184 |

  Walls are most of it (Kirk Michael: Walls +24.7k, HouseTrim +2.2k, Buildings +0.3k, Parked +0.3k). Lap-wide,
  ESTIMATED from the sections (no lap build): about +0.45-0.6 M drawn triangles, the lap's worst view about 1.265 M
  (0.30.0: 1,244,715), objects about +6. Levers, largest first: `detail_v2.edge_coping.share_of_rough` (0 = on-edge
  only where a note names it), `detail_v2.village.enabled`, `house_types.extras.cars`.
- **Superseded for bare stone walls by `scenery.stone_walls` (16 Dec 2026, `docs/stone-walls.md`).** What follows still
  holds for rendered, white and brick walls, and for stone walls when that switch is off.
- **Wall coping: on edge only where seen (15 Dec 2026, review-v0.32.0 finding 3).** The rule share stood stones on
  edge on 60 % of the rough tops (231 places in the 0.32.0 log, `near_wall_edge_at`) and read as battlements lap-wide;
  15 % of them were whole green stones (bright cubes). The survey names stones on edge in two places: "crenellated
  coping" at Crosby 7,538 R (2023 164.2 s: square blocks about a hand high, a block apart, SEEN) and 60,115-60,352 R
  (1254.8 s, SEEN). The note test also read "apron edge" (4,320 L) as "on edge"; it now needs the words. Switch
  `detail_v2.edge_coping.seen_only` (`enabled: false` = as 0.32.0):
  - stones on edge only where a note says on edge, cock and hen, upright stones, crenellated or castellated, or `seen`
    lists the stretch (`[[from_m, to_m, L|R|B]]`, for a frame read with no note); the other rough tops keep 0.31's
    uneven ridge, and flat or cap copings by note or `coping_share`;
  - cock and hen: thin slates (`thick_m` 0.04-0.08 m) close together (`gap_m` 0.01), standing `stand_m` 0.10-0.18 m in a
    course whose tops wander within `top_jitter_m` (0.03); crenellated: short blocks with gaps (`crenel`: 0.12-0.20 m
    long, 0.08-0.14 m high, 0.12 m apart);
  - moss: no green stones; a faint tint (`moss_tint`) on the stone tops only, in patches along `moss_share` of the run;
  - a white wall whose note names no coping gets a flat slab (`village_copings: {wall_white: flat}`; SEEN 2023 161.3 s,
    Crosby 7,323-7,344 R: the white retaining wall with the Three Legs has a smooth flat coping; 0.32.0 drew a rounded
    cap). Data: the two 2023 rows at Crosby 7,185-7,213 and 7,234-7,302 R now say "flat concrete coping" (SEEN 160.2-160.6
    s: dressed-stone retaining walls with a level slab), so they take the flat coping.
  - Measured: the 0.32.0 lap drew 8,359 m of on-edge coping (46,949 stones, about 280,000 triangles in the GMTs);
    with seen_only only the noted places remain (Crosby 7,538 R, 11,116 L, 60,115-60,352 R, and the castellated culvert
    walls on the Mountain where `_wall` draws them): Crosby 6.95-7.75 km 8 m, 60.05-60.75 km 214 m (crenel). The Crosby
    wall under the tall hedge is now drawn on to 7,570 R (white walls v2, below).
- **White walls v2 (15 Dec 2026, review-v0.32.0 finding 7 / plan 7).** Each part behind its own switch, all on:
  - `scenery.white_walls_v2`: the white-wall test (`WHITE_WALL`) wanted "white" straight before painted, rendered or
    washed, so "white retaining wall", "white garden wall", "white rendered low wall", "low white render wall" drew in
    `wall_house` (a cream-tan render) or stone. `WHITE_WALL_ADJ` lets up to three words (retaining, garden, low,
    painted, rendered, render, stepped, block, curved, ...) stand between "white" and "wall"; the wall is then
    `wall_white` (whitewashed rubble texture) and, with `seen_only`, a flat coping. 21 rows match; each was read
    against its film frame: 17 SEEN white (1,057 R 2025; 1,236 L; 6,151 R; 6,613 R 2025; 6,642 R; 7,323 R; 7,489 R;
    11,811 L; 27,627 R; 27,977 R; 31,573 R; 31,715 L; 31,777 L; 31,787 R; 32,107 R; 38,774 L; 38,840 L), 4 SEEN not
    white and listed in `not_white` (630 R pale grey render, 1,357 L dark rubble, 6,392 R grey stone, 38,619 R
    beige-grey render under the hedge). `enabled: false` = as 0.32.0.
  - `scenery.crosby_crenel_wall`: the low wall under the tall clipped hedge at Crosby 7,551-7,608 R (already a 1.1 m
    wall with a 3.2 m hedge from `data/edge_heights_film.csv`, not a hedge bank) carries the crenellated coping of the
    row before it from the crossing to the white gable: `seen` entries now take a style and a switch,
    `[7538, 7570, R, crenel, crosby_crenel_wall]` (it drew tight cock-and-hen slates). SEEN 2023 onboard 164.1-164.7 s.
    The rows here are not shifted: the map's Eyreton Road (7,503 R) and Kissacks Lane (7,586 R) sit where the film
    shows them (163.8 s, 165.0 s). `false` = the entry is skipped.
  - `scenery.swan_wall_rubble`: a landmark `wall` entry may name a scenery wall `material` (and `material_switch`); the
    Swan's corner wall (38,146-38,169 R) is drawn by `Scenery._wall` in `wall_white`, whitewashed slate rubble with a
    flat top (its `note`), as the 2023 onboard shows (775.3-775.8 s), not the smooth `render_white` look. `false` = as
    landmark pass E.
  - Kirk Michael 23,400 R, named in the coping comments as seen with stones on edge, has no such note: the 2023 frames
    488.6-490.7 s show white house fronts, a grey rendered wall and flat-topped walls there; it stays out of `seen`.
  - Checked (section builds ww_crosby 5.95-7.80 km and ww_ramsey 37.6-39.0 km, all on, against the 0.32.0 lap backup
    and the 2023 frames): Glen Vine 6,151-6,176 R drew a grey-tan render wall and is now a white wall with a flat coping,
    as the frame at 143.7 s; Crosby 7,323-7,344 R white behind the race blocks; the Crosby wall top at 7,551-7,582 R
    shows crenels (40 m, was 8 m); the Swan's wall white with the rubble grain. Build stats: 17 rows white lap-wide,
    `survey_white_wall_m` 158 m (Crosby section) and 194 m (Ramsey section). Cost: a material change for the white
    walls (same coping, flat), the crenel blocks fewer than the tight slates they replace, the Swan's wall about 0.8 k
    triangles of LOD0 (ESTIMATED; no lap build).
  - Open: at 7,551-7,608 R the hedge the frames show above the wall is not drawn in the section render (spectators
    stand behind the wall where the hedge should be), before and after this change.

**Trees** stand where the canopy-height data has a crown, at its height, as one of 14 species with their
own shape (round, oval, wind-bent hawthorn, cone, umbrella pine, Cordyline "Manx palm"). Species: from the
map's leaf type where mapped (about 3,000 trees), otherwise by rule: stretch mix, garden or town, woodland
block or single tree, upland plantation (conifer above 150 m). No trees within 80 m of the road on the
Mountain. The mix is checked against Manx sources: DEFA plantations are mainly Sitka spruce, Douglas fir
and pines, with most larch lost to *Phytophthora ramorum* ([biosphere.im](https://www.biosphere.im/news/celebrating-international-day-forests));
lowland estates are mainly sycamore, ash and beech ([manx.news, Government House](https://www.manx.news/tree-surgeons-attend-to-needy-trees-at-gov-house/));
about one hedgerow tree in five is ash and most ash has dieback ([Manx Radio](https://www.manxradio.com/news/isle-of-man-news/always-look-to-plant-disease-resistant-species-says-tree-expert)),
so a third of ash is drawn with a thin, pale crown; Glen Helen has beech, sycamore, oak, spruces and Douglas fir
([gov.im](https://gov.im/categories/leisure-and-entertainment/walking/national-glens/glen-helen)); hedges are hawthorn,
blackthorn, hazel, ash and oak, sod banks carry gorse ([Manx hedge code](https://www.gov.im/media/277574/revised-hedge-code-2017.pdf)).
Gorse is mostly out of flower in race fortnight (common gorse flowers in spring, western gorse in late
summer: [Manx National Heritage](https://imuseum.im/search/collections/objects/mnh-museum-508012.html)). **Shrubs**: gorse clumps on the roadside banks (Cronk-y-Voddy, Creg to Hillberry) and in mapped
scrub and heath; heather and bracken on the Mountain. **Rivers and streams** mapped as lines are drawn as
water ribbons within 150 m of the road (on the ground, not cut into it).

**Atlases.** Buildings, trees and shrubs use three materials, `bld_wall`, `bld_roof`, `veg_leaf`, each an
8 x 8 atlas (`build/<section>/textures/*.tga`, PNG copies alongside) with one cell per look. Faces map to
their cell, so a painted texture can replace a flat colour cell later with no geometry change.
`windows/export_gmt.py` copies the atlases into MAPs.

**Landmarks** (`config/landmarks.yaml`, about 40): pubs, hotels and churches restyled on their real
footprints (towers and spires added to churches), stone parapets at Braddan, Ballaugh and Sulby bridges,
Guthrie's Memorial, the Mountain Box, Black Hut and Graham Memorial, the Snaefell Mountain Railway with
its crossing at the Bungalow, and the race-day footbridges at Parliament Square and the Bungalow.
Position and footprint are measured (map; footbridges from the film log); the look is estimated and
written next to each entry. `build/<section>/landmarks.csv` lists what was placed, where, and anything
not found.

**Detailed landmark models** (`pipeline/landmark_models.py`, `model:` in `config/landmarks.yaml`). Key
landmarks are modelled on their measured footprint instead of a plain box:

| Model | Used for | What it adds (all ESTIMATED, set in `model_opts`) |
|---|---|---|
| `inn` / `cottage` | Creg-ny-Baa, Ballacraine, Quarterbridge, The Raven, The Central, The Swan, 7 more pubs; Kate's and Sarah's Cottage | framed sash windows with glazing bars and stone sills on every wall a driver sees, door with surround, fanlight and step, porch, painted plinth and eaves band, front dormers (Creg-ny-Baa: 4, from the film), chimney stacks with caps and pots, picnic benches out front |
| `grandstand` | Douglas Grandstand (replaces the box) | 14 stepped seating tiers, aisle steps, front wall and rail, back and stepped end walls, mono-pitch canopy on steel columns with a fascia board, glazed race-control tower at the approach end |
| scoreboard | opposite the Grandstand (`grandstand.scoreboard` in track.yaml) | plinth, dark green board, columns of white number plates, clock faces along the top, sloping roof |
| `station` | Bungalow station | veranda on posts with valance, name board, windows and door; a Snaefell tram car on the mapped rails beside it (teak and cream, clerestory roof, bow collector) |
| `shelter` | Graham Memorial | open stone shelter: corner piers, low walls, solid back, pyramid slate roof, bench and plaque |
| `cairn` | Guthrie's Memorial | stepped base, tapering stone shaft and cap, bronze plaque to the road, flagpole |

Accuracy pass (2026-12-08), from the open-roads road-car film (frames at each landmark) and published notes
(Protected Buildings Register entry for Kate's Cottage, TT Grandstand and scoreboard histories, CAMRA pub
listings): Grandstand race-control tower red brick with white floor bands, white steel stands over a dark
wall, timekeepers' box at the start line; Kirk Braddan's tower flat-topped (no spire); Ballacraine is a
white Georgian house with a portico (a pub no more); Quarterbridge low and cream with the brewery name on
the approach gable (generic strokes, no brand); The Raven and Creg-ny-Baa with their names on the gables;
Ginger Hall black-framed; Kate's two storeys with a porch; Sarah's in stone; Graham Memorial an alpine
gable; Guthrie's a rough cairn with an obelisk; Parliament Square's three-armed lamp; permanent footbridges
as white steel trusses (grey on the Mountain); Bray Hill semis with two-storey bays and tiled roofs.

Every stone road bridge also gets coping along its parapets and a capped pier at each end. Town buildings
get detailed shop fronts (stall riser, mullions, pilasters, fascia, cornice), and two-storey houses on Bray
Hill and in Ramsey get canted bay windows (`bay_share` in scenery_style.yaml; film shows Victorian bays).
Model parts use the atlas cells, the textured wall families and the drawn windows (bld_window), so they add no materials. The shapes are general for each type; Chris's
Mapillary photos and the Geograph index (PR 11) are the next step to correct each landmark's details.

**Roadside one-offs (pipeline/street_furniture.py).** Items logged once in the films and the 2008 circuit
guide (data/roadside_reference.csv) are modelled, not boxes: the 37 published milestones (white-painted
stone, black top and figures), Mountain marker posts (white with red tops, intermittent rows), UK
three-aspect signals on backboards, the green bus shelters (Snugborough, Glen Vine, Schoolhouse), the red
and white windsock on the Mountain, marshal huts by type (green cabinet, timber hut with post board, stone
hut, rendered box, race-week caravan), race-day marshal posts (board, flag box, bench), K6 phone box,
pillar box, lamp posts, telegraph poles, railings (Braddan, Ginger Hall, Bedstead) and black-and-white
painted kerbs. OSM points for signals, lamps, power poles and post boxes use the same models. CG08 walls
(Handley's and Glen Tramman high walls, Milntown, Hillberry low wall, Quarry Bends ivy wall, Churchtown,
Braddan church wall, Laurel Bank rock face) are drawn only where the map left the roadside empty; padded
walls and big bales join the race-day layer. Sizes are UK/Manx standard items, ESTIMATED.

The Bungalow tram crossing (Snaefell Mountain Railway, the only railway on the course; rails at map 49,649-49,652)
has its own signals, not ordinary traffic lights (`lx_signal`, `lx_signal_back`; 13 Dec): two chequer-bordered
three-lens heads on a cranked grey post with a St Andrew's cross and a small blue plate (riders' left, 49,641; 2023
onboard 1028.3 s), and for the downhill traffic the same heads with the cross on top and a KEEP CROSSING CLEAR plate
(riders' left, 49,668; 2026 TT film shot 364 s). Lamps dark (race day). Three film-log signal rows that the 2023
onboard shows as empty road (Bray Hill 1,150, Glen Vine 6,600, Crosby 7,850: the road-car film's placement error
put the OSM-mapped signals at 940-984, 6,415-6,467 and 7,541-7,550 a second time) were removed.
White tubular gates with a red disc on each leaf stand closed across the summit line on the riders' left at the road
end of the crossing fences (`street_furniture.tram_gate`, tramway `gates.sides`; 2023 onboard 1028.0-1028.6 s, 2026
film 362-364 s). Four more film-log signal rows that doubled mapped signals were cut (13 Dec): Glen Vine 5,880 and
Ballacraine 12,210 removed, Parliament Square and May Hill kept as one left-kerb signal each where the 2023 onboard
shows it (776.0 s, 784.0 s).

**Lettering and glazing (13 Dec, review-v16v plan 8).** `landmark_models.letters` paints lettering 0.28 m tall or more
in a 5 x 7 block font (`FONT7`, strokes merged into few rectangles, about the same triangle count as the old 3 x 5),
smaller lettering in the 3 x 5. A sign row can bow (`arch`, metres; CREG-NY-BAA over THE RESTAURANT / THE DINING ROOM).
Chapel windows take `bars` (white mullion, transoms and a Y in the round head at Kirk Michael, 488.7 s; diamond leading
at Kerrowmoar, 669.9 s). Quarterbridge's east end: OKELL'S larger and higher, a thin dark gutter line (`blank_trim`)
instead of the front's navy band (55.8 s).

**Added landmarks.** Lezayre War Memorial (Churchtown): red sandstone cross on a pillar about 6 m high,
white marble tablets, bowed WWI soldier on the front ledge (published description, Protected Building 319;
exact spot estimated). Hillberry grandstand: small covered stand on the outside of the corner (the
post-war stand was replaced in 2017; side, size and colours estimated, no photo yet).

**Corner notes.** `pipeline/course_notes.py lap` writes `build/lap/course_notes.md`: every named corner on
the map with its direction, tightest radius, our AI speed and the film commentary for that stretch.

## Landmarks checked against photos (v13)

Chris's landmark photo set (323 photos, 23 landmarks, 2026-12-08) is reference only and stays out of
the repo. Each corrected entry in `config/landmarks.yaml` says what the photos show. New model options
(`pipeline/landmark_models.py`, `inn()`): `wall_text` (real painted names in a 3x5 block font),
`bands` (painted string courses), `quoins`, `balcony`, `turret` (corner bay tower); `gable_sign` takes
`at: departure`, `full: true` (whole gable painted) and `rows_second`; `cabin` takes `glazed_floors`,
`roof_look`, `roof_overhang_m`. New wall look `render_salmon` (Halfway House).

| Landmark | Changed |
| --- | --- |
| Quarterbridge | 2 storeys, corner bay tower, blue plinth and band, THE QUARTERBRIDGE on the front |
| The Crosby | white, dark slate, dormers, big beer garden |
| Halfway House (new) | the old Waggon & Horses, 8.29 km on the LEFT (geotagged photos); salmon render, cream quoins and surrounds, HALF WAY HOUSE on the cream west gable |
| Ballacraine | no portico (a door hood), tall end stacks |
| Glen Helen | long white two-storey front, black plinth |
| Sarah's Cottage | white painted, not bare stone |
| The Mitre | pale render, THE MITRE between the floors |
| The Raven | light grey render, THE RAVEN on the front, cream gable |
| Ginger Hall | hipped roof, black bands, GINGER HALL HOTEL on both faces |
| The Central | white, three storeys, black name fascia |
| Bungalow station | stone walls, steep slate roof |
| Creg-ny-Baa | first-floor balcony with white railings, real gable lines, race box with green roof (new) |

Still estimated: window counts, which end/gable carries a feature where the photos do not show it.

### Pub remodels as blocks (15 Dec 2026, `docs/landmarks/`)

**The pubs:** The Raven, the Sulby Glen Hotel, Ginger Hall (and its wing) and Creg-ny-Baa were remodelled from the 2023
onboard. Each has its own findings file: `the-raven.md`, `sulby-glen-hotel.md`, `ginger-hall.md`, `creg-ny-baa.md`.

**The switch:** each entry keeps its old model and carries a `remodel:` block.

- `enabled: true` (default): its keys replace the entry's (`pipeline/landmarks.py` `apply_remodel`).
- `enabled: false`: the 0.30 model.

**`model: blocks`** (`pipeline/landmark_pubs.py`): the building is a list of blocks placed in metres in a frame tied to
the footprint:

- u runs along the front from the corner the rider reaches first;
- v runs back from the road.

Each block has:

- its own eaves and wall look;
- a roof: gable (ridge along u or v), hipped, or flat, with an optional parapet and kneelers;
- an optional canted front corner;
- per face (front, back, start, end, cant): openings (sash, arched under a hood, door, plate glass, black heads),
  bands and projecting cornices, oval cartouches, and lettering;
- stacks, canted bay towers, porticos with railed balconies, lean-to canopies and plain boxes.

The plinth follows the ground along each wall.

**`base: wings`** draws the `wings` model first: Creg-ny-Baa keeps its 13 Dec rebuild, with corrections and kneelers.

**New looks:** `render_warm_white` (Creg) and `render_putty` (Sulby's west block), family-only in `pipeline/styles.py`.

**New lettering panels:** `raven_*`, `gh_front`, `gh_hotel`, `gh_restaurant`, `gh_takeaway`, `sulby_name` in
`config/branding.yaml`.

### Notes for the next owner (cloud handover, 2026-12-08)

- Ownership while the cloud ran: landmarks (`config/landmarks.yaml`, `pipeline/landmark_models.py`),
  building styles (`pipeline/styles.py`, `config/scenery_style.yaml`), roadside one-offs
  (`Scenery._log_items`, `pipeline/street_furniture.py`), trackside dressing (`pipeline/dressing.py`,
  `config/dressing.yaml`, see `docs/dressing.md`) and woodland within ~150 m.
- Chris's decisions: race trim by default (bales, air fences); yellow interlinked crowd barriers only at
  junction mouths, gateways and unlined gaps; no real brands or event marks in scenery lettering
  (generic names only; pub and place names are fine); the photo set is reference only.
- Halfway House: Chris remembered it as red brick on the right; geotagged 2025-26 photos show salmon
  render on the LEFT at 8.29 km (race direction). The build follows the photos.
- Still to check in game: lettering legibility and z-fighting (letters sit 6-7 cm off the wall), Creg
  gable lines (which gable says DINING ROOM vs RESTAURANT is a guess), Quarterbridge bay-tower end,
  window counts everywhere, Ballacraine's red-window cottage (generic building), Ginger Hall arched windows
  (drawn square), the Crosby's timbered gables (dormers stand in).
- Photo sheets not yet used for model changes: Braddan, Union Mills, Kirk Michael church/chapels, May Hill,
  Gooseneck, Guthrie's, Hillberry, Signpost, Governor's, Bray Hill (no single building at the open corners).
- Pitfalls met: kind names must keep object names <= 31 characters (hence `BldBack`); `SPECIES` has no
  holly; plain-scalar `measured:` notes in landmarks.yaml must not contain ": ".
- Cloud previews were three.js in headless Chromium reading the OBJs (atlas cells by UV, textured
  families as family colour x vertex tint); they are not in the repo and only approximate the game.

## Junctions and side roads (v12)

Run 11: junctions looked missing (the crossroads at the bottom of Bray Hill). They were in the build,
but the kerb, pavement and grass verge ran straight across every mouth and the side road started
underneath them. Now (`Scenery.junctions`, `_side_roads` in `pipeline/scenery.py`):

- every mapped road, lane, farm track and drive that meets the course gets a mouth: the kerb drops,
  the pavement stops, and the verge strip is tarmac for `mouth_depth_m` (5 m) over the side road's
  width plus a bellmouth splay each side;
- the side road itself runs `side_road_m` (100 m) from the course, with a boundary each side beyond
  the bellmouth: garden walls in built-up stretches, hedge, stone wall or sod bank in the country,
  nothing on the open Mountain;
- no tree stands in a side road;
- `build/lap/junctions.csv` lists every mouth with its station, side, class and name.

Seen: where each road meets the course, its class and name (OpenStreetMap). Estimated: widths and
bellmouth sizes (by class), which kind of boundary each side road has, and that every lane's first
100 m is tarmac (farm tracks included).

**Junction surfaces (13 Dec, Chris: "why do they use a different tarmac colour?").** Up to v16v every
mouth and side road was `road_side` on the legacy two-stage shader. Its name matched the `road_` entry of
`textures.two_stage_keep`, so it was drawn at twice its colour (near white in the renders), with a blotchy
32 m macro, vertex-colour drift and contact darkening, beside a course drawn by the IBL road shader. Now
(`scenery.junction_surface` in `config/course.yaml`, `Scenery.junction_material`): the mouth and the first
`first_m` (8 m) of each side road, measured along it from the course's edge, are `road_mouth` (the course's
colour and grain); the side road beyond is `road_side` (a touch lighter and warmer, older), with a clean
joint. Both are on the IBL scenery shader with the road's roughness range and no vertex colour
(`pbr.scenery.materials`); `legacy: [road_mouth, road_side]` puts them back on the legacy shader, and
`junction_surface.enabled: false` draws road_side everywhere as before. Seen: the 2023 onboard shows the
mouths in the course's grey (Quarterbridge 57-60 s, Braddan 76 s, Ballacraine 249 s, Parliament Square
775 s, Governor's 1241 s). Estimated: first_m and the side road's tone.

Side roads are carried on through the map's next pieces (`_chain`): within 60 degrees, or 80 off a piece
under 25 m (a mini-roundabout arc), and cut only where the road comes back towards the course (within
15 m of its edge and nearer than where the piece starts). Until 13 Dec a piece that started within 15 m
was cut at its first point, so Braddan Road (A23) off the Jubilee Oak ring stopped 13 m in.

## The middle and far distance (v12)

Run 11: "you see straight through the tree line into the void". `pipeline/horizon.py` (settings:
`horizon` in `config/course.yaml`) adds everything beyond the roadside scenery, none of it collidable:

| Objects | What | From | To |
| --- | --- | --- | --- |
| `Horizon_*` | the rest of the island, 150 m cells, coloured by land cover; moorland above 230 m | where the near terrain stops (1.2 km, or the lap's box + 600 m) | the coast |
| `Sea` | one sheet at sea level | | 45 km |
| `FarWoods_*` | woodland canopy as one draped surface with sides | where single trees stop (105 m) | 2.5 km |
| `FarHedges_*` | field hedges and tree lines as low green ridges | 30 m (12 m before 0.18.0) | 700 m |
| `FarBuildings_*` | every mapped building as a plain pitched-roof house, tinted per house | 250 m | 2.5 km |

**The "green mass" (0.18.0, review-v16w plan item 8).** The large flat green faces beside the road in the renders
(Gooseneck 40,880 L, Quarterbridge 1,750-1,905 L and ahead, Braddan 2,600 ahead, Grandstand 60,650 R) were
`FarHedges_*` shells (material `far_treeline`): tree lines up to `far_treeline_max_m` (12 m) and low hedges drawn as a
solid draped shell from 12 m off the centre line, right where the single trees already stand. Seen from the road,
the shell's side and lid are one flat green slab taller than the rider; it also hid houses at the Quarterbridge
approach. Found by rendering without each kind (`FarHedges` removed: the slabs go; trees, crowns and `FarWoods` were
not the cause). Real in the game, not the renderer: the shells are plain geometry (VisGroups High and Full, drawn from
0 m), and the v16q capture `work/render_predict/fin2.jpg` (36.2 km) shows one as a box above the trees, where
`FarHedges_210` and `_214` stand 13 to 27 m from the road. Two switches in `horizon` (`config/course.yaml`):
`far_hedges_clear_trees` (no tree-tall cell, `scenery.canopy_tree_min_m` and over, nearer than
`canopy_shells_from_m`: the single trees draw those) and `far_hedges_from_m` (30: no hedge shell nearer the centre
line). Cost, lap: horizon 807,242 -> 763,730 triangles (-43,512), objects unchanged (871); hedge cells 25,835 ->
20,895. Setting both to false and 0 gives 0.17.0 back.

**The last slab at Quarterbridge (0.19.0, review-v0.18.0 finding 5).** The tall flat green plane 50-80 m ahead right of
centre at 1,905 was `FarHedges_134` (found with `tools/render_offline.py --hide`: gone with `--hide FarHedges`, there
with `--hide FarWoods` or with every single tree, crown and shrub hidden): copse and tree-line cells 57-77 m from the
centre line, up to 16 m tall. The 0.18.0 switch clears tree-tall cells only nearer than `canopy_shells_from_m`
(where the single trees stop, less 15 m: 63.7 m on the lap) and copses were drawn from there out, so for 15-20 m a
solid shell stood among the single trees that already draw that canopy. `horizon.far_tall_shells_beyond_trees` (true):
no tree-tall `FarHedges` cell, copse or hedge, nearer the centre line than `trees_kept_within_m` (78.7 m on the lap)
plus `far_tall_shells_margin_m` (5); low hedges stay. Cost, lap: horizon 763,688 -> 737,802 triangles (-25,886),
objects unchanged (871), 2,499 cells left to the single trees. Seen in the render at 1,905: both the tall slab and the
light angled plane left of centre are gone; the trees and houses behind show (`out/fixes_0190/qb_1905_*.png`, not
committed). false = as 0.18.0.

**The sea down Bray Hill (0.19.3; Chris, 13 Dec: "the distant horizon still shows sea and coastline").** Not the
shells: a hole in the ground. `build_track.py` draws the near terrain to `far_terrain.max_distance_m` (1,500 m) from
the road, but only inside the lap's bounding box + `far_terrain.margin_m` (600 m), and the island mesh started 1,200 m
from the road everywhere. At the lap's four extremes (the south edge is Quarterbridge, 1,947; also Ramsey, the west at
13,700 and the north at 32,200) a band 600-1,200 m off the road had no ground, and the sea sheet showed through it:
from St Ninian's (about 420-700 m) a bay with a shore just right of straight ahead, over Pulrose and Kewaigue, 2.4-2.5 km
off. Geography: Bray Hill runs south-west (true bearing 226-235); Douglas Bay lies south-east to east (130-160), behind
the rider's left shoulder, and ahead are the Dhoo valley and the hills of Kewaigue and Santon, so the 2023 and 2025
onboards show only houses and trees at the end of the road. `horizon.fill_terrain_gap` (true): the island mesh starts
where the near terrain really stops (`horizon.near_cover`), 471 cells (10.6 km2) filled. Cost: +942 triangles, objects
unchanged (871), far-land tiles unchanged (55). false = as 0.19.2.

Sight lines (`tools/sea_sightlines.py`, the v16r test as a tool; eye 0.9 m, every 2 degrees, 13 km): stations 0-800,
110 degrees either side, 1,785 lines: island bare 352 (v16r: 349), ground as drawn 350, with the build's scenery 1
(0.19.2: 600 m, bearing 233, the hole at 2.5 km) and 0 with the fill. Stations 0-1,100, all round, 4,163 lines: 0.19.2
4 (550, 600, 700 m ahead through the hole; 150 m, 98 degrees left over the town to the open sea 11 km off, which is
plausible), with the fill 1 (the 150 m line). The 0.18.0-0.19.0 shell switches do not reopen the sea: with all three set
back (`far_hedges_from_m` 0, `far_hedges_clear_trees` and `far_tall_shells_beyond_trees` false) the count is the same, 1.

Seen: terrain (Copernicus), where woods and hedges stand and how tall (Meta/WRI canopy height),
building footprints (OpenStreetMap). Estimated: building heights without a mapped height, roof
shapes, all colours, and the moorland line. The far clip plane in the `.scn` is 13 km, so the far
south of the island is not drawn from the Mountain; raise `ClipPlanes` only if the game's depth
precision allows it (to check on Windows).

## v13: hill fog on the Mountain (`pipeline/horizon.py`, `Mist_*`)

The game has no local fog, and time of day and weather are the player's choice, so the mist is drawn:
five see-through shells that follow the ground above the cloud base (`mist.base_m`, 470 m; the road
tops out at 422 m), each a little further off the ground, thin at the base and adding up to white on
the summits. Snaefell, Beinn-y-Phott, Clagh Ouyr and North Barrule lose their tops in cloud, as on
many days. No sheet comes within `mist.clear_road_m` (150 m) of the road, so the car never passes
through one, and it does not shorten visibility along the road.

- Shape: `mist` in `config/course.yaml`. On/off without a rebuild: `mist.draw` in `config/track.yaml`,
  then `python pipeline/rf2_files.py lap`.
- **Off by default from 13 Dec** (`mist.draw: false`; evaluation-20261213 item 6): the 2023 onboard has clear tops in
  every Mountain frame, and the shells are layered alpha over the hills. Still exported; `rf2_files.py` writes
  `build/lap/rf2/variants/mist.scn` (the scene with the shells): `python windows/layout_only.py --variant mist`,
  back with `--step 0`.
- Estimated: all of it (where the cloud sits, its density). Shown from Medium detail up.
- **Not proven:** the material needs alpha blending, which the exporter has not done before
  (`windows/export_gmt.py`, `blend()`: it tries the likely add-on property names and prints which took,
  or lists the related properties if none did). If the fog exports opaque, fix the name there or switch
  `mist.draw` off. Also to judge: draw order against trees and the sky, and whether the cloud
  reflection term (colour-map alpha) tints it.


## Governor's Bridge reworked (0.20.0)

Chris, 0.19.2 lap (13 Dec): "Governors Bridge looks completely broken". Compared: the 2023 and 2025 onboards (frames by
true station, `tools/film_survey.py frame`, 59,780-60,030), Chris's stills (`c031_005`-`c031_012`) and offline renders of a
section build 59.3-60.5 km (`out/govbridge/`, not committed).

- **Road heights** (`elevation.profile_shapes`, `pipeline/build_track.py profile_shapes`): the dip was about 2 m deep with
  its bottom right after the hairpin, because most logged passes there were rides along Glencrutchery Road, the
  embankment 5-35 m away. Now 4.5 m deep, the low point at the mapped bridge over the stream (map 59,913-59,925), about
  11 % down and 6-9 % back up. MEASURED: the one ride that takes the dip (depth 4.2-4.8 m, ends level); SEEN: map bridge
  and stream, films; ESTIMATED: the shape. Worst vertical load in the dip at the 0.19.2 AI's speeds 0.19 g.
- **Edges** (`scenery.survey_edge_fixes`): the hedge bank no longer wraps round the inside of the hairpin (the films show
  boards, a stone block, the white pillar, lawn and trees set back); behind the boards on the left of the dip an ivy
  hedge instead of the 2-3 m stone wall inferred from a low-confidence 2025 row.
- **The junction** (second pass, same day; frames by film time in `out/govbridge/film/hp`, sheet
  `out/govbridge/junction_before_after_film.jpg`): the course turns through the open mouth of the mini-roundabout
  junction, round the nose of a kerbed island carrying a round whitewashed pillar. `road.widen` adds 4.5 m on the
  outside (left) over map 59,840-59,868, the inside edge kept (half width there 3.1 -> 5.2-5.5 m); `road.islands` +
  landmark `type: pillar` draw the island (kerb radius 2 m) and the pillar (1.6 m across, 1.3 m high) at an ESTIMATED
  point (no map feature), and keep race-day boards and people off it (`clear_kinds`). AI (whole-lap aiw on the 0.19.2
  line with both passes' changes): lap 18:57.2 -> 18:56.8, hairpin 35.6 -> 34.8 km/h, speeds change only at 37.5-37.7 km
  (Schoolhouse) and 59.8-60.0 km.
- **Crowd**: `closed.zones` in config/crowds.yaml takes a `side`; the right from map 59,820 to 59,990 (inside of the hairpin,
  right of the dip) is marshals only, as the 2025 row and the 2023 frames show. The lawn outside (left) keeps its people.
- **Tree tunnel** (`scenery.survey_tree_tunnels`): trees 3.5-6 m apart, 15-21 m, beech, sycamore and ash over 59,895-60,070.
  Renders: more crown overhead, but still sky down the middle and over the exit, where the films show a near-closed
  tunnel; the junction mouths at the exit keep trees off the left. Still to do, with the boards that wrap the island
  (the film has them stop at a stone block) and the island's wedge shape.
- **Part 3** (sheet `out/govbridge/junction_part3_film.jpg`, film frames by the corrected alignment):
  - **Film alignment.** The 2023 film's baseline jumped 24 m in 0.4 s after the hairpin anchor (1240.8 s), so every survey
    row from the hairpin to Glencrutchery Road stood 25-85 m too far round: the pillar row at 59,889 (it is at 59,860), the
    left Arai boards in the dip's straight (they are before the bridge bend), the Victoria Road mouth at 60,102 (map
    60,009). Two checked anchors (1242.4 s = 59,860 pillar abeam; 1247.1 s = 59,918 the bridge bend) and the 1252.7 s
    candidate promoted (60,009, the dip exit) re-place the 2023 rows between 1240.8 and 1258.9 s only (47 roadside, 36
    race-day rows; `tools/film_survey.py merge` would also move unrelated rows elsewhere, which are not touched). The
    paint rows (data/road_paint_survey.csv) of that stretch are NOT re-placed: the dip-exit centre line still starts
    about 85 m late. Switch: an anchor's `source: candidate` drops it.
  - **Blue "wall" in the dip** was the 2025 film's air fence (`sf.air_fence`, 1.2 m pillow) drawn in front of the 2023
    film's printed boards on the same cells. `race_day.survey_barriers.merge_air_boards` draws one printed padded
    barrier (the boards' print and 1.0 m, 0.45 m deep) at the air fence's set-back; `survey_barriers.clip` drops the
    left run past the bridge bend (both films show ivy hedge there; the Arai boards are on the bend's outside, right).
  - **Island:** `clip` ends the right-hand boards at the pad beside the pillar (map 59,846), so they no longer wrap the
    nose. Pillar measured in full-resolution frames: about 1.5 m across, 1.3 m high (against the 0.9 m kerb blocks and the
    1.2 m Arai pad), its face 0.8 m behind the kerb; point moved 0.5 m towards the road, island radius 1.5 m.
  - **Grey box** ahead at 59,970-59,990 was the mapped block "Summerhill View" (2,413 m2, 94-114 m straight down the dip):
    three trees on the plot in front of it (landmark `Governor's Dip exit, trees across Glencrutchery Road`).
  - **Tunnel** now 59,880-60,008 (it ran on along Glencrutchery Road, open in the film) with `mouths: true`: its trees
    stand on the corners of the exit junction's mouths too (they keep 2 m off the side road).

## The worst places of the 0.19.2 capture review (13 Dec)

`docs/capture-review-0.19.2.md` worst captures 1-12, 18-19 (work packages 2-4, 6), checked in section builds and offline
renders before and after (`out/worst_places/`, not committed; renders at `--height 0.9`, frames by true station). Each fix
has its own switch; SEEN and ESTIMATED are in each entry's `why`, `measured` or `notes`.

| Place | Fault (SEEN in the films) | Fix | Switch |
| --- | --- | --- | --- |
| Creg-ny-Baa to Brandish, 55.44-57.34 km | woodland and a canopy over the road where both films show open fields behind low banks | no canopy-raster tree within 150 m, except the hawthorn windows the films show (55,770-55,990; 56,330-56,460 L); the survey's tree rows still plant the hedgerow trees | `scenery.open_runs` (`enabled` per run) |
| lap-wide, worst at Creg to Brandish and 13-17 km | giant grass-blade cards | long-grass clumps (`grass` look: hedge foot, bank face and top, cut slopes) at most 0.4 m, width scaled with them | `scenery.grass_card_max_m` (null = as 0.19.2) |
| Bedstead to the Nook, 59.25-59.48 km R | hedge shell; the long red-brick building missing | the right edge a clipped hedge at mid height behind a 2 m verge; the 684 m2 map building styled brick, two storeys, dark mono roof | `scenery.survey_edge_fixes`; `data/building_fronts.csv` b190d153 |
| Quarterbridge cafe, 1.89-1.94 km L | the cafe behind a 2 m bank, a bush and trees; the film shows it across an open forecourt | the bank row replaced by `pavement_only`; a paved forecourt kept clear of trees and dressing | `survey_edge_fixes`; landmark `Quarterbridge, cafe forecourt kept open` |
| Ginger Hall, 32.49 km R | the hotel hidden from the approach; air fence bright pixel-noise blue | the stone wing one storey with a flat roof; `air_fence_blue` deeper, a quarter of the grain relief, less specular | landmark style `storeys`; `config/materials.yaml` (old values in the comment) |
| Kate's Cottage, 54.61 km | grey render where the films show brilliant white | its own look `render_brilliant` in its own material `bld_render_bright` (252 against 236), so the lap-wide white-render work does not move it | landmark style `wall` (render_white = as 0.19.2) |
| Governor's Dip entry, 59.87-59.90 km R | 0.25.0's grass bank alone (film check 59,890 R wrong): the dry-stone wall on its top was lost | the fix's `wall_behind`: a 1.3 m stone wall along the bank's top, blue boards on it to 59,885 (2023 onboard 1243.2 s) | `scenery.survey_edge_wall_behind` |
| The Nook, 59.50 km L | the white-wrapped blocks drawn as one low `bale_white` wall, read as a white stone wall | the row's things one by one: a white block with grey diagonal wrap, two black-wrapped bales, a pale block with a black chevron pointing right (2023 onboard 1229.0 s; materials `block_white_wrap`, `block_chevron`) | `config/dressing.yaml` `race_day.survey_barriers.wrapped_blocks` |
| Below Kate's, 54.68 km R | a hedge bank where the film shows open grass falling to the fields | open grass to 54,688 (2023 onboard 1128.2-1128.56 s) | `survey_edge_fixes` entry |
| Grandstand run-in, 60.55 km R | a 1,107 m2 blank white two-storey box, flat roof, no windows | the mapped outline removed; a two-storey house 21 m back behind the hedges, navy, slate gabled roof, windows (2023 onboard 1264.5 s) | `data/building_fronts.csv` rows 60,500 remove and 60,546 add, column `enabled` |
| Grandstand paddock, 60.56-60.59 km L | two long low white sheds | a row of peaked white marquees, one every 5.5 m along each outline, white canvas roofs (2023 onboard 1264.5 s) | `scenery.marquees` |

Measured in the renders: Creg to Brandish canopy trees 2,889 -> 701 in the 54.2-57.3 km section build, hedgerow emergents
41 -> 10 and the edge notes' trees 79 -> 21 (the open runs also stop those two); the fields and the sea now show as in the
films. Kate's Cottage reads only about 3 % brighter offline (shaded wall 107, 126, 125 -> 110, 131, 132): the faces the
rider sees are in shade under the renderer's sun (200 degrees), while the films catch them sunlit, so the rest of the grey
is lighting; check it in the game. The cafe stands about 30 m earlier than the 2023 film puts it (map footprint against
the film's alignment), so the race-day air fence (rows from 1,921 m) starts past it, where the film runs it along its front.

Not done here: the cafe's stepped tiers, stair and signage (its name was not readable in the frames; the Motul flags and
fence print are partner art and stay private); the Ginger Hall fence print (partner art); the Hillberry picket
silhouettes (57.9 km, far hedges) and the Signpost and Nook hedge shells (58.9-59.8 km), which are WP1's re-class.

## Air-fence base look and the Quarterbridge cafe (13-14 Dec, capture review 0.19.2 WP6 + WP8)

Section builds and offline renders before and after at Quarterbridge, Braddan Bridge, Ginger Hall, Ramsey Hairpin,
Signpost and Governor's (`out/airfence_qb/`, not committed: sheets `sheet_*.jpg` with the 2023 frame at the true
station, the 30 measured film frames in `film/`, logs).

**Air fences and plain boards, lap-wide** (switch `config/materials.yaml` `barrier_look`; `enabled: false` = 0.20.0).
Measured in the 2023 onboard (fence pixels by colour class, value over the sunlit road's 75th percentile in the same
frame) and in Chris's 0.19.2 captures (same measure); the numbers are in the config comment. SEEN: plain blue sheets
read a mid royal blue, saturation about 0.6, about 0.9 of the road; reds a little orange (hue 3-10), saturation
0.45-0.64; white panels light grey, never paper white; the films' fences are smooth, with a dull sheen. SEEN in the
game (0.19.2): the blue 1.2-1.8 of the road, saturation 0.85-0.92, in 1-3 cm blocks of white specular flecks (the vinyl
normal map under specular 0.35 at power 24, magnified at 1-2 m). Fix: base colours set so the aged map's body lands on
the film after the game's lift (blue 36, 52, 120; red 176, 62, 46; white 192, 195, 196; boards red, blue, black to
match), specular 0.10-0.12 at power 10-12, reflection 0.02, and the ageing crease normal and specular maps at twice the
0.20.0 size (4096 x 512 over 16 m) with about half the relief (0.18). Offline renders: Governor's dip blue saturation
0.82 -> 0.68 and value 0.86 -> 0.70 of the road; Quarterbridge red hue 1-2 -> 7-11, grain (high-pass luminance)
0.11-0.12 -> 0.08-0.11. ESTIMATED: the game's lift, from four blue and two red captures (the offline renderer draws
vertical faces about 1.5 times darker than the game, so judge the value in the game). Cost: about +25 MB of video
memory (six n_ and s_ maps at four times the texels); no geometry. Printed boards (`ad_*`, `af_ad_*`: Braddan,
the Hairpin, Governor's apex, Signpost) are untouched. Check in the game: Ginger Hall, Bungalow, Ballagarey,
Quarterbridge.

**Quarterbridge cafe.** The map footprint (604c37ae, 1,899-1,919 m, 8 m from the centre line; its forecourt wall
1,898-1,917 m, the grass terraces 1,929-1,948 m) is right: the 2023 onboard sees the same order, the bank ending, the
cafe's rounded west end with the van and railing at 52.4-52.6 s, its east end and stair at 53.6-53.7 s, then the
terraces; the offline render at 1,899 m matches the 52.5 s frame. The film's curve had no checked anchor between
Devonshire Road (47.3 s) and the Peel Road mouth (55.2 s) and put the bike 18 m too far on at the cafe. New checked
anchor `video_2023, 52.55 s = 1,899 m` (`data/film_anchors.csv`); the 41 roadside and 32 race-day station values
between 47.3 and 55.2 s re-placed as `merge` would (up to 18 m earlier; only those rows: elsewhere the files are not at
merge's fixed point, `merge --dry-run` moves the same rows it did before). The MOTUL air fence now starts at 1,904 m
along the cafe's front, as in the film. Road paint is held where it was by three rows in `data/paint_survey_holds.csv`
(the paint in 1,773-1,948 m would move up to 18 m earlier if they are released, after a paint check).
Still unlike the film: the yellow crowd barrier and people on the forecourt at 1,880-1,905 m (the `Quarterbridge`
viewing spot's `spot_when_film_empty` share, where the 2023 film shows nobody), and the cafe's walls read grey in the
renders' shade.

## Moor plants, moor water, far slabs and fields (capture review 0.19.2 WP5 + WP7, 13-14 Dec)

`docs/capture-review-0.19.2.md` work packages 5 (the Mountain moor: plant height, colour, the blue water bands) and 7
(far slabs, flat fields), checked against the 2023 and 2025 onboards at true stations (`tools/film_survey.py frame`) in
four section builds, before and after, with offline renders (legacy look, `--triple --height 0.9`) and film sheets in
`out/moor_fields/` (not committed). Every change has its own switch; SEEN and ESTIMATED are in each config comment.

| Fault (captures) | SEEN in the films | Fix | Switch |
| --- | --- | --- | --- |
| Dark domes and lime cones on the moor, 1.5-2.5 m (MOORDOME, GORSE: c026_015, c028_024/025, c024_009-017) | 46.9-54.6 km: low moor grass and heather to the verge, no bush on the high moor; gorse in low patches only on the lower slopes (41.3-42.1 km) | They were moor-atlas **gorse**: the mapped-scrub shrubs drawn as moor plants (3,994 in 46-55 km) and the open moor's 1-6 % gorse. Above `gorse_below_m` (300 m) no gorse: mapped scrub becomes heather (40 %, `scrub_heather`) or tussock, bank gorse heather; below, 2 % gorse at 0.55 x the height; heather 0.7 x the spread; nothing over 0.45 m within 4 m of the road edge | `scenery.moor_cover.v2.film_fit` |
| Moor too yellow, lime tussocks and fringe (MOORCOL) | tawny straw over olive, green only at the heart and on the verge | `veg_moor` palette `film`: olive-straw tips (was lime 118, 132, 70), more of last year's dead blades in each tussock, the fringe's green strip straw-green | `config/materials.yaml` `moor_art.palette` (`v2` = as 0.19.2) |
| Blue water band down the slope at 42.0-42.2 km (WATER: c024_012-014) | no open water on the moor; the burns run in rushy gullies | mapped streams, drains and ditches on ground above 230 m drawn as a line of rush and tussock clumps every 2.5 m, not a 1.8 m sky-reflecting ribbon (1.9 km in 46-55 km, 2.0 km in 41.7-43.2 km) | `scenery.moor_streams` |
| Flat pale-green slabs (FARFLAT, worst 16 c005_025 Ballahutchin, c025_001 42,733) | a field's far edge of single crowns over dark shade; the plantation at 42.7 km dark | FarWoods/FarHedges flanks within 300 m of the course (eased from 80 m): foot 2.6 x further out (a crown's slope, not a wall), shade 0.45 of the canopy colour (was 0.82), crown strip 1.8 x taller | `horizon.near_flanks` |
| Lowland fields drawn as moor (FIELDS: 16.2-17.7 km; found in the section build: 6,786 of 7,000 ground faces within 150 m of 16,801 m were `scrub`, the moor mosaic) | green enclosed fields over the hedges | the satellite land cover's "shrub" beat the map's meadows (the union per material kept field ahead of scrub in the order): the map's enclosed farmland (meadow, farmland... not "grassland") is taken out of the cover's scrub, so the field and its parcel tint show (104 ha in 16.35-17.3 km). The meadows drive as `grass`, no longer `rough_grass` | `scenery.farmland_over_cover` |
| Fields one smooth saturated green (FIELDS, SAT: 16.2-17.7 km, Sulby) | June fields side by side in different greens: grazed, silage cut pale, hay standing tawny | each mapped field parcel's vertex colour from its own Sentinel-2 colour (0.8 of the way from the median parcel) x a June state per parcel (grazed 50 %, silage 30 %, hay 20 %) x green down 12 % (`pipeline/fieldtint.py`) | `config/materials.yaml` `field_parcels` |

Cost (section builds, Full detail, worst 180-degree view, before -> after): 46-55 km 346,931 / 256 -> 345,793 / 253;
41.7-43.2 km 216,223 / 184 -> 213,781 / 181; 16.35-17.3 km 260,372 / 188 -> 260,348 / 197 (the meadows are their own
ground objects); 4.0-5.0 km unchanged (392,350 / 277; 86 ha of meadow out of the cover's scrub).
Textures unchanged in size (same atlas). The moor-stream rushes add objects away from the road (46-55 km: 1,986 -> 2,055
scenery objects in all, about +0.5 k lap-wide GMTs: watch the load time); none in the worst views.

Not done or not proven:
- **The pale-blue bands in the valley at 50.9-53.0 km** (c027_030, c028_001-007, c028_019/021): not in the offline
  renders of 0.19.2, 0.20.0 or this build. They lie where the elevation model is flat at 144.5 m over West Baldwin
  Reservoir (3.5 km south-west of 51,182, 56 degrees right of the road), which the far land draws dark grey (56, 62, 60).
  Neither film shows the water from the road there. Check in the game whether it still shows; if it does, the far land's
  water polygons want the colour of the land round them.
- Field boundaries in the near terrain: the parcel tint changes colour field by field, but the edges are only as sharp as
  the terrain's vertices (tens of metres); the hedge lines stay the far hedges' job (WP1).
- The Ballahutchin slab (4.57 km) is only partly fixed: the shell now ends in a ragged crown line and is darker, but
  its face is still a flat wall of shade at eye height (sheet 04567); the field before it renders green where the 2023 film
  has standing hay (the parcel's state is chosen by hash).
- Seen edge-on, a few tussock cards still read as small dark flat shapes at 53.3 km (sheet 53309); the plant cards
  are WP5's next step if the game shows the same.
- The far shells still have no normals of their own (docs/far-view.md item 4).
- The Bray Hill sea sight line (WP7 fix 3) was fixed in 0.19.3 (`horizon.fill_terrain_gap`).

## The Mountain against the 2023 and 2025 films: walls, verges, moor colour (14 Dec)

Review-v0.20.0 6.2-6.3 and plan items 6-7. Frames by true station (`tools/film_survey.py frame --grab`), both films,
sheets in `out/mountain_spect/film/` (not committed); renders before and after in `out/mountain_spect/` beside them.
Crowds: docs/crowds.md "The Mountain's spectators from the films".

**Retaining walls** (`scenery.retaining_walls`, `_survey_edges` and `_cut_slope(base=)`). A survey stone wall whose
note says "retaining" (not a gabion) on the Mountain is drawn 0.75 m high with a moor cut slope (1.2 m) rising from its
top at its back face, instead of the note's free-standing 1 m wall with level ground behind. Surveyed: the Verandah
47,495-48,205 R is the one clear case (2023 989-1003 s, 2025 815-822 s: the bank rises off the wall top; 604 m drawn
in the section build; the wire fence the note puts on the bank is drawn on it, as a mapped fence there would be buried). Free-standing with level ground behind: 40,640 L, 41,100 L; walls on the crest of a bank, not
retaining: 52,690 L, 53,100 L, 54,130 L; gabions at 44.1, 44.6 and 45.5 km left as they are. SEEN: kind and place.
ESTIMATED: the heights. `cells` takes more by hand. `enabled: false` = 0.21.0.

**Gravel verge strips** (`scenery.verge_strips`, `build_track.ground_mats`, `Scenery.verge_strip_w`). Four strips where
the 2023 survey notes name gravel or stone chips at the edge (the Bungalow approach 48,830-49,560 R, also the 2025
film's rubble; 47,060-47,166 L; 51,540-51,700 L; Keppel Gate 54,244-54,357 L): the corridor's verge faces within 2 m of
the edge take `verge_stone` (pale grey stone chips on the gravel photo grain, config/materials.yaml), which drives as
grass, as the verge did (config/surfaces.yaml); the moor fringe and its tussocks keep off it. ESTIMATED: the width (the
corridor's 2 m column; the films read 1-1.5 m), the ends, the colour. Not done: the 2025 film's concrete gutters at the
Verandah wall and 48.5 km R (need a narrower column). New materials need a preview colour in `scenery.COLOURS` or they
are left out of the `.mtl` (found here).

**Moor colour** (`texture_budget.items.moor_olive` in config/materials.yaml). Vegetation pixels (the rider's column
left out) at 46.9, 49.5, 52.2 and 53.3 km: 2023 film hue 46-57 deg, saturation 0.27-0.34, G/R 0.94-0.99, B/G 0.69-0.77;
0.21.0 renders saturation 0.35-0.44, G/R 0.99-1.01, B/G 0.58-0.66 (greener-yellow, more saturated). The moor ground
colour (scrub and its three twins) [133, 125, 94] -> [118, 105, 98] (second pass; the first, [128, 116, 100], still read yellow-tan). `on: false` = 0.21.0. ESTIMATED: the step (the
offline grade is not linear; check in the game) and the level. After (same stations): hue 51-53 deg, saturation
0.28-0.35, G/R 0.96-0.99, B/G 0.68-0.74, inside the film's range on all four. Still brighter than the film (value 0.61-0.71
against 0.48-0.52; the film's exposure, ESTIMATED), and the drifts read a little orange in the renders.

Second pass, the moor ground in fixed screen regions (left and right of the road, above the verge; the 2023 film's
frame and the offline render's frame differ, so the regions are matched by what they hold), mean of the eight regions at
46.9, 49.5, 52.2 and 53.3 km: film hue 51 deg, saturation 0.23, value 0.52; 0.21.0 render hue 58, saturation 0.40, value
0.67; now hue 48, saturation 0.26, value 0.64. Hue and saturation within a few degrees and about 14 %; the offline render
stays about 24 % brighter than the film. Chris's game captures (0.19.2, 13 Dec, `out/capture/drive_20261213_2007_*`,
c026_015, c027_013, c028_013, c028_024) read the other way: hue 63-87, saturation 0.29-0.47, value 0.30-0.47, greener
and darker than the film. So the value is left alone (the two graders disagree by more than the gap) and the step moved
only hue and saturation. ESTIMATED: check in the game at those four places against the film.

Cost (section build 38.9-55.7 km, `tools/view_budget.py`): worst 180-degree view 420 -> 419 objects, 874,981 -> 871,765
triangles; the build 3,298,544 -> 3,236,001 triangles (fewer people), +23 objects (verge pieces split by material);
textures +1.4 MB (verge_stone).

## Far slabs at wooded corners (14 Dec, the 0.23.0 corner renders)

The 0.23.0 corner renders (`out/renders_0.23.0_corners/`: Governor's Bridge 59,830, Braddan Bridge 2,630, Glen Helen
13,800) showed the far woodland and hedge shells (`FarHedges_*` about 130 m out, `FarWoods_*` 180-200 m) as large dark,
flat, angular slabs, over bare ground. Cause: the lap's `scenery.max_trees` cut stops the single trees at 79 m from the
edge (build_info `trees_kept_within_m`), the cheap crown cards (`TreesFar`, `config/dressing.yaml` woodland) only began
at `woods_reach_m` (120 m from the centre line), and the shells' road-facing flanks were solid faces at 0.45 of the
canopy colour. SEEN (2023 onboard, frames by true station, not committed): Governor's 1244-1253 s deciduous woodland and
an ivy bank; Glen Helen 283.8 s (13,800 m) woodland, deciduous and conifer, rising behind the car park on the right;
Braddan 74.5-76.4 s trees on both sides. The survey's `trees` rows at all three (canopy over the road, trees close,
wooded banks) are quoted in the config. ESTIMATED: how deep the woodland runs, the spacing, the shade.

Three switches, `scenery.far_tree_cards` and `horizon.near_flanks` in `config/course.yaml`:

| Switch | What | false / 0 |
| --- | --- | --- |
| `far_tree_cards.from_trees` | lap-wide, the crown cards start where the single trees really stop (`trees_kept_within_m` + `edge_to_centre_m`), filling the bare band 80-120 m out | cards from 120 m, as 0.23.0 |
| `far_tree_cards.zones` (+ `clear_shells`) | where the films show woodland near the road (Braddan 2,300-2,970, Glen Helen 13,330-14,120, Governor's 59,500-60,250, both sides): cards every `zone_spacing_m` (10 m) wherever the canopy data has crowns of `zone_min_m` (5 m, the far woods' own threshold) out to `reach_m` (230 m), and no tree-tall FarWoods / FarHedges cell nearer than that (low field hedges stay) | no zones |
| `near_flanks.cutout_within_m` | a shell flank nearer the course than this (300 m) is one leaning card of the crown strip (cut-out: crowns over a dark base, a broken skyline) at `cutout_shade` 0.8, instead of a solid face in shade with a crown strip on top: same or fewer triangles | 0: the solid flank, as 0.23.0 |

Section builds and `scenery.section_trees_reach_m`: a short section never reaches `max_trees`, so its single trees ran to
120 m and its shells started further out than the lap's; `section_trees_reach_m: 79.1` (the lap's value) in a scratch
section config cuts them where the lap does, so a section preview shows the lap's far band. Leave it unset in
`config/course.yaml` (the lap's own cut applies).

Checked in three section builds (Governor's 59.20-60.45 km, Braddan 2.00-3.25, Glen Helen 13.20-14.40; with
`section_trees_reach_m: 79.1`), before (all three switches off) and after, offline renders at 0.9 m (`out/far_slabs/`,
not committed) beside the 2023 frames at the true stations:

- **Glen Helen 13,800:** the hillside right of the road was one dark shell face with a conifer strip on its top edge;
  now a wood of crowns rising up the slope, as the film shows (283.8 s, woodland behind the car park).
- **Governor's 59,830:** the dark angled slabs left of the hairpin and behind the give-way sign are gone; crowns stand
  there. Ahead-left (beyond 150 m) fewer crowns stand than the shells suggested: the canopy data has few trees of 5 m
  and more there. The sea in both section renders is the section build's short terrain, not the lap.
- **Braddan 2,630:** the conifer-strip shells above the trees left of the bridge are crowns now; little else changes
  (the single trees already fill most of the view). 2,560: no visible change.

Cost. Section builds, worst 180-degree view (`tools/view_budget.py --step 25`): Governor's 710,515 / 420 ->
710,215 / 419; Braddan 641,621 -> 644,203 (objects unchanged); Glen Helen 530,704 -> 532,776 (unchanged). Lap (this
branch, `build_track.py lap` + `horizon.py lap`): crown cards 5,105 -> 13,133 (2,121 of them in the zones), about
+96,000 triangles lap-wide; the far shells 738,230 -> 607,642 triangles (-130,588; the cut-out flank replaces the solid
flank and its crown strip), objects unchanged (871). Worst view, 2,000 m (`view_budget.py lap`): the horizon change
-17,140 triangles and -1 object, the extra cards +19,604 triangles (counted by face in the same view), so net about
+2,500 triangles: the 0.23.0 lap's 1,240,109 / 878 becomes about 1.243 M / 878, inside 1.5 M / 1,200. Textures: none
added (`veg_crowns`, `far_treeline` as before).

Not done / to check in the game: the cut-out flanks are alpha-tested like the crown strips, so they cost overdraw, not
triangles (watch fps at Glen Helen and Governor's); the zones are by hand, three corners; other wooded corners keep the
lap-wide fill only.

## Handley's stepped path, ivy walls, far shells behind the crown cards, round bales (15 Dec, review-v0.33.0)

Four fixes from review-v0.33.0, each behind its own switch (all ON; off = as 0.33.0). Frames by true station, not
committed.

**Handley's stepped path** (`scenery.wall_steps` places, `scenery.handleys_steps`; `pipeline/scenery.py _wall_steps`).
SEEN 2023 onboard: 398.7 s the lawn and a black-and-white post in front of the white house (19,071-19,089 R, open);
398.85-399.15 s a low mortared slate garden wall, about 1.2-1.5 m, garden and bench on top (19,089-19,102); 399.3-399.45 s
the tall wall, about 3 m; 399.6 s a stepped footpath rising at road level between a low outer parapet with a black
handrail and the tall back wall, people at the top; 399.8-400.2 s the tall wall again, grass on top, no rail. 2025
331-333 s agrees. The 0.33.0 rows put the rail on top of a 3.2 m wall with backfill and drew a wall over the lawn at
19,090. Now: the survey row is split (19,071-19,089 lawn, 19,089-19,102 low wall), `data/edge_heights_film.csv` has
1.4 m at 19,090-19,100 and 3.2 m without a rail from 19,100 (old rows kept, switch `!handleys_steps`), and the place
19,114-19,127 R draws an outer wall whose top rakes with the path (parapet 0.15 m), 15 treads of about 0.19 m, the
tall back wall, a return at the foot, the garden fill and the rail rising with the steps then running level 3 m.
ESTIMATED: the step count and rise, the widths, the rail height. A film-height row (and `tools/film_check.py`) now takes
`!switch` to mean "only when the switch is off". `tools/material_classes.py`: `pavement` in Walls (the treads) is not
an edge.

**Ivy-covered walls** (`scenery.ivy_walls`; `_ivy_wall_skin`). SEEN 2023 194.0 s: the Greeba Castle wall
(9,348-9,422 R) entirely under dark ivy from the pavement to the top. The build drew bare stone with flat grass and fern
cards stuck on its face (`NearTufts` face cards). A wall row in `ivy_walls.rows` keeps its stone core and gets the ivy
face (the hedge leaf material, clipped, dense) `proud_m` in front, to `top_share` of its height (1.05: over the coping).
**`scenery.near_tufts.walls_v2`**: no near tufts on a wall under ivy, no plant cards on any wall face (`face_mats: false`:
face cards become hanging ivy) and flat cards tilted less (`vn_up` 0.25). Greeba: ivy_flat cards 82 -> 4. Cost (section
9.00-9.75): Hedges +496 triangles, NearTufts -100. Only Greeba is listed; add other rows when a frame shows the ivy.
Lap-wide pass (15 Dec): every wall row of the survey (and of `roadside_reference.csv`, `edge_heights_film.csv`) whose note
names ivy, read against the 2023 frames at the row's own times (Harrison's where the row is his). Two more walls are
under ivy to their top and drawn as `stone_wall`: **4,121-4,141 L** (Union Mills, the rubble wall past the barrier blocks
before the bridge; SEEN 2023 109.1-109.4 s, Harrison 92.2 s) and **39,115-39,146 R** (Ramsey Hairpin approach; SEEN
2023 804.4-805.0 s, Harrison 657.6-659.4 s). Eighteen others show stone (ivy only on top, at the foot, in patches, an
ivy bank in front of the wall, or a hedge where the build draws one); they keep the walls_v2 hanging ivy over the top
and stay bare: the list with frame times is in `config/course.yaml` beside the rows. Ivy hedge banks ("ivy covered
stone wall/bank", 2,381 R, 2,548 R, 9,212 R) are hedge banks in the build and get `scenery.ivy_face`, not this skin.
At Union Mills the map's bridge (63 m, 4,104-4,172) drew its left parapet in front of the barrier blocks and of the ivy wall, hiding it; `scenery.union_mills_bridge_runs` (config/landmarks.yaml bridge style, `runs: {L: [4141, 4165]}`) draws the left parapet only where the 2023 film shows it (109.7 s). Cost: about 6-7 triangles a metre of ivy face (Greeba's rate; about +280 lap triangles for the two rows, ESTIMATED), minus 37 m of parapet.

**Far shells behind the crown cards** (`horizon.shells_beyond_cards`; `pipeline/horizon.py`). The "sawtooth" walls of
flame-shaped spikes 20-60 m behind the near field (St Ninian's, Greeba left, behind the Hairpin bungalows) were the
near-flank cut-out cards of `FarWoods` (from 64 m in the lap, where `max_trees` stops the single trees at 79 m) and of
tree-tall `FarHedges` cells, standing in front of and among the `TreesFar` crown cards (which run to
`config/dressing.yaml` `woodland.far_reach_m`, 150 m). Now no FarWoods cell and no tree-tall hedge or copse cell nearer
than `far_reach_m` + `margin_m`: the crowns fill that band. Lap (horizon.py with the 0.33.0 lap's centre line):
far-wood cells 11,637 -> 9,231, far hedges 18,588 -> 17,785, copse 6,914 -> 6,135; horizon 575,512 -> 552,216
triangles (-23,296); objects unchanged (83 FarWoods, 237 FarHedges). Low field hedges stay.
**Woods at every detail level** (`shells_beyond_cards.cards_every_level`, 15 Dec): `TreesFar` drew only at Track Detail
High and above (`performance.detail`), the shells at every level, so at Medium and Low the woods within 150 m (and in
the `far_tree_cards` zones, 230 m) were bare. Now rf2_files writes `TreesFar` with `VisGroups=(32)` (every level; its
2,600 m reach unchanged) while the shells are cut. The other way, near shells drawn "below High only", cannot be
written: the stock VisGroups values (32/36/34/33) only add kinds as the setting rises. Cost: Medium and Low gain only
what High already draws, so neither can cost more than High.

**Round bales** (`config/dressing.yaml` `race_day.round_bale_form`; `street_furniture.round_bale`). SEEN 2023 904.6 s
(Guthrie's): a glossy black wrapped round bale; the survey's bale notes are almost all black. The bales were 8-sided grey
prisms; now 16 sides, smooth normals, a rounded shoulder (`edge_m`), the glossy wrap material, white only where the
survey note says white, and a bale in `upright` (Guthrie's 43,030-43,045 R, the frame's bale stands on end) standing on
its end. 28 -> 124 triangles a bale (about 30 on the lap: +2,900). The flat end of the glossy wrap catches the bright
sky at a grazing angle in the offline render (a pale top); the film's bale has a bright sheen there too.

## 2022 road-car film roadside (15 Dec 2026)

The 2022 road-car film (`video_car2022`, findings in `docs/film-2022-car-findings-*.md`) turned into fixed roadside
objects. Every item stands behind a scenery switch in `config/course.yaml` (all on; false = as staging-0.35), is
marked SEEN / ESTIMATED in its notes and cites film times. Where the 2023 onboard (newer, the primary film) disagrees,
the 2023 film wins and the item is left out (listed below).

| switch | what | where it lives |
|---|---|---|
| `car2022_edges` | white wall 9,983-10,045 L (1.2 m); Laurel Bank low mossy river walls under ivy 13,574-13,736 R and 13,930-14,021 R; rock cutting under ferns 15,240-15,340 L; Cronk Urleigh tall white rendered wall 21,655-21,758 L (1.6 m); white bridge parapet 21,905-21,950 R and the Douglas Road bridge (21,943) drawn white; Kirk Michael school wall with a 1.4 m grey steel railing 22,819-22,894 R | `scenery.survey_edge_fixes`, `scenery.ivy_walls`, `config/landmarks.yaml` bridge style |
| `barrier_backing_from_film` | where a race-day barrier row is all a film saw, the permanent edge behind it comes from the 2022 film's edge rows at that place (low confidence) before the notes / neighbour guess. Active once the 2022 survey rows are merged into `data/roadside_survey.csv` (stat `survey_edge_behind_barrier.from_film`) | `pipeline/scenery.py` `_behind_barriers`, `BACKING_FILM` |
| `barrier_backing_floor` (0.35.1) | an edge put behind a race barrier (2022 backing rows, the barrier's notes, a neighbour, and a 2022 row that wins a cell where a race film saw a barrier) stands no nearer the road than the barrier's set-back + `floor_m` (0.5); the neighbour search skips 2022 rows below med or noted fog. Set-backs may now be a metre figure (`setback_m`, `setback_class`). Stats `survey_edge_behind_barrier.floored`, `barrier_backing_floor_cells` | `pipeline/scenery.py` `_behind_barriers`, `_survey_edges` |
| `survey_slivers_join` (0.35.1) | a survey edge piece under 4 m split off only by flags (stone base, face, note height) from the same edge and set-back beside it is drawn with that piece, not dropped (holes beside mouths at 7,580 R, 8,430 R, 36,890 R, 58,260 L). Stat `survey_slivers_joined_m` | `pipeline/scenery.py` `_survey_edges` |
| `survey_fence_behind_verge` (0.35.1) | an open verge row at set-back 2 whose notes put a fence behind it draws the fence at 3-5 (Nook 59,531-59,581 L) | `pipeline/scenery.py` `_survey_edges` |
| `markings.bus_bay_v2` (0.35.1, `config/track.yaml`) | bus stop bays: broken lane-side line, BUS STOP lettered along the bay read from the footway (Crosby, Union Mills; both films) | `pipeline/markings.py` |
| `car2022_buildings` | Crosby Methodist chapel (7,053 R footprint, chapel model) and the castellated house (7,175 R, castellated model with three floors of square sashes: new `window_sills_m`, `window_head: 0`); kiosk 40,025 L; green steel huts 42,975 R and 44,635 R (low); marshals' timber shelter 44,160 R | `config/landmarks.yaml` |
| `car2022_furniture` | phone boxes 963 L, 4,210 R, 15,475 R, 38,745 R; post boxes 390 L, 530 R, 22,628 R, 23,368 L; bus shelters 7,545 L, 17,425 R, 23,180 L, 26,245 L, 26,850 R (timber); masonry shelters 6,555 R (cream), 25,700 R (cream), 58,470 R (stone, dark roof); crossing signals 23,250 L/R; Belisha beacons 22,980 L/R; 40 terminals 24,990 L/R and 30 terminals 58,718 L/R on yellow boards; the direction sign 22,755 L (Ramsey & North A3 ahead, Peel A4 left, read from the film) | `data/roadside_reference.csv` (new `switch` column), `data/signs_manual.csv`, `data/direction_sign_audit.csv` (new `switch` column) |
| `car2022_mile_plates` | 13 orange TT mile plates at the station and side the film shows (3, 4, 5, 7, 9, 11, 13, 14, 17, 18, 19, 21, 25); the other miles keep the rule | `config/signs.yaml` `mile_boards_film` |
| `car2022_landmark_moves` | Lezayre War Memorial 35,560 R to 35,650 R; Bedstead footbridge at_m 59,127 to 59,150 (map and 2022 film against the 2023 film's alignment) | `config/landmarks.yaml` |

Generator changes: `survey_edge_fixes` entries take `notes` (plant traits for banks and cuttings) and a railing height
in `rail` (`+H1.8`); `_log_items` honours a row's `switch` and dresses the new shelters from their notes;
`signs.audit_rules` honours a row's `switch`; `signs.manual` has kind `belisha`; the landmarks `footbridges:` list honours
`switch`; `video_reference.check_reference` accepts the trailing `switch` column (and the `masonry_shelter`,
`traffic_signals` features).

Left out (the 2023 film or the build already agrees, or the 2022 film alone is too weak):
- Braddan approach 2,070-2,280 R stone wall and 29,690-30,000 L grass verge: the 2023 rows already draw them.
- 59,360-59,430 R one brown-brick building for four houses: the 2023 and 2025 films put the big brick building from
  about 59,400-59,420, where the build already has the 684 m2 brick block (59,450 R); the houses stand back 19-25 m.
- W04 culvert wall longer (43,030-43,090 L): the 2023 frame is inconclusive; not changed.
- VMS board at Cronk-ny-Mona: not in the 2023 film (temporary). 27,995 speed gateway: none in the 2023 film.
- Corner boards: Cronk-y-Voddy, Alpine and Quarry Bends stay where the 2023/2025 audit saw them; Ballacrye
  (2022 film: 28,365 L) stays removed, the 2023 audit found no board there. Check against the next film.
- Creg lamps, sentry box and boards, the Mitre hanging sign: already modelled.
- Stone milestones stay at the published mileage (the orange plates are signs, re-placed above).

Two dressing notes in `data/raceday_survey.csv` were relabelled (52,279 L is at Windy Corner, 54,302 R is the Keppel
Gate hut); positions unchanged.

Checked in five section builds (6.3-7.8, 13.4-15.6, 21.5-23.4, 39.9-44.8, 58.3-59.3 km), switches off against on, with
the 2022 and 2023 frames at each station (sheets in `out/car2022_roadside/`, not committed). Budgets per 180-degree
view, switches on: at most 356 objects and 696 k triangles. The Bedstead bridge at 59,150 m matches both films' frames at
59,100 m (the bridge still 40-60 m ahead); at 59,127 m it stood almost over the camera there.

## Cuttings T-013: Kate's Cottage and Laurel Bank (19 Dec 2026)

Two faces the build reviews found wrong beside the films (review-v0.40.0 plan 9, review-v0.39.0 plan 10). Section builds
only (53.2-54.2 km and 13.3-14.3 km); not yet seen in a lap build.

**Kate's Cottage cutting, 53,640-53,790 L.** SEEN 2023 onboard 1105.8-1107.4 s and 2022 car film 2919.5-2921.5 s: a
heather-and-grass slope rising to a dry-stone wall and fence, with grey rock breaking through in outcrops about
0.5-1.5 m high near the foot over part of the length; between them the heather and grass run down to the verge.
ESTIMATED from the frames (the rider, about 1.5 m on the bike, for scale): the cut face 3.0 m +-1.0 m before it eases back
toward the wall, slope about 45 degrees +-10. Cause: `_cut_slope` drew every station of a `rock_cutting` run with
its whole foot band in `rock`, to 0.36-0.60 of the height (a 9 m sine), so the render showed one sheer grey band about
1.5-2 m high under the heather with a straight top. The cut's height was not the fault: the survey's class gives 3.2 m
(capped), within the film's reading. **Change** (`scenery.cutting_outcrops`, `pipeline/cuttings.py`): rock over about
`share` 0.35 of the run, in outcrops about 5 m long, its top wandering between 0.12 and 0.42 of the height with a 2 m
jitter; the grown moor face down to the verge between them. Same rows, same triangles (-23 faces in the section, from
material splits), no alpha. The measurement is recorded in `data/edge_heights_film.csv` as a row with `enabled` false
(53,672-53,784 L, 3.0 m): it is the reading, not a change, since the slope already takes 3.2 m.

**Laurel Bank, 13,700-13,760 L.** SEEN 2022 car film 837.5-839.3 s and 2023 onboard 282.3-283.6 s: a steep face of moss,
ivy and ferns over rock under the trees, pale rock bare here and there, white-painted rocks at its foot. ESTIMATED:
4.0 m +-1.0 m (2023 283.1 s: the face goes past the top of the frame, more than twice the rider), about 65 degrees +-10.
Cause: the survey's `sod_bank high` drew 1.8 m, and its note's "stones" made a coursed stone lower face; the render read as
a hedge on a low wall. **Change**: one `data/edge_heights_film.csv` row (13,700-13,760 L, sod_bank, 4.0 m, setback 1 as the
2023 row that won the cells, look from its basis: mossy rock face `k`, under canopy), switch `scenery.laurel_bank_face`.
The tall-bank rule (width 1.25 x height) gives the steep lower and battered upper face; the foot stays at the same
offset (the bank's centre moves back by half the extra width). Section: -238 faces; leaf cover at 13,723 11.21 -> 11.00
(`tools/alpha_cost.py`; fewer tufts and shrubs on the taller face).

**Switches** (config/course.yaml scenery): `cutting_outcrops` (false = as 0.40.3), `laurel_bank_face` (false = as 0.40.3,
the row is skipped). Switch off rebuilt both sections byte for byte (scenery.obj, lod1.obj, objects.csv, placements.csv).
Checks: `tools/walls_on_pad.py` and `tools/pad_on_road.py` unchanged by the change (13,440-13,462 L verge on the tarmac is
there before and after). `pipeline/collision.py` on a section build finds no collision objects (it reads the exported
build), so the collision was not checked there: the bank's foot and the verge are unchanged by construction.

**Left over.** Kate's outcrops still read as flat-faced slabs with near-level tops at 10-30 m (the rock band is one row
across; a two-row rock face, lichen tint and heather hanging over its top would help). Laurel Bank lacks the pale rock
patches and the denser ferns of the 2023 film, and the face beyond 13,760 L is the survey's 1.8 m bank again (the film
shows the steep face to about 13,790). **To check on a lap:** both places from the driver's eye, the Laurel face at speed
(no hard step at its tapered ends, 13,700 and 13,760), and that nothing at Kate's moved toward the road.
Evidence (private): `work/cuttings_t013/sheet_kates_cottage.jpg`, `work/cuttings_t013/sheet_laurel_bank.jpg`.

## Banks round 2 (T-013, 20 Dec 2026): run-out ends, face shape, outcrop blocks, the bank under a shaped hedge, fence ends

Code `pipeline/banks_r2.py` (the rules, tested in `tests/test_t013_banks_r2.py`) and `pipeline/scenery.py`
(`_cut_slopes_merged`, `_cut_slope`, `_bank_lumps`, `_outcrop_blocks`, the bank section and the board UVs in `_wall`).
Config `scenery.banks_r2` in `config/course.yaml`, first built in lap 0.40.20: one switch per part; the block or a part
off draws it as lap 0.40.19, byte for byte (proven on two sections, below). Second pass the same night after the
coordinator's review of the first sheets (face lumps faceted near the eye; the Bungalow fence's ends).

| Part | Fault (where, how found) | Now | SEEN / ESTIMATED |
| --- | --- | --- | --- |
| `end_taper` | The Bungalow's left bank (lap 49,690-49,728 L) began with a dark sheer wedge. MEASURED on a section build: at the strip's first station the face ran from the buried foot (-0.42 m) to a toe and crest at +0.01 m against a verge at -0.14 m, 0.08 m deep: every row is lifted to the ground 1 m round it + 0.12 m (`over()`, so the verge cannot cut through the face) while the face's depth (height x 1.33) shrank to nothing with the 8 m run-out. The open end showed as a sliver. | The height runs out over `length_m` (15) to `floor` (0); the lift and the rows' ground-hugging excess fade with the same factor; over the last third every row comes down onto its own ground; both ends are closed. No fence on the run-out (`end_f` under 0.9): there the low bank ties into the hill a few metres out and the first pass drew a fence on that tie line, standing on the verge in front of the bank (and the one-fence pass dropped 12 m of the mapped fence behind for it). Now the mapped fence carries on there at ground level on its own line, as in 0.40.19. | SEEN 2023 onboard 1,027-1,030 s, 2022 car film 2,743-2,746 s: a low bank rising gently out of the verge, the fence far back up the slope. ESTIMATED: 15 m, 0.9. |
| `face_shape` | The Mountain's cut-bank faces read as smooth even slabs once T-114 gave them a grass photograph (sheets 44,800 L, 54,200 L). | The crest row wanders in height (+-`crest_z` 10 % of the bank's height) and plan (+-`crest_out` 12 % of the face's depth), over 3.5 m with a jitter per 2 m station. The face's own toe and brow rows swell in and out along the face's normal by about `swell_m` (0.12 m) over `swell_scale_m` (6 m) and half of it: no new vertex, no edge, smooth shared normals. First pass: solid six-sided lumps on face and top; within 3-10 m of the eye they read as faceted boulders (coordinator, sheet 54,200 L), so their rates are now 0 (`face_per_m2`, `top_per_m2`; the code stays: 8 sides, radius `r_m` 0.35-0.60 m, i.e. 0.7-1.2 m across, height under 2 r / `flat` 7, i.e. under 1 to 7; the first pass's "0.3-0.7 m across" in this doc was a slip for the radius, not a unit slip in the code). | SEEN 2023 onboard 937.7 s (44,800), 1,116.7 s (54,200); 2022 car film 2,516 s, 2,944 s: a broken top edge with long grass over it, tussocks and bilberry standing out of the face. ESTIMATED: every number. No plant cards: Chris took plant clumps off the Mountain on 18 Dec (T-076). |
| `outcrop_blocks` | Kate's 53,640-53,790 L: the rock outcrop read as one flat grey slab with a level top (lap 0.40.4). | Angular rock blocks (four sides, faceted) every 0.8-2.0 m along a rock cutting's outcrop band and over its cut ends, 0.6-1.3 m wide, 0.15-0.35 m out, set at 45-95 % of the band's height with their tops up to a quarter of the band higher, in `rock`, in a non-solid Spectators object. | SEEN 2023 onboard 1,105.8-1,107.4 s; 2022 car film 2,919.5-2,923.4 s: grey rock breaking through the heather in blocks. ESTIMATED: sizes, spacing. |
| `hedge_bank_clear` | Kerrowmoar 33,280-33,350 R: flat olive triangles of the sod bank showed through the shaped hedge's lower face. MEASURED at 33,300 R: the bank's ring 2 at 4.03 m out and 0.70 m up, the hedge's face at 4.04 m. Cause: `hedges_r4.lower_face` (pipeline/hedge_bushes.py) draws the face in by up to 0.30 m from a line that `foot_clear` keeps only just in front of the bank. | Under a hedge that gets the lower face, the bank's road-face rings 1-3 are set back 0.36 m (x 1, 0.8, 0.5; never behind the ridge); the hedge reads the bank's old section, so it stands where it did. | MEASURED as left. ESTIMATED: 0.36 m. |
| `fence_ends` | Every post-and-wire fence (`fence_wire`, a cut-out board whose posts are in the texture, one in the middle of each 2.5 m of u): with u in metres from the run's start, the end posts stood half a bay in from the ends, the wires running on past them into the air (coordinator, sheet 49,680 L: about 2 m past the first pair), and the far face, which reads u back from the other end, put its posts elsewhere unless the run was a whole number of bays: a doubled post in every bay, lap-wide (visible in 0.40.19 renders as posts in pairs). The first pass's 8 m pieces also doubled the end post at every join. | u stretched to a whole number of bays (`post_m` 2.5) and offset half a bay less half a post (`post_w_m` 0.12): a whole post at each end of every run, both faces' posts on the same spots (bays differ from 2.5 m by a few per cent at most). The first pass's 8 m pieces are gone, so no joins. A run the one-fence pass splits still gets a post at each piece's end. No new triangle. | MEASURED on the section build (u at each end). ESTIMATED: post_m from the texture (`textures.py` `wire_fence`). |

**Cost (section builds; offline worst 180-degree view from `draw_budget.csv`; second pass).**

| Section (map km) | Worst view triangles off -> on | Objects (view) | Lumps / blocks | Alpha |
| --- | --- | --- | --- | --- |
| 49.35-49.95 (Bungalow) | 93,311 -> 93,303 | 113 -> 113 | none | none added |
| 44.55-45.05 (44,800 L) | 58,408 -> 58,416 (+8) | 52 -> 53 | 7 blocks, 84 tris (the rock at 45.0 km) | none added (44,806: 0.093 both, first pass) |
| 53.50-54.35 (Kate's, Keppel) | 143,955 -> 144,187 (+232) | 91 -> 92 | 19 blocks, 228 tris | none added (53,726: 0.086; 54,205: 0.067, first pass) |
| 33.15-33.65 (Kerrowmoar) | unchanged | unchanged | 69 m of bank set back | none added |

The first pass's lumps cost +9.0 % and +7.4 % at 44,800 and Kate's; with them gone the parts are nearly free. The swell
moves existing vertices only. One object more per chunk that holds a rock cutting (the blocks). No alpha: the blocks
are `rock`, opaque; `fence_ends` changes UVs only. Collision: the blocks are non-solid; the bank faces themselves move
where the parts move them (run-out ends, crest, swell, the set-back rings under a hedge). `track.obj` (RaceSurface and
all) is byte-identical on and off in all four sections. Off: `banks_r2.enabled: false` rebuilt the Bungalow and
Kerrowmoar sections byte for byte against the unchanged code (`build_info.yaml` aside).

**Readings** (offline renders at 0.9 m, the T-114 grain; film frames beside them; private sheets
`work/banks_2/sheets/`, `sheet_near_3m30.jpg` 3 m from the bank looking 30 degrees left):

- 49,680 L: **better**. The bank rises out of the verge over about 15 m; no wedge, no sliver. The mapped fence runs at
  ground level past the bank's low end with single posts, its wires ending on a whole post; the bank-top fence starts
  on the full-height bank a few metres on, a separate run (a visible break, where the film shows one line far back).
- 44,800 L and 54,200 L: **same to slightly better**: the crest line is gently uneven and the face undulates; no facet
  edge anywhere, also at 3 m. The difference from the plain face is subtle. The film's long grass over the crest,
  heather top and bilberry colour are still missing (texture work, T-114's note).
- 53,706 L (Kate's): **better**. The outcrop reads as rock blocks breaking through, its outline broken.
- 33,285 R (Kerrowmoar): **better**. The olive triangles are gone; a dark patch remains where the hedge's own lower face
  does not reach the ground: a hedge fault, see the brief in the findings.

**Lap-wide.** `end_taper` and `face_shape` act on every merged Mountain cut-slope strip (`cut_slope_banks`,
41-55.4 km); lowland sod banks end through `_wall`'s own ramp, not changed. `outcrop_blocks` acts on every film rock
cutting on the Mountain; `hedge_bank_clear` on every sod bank under a shaped hedge; `fence_ends` on every wire fence of
the lap (posts no longer in pairs).

**To check on the lap:** renders at 49,680 L, 44,800 L, 54,200 L, 53,706 L, 33,285 R, and any wire fence (single posts,
a post at each end); the collision at 49,690 L and 49,728 L (no step where the run-out meets the verge) and along
44,700-44,900 L; worst view against 0.40.19 (about flat expected); `banks_r2_strip_ends`, `banks_r2_outcrop_blocks`,
`banks_r2_hedge_bank_clear_m` in `build_info.yaml`.

## Banks round 3 (T-124, 20 Dec 2026): the fence over a run-out, run-outs outside the surveyed bank, Kate's rocks

`scenery.banks_r3` (`pipeline/banks_r3.py`), three switches, all on; each `false` = as lap 0.40.21. Fixes the two marked
lines of lap 0.40.20 (`docs/changes/CHANGES_v0.40.20.md`) and the Kate's sheet.

- **fence_runout**: banks_r2 dropped a cut bank's wire fence where its run-out began (end factor under 0.9), leaving gaps
  the films do not show (SEEN 2023 onboard 1,028 s and 1,051 s: one fence on across the bank's end). The fence now runs
  over the run-out on the ground behind the low bank: it holds the set-back of the bank's tie line where the bank stood
  full, moves onto the line of a fence that carries on beyond the bank's end (the map's or the film's, within `reach_m`
  12 m along and `band_m` 15 m sideways) by the strip's end, and never stands nearer the road than the run-out's tail +
  `clear_m`. It is recorded as a film fence, so the one-fence pass drops a mapped fence beside it (no double) and closes
  the short break to the next fence. ESTIMATED: clear_m, reach_m, band_m.
- **runout_outside**: the run-out begins at the surveyed end and falls away beyond it, into stations free on that side
  (no other edge drawn, no junction mouth, film opening or pit), up to `length_m` (15 m) and never past half way to the
  next strip on that side. With less room it is shorter (`min_m` 6 m; the rest inside the surveyed end): the lay-bys at
  51,434 L and 52,437 L stop the banks there, so those two cells stay low. The extension carries the end's height,
  set-back and fence, no rock, and marks the side lined. ESTIMATED: both lengths.
- **kate_rocks**: banks_r2's outcrop blocks drawn as the films' few small round rocks low on the band (every 3-7 m,
  0.30-0.65 m across, 0.08-0.18 m proud, the soft lump shape with smooth normals, 7 sides) in place of 0.6-1.3 m angular
  slabs every 0.8-2 m. SEEN 2022 car film 2,920.5-2,923 s, 2023 onboard 1,105.8-1,106.6 s. `material` stays `rock`
  (sRGB 108, 104, 97): the films' rocks read paler; a paler rock material belongs to config/materials.yaml (platform).

Measured on section builds 46.5-55.0 km (map stations), banks_r3 off and on (`tools/fence_runs.py`, `tools/film_check.py
--heights-only`): left open fence gaps under 100 m 148 to 74 m (47,046-47,092 46 to 16 m; 50,814-50,854 40 m closed; the
94 m break at the 51,434 lay-by shortened to 50 m, so the default 60 m count reads 54 to 74 m), right 72 m unchanged,
doubles 0 both sides; height misses 5 to 2 (54,640 R 0.09 to within, 52,440 L 0.07 to 0.55, 50,840 L 0.39 to within;
51,430 L and 52,420 L remain at a lay-by), within class 96.4 to 99.0 %; worst view 338,491 to 338,342 triangles, 182 to 181
objects. Sheets (private): `work/bank_runouts/sheets/`.
