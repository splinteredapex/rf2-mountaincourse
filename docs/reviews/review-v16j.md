# Independent review of build v16j

Written 11 Dec 2026 by a review session (Fable 5.2; read-only, this file is its only output). Nothing was
built, run in the game or in Blender, committed or pushed. Follows `review-v16h.md` (v16i was exported but
never installed or reviewed; v16j contains it).

**v16j has not been seen in the game, and neither has any build since v15.1 (10 Dec 21:35): ten unseen
builds.** Every in-game claim below is an **estimate**.

Read: `CLAUDE.md`, `docs/handoff.md`, `review-v16h.md`, `review-v14.md`; `build/lap` (`CHANGES.md`, all 13
scenery and 13 track OBJs, `objects.csv`, `draw_budget.csv`, `edge_coverage.csv`, `junctions.csv`,
`landmarks.csv`, `placements.csv`, `carriageway_cleared.csv`, `collision_replaced.csv`, the `.aiw`);
`build_v16h.log`, `build_v16j.log`, `export_v16j.log`, `build_mod_v16i.log`; `data/roadside_survey.csv` (all
6,315 rows); `docs/film-survey.md`, `docs/film-2025-harrison.md`; `tools/film_survey.py`;
`pipeline/scenery.py`, `collision.py`, `rf2_files.py`; `config/course.yaml`, `track.yaml`,
`perf_profiles.yaml`, `surfaces.yaml`; five survey sheets of the 2023 onboard in `work/` (30 frames, viewed
only, nothing copied); the stock `LochDrummond_Long.scn` and `terrain.tdf` in ModDev; the ModDev install folder.

Words: **seen** = read in a file, log or film frame; **computed** = worked out here from the build's files
(scripts not kept); **estimate** = my judgement. Stations are metres from station 0 (timing line at about
-150); a 10 m stretch of one side is a "cell" (6,080 a side). Sources: the repo's files, the two onboard
films through the project's own survey and logs (2023 onboard; Harrison onboard, Isle of Man TT Races,
official), OpenStreetMap via Overture through the build. No web page.

## 1. Summary, most important first

1. **The film survey does what was asked on paper: an edge on 88 % of the left and 84 % of the right**
   (computed from the OBJs: a wall, hedge, bank or fence within 8 m of the road edge; the build's own report:
   film L 77.6 %, R 75.7 %; four bare runs over 100 m, 0.5 km). v16h's old roadside log (29.4 km) is down to 0.5 km.
2. **It is one film, not two.** The 2023 onboard supplies 93 % of the left's cells and 94 % of the right's;
   Harrison 2025 supplies 2 %. Where both read a cell they agree on the kind of edge 73 % of the time
   (computed). The newer film never corrects the older one.
3. **Film rows sit a median 32 m, and up to 119 m, away from the same thing on the map** (computed at 19
   landmarks the merge does not use: footbridges, bridges, signals, pubs). The merge anchors only on road
   junctions, and 47 of the 84 road junctions the 2023 survey saw have no mapped road mouth within 50 m.
   Walls therefore start and stop several cells early or late around junctions, bridges and villages.
4. **On the Mountain the survey draws the wrong thing in three ways** (seen in the 2023 frames and the rows):
   a solid wire fence 2 to 4 m from the right edge of the Mountain Mile, which the 2025 film and the config say
   has gone; about 4.9 km of open side whose rows note "wire fence 3-5 m" only in the notes, so no fence is
   drawn; and 8.9 km of hillside on the left drawn as a free-standing sod bank 0.2 to 1 m from the tarmac.
5. **New walls ignore four things the generator already knows** (computed): pavements (10.4 km of survey
   walls and hedges stand on a pavement cell), building fronts (113 cells run behind or through a building),
   drives and gates (about 280 openings the 2023 film logged are walled across; the build's driveways fell
   from 141 to 30), and the road edge itself (the foot of 5.5 km of hedge banks, and their collision, is
   0.1 m inside the tarmac).
6. **The wider pit strip now has a stone building standing on it** (computed): `Buildings_243` at -133 to
   -128, 14.8 to 17.6 m out. Team 2's garage spot 0 is inside it and its collision; the pit box at -126 is
   0.84 m from it. All 44 pit and garage cars are otherwise wholly on the pit tarmac (review-v16h 4.1: fixed).
7. **Object count: 1,167 of 1,200 at 2.0 km, 33 spare** (seen). Only that 5 km is tight (next worst 905 at
   41.0 km). Using more of the survey (gates, furniture) will pass 1,200 unless Walls are merged first: 54
   Walls objects are in that view (computed).
8. **Collision is not what Chris asked for on 11 Dec** (seen in the code): wire fences are solid walls (12.5 km
   of side), trees have none, nothing beyond 32 m has ground under it, and each 250 m chunk of walls,
   hedges and barriers answers as one material. Section 6 gives a way to do all four for about 11 MB more cache (estimate).
9. **`CHANGES.md` says "installed in ModDev"; it is not.** ModDev holds v16h (12,263 GMTs dated 12:13); the
   v16j export was running at 14:35 with 2,582 of 12,550 GMTs written.

## 2. Film coverage (CLAUDE.md rule)

### 2.1 The build's report (seen, `build_v16j.log` line 3, `edge_coverage.csv`)

| Share of each side | Left | Right |
| --- | --- | --- |
| Edge from the map (mapped barriers) | 4.8 % | 3.6 % |
| Edge from the film survey | 77.6 % | 75.7 % |
| Canopy hedge (rule on canopy data) | 0.1 % | 0.1 % |
| Old roadside log (earlier film log) | 0.6 % | 0.2 % |
| Film says open (nothing drawn) | 11.5 % | 15.8 % |
| Not stated by the report: mouths, pit, bare runs under 100 m | 5.4 % | 4.6 % |
| Bare runs over 100 m | 3 (0.4 km) | 1 (0.1 km) |

Bare runs: L 5,910-6,059, L 9,320-9,459, R 32,533-32,649, L 59,855-59,959. All four are where the 2023
film saw race barriers (`barrier_temp`, seen in the rows): the survey logs the first thing the rider would
hit, so the permanent edge behind the barrier was never recorded.

What the report leaves out (computed from the rows, as the generator ranks them):

| Reading used for each cell | Left | Right |
| --- | --- | --- |
| 2023, high confidence | 3,271 (54 %) | 4,290 (71 %) |
| 2023, medium | 2,255 (37 %) | 1,429 (24 %) |
| 2023, low | 103 | 18 |
| Harrison 2025, medium or high | 127 (2 %) | 138 (2 %) |
| No usable reading | 323 (5 %) | 204 (3 %) |

- "No usable reading" is mostly `barrier_temp` (640 cells in the 2023 film, 6.4 km) and `building_front`.
  Of the barrier cells the build has race-day kit in 196 and nothing at all in 126 (computed).
- Harrison rows at low confidence (55 km of row length) are never used; 21 edge rows (793 m, 29.4 to 31 km)
  have the set-back in the confidence column and are dropped (`roadside_survey.csv`, e.g. station 29,456).
- The report should add: share by film and by confidence, the unstated remainder, and the cells where the
  two films disagree.

### 2.2 Are the rows in the right place? (computed)

Survey station minus map station for things the merge does not anchor on (`landmarks.csv`, `placements.csv`):

| Landmark (map station) | 2023 film | Harrison 2025 |
| --- | --- | --- |
| St Ninian's footbridge (418) | +67 | not logged |
| St Ninian's signals (357-405) | +63 to +111 | -11 |
| Quarterbridge pub (1,965) | -31 to -65 | |
| Union Mills bridge (4,142) | 0 | |
| Signals near 5,954-5,993 | -46, -66 | |
| Crosby signals (7,539-7,548) | -21, -26 | |
| Ballig bridge (12,987) | +75 to +145 | |
| Bridge at 20,884 | -15 to -45 | |
| The Raven, Ballaugh (27,535) | 0 | 0 to +28 |
| Ramsey footbridge (37,578) | +32 | +90 |
| Ramsey signals (37,823-37,832) | +57 to +66 | +125 |
| The Swan (38,120) | +44 to +68 | |
| Ramsey footbridge (38,407), signals (38,358) | -3, +8 | -10, 0 |
| Bungalow footbridge (49,743) | -60 | +184 |
| Creg-ny-Baa (55,445), Hillberry (57,798) | 0, +3 | |
| Footbridge (59,157) | -8 to -16 | +6 |
| Signals before the Grandstand (60,482-60,490) | +119 | +60 |

- 2023: median 32 m, 9 of 19 over 45 m. The model follows the map, so the map station is where the object is
  built. **Seen** in the frames: sheet 13080 shows the white bridge wall at Ballig at about 13,090 while the
  model's bridge is at 12,987; sheet 00360 shows St Andrew's church (model: 324) at about 400.
- The merge (`film_survey.py:197-240`) anchors only on `junction_road` openings matched to mapped public
  roads within 60 m. Of 84 such openings in the 2023 film, 37 matched; 47 have no mapped road mouth within
  50 m (median miss 62 m). 75 of the 133 mapped road mouths have no film junction within 40 m.
- Effect (estimate): a wall drawn up to the model's junction mouth, then the film's own gap 30 to 100 m
  later; parapets after the bridge; village walls a house or two out of step. The generator keeps mapped
  mouths clear, so nothing blocks a junction (2.4), but the edge pattern near every landmark is shifted.
- The merge prints its shifts but no log of it is kept in `out/logs`; the residuals above should be printed
  by every merge.

### 2.3 Spot-check against the films

Against `docs/film-2025-harrison.md` (its per-km table) and the 2023 frames:

| Place | Build (survey) | Film | Verdict |
| --- | --- | --- | --- |
| 0-1 km both sides | stone wall 72 % L, stone and garden walls R | walls, cemetery wall, house fronts (log; frames 360-460) | agrees |
| 3-4 km | hedge bank L 79 %, hedge R 81 % | grass bank and hedge L, trees R (log) | agrees |
| 16-17 km R | sod bank 78 % | bank, hedge, grass bank (log) | agrees |
| 29-30 km R | hedge bank 92 % | dense trees, kerbs, stone wall at 29.7 (log) | roughly |
| 41-42 km L | sod bank 51 %, stone wall 34 % | "stone wall and bank, continuous" (log) | agrees |
| 43.2-46.2 km R (Mountain Mile) | wire fence 2 to 4 m from the edge, solid | 2023 frames 44,520-44,620: fence 2 to 3 m out. 2025 log: "nothing stands at the road edge", fence 5 to 15 m back | **wrong for the modern look**: `course.yaml:185` removes the mapped roadside fence there; the survey puts it back |
| 44-46 km L | sod bank 90 %, 83 %, 1.3 m high at 0.2 to 1 m | 2023 frames: a cut hillside rising 3 to 5 m with a fence on the skyline. 2025 log: open moor, fence set back | bank is fair; the fence on top is missing |
| 47.1-47.9 km L (Verandah approach) | open, nothing drawn from the survey | 2023 frames 47,280-47,340: wire fence 3 to 4 m out. Row note: "wire fence behind at 3-5 m" | **fence missing** (unless mapped) |
| 50.8-51.7 km R | open | 2023 frames 51,000-51,040: fence 1 to 3 m down the slope. Row note: "wire fence 3-5 m down slope" | **fence missing** |
| 47.5-48.2 km R | stone wall, 1.2 m at the edge | 2023 row (high): retaining wall about 1 m with bank behind. 2025 log: stone retaining wall to 48.2 | agrees |
| 49-53 km R | open 100 % | open moor, marker posts (log) | agrees, apart from the fences in the notes |

- **Fences recorded only in the notes** (computed): 2023 rows valued open whose notes mention a fence cover
  9.8 km; 487 of those cells (4.9 km: 44-45, 47-53 km) have no fence within 14 m in the build. Another 5.2 km
  of left-side `sod_bank` rows say "fence on top". "Surveyed open" also stops every fallback, so these stay bare.
- **Open moor drawn as walled:** none found beyond the Mountain Mile fence above. 219 cells the survey calls
  open have something within 8 m, 106 of them mapped wire fence (the map wins by design).
- **Walls regulars know that are left open** (computed): the 126 barrier cells with nothing (1.3 km), the
  four bare runs, and the right side opposite the pits (-220 to +90: `pit_rows` blocks both sides,
  `scenery.py:1883`, though the films show a stone wall there).
- Building fronts: of 235 cells where the 2023 film sees a building at the pavement, the model has a
  building within 8 m in 76 (computed; the placement error of 2.2 inflates this).

### 2.4 Bare, open and blocked (seen, build log)

Survey edges wanted 50.6 km L, 49.1 km R; drawn 47.2 and 46.0; blocked by mouths 1.3 and 1.4 km, by mapped
barriers 2.0 and 1.5 km, by the pit 0.1 and 0.2 km. Only 27 cells want an edge and have nothing within 8 m
(22 pit, 5 mouth; computed). So the generator draws what the rows say; the faults above are in the rows and
their placement.

## 3. The survey's other columns: not used yet (seen: `_survey_edges` reads `kind == "edge"` only)

| Column | Rows | What using it would add | Cost or risk |
| --- | --- | --- | --- |
| `opening` | 569 (185 drives, 111 field gates, 84 lanes, 46 car parks, 16 lay-bys, 12 forecourts) | Gaps, gateposts and gates where the film shows them. Now about 280 of the 2023 openings have a continuous edge across them (computed: 114 drives, 72 gates, 45 lanes, 22 roads, 17 car parks), and the rule-made driveways fell 141 to 30, garden gates 80 to 18, cars on drives 50 to 5 because dressing skips lined cells (`dressing.py:261`) | few triangles; gate objects in town add to the object count |
| `side_road` | 199 | What lines each side road (80 open, 59 houses, 34 hedges, 12 walls). Now a random pick per road (`scenery.py:2163-2168`) | none |
| `building` | 760 | Use and look of what the rider sees: 19 pubs, 7 petrol stations, 12 shops, 24 churches and chapels, 6 camp and caravan sites, storeys and colour in the notes. A check on the map's kinds, and a list of fronts the model lacks | needs placement within 10 m first (2.2) |
| `furniture` | 820 (357 signs, 162 poles, 120 lamps, 95 marshal posts, 16 bus shelters, 15 post boxes) | Seen positions in place of rule spacing (the build places 278 lamps and 484 poles by rule) | poles collide: placement matters |
| `trees` | 600 (217 canopy over the road, 196 close, 55 none) | Check on the canopy data: where shade falls on the road, and where the model has trees the film does not | none |
| `edge` values not drawn | `barrier_temp` 6.4 km, `building_front`, `pavement_only` | Race barriers where the film has them (kit in 31 % of those cells now); pavements from the film in place of the building rule (5.1) | |
| `notes` | all | Second line behind the first (fence on a bank), marker posts "every 40 m", painted kerbs | needs a column, not free text |

## 4. Performance (seen in the logs unless marked)

| | v16h | v16j | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2.0 km) | 1,070,371 triangles, 1,143 objects | 1,091,111, **1,167** | 1.5 M, 1,200 |
| Worst view, Low | 889,443, 1,013 | 907,349, 1,036 | |
| Meshes, triangles | 12,263, 8.05 M | 12,550, 8.43 M | |
| Walls, Hedges, Shrubs triangles | 537 k, 146 k, 249 k | 697 k, 234 k, 326 k | |
| Collision | 1,038,320 triangles, about 63 MB | 1,053,154, about 64 MB (predicted) | |
| Textures | 280 files, 248.0 MB | the same | 1 GB |
| GMT folder | 2,776 MB installed (computed) | not complete | |

- **Object count.** 33 spare at 2.0 km; every other 5 km is under 910. In that view: Trees 102, Roofs 72,
  BldBack 62, Buildings 61, Walls 54, FarBuildings 36 (computed from `objects.csv`). Walls come as up to 12
  materials a chunk (a bank and its grass top are two objects). Merging Walls over two chunks, or the bank
  top into the bank, frees about 20 to 27 (estimate). The 1,200 is a guide (v12 ran 234 fps at about 1,200
  on the test PC), but nothing has been measured since.
- **Packed quads** (first exported in v16i, unseen): on the 2,519 files written so far that also exist in
  v16h, 538 MB became 464 MB. Unchanged kinds: Trees 73 %, TreesNear 72 %, BldBack 72 %, Crowds 71 %,
  FarHedges 80 %; FarBuildings 100 % (no saving: check they are meant to stay triangles). Whole-folder size
  and load time: not available until the export ends.
- **Load time**: nothing measured. The cold load rebuilds the collision cache; the predicted size rests on
  one measurement (v11: 3.29 M triangles, 199 MB).
- Frame-rate steps: all four now act at every setting (`perf_profiles.yaml`; review-v16h 4.2 closed).

## 5. Reliability of the new code

### 5.1 Survey edges (`scenery.py:1843-1911`)

| Check (computed from the OBJs) | Result |
| --- | --- |
| Wall or hedge on the carriageway | No face 0.3 m inside the edge (`clear_carriageway` removed none of Walls or Hedges). But 552 cells (5.5 km: R 4.2, L 1.3, mostly 24.7 to 34.3 km) have a hedge bank's foot 0.1 m **inside** the road edge. Cause: set-back "0" puts the hedge centre 0.65 or 0.95 m out and `_wall` gives its bank 0.75 or 1.05 m each way (`:1902-1905`, `:1406`). The collision outline is taken at the foot (6), so the car meets an unseen wall at the edge line |
| Wall on a pavement | 1,041 cells (10.4 km) have a survey edge within 1.7 m of the kerb where the build also lays a pavement (worst: 6-7 km, 0-1 km, 37 km, 59-60 km). The pavement is by rule (buildings nearby, `scenery.py:640-678`); the survey's set-back is from the film. `_survey_edges` never reads `self.pav`; the canopy and log code do (`:1797`, `:1993`) |
| Wall through a building | 113 cells where a building face is nearer the road than the survey edge drawn on that side (23 in Kirk Michael, 9 at Ballaugh, 14 in Ramsey) |
| Double-drawn on mapped barriers | Not found. Survey cells within 8 m of a mapped barrier are skipped (`mark(self.lined ...)`, `:806`). 659 cells have two lines 2.5 m or more apart; the ones sampled are a film edge plus a mapped fence or landmark wall further back, which is real |
| Junction mouths | Kept clear: `junctions()` rows are excluded (`:1883`); 5 cells lost to mouths |
| Pit strip | No survey wall in it. The only wall is the pit wall (5.9 to 6.2 m out, -175 to +45) |
| Folds at hairpins | No wall vertex crosses the road at Ramsey Hairpin or Governor's |

Also: `SURVEY_SETBACK` has no entry for "3" (2 rows fall to 1.0 m) and blank set-backs (225 rows) fall to
1.0 m; wire fences from the survey are drawn 4.0 m out, exactly at `fences_removed_within_m: 4.0`, so the
removal rule cannot catch them.

### 5.2 Pit strip (v16i)

- Strip 4.25 to 18.25 m, -219 to +89 (computed): all 11 pit boxes (13.05 m) and 33 garage spots (15.45 m)
  wholly on `PitLane_*`. Review-v16h 4.1 closed.
- **New:** `Buildings_243_bld_stone` and `_bld_wall` (a mapped building, 2.5 m high) stand at -133 to -128,
  14.8 to 17.6 m out, and are in `collision_replaced.csv`. Team 2 garage spot 0 (-131) is inside; the next
  spot (-126) is 0.23 m clear, the pit box 0.84 m. Walls are kept off the strip (`in_pit_strip`), buildings
  are not. `aiw.py:239` checks the strip's width, not what stands on it. Effect (estimate): one car spawns
  in a building in any session that starts in the garage.
- Still open: `auxspots=8` against two written; four equal `pathtime` values.

### 5.3 Side roads carried on (`scenery.py:484-530`)

- 56 carried on, 380 ribbons, 173,000 m2; vertices reach 294 m from the road (computed).
- **Ground fit beyond the verge strip** (computed, by interpolating the terrain mesh): past 34 m, 14 % of
  ribbon vertices are more than 2 cm under the ground and 8 % more than 10 cm; 4 % float more than 15 cm.
  The terrain there is drawn coarse (flat within 0.3 m) and was built before the side roads. Expect patches
  of a side road to vanish under grass, or hover (estimate).
- **Through buildings** (computed): 39 `Buildings` and 28 `BldBack` objects have vertices on a side road,
  e.g. `BldBack_109` 50 to 74 m off the course at Ballaugh, `BldBack_153` in Ramsey, `Buildings_131` at
  32,535-32,723. Trees and side-road walls avoid buildings and other roads; the ribbon itself does not.
  I could not separate new from old (no v16h OBJs kept).
- The whole 37,046 triangles of side road collide and carry the car, but nothing beside them does past
  32 m: a car that drives up one now has 300 m to fall off the world. 215 of 385 mouths have barriers.

### 5.4 Housekeeping

`CHANGES.md` line 1 says installed (it is not yet); `handoff.md` still describes v16h; no v16i or v16j
section in `windows-findings.md`; `performance.md:28` still quotes v16g.

## 6. Collision: where it stands and how to give Chris what he asked for (11 Dec)

### 6.1 Now (seen in `collision.py`, `rf2_files.py`, `track.yaml:227-244`, `objects.csv`)

| Thing | Collision now | Against the wish |
| --- | --- | --- |
| Walls, hedges, banks within 12 m | Solid: one outline per 250 m chunk (`CollSolid_*`, 242 objects, 162,223 triangles), from the foot to the top of whatever stands within 1.2 m | Solid, yes. But the outline is the foot of a sloped bank, up to 0.8 m nearer the road than the face seen, and a chunk has **one material** (the commonest, `collision.py:164-165`), so a stone wall, a hedge and a tyre wall in one chunk answer alike. `surfaces.yaml` maps them to different stock responses (`twal`, `grdr`, `HayB`), which is lost |
| Buildings | `Buildings` (within 8 m) solid; `BldBack` never (not in `SOLID`) | Open sides (16.6 km surveyed open) can now be left, so a building 8 to 30 m back can be driven through |
| Tyre barriers, boards, bales (`RaceDay`) | Solid within 12 m, in the chunk outline | As above: no softer response |
| Trees | **None** (`Trees*` are not in `SOLID`) | Missing. About 6,000 to 8,000 trunks stand within 8 m of the road edge (estimate from bark vertices; the nearest allowed is 3 m) |
| Wire fences (`fence_wire`, drawn as `Walls`) | **Solid as a wall**: 1,252 cells (12.5 km of side), a quarter of them 4 m or nearer | Opposite of the wish |
| Ground beyond 32 m | **None** (`collision.terrain: false`) | The car cannot go down the slope: it falls through |
| Poles, lamps | Solid as drawn (150 objects, 18,260 triangles) | fine |

Cache: 1,053,154 collision triangles, about 64 MB predicted (60 bytes a triangle, from v11's 199 MB).

### 6.2 How, within the load-time budget (estimates; nothing here is tested)

1. **Response by class, not by chunk.** Write up to three `CollSolid` objects a chunk: hard (stone, render,
   brick, buildings, banks), green (hedges), soft (air fence, bales, sheeted barriers, boards). Same
   triangles, about 250 to 400 more unseen objects. Give each class its own entry in the `.tdf` (the stock
   `terrain.tdf` has `Spring`, `Damper`, `CollFrict` per entry: seen). Take the outline 0.3 m above the foot so it matches the face.
2. **Wire fences: no collision, as a first step.** Leave `fence_wire` out of `collision.py` (`SOLID` is by kind;
   filter by material). The fence stays drawn and the car passes through it. Cost: none; saves a little.
3. **Ground where the car can now leave.** Not the drawn terrain (484,860 triangles; the Mountain part alone
   is 118,135, about +7 MB). Add a coarse unseen `CollTerrain` like `CollVerge`: only on sides with no solid
   edge (survey open or wire fence, about 29 km of side), from 32 m out to about 150 m, 15 to 20 m cells:
   about 25,000 to 40,000 triangles, +2 MB. `HATTarget=True` so the car rides on it.
4. **Trees.** A four-sided trunk prism 3 m high per tree (8 triangles), merged into the chunk's hard outline,
   only for trees not behind a solid edge on their side (open or fenced cells, and trees nearer than the
   edge). Estimate 1,500 to 3,000 trees, 12,000 to 24,000 triangles, +1 to 1.5 MB. All 7,000 within 8 m
   would be about +3.5 MB.
5. **Breaking fences, second step, as a trial.** The stock tracks use `Moveable=True` instances named
   `Cone_`, `Post_`, `sign_` (seen: 39 of 462 instances in `LochDrummond_Long.scn`, 32 in Joesville). Try 20
   fence posts as `Post_` instances at one place on the Mountain Mile, with the wire as an uncollided card,
   and see in the game whether they fall, what the trace says and what it costs. The Mountain has room
   (407 to 416 objects a view). How the game sets their mass is from memory (by name prefix), unverified. Do
   not build 12 km of them before the trial.
6. **Close the leaks:** `BldBack` within reach of an open side joins the hard outline; side-road collision
   stops about 40 m in with an unseen wall across (or at the race barrier).

Total (estimate): about +75,000 triangles, cache about 64 to 70 MB; with every tree, about 75 MB. Cold load a
few seconds longer; warm load should not change measurably. Measure the cache and both loads on the first build that has it.

## 7. Open items from earlier reviews

| Item | Status in v16j |
| --- | --- |
| v16h 1: nothing seen in the game | **open, ten builds** |
| v16h 2: pit strip and `.aiw` disagree | **closed** (computed), with the new building fault (5.2) |
| v16h 3: frame-rate steps inert at Max | **closed** (seen) |
| v16h 4: whole road on an unseen shader; mouths, pit lane, car parks on the old one | open |
| v16h: packed quads | built, unseen; saving 15 to 28 % on files so far (4) |
| v16h: `auxspots`, `pathtime`; `performance.md:28`; boards without collision; Braddan run length | open |
| v16h plan 6 to 9: one albedo with tints, rig profile, panels from films, `.rfcmp` | open |
| v14 5: green road cause | open (no true-colour reading since) |
| v14 6: PBR | partly (seven tarmacs, unseen) |
| v14 7: shadows | in the files, unseen |
| v14 8: measure load time and frame rate | **open** |
| v14 9: fewer, smaller files | partly (packed quads built) |
| v14 10: terrain levels | partly |
| v14 12: road width | partly (film majority, 23 measured) |
| v14 14: road cross-section | open |
| v14 15: trees (translucent leaves, third level) | open |
| v14 1-4, 11, 13, 16 | closed |
| Run 12 realism list: hedges as flat boxes; plain buildings | hedges: 861 on banks (535 in v16h), 4,505 bank-top clumps; buildings unchanged |

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the course possible,
at pass/fail frame rate and load time.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate, load time and looks unproven** | Ten builds unseen. Last measurement v12 with 9 AI. Road shader, shadows, packed quads, pit and timing, and now 93 km of new edges: none seen. 33 objects spare at 2.0 km | 1, 4, 7 |
| 2 | **Roadside edges: right kind, wrong place** | One film in practice; rows 30 to 120 m off at landmarks; no year rule (Mountain Mile fence back); fences behind banks and verges not drawn (4.9 km and 5.2 km); race-barrier stretches blank (1.3 km); hillside drawn as a free-standing bank | 2 |
| 3 | **Edges against the rest of the model** | 10.4 km on pavements; 113 cells through buildings; about 280 drives and gates walled over; bank feet 0.1 m in the road for 5.5 km; a building on the pit strip | 5 |
| 4 | **Collision** | Wire fences solid; no trees; no ground past 32 m; one response per chunk; outline at the bank foot; buildings past 8 m hollow | 6 |
| 5 | **Buildings, furniture, openings, side roads from the films** | 2,948 survey rows unused. Building fronts the film sees are matched by a model building in a third of cells; lamps, poles, gates by rule; side-road sides random; side roads sink into coarse ground and cross buildings | 3, 5.3 |
| 6 | **The road's look; start, pits, AI** | As review-v16h ranks 2 and 3: unseen shader, mouths on another shader, no sector time, no AI stop seen, `auxspots` | 7 |
| 7 | **Road geometry, vegetation, bumps, Real Road** | As review-v16h ranks 4, 6, 7: widths by film majority, tree items, `lateral_quads: 4`, no `.rrbin` | 7 |
| 8 | **Packaging and docs** | No `.rfcmp`; `CHANGES.md`, handoff and findings behind the build | 5.4 |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive what is installed, then v16j | `TestBed.exe`, `docs/windows-findings.md` | Review-v16h's card (race start, road look, second-load time, fps at 2 km, Glen Helen, Ramsey). Then install v16j and look at edges at St Ninian's, Ballig, Kirk Michael, the Mountain Mile, the Verandah; garage start for team 2 | Figures and stills in the findings; `.cbash` size; cold and warm load | S | none |
| 2 | Place the survey on landmarks, and let the newer film speak | `tools/film_survey.py` (`cmd_merge`), `data/roadside_survey.csv` | Anchor on footbridges, bridges, signals, named buildings (`landmarks.csv`, `placements.csv`) as well as junctions; print the residual table of 2.2 on every merge and keep the log. Where the 2025 film at medium or high confidence disagrees with 2023, take 2025 for things that change (fences, barriers), and list the cells. Fix the 21 shifted rows | Median residual under 15 m, none over 40 m; Mountain Mile right side open at the edge; merge log in `out/logs` | M | none |
| 3 | Make the edge fit the model | `pipeline/scenery.py:1843-1911`, `:1397-1410`; `pipeline/aiw.py:239` | Foot of every edge at least 0.15 m outside the road edge; where the survey's set-back is under the pavement width, the film wins (narrow or drop the pavement there); skip cells where a building stands nearer the road; cut a gap with gateposts at each `opening` row; no building on the pit strip, and `aiw.py` fails if a spot's car is within 0.5 m of a solid; survey edges on the right opposite the pits | The checks of 5.1 and 5.2 return zero; driveways and gates counted in the log | M | small (objects in town: do item 5 first) |
| 4 | Collision as Chris asked | `pipeline/collision.py`, `pipeline/rf2_files.py:357-416`, `pipeline/tdf.py`, `config/track.yaml` `collision`, `config/surfaces.yaml` | Section 6.2 steps 1 to 4 and 6 in one build; step 5 as a 20-post trial | Triangle count and predicted cache in the log (target under 75 MB); in the game: through a wire fence and down the slope at 44.5 km R without falling through; stopped by a tree, a hedge and a wall; softer off a sheeted barrier; cold and warm load timed | M | cache +5 to 11 MB |
| 5 | Head-room on objects | `config/course.yaml:183` (`chunk_merge`), `pipeline/scenery.py` `_wall` | Walls merged over two chunks, bank top in the bank's object | 2.0 km view under 1,150 objects in `draw_budget.csv` | S | lowers |
| 6 | Survey the second line and the permanent edge | `docs/film-survey.md`, the survey rows | Columns for what stands behind the first edge (fence on a bank, fence across a verge) and what is behind a race barrier; redo 41 to 55 km and the 640 barrier cells from the frames already in `work/`; hillside cuttings as a slope in the ground, not a free-standing bank | Fences at 47.1-47.9 L and 50.8-51.7 R present (uncollided); the four bare runs closed; coverage report gains "by film", "by confidence", "films disagree" | M | few triangles |
| 7 | Use the other columns | `pipeline/scenery.py`, `dressing.py`, `street_furniture.py` | After item 2: side-road sides from `side_road`; race barriers from `barrier_temp`; lamps, poles, bus shelters, marshal posts from `furniture`; building use and missing fronts from `building`; `trees` as a check on the canopy | Each kind's "from film / from map / by rule" share in the build log, as for edges | M | objects: watch 2.0 km |
| 8 | Side roads that sit on the ground | `pipeline/scenery.py:2195-2209`, `pipeline/build_track.py:1050-1063` | Keep terrain fine under side roads (or drape the ribbon on the drawn mesh); stop a ribbon at a building; collision for the first 40 m only | Ribbon within 2 cm of the ground for 99 % of vertices; no building vertex on a ribbon | S | none |
| 9 | Carried over | as review-v16h plan 4, 6, 7, 9 | Road shader decision from item 1; one albedo with tints; rig profile; `.rfcmp` and timed load; `auxspots`, `pathtime`; docs | as review-v16h | M | lowers |

**Order.** 1 first: it is the only item that can close rank 1, and items 2 to 4 should be judged in the game,
not on paper. Then 2 and 3 together (one survey merge, one build), 5 in the same build, 4 in the next. **Not
next:** more survey columns into the generator (item 7) before the rows are placed within 15 m; an eleventh
unseen build stacked on ten.
