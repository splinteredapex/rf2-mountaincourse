# Independent review of build v16k

Written 11 Dec 2026 by a review session (Fable 5.2; read-only, this file is its only output). Nothing was
built, run in the game or in Blender, committed or pushed. Follows `review-v16j.md`.

**v16k has not been seen in the game, and neither has any build since v15.1 (10 Dec 21:35): eleven unseen
builds.** Every in-game claim below is an **estimate**. **v16k is not installed**: the first export failed on
the flag material (section 4), the second was started at about 15:25 and `out/logs/export_v16k.log` held
only its header at 15:29. ModDev still holds v16j. No GMT folder size or load time exists for v16k.

Read: `CLAUDE.md`, `docs/handoff.md`, `review-v16j.md`, `build/lap/CHANGES.md`, `docs/model-makeovers.md`;
`build_v16k.log`, `build_v16j.log`, `export_v16k.log`; all 30 OBJs of `build/lap` and of
`out/backup/build_lap_v16j` (both measured with the same scripts, so v16j figures here can differ a little
from those in review-v16j); `objects.csv`, `draw_budget.csv`, `edge_coverage.csv`, `placements.csv`,
`collision_replaced.csv`, the `.scn` and `.aiw`; `pipeline/collision.py`, `rf2_files.py`, `flags.py`,
`street_furniture.py`, `landmark_models.py`, `scenery.py` (`_survey_edges`, `_air_fence`), `build_track.py`
(far terrain); `windows/export_gmt.py`; `config/track.yaml`, `course.yaml`, `surfaces.yaml`, `crowds.yaml`;
`data/roadside_survey.csv`; the Studio-397 GMT add-on installed for Blender 3.6 (its compiled files, read
without running them); one survey sheet of the 2023 onboard in `work/` (viewed only, nothing copied).

Words: **seen** = read in a file, log, the add-on or a film frame; **computed** = worked out here from the
build's files (scripts not kept); **estimate** = my judgement. Stations are metres from station 0; a 10 m
stretch of one side is a "cell" (6,080 a side). "From the edge" means beyond the road edge.

## 1. Summary, most important first

1. **The new ground band sits 0.5 m below the verge collision all round the lap** (computed on 11,891
   cross-sections; cause seen: `course.yaml:128` `sink_m: 0.5`, `build_track.py:1043`). `CollGround` is a copy
   of the drawn terrain, which is tucked under the corridor. At the outer end of the verge collision (32 m)
   there is a ledge: median 0.50 m, over 1 m on 474 sections, up to 8.1 m (15.4-15.7 km, 39.2 km). No gap in
   plan and no hole. Going out, the car drops off the ledge. Coming back, it meets the underside of the verge
   sheet, and at about 20 m from the edge the ground band ends under the verge. Estimate: a car that has left
   the verge cannot drive back, and may be thrown or dropped through. Not what "fall down the mountain" needs.
2. **Flags: the first export failed, as the add-on's code says it must** (seen). The exporter builds the
   frame list from `Animation_Frame_Sequence` and never reads `Animation_Frame_Count`; an empty sequence
   raises an error with nothing to catch it. Fixed in `export_gmt.py:205-207` ("0,1,...,11") and re-exporting.
   Type and sub-type are right (`"2"` Texture, `"1"` Cycle: seen in the add-on). Still unproven in rF2: the
   frame file naming, the unit of the frequency, and that every flag will wave in step.
3. **Review-v16j's edge-fit findings are mostly fixed** (computed, v16j -> v16k): bank foot inside the road
   edge 552 -> 6 cells; edge standing in a pavement 1,302 -> 464 cells; building between road and edge
   126 -> 74 cells; 2023 openings walled across 193 -> 76 of 288; Mountain Mile roadside fence 170 -> 0 cells;
   the building on the pit strip is gone. Edge within 8 m: left 87.9 -> 90.6 %, right 83.6 -> 87.6 %.
4. **The larger half of review-v16j is untouched**: `data/roadside_survey.csv` has not changed (seen: last
   commit `0b10ec5`, before v16j). Still one film in practice (2023: 93 and 94 % of cells), rows still a
   median 32 m off at landmarks, no merge log, fences "on top" of 5.2 km of left-side bank not drawn.
5. **Traffic signal backboards are in the wrong kind** (seen and computed). `rect()` defaults to
   `Buildings` (`landmark_models.py:21,42`), so all 28 backboards and white borders are `Buildings_*_bld_wall`
   faces, not `Furniture`. They then become unseen collision slabs 0.6 m wide, 0.16 to 0.67 m from the road
   edge. 22 hang at 2.0 to 3.3 m above the road; 4 reach the ground (stations 104, 114, 60,482, 60,490, the
   start straight). The pole and housing themselves have no collision.
6. **Trunk posts are sound in the main** (computed): 10,098 posts, none on the carriageway (one touches the
   edge line at 39,425 L), none within 3.6 m of the centre line. But 40 stand on junction-mouth tarmac, 5 on
   the pit strip's far end (stations 65 to 94), and 9,235 of the 10,098 are behind a wall or hedge the car
   cannot pass (110,000 triangles, about 6.7 MB of cache, for nothing).
7. **Wire fences pass through on 13.4 km of side** (computed), 77 % of it between 45 and 55 km. Behind them
   the ground band reaches 150 m and then stops: beyond it the car falls out of the world. 351 building
   objects within 40 m of the road still have no collision (8 fence cells have one within 40 m behind).
8. **Per-chunk single response is still there** (seen, `collision.py:184`): 215 of 235 solid chunks mix two or
   more response classes among their drawn objects, yet each answers as one material.
9. **Objects: 1,140 of 1,200 at 2.0 km, 60 spare** (seen; v16j 33). Walls objects 1,203 -> 771. Next worst
   view 896. Collision 1.33 M triangles in 2,699 objects, cache about 81 MB predicted (v16j 64).
10. **`CHANGES.md` says "installing into ModDev" and that flags are set "by `export_gmt.py`"**; say that the
    first export failed and v16j is still installed until the second ends.

## 2. Review-v16j's findings, one by one

All figures computed here from the OBJs of both builds unless marked.

| v16j finding | v16j | v16k | Verdict |
| --- | --- | --- | --- |
| 1. Edge coverage (wall, hedge, bank or fence within 8 m) | L 87.9 %, R 83.6 % | L 90.6 %, R 87.6 % | better |
| 2. One film, not two | 2023 93-94 % | the same (data unchanged) | **not fixed** |
| 3. Rows 32 m (median) off at landmarks; merge anchors on junctions only | | `tools/film_survey.py` and the rows unchanged; no merge log in `out/logs` | **not fixed** |
| 4a. Mountain Mile R (43.2-46.2 km): wire fence 4 m or nearer | 170 cells | 0 | **fixed** (`scenery.py:2040-2042`) |
| 4b. Fences named only in the notes | 47.1-47.9 L: 40 of 80 cells fenced; 50.8-51.7 R: 77 of 90; 47-53 km: L 197, R 420 of 600 | 78 of 80; 89 of 90; L 322, R 537 | **fixed where the row is open_* ** (27 rows, `:1988-1992`) |
| 4c. Fence on top of the left-side sod bank (5.2 km) | none at 44-45 km L | none | not fixed (the rule reads only open rows) |
| 4d. Hillside drawn as a free-standing bank | | unchanged | not fixed |
| 5a. Edge standing in a pavement (solid edge nearer than 1.95 m in a cell with a pavement) | 1,302 cells | 464 | **partly**. Left: stone wall 169, building-family walls 146, hedge bank 53, hedge 29. Worst km: 0, 38, 6, 1, 2, 23. Mapped walls, landmark walls and house front walls are not covered by the fix |
| 5b. Building between the road edge and the edge drawn | 126 cells | 74 | **partly** (worst: km 10, 23, 0, 31, 38). The build says 926 m skipped (`survey_behind_building_m`) |
| 5c. 2023 openings (medium or high) with a solid edge across the middle | 193 of 288 | 76 of 288 (drives 41, gates 14, roads 11) | **mostly fixed**; build: 1.5 km of gaps. No gateposts or gates in the gaps; driveways still 30, garden gates 19 |
| 5d. Bank or hedge foot inside the road edge | 552 cells | 6 (all left) | **fixed** |
| 6. Building on the pit strip | `Buildings_243` at -133..-128 | nothing on the strip but the pit wall | **fixed** (`buildings_off_pit_strip: 1`). `aiw.py` still does not check for solids at spots |
| 7. Objects at 2.0 km | 1,167 | 1,140 | **fixed for now** (Walls merged over two chunks) |
| 8. Collision as asked | | section 3 | built; one serious fault, four leaks |
| 9. `CHANGES.md` ahead of the install | | again (v16k not installed) | repeated |

Bare runs over 100 m, independent measure (no wall, hedge, fence, building or race kit within 8 m): left
14 -> 9 (1.9 km), right 21 -> 11 (3.9 km). The right's longest are now the Mountain Mile (43,790-45,050,
45,060-45,890), bare by decision. On the Mile's right side a wire fence is within 14 m on 33 of 300 cells,
so the set-back fence the 2025 film log describes (5 to 15 m back) is mostly absent (not measured past 14 m).

## 3. Collision

### 3.1 What v16k does (seen)

| Asked (Chris, 11 Dec) | v16k | Evidence |
| --- | --- | --- |
| Wire fences give way | `fence_wire` objects get no collision anywhere | `collision.py:148-157`; 42,272 faces; 1,336 cells (13.4 km of side) within 12 m of the edge, 971 of them within 4.3 m (computed) |
| Car can go down the mountain | `CollGround_*`: every drawn terrain triangle with a vertex within 150 m, 142,569 triangles, 202 objects, `CollTarget=True HATTarget=True`, not drawn | `collision.py:270-303`, `.scn` line 20651 |
| Trees solid | six-sided post, 3.3 m high, round each bark cluster within 12 m: 10,098 posts, 121,176 triangles, 188 objects, material `coll_tree` (wall response) | `collision.py:225-252`; radius median 0.39 m, 0.13 to 0.80 (computed) |
| Walls, hedges, buildings, barriers solid | as v16j: one outline per chunk | 235 objects, 177,692 triangles |

### 3.2 The ground band against the verge (computed; cause seen)

Sampled every 10 m of the lap, both sides, every 0.5 m from the edge to 45 m, then to 165 m.

- **Plan: no hole.** Every sample from the road edge to 150 m has collision ground under it, apart from
  2,155 and 2,198 samples at km 0 and 60 where the drawn verge still collides (3 chunks have no `CollVerge`).
- **Height: a ledge everywhere.** At the outer end of the verge collision the ground band is lower by a
  median 0.50 m (90th percentile 0.53, 99th 4.4 left and 3.2 right, maximum 8.1 left at 15,620 and 7.8
  right at 15,630). Over 1 m: 234 sections left, 240 right. Over 2 m: 199 and 135. Smaller than 0.3 m: 1 a
  side. On the Mountain (40-56 km) it is a steady 0.50 m, never over 0.6.
- **Overlap.** The band starts under the verge a median 20.5 m from the edge and runs 0.5 m (or more)
  beneath it to 32 m. Two collision sheets, one over the other, for 11 m.
- **Cause.** `far_terrain.sink_m: 0.5` tucks the drawn terrain under the corridor so it never shows through
  (`build_track.py:1043`, `:1077-1080`), and where the corridor is banked or graded the true ground is metres
  lower. Right for drawing, wrong for collision copied from it.
- **Effect (estimate).** Outward: a 0.5 m drop, harmless for a car, a crash for a bike. Inward: the car is
  under a one-sided sheet 0.5 m up. rFactor 2 may lift it onto the verge, hold it under, or throw it; at about
  20 m from the edge the band ends and the car is under the verge with nothing below. At 15.4-15.7 km the car
  goes over a 6 to 8 m unseen cliff 32 m from the road.
- **Outer end.** At 150 to 170 m, 23 % of samples have no ground: the band stops and the car falls for ever.
- **Water.** 12 `CollGround` objects are `water`, which `surfaces.yaml:67` treats as grass: the car drives
  across rivers. Five fence cells (1.1, 41-42 km) have water within 40 m behind them.

Fix (estimate, small): build `CollGround` from the terrain grid **before** the sink and the lowering
(`GZ` at `build_track.py:1042`), cut at the corridor edge, and stitch its inner row to the outer row of
`CollVerge` (same vertices); or simpler, extend `CollVerge` outward with one strip that ramps from the verge
edge down to the band over 3 to 5 m and drop band triangles inside the corridor. Add an unseen wall, or a
shallow bowl, at the 150 m end. Check: the three figures above (ledge under 0.05 m, no overlap, no open end).

### 3.3 Trunk posts (computed)

- Nearest face to the road edge: 1 post under 0 m (39,425 L, -0.01 m), 2 under 0.5 m, 85 under 1 m, 526
  under 2 m, 1,221 under 3 m. Most of the nearest are 32.7 to 34.3 km right (Lezayre). **Seen** in the 2023
  film at 33,960-34,060: trees stand in and behind a tall hedge at the right edge, and 1.5 to 3 m back on
  the left, so trunks that close are true to the film there.
- On a pavement (face within 2 m in a pavement cell): 5. Centre on junction-mouth tarmac (`road_side`): 40,
  3 to 5 m from the edge (e.g. 1,536 L, 1,713 L, 5,978 R, 7,514-7,524 R, 15,800 L, 21,219 R). These trees
  were drawn on the mouth tarmac before; now they are solid. On a side-road ribbon: 1. On the pit strip:
  5 (stations 65 to 94, 14.0 to 15.7 m left of the centre), past the last pit waypoint, so no AI path meets them.
- AI: no post within 3.6 m of a centre-line waypoint; none within 6 m of a grid, pit or garage position.
- **Waste:** 9,235 posts stand behind a wall or hedge in their own cell (the car is stopped first). Only 863
  are the first thing the car would meet; 2 of those are within 2 m of the edge. Review-v16j 6.2 step 4
  proposed exactly this filter. Keeping only the 863 saves about 110,000 triangles (about 6.7 MB) and 100 or
  more unseen objects.
- `TreesNear` has no bark objects (191 objects, 0 bark), so trunks come from `Trees` alone: the two levels
  share positions (estimate; not checked tree by tree).
- Tree positions come from canopy data, not from the films: a solid post is an estimate of where a trunk is.

### 3.4 Where a pass-through fence should stop the car (computed)

- By 5 km band, fence cells within 12 m: 0-5 km 6, 15-20 19, 20-25 22, 35-40 67, 40-45 125, **45-50 483,
  50-55 540**, 55-60 45. So 77 % is on the Mountain, as intended; about 2.9 km of side is lowland field fence.
- A building with no collision within 40 m behind the fence: 8 cells (31 km: 4, 58 km: 2, 3 km, 37 km).
- Overall, 351 `Buildings` and `BldBack` objects whose nearest vertex is within 40 m of the edge have no
  collision. Review-v16j 6.2 step 6 (buildings in reach of an open side join the hard outline; side-road
  collision stops 40 m in) was **not done**: all 37,046 side-road triangles still collide and nothing stops a car 300 m up one.
- No fence was found in front of a drop into a river other than the five cells above. Bridges keep their
  drawn collision.

### 3.5 Response by class (seen)

`collision.py:176-184` still writes one `CollSolid` per chunk with the commonest material. Of 235 chunks,
215 hold drawn objects of two or more response classes (79 barrier and wall; 72 barrier, grass and wall; 26
with air fence too). Their materials: hedge 91, bank 47, stone wall 40, yellow barrier 15, air fence 8. So a
sheeted barrier or air fence answers as a hedge or stone wall in most chunks. The outline is still taken at
the bank foot. Review-v16j 6.2 step 1: **not done**.

### 3.6 Cache and load (seen; prediction)

| | v16j | v16k |
| --- | --- | --- |
| Collision triangles | 1,053,154 | 1,332,368 |
| Collision objects | 2,316 | 2,699 |
| Predicted cache | 64 MB | 81 MB (one calibration point: v11, 3.29 M triangles, 199 MB) |

The cold load rebuilds the cache and will be longer; the warm load reads 17 MB more. With posts cut to the
863 that matter, the total is about 1.22 M triangles and 74 MB. Nothing measured: time both loads on the
first installed build.

## 4. Flags

### 4.1 Against the add-on (seen in its compiled code, Blender 3.6, `io_rf2_gmt_release`)

| Field | `export_gmt.py` writes | Add-on | Verdict |
| --- | --- | --- | --- |
| `Animation` | `"2"` | items: 0 LERP, 1 None, **2 Texture**, 3 Texture Event, 4 Texture Skip, 5 SkyBox, 7 Video | right |
| `Animation_Sub_Type` | `"1"` | 0 LERP, **1 Cycle**, 2 One Shot, 3 Pendulum, 4 Transient, 6 Event, 257 Cycle Skip 0 | right |
| `Animation_Frame_Count` | 12 | shown in the panel; **never read by the exporter** | harmless |
| `Animation_Frame_Sequence` | first try: not set (default `''`); now `"0,1,...,11"` | the exporter writes the count and the frame numbers from this string. Empty gives `int('')`, an error; the call chain has no handler, so the whole file's export stops. `a-b` ranges step the wrong way and give no frames | first export failed for this reason; **fixed** (`export_gmt.py:205-207`) |
| `Animation_Frequency` | 12.0 | written as a float; unit not stated. The add-on's own reset writes 0.5 | **unknown**: 12 may be frames a second or cycles a second |

Material: `flag_anim`, cut-out on the bump shader, base map `flag_anim00.dds`, frames `flag_anim00..11.dds`
(seen in `build/lap/textures`, 0.7 MB each, 8.4 MB), 51 `Crowds` objects, 716 triangles, in every scenery
file but s13.

### 4.2 What could still stop it (estimate)

1. **Frame naming.** That the game finds frame N by replacing the trailing two digits of the base map's name
   is the rFactor 1 convention as I remember it; not verified for rF2 or for DDS. If wrong: a still flag
   (frame 0), or a missing-texture error in the trace.
2. **Frequency unit.** If cycles a second, 12 is a blur; if the game ignores it, still. Knob: `flags.anim_fps`.
3. **All flags in step.** One material, one clock: every flag on the lap shows the same frame. Rows of
   flags at the Grandstand will wave as one. Two or three materials with different phase would hide it, at
   one object a chunk each.
4. **The card is still a flat card**: seen edge-on it is a line; lighting is drawn in, so it does not
   follow the sun.
5. Packaging: all 12 frames must reach the `.mas`; `read_manifest` copies every DDS, so ModDev is fine.

Fallback (seen): `flags.animated: false` in `config/crowds.yaml` restores the still card. If the game shows
only frame 0, that frame is already a lit, rippled flag, better than the old flat one.

Check in the game: one look at the Grandstand flags; then the trace for `flag_anim`.

## 5. Traffic signals and air fences (computed from the OBJs)

### 5.1 Signals

- 28 placed (`placements.csv`; `CHANGES.md` says 45), at St Ninian's, 0.9 km, 5.9, 6.4, 7.5, 12.2 km,
  Ramsey and before the Grandstand. All 28 found in `Furniture`: 3.42 m high (0.2 m in the ground), 276
  triangles each in `Furniture` (7,728 in all) plus 12 in `Buildings`. Heads 1.02 m along the road in total,
  housing 0.32 m wide: one head facing each way along the road, as coded.
- Pole centre 0.50 to 0.80 m from the road edge (median 0.75); none under 0.3 m.
- **Backboards in `Buildings`** (summary 5): seen at all 28. Besides the collision slabs, the backboard
  follows the Buildings' draw distance and atlas (`bld_wall`), not the furniture's, so head and board can
  appear at different distances. Fix: pass `kind=KIND` in the six `rect()` calls
  (`street_furniture.py:113-117`).
- Lit aspect: green on both faces of every pole (`SIGNAL_LIT`). The lens is a flat coloured disc in the
  furniture atlas, not emissive: it will not glow in shade or at dusk (estimate). On closed roads the
  signals may be dark or bagged; the code marks "lit" as estimated. Worth one look at a film frame.
- A head facing each way on every pole is right for a crossing, generous for a junction (estimate).
- No collision on poles or housings (no `Furniture` object collides).

### 5.2 Air fences

- 3,128 m, 50,924 triangles, all in `RaceDay` (v16j RaceDay 112,684 triangles, v16k 153,836): 16.3
  triangles a metre against the 14 quoted. 76 objects; none inside the road edge (nearest 0.26 m).
- Section: 1.90 m from foot to top over a 3 m run (95th percentile 2.03; includes ground slope and the
  0.2 m skirt), 0.88 m wide at the bulge. Tall for an air fence (about 1.2 to 1.5 m in the films, from
  memory): check `h` in the race-day table against a frame.
- Collision: the outline of the bulged shape, and usually not the air-fence response (3.5).

## 6. Performance (seen in the logs unless marked)

| | v16j | v16k | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2.0 km) | 1,091,111 triangles, 1,167 objects | 1,095,051, **1,140** | 1.5 M, 1,200 |
| Worst view, Low | 907,349, 1,036 | 917,031, 1,009 | |
| Next worst by objects | 905 (41 km) | 896 (40-45 km), 869 (35-40) | |
| Meshes, triangles | 12,550, 8.43 M | 12,543, 8.76 M | |
| Walls objects (lap) | 1,203 | 771 | |
| Collision | 1,053,154 triangles, 2,316 objects, 64 MB | 1,332,368, 2,699, 81 MB (predicted) | |
| Textures | 248 MB | 257 MB (295 DDS) | 1 GB |
| GMT folder | 2.5 GB installed (handoff) | **not available** (export running) | |

- 60 objects spare at 2.0 km. Fixing the signal backboards and cutting the posts changes nothing drawn.
- The 383 extra collision objects are not drawn but are 383 more files to open; with the triangle growth
  this is the build's main load-time risk. Unmeasured.
- Frame rate, load time: nothing measured since v12.

## 7. Film coverage (CLAUDE.md rule)

Build's report (seen, `build_v16k.log` line 3, `edge_coverage.csv`):

| Share of each side | Left | Right |
| --- | --- | --- |
| Edge from the map | 4.8 % | 3.6 % |
| Edge from the film survey | 79.7 % (v16j 77.6) | 78.7 % (75.7) |
| Canopy rule | 0.1 % | 0.1 % |
| Old roadside log | 0.7 % | 0.2 % |
| Film says open | 7.8 % (11.5) | 8.3 % (15.8) |
| Not stated: mouths, pit, film openings, removed fences, short bare runs | 6.9 % | 9.1 % |
| Bare runs over 100 m | 3 (0.4 km) | 6 (1.6 km) |

Bare runs (seen): R 43,790-44,629, 43,322-43,518, 43,532-43,719, 46,008-46,169, 43,180-43,313 (all the
Mountain Mile, by decision), R 32,533-32,649, L 5,910-6,059, L 9,320-9,459, L 59,855-59,959 (the four of
v16j: race barriers in the 2023 film, permanent edge never logged).

- By film and confidence: as review-v16j 2.1 (2023 high 54 and 71 %, medium 37 and 24 %; Harrison 2 %),
  because the rows are the same. The report still does not print it, nor the remainder, nor disagreements.
- "Film open" fell by 3.7 and 7.5 points because 27 open rows with a fence in their notes are now fences.
- Checked against the films: the Mountain Mile right side now matches the 2025 log at the edge (nothing
  stands there); 47.1-47.9 km L and 50.8-51.7 km R now have the fences the 2023 frames show (review-v16j
  2.3); Lezayre 33.96-34.06 km (seen, 2023 sheet): tall hedge with trees at the right edge, trees and a low
  bank on the left, as built. Placement at landmarks: not re-measured, since neither rows nor model moved.

## 8. Open items from earlier reviews

| Item | Status in v16k |
| --- | --- |
| Nothing seen in the game | **open, eleven builds** |
| v16j 2: place the survey on landmarks; let the 2025 film speak; 21 shifted rows; merge log | open |
| v16j 3: edge fit | mostly done (section 2); pavements 464 cells, buildings 74, no gateposts, `aiw.py` check |
| v16j 4: collision | wire, trees, ground built; response by class, bank-foot outline, hollow buildings, side-road stop, breakable-post trial open; new: ledge, signal slabs |
| v16j 5: object head-room | done |
| v16j 6: second line and permanent edge behind barriers; hillside as slope | open (notes-fences done for open rows) |
| v16j 7: other survey columns (side roads, furniture, buildings, trees, race barriers) | open |
| v16j 8: side roads sink into coarse ground, cross buildings | open |
| v16h: road shader unseen; mouths and pit lane on the old shader; `auxspots=8` against fewer written; equal `pathtime`; `performance.md:28` | open (`auxspots=8`, four equal `pathtime` seen in the v16k `.aiw`) |
| v16h plan: one albedo with tints, rig profile, `.rfcmp` | open |
| v14: green road cause, load and frame rate measured, cross-section, tree items | open |
| Makeovers (`docs/model-makeovers.md`) | 3, 4, 7 built in v16k; 1 (spectators), 2 (hedges), 5, 6 and the rest open |

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the course possible,
at pass/fail frame rate and load time.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Unproven in the game** | Eleven builds unseen; v16k not installed. Frame rate last measured on v12; load never timed with this collision set (81 MB predicted). Road shader, shadows, packed quads, pits, timing, 96 km of film edges, flags: none seen | 1, 6 |
| 2 | **Leaving the road** | 0.5 m ledge at 32 m all round, up to 8 m; band under the verge; open end at 150 m; 351 hollow buildings; side roads open for 300 m; rivers drive as grass | 3.2, 3.4 |
| 3 | **Roadside edges: right kind, wrong place** | One film; rows 30 to 120 m off at landmarks; no permanent edge behind race barriers; fences on banks; hillside as a bank; Mountain Mile set-back fence | 2, 7 |
| 4 | **Collision feel** | One response per chunk (215 of 235 mixed); outline at the bank foot; signal slabs at the road edge; 40 solid trees on junction tarmac; trunk positions from canopy data | 3.3, 3.5, 5.1 |
| 5 | **Edges against the model** | 464 cells in pavements; 74 behind buildings; 76 openings walled; gaps without gates or posts | 2 |
| 6 | **Models** | Spectators (37,266 flat cards), hedges as slabs, vehicles, building fronts; flags in step and flat; signals not emissive; air fence height | 4, 5, makeovers |
| 7 | **Buildings, furniture, side roads from the films** | 2,948 survey rows unused; furniture by rule; side-road sides random | v16j 3 |
| 8 | **Road look, start, pits, AI; geometry, vegetation, Real Road** | As review-v16j ranks 6 and 7 | 8 |
| 9 | **Packaging and docs** | No `.rfcmp`; `CHANGES.md` says installing; no v16i-k findings sections | 1 |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive it | `TestBed.exe`, `docs/windows-findings.md` | When the export ends: install, time cold and warm load, note the `.cbash` size; fps at 2 km, Glen Helen, Ramsey. Then: through a Mountain fence at 47.3 km L and back up to the road; a tree; a hedge; a sheeted barrier; the Grandstand flags; a signal at St Ninian's | Figures and stills in the findings; trace free of `flag_anim` errors | S | none |
| 2 | Ground band that meets the verge | `pipeline/build_track.py:1020-1100`, `pipeline/collision.py:270-303` | Band from the grid before the sink, cut at the corridor edge and stitched to `CollVerge`'s outer row (or a ramp strip); no triangles under the verge; unseen wall or bowl at 150 m; water not drivable (own surface or left out) | Section 3.2's measures: ledge under 0.05 m on every section, no overlap, no open end; print them in the build log | S-M | none |
| 3 | Collision tidy | `pipeline/collision.py`, `pipeline/street_furniture.py:113-117`, `pipeline/tdf.py`, `config/surfaces.yaml` | Backboards to `Furniture`; posts only where no solid edge stands between tree and road; no post on mouth or pit tarmac (move the tree, since it is drawn there too); up to three `CollSolid` a chunk by response class; outline 0.3 m above the foot; buildings within reach of an open or fenced side solid; side-road collision ends 40 m in | Posts under 1,500; no collision face within 0.3 m of the edge below 2 m at a signal; mixed chunks 0; cache prediction under 75 MB | M | lowers cache |
| 4 | Place the survey on landmarks; newer film wins for things that change | `tools/film_survey.py`, `data/roadside_survey.csv` | Review-v16j plan item 2 unchanged: anchors on bridges, footbridges, signals, named buildings; residual table printed and logged each merge; 2025 over 2023 for fences and barriers; fix the 21 shifted rows | Median residual under 15 m, none over 40 m; merge log in `out/logs`; coverage report gains "by film", "by confidence", "films disagree", and the unstated remainder | M | none |
| 5 | Finish the edge fit | `pipeline/scenery.py` (`_survey_edges`, mapped walls, front walls) | Pavement rule for mapped and front walls too; building test on the wall's whole width; gateposts and a gate in each film gap; fence on top where the bank row says so; permanent edge behind the 640 barrier cells | Section 2 measures: pavement cells under 50, building cells under 10, openings walled under 20; four old bare runs closed | M | few objects in town (60 spare) |
| 6 | Flags and signals, second pass | `pipeline/flags.py`, `crowds.py`, `street_furniture.py` | After item 1 shows the animation works: two or three phase-shifted flag materials; bent flag mesh; signal state from a film frame (lit, dark or bagged), lens bright in shade | Seen in the game | S | +1 to 2 objects a chunk |
| 7 | Models Chris named | `pipeline/crowds.py`, `scenery.py` `_wall` | Spectators, then hedges (makeover list 1 and 2), inside existing kinds | Stills against film frames; worst view stays under 1.2 M triangles | M | triangles |
| 8 | Carried over | as review-v16j plan 6 to 9 | Second line in the survey; other survey columns after item 4; side roads on the ground; shader decision, rig profile, `.rfcmp`, `auxspots`, docs | as review-v16j | M | lowers |

**Order.** 1 as soon as the export ends: it is still the only item that closes rank 1, and it tells whether
items 2, 3 and 6 are needed as written. 2 and 3 in the next build (both are small and both touch what Chris
asked for by name). Then 4 and 5 together. **Not next:** more models or survey columns before the car can
leave and rejoin the road cleanly, and a twelfth unseen build stacked on eleven.
