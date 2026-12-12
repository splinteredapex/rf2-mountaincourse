# Independent review of build v16e

Written 11 Dec 2026 by a review session (Fable 5.2; read-only, this file is its only output). Nothing was
built, run in the game, committed or pushed. `reference-files/` was not opened. Follows `review-v16d.md`.

**v16e has not been seen in the game; its install was still exporting meshes at 08:13** (no error line so
far in `out/logs/build_mod_v16e.log`). How v16e looks, starts, times or runs is an **estimate** until driven.

Read: `CLAUDE.md`; `build/lap/CHANGES.md`, `track_gates.obj`, the `.aiw`, `.scn`, the CSV logs, `textures/`;
`out/logs/build_v16e.log`; `docs/handoff.md`, `docs/performance.md`, `docs/windows-findings.md` (Run 12,
v16a onwards); the four film logs; `git diff b383d13..7009f21`; `pipeline/aiw.py`, `build_track.py`,
`textures.py`, `materials_json.py`, `dressing.py`, `scenery.py`; `config/`. Sources for reality: the film
logs (Fable, 11 Dec) and through them the official TT onboards and "TT Explained"; no web page was read.

Words: **seen** = read in a file or log; **computed** = worked out here from the build's files (scripts not
kept); **estimate** = my judgement; **film** = as logged in `docs/film-*.md`.

Not in v16e: commit `070f3f1` (08:11, flag panels) and an uncommitted `pipeline/aiw.py` change (3D lap
length), both made by the owning session after the build (07:54 to 08:06).

## 1. Summary

1. **Pit gates: the grid problem is cured, and the cure has thinned the pit path's margin.** Each pit gate
   now starts 6.35 m from the centre line (2.10 m beyond the road edge). No grid slot is nearer than 5.2 m
   and the racing line passes 6.1 m away. But **the AI pit path crosses each gate only 1.0 m in from its
   inner end** (was 3.1 m), and the pit wall does not begin until 20 m after `xpitin` (2.1).
2. **The sRGB header is valid** (computed, 2.2): DX10, DXGI 78, 2D, 12 mips, data length exact. Only one
   of 268 files is marked, and that is right for now. New thing to look for: a brightness step where the
   marked PBR road meets the seven unmarked tarmacs.
3. **AI crest cap: no change at Ballaugh Bridge or Ballacrye** (computed, 2.3): the cap is not what limits
   speed there. Eight other crests are 12 to 39 km/h faster; four of them carry side load on 26 to 34 % of
   the car's weight: 17.49, 20.31 (top of Barregarrow), 21.26 and 36.47 km.
4. **Corner boards: four runs built, colours as the film, but three are on the wrong side or too short**
   (2.4). The film puts the Creg's black banners and the Signpost blocks on the inside (right); ours are on
   the outside (left). Governor's blue run is about 9 m long on one side; the film has both sides.
5. **Round bales, stand and screen are plausible** (2.4): Gooseneck four on the outside as the film; the
   screen is 70 m after the line (film 60 to 80); the Creg stand sits 80 m before the pub.
6. **Flag panels in v16e are as v16d**: 39, none from 59,837 round to 4,840, none at 55,160. Fixed in
   code after the build (`070f3f1`).
7. **Budgets unchanged and still unmeasured** (seen): worst view 1,070,153 triangles and 1,139 objects at
   2,000 m, 61 objects spare; textures 215 MB; 12,251 meshes, of which 4,656 cast shadows. Against the
   only measurement (v12) the rigs' 90 fps is in doubt at Quarterbridge (estimate, 2.5).

## 2. The five checks

### 2.1 Pit gates at the pit wall

Seen: `build_track.py:1119-1120, 1130-1135` (`pit_inset`, default `pits.wall_gap_m` 2.1). Computed from
`track_gates.obj`, `centreline.csv` and the `.aiw`.

| Check | v16d | v16e | Verdict |
| --- | --- | --- | --- |
| Gate inner end, from the centre line | 4.25 m (the road edge) | 6.35 m at both gates; gates 36.9 m long, 10 m below to 15 m above | as intended |
| `xpitin`, `xpitout` stations | 60,612.5 and 50.0 | the same: 30 m before and 200 m after the line | unchanged |
| Nearest grid slot to `xpitin` | 2.4 m sideways | slot 5 (left column, 2 m behind the plane): 5.19 m; left column 4.55 m sideways, right 8.15 m | **closed** |
| Racing line to either pit gate | | FASTEST 6.1 m sideways, LEFT path 4.6 m, RIGHT 7.6 m | right |
| AI pit path through `xpitin`, `xpitout` | 3.1 m in from the inner end | **1.03 m and 0.97 m in** | thin |
| Pit lane path through `xfinish` | 25.9 m from its left end | the same | right |

- **Why 1.0 m.** The lane's own waypoints run from station 60,617.5 to 45.0 (`aiw.py:234`), 5 m inside
  each gate. So the gates are crossed on the two 40 m diagonal links between road and lane (main waypoint
  12,145 to the lane's first; the lane's last to main waypoint 47), 7.3 m from the centre line; the lane
  proper is at 8.35 m. Estimate: an AI car that cuts the diagonal by a metre enters the pits with no
  pit-in, or leaves with no pit-out. Nothing in the files says which point of the car the game tests.
- **The open 20 m.** The pit wall runs from station -160 to -10 (`track.yaml:304`, `scenery.py:407-410`);
  `xpitin` stands at -180. A driver who crosses the plane within 2.1 m of the road edge and then turns
  into the lane before the wall is in the pits with no pit-in (estimate).
- **The AI's escape corridor still overlaps the gate.** `wp_dwidth` is 7.25 m each side there (seen,
  waypoint 12,152; `drivable_beyond_edge_m: 3.0`); the gate begins at 6.35 m. An AI car swerving left at
  the start may still cross a `PITSTOP` plane: 0.9 m of overlap, against 3.0 m in v16d.
- **Fix (generator, small).** Put the gates on the parallel part of the lane: `xpitin` at `start_m +
  taper_m + 10`, `xpitout` at `start_m + length_m - taper_m - 10` (`build_track.py:1163-1164`): 2.0 m of
  path either side, the whole 4 m lane covered. Start the pit wall before `xpitin` (`pit_wall.from_m:
  -190`). Cap the left `wp_dwidth` at half-width plus the wall gap beside the pit strip (`aiw.py`,
  `beside_pit`). **Test:** one AI pit stop in a short race; the trace shows its pit-in and pit-out.

### 2.2 Road albedo as BC3 UNORM_SRGB

Seen: `textures.py:71-101` (`write_dds`), `:600-607`; `config/materials.yaml:56`. Computed: every header
in `build/lap/textures` parsed.

| Field of `smc_road_asphalt_Albr.dds` | Value | Verdict |
| --- | --- | --- |
| Magic, header size, flags | `DDS `, 124, 0xA1007 (caps, height, width, pixel format, mip count, linear size) | valid |
| Size, mips, pitch | 2048 x 2048, 12 of 12, 4,194,304 (top level's bytes) | valid |
| Pixel format; caps | size 32, flags 0x4 (FourCC), `DX10`; 0x401008 (texture, complex, mipmap) | valid |
| DX10 block | format 78 (BC3_UNORM_SRGB), dimension 3 (2D), misc 0, array 1, misc2 0 | valid |
| Data | 5,592,432 bytes after a 148-byte header, as 12 levels of BC3 need | exact |
| Against the A/B file | `out/ab/smc_road_asphalt_Albr_plain.dds`: `DXT5`, the same blocks byte for byte | a clean A/B |

- All 268 files have sound headers and exact data lengths: 232 DXT5, 35 DXT1, 1 DX10.
- **Left unmarked, rightly:** `smc_tarmac_Aos` (specular 0.52, occlusion), `n_tarmac` (normal),
  `smc_road_Rdt`, `_Gr`, `_Bwm`, `_Mdm` (masks). These are data, not colour.
- **Left unmarked, undecided:** `smc_road_asphalt_Ova` (overlay). It is colour centred on mid-grey
  (mean 127, 127, 127) with a roughness change in alpha (`materials_json.py:175-180`). Unmarked is right
  if the shader uses it as a multiplier about 0.5; marked, its neutral point would fall to 0.21. The
  overlay is not switched on (`maps: [albedo, normal, aospec]`), so it cannot matter in v16e. Decide
  when it is switched on, by comparing a stock track's overlay header.
- **New risk: a step between road materials (estimate).** Only `road_asphalt` is PBR: 287,800 of the
  road's 486,336 triangles, 59 %. The other seven tarmacs keep the old shader and unmarked `b_*.dds`
  maps. Mean stored colour is the same on both paths (computed: albedo 90, 93, 96; `b_road_asphalt`
  times the grain 89, 91, 94). If the game honours the mark, the PBR road reads as linear 0.11 instead of
  0.36, a factor of 3.4, and the old-shader stretches do not move. Either a step that was there is now
  gone, or a new one has appeared. Look at the first join of `road_asphalt` with `tarmac_shaded` in the
  first still.
- The marked value, linear 0.10 to 0.12, is a believable albedo for worn asphalt (estimate). Whether
  rFactor 2 reads the mark at all is unknown; the A/B in the handoff answers it.
- Pillow cannot open the marked file ("Unimplemented DXGI format 78", computed); no tool reads it today.

### 2.3 AI over crests (`ai.crest_unload_max` 0.85)

Seen: `aiw.py:104-139`; `config/track.yaml:63-64`. Computed: the racing line rebuilt from `ai_line.csv`
and `centreline.csv`, `speed_profile` run at 0.6 and 0.85 (my rebuild matches the built speeds to a
median 0.5 km/h; caution corners not applied, so treat figures as plus or minus 5 km/h).

- **How the two limits combine.** In a bend over a crest the corner limit already allows for the lost
  weight (`:118-119`). The cap (`:120-121`) only adds a ceiling on how much weight may come off. Raising
  it changes speed only where that ceiling was the binding limit, which means nearly straight crests.
- **Ballaugh Bridge (27,496): no new risk.** Weight off 0.48 at 111 km/h, below the old cap; the corner
  caution holds the speed; gain nearby 4 km/h at most. **Ballacrye (28,521): no change** (0.53, 174 km/h).
- **Where it did change** (23 waypoints, 115 m of road, now over 0.6; none before):

| Station | Nearest name (estimate) | Speed, 0.6 to 0.85 | Weight left | Side load at the crest | Room at that weight |
| --- | --- | --- | --- | --- | --- |
| 1,325 | Bray Hill foot | 217 to 252 km/h | 27 % | 0.01 g | 0.37 g |
| 7,895 | Crosby crest | 205 to 244 | 24 % | 0.05 g | 0.32 g |
| 25,766 | Bishopscourt | 228 to 252 | 34 % | 0.03 g | 0.46 g |
| 41,682 | above the Gooseneck | 205 to 217 | 39 % | 0.04 g | 0.53 g |
| **17,491** | Cronk-y-Voddy | 213 to 235 | 34 % | **0.40 g** | 0.46 g |
| **20,306** | top of Barregarrow | 219 to 241 | 34 % | **0.33 g**, 0.72 g within 30 m | 0.46 g |
| **21,256** | after the 20.9 km kink | 201 to 224 | 32 % | **0.32 g**, line 1.3 m from the edge | 0.44 g |
| **36,467** | Lezayre Road, before Ramsey | 179 to 209 | 26 % | 0.12 g, 0.50 g within 30 m | 0.35 g |

- **The risk is the margin, not the formula.** The profile is self-consistent: side load never exceeds
  what the remaining weight allows. But with 26 to 34 % of the weight left, a 20 % error in crest
  sharpness removes most of the grip; with 40 % left it did not. The profile smooths heights over about
  7.5 m (`:114`). On unsmoothed 5 m heights the car is fully unloaded at 8 waypoints at v16e speeds (5 at
  v16d speeds), including 20,306 (1.10) and 36,467 (1.20). The builder already lists 36,467 among its
  sharpest places (`build_v16e.log`, -1.25 g at 210 km/h).
- 20,306 and 21,256 flank the 20.9 km kink (plus 46 km/h in v16d): the least proven fast 1 km of the lap.
- **Suggested (config only):** keep 0.85 for straight crests; add a lower cap where side load is present,
  for example `crest_unload_bend_max: 0.6` applied where the curve radius is under 1,500 m. That keeps
  the film's 150 mph crests and restores the v16d margin at the four bold rows.
- **Test:** watch AI cars through 20.0 to 21.5 km and 36.3 to 36.6 km. Whether the game's AI obeys
  `wp_test_speed` this closely is itself unproven.

### 2.4 Corner boards, round bales, Creg stand, LED screen

Seen: `dressing_items.csv`, `objects.csv`, `landmarks.csv`, `config/dressing.yaml:97-120`. Computed: station
and side of each object from its centre. Film: `docs/film-2025-harrison.md` 2a, 2b, 2f; `docs/film-2026-explained.md` 2.7.

| Item | Built | Film | Verdict |
| --- | --- | --- | --- |
| Ramsey Hairpin | red, right (outside), 39,332, about 37 m | red, round the outside | **agrees** |
| Creg-ny-Baa | black, **left (outside)**, 55,448, about 24 m | black banners on a fence **up the inside bank, right** | colour right, **side wrong** |
| Signpost Corner | black, 0.6 m high, **left (outside)**, 58,880, about 17 m of 30 | low black blocks, white tops, **right, behind the painted kerb**; 2023 film: boards on the right | **side wrong**; white tops not drawn (noted in the config) |
| Governor's Bridge | blue, left, 59,868, **about 9 m** (28 triangles; the Hairpin has 74) | blue, both sides, 17:05 to 17:13 | **too short, one side** |
| Gooseneck blocks | none (junction mouth outside) | low black blocks at 40,930, **right** | missing; the rule only tries the outside |
| Quarterbridge, Braddan | none | red "right and ahead"; blue "left and ahead" | missing; side and place need the film, not the rule |
| Round bales, Gooseneck | 4, left (outside), 40,971 to 40,975, 0.7 m off the edge | four on the outside | agrees; station estimated |
| Round bales, Sulby Bridge | 2, left, 32,257, 0.5 m off the edge | a pair with a blue pad; side not logged | plausible; side estimated; pad missing |
| Round bales, Mountain | 5, right, 46,141 to 46,146, by the Mountain Box post | a row by a marshal hut, "45,500 est" | plausible; 640 m from the film's guess, both estimates |
| Creg-ny-Baa stand | open scaffold, left, 55,366, 15.8 m from the centre; race box at 55,402, pub at 55,445 | scaffold frame on the left at 15:42; "a stand ahead on the outside"; "beside the pub" | plausible; station estimated (plus or minus 60 m) |
| LED screen | right, station -80 = 70 m after the line | right, 60 to 80 m, level with the tower | **agrees** |
| Second tall dark-blue structure | none | right, 130 to 150 m | missing |

- **Cause of the side errors:** `dressing.py:598` places every run with `outside(name)`. The `corners`
  table takes `look`, `height_m` and `length_m` but no `side` or `station_m`. Add both, and a second run
  for "both sides".
- The Governor's run loses length to blocked rows (`:603`); print the kept length per corner.

### 2.5 Object count and the rigs' CPU

Seen: `draw_budget.csv`, `objects.csv`, the `.scn`, `docs/performance.md`, findings Run 12.

- Worst view at Full: **1,139 objects** at 2,000 m (Quarterbridge), budget 1,200. Low 1,009, Medium
  1,087, High 1,134: the detail setting buys only 130 objects. Next worst: 890 at 41,000 m, 884 at
  38,750 m; everywhere else under 810.
- The budget counts one draw per object. 4,656 of 12,251 objects cast shadows (3,934 solid, 538 texture,
  184 shadow objects), to 500 m, so the true call count is higher by the casters in range, per cascade.
- The only measurement is v12 (8 Dec): median 234 fps, 5 % low 167, worst minute 159, main thread 4.1 ms
  median and 7.7 ms at the 99th percentile, with 9 AI. v12's predicted worst view was 685,000 triangles
  and 1,075 objects, with no object shadows, no crowds, no PBR road.
- **Estimate:** v16e's worst view has 56 % more triangles and 6 % more objects than v12's, plus shadows.
  The pass mark on the test PC is about 150 fps (factor 1.7, itself an estimate). v12's worst minute was
  159. So the first 5 km is more likely than not below the mark at Full with shadows on Max. The rigs'
  CPU is 20 to 30 % slower a thread: v12's 7.7 ms becomes about 10 ms there, a ceiling near 100 fps before
  any of v16's additions. **The object count at 0 to 5 km and the shadow casters are the two levers.**
- Cheapest cuts at 2,000 m if the measurement fails (seen in `draw_budget.csv`): terrain is 300,699 of
  the 1,070,153 triangles; `FarBuildings` 103,908; `Trees` 156,086. For objects: fewer shadow casters
  among `Roofs`, `BldBack` and `Walls` beyond 150 m, and `Wires`, `TreesNear`, `FarHedges` off at High.

## 3. Review-v16d findings: closed, partly, open

| v16d finding | Status in v16e | Evidence |
| --- | --- | --- |
| Grid beside `xpitin` (summary 2, plan 2) | **closed on paper**; pit path margin now 1.0 m | 2.1 |
| `wp_reverb` 150 m out; `ai_line.csv` unwrapped | **closed** | computed: reverb matches `sound_zones.csv` by station to 0.0003 (by score 0.12); stations wrap |
| sRGB mark missed the install (summary 5, plan 3) | **closed in the file**; effect unseen | 2.2 |
| Corner boards 1 of 5, two misplaced; `CHANGES.md` overstated (plan 5) | **partly**: 4 runs, Guthrie's gone, `board_blue` exists; 3 of 4 off by side or length | 2.4 |
| Flag panels, first 4.8 km; Creg panel 290 m before | open in v16e; in code after the build | `070f3f1` |
| LED screen 20 to 40 m late; mile boards 150 m late | **closed** | `track.yaml:309`; `signs.csv`: 1,459, 3,067, 4,676 |
| Second start structure; Timekeepers' box note | open | `landmarks.yaml:60` still says "just before the timing line"; the box is 36 m after it |
| `lap_length` 39 m short of 3D | open in v16e (60,792.5); being changed, uncommitted | `.aiw` header |
| Garage spot 1 on the pit box; four equal `pathtime`s; comments at `aiw.py:229, 327` | open | `GarPos=(1,...)` equals `PitPos` |
| Probe and `STATIC01` beside the Grandstand; Greeba width bulge at 9.0 km | open | `.scn:37`; `course.yaml:86` still 0.5 |
| Widths and kinks as data; 20.9 km unproven (plan 7) | open, and now faster either side | 2.3 |
| Fresh-surface tone, heather; PBR items of review-v16a (vertex colours, DXT1 normal, 2048 `Aos`, JSON and shader) | open | unchanged files |
| Nothing measured since v12; no timed sector seen | **open, and worse: five unseen builds** | handoff |
| Stale handoff section ("last updated 8 Dec", "Current build: v15.1"); no `.rfcmp` | open | `docs/handoff.md:43-45` |
| `CHANGES.md` overstated the boards | **closed** (names the three corners left out); but headed "installed" while the install still ran | `CHANGES.md:1, 11-12` |

## Delta to the north star

Ranked by how far each holds the course back from "the most realistic rFactor 2 model of the TT Mountain
Course, at pass/fail frame rate and load time".

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | Last measurement v12. v16a to v16e unseen. Worst view 61 objects under budget before shadow passes; the rigs' CPU is the tight part. Rig screens and 3080 memory unconfirmed | 2.5 |
| 2 | **Start, timing and pits unproven** | No sector or lap time ever seen. Line, grid and both pit gates changed across two unseen builds. Pit path 1.0 m inside each gate; 20 m of open gap at pit entry | 2.1 |
| 3 | **Look of the road and the light** | Green or pale road undiagnosed in the game; one PBR material beside seven old-shader tarmacs, now possibly 3.4 times apart; probe at the Grandstand; no wet road or Real Road | 2.2 |
| 4 | **Road geometry confidence** | Widths by film majority; six kinks moved up to 2.45 m without imagery; 23 measured widths; Mountain profile unchecked; crest sharpness decides AI safety at four places | 2.3 |
| 5 | **AI pace and safety** | Speeds over crests raised on one film; 20 to 21.5 km and 36.5 km on thin margins; whether the game follows the file's speeds unknown | 2.3 |
| 6 | **Era dressing accuracy** | Boards on the wrong side at the Creg and Signpost, short at Governor's, absent at Quarterbridge, Braddan, Gooseneck; panels absent from the first 4.8 km in this build; second start structure, "MD's", Fan Park, blue pad missing | 2.4 |
| 7 | **Placement between anchors, buildings, vegetation, bumps** | Unchanged from review-v16a ranks 8 to 10 | review-v16a |
| 8 | **File hygiene, packaging, docs** | `lap_length` plan not 3D; garage on pit box; equal path times; Timekeepers' note; no `.rfcmp`; stale handoff section | section 3 |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive v16e and measure | `TestBed.exe`, `docs/windows-findings.md`, `docs/performance.md` | In order: 32-car start and timed sector 1; one AI pit stop; road still with a white line and a `road_asphalt` to `tarmac_shaded` join in frame, then the sRGB A/B; load time cold and warm; fps median and 1 % low at 2,000, 15,000, 38,750, 41,000 m at shadows Medium and Max | A table in the findings; `point=` lines; pit-in and pit-out in the trace | S | none |
| 2 | Pit gates on the lane proper | `pipeline/build_track.py:1163-1164`, `config/track.yaml` (`pit_wall.from_m: -190`), `pipeline/aiw.py` (`wp_dwidth` beside the pit) | Move each gate 10 m into the parallel lane; start the wall before `xpitin`; cap the escape corridor at the wall | Pit path at least 2.0 m inside each gate end in `track_gates.obj`; grid still over 4 m away | S | none |
| 3 | Cut the worst view before it is measured to fail | `config/track.yaml` (`performance.draw_m`, `detail`), `pipeline/rf2_files.py` (shadow casters by distance) | Aim for 1,000 objects at 2,000 m at Full: no shadows from `Roofs`, `BldBack`, `Walls` beyond 150 m; `Wires`, `TreesNear`, `FarHedges` at Full only; coarser terrain beyond 300 m | `draw_budget.csv` worst view under 1,000; fps from item 1 repeated | M | lowers |
| 4 | Crest cap in bends | `config/track.yaml` (`ai.crest_unload_bend_max: 0.6`, `crest_bend_radius_m: 1500`), `pipeline/aiw.py:120` | Lower cap where the line curves; keep 0.85 on straights | `ai_line.csv`: 17,491, 20,306, 21,256, 36,467 back near v16d speeds; Ago's Leap and Crosby unchanged | S | none |
| 5 | Boards by side and place | `config/dressing.yaml` (`corners`: add `side`, `station_m`, `both`), `pipeline/dressing.py:590-616` | Creg black on the right bank; Signpost and Gooseneck low blocks on the right; Governor's both sides, full length; Quarterbridge red right, Braddan blue left; print kept length; build with `070f3f1` | `dressing_items.csv`: 7 corners, sides as the film; 41 panels, no gap over 3 km | S | none |
| 6 | One road shader | `config/materials.yaml` (`pbr.road.materials`), `pipeline/materials_json.py` | After item 1 shows which reading is right, move the other seven tarmacs to PBR with marked albedo | No brightness step at material joins in stills | M | small: measure |
| 7 | Width, kinks and crest heights as data | `data/road_width.csv`, `config/course.yaml`, `tools/` | As review-v16d plan 7; add a height check at the four bold crests of 2.3 | A note per kink and crest: seen or estimated | M | none |
| 8 | Start area and file hygiene | `config/track.yaml`, `config/landmarks.yaml:60`, `pipeline/aiw.py` | Second structure at 130 to 150 m right; correct the Timekeepers' note; finish the 3D lap length; garage spots off the pit box | Game track length equals `lap_length` within 1 m | S | none |
| 9 | Probe, reflections, Real Road, colour follow-through, `.rfcmp`, docs | as review-v16d plan 8 to 10 | Unchanged; remove the stale handoff section; head `CHANGES.md` "installed" only once it is | As review-v16d | M each | measure |

**Order.** 1 first: nothing else can be judged without it. 2 and 4 are small and belong in the next
layout-only install. 3 as soon as item 1 gives a number. 5 rides on the next scenery build. 6 after the A/B.

**What not to do next.** No sixth unseen build: v16a to v16e stack five sets of changes on an unproven
start, an unproven road material and an unmeasured frame rate; a fault found now could belong to any.
