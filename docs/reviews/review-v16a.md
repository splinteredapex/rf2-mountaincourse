# Independent review of build v16a

Written 10 to 11 Dec 2026 by a review session (read-only; this file is its only output). Nothing was
built, run in the game, committed or pushed. It follows `docs/reviews/review-v15.md` and does not repeat
it.

**v16a has not been seen in the game.** No session has run since it was installed (newest trace in
`ModDev\UserData\Log` is 10 Dec 21:33, before the install at 21:41 to 22:22). Everything below about how
v16a looks or runs is an estimate until it is driven.

Read for this review: `CLAUDE.md`; `docs/handoff.md`; `docs/windows-findings.md` ("v15", "v16a", "Lap
distance 0", "Reference", "For the Python pipeline"); the snapshot `out/review_v16a/lap/` (`CHANGES.md`,
`objects.csv`, `draw_budget.csv`, `build_info.yaml`, `.scn`, `.aiw`, `.gdb`, `materials/road_asphalt.json`);
the installed copy in `ModDev\Locations\SnaefellMountain` (JSON byte-identical to the snapshot: compared;
GMT and DDS headers read); stock `LochDrummond` and `Joesville` in ModDev (structure, headers and formats
only; nothing copied); the code named in the brief; the v16b commits `5a90120..7ac9d78` and the v16b
`build/lap` (numbers only). `reference-files/` was not opened. No web pages were read for this review; the
game-documentation statements are taken from `review-v15.md` section 5.4 and marked "v15".

Words used: **seen** = read in a file, header or log; **computed** = worked out here from files;
**estimate** = my judgement; **v15** = as reported by the previous review from Studio 397's guide.

## 1. Summary

1. **The race start is fixed and it was the gates** (seen in the findings: 21:35 test, AI drove 4.4 to
   6.1 km, track length 60,833.4 m). v16a's five gate objects have the stock size (computed: 67.3 m wide
   on the road, 39.6 m in the pit lane, 25 m tall) and none comes within 270 m of another part of the
   course. Still unseen: a timed lap or sector, and a result file with `point=` lines.
2. **The `road_asphalt` material file has exactly the stock structure** (computed against the two stock
   `L2IBLROAD` files `ROADA_WET.json` and `CONCC.json`): the same ten top-level keys, the same 23
   switches, the same six parameter groups and keys, the same 11 texture slots in the same order with the
   same stage types, channels, flags and mip settings. All eight named textures exist in `MAPs`. Nothing
   in the file itself should stop it loading (estimate).
3. **Four things around the file differ from stock and could spoil the look** (seen; effect estimated),
   in order of risk: (a) the albedo is a plain DXT5 file, stock's is BC7 **sRGB** (DXGI 99): if the game
   takes the colour space from the file format, our road will be read as linear and come out about three
   times too bright; (b) the road meshes still carry the old shader in the GMT (`L2BUMPSPECMAPT0XT1`),
   stock road GMTs carry `L2IBLROAD` themselves, so the test also tests whether a JSON can change the
   shader; (c) road vertex colours are still the 8 % drift, and no Deform flag is set, with `RRGROOVE`,
   `RRMARBLES`, `DUSTEFFECTS` and `WETEFFECTS` switched on; (d) the normal map is DXT1, stock's is BC5.
   Section 2.1 gives what to look for and the fix for each.
4. **Only 59 % of the road is `road_asphalt`** (computed: 287,312 of 486,368 road triangles; 202 of 436
   objects). The other six tarmacs keep the old shader, so the lap will show a patchwork: expected, and
   the point of the test, but it should not be judged as a look.
5. **Shadow groups and tree hulls are right and cheap** (computed, section 2.2). Worst point, Ramsey
   38.75 km: 59 casters and 58,000 triangles at shadow Low, 309 and 160,000 at Max (v15: 301 and 139,000
   at every setting). The hulls add at most 70,000 triangles in 7 objects (Glen Helen). The player's
   shadow setting now sheds four fifths of the casters. No performance objection.
6. **The AIW height change is safe** (computed): all 32 grid waypoints sit 0.074 to 0.075 m above their
   `[GRID]` position and all 11 pit-box waypoints 0.100 m above `PitPos`, exactly as in the three stock
   files (Joesville, Loch Drummond Long and Short: 0.075 and 0.100 on every spot). Whether it removes the
   60 s stall is unseen.
7. **`build_mod.py` now deletes `Assets\Materials` on every install** (seen in the code). The findings
   ask Chris to tune the road live in the game's Material Editor and save; "Save to /ModDev" writes into
   that folder, so the next install would delete his work. Section 2.4.
8. **The scene still has no `REFLECTEDENV` mapper, and the global probe and `STATIC01` both sit 5 m above
   the start line** beside the Grandstand (seen). Wet-road reflection cannot work yet, and the whole
   course takes its ambient light and reflections from the most built-up, most dressed place on it.
9. **v16b meets the object budget for the first time** (seen in `build/lap/draw_budget.csv`): 1,132
   objects at Full (v16a 1,306), 12,241 meshes. Three defects in the v16b code are listed in section 3;
   the main one is the flag panels (24 of 41, none in the first 4.8 km and none from 12.7 to 21.6 km).
10. **Nothing has been measured since v12**: no frame rate with shadows, no load time, no `.cbash` time.
    This is now the largest gap against the pass/fail rule, ahead of any look item.

## 2. The v16a changes, checked

### 2.1 The first PBR material

**The file** (computed with a structural comparison; stock values were not copied).

| Item | Stock `ROADA_WET.json` / `CONCC.json` | Ours `road_asphalt.json` | Verdict |
| --- | --- | --- | --- |
| Top-level keys, key order | 10, alphabetical | the same | right |
| `flags`, `srcBlend`, `dstBlend`, `StandardInfo` keys | six words, ONE / ZERO | the same | right |
| `cbParameters` groups and keys | `Material_Adjust`, `No_Overlay_Base`, `Dust`, `Groove`, `Marbles`, `UV_Scale` | the same groups and keys | right |
| Switches | 22 or 23 (`ROADDETAILSFROMUV` is in one stock file, not the other) | 23 | right |
| Texture slots | 11, in a fixed order; run-time slots empty with `runtime: true` | the same 11, order, stage, channel, flags, `MipLevels` | right |
| `name` | upper case, as the GMT material | `road_asphalt`, as our GMT material (seen in `RaceSurface_001.gmt`) | matches our GMT; case rule untested |
| Maps on | all eight | albedo, normal, AO/specular; five written but off | as planned (proof step i) |
| UV sets | albedo `UV_A`; normal, AO, overlay world-planar or `UV_A`; details `UV_D`; groove `UV_C` | albedo, normal, AO `UV_B`; overlay `UV_A`; details, groove, wet `UV_C` | consistent with `export_gmt.py`, which writes `UV_A` to `UV_D` on every mesh (seen) |
| Numbers as numbers | integers and floats mixed | `1.0` where stock has `1` | harmless (estimate) |

**Around the file** (seen in headers; effects are estimates, none tested).

| # | Difference | Why it may matter | What to look for | Fix |
| --- | --- | --- | --- | --- |
| a | `smc_road_asphalt_Albr.dds` is DXT5 (FourCC, no colour-space mark). Stock `Track_RoadA_Albr` is DX10 header, DXGI 99 = BC7 sRGB; stock overlay and details maps are DXGI 98 = BC7 linear | Stock marks colour maps sRGB and data maps linear in the file itself, which suggests the game reads the colour space from the format. Our colour (sRGB 92) read as linear is 0.36 where 0.11 is meant: a pale, chalky road | Road much lighter than Loch Drummond's, washed out in sun | Write the albedo with a DX10 header and an sRGB format (BC3 sRGB, DXGI 78, needs no new encoder; or BC7 sRGB through `texconv`). Keep data maps linear |
| b | GMT material shader is `L2BUMPSPECMAPT0XT1`; stock road GMTs name `L2IBLROAD` and the PBR maps themselves | v15: the JSON overrides the GMT material. Whether that includes a change of shader family on a mesh exported for an old shader is not shown anywhere I can cite | Road unchanged from v15.1 (JSON ignored), black, or bright pink; a line about the material in `trace.txt` | If ignored: export road materials with the add-on's IBL road node tree (v15 section 4.3 step 6) |
| c | Road vertex colours are still the drift (`vcol: 0.08` on `road_asphalt`); `export_gmt.py` sets no Deform flag (seen: no such code) | v15: Real Road stores rubber and water in the road's vertex data, and works only on deformable `RaceSurface` meshes. With `RRGROOVE`, `RRMARBLES`, `DUSTEFFECTS`, `WETEFFECTS` on, the shader may read our near-white colours as rubber, dust or water over the whole road | Road uniformly dark and glossy (rubber or wet), or dusty brown, from the first metre | White vertex colours on `RaceSurface*` in `export_gmt.py`; move the drift into the overlay map; set the add-on's deform flag. For a first test without a re-export: set the four effects off in `pbr.road.effects` and reinstall with `--skip-gmt` |
| d | `n_tarmac.dds` is DXT1; stock normal maps are BC5 (two channels, 8 bits each) | DXT1 holds 5 or 6 bits a channel in 4 x 4 blocks: blocky grain at grazing angles; and if the shader expects only two channels, a legacy three-channel map may still read right, or its green may be inverted | Grain that crawls or looks blocky under a low sun; light seeming to come from below | BC5 through `texconv` (v15 4.3 step 3); until then check the green direction once in the Material Editor |
| e | `smc_tarmac_Aos.dds` is 2048 x 2048 DXT5, 5.6 MB, with a constant red channel | Costs as much as the albedo for one channel of information | none | 1024 x 1024 is enough; BC5 later |
| f | Name does not end `_WET`; no `REFLECTEDENV` in the scene; `WETEFFECTS` on | v15: wet reflection needs both. A dry test is unaffected; in rain the `planarMapper` slot has no source | In rain: a wet road with no reflection, or a flat grey sheen | Section 2.3; rename when the wet step comes (the `.tdf` prefix `road` still matches) |

**The maps** (seen in `materials_json.py`): sizes are sensible (details and wet mask 64 x 1024 for 7 m by
512 m, about 11 cm by 0.5 m). Two small points. The groove map is all ones, so when it is switched on the
whole width takes rubber evenly; stock's is 2048 x 1024 with structure. The wheel tracks assume a 7 m
two-lane road on `u` 0 to 1, so on the 5 m and 8 m stretches (`build_info.yaml`: widths 5.03 to 8.07) the
tracks squeeze or spread with the road: acceptable, worth a look on the Mountain.

**Texture budget** (seen): 258 files, 211 MB of 256. Each further road material adds one 5.6 MB albedo
(six more: 34 MB) unless the tarmacs are merged into one or two materials that differ by
`Material_Adjust`, as v15 advised. Merge first.

### 2.2 ShadowGroups and tree hulls

- **Spelling as stock** (seen): `ShadowCaster=(Static, Solid|Texture) ShadowGroups=(n)` and
  `ShadowObject=(Static, Solid) ShadowGroups=(15)` on the `MeshFile` line, the form of stock's
  `tunnel_shadow`. Stock's two shadow objects have no `Render=False` either. Counts in the v16a scene:
  5,149 solid and 528 cut-out casters, 186 shadow objects; groups 15: 1,188, 14: 3,040, 12: 1,258,
  8: 377. `TreesNear` (188) and `Trees` (817) cast nothing, as intended.
- **Load by shadow setting** (computed from `objects.csv` and the scene; casters whose edge is within
  500 m all round the car):

  | Station | Low: casters / triangles | Medium | High | Max | of which hulls |
  | --- | --- | --- | --- | --- | --- |
  | 250 m Glencrutchery Road | 37 / 29,200 | 176 / 83,800 | 237 / 89,200 | 239 / 89,900 | 6 / 10,200 |
  | 2,000 m Quarterbridge | 33 / 48,100 | 116 / 71,800 | 145 / 74,500 | 152 / 76,600 | 6 / 32,500 |
  | 15,000 m Glen Helen (worst for hulls) | 25 / 76,600 | 53 / 81,700 | 82 / 84,500 | 91 / 91,700 | 7 / 70,200 |
  | 27,500 m Ballaugh | 31 / 20,200 | 112 / 40,800 | 144 / 47,400 | 155 / 53,200 | 6 / 12,700 |
  | 38,750 m Ramsey (worst) | 59 / 58,000 | 248 / 127,200 | 298 / 154,600 | 309 / 160,300 | 9 / 34,600 |
  | 55,500 m Creg-ny-Baa | 20 / 20,500 | 46 / 23,800 | 77 / 30,300 | 85 / 35,100 | 4 / 1,500 |
  | Median of the lap | 30,600 triangles | | | 115 / 57,300 | 15,500 |

  Against v15 (301 casters, 139,000 triangles at every setting): Max is 15 % heavier in triangles at
  the worst point, Low is 80 % lighter in objects. Cut-out casters near the road are down to hedges and
  shrubs. This is a good trade (estimate: frame rate with shadows at Medium no worse than v15, better
  at Low).
- **Hull shape** (seen in `scenery.py _tree_hull`): 20 triangles a tree (a 12-triangle double cone at
  90 % of the crown radius and a 4-sided trunk), 33,359 trees (computed: 667,172 / 20), in 186 objects
  of 940 to 11,736 triangles, median 3,200. Under the 16,000 split limit. v15 suggested under 1,000 a
  chunk; the larger figure is fine because objects, not triangles, are the cost.
- **Risks, all unseen:**
  1. If the game draws a `ShadowObject` after all, grey blobs will sit inside every roadside crown. The
     hull GMT carries a material (`shadow_hull`, texture `shadow_hull.tga`: seen), so it would be
     visible. First thing to look for at Glen Helen. (Stock's `tunnel_shadow` also carries an ordinary
     material and is not drawn in the stock game: estimate from the scene, not proven for ours.)
  2. A closed double cone casts a diamond, harder-edged and about 20 % narrower than the crown. Under
     an avenue (Lezayre, Glen Helen) this may read as solid shade rather than dapple. If so, vary the
     ring radius per tree or leave gaps (drop every third face), still solid casters.
  3. Hulls are in group 15, so they cast at Low. On the rigs Low is the fall-back setting, and Glen
     Helen then carries 76,600 triangles, all hulls. If Low must be cheaper, group 14 costs nothing
     else.
  4. Hulls have no `VisGroups`, so they cast at every track-detail level, which was the aim. `LODOut`
     is radius plus 500 m (612 to 651 m: seen), consistent with `MaxShadowRange`.
- Terrain, banks and cuttings still cast nothing (as v15).

### 2.3 Scene header

| Line | v15 review asked | v16a (seen) | Verdict |
| --- | --- | --- | --- |
| `IRRADIANCE_PROBE=IRRAD_GLOBAL` | add, about 2 m above the road in the open | present, at (1280.01, 83.01, -8024.66): the start line, 5 m above the road, between the Grandstand and the cemetery wall | partly: present, wrong place |
| `ReflectPlane` | `(0, -1, 0, 1.0)` | as stock | done |
| `STATIC01` | move to an open stretch | still at the same start-line point | not done |
| `REFLECTEDENV` (planar, short include list) | add for the wet road | absent | not done |
| `ShadowGroups` | by kind | present | done |

World origin (the findings' open question, computed from `centreline.csv`): the origin is at 54.239 N,
4.503 W, inside the lap; the farthest point of the road is 11.97 km from it (x within 8.56 km, y within
9.28 km). That is already the central placement the reference mod describes; nothing to change.

### 2.4 Install script, race test, tools

- **`windows/build_mod.py`** (seen): copies `build/lap/materials/*.json` and `smc_*.dds` even with
  `--skip-gmt`, which is right. But it removes the whole `Assets\Materials` folder first. Any file the
  game's Material Editor saved there is lost on the next install, without a word. Change: copy any JSON
  in the installed folder that differs from the build's into `out/material_edits/<date>/` before the
  folder is cleared, and print their names.
- **`windows/race_test.py`** (seen): `--game installed`, a 20-minute watchdog and a staged close (quit,
  window close at 60 s, kill at 90 s). Sound for unattended runs. Two limits: a killed game writes no
  trace and no results file (seen in the findings: the 21:35 run has neither), so the timed-lap proof
  needs a clean quit; and the player car still stands on the grid in front of AI cars (one AI retired
  behind it at 38 s). Put the player last on the grid or in the garage.
- **`tools/aiw_rescore.py`**: a test tool; its `score_3d` variants were not needed and not run. The
  generator still writes `lap_length=60795.9` and plan-station scores, while the game measures 60,833.4 m
  (seen). The `.gdb` says 60.796 km. v15's difference (a) stands.
- **`tools/check_heights.py`** (seen, and its results in the v16b `CHANGES.md`): compares the Copernicus
  anchor with ICESat-2 on open ground: laser 1.28 m above Copernicus on 7,434 points (MAD 0.70 m). Only
  3 laser points fall on the road. It works on EGM2008, not Douglas02, writes no correction proposal and
  has no tests. It answers "is the anchor sound" (yes, within about a metre) but not v14's finding that
  the Mountain is about 4 m high at Hailwood's Height, which comes from the profile's shape, not the
  anchor. Still open.

### 2.5 AIW

- Heights as stock (summary item 6).
- **Garage spots** (computed): 11 of the 33 `GarPos` entries coincide exactly with a pit-box waypoint
  (0.0 m apart). In the stock files no garage spot is closer than 2.0 m to any waypoint. If the first
  garage of each team is the pit box itself, a car leaving the garage and a team-mate pitting share one
  spot. Not a start problem; check when AI pit.
- Unchanged from v15 and still open: plan-station scores and `lap_length` (a), no lane-to-lap links at
  the lane ends (b), 1.8 m widths on grid branches (c), four identical paths (e), the code comment "an
  empty block crashes the game" (line 320), contradicted by stock.
- The findings' other suspect, the pit-exit gate 50 m after the finish, did not stop timing starting
  (track length read). It matters only if out-laps are mistimed: watch the first results file.

## 3. v16b code (review only; built as `build/lap`, not seen in the game)

Defects, most important first.

1. **Flag panels: 24 placed of 41, badly spread** (`pipeline/dressing.py`; seen in
   `build/lap/dressing_items.csv`). Targets are spread evenly by station, each takes the nearest named
   corner, duplicates collapse in a set, and a corner whose four tries are blocked is skipped silently.
   Result: no panel before Ballahutchin (4.8 km), so none at Bray Hill, Quarterbridge, Braddan or Union
   Mills, and none between Ballig Bridge (12.7 km) and the 13th Milestone (21.6 km): Glen Helen, Sarah's
   Cottage, Cronk-y-Voddy, Barregarrow. Fix: choose 41 distinct corners (walk the targets and take the
   nearest corner not yet used), try further offsets and the inside of the bend before giving up, and
   print the corners that failed.
2. **Road-age thinning tests only where a seal starts** (`pipeline/road_age.py` `thin`). A joint or
   crack seal that begins before a dated stretch can run into it. None does in this build (computed:
   Creg Willey's fresh stretch has no patch, trench or seal), so it is latent; clip strips at the
   boundary of a `fresh` stretch.
3. **The new thinning draws from the shared random stream**, so every later random choice moves:
   patches, trenches and seals changed place all round the lap between v16a and v16b, not only in the
   dated stretches (seen: patch 163 to 182, trench 44 to 59, crack seal 372 to 354; covers and gullies
   unchanged in number). The driver rates the road highly; if he remarks that familiar marks moved, this
   is why. Use a separate generator for the thinning so undated stretches stay as they were.
4. **A fresh surface differs only by having no repairs.** New asphalt is also darker and its paint
   sharper (v15 4.1 item 9). Nothing changes colour at Creg Willey's. When the overlay map is on, give
   `fresh` a darker overlay; until then note it as not done.
5. **`chunk_merge`** (`pipeline/scenery.py` `Layer.mesh`): correct as written. Side effects to know: a
   merged object is drawn while any part is in range, so triangles in view rise a little (1.26 M to
   1.28 M: seen); `Buildings` collision triangles rose from 1,627 to 1,945 because an object is collidable
   as a whole when any part is within 12 m (seen; negligible). Objects still split by fill order at
   16,000 triangles, so two halves of a merged group can overlap in space; harmless.
6. **Board band** (`pipeline/sign_faces.py`): the band is a square-cornered rectangle on a
   round-cornered plate, so its top corners overdraw the border's inner radius by a pixel or two.
   Cosmetic. Mile boards now take the orange band too and grow wider (`w >= 1.2 h`): estimated look,
   check against a 2025 photograph.
7. `data/roadside_reference.csv` still has `43400,43600,B,railings` (white fencing both sides) inside
   the Mountain Mile, from the trailing-camera film. If that film predates 2023, the row contradicts the
   fence removal; check its year.
8. Not defects, but short of table 4.1: no "MD's" board, no Fan Park stand, no verge marker posts along
   the Mountain Mile in place of the fence, no `year_seen` column, Braddan Road stretch not placed.

Sound: scoreboard switch, `fences_removed` (map fences and log rows both handled), `dated()` station
wrap, the weights' arithmetic (drawn `max(w)` times as dense, kept with probability `w / max(w)`), the
YAML fix in `7ac9d78`.

## 4. The v15 plan, item by item

| # | Item | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Fix the STARTED verdict, run v15 | **done** | findings "v15.1": distance on the road only, RETIRED reported; 21:35 run LOCALISED and STARTED (seen) |
| 2 | Bisect if v15 fails | **overtaken** | cause was the gate size, not the `.aiw` (seen). `score_3d`, true grid-branch widths, lane-to-lap links, `score()` rule: not in `pipeline/aiw.py` (seen) |
| 3 | Scene header as stock, shadow groups | **partly** | probe, `ReflectPlane`, groups done; probe and `STATIC01` not at an open station; no colour-true still before and after (2.3) |
| 4 | Measure properly | **not done** | no load time, `.cbash` time or fps table since Run 12; no pass mark set |
| 5 | PBR in proof order | **partly** | step (i) written for the whole of `road_asphalt` (not one chunk), unseen; templates were hand-built to the stock structure rather than saved by the game (structure verified here); vertex colours, Deform flag, BC7/BC5, `REFLECTEDENV` not done (2.1) |
| 6 | Tree shadow hulls | **done, unseen** | 186 objects, 667,172 triangles, group 15; `TreesNear` off the caster list (2.2) |
| 7 | Fewer, smaller files | **partly (v16b)** | 1,132 objects in the worst view, 12,241 meshes; no wall or roof atlas, no vertex weld; mesh folder 2.8 GB (seen: installed v16a) |
| 8 | 2025 dressing | **partly (v16b)** | table below |
| 9 | Height check and correction | **partly** | tool and a first result on the anchor; no Douglas02, no proposal file, no tests, Mountain still unchecked (2.4) |
| 10 | Road width | not done | `measured_widths_used: 23` (seen) |
| 11 | Terrain levels | not done | terrain is 266,000 to 677,000 triangles of every worst view (seen in `draw_budget.csv`) |
| 12 | Hull probes | not done | one global probe |
| 13 | AI quality | not done | four identical `pathtime`s (seen) |
| 14 | Working flag panels, `.rfcmp`, sound packaging | not done | panels are static dark boxes |
| 15 | Docs | **partly** | handoff has a current top section, but the section under it still reads "last updated 8 Dec", "Current build: v15.1" and the old race-start theory; `aiw.py` comment unchanged |

Table 4.1 (2025 as raced), by row:

| # | Row | Status in v16b |
| --- | --- | --- |
| 1 | Scoreboard off | done |
| 2 | Bray Hill footbridge | done; position estimated (500 m) |
| 3 | Noble's Park and Fan Park stands | partly: Noble's Park only, facing the road, not back up it (noted in the data) |
| 4 | `year_seen`, foam barriers | partly: bales without a colour are white; no `year_seen`, no `foam_barrier` |
| 5 | Mountain Mile, no fence, marker posts | partly: fences gone; no marker posts added |
| 6 | Casey's kerb, Brandywell chevrons, Creg barriers, Tower Bends wall | not done |
| 7 | 41 flag panels | partly: 24, badly spread (section 3) |
| 8 | 2024 board layout, "MD's" | partly: orange band; no "MD's" board |
| 9 | Dated road surface | partly: repairs weighted; no colour or paint change; Braddan Road not placed |
| 10 | Painted kerbs from 2025 films | not done |
| 11 | Thinner trees Hairpin to Waterworks | not done |
| 12 | Hillberry and Creg grandstands | not done |
| 13, 14 | Keep footbridges and yellow barriers | unchanged |

## 5. What to check in the first v16a drive, in order

One thing per drive; HDR off; note the answer in the findings.

1. **Trace first** (quit from the menu so it is written): any line naming `road_asphalt`, a missing
   texture or a shader; is "AIW DEV- reseting Waypoints" gone, and how long the load took.
2. **Road at the start line, standing still**: grey like Loch Drummond's, or pale (2.1 a), unchanged
   (2.1 b), dark, glossy or dusty all over (2.1 c). Then the Material Editor: is `road_asphalt` listed
   with shader `L2IBLROAD`.
3. **Glen Helen at High detail**: shade on the road; any grey blobs in the crowns (2.2 risk 1); hard
   diamonds or dapple (risk 2).
4. **Frame rate**: median and 1 % low at 2,000, 15,000, 38,750 and 55,500 m with shadows Low, Medium
   and Max. Load time cold and warm.
5. **A timed sector**: drive past Glen Helen, or let a race run to 15.3 km, then quit cleanly and look
   for `point=` lines in the results file.

## Delta to the north star

What is still missing or wrong, by area, ranked by how far it holds the course back from "the most
realistic rFactor 2 model of the TT Mountain Course, at pass/fail frame rate and load time".

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | The last measurement (234 fps, v12) predates shadows, the probe, PBR, hulls and 2,400 more meshes (v12: 9,855). Load time unmeasured since v11; 12,241 loose mesh files, 2.8 GB. The rigs' graphics cards are still unknown. Pass/fail cannot be judged | handoff; 2.4; plan item 4 of v15 |
| 2 | **Rendering set-up half moved** | One material is PBR (`road_asphalt`) and it is unseen. 41 % of the road, all ground, walls, buildings and trees use the old shaders. No wet road, no Real Road (no Deform flag, vertex colours in the way), textures in legacy formats without colour-space marks | 2.1, 2.3 |
| 3 | **Light** | One ambient probe and one reflection source, both beside the Grandstand; glens and moor lit alike; tree shade unseen and possibly hard-edged; terrain casts nothing | 2.2, 2.3 |
| 4 | **Timing proven only to the first kilometres** | AI start and the track length reads, but no sector, lap or results file has been seen; scores and `lap_length` are 37.5 m short of what the game measures; pit and garage spots coincide | 2.4, 2.5 |
| 5 | **Era, 2025** | v16b moved it on, but: 24 of 41 flag panels with two long gaps, no "MD's" board, no marker posts on the Mountain Mile, no foam barriers, no Creg or Casey's changes, fresh asphalt not darker; every position estimated and none read from a 2025 film | section 3, 4 |
| 6 | **Absolute heights on the Mountain** | The anchor is sound to about a metre, but the profile from Guthrie's on has had no independent check (3 laser points on the road); v14 found Hailwood's Height about 4 m high | 2.4 |
| 7 | **Road width and cross-section** | 23 measured widths for 60.8 km; camber by rule | `build_info.yaml` |
| 8 | **Placement between anchors** | 150 to 300 m between film anchors; unchanged | `docs/knowledge.md` |
| 9 | **Buildings and vegetation shapes** | Footprints with rule-based looks; two tree levels; unchanged | review-v14 3.4 |
| 10 | **Bumps** | All estimated; no driven verdict since v12 | review-v14 3.1 |
| 11 | **AI quality** | One line for four paths; boxes entered square; lap time 19:16 predicted, never run | 2.5 |
| 12 | **Packaging and safety of work** | No `.rfcmp`; material JSON in a `.mas` untested; the install wipes Material Editor edits; handoff carries stale sections | 2.4, plan 15 |

### Plan

Effort: S under half a day, M one to two days, L more. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive v16a by the list in section 5, and measure | `windows/race_test.py` (time from launch to in-car; player last on the grid or in the garage), `docs/performance.md`, `docs/windows-findings.md` | The five checks, one per drive. Record load time cold and warm, `.cbash` build time, fps median and 1 % low at 2,000, 15,000, 38,750, 55,500 m at shadows Low, Medium, Max. Set a load-time pass mark. Ask The Sim Centre for the rigs' GPU again | A table in the findings; a results file with `point=` lines; trace free of material and waypoint warnings | S | none |
| 2 | Protect Material Editor work | `windows/build_mod.py` | Before clearing `Assets\Materials`, save any installed JSON that differs from the build's to `out/material_edits/<date>/` and print the names | Edit a value in the game, save, reinstall: the edit is in `out/material_edits` | S | none |
| 3 | Albedo in an sRGB format | `pipeline/textures.py` (`write_dds`), `pipeline/materials_json.py` | DX10 header with BC3 sRGB (DXGI 78) for `_Albr`; data maps stay linear. Later BC7 and BC5 through `texconv` | Road brightness against Loch Drummond's in a still (HDR off); header read by script | S | none |
| 4 | Real Road ready meshes | `windows/export_gmt.py`, `pipeline/materials_json.py`, `config/materials.yaml` | White vertex colours and the add-on's deform flag on `RaceSurface*`; drift into the overlay map; road materials exported with the IBL road node tree if step 1 shows the JSON cannot change the shader. Until re-exported, keep the four effects off | Rubber builds on the line after an AI session; road not dark or dusty at the start | M | small |
| 5 | Finish the road in PBR | `config/materials.yaml` (`pbr.road.materials`), `pipeline/materials_json.py` | Merge the seven tarmacs into two materials (open, shaded) that differ by `Material_Adjust`; then overlay and details on; a groove map with structure; `Aos` at 1024 | No joins between tarmacs; textures under 256 MB; a still at Quarterbridge and on the Mountain | M | small; measure |
| 6 | Probe, reflections, wet road | `pipeline/rf2_files.py`, `config/track.yaml` (`scene.probe_station_m`, `scene.static_probe_station_m`) | Global probe and `STATIC01` 2 m above the road on an open stretch (Sulby Straight or the Mountain Mile); `REFLECTEDENV` with a short include list; road material renamed `..._WET` with `config/surfaces.yaml` | Still before and after (white line neutral within 5 %); a wet session reflects; fps in rain | S | medium in rain |
| 7 | Flag panels and the v16b defects | `pipeline/dressing.py`, `pipeline/road_age.py`, `pipeline/sign_faces.py` | Section 3 items 1 to 4 and 6: 41 distinct corners with fallbacks and a printed list of failures; separate random generator for thinning; clip seals at fresh stretches; darker overlay on fresh | `dressing_items.csv` holds 41 panels with no gap over 3 km; `road_age_items.csv` outside dated stretches equals v16a's | S | none |
| 8 | Tree shade quality, after it is seen | `pipeline/scenery.py` (`_tree_hull`), `config/track.yaml` | If shade is hard: vary the ring, drop faces. If Low is too dear on the rigs: hulls to group 14 | Stills at Glen Helen and Lezayre at High; fps at Low | S | lowers |
| 9 | Fewer, smaller files | `pipeline/scenery.py`, `windows/export_gmt.py`, `pipeline/styles.py` | Wall and roof atlas materials; `chunk_merge` for `Walls`, `RoadAge`, `Markings`, `RaceDay`; weld vertices on export | Under 10,000 meshes; mesh folder under 1.5 GB; load time down against item 1 | M | lowers both |
| 10 | Terrain and the rest in PBR | `pipeline/materials_json.py`, `pipeline/textures.py`, `windows/export_gmt.py` | v15 4.3 steps (iii) to (v): one terrain material by vertex colour, then walls and leaves, then all | A still per step; fps table again | L | medium to high: measure each step |
| 11 | 2025 from a 2025 film | `data/roadside_reference.csv` (`year_seen`), `config/signs.yaml`, `config/landmarks.yaml`, `config/dressing.yaml` | Run `video_reference.py` on a 2025 lap (v15 section 5.2, film 1 or 2); place panels, "MD's", foam barriers, marker posts, Creg and Casey's, the two new stands from what is seen | Stills against the film at the Grandstand, Bray Hill, Mountain Mile, Creg-ny-Baa | M | small |
| 12 | Scores as the game measures | `pipeline/aiw.py`, `pipeline/rf2_files.py` (`.gdb` length) | 3D running distance as `wp_score`, the sum as `lap_length`; true widths on grid branches; lane-to-lap links at the lane ends; garage spots apart from pit boxes; correct the line 320 comment | Game track length equals `lap_length` within 1 m; AI pit stop completes | S to M | none |
| 13 | Mountain heights | `tools/check_heights.py`, `tests/test_check_heights.py`, `data/height_correction.csv` | Laser ground points within 25 m of the road corrected by local slope (v15 4.2 steps 5 to 8), Douglas02, a proposal file, tests | Hailwood's Height within 1.5 m of 422; reason in the findings before the profile changes | M | none |
| 14 | Road width, hull probes, AI paths, `.rfcmp` | as v15 items 10, 12, 13, 14 | Unchanged from v15 | As v15 | M each | small |
| 15 | Docs | `docs/handoff.md`, `docs/knowledge.md` | Remove or date the stale "Windows session" section; record that the gates were the race-start cause; note 2.1's four risks beside the v16a test list | Read-through | S | none |

**Order.** 1 and 2 before anything else: v16a and v16b are two unseen builds stacked on each other, and
item 1's answers decide items 3, 4 and 8. Then 3, 6 and 7 as a layout-and-texture install (no mesh
export). Then 4, 5 and 9 as the next full rebuild (v16c), measured against item 1's table. 10 only after
the road is right. 11 to 14 alongside, as they do not touch the renderer.

**What not to do next.** Do not add more PBR materials or more dressing before v16a has been driven: a
fault in the road material would then be buried under the next change, which is how the race start cost
a week.
