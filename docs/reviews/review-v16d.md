# Independent review of build v16d

Written 11 Dec 2026 by a review session (Fable 5.2; read-only, this file is its only output). Nothing was
built, run in the game, committed or pushed. `reference-files/` was not opened. It follows
`docs/reviews/review-v16a.md` and does not repeat it.

**v16d has not been seen in the game, and its install was still running when this was written** (07:26:
`out/logs/build_mod_v16d.log` at about 3,600 of 12,247 meshes, no error line so far). Every statement about
how v16d looks, starts, times or runs is an estimate until it is driven.

Read: `CLAUDE.md`; `build/lap/CHANGES.md`, `build_info.yaml`, the CSV logs, `track_gates.obj`, the `.aiw`,
`.scn`, `.gdb`; `out/logs/build_v16d.log`; `out/review_v16a/lap/` (the v16a snapshot, for comparison);
`docs/windows-findings.md` ("v16b", "11 Dec: films against the build"); `docs/handoff.md`; the four film
logs; `docs/performance.md`; `pipeline/aiw.py`, `build_track.py`, `dressing.py`, `signs.py`,
`landmarks.py`; `config/`. Sources for reality: the four film logs (Fable, 11 Dec) and through them the
official TT onboards and "TT Explained" film; no web page was read for this review.

Words: **seen** = read in a file or log; **computed** = worked out here from the build's files (scripts
not kept); **estimate** = my judgement; **film** = as logged in `docs/film-*.md`.

## 1. Summary

1. **The start-line move is arithmetically clean in the `.aiw`** (computed, section 2.1). Waypoint 0 lies
   0.00 m from the centre of `xfinish`; the 12,158 lap waypoints close on themselves; scores rise without a
   break; the sector changes fall on the two sector gates; the 32 grid spots are 10.0 to 149.2 m behind the
   line. No off-by-one or wrap error found.
2. **New start risk: the grid now straddles the pit-entry gate.** `xpitin` did not move (station -180, now
   30 m before the line) and its inner end is exactly on the left road edge (0.00 m beyond it). 27 of the
   32 grid cars now start behind that plane and pass its end at 2.4 m (left column, car centre). In v16a
   no grid car passed it. A wheel over the left edge at the start is a pit entry (section 2.1).
3. **Two small bugs from the move** (`pipeline/aiw.py`): `wp_reverb` is looked up by score, not station, so
   every reverb zone is now 150 m out (line 424); `ai_line.csv` stations run 60,642 to 121,430 instead of
   wrapping (line 290; `course_notes.py` reads it).
4. **Width sections and kink smoothing have no steps or seams** (computed, 2.2): the widest change at a
   section end is 2 cm per metre of road; solids at the road edge are unchanged in number. AI apex speed
   at the six kinks rose 9 to 46 km/h, most at 20.9 km (150 to 196 km/h): feel that one first.
5. **The tarmac colour change is right in direction and small in size** (2.3): at most 7 of 255 on one
   channel. It cannot by itself cure a scene described as overexposed and yellow-green (estimate). And the
   sRGB mark on the road albedo (commit `6c517f7`, 07:21) missed v16d's textures (built 07:17, seen:
   `smc_road_asphalt_Albr.dds` is still plain DXT5), so review-v16a risk 2.1 a is still live in this install.
6. **Dressing: `CHANGES.md` overstates the corner boards** (2.4). Three runs were built: Guthrie's (red),
   Creg-ny-Baa (black), Signpost (red). None at Quarterbridge, Braddan, Ramsey Hairpin or Governor's; no
   `board_blue` object exists. Flag panels: 39 of 41, still none in the first 4.8 km.
7. **Budgets are met on paper** (seen): worst view 1.07 M triangles and 1,139 objects at Full (61 objects
   spare), textures 214 of 256 MB, 12,247 meshes (v16a 13,487). **Still nothing measured since v12.**
8. **Mile boards in v16d stand 150 m past each true mile** (seen: `signs.csv` rows at 1,609, 3,217 ...
   from station 0). Fixed in `d80edfc` for the next build.

## 2. The risks, checked

### 2.1 Start line 150 m back

Seen: `config/course.yaml:190` `finish_m: -150`; `build_info.yaml` `finish_m: 60642.5`, splits 15,300.1 and
38,166.3 (stations); `aiw.py:224-226` `org`, `idx()`; `:291` splits; `:324` grid; `:432-436` `score()`.

| Check (computed from the built `.aiw` and `track_gates.obj`) | Result | Verdict |
| --- | --- | --- |
| Waypoint 0 against `xfinish` | 0.00 m from the gate centre; gate 68.5 m wide, 10 m below to 15 m above the road; path crosses it 34.25 m from each end, between wp 12,157 and 0 | right |
| Chain and pointers | previous/next correct on all 12,158; no pointer out of range; 33 third pointers (32 grid lead-ins and the pit entry), all on different waypoints | right |
| Scores | wp 0 `(2, 60792.45)`, wp 1 `5.0`, last `60787.5`; strictly rising | right, as stock |
| Sectors | header 15,450.1 and 38,316.3; sector index changes at wp 3,090 (15,450.6) and 7,663 (38,316.6); `xsector1/2` cross the path between wp 3,089/3,090 and 7,662/7,663 | right |
| Grid | 10.0 to 149.2 m behind the finish plane; waypoints 0.075 m above `[GRID]`; scores 60,782.5 down to 60,643.0 | right |
| Pit lane path | crosses `xpitin` 3.1 m in from its inner end, `xfinish` 25.9 m in from its left end, `xpitout` 3.1 m in; lane scores wrap 60,787.5, 60,792.4, 5.0 | right |
| Pit boxes | box 0 is 10 m before the line (score 60,782.5), boxes 1 to 10 after it (8 to 170 m) | allowed; untested |
| Gates and other road | no other part of the course within 150 m of any gate | right |
| `.scn` / `.gdb` | five gates `Render=False`, `TIMING` / `PITSTOP` as v16a; `.gdb` 60.792 km | unchanged |

What did **not** move, and what follows (seen in `build_track.py:1159-1160`, `course.yaml:194`):

- The pit strip is still station -220 to +90, so against the line it is now **70 m before to 240 m
  after** (was 220 before to 90 after). `xpitin` is 30 m before the line, `xpitout` 200 m after it (was 180
  before and 50 after). The longer run from the line to `xpitout` is, if anything, safer: the reference
  mod cured a "no timing" fault by moving its pit-exit gate away from the finish (findings, 10 Dec).
- **The grid now reaches back past the pit entry.** Grid rows are at stations -160 to -299; the pit taper
  opens at -220 and `xpitin` stands at -180. Computed: spots 6 to 32 start behind the `xpitin` plane and
  pass its inner end at 2.4 m (left column) or 6.0 m (right column), measured to the car's centre. The
  gate's inner end is at 4.25 m from the centre line, which is the left road edge exactly (width 8.5 m).
  About 1.4 m of clear tarmac separates a left-column car's flank from a `PITSTOP` gate, with the taper's
  extra tarmac inviting a move left. If a car clips it: estimate, the game treats it as in the pit lane
  (speed limit, "Speeding in pitlane", lap not started at the line). In v16a this could not happen at a
  start.
  **Fix (generator):** start the pit gates at the pit-wall line, not the road edge: in
  `build_track.py` `gate(..., out_side=away)` add an inset of `pits.wall_gap_m` (2.1 m), or move `xpitin`
  to the start of the pit wall (station -160). **Test:** a 32-car race start; watch for any AI given a pit
  speed penalty or "DNF" in the first 200 m.
- `wp_reverb` (`aiw.py:424`): `rev_at(score[1])` passes distance from the line to a table keyed by station.
  Computed: the written values match the table at `score` to 0.0002 and at the true station only to 0.12.
  Fix: pass the station (`np.mod(score[1] + org, lap)` or the station itself).
- `ai_line.csv` (`aiw.py:290`): write `np.mod(stations[i], lap)`.
- `aiw.py:229` comment says the pit is "relative to the start line"; it is relative to station 0. The
  code is consistent with the mesh; only the comment is wrong.
- Global probe and `STATIC01` are still at station 0 (seen: `.scn`, (1280.00, 83.01, -8024.66)), now 150 m
  past the line. Review-v16a asked for an open stretch; still not done.
- Camera "Grandstand" (`config/cameras.yaml:26`) is keyed to the pace note at station 0 and covers 260 m
  before it, so it still sees the new line (estimate).

Against the films (film; `docs/film-2025-harrison.md` 2a, stations there counted from the launch point):

| Item | Film, metres after the launch | v16d, metres after the line | Verdict |
| --- | --- | --- | --- |
| Grandstand | 30 to 90, tower at 70 to 90 | centroid +56 (`landmarks.csv` 60,698), tower at the far end | agrees |
| Black two-storey cabin, right | +40 | Timekeepers' box +36 (60,679, right) | agrees, **by accident**: `landmarks.yaml:62` says "just before the timing line" with `station_ref: 60640`, but reference stations run about 46 m behind built ones here, so it landed after the line. Keep the place; correct the comment so nobody "fixes" it |
| LED screen, right | 60 to 80, level with the tower | +100 (`track.yaml` `big_screen.station_m: -50`; it was -90 = +60 before commit `79710bd`) | 20 to 40 m late; `-80` puts it at +70 |
| Second tall dark-blue structure, right | 130 to 150 | none | missing |
| Pit lane seen, left; pit exit | 130 to 170; exit about 170 | lane to +200, taper to +240 | plausible (estimate) |

Still unseen in the game since the gates were fixed on 10 Dec: any sector time, lap time or results file
with `point=` lines. The move adds a second unknown on top of that one. First test of v16d must be the
race start and a timed first sector, before anything about looks.

### 2.2 Width by stretch and the six smoothed kinks

**Width** (seen: `course.yaml:71-75`, `build_track.py:76-92`; computed from `centreline.csv`).

- Built widths: 5.03 to 8.50 m; 28.6 km at the 7.3 m class width, 15.9 km at 6.6, 11.5 km at 6.7, 0.85 km
  at 8.5. Section ends are eased by a 30 m Gaussian (`width_blend_m: 60`): 60,300 reads 8.00, 60,400 8.50;
  450 reads 7.89, 600 7.30; 22,500 7.01; 41,000 6.91; 56,800 6.98. Largest change at any section end is
  0.02 m per metre (each edge 1 cm per mesh row). **No step, no seam.** The steepest width change on the
  lap is still Governor's Bridge (0.04 m/m, as before).
- Measured rows still blend on top (23 used). One visible result: at Greeba the road swells to 8.0 m at
  9,000 exactly where the 6.7 m section begins (rows at 8,932 and 8,995 read 8.05 and 7.99 m, sd 0.48,
  "auto"; their neighbours at 8,788 and 9,048 read 6.76 and 6.80). A 1.3 m bulge over 500 m from two
  frames is more likely noise than road (estimate). Lower `max_width_sd_m` to 0.45 or drop the two rows.
- Solids against the edge (computed from `near_edge_m`, v16a against v16d): walls within 0.3 m of the edge
  63 and 64; buildings inside the edge 16 and 15; hedges none nearer than 0.3 m in both. Walls, hedges and
  verges follow the edge; the 8.5 m road on Glencrutchery Road cleared nothing but one furniture item
  (`carriageway_cleared.csv`: `Furniture_243`, 60,546).
- AI line: never nearer than 1.0 m to an edge; narrowest half-width 2.52 m (computed from `ai_line.csv`).
- Open from review-v16a 2.1: the road details map assumes a 7 m road, so wheel tracks squeeze to 6.6 m and
  spread to 8.5 m. Not visible until the details map is switched on.
- Confidence: each film's scale is 6 to 20 % (film). The three numbers are a majority vote, not a
  measurement. One tape or map measurement on the Mountain Mile would turn all three into data.

**Kinks** (seen: `course.yaml:79-85`, `build_track.py:282-302`; computed).

| Map station | Tightest 5 m radius now | 25 m radius there | AI apex speed v16a to v16d |
| --- | --- | --- | --- |
| 9,313 | 81 m | 95 m | 156 to 165 km/h |
| 20,910 | 77 m | 97 m | **150 to 196 km/h** |
| 27,494 Ballaugh Bridge approach | 62 m | 75 m | 98 to 107 km/h |
| 33,029 Kerrowmoar | 66 m (was 31) | 78 m | 112 to 138 km/h |
| 38,569 | 64 m | 74 m | 116 to 126 km/h |
| 51,769 before Windy | 96 m | 113 m | 183 to 192 km/h |

- The blend is a smoothstep weight to zero at `half_m`, on a 0.25 m line, before corner easing and loop
  closure: continuous in position and heading by construction. No seam is possible at the ends (seen in
  the code; the radius profile shows none).
- The line now leaves the map by up to 2.45 m at these places, against `centreline_tolerance_m: 0.5`
  everywhere else. That is the decision taken, but nothing checked the new line against imagery, so
  whether 2.45 m moved towards the real road or away from it is unknown. The 2016 film supports only
  Kerrowmoar (flat at 109 mph and more). 20.9 km gained the most speed on the least evidence.
- Mapped scenery did not collide with the moved road: nothing but tree cards was cleared from the
  carriageway within 80 m of any of the six (seen in `carriageway_cleared.csv`), bar one sign at 38,561.
- Same test finds four more places where the 5 m radius is under half the 25 m radius: 12,222 (50 m inside
  278 m), 38,111 (82 inside 1,543), 59,816 and 60,021 (Governor's Bridge, real), 1,974 (Quarterbridge,
  real). 12,222 and 38,111 are worth a look by the driver.
- Lap 60,792.5 m; the AI estimate is 19:16.8 (v16a 19:16.5): faster kinks and narrower roads cancel.
- Still open from v16a: `lap_length` and scores are plan distance (60,792.5); the 3D sum of the waypoints
  is 60,831.5 m (computed), which is what the game reported on 10 Dec (60,833.4 for the older line).

### 2.3 Tarmac colour against "the road is green"

Seen: commit `2e64807`; `docs/film-2026-explained.md` section 3.

| Material | Before | v16d | Film |
| --- | --- | --- | --- |
| `road_asphalt` | 92, 92, 90 | 91, 93, 96 | neutral to slightly cool; blue at or above green |
| `tarmac_shaded` | 80, 82, 77 | 77, 80, 84 | shade 48, 52, 53 |
| `tarmac_worn` | 78, 78, 77 | 77, 78, 81 | colour fine; wants patches, not a tone |

- The change follows the film and removes the one measurable green in the palette (shaded tarmac had
  green 5 above blue). It is right to make and costs nothing.
- Size: blue minus green moved by 5 to 9 of 255. On screen that is a few per cent of hue. The complaint on
  8 and 10 Dec was a road that looked green and a scene that looked overexposed and yellow-green, with
  textures already measured neutral (findings, Run 14). **Estimate: this is a contributing cause at most.**
  The larger suspects are unchanged and unseen: scene lighting from the game (v15), the probe added in
  v15.1 and still beside the Grandstand, road reflection set to 0, and the PBR road material of v16a.
- 59 % of the road (`road_asphalt`) takes its colour through the PBR albedo. In this install that file is
  still DXT5 without a colour-space mark (seen: header of `build/lap/textures/smc_road_asphalt_Albr.dds`;
  textures copied at line 44 of the install log, before `6c517f7`). If the game reads it as linear the
  road is about three times too bright, which would swamp a 7-point hue change. Reinstall the textures
  with `--skip-gmt` after the mesh export finishes, then judge the colour.
- The same commit made grass yellower (`tint_mul` blue 0.8; moor 0.72), also per the film. If the scene
  still has a yellow-green cast from the light, yellower grass beside the road will add to the impression
  by contrast and bounce (estimate). Judge road and grass in one HDR-off still with a white line in frame;
  the white line tells light from material.
- Not done from the film table: fresh resurfacing as a darker bluish tone (68, 72, 76), old Mountain
  surface paler, heather as its own dark material, `line_yellow` less orange.

### 2.4 The new dressing

Budget first (seen: `draw_budget.csv`, `objects.csv`): `RaceDay` is 677 objects and 113,484 triangles
(v16a 633 and 116,350); `Signs` 181 and 9,130. The whole lap is 12,247 meshes and 8.05 M triangles (v16a
13,487 and 8.42 M). The new items cost nothing that matters.

| Item | Built (seen in `dressing_items.csv`, `objects.csv`) | Film | Verdict |
| --- | --- | --- | --- |
| Sheeted block barriers for logged bales | `air_fence_blue` 23 objects, 6,081 triangles, in 19 chunks; `air_fence_white` 4; no `straw`, `bale_white` or `bale_orange` object left | blue sheet over a block barrier 1.2 m high, 30 to 40 m runs at Ballagarey exit (6,020 R) and Greeba Castle exit (9,560 R); no loose bales anywhere | kind and colour agree. Rows logged "white bales", "red-white bales", "orange-wrapped" all come out blue or white now; the film has blue and a white face with a yellow band (43,310 R, 44,060 R). Positions are from the older log, not this film |
| Corner boards at slow corners | 3 runs: Guthrie's 43,065 red, Creg-ny-Baa 55,445 black, Signpost 58,889 red. `board_blue`: 0 objects | red at Quarterbridge and the Hairpin, blue at Braddan and Governor's, black at the Creg; Signpost and the Gooseneck have low black blocks with white tops; nothing of the kind logged at Guthrie's | **1 of 5 intended placed; 2 placed where the film shows something else.** The rule (`dressing.py:565-591`) needs a radius under 45 m, a lined outside edge and no block; four of the five named corners fail it silently. `CHANGES.md` should not claim them |
| Pole pads | 486 red-white sleeves on telegraph poles within 4 m | pads on lamp posts and wall ends, red or black sponsor vinyl, in Douglas (630 to 2,290) | none on the Mountain (correct); 486 is many for open country (estimate); the film shows them mostly on town lamp posts |
| Corner and mile boards | orange-red body, navy bands; 15 corner boards, 37 mile boards | five corner boards seen, design as built; mile boards not identified | design agrees; mile boards 150 m late in v16d (fixed), look unseen |
| LED screen | 1, right, +100 m after the line | 60 to 80 m | 2.1 |
| Marker posts | 77, both sides, 43,066 to 46,165, every 80 m a side | right side seen, 45,100 to 45,900, every 60 to 120 m; same posts at 50,300 to 50,500 and 53,000 to 53,300 | agrees on the Mile; left side and the start at 43,066 estimated; the two later stretches missing |
| Flag panels | 39 of 41; gaps under 3.1 km from Ballahutchin (4,840) to Governor's (59,837); **none from 59,837 round to 4,840 (5.8 km)**: Grandstand, Bray Hill, Quarterbridge, Braddan, Union Mills | one seen 290 m before the Creg (55,160 R), post on the verge, foot 2.5 m up | review-v16a item partly closed. Ours at the Creg is at the corner (55,444 L), not before it on the right. Print the corners that failed, as asked before |
| Painted kerbs | 16 black-and-white, 2 red-and-white (`kerb_paint_m` 3,619) | black-and-white at corners; red-and-white at Douglas Road Corner and Kate's | agrees (not checked row by row) |

## 3. Review-v16a findings: closed, partly, open

| v16a finding | Status in v16d | Evidence |
| --- | --- | --- |
| Albedo not marked sRGB (2.1 a) | **open in this install**, closed in code | `6c517f7` after the texture build; header read |
| JSON may not change the shader (b); vertex colours and no Deform flag with four effects on (c); DXT1 normal (d); 2048 `Aos` (e) | open | `materials.yaml` `vcol: 0.08`, `pbr.road.effects` all four; `n_tarmac.dds` DXT1; `smc_tarmac_Aos.dds` 2048 |
| Install wipes Material Editor edits | **closed** | `windows/build_mod.py:100-110` backs them up to `out/backup/materials_*` |
| No `REFLECTEDENV`; probe and `STATIC01` beside the Grandstand | open | `.scn` |
| Object budget | **closed on paper** | 1,139 of 1,200 at Full |
| Flag panels 24 of 41, two gaps | partly | 39; first 4.8 km still empty |
| Road-age thinning from the shared stream; seals into fresh stretches | **closed** | `8fd1840`; not re-verified item by item |
| Fresh surface only lacks repairs | open | no colour change in `track.yaml` `road_age` |
| Board band corners | superseded by the film design | `9fdf54f` |
| Railings row 43,400 to 43,600 on the Mountain Mile | open | `roadside_reference.csv:287` still there |
| Marker posts on the Mile | **closed** (estimated spacing) | 77 posts |
| "MD's" board, Fan Park stand, `year_seen`, foam barrier kind | open | not in `config/` or `data/` |
| Nothing measured since v12 | **open, and worse**: v16a, b, c, d are four unseen builds | handoff |
| Timed sector or lap unseen | open, plus the line move | 2.1 |
| `lap_length` 39 m short of 3D; garage spot on the pit box; 1.8 m grid-branch widths; four equal `pathtime`s; "empty block crashes" comment | open | computed 60,831.5; `GarPos` 1 equals `PitPos`; `aiw.py:327` |
| Mountain heights | open (anchor checked, profile not) | findings "v16b" |
| Road width (v15 item 10) | partly | three film sections; still 23 measured rows |
| Terrain share of the view | partly | flat cells coarse beyond 60 m; terrain still 300,699 of 1,070,165 triangles at 2,000 m |
| Stale handoff section | open | `docs/handoff.md:33` still says "last updated 8 Dec", "Current build: v15.1" |

## 4. What to check in the first v16d drive, in order

1. **Race start with 32 cars, then a timed sector 1** (15.45 km): all AI leave; none penalised or retired
   in the first 200 m; a sector time shows; quit from the menu and look for `point=` lines.
2. **Road at the line, HDR off, one still with a white line in frame**: brightness, then hue. If pale,
   reinstall textures (sRGB mark) before judging colour.
3. **Frame rate and load time**: as review-v16a section 5 item 4. Unchanged and still first in importance.
4. **20.9 km and Kerrowmoar (33.0 km)** at speed: does the bend feel like the film, and is the join to the
   old line invisible.
5. **Width**: Glencrutchery Road at 8.5 m against the pit wall; the Mountain at 6.6 m; the bulge at 9.0 km.

## Delta to the north star

Ranked by how far each holds the course back from "the most realistic rFactor 2 model of the TT Mountain
Course, at pass/fail frame rate and load time".

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | Last measurement is v12 (234 fps), before shadows, probe, PBR, hulls. Four builds stacked unseen. Rigs' graphics cards unknown. Pass/fail cannot be judged | handoff; section 3 |
| 2 | **Race start and timing unproven on this line** | No sector or lap time ever seen; the line, grid and pit relation all changed in v16d; grid beside a `PITSTOP` gate | 2.1 |
| 3 | **Look of the road and the light** | Green/yellow cast undiagnosed in the game; albedo unmarked in this install; one PBR material, 41 % of the road and everything else on old shaders; probe at the Grandstand; no wet road, no Real Road | 2.3; section 3 |
| 4 | **Road geometry confidence** | Widths by film majority (6 to 20 % scale); six kinks moved up to 2.45 m without imagery; 23 measured widths for 60.8 km; camber by rule; Mountain profile unchecked | 2.2 |
| 5 | **Era dressing accuracy** | Corner boards 1 of 5 and two misplaced; flag panels absent from the first 4.8 km; LED screen late; second start structure, "MD's", Fan Park, fresh-surface tone missing; bale colours flattened to blue | 2.4 |
| 6 | **AI and file hygiene** | `lap_length` 39 m short; reverb 150 m out; `ai_line.csv` unwrapped; garage on pit box; one line for four paths | 2.1 |
| 7 | **Placement between anchors, buildings, vegetation, bumps** | Unchanged from review-v16a ranks 8 to 10 | review-v16a |
| 8 | **Packaging and docs** | No `.rfcmp`; stale handoff section; `CHANGES.md` claims boards that were not built | section 3; 2.4 |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive v16d: start, sector, colour, fps, load | `windows/race_test.py`, `docs/windows-findings.md`, `docs/performance.md` | Section 4, one item per drive. Record load time cold and warm, fps median and 1 % low at 2,000, 15,000, 38,750, 55,500 m at shadows Low, Medium, Max. Set a load-time pass mark | A table in the findings; `point=` lines in a results file | S | none |
| 2 | Pit gates clear of the grid | `pipeline/build_track.py` (`gate(... out_side=away)`), `config/track.yaml` (`timing.gate`, new `pit_inset_m: 2.1`) | Start `xpitin` and `xpitout` at the pit-wall line, or move `xpitin` to station -160 where the wall begins | Gate inner end 2 m beyond the road edge in `track_gates.obj`; 32-car start with no pit penalty | S | none |
| 3 | sRGB albedo into the install | `windows/build_mod.py --skip-gmt` | Rebuild textures at `6c517f7` and reinstall maps and JSON only | DDS header DX10, DXGI 72 or 78; road brightness against Loch Drummond in a still | S | none |
| 4 | `.aiw` fixes | `pipeline/aiw.py` | Line 424 reverb by station; line 290 wrap; 3D running distance for `wp_score`, `lap_length` and the `.gdb`; garage spots 2 m off the pit box; correct comments at 229 and 327 | Game track length equals `lap_length` within 1 m; reverb table matches by station | S | none |
| 5 | Corner boards and panels as the film | `config/dressing.yaml` (`slow_corner_bales`: per-corner `station_m`, `side`, `length_m`, `colour` list in place of the radius rule; `flag_panels`), `pipeline/dressing.py` | Place red at Quarterbridge and the Hairpin, blue at Braddan and Governor's, black at the Creg; low black-and-white blocks at Signpost and the Gooseneck; drop Guthrie's. Panels: include the start to Union Mills, print failures, put the Creg panel 290 m before on the right | `dressing_items.csv`: 5 runs with the right colours, 41 panels, no gap over 3 km | S | none |
| 6 | Start area as the film | `config/track.yaml` (`grandstand.big_screen.station_m: -80`; a second structure at about station -10, right, 8 m high), `config/landmarks.yaml` (Timekeepers' box comment: "36 m after the line, as the 2025 film") | As listed; mark station estimated | Stills against the film at 0:14 to 0:18 | S | none |
| 7 | Width and kinks as data | `data/road_width.csv`, `config/course.yaml` (`max_width_sd_m: 0.45`, `width_sections`), `pipeline/video_measure.py` | One tape or map-scaled width on the Mountain Mile and one on the A3 to fix the films' scale; overlay the six smoothed bends and 12,222, 38,111 on imagery; note seen or estimated per kink | A note per section and kink in the findings; no bulge at 9.0 km | M | none |
| 8 | Probe, reflections, Real Road meshes, rest of the road in PBR | as review-v16a plan items 4, 5, 6 | Unchanged; after item 1 shows what the road material does | As review-v16a | M | small to medium: measure |
| 9 | Colour follow-through | `config/materials.yaml`, `config/track.yaml` (`road_age` fresh tone) | Fresh stretches 68, 72, 76; paler old Mountain surface only if it reads dark; heather material | Stills at the Gooseneck and the Mountain against the 2026 film | S | none |
| 10 | Fewer files, terrain levels, heights, `.rfcmp`, docs | as review-v16a items 9, 10, 13, 14, 15 | Unchanged; remove the stale handoff section; correct `CHANGES.md` on corner boards | As review-v16a | M each | lowers |

**Order.** 1 first, with 3 as soon as the mesh export ends (it needs no export). 2 and 4 are small and
belong in the next layout-only install; if the start in item 1 already fails, do 2 before any other test.
5 and 6 ride on the next scenery build with the mile-board fix. 7 before any further road-shape change.
8 only after the road has been seen.

**What not to do next.** No further change to the line, the widths or the start area until v16d has
started a race and timed a sector: three road decisions and a line move are in one unseen build, and a
fault now could belong to any of them.
