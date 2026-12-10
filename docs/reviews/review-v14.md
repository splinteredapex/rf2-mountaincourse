# Independent review of the model and pipeline (v14)

Written 10 Dec 2026 by a review session (read-only; this file is its only output). Nothing was built,
run in the game, committed or pushed. Based on: `CLAUDE.md`, the docs listed in `docs/knowledge.md`,
the generators in `pipeline/` and `windows/`, `config/`, `data/`, the v14 output in `build/lap`, the
stock ModDev tracks (Loch Drummond, Joesville), the traces and result files in
`ModDev\UserData\Log`, the state logs in `out/`, and public web sources (section 4).

Words used: **seen** = read in a file, log or source; **computed** = worked out here from files;
**estimate** = my judgement, not checked in the game.

## 1. Summary

1. **The game does not know where any car is along our lap.** Computed from the logs: every lap
   distance the game reports on our track equals the car's offset from its nearest waypoint (within
   about +-2.5 m), less 2.4 m. The waypoint's own distance into the lap adds nothing. Grid cars 4.5 m
   apart come out 0.5 m apart (4.5 - 5.0); the player driving 2 km on 10 Dec stayed between -2.1 and
   +2.6 m. On Loch Drummond the same formula gives the true distance (-9.6, -17.0, ...). This is
   wider than the race start: no lap or sector has ever been scored on our track (all 20 result files
   say 0 laps), and AI that all appear 0.5 m apart will not launch.
2. **Our `.aiw` is structurally unlike the stock files in ways not yet tested.** Stock files give every
   grid spot its own two-waypoint branch (branch IDs 2 to 105), linked from the racing line. Ours has
   none, yet numbers its pit-box branches from 106 as if they existed. Stock pit-lane waypoints point
   across to the racing line; ours do not. Ours has 12,159 racing-line waypoints (stock 655; the old
   60 km mod 10,427 in all).
3. **A definite bug:** `pipeline/rf2_files.py` line 432 writes `Response=VEHICLE,TIMING` on all five
   gates. Stock `xpitin` and `xpitout` are `Response=VEHICLE,PITSTOP`. This is the likely cause of
   "Speeding In Pitlane" on the open road, and may confuse scoring.
4. **The look problem is mostly a rendering-set-up problem, not a modelling one.** Three things seen
   in the files: (a) the stock tracks draw everything with the PBR shaders (`L2IBLROAD`,
   `L2IBLTERRAIN`, `L2IBLSTANDARD`) through `Assets\Materials\*.json`; ours has no material files and
   uses the old shaders (`L2BUMPSPECMAPT0XT1`, `L2BUMPSPECMAPT0`, `L2DIFFUSET0`); (b) our `.scn`
   header carries old-style lines the stock scene does not have (`AmbientColor`, `Light=Direct00`,
   `FogMode`, two `ReflectionMapper` blocks); (c) **no object in our scene casts a shadow**: there is
   not one `ShadowCaster` or `ShadowObject` flag in 13,309 instances (Loch Drummond has 385 in 462).
   A world without shadows looks flat however good the meshes are. The green road most likely comes
   from (a) or (b).
5. **The 234 fps figure is not a budget proof.** It was measured without shadows and with old
   shaders. Shadows and PBR materials will cost frame rate; the object count (1,310 in the worst view,
   13,309 in all, 4,072 of them under 50 triangles) is where to win it back.
6. **Load time is unmeasured for v13 and v14,** and the installed GMT folder is 2.6 GB for 7.76 M
   triangles (about 335 bytes a triangle: the meshes look unwelded). That is a load-time risk on the
   rigs.
7. **The data side is strong.** Centre line, heights from four rides, 431 roadside rows, 116 paint
   rows, 88 corners with sources, and the seen/estimated marking are better than most hand-built
   tracks start from. The driver rates flow and paint highly. The weak inputs are road width (23
   measured points for 60.8 km), camber (a 2.5 % rule), bumps (all estimated) and the 30 m terrain.
8. **No open LiDAR exists for the island** (checked again, section 4). The 2013 survey is
   commercial. Free additions worth having: ICESat-2 height check points, the OSGM15 geoid for the
   Douglas datum, OSM `lanes`/`sidewalk`/`maxspeed` tags on the course relation, GEDTM30 under trees.
9. **The model mixes eras.** The roadside log comes from a 2011 film and a 2023 film. Since then:
   straw bales mostly replaced by foam barriers (2011 on), the scoreboard dismantled (2020), the
   Grandstand footbridge removed (2019 on), Mountain Mile fencing removed (2023), course signs
   redesigned (2024). A reference year needs choosing.
10. **Heights against published figures** (computed from `build/lap/centreline.csv`): start line
    84.0 m (published 85), Ramsey 6.2 m (7.3), Gooseneck 171.5 m (168), Tower Bends 126 m (122),
    Hailwood's Height 426.1 m (422, known), Verandah 418.9 m (published "about 396": worth a check).

The plan in section 6 starts with instruments and a fast bisect on Loch Drummond, because both open
problems are of the kind "our files differ from stock in ten ways and each test on our track costs
minutes". Loch Drummond loads in seconds.

## 2. Strengths

- **Everything is generated and traceable.** One config tree, data files with source codes and
  seen/estimated notes, `restation.py` to carry rows across centre-line changes, variants for the
  `.aiw`. A wrong input can be fixed without hand edits.
- **Heights from recordings, not from the 30 m surface model.** `fuse_drives.py` over four rides
  (median agreement 0.6 m) removed a false 12 m hump on Sulby Straight and 25 m at Glen Helen. The
  start line lands within 1 m of the published height.
- **Bumps shaped by speed** (`road_events()` and `limit_vertical_g()` in `build_track.py`,
  `elevation.event_g_scale`): each event has a target g at the car's speed, and
  `road_events_built.csv` says what was built. A good answer to the Run 11 "speed bumps".
- **Road paint and road age** (`markings.py`, `road_age.py`): rated "exceptionally good" by the
  driver; sizes by UK rule, positions seen in films.
- **Anti-tiling texture design** (`textures.py`, `texgen.py`): 512 m road macro, 1 to 4 m grain,
  vertex colour drift. The right idea for 60 km; it survives a move to PBR shaders.
- **Batching by 100 m and material**, draw distance per kind (`performance.draw_m`), and
  `tools/view_budget.py` / `draw_budget.csv` to count the worst view. Few track projects count at all.
- **Separate collision meshes** (`collision.py`, `CollVerge*`, `CollSolid*`): collision triangles
  halved to 1.04 M; the `.cbash` on disk is 57.8 MB (seen in ModDev), close to the 63 MB predicted.
- **Guards that list what they did**: `clear_carriageway` (`carriageway_cleared.csv`), limit checks
  in `rf2_files.py` (31-character names, 20,000 triangles).
- **Test tooling started**: `race_test.py` drives the menu service unattended, `rf2_state.py` reads
  shared memory, `capture_lap.ps1` and `lap_sheets.py` set game stills beside film frames.
- **Licence discipline**: ODbL credit in the `.scn`, CC0 textures, logos in `private/`.

## 3. Weaknesses by area, with evidence

### 3.1 Road geometry and heights

- **Width.** `data/road_width.csv` has 27 rows (23 used: `build_info.yaml` `measured_widths_used`)
  for 60.8 km. Elsewhere width is `road.width_by_class` in `config/course.yaml` (7.0 to 7.3 m). The
  built range is 5.03 to 8.07 m. The real course ranges from single-track-with-kerbs village streets
  to four marked lanes on Glencrutchery Road (estimate). OSM `lanes` (57 of 128 ways sampled on the
  course relation) and `sidewalk` (108 of 128) are not read.
- **Cross-section.** `road.lateral_quads: 4` gives 1.8 m columns: a crown is two flat planes, and
  Real Road and wet-line detail will be coarse. Camber is 2.5 % plus `camber.tilt_pct: 3.0`, "a guess"
  in the config's own words. No superelevation data exists (confirmed: no open source).
- **Centre line** is the OSM way (typically 1 to 3 m from the true centre; estimate), eased by
  `ease_corners`. `tightest_radius_m: 8.0`. Glen Tramman is known wrong (about 10 degrees on the map,
  a 90-degree left in the 2008 guide).
- **Heights.** Barometric rides at cycling speed: features under about 40 m are softened, all rides
  clockwise (lag not cancelled), smoothed 8 m. Fine for gradients. Absolute checks computed here:

  | Point | Station | Built (m asl) | Published | Note |
  | --- | --- | --- | --- | --- |
  | Start line | 0 | 84.0 | 85 | good |
  | Parliament Square | 38,162 | 6.2 | 7.3 (Queen's Pier Road) | good |
  | Waterworks | 40,000 | 100.2 | 116 | steep here: 16 m is about 150 m of road, so the station may differ |
  | Tower Bends | 40,318 | 126.1 | 122 | fair |
  | Gooseneck | 40,950 | 171.5 | 168 | +3.5 m |
  | Verandah | 47,970 | 418.9 | about 396 | +23 m against an approximate figure: check |
  | Hailwood's Height | 50,686 | 426.1 | 422 (OS spot height) | +4 m, already known |

  The Mountain may sit a few metres high from Guthrie's onward (estimate). ICESat-2 points on the
  open moor would settle it.
- **Bumps.** Every height and length in `data/road_events.csv` and `data/pace_events.csv` is an
  estimate. Worst built values are -1.4 g at 27,500 m at 86 km/h and +1.28 g at 28,552 m
  (`build_info.yaml`): Ballaugh, as intended, but the list wants a driven verdict.

### 3.2 Road surface and paint

- The road material is an old two-texture shader, not `L2IBLROAD`. So no Real Road groove or
  marbles, no wet look (`ROADA_WET.json` on stock: `WETEFFECTS`, `RRGROOVE`, `PUDDLESPLASH`), and the
  colour problem in section 5. `docs/windows-findings.md` "Real Road on meshes: not done" is still true.
- Paint is separate geometry (`Markings_*`, 282 objects, 185,721 triangles, drawn to 350 m). With a
  PBR road the paint needs the same shader family or it will not match in the wet.
- No reason found to change paint, surface texture design or the driving line. Leave them.

### 3.3 Terrain

- Copernicus GLO-30 (a surface model) with `ground_opening_px: 3` to strip trees and roofs, cubic
  reading, fine 10 m grid to 250 m. Run 12 saw faceted hills and stretched banks; v14 changed both,
  unseen in the game yet.
- Terrain is the largest block in every view: 266,000 to 677,000 triangles of the worst views
  (`draw_budget.csv`, column Terrain), 842,922 in all. It has no distance levels.
- `corridor_squeezed_m: 2650` and `corridor_folds: true` (`build_info.yaml`): 2.65 km where the
  36 m corridor overlaps itself (hairpins, Governor's). The Governor's Bridge barrier leak
  (59,830 to 59,860 m) comes from this.

### 3.4 Roadside, scenery, buildings, vegetation

- **No shadows** (section 1). Trees, hedges, walls and buildings all lack `ShadowCaster`; the road
  under trees is a different material (`tarmac_shaded`) but is not actually shaded.
- **Buildings**: 46,543 footprints, 16 with a height; looks are estimated per style. Batching is by
  wall material, so one 100 m chunk makes up to seven objects (`BldBack_001_bld_brick`, `_brick_buff`,
  `_cladding`, `_concrete`, `_door`, `_pebbledash`, `_render`, ...): 1,176 `BldBack` objects averaging
  225 triangles, 1,019 `Roofs` averaging 97, 694 `Buildings` averaging 127.
- **Hedges**: v14's sod banks and uneven tops answer Run 12's "flat green boxes", unseen yet. The
  Mountain correctly has none.
- **Trees**: 1.33 M triangles in `Trees`, 0.81 M in `TreesNear`. Two levels only. `TreesNear`
  averages 4,331 triangles an object. Tree cards with the old cut-out shader get no translucency;
  stock uses `L2IBLSTANDARD` with `TRANSLUCENCY` and `BILLBOARD` (seen in `TREES.json`).
- **Race kit** is of mixed era (section 4.3).
- **Placement accuracy** between film anchors is +-150 to 300 m (`docs/knowledge.md`): fine for
  character, not for landmarks a local will look for.

### 3.5 Landmarks

- About 45 in `config/landmarks.yaml`; footprints from the map, looks estimated; 12 corrected from
  Chris's photos. Corner-name and mile boards were never seen (`docs/cloud-knowledge.md`); the 2024
  redesign is in section 4.3.
- `grandstand.scoreboard` in `config/track.yaml` builds a scoreboard that was dismantled in 2020.

### 3.6 Textures, materials, shaders

- Old shaders, no `Assets\Materials` folder although the `.scn` names one
  (`MaterialPath=SnaefellMountain\Assets\Materials`).
- `export_gmt.py` sets `Specular Color` and both alpha layers to white on every corner, and
  `material_for()` writes `Specular_Color` from `spec`. What the old shader does with these, and with
  the base map's alpha, was inferred from one trace line, not confirmed.
- 251 textures, 199.8 MB of the 256 MB budget, with one sign atlas and one crowd atlas. A PBR set
  (albedo+roughness, normal, AO/spec) is about the same count if maps are packed as stock does.
- `.scn` header legacy lines (section 1). `ReflectionMapper=STATIC01` sits 5 m above the start line
  only, for a 60 km lap.

### 3.7 AI, `.aiw` and race start

Section 5.1. Also:
- `pitspots=11` with `startinggrid=32` and `max_vehicles: 32`: 33 garage places for 32 cars, tight.
- All four paths carry the same speeds and `pathtime`; BLOCK is the racing line again.
- No session on our track has recorded a lap, so the AI lap time (19:16 predicted) is unproven.

### 3.8 Performance and load time

- Worst view at Full: 1,264,583 triangles and 1,310 objects at 2,000 m (`draw_budget.csv`); over the
  1,200-object guide at Medium, High and Full.
- 13,309 GMT files. 4,072 objects have fewer than 50 triangles (computed from `objects.csv`): each is
  a file to open and a draw call. `RoadAge` 864 objects averaging 75 triangles, `Signs` 181 averaging
  50, `Poles` 236 averaging 108, `Furniture` 227 averaging 91, `Wires` 133 averaging 102.
- GMT folder 2.6 GB (seen: `out/SnaefellMountain/Assets/GMTs`). `RaceSurface_001.gmt` is 686 kB for
  about 1,100 triangles.
- Load time: last measured on v11 (75 s to the hang). Not measured since.
- `LODOut` on 9,565 instances; no `LODIn` pairs (no second level) except trees.

### 3.9 Test tooling

- `rf2_state.py` logs only the player's lap distance. It should log every vehicle and more fields
  (section 6, item 1). With that, Run 14 would have shown the fault in one run.
- `race_test.py`'s verdict counts cars on the grid as "moved" (already noted in Run 14).
- No test asserts `.aiw` structure against a stock file. `pytest`: 18 of 21 pass; the three failures
  are stale video-reference tests.
- Stills were taken with Windows HDR on in Run 12 and again on 10 Dec, so there is still no
  colour-true picture of the green road.
- `docs/handoff.md` and `docs/knowledge.md` say "Practice works, AI lap". Seen: no result file has a
  lap. They drive; that is all that is known.

## 4. Research findings

Method: two web research passes on 10 Dec 2026, public pages only. `gov.im`, `iomtt.com` and Geograph
search refused automated fetches, so government facts below come from news reports of the same
notices and are marked (news). No source anywhere gave a carriageway width.

Source keys:
- [W-list] https://en.wikipedia.org/wiki/List_of_named_corners_of_the_Snaefell_Mountain_Course
- [W-main] https://en.wikipedia.org/wiki/Snaefell_Mountain_Course
- [S1] to [S6] https://iomttraces.com/visit/page/the-mountain-course-sector-1/ to `sector-6/`
- [RC] https://www.racingcircuits.info/europe/isle-of-man/iom-mountain-course.html
- [IOMT-23] https://www.iomtoday.co.im/news/work-on-the-mountain-road-607755
- [W: Title] = `https://en.wikipedia.org/wiki/Title`

### 4.1 Published heights (seen)

| Point | Height | Source |
| --- | --- | --- |
| Start line | 280 ft (85 m) | [W-list] |
| Glencrutchery Road after Governor's | 265 ft (81 m), cresting at 285 ft (87 m) | [W-list] |
| Queen's Pier Road, Ramsey | 24 ft (7.3 m) | [W-list] |
| Waterworks | 380 ft (116 m) | [W: Waterworks,_Isle_of_Man] |
| Tower Bends | 400 ft (122 m) | [W: Tower_Bends] |
| Gooseneck | 550 ft (168 m), end of the tree line | [W: Gooseneck,_Isle_of_Man] |
| Verandah | about 1,300 ft (396 m) | [W-list] |
| Hailwood's Height | 1,385 ft (422 m), OS spot height | [W: Hailwood's_Height] |

The A18 has gradients up to 14 % [W: Snaefell_mountain_road]. Sulby Straight is 1.55 km
[W: Sulby_Straight]. The Mountain Mile is 2.09 km [W: Mountain_Mile].

### 4.2 Stretch by stretch (seen unless marked)

| Stretch (miles, road) | What the sources say | Against our data |
| --- | --- | --- |
| Grandstand, Glencrutchery Road (0.0, A2) | Brick grandstand, control tower and wider pit lane from 1986; over 600 raised seats [W: TT_Grandstand], [S1]. Scoreboard dismantled late 2020; temporary screens since 2022 (https://www.iomtoday.co.im/news/isle-of-man-tt-scoreboard-replacement-remains-on-hold-over-cost-government-says-943909). Footbridge over the road closed 2019 and removed (https://www.iomtoday.co.im/news/former-isle-of-man-tt-footbridge-will-not-return-944426) | `grandstand.scoreboard` builds the old board: contradicts today. Check `landmarks.yaml` bridges for a Grandstand footbridge |
| St Ninian's, Bray Hill, Ago's Leap (0.29 to 0.79, A2) | Signals and a left jink at St Ninian's; steep fall to the Stoney Road crossroads, then a steep rise; line "tight into the kerb"; temporary race footbridge on Bray Hill [W: Bray_Hill,_Isle_of_Man], [W-list] | Kerbs both sides matter here; the crossroads was missing in Run 11 and added in v12 |
| Quarterbridge (1.26, A2 to A1) | Two mini-roundabouts since 1986/87; pub on the corner; resurfaced and drained 2011, pedestrian barriers by the hotel [S1], [W: Quarterbridge,_Isle_of_Man] | Check both roundabouts are painted |
| Braddan Bridge (1.70, A1) | Left-right over the river and old railway; walled parapet left with red-white buffers, railed parapet right; church; paid seating; two roundabouts built 2007/08, the Jubilee Oak in the middle of one (https://www.manxradio.com/news/isle-of-man-news/roundabout-scheme-nears-completion/), [W: Braddan_Bridge] | Our air fence here is blue (film); the source says red-white buffers on the parapet: both may be true |
| Snugborough, Union Mills (2.4 to 2.7, A1) | Dip on approach; Railway Inn outside the bend, shop and post office; bridge jump [S1], [W: Union_Mills] | Union Mills rows were shifted +200 m from a helmet film: placement is weak here |
| Ballahutchin, Ballagarey, Glen Vine (3.2 to 3.9, A1) | Long climb, campsite beside the road, compression before Ballagarey; church and school in Glen Vine [W-list], [S1] | |
| Crosby, Highlander (4.81 to 5.1, A1) | Crossroads; rise past the pub to a jump; Highlander widened 1934 to 38 [S1], [RC] | |
| Greeba to Ballacraine (5.8 to 7.65, A1) | Greeba Castle and Towers opposite each other; old railway alongside; Ballacraine: right onto the A3, former inn (a house) across the corner, bank outside [W: Greeba_Castle], [W: Ballacraine] | |
| Ballacraine to Glen Helen (7.65 to 9.9, A3) | "Banks and stone walls" throughout, a footpath Black Dub to Glen Helen; heavy tree cover at Glen Helen (sequoia, fir, oak, beech), car park and closed restaurant on the right [S1], [W: Glen_Helen,_Isle_of_Man] | Tree species list lacks sequoia |
| Sarah's Cottage to Cronk-y-Voddy (9.93 to 11.5, A3) | Stone cottage outside a right on a steep climb; then fast, "bumpy and undulating" straights between farmland; tall metal Garrow milestone at the 11th [S2], [W: 11th_Milestone,_Isle_of_Man] | Metal milestones: check `roadside_reference.csv` milestone rows use this form |
| Handley's to Barregarrow (11.5 to 12.75, A3) | "High stone wall on the eastern side" at Handley's; chapel and steep hill at Barregarrow [W: Handley's_Corner], [W: Barregarrow] | |
| Kirk Michael (13 to 14.9, A3) | Rebuilt and resurfaced 2010/11; pub, courthouse, church; zebra crossing at the school, white since Sept 2021 (https://www.manxradio.com/news/isle-of-man-news/doi-u-turn-as-red-and-black-crossing-not-as-good-as-we-wanted/) | |
| Rhencullen to Ballaugh (14.9 to 17.2, A3) | Old railway in a cutting alongside; Ballaugh: hump bridge of about 1739, the only one left; hotel inside the bend [W: Rhencullen], [W: Ballaugh_Bridge] | |
| Ballacrye, Quarry Bends (17.84 to 18.46, A3) | Jump at Ballacrye; Quarry Bends widened and re-profiled, trees removed, beside the Curraghs wetland and a plantation [W: Quarry_Bends] | |
| Sulby (19.16 to 20.13, A3) | 1.55 km straight; chapel at the crossroads; flat bridge, wide 90-degree right; resurfaced 2011 and March 2023 (news) [W: Sulby_Bridge] | Our AI caution matches |
| Ginger Hall to Lezayre (20.3 to 22.7, A3) | Bumpy for about 2 miles; the "K-Tree", a painted K warning of a kerb jutting out on the left [S3] | A kerb that juts out is a real hazard worth modelling: not in our data (grep found none) |
| Milntown to Parliament Square (22.7 to 23.6, A3) | Bridge jump at Milntown; school inside School House Corner, bus lay-by on the exit, pedestrian overbridge; hard right across the square, fast left out [S3], [W: Parliament_Square,_Ramsey] | |
| Queen's Pier Road to Stella Maris (23.7 to 24.0) | Race footbridge on Queen's Pier Road; over 20 dead ash and elm felled above here in April 2026 (https://www.iomtoday.co.im/news/details-of-mountain-road-closures-outlined-ahead-of-isle-of-man-tt-2026-884458) | Our footbridge is logged at 38.25 to 38.35 km as "Parliament Square": the source puts it on Queen's Pier Road, consistent |
| Hairpin, Waterworks, Tower Bends (24.54 to 25.1, A18) | Purpose-built hairpin in a wooded glen; Waterworks: two tightening rights, wall with a steep drop behind; resurfaced 2023; walls rebuilt at Gooseneck, Waterworks and the Hairpin in April 2026 [W: Ramsey_Hairpin], [IOMT-23] | |
| Gooseneck to Guthrie's (25.96 to 27, A18) | Wall on the corner, banks on the exit, open moor from here; banks removed at the 26th (2007) and Guthrie's (2004/05); stone shelter at Guthrie's demolished 2012/13 [W: Gooseneck,_Isle_of_Man], [W: Guthrie's_Memorial] | |
| Mountain Mile to Black Hut (27 to 29.5, A18) | Graded on small cuttings and embankments; redundant roadside fencing removed in 2023 and replaced by reflective verge-marker posts [W: Mountain_Mile], [IOMT-23] | `scenery_style.csv` Mountain row has post-and-wire fences: on the Mountain Mile this is now out of date |
| Verandah to Bungalow (29.8 to 30.93, A18) | Four bends cut into the hill, long drop left; Bungalow: left-right over the mountain railway (3 ft 6 in gauge, centre Fell rail, overhead wire), footbridge, station building of 2002, cafe in the old radar buildings since 2022, statue [W: Verandah,_Isle_of_Man], [W: The_Bungalow,_Isle_of_Man], https://www.geograph.org.uk/photo/8016401 | We have the cafe, footbridge and rails (`Rail`, 247,152 triangles in 38 objects: heavy) |
| Hailwood's Rise to the 32nd (31 to 32.07, A18) | Stone shelter and weather station at Brandywell; "elevated field-fencing" outside the 32nd; four culverts replaced and resurfaced 2023 [W: Brandywell,_Isle_of_Man], [W-list], [IOMT-23] | |
| Windy Corner to Kate's (32.53 to 34.1, A18) | Windy widened 2004/05, resurfaced 2023; fence posts moved back 2011/12; Keppel Gate banks removed 2009 and 2015; about 350 m resurfaced below Kate's in autumn 2025 (https://www.iomtoday.co.im/news/isle-of-man-tt-questions-as-manx-grand-prix-racing-green-lit-before-vital-roadworks-821549); Kate's is a white cottage [W: Keppel_Gate,_Isle_of_Man], [W: Kate's_Cottage] | New surfaces: road-age wear should be light here if a 2026 year is chosen |
| Creg-ny-Baa to Brandish (34.52 to 35.41, A18) | Sharp right at the hotel, escape road to its left; temporary grandstand; Brandish widened with new verges about 2006 [W: Creg-ny-Baa], [W: Brandish_Corner] | |
| Hillberry, Cronk-ny-Mona (36.0 to 36.32, A18) | Iron-framed grandstand and a wall at Hillberry; modern housing both sides at the top of the climb [W: Hillberry_Corner], [W: Cronk-ny-Mona] | |
| Signpost to Governor's (36.67 to 37.3) | Hedges after Signpost; Bedstead footbridge and 1990 to 2015 housing; the Nook and Governor's Dip use the old road, closed to everyday traffic since the 2008 link road: heavy canopy, damp surface [S6], [W: Governor's_Bridge_(Isle_of_Man)] | The dip is the one place a mossy, damp, unworn surface is right |

Conflicts between sources (seen): Quarry Bends re-profiled 1984/85 or 1987; Brandish widened 2005 or
2006; Waterworks listed at 25.94 mi in [W-list], out of order.

### 4.3 Race-period dressing and recent changes (seen)

- About 2,000 straw bales were replaced from 2011 by Recticel foam barriers that overlap round bends
  (https://www.visordown.com/news/racing/general/tt-gets-extra-padding). Our log has 27 bale rows and
  13 air-fence rows, many from the 2011 film. No source gave the foam barriers' size or colour.
- Black and white kerb painting is done each April, to a schedule of places where it helps riders
  [IOMT-23]. No public list of the places.
- Course signs were redesigned for 2024: the logo went from yellow to orange
  (https://iomtoday.co.im/news/isle-of-man-tt-2024-pictures-show-new-course-signs-as-iconic-logo-gets-colour-change-686517).
  We must not copy the logo; a plain board in the new layout colours is the most we can do.
- A mobile debris fence with a concrete barrier stands in front of the scoreboard site since 2015
  (https://www.geobrugg.com/en/TT-Isle-of-Man-7498.html, search summary only).
- Creg-ny-Baa got a one-way barrier system in 2023 [IOMT-23].
- Marshals wear orange bibs (https://www.iomttraces.com/visit/spectating/spectating-dos-and-donts/).

### 4.4 Open data worth adding

| Rank | Data | Licence | What it gives | Status |
| --- | --- | --- | --- | --- |
| 1 | Government LiDAR 2013 (0.5 to 2 m DTM and DSM, whole island) | Commercial: Department of Infrastructure mapping team or Bluesky. Maps are excluded from the island's Open Government Licence (search summary of gov.im) | The only source for camber, banks, walls, true road edges | Not open. Seen: https://www.geoconnexion.com/news/bluesky-publishes-first-online-3d-maps-of-isle-of-man. A price needs asking; ask whether a derived mesh may be published |
| 2 | ICESat-2 ATL08 terrain points | Free, citation (https://nsidc.org/data/atl08) | Independent heights, about 0.2 m on flat open ground: check the Mountain | Not used yet |
| 3 | OSGM15 / OSTN15 | Free from Ordnance Survey | Correct GNSS-to-Douglas-datum heights (the island's datum is Douglas, not Newlyn: https://www.ordnancesurvey.co.uk/geodesy-positioning/legacy-data/datum-height-differences) | Check what `fuse_drives.py` assumes |
| 4 | OSM tags on route relation 188240 (https://www.openstreetmap.org/relation/188240) | ODbL | `lanes` on 57 of 128 ways, `sidewalk` on 108, `maxspeed` on 92, `surface` on 52; no `width`, no `kerb` | In Overture already or via a Geofabrik extract |
| 5 | GEDTM30 bare-earth 30 m (https://zenodo.org/records/14900180) | CC BY 4.0 | A second opinion under trees (Glen Helen, Lezayre, Ramsey Hairpin), with an uncertainty layer | Experimental product |
| 6 | Wikipedia corner list coordinates (KML/GPX) | CC BY-SA | About 72 corner positions and mileages as a station check | Partly used (`pace_notes.csv` source W) |
| 7 | Government ArcGIS layers: plantations, registered trees, field gazetteer, heathland, highway bridges, speed limits (https://ppmaps.gov.im/manngispubserver/rest/services) | Crown copyright, no open licence shown | Forest edges, field boundaries, the bridge list | Reference only until permission is given in writing |
| 8 | Government orthophoto, 0.165 m (same server) | "All rights reserved" | Road edges and widths | Reference only. Tracing is allowed only from the 2001 imagery licensed for OSM editing (https://wiki.openstreetmap.org/wiki/Isle_of_Man) |

Looked for and not available or not open: an open LiDAR, DTM or orthophoto; any survey after 2013;
OS Terrain 5/50 or Environment Agency LiDAR for the island; Copernicus EEA-10 (public bodies only);
FABDEM and FathomDEM for commercial use; a hedgerow survey; published carriageway widths or surveyed
road levels; the road closure order text; an official height profile; clearly licensed GPS tracks;
Panoramax coverage (four pictures on the whole island).

## 5. Diagnoses and test plans

### 5.1 Race start: the game cannot place a car along the lap

**Evidence.**

1. Grid, every race since Run 5 (seen in five traces): lane 0 at -1.9, -0.9, 0.1, 1.1, 2.1 and
   lane 4 at -2.4, -1.4, -0.4, 0.6, 1.6, whatever the grid.
2. Computed from the `.aiw` files: our grid spots are at -10.0, -14.5, -19.0, ... m, each 1.8 m
   beside a racing-line waypoint. Stock Loch Drummond spots are at -7.15, -14.64, ... m by the same
   sum, and the game logs -9.6, -17.0. So the game reports (true distance - 2.4 m) on stock.
3. Apply that to ours and keep only the remainder after whole 5 m steps (the waypoint spacing):
   -10.0 gives -2.4, -14.5 gives -1.9, -19.0 gives -1.4. Exactly the log. So on our track the game
   reports (distance from the nearest waypoint - 2.4 m).
4. 10 Dec drive (`out/rf2_state_20261210_2009.csv`): about 2 km at up to 146 km/h; lap distance
   stays between -2.1 and +2.6 m and jumps about, as a 5 m remainder would.
5. The game does read our numbers: result files give `TrackLength` 60795.9, and the trace gives the
   pit boxes' lap distances as written (`pld=60635.9`, `60653.9`, `60689.9`). Those come from the
   pit-box waypoints, which are side-branch waypoints.
6. The lane (left or right) is right, so sideways position is found.
7. No session on our track has recorded a lap or a sector (20 result files, all `Laps` 0).

So nearest-waypoint search works, and the distance stored on racing-line waypoints is lost or
ignored. It is not a grid fault. AI that all read as 0.5 m apart, half of them "ahead" of pole and
one past the line, have no reason to launch.

**Checked here and ruled out (computed).** Waypoint links: the racing line closes (wp 12158 to wp 0),
spacing 4.93 to 5.05 m, score steps 5.000 to 5.001. Sector IDs change at 15,300 and 38,170 m and
`sector_2_length` is cumulative, as in the stock file (1,004.9 and 2,059.9 there). Heading, `wp_perp`
and `wp_normal` follow the stock convention. `wp_pathinfo2` time x speed = 5.0 m. Already ruled out
in Run 14: wp 0 score, `wp_pitlane`, `pitlanepaths`, `trackstate`, `[AUX]`, header keys.

**Causes, most likely first (all estimates), and the cheapest test of each.**

| # | Cause | Why | Cheapest test |
| --- | --- | --- | --- |
| A | **Branch table damaged by our branch IDs.** Stock: branch 0 lap, 1 pit lane, 2 to 105 one per grid spot (two waypoints each, `wp_bitfields=1`, the lead-in linked from a racing-line waypoint's third pointer; 103 racing-line waypoints carry such a pointer), 106 up pit boxes. Ours: 0, 1, then 106 to 116, with `startinggrid=32`. If the game sizes or indexes per-branch tables by count or by `startinggrid`, IDs 106 to 116 fall outside them | It is the largest structural difference, and nobody has tested it. Pit-box scores survive (they are read straight off the stub) | Loch Drummond with its grid branches removed (item 2 below). Then ours with grid branches added |
| B | **Too many waypoints.** 12,159 on the lap against 655 (stock) and 10,427 in all for the old 60 km mod, which runs at about 5.9 m spacing | A fixed-size distance table is a plausible engine limit; path following uses links and would still work | `SPACING = 10.0` in `pipeline/aiw.py` (6,080 waypoints), one race, read lap distance. One constant |
| C | **Gates.** `xpitin` and `xpitout` are written `Response=VEHICLE,TIMING` (stock `VEHICLE,PITSTOP`), so the scene has five timing gates and no pit gates | A definite bug. Explains "Speeding In Pitlane" on the open road. Whether it also upsets lap distance is unknown | Fix `rf2_files.py` line 432; Practice: leave the pits, check `mInPits` goes false and no penalty comes |
| D | **Pit lane not tied to the lap.** Stock pit-lane waypoints each point across to a racing-line waypoint (`WP_PTRS` third number: 590, 591, ...), and one carries `wp_wpse=(1,<n>)`. Ours write -1 and none | v11 wrote these pointers and hung, but v11 also had `box_stubs=onward` and an empty `[AUX]`; the pointer alone was never isolated | Variant `pit_branch_ptr_v11_near.aiw` exists already: run it |
| E | **Header.** Ours writes `number_waypoints` before `teleportwp`; stock order is `teleportwp`, `pitlanepaths`, `number_waypoints`, `lap_length`. Our wp 0 score equals `lap_length` exactly; stock is 0.054 m short of it | Unlikely, free to try | Write the header in stock order; score wp 0 as `lap - 0.05` |
| F | **Extent.** Waypoints span +-8.6 km east and +-9.3 km north; stock stays within 0.6 km | Unlikely: nearest-waypoint search works at 9 km | Only if A to E fail: an `.aiw` for a short closed test loop near the origin |

**Test plan, in order. Each step is one short session.**

1. **Instrument first** (item 1 in section 6). Log every vehicle's `mLapDist`, `mPathLateral`,
   `mTrackEdge`, `mSector`, `mInPits`, `mPlace` and the session's `mLapDist` (track length). Then one
   Practice on ours with AI: do AI lap distances advance? Does the player's sector change at Glen
   Helen? That says whether scoring is dead in every session (expected) and gives a 60-second
   pass/fail for everything below: *lap distance on the grid equals -10, -14.5, ...*.
2. **Bisect on Loch Drummond, where a race loads in seconds.** Write a small tool (item 2) that
   rewrites the stock `.AIW` with one of our habits at a time, run a 5-AI race with
   `race_test.py --track Drummond --aiw <variant>`, read the grid lap distances (stock: -9.6, -17.0,
   -24.5, ...):
   - a. grid branches 2 to 105 removed, their pointers on the lap set to -1 (cause A);
   - b. pit-lane third pointers set to -1 and `wp_wpse` zeroed (cause D);
   - c. header in our order, four paths (cause E);
   - d. all of a to c.
   If a variant collapses the distances to +-2.5 m, the cause is found on a track that reloads in
   20 s. If none does, the cause is size (B or F), which only our track can show.
3. **On ours:** the gate fix (C), then `SPACING = 10.0` (B), then the structure fixes that step 2
   pointed to.
4. **Only then** the start itself: lights, formation, `pitspots`.

Do not spend more runs on the remaining `aiw_variants` before step 1: none of them touches A or B.

### 5.2 The green tarmac

**Facts (seen).**
- Textures and vertex colours are neutral grey. The mirror shows a grey road.
- v12 moved the reflection amount into the colour maps' alpha (road 0.04); the road is still green in
  v14. So base-map alpha is not the control, or not the only one.
- Stock tracks draw the road with `L2IBLROAD` from `Assets\Materials\ROADA_WET.json`; ours uses
  `L2BUMPSPECMAPT0XT1` with no material file.
- Our `.scn` adds `AmbientColor=(100, 100, 100)`, a fixed white `Light=Direct00`, `FogMode=LINEAR`
  and two `ReflectionMapper` blocks; the stock `.scn` has none of these in its header (the game
  supplies sun, sky, fog and reflections).
- Every still so far was taken with Windows HDR on.

**Likely causes (estimates), most likely first.**

| # | Cause | How to tell |
| --- | --- | --- |
| 1 | The old shader's environment term. Old cube-map shaders add the reflection scaled by the specular map or specular colour, not only by base alpha; the probe sees grass and trees. `export_gmt.py` writes white into the `Specular Color` layer of every corner and `spec: [0.22, 18]` on the road | Set `Road Reflections` and `Environment Reflections` to 0 in ModDev's `player.JSON`: if the road goes grey, it is this. Then set the road's `spec` level to 0 in `config/materials.yaml` and re-export one sector (`export_gmt.py ... --only track_s01`) to confirm |
| 2 | Old materials lit by the PBR ambient. The game lights old shaders with ambient light taken from the surroundings; on a track that is all grass and trees that light is green, and a mid-grey surface shows it most | White lines and pale pavements are tinted too, in a true-colour screenshot. Test: Loch Drummond's road in the same session and weather is grey (control) |
| 3 | The `.scn` header lines: a second, fixed sun and a fixed ambient | Remove the four legacy lines in a copy of the `.scn` in ModDev (a test, not a fix), reload |
| 4 | Screen colour: Windows HDR | Turn HDR off; screenshot with the game's own key; read the road's RGB with a script |
| 5 | Vertex colour wrongly converted | Export one road chunk with white vertex colours (`vcol: 0`) |

**The decisive test (one session, no pipeline change).** In ModDev only, copy Loch Drummond's
`ROADA_WET.json` and the textures it names into our `Assets\Materials` and `MAPs`, change its `name`
to `ROAD_ASPHALT`, load. If our road turns grey and takes rubber, the cause is the shader family
(1 or 2) and the fix is to generate PBR material files. Stock files are for the test only and must
not be shipped or committed.

**Fix, if confirmed.** The pipeline writes one `Assets\Materials\<NAME>.json` per material (item 6):
`L2IBLROAD` for the road materials, `L2IBLTERRAIN` or `L2IBLSTANDARD` for ground, `L2IBLSTANDARD` for
the rest, each naming our own textures. The Blender add-on on this PC offers `L2IBLSTANDARD` but not
the road or terrain shaders, so the JSON route is the one to use; the game takes the material by
name. Remove the legacy `.scn` lines at the same time.

## 6. Prioritised technical plan

Effort: S = under half a day, M = one to two days, L = more. Risk = risk to frame rate or load time.
All changes are to generators, `config/` or `data/`; nothing generated is edited by hand.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Instruments for lap distance | `windows/rf2_state.py`, `windows/race_test.py` | Log all vehicles: `mLapDist`, `mPathLateral`, `mTrackEdge`, `mSector`, `mInPits`, `mPlace`; log the session track length. `race_test.py`: verdict "LOCALISED" when grid lap distances match the `[GRID]` stations within 3 m, "STARTED" when an AI's lap distance grows by 50 m after green | Run on Loch Drummond: -9.6, -17.0, ... and STARTED. Run on ours: fails as section 5.1 says | S | none |
| 2 | Stock-file bisect tool | new `tools/aiw_bisect.py`, output to `out/` (not `build/`) | Read the stock `LochDrummond_Long.AIW`, write variants a to d of section 5.1 (renumber waypoints and pointers after removing branches). Never write into the stock folder except through `race_test.py --aiw`, which restores the file | Each variant's grid lap distances on Loch Drummond | S | none |
| 3 | Gate responses | `pipeline/rf2_files.py` (line 432, `GATES`) | `xpitin`, `xpitout`: `Response=VEHICLE,PITSTOP`; the other three stay `TIMING`. Drop `Change=False VisGroups=(32)` on gates, as stock | `.scn` diff; Practice: no "Speeding In Pitlane" after leaving the pits; `mInPits` false on the road | S | none |
| 4 | `.aiw` structure as stock | `pipeline/aiw.py` (`OPTS`, `waypoint()`, the stub loop), `config/track.yaml` `session` | Add option `grid_branches`: for grid spot i, branch i+2, two waypoints with `wp_bitfields=1`: the spot (points to itself) and a lead-in 4.9 m behind it, whose previous pointer is the racing-line waypoint about 10 m further back; that racing-line waypoint's third pointer names the lead-in. Keep pit boxes at 106 up only if `startinggrid=104` and 104 grid branches are written, as stock; otherwise number them straight after the grid. Options for pit-lane third pointer and one `wp_wpse`. Header in stock order. Add `spacing_m` to `config/track.yaml` `ai` in place of the constant `SPACING`. Add a variant for each | Item 1's LOCALISED and STARTED on ours; a new test in `tests/` that compares our branch layout with the stock file's | M | none |
| 5 | Green road: find the cause | none (ModDev settings and test copies only), record in `docs/windows-findings.md` | Section 5.2 tests 4, 1, 3 and the decisive test, HDR off, screenshots read by a script (mean RGB of a road patch and of a white line) | Road patch R, G, B within 5 % of each other | S | none |
| 6 | PBR materials | new `pipeline/materials_json.py`, `pipeline/textures.py`, `config/materials.yaml` (new keys per material: `ibl: road / terrain / standard`, roughness), `windows/build_mod.py` (copy `Materials`), `pipeline/rf2_files.py` (drop `AmbientColor`, `Light=Direct00`, `FogMode`, `ReflectionMapper` from `HEADER`; `ReflectPlane` as stock) | Write one JSON per material modelled on the stock ones' structure (own textures only): road first, then ground, then the rest. Pack roughness into albedo alpha and AO/spec into one map, as the stock names suggest (`_Albr`, `_Aos`). Road chunks need the Real Road set-up the stock `RaceSurface` uses | Road grey and takes rubber; wet road reflects; trace has no "material not found"; fps table repeated | L | medium: PBR shaders cost more; measure |
| 7 | Shadows | `pipeline/rf2_files.py` (instance writer, `VIS`), `config/track.yaml` `performance` (new `shadows:` map by kind) | `ShadowCaster=(Static, Solid)` on buildings, walls, bridges, landmarks; `(Static, Texture)` on tree crowns and hedges; none on far kinds, paint, road age, wires, crowds. Use `ShadowGroups` by detail level as stock does for shrubs. One simple `ShadowObject` hull per tree chunk if the card shadows cost too much | Stills at Glen Helen and Bray Hill; fps at the four worst stations of `draw_budget.csv`, shadows Medium and High | S to write, M to tune | **high**: this is the main frame-rate cost still to come; do it before any more scenery is added |
| 8 | Measure load time and frame rate properly | `windows/race_test.py` (time from "start" to "in car"), `docs/performance.md` | Record cold and warm load, `.cbash` build time, GMT folder size, fps median and 1 % low at the worst four stations, after items 6 and 7. Ask the Sim Centre for the rigs' GPU (already waiting) | A table per build in `docs/windows-findings.md` | S | none |
| 9 | Fewer, smaller files | `pipeline/scenery.py`, `styles.py` (building batching), `road_age.py`, `signs.py`, `dressing.py`, `street_furniture.py`, `windows/export_gmt.py` | (a) One atlas material for all building walls so a 100 m chunk is one `BldBack` object, not up to seven; roofs likewise. (b) Batch kinds that average under 150 triangles (`RoadAge`, `Signs`, `Poles`, `Furniture`, `Wires`, `Livestock`) per 500 m instead of 100 m. (c) In the export, weld vertices that share position, normal and UVs before writing | Objects in the worst view under 1,000 (`view_budget.py`); GMT folder under 1 GB; load time down | M | lowers both |
| 10 | Terrain levels | `pipeline/build_track.py` (`add_ground`, `verge_faces`), `horizon.py` | Two levels for the 250 m fine zone (10 m grid within 120 m, 30 m beyond, with `LODIn`/`LODOut`), or simplify by error (2 cm near the road, 0.5 m at 250 m) as `keep_rows` already does for collision | Terrain under 300,000 triangles in the worst view; no cracks at chunk edges in stills | M | lowers |
| 11 | Reference year | `config/track.yaml` (`grandstand.scoreboard`), `config/landmarks.yaml`, `data/roadside_reference.csv`, `data/scenery_style.csv`, `docs/knowledge.md` | Chris picks a year. For 2023 or later: scoreboard off (or the temporary screens), no Grandstand footbridge, foam barriers in place of most bale rows from the 2011 film, marker posts and no fence on the Mountain Mile, new sign boards. Add a `year_seen` column to the roadside log | Rows carry a year; build log lists what the year switched off | S after the decision | none |
| 12 | Road width | `pipeline/route.py` or `build_track.py` `road_width()`, `data/road_width.csv`, `docs/data-sources.md` | Read OSM `lanes` and `sidewalk` from the Overture segments as a better default than class alone (lanes x 3.2 m plus margins; estimate to tune). Add width rows where the films show the road against known objects (parked-car bays, lane counts). Record the reason in the findings, as `CLAUDE.md` asks before touching the surface | `centreline.csv` width against the 27 measured rows; Chris's verdict at Glencrutchery Road, Kirk Michael, Sulby | M | none |
| 13 | Height checks | new `tools/check_heights.py`, `data/` (ICESat-2 extract), `pipeline/fuse_drives.py` | Compare the built profile with the eight published heights and with ICESat-2 ground points within 30 m of the road on open moor. Confirm the geoid step (OSGM15, Douglas datum). Correct the Mountain offset if it is real (Hailwood's Height +4 m, Verandah) | The tool's table in the build log; Hailwood's Height within 1 m of 422 | M | none |
| 14 | Road cross-section | `config/course.yaml` `road.lateral_quads`, `build_track.py` | 4 to 6 or 8 columns once Real Road works (item 6), for groove and puddle detail. Needs a reason in the findings: it changes the driving surface mesh, though not its shape | Collision triangles and `.cbash` size; Chris feels no change | S | raises road triangles by half or double: about +250,000 to +490,000 in all |
| 15 | Trees | `pipeline/trees.py`, `config/materials.yaml` | After item 6: translucent leaf material; a third, cheaper far level; `TreesNear` chunks capped near 2,000 triangles | Stills against the films at Glen Helen and Lezayre; fps there | M | lowers if the far level replaces crowns beyond 800 m |
| 16 | Docs corrections | `docs/knowledge.md`, `docs/handoff.md` | "Practice works, AI lap" becomes "AI drive off in Practice; no lap or sector has ever been scored". Add the lap-distance finding and the stock branch layout | Read-through | S | none |

**Order.** 1, 2, 3 in one session (no build needed for 1 and 2). Then 4. In parallel 5, then 6 and 7
together, then 8. Items 9 and 10 pay for 6 and 7. The rest follow the look.

### Budgets: what I would change if asked

Chris has decided to keep them; this is only the answer to "what if".

- **Objects are the real limit, triangles are not.** 1.26 M triangles is easy for any current card;
  1,310 objects, each drawn again for shadows and reflections, is not. I would keep 1.5 M triangles,
  and count the object budget as *objects x passes* once shadows are on.
- **Textures:** 256 MB is modest. The rigs' VRAM is unknown; with 8 GB or more, 512 MB would allow
  2,048-pixel macro maps and a second building atlas. Wait for the rigs' specification.
- **Where the budgets hold realism back today:** almost nowhere. The look is held back by shadows,
  shaders and shapes, which cost draw calls and work, not triangles.
- **Load time** has no number in `docs/performance.md`. I would add one (for example 90 s cold on
  the test PC) so it can pass or fail.
