# Findings: every run in the game, and the reason for each change to the road

**How to use this file** (added 15 Dec 2026). Append only: one dated section per run in the game or per patch build,
and a dated entry for every change to the road paint, the road surface or the driving line with its reason
(CLAUDE.md rule). Newest sections are at the end, just before "Not done yet". The to-do list is `docs/tasks/`,
not this file. The file began as the record of the first Windows runs (`docs/windows-toolchain.md`), which is why
it opens with tool versions.

Sections, oldest first:

- Tool versions
- Input
- Commands
- In the game
- Fixes, and why
- Corrections to docs/windows-toolchain.md
- full-lap-v4 on grip-and-events (PR 8)
- Run 11 (full-lap-v11 on grip-and-events, 8 Dec)
- Run 12 (full-lap-v12 on grip-and-events, 8 Dec), interim
- Run 13 / v14 (8 Dec, Windows owns the project; built locally)
- Run 14 (8 Dec evening, v14, race-start tests with Chris at the PC)
- v15 (10 Dec, in ModDev; layout files and road textures only, meshes as v14)
- v16a (10 Dec, full rebuild; from `docs/reviews/review-v15.md` 2.4 and 4.3)
- Lap distance 0: the timing gates (10 Dec, from the v15.1 drive and two Fable reports)
- Reference: the Jim Pearson / Xiang rF2 conversion (Workshop 2261065561), 10 Dec
- v16b (11 Dec, full rebuild overnight; 2025 dressing and the object budget; `build/lap/CHANGES.md`)
- 11 Dec: films against the build (reason for the colour and road-data changes)
- v16q full lap (11 Dec evening, Chris driving; captures `out/capture/drive_20261211_2129_*`, 571 frames)
- 12 Dec: pit boxes against the pit wall (Chris; not yet run in the game)
- 0.19.2 full lap (13 Dec evening, Chris driving; captures `out/capture/drive_20261213_2007_*`, 990 stills, 88 sheets in `out/sheets`)
- 14 Dec: Governor's Bridge, outside of the hairpin and the Nook mouth (Chris: "looks like you could just drive straight and off the edge of the earth")
- 14 Dec: rule-made signs against the films; side-road stop lines (docs/sign-audit.md)
- 14 Dec: review-v0.25.0 plan items 3, 4, 6 and 7 (Governor's wall, the Nook blocks, Kate's, Grandstand run-in)
- 14 Dec: Bray Hill houses, Braddan Bridge railings, painted kerbs (landmarks-top20 items 6, 13, 12)
- 14 Dec: filling stations, one per site, with their brands; the Spar at Union Mills
- 14 Dec: review-v0.27.0 findings 4, 7, 8 and 9 (sign pads, Ballacraine stack, the Nook, corner board sketches)
- 14 Dec: the signs under the lone pads, and the Nook mouth (0.29)
- 15 Dec: pit exit, timber staging, Braddan and Bray Hill (review-v0.28.0 findings 3, 4, 6, 7, 8; 0.29)
- 14 Dec: sheet heights, film-clear boards, weak-evidence crowds, banner print (review-v0.29.0 findings 1 and 3; 0.30)
- 15 Dec: 0.34.1 patch (hedgerow plant card UVs; no full review)
- 15 Dec: 0.35.1 patch (0.35.0 film-check regressions; no full review)
- 15 Dec evening: load crash was the audio device, not the track
- Not done yet
- For the Python pipeline
- 15 Dec night: crossfall and banking from the 13 Dec car runs (reason for the road-surface change; test build, branch crossfall)

- 0.36.0 full lap (17 Dec evening, Chris driving)

Chris's full laps: v16q (11 Dec), 0.19.2 (13 Dec), 0.35.1 (15 Dec), 0.36.0 (17 Dec; his notes on the last two are still to be
written down: task T-001).

## Tool versions

| Tool | Version |
| --- | --- |
| Windows | 11 Home 10.0.26300 |
| rFactor 2 | Steam install, ModDev mode (`Bin64\rFactor2 Mod Mode.exe +path=".\ModDev"`) |
| Blender | 3.6.23 LTS (build e467db79ca8c, 2025-06-17) |
| Studio-397 GMT add-on | `io_rf2_gmt_release` R25.12.7, the "Blender 3.6.0" download dated 13 Dec 2025 from the Studio-397 forum thread "[REL] Blender rFactor2 Export Scripts". Compiled for Python 3.10 (Blender 3.6), installed to `%APPDATA%\Blender Foundation\Blender\3.6\scripts\addons` |
| Python | 3.12.10 (runs `windows/build_mod.py`) |
| git / gh | 2.56.1 / 2.105.0 |

## Input

`build/lap/` was the output the cloud session made with logged drives (`height_source: logged
drives`, 99.7 % coverage, 3,811 meshes, 1,588,511 track faces). It was copied in by hand, not
rebuilt here: `data/road_profile.csv` is not in the repository, so a local rebuild would only have
30 m open-data heights.

PR 4 data (fetched 7 Dec, `de4d5a6`): `data/roadside_reference.csv` and `data/road_width.csv` are
identical to this branch, so the copied build already has them. `data/road_events.csv` is new and
added here, but no pipeline code reads it yet. The track was not rebuilt locally for it: without
`road_profile.csv` a rebuild would drop the logged heights. A rebuild that uses road events has to
come from the cloud session.

## Commands

```
python windows/build_mod.py --moddev --mas
```

1. `windows/export_gmt.py` in Blender: 3,811 GMTs and 37 flat 16x16 TGA textures in about 8 minutes.
2. Copies `.scn`, `.gdb`, `.aiw` and writes `SnaefellMountain.tdf`.
3. `--moddev`: copies `out/SnaefellMountain` to `ModDev\Locations\SnaefellMountain` (1.3 GB).
4. `--mas`: three MAS files with ModMgr in `out/mas` (GMTs 215 MiB, maps, layout).

## In the game

| Run | Result |
| --- | --- |
| 1 | Track in the list. Scene, `.tdf`, all meshes and the car loaded in about 60 s. A warning box listed missing car sounds (`Skip_TC_in.wav`, `Caterham_*.wav`): that is the ModDev Skip Barber car, not the track. After it was dismissed the session started, but **the cars spawned in the air and fell**. Cause and fix below (fix 4). |
| 2 | Not run (superseded by the v4 build below, which has the axis fix). |

No `.scn`, `.gdb` or `.aiw` error appeared in `trace.txt`. Expected noise: `Could not find
SnaefellMountain_Lap.svm` (no default setup; harmless), `AIW PATH LOGGING: less than 3 paths
defined in AIW, setting 3 paths a default`.

## Fixes, and why

All in `windows/`; no generated file (`.scn`, `.gdb`, `.aiw`, OBJ) was edited by hand.

1. **Absolute paths.** `bpy.ops.wm.read_factory_settings` changes Blender's working folder, so
   relative output paths failed.
2. **Copy the add-on template's properties as plain values.** Copying `e["Origin"]` (an ID property
   array) after the template object is deleted crashes Blender (`EXCEPTION_ACCESS_VIOLATION` in
   `idp_from_PyObject`).
3. **Layers the exporter reads by name.** Every mesh needs four corner colour layers `Diffuse
   Color`, `Diffuse Alpha`, `Specular Color`, `Specular Alpha` (white) and UV layers `UV_A` to
   `UV_D`. Without `Diffuse Color` the export fails with `KeyError: ... "Diffuse Color" not found`.
4. **Bake the import rotation into the mesh (cars fell from the sky).** Blender 3.6's OBJ importer
   keeps the file's coordinates in the mesh and does y-up to z-up as a 90 degree rotation on the
   object. The GMT exporter ignores object transforms, so the GMT held (x, OBJ z, OBJ y): the road
   was about 8 km up, the AIW spots at ground height. `me.transform(ob.matrix_world)` before export
   fixes it. Checked: road vertex near the start is now (1277.8, 77.9, -8021.8), grid spot 0 is
   (1286.8, 77.9, -8017.1).

5. **Meshes with more than one material (found on v5's `track_lights.obj`).** The first two
   lights exported with only `gantry`: the lamp materials `RDLTA`/`RDLTB` were missing from the
   GMT. Three causes, all fixed in `windows/export_gmt.py`: `me.materials.clear()` resets every
   face to material 0, so slots are now replaced in place; the importer's own materials clashed
   by name with the rF2 template copies (now renamed `_obj_*` first); and the exporter writes only
   the first material of each mesh object, so a multi-material mesh is split into one child mesh
   per material under the same empty, which still exports as one GMT. None of the 3,901 lap meshes
   has more than one material, so they are unaffected.

## Corrections to docs/windows-toolchain.md

- **Axes.** "Import with Blender's default axes ... after import Blender has x east, y north, z up"
  is true of the object, not of the mesh data. The exporter writes mesh data, so the object
  transform must be applied first (fix 4). The exporter's own mapping is as the page says: Blender
  (x, y, z) to game (x, z, y), tested with a vertex at (1, 2, 3).
- **Properties.** The template's `rFactor` value is the integer `2`, not `"2B"`. The template sets
  `Normals = 1` on the mesh; the scripts set 0 as the page says. Neither is tested yet.
- **Materials.** `CreateNodeTree(mat, ob, "BUMP", shader)` is not needed. Its signature is
  `(mesh_material, new_mesh, shader_group, shader_name)`. Copying the template material
  (`rFactor2_PBR`, shader `L2DIFFUSET0`, one slot `sTex0`) and setting its image is enough; the GMT
  then names material and texture, e.g. `road_asphalt` / `road_asphalt.tga`.
- **Export.** `export_gmt_override` writes one `<File_Name>.gmt` per *selected* empty into the given
  directory; with nothing selected it writes nothing and still returns `FINISHED`.
- **ModDev runs loose files.** `ModDev\Locations\<venue>` with plain folders loads without MAS or
  RFCMP, which is the fast loop for testing.
- **Logs.** Each run writes `UserData\Log\trace_<date>.txt`; `trace.txt` is only refreshed when the
  game exits, and the dated file is only flushed then too. `+trace=3` on the command line works,
  so `player.JSON` need not be edited.

## full-lap-v4 on grip-and-events (PR 8)

`build/lap/` emptied and replaced with `full-lap-v4.zip` (logged drives, 99.7 %, 20 road events
used, 3,901 meshes). `python windows/build_mod.py --moddev`: 3,901 GMTs, 42 materials, none over
the triangle limit, new `.wet` copied.

### 4a. .tdf (`pipeline/tdf.py`)

`note:` lines, all of them:

```
note: material road_asphalt (surface road) also contains the stock token 'asph'
note: material road_pitlane (surface road_pit) also contains the stock token 'road'
```

- No "stock block has no <key>=" note: every key in `config/surfaces.yaml` (`Dry`, `Wet`,
  `BumpAmp`, `BumpWavelen`, `Resistance`) exists in the stock Joesville blocks and was written.
- No trackvars note: the stock `[TRACKVARS]` has `RoadDryGrip`, `RoadBumpAmp`, `RoadBumpLen`
  (also `RoadWetGrip`, `RumbleDryGrip` and others); ours are written (1.0, 0.002, 5.7).
- Block order in the written file: our own blocks (`road_pit`, `road_bumpy`, `road_highgrip`,
  `road_shaded`, `kerb`, `pavement`) first, then the stock `road` block carrying `road_asphalt`,
  then stock `asph`. So with first-match, `road_pitlane` gets `road_pit` and `road_asphalt` gets
  `road`. **Whether the game takes the first matching block is not confirmed**: nothing in the
  log shows which block a material got, and the grip difference (1.00 vs 1.02) is too small to feel.
  A test would be a throwaway build with `road_pit` set to `Dry: 0.3` and a drive down the pit lane.

### 4b. .gdb and .wet keys, checked against the stock ModDev tracks before the game run

| Key | In a stock `.gdb`? |
| --- | --- |
| `RacePitKPH`, `NormalPitKPH`, `FormationAndStart` | Yes, Joesville |
| `RaceDate`, `TimezoneRelativeGMT`, `DSTRange` | Yes, Joesville and LochDrummond |
| `AirPollution`, `NightLightPollution`, `Haze*Scale` | Yes, LochDrummond, written without brackets (`AirPollution=0.1`); ours have brackets |
| `Cut*` (all) | Not in any stock ModDev file; only the game can tell |

**`.wet` Real Road presets are probably wrong.** We write `RealRoadTD=preset:Light.rrbin`. The stock
tracks ship their own preset files in the layout folder (`LochDrummond_Long\Light.rrbin`,
`Joesville\...\TestTeam_Light.rrbin`) and quote the value (`"preset:TestTeam_Medium.rrbin"`), and
use `"natural"` for no preset. Our layout folder has no `.rrbin`. If the log confirms the game can't
find it, the fix is in `pipeline/rf2_files.py` (allow `natural`, quote the value) or shipping our
own `.rrbin` made in ModDev; `config/track.yaml` alone can't produce `natural`.

### Run 3 (v4, 7 Dec 16:21): what the log and the driver saw

Practice session, 9 AI cars, about 3 minutes on track. Log `ModDev\UserData\Log\trace_2026_12_07_16_21_41-34.txt`.

- **Loads and drives.** Scene, `.tdf`, `.aiw` and `.wet` loaded; no crash. The car sits on the road
  (the axis fix works) and the first part of the lap drives "like the TT course".
- **4b keys.** No `.gdb` or `.wet` key was rejected or reported as unknown. Evidence that some are
  read: a "Speeding In Pitlane" penalty was given in the pit lane (`RacePitKPH`/`NormalPitKPH` or
  the game default), and track-limit scoring ran (see 4f). No log line confirms or denies `Cut*`,
  `DSTRange` or the haze keys individually.
- **Real Road: confirmed broken.** `RF2 Warning : RRBIN file not found: "...\SnaefellMountain_Lap\LIGHT.RRBIN"`.
  The game looks for the preset in the track's own layout folder. Fix in the pipeline (below).
- **Pits and garages.** All 10 cars got a pit box (0 to 4) and a garage spot; pit lap distance
  60,636 to 60,708 m, i.e. just before the line. No "invalid garage location" errors.
- **4e AI.** The AI cars did not leave the garage. Not yet conclusive: in a short practice session
  rFactor 2 AI often stay in. Next test: a race session (standing start) or the player car under
  AI control.
- **4f Track limits.** Running wide gave `Off Track WP: 106 ... LeftTrack: -3.99 WallRiding: 1`,
  then `Track Limits Back On Track` and `No Track Cut`: detection works, no penalty, as intended by
  the loose `Cut*` settings (or the defaults; the log can't tell which).
- **Frame rate.** `RealTimeLogging_PT.csv`: main-thread frame time median 3.4 ms, 99th percentile
  4.1 ms (CPU side; about 290 fps), physics 2.5 ms. 3,901 meshes are not a problem at this point
  of the lap.
- **Noise, not ours.** Car files: `FrontWheelTrackRange` argument errors, missing livery
  materials, missing car sounds; `Could not find SnaefellMountain_Lap.svm` (no default setup).

Still to check by eye: 4c start area, 4d sun and sectors, 4e AI line, 4g Ballaugh, Bray Hill,
Creg-ny-Baa and Glen Helen in the wet.

### Run 4 (new .gdb/.wet from 001d3b7, race session, 7 Dec 16:46)

Log `trace_2026_12_07_16_46_37-68.txt`.

- **Real Road fixed.** No `RRBIN file not found` warning with `RealRoadXX="natural"`.
- **AI do not drive.** The race started; 30 s later every AI car was retired with
  `Setting Network DNF status because driver ... exceeded stationary time. 30.000078 > 30.000000`.
  No AIW error is logged.
- **Cause, almost certainly: no path speed in the .aiw.** In `wp_pathinfo2=(path, offset, A, B)`
  the stock LochDrummond file has, on every racing-line waypoint, B = target speed on that path in
  m/s (21 to 61 m/s round the lap; on the path that `wp_test_speed` came from, B equals it) and
  A = time to the next waypoint in seconds (= spacing / B, e.g. 5.00 m / 58.73 = 0.085; stock
  0.0665 to 0.248). Stock uses `-1` only on pit-lane waypoints. Ours has `-1.0000,-1.0000` on all
  12,226 waypoints, so the AI has no speed to drive at. Fix in `pipeline/aiw.py` (below).
- **Checked and matching the stock file:** heading `wp_oriantation` y = atan2(-dx, -dz) of the
  direction of travel, `wp_perp` = (dz, 0, -dx), grid spot 0 about 10 m behind the line, rows
  stepping back. Stock has five paths (FASTEST, LEFT, RIGHT, BLOCK, 60S_FAST); ours three. The log
  line `less than 3 paths defined in AIW, setting 3 paths a default` appears before the AIW is read
  and is followed by three `Adding a new AI path time` lines, so three is accepted.
- **Grid.** Cars line up in two lanes on the grid; the player drove off. 4c, 4d, 4g still to be
  checked by eye.
- **Controls.** ModDev has its own `ModDev\UserData\player\Controller.JSON`, separate from the
  game's `UserData\player\Controller.JSON`, so a wheel set up in the game is keyboard-only in
  ModDev until bound there (or the file copied over).

### Run 5 (.aiw from c82894d with path speeds, race session, 7 Dec 17:11)

Log `trace_2026_12_07_17_11_02-78.txt`. Wheel and pedals: the game's `UserData\player\Controller.JSON`
copied over ModDev's (backup `Controller.JSON.bak-20261207` beside it).

- **The `.aiw` now has time and speed** on every racing-line waypoint (`(0,0.3332,0.0842,59.4240)`);
  201 entries keep `-1,-1` = 67 pit-lane waypoints x 3 paths, as in the stock file.
- **The start never happens.** All cars on the grid correctly; no start lights. At et 11.4 the
  steward lines the field up in two lanes (`After plugin: yfs=0 SC=0 laps=0 ld=3069.0`, then
  `lane=0` / `lane=4`, `reldist` -2 to +2 m, 1 m apart); the driver saw "FCY, pit lane open". At
  et 41 every AI car is retired: `exceeded stationary time. 30.000078 > 30.000000`, then towed to
  the garage. No AIW or GDB error is logged. Same sequence as run 4.
- **Start settings in play:** ModDev `player.JSON` has `Formation Lap: 3` (use track default) for
  every series, so the `.gdb`'s `FormationAndStart = 0` (standing start) applies.
- **Checked and like stock:** lap distance across the line (ours: wp 0 at 0.00 m, last wp at
  60,790.9 m; stock: first wp at the lap length, next at 4.95 m), grid spots 1.8 to 2.1 m from a
  racing-line waypoint at 5 m steps back from the line (stock 3.9 to 4.2 m).
- **Differences from the stock files still open:** `autogengridf=(0.0,11.00)` and
  `autogenaltgridf=(1.0,8.00)` (stock `(-1.0,15.00)` both: -1 presumably "use the [GRID] spots, don't
  generate"); `StartingStretch=40` (stock 20); 3 paths (stock 5); no `.cam` file of ours (the game
  loads `SnaefellMountain_Lap.CAM` if present). Not yet known whether any of these stops the start.
- **Next test:** a Practice session, where there is no start procedure. If the AI leave the garage

### Run 7 (v5: StartLight, PITLIGHTIN, PITLIGHTOUT; race, 7 Dec 17:59)

Log `trace_2026_12_07_17_59_18-34.txt`.

- `Could not find light "STARTLIGHT"` is **gone**; the gantry is visible. Left: `Could not find glow
  "STARTGLOW"`, `"PITGLOWIN"`, `"PITGLOWOUT"` (no stock scene has these; probably optional).
- **Still no start.** `After plugin: yfs=0 SC=0 laps=0 ld=0.0` every 5 s, no lights sequence; at
  et 40 every AI car is retired as stationary and towed to the garage.
- **`.aiw` compared value by value** with two working files (Bathurst mod and the old IoM mod). The
  waypoint keys are identical and in the same order. Where ours differs from both:

| | Bathurst | old IoM mod | ours |
| --- | --- | --- | --- |
| `trackstate` | 395 | 499 | 4507 (bit 4096 set, which neither has) |
| `pitlanepaths` | (2,3) | (2,3) | (1,1) |
| `wp_pitlane` on racing-line waypoints | 1 on all 1,668 | 1 on all 10,427 | 0 (1 only on the 68 pit waypoints) |
| `wp_wpse=(1,<n>)` special events | 2 waypoints | 2 waypoints | none |
| `wp_pathflags=(0,1)` on path 0 | 1 waypoint | 3,293 waypoints | none |
| last pit waypoint's next pointer | another pit waypoint | another pit waypoint (10375) | itself (12225 to 12225) |
| `[AUX]` section | yes | yes | no (`auxspots=0`) |
| header `DelayPitCrewLoad`, `ultracarefulyellow`, `SafetyCarReleaseDist`, `AIDraftStickiness` | yes | yes | no |

  Which of these keeps the AI still is not known from the files alone.

### Settings learned from a working 60 km rF2 track mod

Compared, for settings only (no content copied), with the full-lap layout of an older third-party
Isle of Man mod installed on this PC (its `.gdb` and `.aiw`, extracted to a scratch folder with
`ModMgr -x`). Its AI start and lap, so where it differs from ours it is the first suspect:

| Setting | That mod | Stock (LochDrummond) | Ours |
| --- | --- | --- | --- |
| `.aiw` `autogengridf` / `autogenaltgridf` | `(-1.0,9.00)` both | `(-1.0,15.00)` both | `(0.0,11.00)` / `(1.0,8.00)` |
| `.aiw` paths | 4: FASTEST, LEFT, RIGHT, BLOCK; time and speed on all 4 on every waypoint | 5 (adds 60S_FAST) | 3: FASTEST, LEFT, RIGHT |
| `.aiw` `StartingStretch` | 20 | 20 | 40 |
| `.aiw` `teleportwp` | -1 | 604 | 12156 |
| `.aiw` `LaneSpacing` | 4.50 | 4.50 | 3.00 |
| `.aiw` `startinggrid` / `auxspots` | 104 / 8 | 104 / 8 | 32 / 0 |
| `.gdb` `FormationAndStart` | not set (game default) | not set | 0 |
| `.gdb` `SafetyCarAvailable` | 0 | not set | now 0 (below) |
| `.gdb` `Cut*` | not set | not set | set |
| pathtime FASTEST | 853 s for 60.77 km | | |

Most likely cause of the start that never comes (run 5): `autogengridf` not -1, which as far as
can be told makes the game generate its own grid from the path instead of using `[GRID]`; and the
missing BLOCK path (the steward lined half the field up in `lane=4`, a path we do not have).

**Changed here (config only):** `gdb_extra: {SafetyCarAvailable: 0}` in `config/track.yaml`, so a
stopped car on a 60 km lap does not bring out a full-course yellow. `.gdb` regenerated with
`python pipeline/rf2_files.py lap` on this PC; diffed against the cloud build: only that line
differs (`.scn`, `.wet`, `objects.csv` byte-identical).

### Run 6 (.aiw from a0e6d3d: our grid, BLOCK path, stretch 20; SafetyCarAvailable=0; race, 7 Dec 17:36)

Log `trace_2026_12_07_17_36_16-78.txt`. Still nobody moves; no lights.

- **Cause found: no start lights in the scene.** At load:
  `steward.cpp 2658: Could not find light "STARTLIGHT"` and `steward.cpp 2680: Could not find glow "STARTGLOW"`.
  In the race the steward then logs `After plugin: yfs=0 SC=0 laps=0 ld=0.0` every 5 s and never
  starts; at et 40 every AI car is retired as stationary. (The same two lines are in the earlier
  runs; they were filtered out of the reading then.)
- **What the game expects**, from tracks whose start works:
  - an instance named `StartLight` in the `.scn` (Joesville: `MeshFile=SFTower.gmt`; LochDrummond:
    `MeshFile=StartLight.gmt`; Bathurst mod: `Instance=startlight`, `MeshFile=startlight.gmt`, next to
    `PITLIGHTIN` and `PITLIGHTOUT` instances), `CollTarget=False HATTarget=False`;
  - inside that GMT, one material per light named `RDLTA`, `RDLTB`, ... (Joesville 2, matching its
    `NumStartingLights = 2`; LochDrummond 5), textured with a red-light map (`rdlt.tga`/`rdlt.dds`;
    Joesville also has `grlt.bmp`, green).
  - `STARTGLOW` appears to be optional (no stock scene names it; the warning is logged anyway).
- The old third-party IoM mod has no `StartLight` either, which fits it being made for time trials.
- **Bathurst mod `.aiw`, for reference:** 4 paths, unused LEFT/RIGHT with `pathtime=999999.8750`;
  `autogengridf=(-1.0,12.10)`, `autogenaltgridf=(0.0,13.50)`, so `0.0` there is not fatal on its own;
  `StartingStretch=20`; `garagespots=2`. `.gdb`: `NumStartingLights = 6`, `FormationAndStart` commented out.


  and lap, the path is fine and the problem is in the start (grid or formation settings).



## Run 11 (full-lap-v11 on grip-and-events, 8 Dec)

v11 replaces v8, v9 and v10. None of those was ever run on this PC, so there are no findings of
theirs to keep. `build/lap` was emptied and `full-lap-v11.zip` unpacked into it: 13 track and 13
scenery OBJ files, the layout folder, objects, draw budget, cameras, packaging and textures.

**This run did the set-up, the file checks, the textures and the export. Nobody drove it.** Every
in-game check below is "not checked". Where the files could stand in for a check, the result is a
prediction from the build's own geometry, and it says so.

### PC

| | |
| --- | --- |
| Graphics card | AMD Radeon RX 7900 XTX (driver 32.0.32029.2010); CPU Ryzen 7 9800X3D; 31 GB RAM |
| Screens | **Three 2560 x 1440 at 165 Hz** side by side (7680 x 1440 in all), so a real triple-screen test is possible here |
| ModDev before | One screen: `VideoResW=2560`, `VideoResH=1440`, MSAA 1, no FXAA, `Track Detail` 2, `Shadows` 3, `Shadow Blur` 2, `Texture Detail` 3, `Vertical FOV Degrees` 9 (default) |
| ModDev now (set for the fps test) | Triple screens copied from the main game's own set-up: `VideoResW=7680`, `VideoResH=1440`, `CustomVidRes=(7680, 1440)`, borderless window (`WindowedMode=1`), 165 Hz, MSAA 4. `ViewParams`, `LeftView` and `RightView` are `(0.597, 0.341, 0.690, 48.000, 0.007)`: screen 0.597 x 0.341 m, eye 0.69 m, side angle 48 degrees, bezel 7 mm |
| Graphics, from the main game's `player.JSON` | `Track Detail` 3 (Full), `Shadows` 2, `Environment Reflections` 1, `Road Reflections` 1, `Opponent Detail` 3, `Rain FX Quality` 2, `Special FX` 1, `Texture Filter` 5, `Vertical FOV Degrees` 28, `Live TV Displays` 0, `Rearview Driving` 2, `Rearview Cull` false, `Virtual Rearview In Cockpit` true. HUD, seat and steering-wheel settings were left as they were |

The ModDev files from before are kept as `Config_DX11.ini.bak-run11` and `player\player.JSON.bak-run11`.

### Step 4: our layout files against the stock Studio-397 ones

**a. `.cam`: fixed.** One `TrackingCam` block compared key by key with `LochDrummond_Long.cam` and
`Joesville_Speedway.cam`. Our key names and their order were already the same as LochDrummond's
(`Fov` ... `MinimumFOV`, including `mPostProcessPresetIndex` and the eight `ShadowParams`). Two differences:
- Both stock files start with the line `//[[gMa1.002f (c)2016    ]] [[            ]]`. Ours had none.
- LochDrummond ends each block with `MaximumZoomFactor=(0.010000)`. Ours had none (Joesville has none either).

Both were added in the `BLOCK` template in `pipeline/cameras.py`; the file was regenerated with `python pipeline/cameras.py lap`.
Values that differ but were not changed, for the record: ours `Flags2=(1)`, stock `(0)`; ours
`MaxShadowRange=(1500)`, stock 450 to 500; ours `TrackingRate=(20)`, stock 0 to 10. Stock `.cam`
files also hold `StaticCam` and `AMBIENTSOUND` blocks; ours has only `TrackingCam`s.

**b. Loading screen, thumbnail, map: names were wrong, fixed.** A stock layout folder holds:

| File | Size | Ours before | Ours now |
| --- | --- | --- | --- |
| `<layout>_loading.jpg` | 1920 x 1080 | same name | unchanged |
| `<layout>Thmb.tga` (not `Thumb`) | 190 x 128, track outline on transparent | `<layout>Thumb.jpg` | `SnaefellMountain_LapThmb.tga` |
| `<layout>icon.tga` | 102 x 87 | none | `SnaefellMountain_Lapicon.tga` |
| `<layout>SMicon.dds` | 512 x 512 | none | `SnaefellMountain_LapSMicon.dds` |
| `<venue>Icon.dds`, beside the layout folder | 512 x 512 | none | `SnaefellMountainIcon.dds` |
| `swheel_trackmap.dds` | 128 x 256, map for steering-wheel displays | none | none (optional) |

No stock track has a `mini` file: `SnaefellMountain_Lapmini.tga` is no longer written. Our new files
are the same size in bytes as the stock ones. Fixed in `pipeline/package_files.py` and re-run.
`windows/build_mod.py` now also copies the venue-level `.dds` into the venue folder.

**c. VisGroups: ours are different. Not edited; the right numbers are:**

| Detail | Ours (`VIS` in `pipeline/rf2_files.py`) | Stock pattern |
| --- | --- | --- |
| Always | none | `32`, or none (race surfaces, walls) |
| Hidden at Low | `1` | `32 + 4 = 36` |
| Hidden at Low and Medium (High and Full) | `3` | `32 + 2 = 34` |
| Full only | `7` | `32 + 1 = 33` |

Evidence: LochDrummond, Joesville, the Bathurst mod and the old IoM mod give almost every scenery
object `VisGroups=(32)`. Objects that depend on the detail setting add exactly one of 1, 2 or 4:
- 33: pit-box props "LOD0", tents (the finest detail);
- 34: pit-box interiors, paddock props, the castle;
- 36: parked vehicles, ambulances, a tree wall.

Joesville has one 38 (2 + 4); no file has 3 or 7. Bits from 64 up hide an object in a session. For
example, LochDrummond's race crowd is 96 (64 + 32) and its practice crowd 416 (256 + 128 + 32).
Which detail level each of 1, 2 and 4 cuts in at is inferred from what the stock objects are, not
seen in the game. Confirm by switching Track Detail with a 33 object and a 36 object in view. The pipeline fix: `VIS = {"low": 32, "medium": 36,
"high": 34, "full": 33}`, plus 32 on every other visual object.

### Step 5: photo textures

`textures.py fetch`: 14 photo sets from Poly Haven and ambientCG in 32 s. `textures.py lap --photo`
first stopped with `ModuleNotFoundError: No module named 'shapely'`. `styles.py` needs it; it is in
`requirements.txt` but not in the install list for this run. After `pip install shapely` it worked:
206 DDS files, **97.1 MB** of video memory, 112 materials, in 85 s. The run rewrote the five house
boards in `assets/hoardings/`; they were put back from git, as they are not config or data. Logos for
the 11 partner brands are not on this PC, so those boards are plain placeholders, as expected.

### Step 6: export and install

`python windows/build_mod.py --moddev`: exit 0, **18 min 5 s** for export and install together (about
8 min for v4's 3,901 meshes). The GMT step took about 18 min, the copy under a minute.

| | |
| --- | --- |
| GMTs | 6,313 meshes, 100 materials, none over the triangle limit. Per file: 7 to 110 s, slowest `scenery_s01` (558 meshes) |
| `TEX ... plain shader instead` | **None** |
| `TEX L2BUMPSPECMAPT0XT1: template ready ['sBase', 'sBase1', 'sSpec', 'sBump']` | **Yes**, and `L2BUMPSPECMAPT0` ready too |
| Cut-outs (`veg_crowns`, `veg_clusters`, `veg_shrubs`, `fence_wire`, and `hedge_edge`) | Exported with ColorKey and `Alpha_Reference` 191: no `TEX <mat>: cannot set ColorKey` line, which `export_gmt.py` prints on failure. That it survives into the game is check C |
| `.tdf` notes | Only the two known ones (`road_asphalt` also matches `asph`, `road_pitlane` also matches `road`) |
| Installed | `ModDev\Locations\SnaefellMountain`, 2.2 GB, with the new `.cam` and image names |

`out/SnaefellMountain/Assets/GMTs` holds 7,908 files for 6,313 meshes: GMTs from earlier builds are
never cleared, and they are copied to ModDev too. The `.scn` does not name them, so they are only
dead weight (and would go into a MAS). `build_mod.py` should empty the GMT folder before the export.

The track has not been loaded in this run. If it does not load, take the `.cam` out of the layout
folder first, as the steps say.

### Checks in ModDev

| Check | Result |
| --- | --- |
| A. Frame rate | **Not checked** (not driven). Prediction below |
| B. AI start, lap, line | **Not checked** in the game. File comparison below |
| C. Cut-out trees, shrubs, fences | **Not checked** in the game. See the export notes for ColorKey |
| D. Buildings, textures, brightness | **Not checked**. Texture memory 97.1 MB (budget 256 MB) |
| E. Road paint | **Not checked** in the game. Every item asked for is in `road_paint_items.csv` at the right place (below) |
| F. Yellow barriers | **Not checked** in the game. Long runs found in the geometry (below) |
| G. Replay cameras | **Not checked** in the game. Sight lines tested on the geometry; 14 cameras moved (below) |
| H. Scenery | **Not checked**. All 62 landmarks have the status "placed", including six footbridges, the tram car, the Bungalow station and the Grandstand |
| I. Drive | **Not checked** |
| J. Start area and menus | **Not checked**. Files: `RaceStart = 10:45` on 6 June 2026; sectors at 15,300 m (Glen Helen) and 38,169 m (Ramsey); new file names in 4b |
| K. Wet | **Not checked** |
| L. Track limits | **Not checked** |
| M. TDF | Surface swap test **not checked**. Stock blocks pasted below |
| N. Real Road | **Not checked** in the game. What the export would need is below |
| O. Install file | **Not built** (below) |

**A, predicted.** From `draw_budget.csv`, an object counts when its nearest part is in range and not
behind the car. The worst point is 2,250 m, between Bray Hill and Quarterbridge: 962,769 triangles and
900 objects at Full. Terrain alone is 463,468 of those triangles. At 41,000 m (the Gooseneck) the
estimate is 961,045 triangles and 736 objects. Low, Medium and High change the worst point by under
1 %, because only small things depend on the detail setting. `tools/view_budget.py` counts an object
by its centre instead: median 201 objects and 179 k triangles per view, peaks 505 objects (2,000 m)
and 373 k triangles (41,000 m). Both are within the guide budget (1.5 M, 1,200). If the game is short
of 90 fps, terrain is the first suspect.

**B, the `.aiw` against working files.** v11 has now taken up most of the run 7 list: `trackstate=395`,
`pitlanepaths=(2,3)`, `wp_pitlane=(1)` on all 12,226 waypoints, `wp_wpse` and `wp_pathflags` on every
waypoint, 4 paths, `autogengridf=(-1.0,11.00)`, `StartingStretch=20`. The predicted lap, `pathtime=1158.1`,
is 19:18.
- **Where the two keys live:** `DelayPitCrewLoad`, `ultracarefulyellow`, `SafetyCarReleaseDist` and
  `AIDraftStickiness` are in the `[Waypoint]` section header, after the `[AUX]` section and before the
  first waypoint: Bathurst lines 1094 to 1103 (`AIDraftStickiness=(3.0000)`), old IoM mod lines 363 to
  372, LochDrummond 850 to 859 (`(4.0000)`). Ours now has them in the same place, lines 429 to 433.
- **Still missing from ours:**
  - `wp_wpse=(1,<n>)`: two waypoints in Bathurst and the IoM mod, one in LochDrummond. All are on the
    pit-lane branch (`wp_branchID=(1)`, `wp_pitlane=(1)`), in the middle of the pit lane. Examples:
    `wp_wpse=(1,2096472812)` in the IoM mod, `wp_wpse=(1,2111685596)` in LochDrummond. Ours has `(0,0)`
    on every waypoint.
  - The `[AUX]` section with `LocationIndex=0`/`1`, `Pos` and `Ori` (two aux spots in every working
    file, with `auxspots=8`). Ours has `auxspots=0` and no section.
  - `wp_pathflags=(0,1)`: 1 waypoint in Bathurst, 3,298 in the IoM mod, none in LochDrummond. So it
    cannot be what the start needs.
- Other values that differ: `AIBrakingStiffness=(0.85,0.85,0.80)` (stock 1.0,1.0,0.9),
  `BestAdjust=1.16` and `MidAdjust=0.98` (stock 1.2 and 1.0), `pitspots=11` (stock 52), `startinggrid=32`.

**C/D, export side.** See Step 6 for the shaders and the ColorKey result. Brightness and repeat need the game.

**E, in the data** (`road_paint_items.csv`):
- roundels at 2,038 and 2,054 m and at 7,798 and 7,814 m (30 and 40, one each way);
- give-way at Quarterbridge, 1,933 m;
- mini-roundabouts at 2,700 and 58,920 m;
- zebras at 23,119 and 23,719 m;
- yellow box at 49,774 m.

Which way up and which way they point needs the game.

**F, barrier runs in the geometry.** The yellow blocks were chained into runs wherever pieces are
within 1 m of each other. That gives 227 runs: median 11 m, 90 % under 25.4 m, set 3.7 m and more
from the centre line. These runs are longer than a side-road mouth would need and are the first
places to look:
- 38,185 to 38,249 m (64 m) and 38,294 to 38,372 m (78 m), Ramsey;
- 32,430 to 32,482 m (52 m);
- 40,723 to 40,773 m (50 m), before the Gooseneck;
- 12,243 to 12,286 m (43 m), Ballacraine;
- 49,560 to 49,598 m and 50,000 to 50,037 m, the Bungalow;
- 54,210 to 54,246 m, Keppel Gate / Kate's.

**G, camera sight lines (geometry, not the game).** From every camera, a line was drawn to each of
its trigger points, 1 m above the road, and tested against the build's triangles: buildings, roofs,
walls, hedges, terrain, verges, bridges and side roads. Trees were counted apart, because leaf cards
have holes, so the tree figures are a worst case. No camera is under the ground (all are 0.2 to 9.7 m
above it). Before this run, 18 of the 39 named cameras had a solid object in the way of half or more
of their sight lines. These 14 were moved in `config/cameras.yaml` (comment `run 11`):

| Camera | Was | Now | Blocked by solid, before -> after |
| --- | --- | --- | --- |
| BrayHillBottom | L, 2 m high | R, 2 m out, 15 m high | houses 0.91 -> 0.18 |
| Quarterbridge | L, 3 m | L, 10 m out, 15 m | walls, houses 0.57 -> 0.00 |
| UnionMills | outside (L), 3 m | L, 2 m out, 10 m | houses 1.00 -> 0.14 |
| Ballacraine | L, 3 m | L, 5 m out, 15 m | houses 0.83 -> 0.00 |
| BarregarrowBottom | L, 1.5 m | R, 20 m out, 3 m | houses, hedge 1.00 -> 0.00 |
| KirkMichael | R, 4 m | L, 10 m out, 10 m | houses 1.00 -> 0.14 |
| Rhencullen | outside (R), 1.5 m | R, 20 m out, 15 m | houses 0.62 -> 0.25 |
| Ballacrye | L, 1.5 m | R, 2 m out, 15 m | houses, hedge 0.50 -> 0.00 |
| ParliamentSquare | L, 4 m | L, 10 m out, 15 m | houses 0.86 -> 0.43 |
| RamseyHairpin | R, 3 m | L, 20 m out, 3 m | bank, wall 0.80 -> 0.00 |
| Waterworks | outside (L), 3.5 m | L, 2 m out, 15 m | bank 0.71 -> 0.29 |
| GuthrieSMemorial | outside (L), 4 m | L, 2 m out, 3 m | wall 0.43 -> 0.00 |
| KateSCottage | L, 3 m | R, 2 m out, 3 m | wall 1.00 -> 0.00 |
| SignpostCorner | L, 3 m | R, 2 m out, 15 m | hedge 0.67 -> 0.00 |

Left as they were, because no side, distance or height tried was clearly better:
- BraddanBridge (walls 0.50; every clear spot is in trees);
- GlenHelen (0.50, a wooded glen);
- SarahSCottage (hedge 0.57; the clear spots are in trees);
- SulbyBridge (houses 0.50 everywhere tried);
- Verandah (bank 0.67 everywhere tried).

Named cameras with half or more blocked: 18 -> 5. The automatic cameras that are still blocked share
one height and distance (`auto` in the yaml), so they cannot be moved one by one:

| Camera | Station | Blocked |
| --- | --- | --- |
| Auto024 | 10,718 | 0.86 |
| Auto057 | 23,959 | 0.86 |
| Auto091 | 37,931 | 0.86 |
| Auto073 | 31,638 | 0.75 |
| Auto029 | 12,655 | 0.71 |
| Auto011, Auto049, Auto090 | 5,613, 20,614, 37,620 | 0.57 |
| Auto067, Auto140, Auto141 | 27,931, 58,660, 59,351 | 0.50 |

Every 50 m of road triggers a camera, so in the file there is always one on the car. Whether the car
can be seen is what the replay has to show. 15 m is a tall camera; if it looks wrong, 10 m is the next choice.

**M, stock TDF** (`ModDev\Locations\Joesville\Joesville_Speedway.tdf`). The whole stock `[TRACKVARS]`:

```
[TRACKVARS]
RoadDryGrip=1.00
RoadWetGrip=0.85
RoadmetalGrip=0.80
RoadDustGrip=0.90
RoadBumpAmp=0.001
RoadBumpLen=3.0
RumbleDryGrip=0.96
RumbleWetGrip=0.60
RumbleBumpAmp=0.003
RumbleBumpLen=2.0
HATFilterMaxOffset=0.003
```

The stock road `[FEEDBACK]` block:

```
// Roads
[FEEDBACK]
Wear=1.00 Dry=1.00 Wet=0.84 Roughness=(0.50,0.25) Resistance=0 BumpAmp=RoadBumpAmp BumpWavelen=RoadBumpLen Legal=true Spring=0 Damper=0 CollFrict=0.4 Sparks=1 Scraping=1 Sound=dry
Reaction=tiresmoke Tex=SMOKETire.tga Max=1024 Scale=(0.5,0.5,0.5) Growth=(2.5,2.0,2.0) ASDEnvelope=(0.1,0.7,3.8) Suspension=0.98 DestBlend=InvSrcAlpha SrcBlend=SrcAlpha
Reaction=skid Tex=skidhard.tga Max=2500 Pixel=NoReduceDetail Particle=Plane+Deformable+SingleSided DestBlend=InvSrcAlpha SrcBlend=SrcAlpha
Reaction=wetskid Tex=skidwet.tga Max=1024 Duration=0.40 Pixel=NoReduceDetail Particle=Plane+Deformable+SingleSided DestBlend=One SrcBlend=SrcAlpha
Reaction=spray Tex=rainspray.tga Max=1024 Scale=(1.3,0.02,0.02) Growth=(2.0,0.19,0.19) GrowthVel=(0.17,0.13,0.13) Power=0.41 RampSpeed=90 OffsetVel=0.10 ASDEnvelope=(0.01,3.0,2.0) DestBlend=InvSrcAlpha SrcBlend=SrcAlpha
Materials=road
```

Keys that mention wet, dry rate, drainage, puddle or groove, searched in the stock `.tdf`s (Joesville,
LochDrummond, `terrain.tdf`), the stock `.gdb`s and the stock `.wet`s:
- the `.tdf` has only `RoadWetGrip`, `RumbleWetGrip`, `Wet=` in each `[FEEDBACK]` line, and the `wetskid`
  and `spray` reactions;
- the `.wet` has only the `RealRoad*` presets and the per-session weather;
- **no key for drainage, puddles, grooves or a drying rate exists** in any stock file. The game's
  drying and puddles come from Real Road, not from these files.

**N, Real Road.** The race surface is exported with `L2BUMPSPECMAPT0XT1` and no Deform flag. To show
rubber and a wet sheen, the road GMTs need:
- the *Deform* flag (Real Road deforms the road mesh to store grip and water);
- a Real Road road shader (`L2IBLROAD` family) with its maps, set up in the ModDev Material Editor.

That is an export change (`windows/export_gmt.py` plus a material JSON), not a config one.

**O, `.rfcmp`.** The MAS files are built; the `.rfcmp` is not.
- `python windows/build_mod.py --skip-gmt --mas` made three MAS files in `out/mas`:
  `SnaefellMountain_GMT.mas` (551 MiB, the 6,313 GMTs named in the `.scn`),
  `SnaefellMountain_MAPS.mas` (48 MiB) and `SnaefellMountain_Lap.mas` (1 MiB). The layout MAS holds
  the layout files, `CREDITS.txt`, the new images, the `.tdf` and, after a change to `build_mod.py`, `SnaefellMountainIcon.dds`.
- Before that, the 1,595 old GMTs in `out/` that the `.scn` does not name were deleted, so they are
  not in the MAS. The copy in ModDev still has them.
- `ModMgr.exe` does have a command-line build, `-b[DatFile] [index]`, which builds a component from
  MAS2's package file (`cmpinfo.dat`: `[Component]`/`[Package]` blocks with `BaseVersion`,
  `CurLocation`, `NumLocations`, `Location`, `NumMASFiles`, `MASFile`, `IconFile`, `SmallIconFile`).
  It was tried with two layouts of that file and indices 0 and 1. Each time it exited with code 0
  and wrote nothing. ModMgr prints nothing to a console, not even for `-h`, so the reason can't be
  seen. A `cmpinfo.dat` that MAS2 itself saves would show the exact layout, and after that `-b`
  could be scripted.
- Values for the MAS2 form: name, version, author and description from
  `build/lap/packaging/package.txt`, the icon `packaging/icon.png`, type Location, and the three MAS
  files above. Installed track manifests on this PC use `Type=1`, `Origin=0`, `Category=0`.

One thing to correct: `CREDITS.txt` still says "Adverts:
Fictional brands made for this project". Since 8 Dec the boards carry partner brands, so that line
in `pipeline/package_files.py` needs rewording in the cloud build.

### In the game (8 Dec, after the export)

Launched with `Bin64\rFactor2 Mod Mode.exe +path=".\ModDev" +trace=3` at 7680 x 1440, Full detail.
The rF2 Steam update installed at 11:19, just before the first launch.

| Attempt | Result |
| --- | --- |
| 1. Race, with AI (the log shows 9 AI cars being loaded), with the `.cam` | The bar filled in about 75 s, including the first build of the collision cache: `SnaefellMountain_Lap.cbash`, **199 MB** (LochDrummond's is 8 MB), and `.rrshd` 1.2 MB, both done 70 s into the load. Then it hung: not responding, one CPU core at 100 %, memory flat at 3.3 GB for 5+ minutes. Ended from Task Manager. The trace stops at 77 s while the AI liveries load, because the log is only written in pieces and the last part was never saved. No track error in what was written |
| 2. Same, `.cam` parked in `ModDev\_run11_parked` | **Same hang.** The `.cam` is not the cause |
| 3. Stock LochDrummond, same settings | **Loads and drives.** So the triple-screen settings and the rF2 update are not the cause |
| 4. Our track, **0 AI** | **Loads and drives** |

**The hang is in the AI or grid setup with AI cars on our track.** The v11 `.aiw` is the prime suspect
(it changed most since the last build that loaded with AI, v5). The pit branch was checked offline and is
sound (45 waypoints, rejoins the racing line, no loop; the racing line closes after 12,159 waypoints).
Load time is a pass/fail requirement: this PC is faster than the Sim Centre rigs.

**Driver's first impressions** (Chris, 0 AI):
- The flow of the track is very good. The road paint is exceptionally good.
- **Everything is very green, the tarmac most of all.** The texture files are neutral (`road_asphalt`
  base 123,123,120; grain 185,185,184) and so are the road's vertex colours (0.90 grey), so the tint
  comes from the material in the game. The rear-view mirror, which draws without reflections, shows
  grey tarmac. The trace names the shader as `ps30_blinnBumpCmapSpecMapAddAlphaReflectT0lerpT1VertexAlpha`:
  it adds a cube-map reflection scaled by the base map's alpha. Our base maps are DXT1 (alpha 1
  everywhere), so the road probably reflects 100 % of the green environment map. Test: Environment
  and Road Reflections off. Fix in the export or textures: give the base maps an alpha that sets the
  reflection amount (low for tarmac, about 0 for walls and grass), or turn the reflection off.
- **Bumps are far too sharp**, like speed bumps: the car is launched.
- Scenery is underwhelming:
  - tree trunks have no texture;
  - too little trackside furniture and environment: you see through the tree line into the void;
  - every road sign is the same post with a blue square;
  - some junctions are missing, such as the crossroads at the bottom of Bray Hill.

### What run 11 changed

- `pipeline/cameras.py`: `.cam` header line and `MaximumZoomFactor` (4a; the user asked for this template fix).
- `pipeline/package_files.py`: stock file names and sizes (4b; the user asked for this).
- `windows/build_mod.py`: copies `<venue>Icon.dds`.
- `config/cameras.yaml`: 14 named cameras moved (G).
- Nothing generated was edited by hand.

### Real Road on the meshes: not done

`docs/track-settings.md` says Real Road needs the road GMTs exported with *Deform* and a Real Road
shader. `windows/export_gmt.py` still uses the template's `L2DIFFUSET0` shader with no Deform flag.

## Run 12 (full-lap-v12 on grip-and-events, 8 Dec), interim

Same PC and ModDev settings as Run 11 (triple 7680 x 1440, Track Detail Full). Interim: the race
start (A), load times (B), fps at the listed places (C) and checks D to L are still to drive.

### Setup and export

- `hoardings.py`: logos missing: none. `textures.py lap --photo`: 225 DDS, 186.4 MB; alpha is the
  reflect amount (road 0.04, grass 0, water 0.5).
- Export and install 30 min 53 s: 9,855 meshes, 103 materials, 0 plain-shader lines, 0 cannot-set,
  0 over-limit; `road_signs` exported as a cut-out. Install 2.2 GB.

### A. AI (Practice sessions so far, not a race)

| .aiw | Loads with 9 AI | Pit box warning |
| --- | --- | --- |
| v12 as built | yes, 8 min and a clean exit: **the Run 11 hang is cured** | "No pit box waypoints found! AI Cars will be unable to pit" |
| `aiw_variants/box_stubs_v5_selfloop.aiw` | yes | **gone** |

Both sessions were Practice, so lights and the race start are still untested. Still logged in both:
"Could not find glow STARTGLOW/PITGLOWIN/PITGLOWOUT" and "less than 3 paths". New: a
**"Speeding In Pitlane" stop-go on the open road at 166 km/h**, so some racing-line waypoints (or
the pit-lane boundary) still count as pit lane. ModDev now holds the v5_selfloop file under the
layout's name.

### C. Frame rate (Practice, 9 AI, triple screens, Full; RealTimeLogging_PT.csv)

| Measure | Value |
| --- | --- |
| Median | 234 fps |
| 5 % of seconds below | 167 fps |
| Worst minute (420-480 s) | about 159 fps |
| Worst single second | 64 fps (a hitch) |
| Main-thread frame time | median 4.1 ms, p99 7.7 ms |

### Offline: things on the carriageway (vertices more than 1 m inside the road edge, 0.05-3 m up)

- RaceDay kit at 59,830-59,860 m (Governor's Bridge), about 300 vertices within 0.3 m of the centre line.
- Shrubs at 39,360-39,480 m (Ramsey Hairpin); Furniture at 14,300 and 60,540 m; Signs at 23,550 and 38,300 m.
- 254 stretches where tree leaf cards overhang the road 0.1-3 m up.

### E (offline). Bumps as built (`road_events_built.csv`)

Bottom of Bray Hill and the Glen Duff crest were built at 0.00 m height (the event did nothing);
Ballaugh peaks at 1.5 g. The driven verdict is still to come.

### Lap stills (`windows/capture_lap.ps1`, 510 stills every 2 s, 51 reviewed)

Windows HDR was on, so the stills are washed out and yellow-green: the colours below are not
evidence (the road looked grey to the driver, not yellow). Shapes, sizes and layout are reliable.
In order of how much they hurt the look:

1. **Hedges are flat green boxes**: vertical walls 3-4 m high with sharp square tops and ends, one
   tiled leaf texture, on nearly every rural stretch, often both sides. The Manx hedge is a sod or
   stone bank (1-1.5 m) with grass, gorse, ferns and an uneven top, and often a hawthorn line above.
   This is the biggest single realism gap.
2. **Untextured solid blocks**: plain pale yellow or lime cubes 1-2 m across in verges and gateways,
   many per km (seen at 220, 240, 640, 660, 680, 780 and 860 s). A material with no texture, or
   placeholder furniture (bins, boxes, pillars?).
   Probably most are the race-day padding round poles (`bale_wrap`: one 1.3 x 1.1 x 1.8 m block in the
   `pot_buff` atlas cell, placed beside every pole within 3-4 m of the edge). v14 replaces it with a
   red-white padded sleeve round the pole, as the films show.
3. **Buildings are plain boxes**: flat walls, a few small windows, few doors; no sills, gutters,
   chimneys, porches or shop fronts (one shop front seen). Terraces repeat the same face. Some stone
   faces are good.
4. **Trees**: trunks are straight columns with no taper or branches, some very pale and wide;
   evenly spaced rows look planted; many trunks or posts are bright orange-red (280, 640, 660, 820,
   880 s). Leaf cards close up show big flat leaves.
5. **Stone texture too large** on some walls and rock cuttings: stones about 1 m across in a
   crazy-paving pattern (260, 280, 880 s). Walls with the smaller stones (560, 640 s) look right.
6. **Ground**: banks with stretched, smeared textures (380, 740 s); faceted low-poly hills beyond the
   hedges (640, 860 s); the moorland above 230 m reads as beige gravel, not heather and grass (1000 s).
7. **Railings and kerbs**: pedestrian railings bright yellow everywhere, kerbs cyan and black,
   post-and-rail cyan. Partly HDR, but the railings should be grey or galvanised, the kerbs black and
   white.
   CORRECTION (8 Dec, after the knowledge review): the yellow "railings" are the race-day crowd
   barriers, yellow by Chris's decision (final). Not a fault. Kerb and post-and-rail colours are HDR.
8. **A dark crack along the centre line** on almost every stretch, the same each time. (Road paint
   itself: unchanged and good.)

What reads well: signs now vary (triangles, give way, 40 roundels, chevrons, street plates such as
"GLEN VINE ROAD"), telegraph poles and wires, junction mouths with arrows, the open mountain with
wire fences and walls, the Grandstand hoardings.

## Run 13 / v14 (8 Dec, Windows owns the project; built locally)

### What was done without the driver

- **v13 export** into ModDev: 12,728 meshes, 112 materials, 0 plain-shader / cannot-set / over-limit
  lines, 34 min. Not yet driven.
- **Race start, desk checks.** The cloud's first guess is ruled out: the stock Loch Drummond and
  Joesville `.AIW` files in ModDev also set `wp_pitlane=(1)` on every waypoint. Our grid order matches
  stock (pole nearest the line). Still differing from stock: `pitspots` 11 (stock 52), 4 paths (stock 5),
  first waypoint score 0.0 (stock: the lap length).
- **`windows/race_test.py`**: drives the game's own menu service (REST on localhost:5397, paths read
  from `Bin/Bundles/*.jar`): pick track, set AI count, start, skip to the Race, get in the car, log phase
  / lights / cars moving from shared memory, then `quitGame` for a clean exit and full trace.
  `--aiw` swaps in a variant for one run. **The unattended launch stopped before the game window**:
  no process, no crash event; most likely Steam's "launch with arguments" prompt, which needs a click.
  So the control race (stock track) has still not been run.
- **v14 build** (all generators run locally on this PC, about 15 min, then textures):

| | v14 | v13 |
| --- | --- | --- |
| Meshes / triangles | 13,309 / 7.76 M | 12,728 / 6.72 M |
| Worst 180-degree view, Full | 1.26 M triangles, 1,310 objects | 1.08 M, 1,281 |
| Textures | 251 files, 199.8 MB | 243, 197 MB |
| Collision | 1.04 M triangles, `.cbash` about 63 MB | 1.03 M, 62 MB |

  A first try with the fine terrain out to 400 m put 722,000 terrain triangles in one view; 250 m
  with the cubic elevation reading is the compromise. The object count is 9 % over the 1,200 guide
  (v13 was 7 % over; v12 ran at 234 fps median).

### v14 changes (from the Run 12 stills and the film log; all ESTIMATED unless said)

1. Hedges: on a 0.7-1.3 m grassed sod bank where the stretch has sod hedges (`sod_hedges`, 522
   hedges), tops swelling and dipping by a quarter over 20-40 m (`hedge_top_vary`), and 893 hawthorn,
   ash and elder trees standing out of them every 20-70 m.
2. Road: the centre joint shows on about a third of resurfacing runs, at a slightly different
   offset each, and the cracks are fainter and rarer; the 512 m macro tile no longer repeats one crack.
3. Moorland: greener procedural grain (moor grass, rush tussocks, dark heather); the
   mud-and-leaves photo is off the list; `scrub` lum 82 -> 74.
4. Terrain: elevation read with a cubic spline (`elevation.dem_order: 3`), fine 10 m grid out to
   250 m (was 200).
5. Houses: sills and gutters; 451 gabled porches; shop fronts on some village terraces
   (`shop_share`: Kirk Michael, Ballaugh 0.15, Ramsey 0.3); each 4.5-6.5 m of a terrace front its own
   paint colour.
6. Roadside corridor UVs measured along the slope, so banks and cuttings are not stretched.
7. Race kit in the film colours (`race_colour` in `scenery.py`): blue air fences at Braddan and Sulby
   Bridge, white on the Mountain, red-white at Keppel Gate; white-, orange- and red-white-wrapped
   bales where the log says so; poles padded red-white instead of the pale 1.3 m block.
8. Junction mouths: 439 gate piers at farm and private entrances (whitewashed or stone), 224 splayed
   stone wall returns at side roads.
9. Railings: galvanised grey unless the log says black or white (the logged ones are white, as
   filmed). The yellow "railings" in the Run 12 stills are the crowd barriers: yellow by decision.
10. `windows/lap_sheets.py`: one sheet per named corner with the slow-lap and Hickman frames (from
    the placed frame times) and our still at the same place (needs a lap captured with
    `rf2_state.py` running). Sheets go to `out/sheets` (private).

Also: trees with flared five-sided trunks and jittered positions, rock-face texture at half size.

### To do with the driver

1. Click OK on Steam's prompt and run `python windows/race_test.py --track Drummond` (control),
   then `--track Snaefell`, then the variants with `--aiw build/lap/aiw_variants/<file>`.
2. Drive v14 with `capture_lap.ps1` and `rf2_state.py` running, then `lap_sheets.py --capture`.
3. Load time and `.cbash` size.

## Run 14 (8 Dec evening, v14, race-start tests with Chris at the PC)

### Race start
- **Control passed**: Loch Drummond Long, 5 AI, same ModDev and `player.JSON`: grid walk, countdown, 5 red
  lights, green at 11.6 s, AI drive off. Grid lap distances -10, -17, -24, -32, -39, -47 m (7 m stagger).
  So ModDev is fine; the fault is in our track.
- **Snaefell (v14) reaches green now**: grid walk, countdown, 1 light, green, but **no AI moves** and all
  are retired at 30 s ("exceeded stationary time"), as in every run since Run 5. The countdown only starts
  once the player is in the car (`/rest/garage/drive`); earlier runs may never have got that far.
- Steward line-up on Snaefell: all six cars at lap distance **-2.4 to +0.1 m**, about 1 m apart, the
  cars further back scored *higher*. Our `[GRID]` spots are fine in 3D (rows ~9 m, lanes 5.8 m, heading right).
- Tried and **ruled out**: waypoint 0 scored `(2, lap length)` as stock (ours was `(0, 0.000)`).
  Generator changed (`aiw.py score()`, kept: it matches stock), installed; line-up identical to the decimal.
- The paths warning, `After plugin` and `lane=` lines also appear on the stock track: not a symptom.
- Chris saw the grid formed properly on the boxes (gantry out of view), then every AI went back to the
  garage. So the cars are placed right and the game *measures* them wrongly: its lap distances are about
  -2.9 + 0.1 x (metres behind the line) in one lane and -3.9 + 0.1 x in the other (real: -10 to -35 m).
- **`v5_like_should_load.aiw` (19:14): no change.** Same line-up to the decimal, green, no car moved,
  5 retired. It changes main `wp_pitlane` 0, `pitlanepaths` (1,1), trackstate 4507, no `[AUX]`, no extra
  header keys, near pit branch pointer: none of these is the cause. The other 7 variants were not run.
- Next ideas (not tried): the `[GRID]` / `[ALTGRID]` / `[TELEPORT]` sections against stock (counts, order,
  `startinggrid=32`, ALTGRID empty in stock Drummond); `wp_pathinfo2` time/speed values on the last
  waypoints before the line; a race with the grid moved 100 m back (`config/track.yaml` `session.grid`).

### Tools (all in `windows/`)
- `race_test.py`: track id must be posted unquoted (the menu's axios sends it as a form body); closes Steam
  first (with Steam already open the game never appears; with it closed it starts Steam itself, menu in 13 s).
  Its "STARTED / cars that moved" verdict is wrong: it counts cars placed on the grid. To fix.
  `quitGame` waits for the race to end; Chris closed the game by hand once.
- `rf2_state.py`: scoring buffer is 12 + 548 + 128 x 584 bytes; asking for more gives "Access is denied".
- `build_mod.py --moddev` now also copies `SMC_amb_*.wav` into `ModDev\Sounds\Ambient`: the game reads
  `AMBIENTSOUND FILE=` there, not in the layout (trace: "Could not find audio file"). Releases will need
  the same (sound files in a component the game searches). Caterham and commentary wav warnings are stock.
- `lap_sheets.py` films-only works (`--only Ballaugh`); the Hickman frame there is off by some 100 m.

### Look (Chris, 8 Dec): "the track still looks terrible", tarmac still green
- Road colour textures are neutral grey (mean RGB ~125): the green comes from shading, material or
  lighting, not the texture. Not yet diagnosed.
- Agreed: a comparison loop, game against film. Claude prepares capture (`capture_lap.ps1`,
  `rf2_state.py`), Chris drives a few minutes with HDR off, then `lap_sheets.py --capture` and analysis.
- Budgets: Chris asked if they hold realism back; partly (1024 px macro textures, 256 MB nearly used,
  terrain fine zone 250 m), but not the green road or box shapes. Decision: keep the budgets for now.


### 10 Dec: test bed and the colours
- `TestBed.exe` (repo root, `windows/testbed.py`) works end to end. First run: the Mod Mode process exits and
  Steam relaunches it, so the test bed thought the game had closed after 3 s; fixed (60 s without a process).
- **Lap distance is broken everywhere**: in a 2-minute drive at up to 146 km/h, shared-memory `mLapDist`
  stayed -3.4 to +2.8 m (`out/rf2_state_20261210_2009.csv`). Likely the same fault as the race start.
- Chris: the stills (overexposed, yellow-green) match what he sees. Cause candidate: our `.scn` adds its own
  white directional sun, `AmbientColor=(100,100,100)` and fog on top of the game's sky lighting; the stock
  Loch Drummond scene has none of them (its 26 lights are night lamps). New `scene_lighting: game` in
  `config/track.yaml` (default) leaves them out; `fixed` puts them back. Installed in ModDev; to be seen.


## v15 (10 Dec, in ModDev; layout files and road textures only, meshes as v14)

From `docs/reviews/review-v14.md` and Run 14. Not yet driven.
1. **`.aiw` as stock** (`pipeline/aiw.py`): a two-waypoint branch per grid spot (branches 2-33), its lead-in
   hung off a racing-line waypoint's third pointer; pit boxes (branches 34 up) tied to the lane both ways;
   stock header order; wp 0 scored 0.05 m short of the lap. 12,290 waypoints. Variants for bisecting in
   `build/lap/aiw_variants` (`v14_structure`, `no_grid_branches_v14`, `box_links_none_v14`,
   `header_order_v14`, `spacing_10m`).
2. **Pit gates** `xpitin`/`xpitout` respond `PITSTOP` (were `TIMING`).
3. **Lighting from the game** (`scene_lighting: game`): no own sun, ambient or fog in the `.scn`.
4. **Shadows** (`performance.shadows` in `config/track.yaml`): 5,149 solid, 716 cut-out casters; mid-distance
   trees off. Main frame-rate risk of this build: measure.
5. **Road reflection off** (test): `reflect: 0` on the 7 road materials in `config/materials.yaml`. If the
   road turns grey, reflection was the green; then tune a small value back.
Tools: `race_test.py` verdicts LOCALISED / STARTED; `rf2_state.py` logs every car
(`out/rf2_cars_*.csv`); `tools/aiw_bisect.py` makes stock Loch Drummond variants.

To check: race test on Snaefell (LOCALISED, STARTED); road colour with HDR off; fps with shadows at
Quarterbridge, Ballaugh, Glen Helen, Creg; "Speeding In Pitlane" gone.


### v15.1 (10 Dec, `.scn` only, from `docs/reviews/review-v15.md`)
- `IRRADIANCE_PROBE=IRRAD_GLOBAL` at the start (every stock scene has one; Studio 397 call it required):
  the ambient light source, a new suspect for the yellow-green cast. `ReflectPlane` as stock.
- `race_test.py`: STARTED counts only distance driven on the road (steps under 60 m, out of the pits, not
  finished/DNF, moving), so a retired car moved to its garage no longer passes; RETIRED reported;
  LOCALISED also judged at green. `rf2_state.py` logs `finish` and `speed`.
- Still to do from the review: `ShadowGroups` by kind; `REFLECTEDENV` (wet road); `.aiw` 3D scores and
  pit-lane-to-lap links if v15.1 is NOT LOCALISED.

## v16a (10 Dec, full rebuild; from `docs/reviews/review-v15.md` 2.4 and 4.3)

Not yet in ModDev (Chris was testing v15.1). All values ESTIMATED until seen in the game.
1. **First PBR material** (`pipeline/materials_json.py`, `config/materials.yaml` `pbr:`): `road_asphalt` gets
   `Assets/Materials/road_asphalt.json`, shader `L2IBLROAD`, which the game uses in place of the GMT material
   of that name. Proof step (i): albedo (colour sRGB 92, roughness 0.84 in alpha), the grain normal and an
   AO/specular map switched on. Overlay (512 m wear macro), road details (dust at the edges, two wheel tracks
   per lane, wear, puddles), groove, marble/dust and wet maps are written and named in the file but switched
   off. Real Road rubber, marbles, dust and rain effects on. Files: `smc_*.dds` in MAPs.
   `build_mod.py` installs the JSON and maps even with `--skip-gmt`.
2. **ShadowGroups** by kind (`performance.shadows`): walls, bridges, tree hulls cast at every shadow setting
   (15); buildings, roofs, hedges Medium up (14); race-day kit, poles, furniture, parked, spectators, rail
   High up (12); shrubs Max only (8). The player's shadow setting now sheds load.
3. **Tree shadow hulls** (`TreeShadow_*`, `scenery.tree_shadow_m: 60`): per tree within 60 m of the line an
   invisible 20-triangle blob and trunk, `ShadowObject=(Static, Solid)`, group 15. `TreesNear` leaf cards no
   longer cast. Under trees the road should be dappled at every detail level.

To check, one at a time:
- Road: is `road_asphalt` grey and lit like Loch Drummond's road (HDR off, still at Quarterbridge and the
  Mountain)? The other six tarmacs still use the old shader: the joins show the difference. Is the material
  name matched (log line about `road_asphalt.json`, or the Material Editor at
  `http://localhost:5397/materialeditor/index.html#/` listing it)? Then switch `overlay` and `details` on
  live in the editor and note what each does.
- Shadows: tree shade on the road at Glen Helen, Lezayre, Ballaugh at High and Max; fps at shadow Low,
  Medium, High, Max at Quarterbridge, Ramsey and Glen Helen.

## Lap distance 0: the timing gates (10 Dec, from the v15.1 drive and two Fable reports)

- Seen: in Chris's 21:03 drive the player's lap distance stayed within ±3 m over 8 km; shared memory track
  length read 0.0 once the session ran; the trace logs `TimeIntoLap: -1.00 ... PredictedLapTime: 0.00` at
  9.4 km. All 19 Snaefell results XMLs hold `<TrackLength>60795.9` but **no `point=` line in any run**;
  Loch Drummond's do, and so do the reference IoM mod's (60,768 m, nine AI timed within two minutes, same
  PC). So: the game never sees a car cross our gates, no lap starts, and the lap distance stays 0.
- The grid is right (pole 10 m behind the line). The waypoint graph is right (12,159 steps back to wp 0).
- Gate GMTs: stock `xfinish` is a plane about 137 m across, from 10 m below to 15 m above the road, header
  flags 0. Ours spanned only the road, 0 to 5 m up, flags `0x04000020` (Lit at night + TriList, as all our
  GMTs; TriList is in no stock GMT). Fixed in the generator: gates as stock in size, two-sided (`timing.gate`).
  Flags not yet changed: next suspect if the bigger gates still do not time.
- The reference mod's v2.03 fixed a "no timing" bug by moving the pit-exit gate further from the finish;
  ours is 50 m after it. Next suspect after that.
- Waiting tests, in order: new gates alone (export `--only track_gates`, five GMTs into ModDev);
  then `out/aiw_tests/spacing_10m.aiw`, `score_3d.aiw`, `score_3d_heights.aiw` (`tools/aiw_rescore.py`).
- Also seen in the 21:03 trace: a 60.7 s stall then `AIW DEV- reseting Waypoints for grid and pit because
  they are found to be different than set locations` and `No pit box waypoints found!`: a load-time defect of
  the v15 `.aiw` to fix separately.

### Result, 21:35 race test: FIXED (seen)
New gates (five GMTs exported `--only track_gates`, copied into the v15.1 install; `.cbash` moved aside so the
game rebuilt it; old files in `out/gates_test/v15_backup`). Green at 21:35:16; four AI drove 4.4 to 6.1 km in
2 min 15 s; LOCALISED (grid read within 3.4 m, no spread); track length now 60,833.4 m in shared memory (the
game's own 3D sum; was 0.0). One AI retired: it started two rows behind the unattended player car on the same
side, stopped behind it after 5 m and was retired at 38 s: a test artefact. Chris watched the AI drive away.
Not yet seen: a timed lap or sector (the results XML was not written: quit hung 4 min and was forced; the
older XMLs give every AI "DNF Fuel"). The race test should put the player car at the back or in the pits.

## Reference: the Jim Pearson / Xiang rF2 conversion (Workshop 2261065561), 10 Dec

Third-party, encrypted, kept in `reference-files/` (git-ignored; never copy anything from it). From its public
Workshop description (Steam API, 10 Dec; change notes not yet read):
- **60.72 km, up to 48 cars, AI race it** (rebuilt fastest, left, right and block paths). So a full-length lap
  with working AI is possible in rF2: length alone does not explain our lap distance 0 (seen: their claim).
- **Timing starts at the pit exit** ("out lap timing"); a car that leaves the garage before the pit opens is
  never timed, and each exit from the garage counts as a lap. Their own workaround for the length; worth
  knowing for our start and pit gates.
- **World origin near the Mountain Box** (centre of the course): the game shakes the view further from the
  origin (float precision). Ours is at one end; to check: where is our origin, how far is Ramsey from it.
- **Real Road mesh at 0.9 to 1.0 m**, 10 cm crossfall (2.7 %); all materials PBR (IBL shaders); a 120 km
  collision wall round the whole drivable area; LOD set for the cockpit view (LODMultiplier 1.0).
- Also a "Rally" layout cut into seven 15 to 19 km stages.
- Where we can beat it: its road is the pre-2006 road (before Windy Corner and Brandish were widened), from
  a GPL track begun in 2005; few trees (only some converted to billboards); textures kept from GPL.

## v16b (11 Dec, full rebuild overnight; 2025 dressing and the object budget; `build/lap/CHANGES.md`)

- Installed in ModDev; v16a kept in `out/backup/v16a`. Not yet driven.
- Worst 180-degree view, full detail: **1,132 objects** (v16a 1,306; budget 1,200), 1.28 M triangles, from
  `scenery.chunk_merge` (BldBack 4, Roofs 2, Buildings 2).
- Flag panels: 24 of 41 placed (two targets picked the same corner, or the spot was blocked). Fixed in the code after
  the build (falls back to the next-nearest free corner); from v16c.
- **Heights, ICESat-2 (seen, all 47 passes 2022-25, `tools/check_heights.py`)**: laser minus Copernicus on 7,434
  open-ground points: median +1.28 m, MAD 0.70 m. Most points are below 100 m altitude (+1.44 m there); above 100 m
  +0.14 to +0.22 m. So our absolute level is about 1 m low near the coast and right on the hills. Only 3 laser points
  lie on open road: too few to judge the road. No correction: an even offset of a metre does not change how the
  road drives, and the low-ground figure may be Copernicus reading short crops as ground (estimated). Revisit if a
  surveyed spot height (OS benchmark, Snaefell summit) disagrees.

## 11 Dec: films against the build (reason for the colour and road-data changes)

Five films logged by Fable (`docs/film-*.md`). Chris: aim for the modern look the films agree on.
- **Green tarmac, a material cause (seen, `docs/film-2026-explained.md` 3)**: real dry tarmac on the course is neutral
  to slightly cool grey (drone samples, e.g. Kirk Michael 120,130,128; shade 48,52,53). Every one of our tarmac
  colours had blue lowest (olive), and `tarmac_shaded` / `tarmac_bshade` had green highest. Changed in
  `config/materials.yaml` to neutral-cool (e.g. road_asphalt 91,93,96; tarmac_shaded 77,80,84). Lightness unchanged
  (ours sits in the film's range). This is the reason for touching the road's colour.
- Grass: Sentinel-2 tints are bluer than the films (blue 68 % of green; films 25-50 %): `tint_mul` 0.8 on blue
  (moor 0.72). Stone walls darker (100,94,85). Weathered kerb black 52 (was 34).
- **Course length is right** (seen, `docs/film-2016-higgins.md`): speed-integrated distance agrees with ours within
  35 m on all 19 stretches between anchors. Leave it.
- **Start line ~145 m early? (Chris to decide)**: the 2016 timer starts at our 60,600-60,650; the 2025 onboard has the
  Grandstand tower 70-90 m after the launch, where ours puts the Grandstand before our line. Two films agree; moving
  the line moves the gates, grid, pits and AIW, so not done without Chris.
- **Road width (Chris to decide)**: three films agree that 7.3 m everywhere is too wide on the open A3 and the
  Mountain (about 6.3-6.8 m) and too narrow on Glencrutchery Road (8-12 m). Each film's scale is weak (6-20 %).
  One tape measurement (4.5 km, or the Mountain Mile) would fix the scale.
- **Centreline kinks (Chris to feel)**: heading turns sharply over 10 m inside a gentle bend at 9,311; 20,908;
  27,492 (Ballaugh Bridge, may be real); 33,027 (Kerrowmoar: 31 m radius inside a 71 m bend; the 2016 car is flat
  there at 109+ mph); 38,567; 51,767 (kink before Windy). Road shape, so not changed without Chris.
- Pace notes corrected (boards, posts, cameras only): Kate's Cottage 54,620; Cruickshank's 38,450; Glen Duff and
  Glen Tramman swapped.
- **AI speed over crests (after v16d, `ai.crest_unload_max` 0.6 -> 0.85)**: on straight crests the AI's speed cap
  (keep 40 % of the weight) held it to 126-139 mph where the 2016 record car does 160-174 (seen,
  `docs/film-2016-higgins.md` 3). Now Ago's Leap 151, Crosby 150, Bishopscourt 153; AI lap estimate 19:16.8 -> 19:11.6.
  The line itself is unchanged. Still slow (racing-line radius, not crests): after Handley's 117 / 157, Barregarrow
  bottom 121 / 137, Kerrowmoar 86 / 116 (line radius 116 m), 26th Milestone 85 / 125, Verandah 113 / 145, Ballacrye
  108 / 165 (sharp DEM crest in a bend). Those need the road shape checked, not the speed model.
- Mile boards counted from station 0 until d80edfc; from v16e they count from the timing line.

### Worst view (Douglas, 2.0 km) by layer, for tonight's fps (11 Dec, computed from v16e objects.csv)

866 drawn-or-collision objects in range ahead (pipeline estimator: 1,139 drawn with its own rules); 295 cast
shadows. Largest: Trees 99, Roofs 72, BldBack 62, Buildings 60, verges 104 (+104 collision), Walls 40, FarBuildings
36, Horizon 34, Terrain 27, RaceSurface 26, TreesFar 24, RaceDay 22, Mist 21. Shadows render within 500 m only
(`MaxShadowRange`). If fps at 2 km is under about 160 on the test PC (TT rig: RTX 3080, 5800X3D, 5760 x 1080 at 120 Hz), cut in this order,
one at a time, measuring each (`config/track.yaml performance`): (1) Roofs and BldBack shadows to High up (groups 12);
(2) mid Trees draw range 2,200 -> 1,500 m in town; (3) FarBuildings to High detail; (4) Walls shadows to Medium up.

### Load times so far, from the traces (11 Dec, `windows/load_time.py`; seen)

Scene load (track meshes, textures, collision; no user input in it): **11-12 s warm** (8 and 10 Dec repeat loads),
**52-112 s cold** (first load after an install: 64 s on 8 Dec, 52 s and 112 s on 10 Dec; likely the collision
cache being built). AI related-waypoint pass about 1.0 s every time. Whole wait, scene to cars on the grid: 25-30 s
warm, 66-131 s cold, but the middle phase sometimes takes 33-65 s, which probably includes time in the menus, so
only the scene phase is a clean number. Pass mark (agreed by Chris, 11 Dec): warm scene load under 20 s
on the test PC, which allows for the rigs' slower CPU and disks. The test bed now prints this after each run.

### One road shader, ready for after the sRGB A/B (11 Dec, computed)

`pbr.road.materials` in `config/materials.yaml` is a plain list: adding `tarmac_bumpy, tarmac_shaded, tarmac_bshade,
tarmac_rubbered, tarmac_worn` (and `tarmac_highgrip` if it is used) moves them to the L2IBLROAD shader with marked
albedo, with no code change. Cost: about 5.6 MB albedo plus overlay each, so textures 215 -> about 250 MB, well inside the
1 GB budget (Chris, 11 Dec), so no halving needed. Do it only once the A/B
says which reading of the albedo is right; until then the joins between road_asphalt and the old-shader tarmacs may
show a brightness step (review-v16e 5).

### GMT size: welding does nothing, packed quads do (11 Dec, tested in Blender; in game not seen)

review-v14 item 9 c asked for welded vertices. Tested with the add-on (`io_rf2_gmt_release`, Blender 3.6) on one
800-triangle mesh: 275,088 B whether its 441 points are shared or not, with four UV layers or one, with or without the
colour layers. The add-on writes about 114 B for every triangle corner, so welding and dropping layers save nothing.
Its one option, `export_packed_quads`, with the quads left whole: 198,288 B (4 points a quad, not 6; 28 % smaller).
On v16h, 67 % of all triangles are in quads that are convex and flat to 2 degrees, outside any collision mesh:
about 618 MB off 2.76 GB of GMTs (computed). Collision meshes (`CollTarget=True`: road, verges, side roads, pit lane,
solids) stay triangulated, so the driving surface does not change. Option `performance.export.packed_quads`, off in
v16h; on in the next build. To check in the game: nothing missing or folded (trees, walls, verges), folder size,
cold load.

## v16q full lap (11 Dec evening, Chris driving; captures `out/capture/drive_20261211_2129_*`, 571 frames)

Loads after the flag-frame fix (48 `<name>00NN.dds` copies, now written by the export). Seen by Chris:

- **Invisible wall** under the temporary footbridge at the exit of Parliament Square (Ramsey, 38,404 m): the
  collision outline of its side panels was extruded into a 6.6 m wall across the road. Fixed (`52aadab`): the
  carriageway is cut out of every collision outline; lap scan 1 object on the road before, 0 after.
- Give-way lines protrude into the circuit at junctions.
- Crowd stands unrealistically close to the road edge; it should always be behind barriers, walls or banks.
- Lamp-post tops look poor.
- Drop off the road edge unrealistic in places (Glen Helen).
- Road lightly bumpy from Glen Helen onwards.
- Quarterbridge and Braddan junctions look wrong.
- Low-polygon bushes ("like a gameboy"); tarmac grain repeats quickly.
- Blue barriers are thin sheets, often without ends or depth; few red-and-white barriers.
- Footbridges carry no hoardings (Bray Hill).
- Iconic places not convincing: Grandstand, Ginger Hall, Ballacraine (2023 film: white three-storey building on
  the outside of the corner, boards on it), the Crosby, Braddan church, Parliament Square, the Curraghs Wildlife
  Park and car park, the Mitre at Kirk Michael.
- The sea is visible coming down Bray Hill; it should not be.
- Earlier the same evening: green tarmac gone, AI pull away from the grid, but the look is "a game from 1997":
  colours vivid and bright (settings: HDR off, shadows medium, reflections low).

All of these go into v16r (one build, morning of 12 Dec).

## 12 Dec: pit boxes against the pit wall (Chris; not yet run in the game)

Chris, 12 Dec: "move the pit boxes against the pit wall now, as on the real course". Seen in photographs of 2013 to
2023 and the 2023 onboard at 1266.0-1268.0 s (`docs/model-makeovers.md`): from the road, the pit wall, the stopping
places beside the refuelling stands, then the fast lane on the paddock side. Up to v16r our driving lane ran beside
the wall and the stands reached 0.65 m into it.

| Metres from the road edge | Up to v16r (`lane_at_wall`) | Now (`pits.layout: boxes_at_wall`) |
| --- | --- | --- |
| Pit wall | 1.65 to 1.95 | same |
| Refuelling stands | 1.95 to 2.45 | same; moved 1.6 m along so every fifth post stands at a pit box |
| Pit boxes (PitPos), centre | 8.8 | 3.9: a 2 m car is 0.45 m clear of the stands |
| Fast lane (pit lane waypoints), centre | 4.1 (2.1 to 6.1) | 7.4 (5.4 to 9.4), still 4 m wide |
| Garage spots, centre | 11.2 | 11.4, now beyond the fast lane |
| AUX spots (2), centre | 8.8 | 3.9, against the wall after the last box |

Unchanged: the pit strip (310 m, 14 m wide, 40 m tapers; `config/course.yaml`), the pit wall, the `xpitin` and
`xpitout` gates (they span the whole strip), the pit lights, 11 boxes every 17 m from -160 to +10 m, 45 lane
waypoints from -175 to +45 m, the speed limit. All distances are estimated.

Checked on the generated `.aiw` against the one from the same build with the old layout:
- `[Features]`, `[GRID]`, `[ALTGRID]`, `[TELEPORT]` and the waypoint header (`autogengridf=(-1.0,11.00)`,
  `teleportwp`, `pitlanepaths=(2,3)`, `trackstate=395`, `number_waypoints=12289`) are identical.
- All 12,158 lap waypoints are identical: same racing line and speeds. The lane leaves the lap at waypoint
  12145 (60,575 m, 5 m into the strip) and rejoins at waypoint 47 (85 m), as before.
- Only `[PITS]`, `[AUX]`, the 45 pit lane waypoints and the 22 pit box waypoints differ.
- Rules of "For the Python pipeline" 5: `wp_pitlane=(1)` on every waypoint; the last pit waypoint points on to
  waypoint 47 on the racing line; each of the 11 boxes has a box and an approach waypoint (branches 34 to 44), the box
  0.100 m above its `PitPos`, linked from a lane waypoint's third pointer; `[AUX]` has two spots.
- "No pit box waypoints found" (11 Dec trace) cannot be checked offline. The boxes were already defined in that
  build, so this change alone may not clear it: read the next trace.

To check in the game (Chris):
1. AI pit stops in a race: cars leave the fast lane, stop beside the wall at a stand, rejoin the lane and the road.
2. The trace: "No pit box waypoints found" and "reseting Waypoints for grid and pit" present or gone.
3. Pit limiter zone: 60 km/h from the entry gate to the exit gate; no speeding penalty on the fast lane.
4. The player's pit box: the marker is against the wall beside a stand, and the car fits between stand and lane.
5. Leaving the garage: the spots are now on the paddock side of the fast lane; the car joins the lane without
   crossing a box.
6. AI starting from the grid: all cars pull away as in v16r (grid and start are unchanged).

## 0.19.2 full lap (13 Dec evening, Chris driving; captures `out/capture/drive_20261213_2007_*`, 990 stills, 88 sheets in `out/sheets`)

**Load crashes first (0.18.0, 19:45; 0.19.1, 20:01).** Both `onFatalError 11`: a null write at `rFactor2 Mod Mode.exe+0x7003cb`
on the render thread (`ModDev/UserData/rFMini.dmp`, read with a stdlib parser). First crash right after the game first
compiled `ps30_IBLStandardBlend` (road_mouth, road_side); 0.19.1 put those two on legacy and crashed at the same address right
after setting up `ps30_IBLStandard`. **0.19.2 (`pbr.scenery.enabled: false`) loads and drives.** So the scenery IBL
materials (v16r on, never loaded before tonight) crash the game; the road IBL (since v16a) is fine. Root cause not found yet:
compare our L2IBLSTANDARD JSON with stock (Loch Drummond) before switching it back on.

**Load time: scene 113.0 s** (init 5.4 s, session 10.7 s, total 129.2 s; AIW related-WP 1.0 s). First load after install,
so cold (collision cache built). The warm figure is not measured yet (no hard pass mark: Chris, 13 Dec, withdrew the 20 s rule). v16q was 96 s cold.

**Chris's notes (13 Dec, after one full lap):**
1. Road bumpy in parts after Ginger Hall.
2. Road sign posts need a standard height; they look low.
3. Metal angular frames that seem to hold up advertising boards stand at the trackside: remove them.
4. Floating crowd at Kirk Michael.
5. The crowd looks 2D and has red eyes.
6. Camper vans, tents, motorbikes and portaloos need better models and textures.
7. Tyre barriers need ageing: scuffs, wear and rubber marks, above all at the bottom; the same for lamppost wraps and
   sponsor hoardings. They look too perfect (HDR off makes the colours vivid).
8. Flags are still rigid.
9. Shrubbery pops into view on the Mountain.
10. Governors Bridge looks completely broken: review and reprofile the whole junction (the sheet `87_Governor_s_Bridge.jpg`
    agrees: our layout, barriers and surroundings differ from both films). Reason enough to change the road there.

Frame rate: not logged; asked of Chris.

## 14 Dec: Governor's Bridge, outside of the hairpin and the Nook mouth (Chris: "looks like you could just drive straight and off the edge of the earth")

Films (frames every 0.2 s, not committed). SEEN:
- **2023 onboard 1238.0-1242.6 s** (59,810-59,870): the approach splits round a planted island (black-and-white kerb,
  rhododendrons) with a yellow keep-left bollard on a hatched nose; the left carriageway is closed with cones and a red
  sign. Past it the junction opens: grass bank on the left with about 7 spectators sitting above a rubble wall, lamp
  columns, left-turn arrows on the closed lane. **Beyond the hairpin's mouth stands a round raised roundabout island
  ringed with black-wrapped bales**, a small bollard on top; behind it, along the junction's far edge, a run of blue Arai
  boards with about 5 orange marshals and white chairs in front, yellow crowd barriers and people towards Governor's
  Road, trees and the bay beyond. The course turns right round the white pillar before the island; it never goes round it.
- **2025 onboard 1026.5-1028.3 s**: the dark bales on the island, the Arai boards and marshals beyond (low camera).
- **2022 slow lap** (`out/video/slow`, open roads, 3244-3253 s): the island is a wide ring of grey setts round a raised
  centre faced with black-and-white kerb blocks and topped with red brick; a yellow keep-left bollard and two white posts
  face the approach; a long low rubble wall along the far side with a fingerpost and the Douglas borough sign.
- **2023 onboard 1228.6-1229.8 s (the Nook, 59,470-59,530 L)**: yellow crowd barriers with spectators along the left,
  then the road straight on closed by a row of white-wrapped blocks with black chevrons, two marshals and a blue box behind.
- No painted mini-roundabout circle in any film: the island is raised, so **no road paint changed**.

Built before (section 59.2-60.45 km): beyond the hairpin's outside edge, the ground model falls 5-6 m within 14 m of
the road (verge slab, open sky), with a give-way sign and a fingerpost; no island, no far barrier.

Modelled (all switchable):
- `config/landmarks.yaml` "Governor's Bridge roundabout" (`type: roundabout`, new `pipeline/landmarks.py _roundabout`):
  the island on the map's ring centre, moved 3.9 m away from the course so its kerb clears the built (widened) edge by
  0.4 m (the road, line and surface are not touched); a level tarmac pad to 13.5 m round it at the road edge's height,
  a 1 m rubble wall on a skirt round its far rim, 17 black-wrapped bales on the setts, the bollards, and a run of plain
  blue boards (`board_blue`; no Arai print) along the far edge. Rule signs, furniture and race-day kit within 8 m of
  the island are left out (`clear_islands` now keeps the island's own materials). ESTIMATED: every size and the shift.
- `data/raceday_survey.csv` 59,505 L becomes a 59,497-59,513 L run of white-wrapped blocks (was one block);
  `pipeline/dressing.py` draws "white-wrapped" bales in `bale_white`.

Part 2 (same day), from the 2023 frames 1238.0-1242.2 s, all in the roundabout's entry (`marshals`, `crowd_barrier`,
`closure`; ESTIMATED spots): 5 marshals in a row in front of the far boards, right of the island as the rider sees it,
3 white chairs among them (`pipeline/crowds.py` draws the people a landmark lists in `landmark_people`); yellow crowd
barrier panels with 6 people behind them on the Governor's Road side, left of the island (the boards now stop there);
4 cones and a red board at 59,836 L for the closed Bemahague Road carriageway (that carriageway is not built, so they
stand on the verge at the split's nose). The pad now meets the course at the course's own edge height, easing to level
over 3 m (`join_m`); measured on the meshes, every pad vertex under the road's edge is 2-10 cm below its surface, so
no step or gap shows from the line at 59,820-59,850 (renders at 59,820, 59,830, 59,845).

Part 3 (landmark review, `docs/reviews/landmarks-top20.md` 11, "the sides do not match" at 59,880): confirmed in the
2023 frames 1243.2-1244.8 s (59,875-59,905). Left: the Arai boards against dense foliage down to the road, no wall;
right: a steep grass bank up to the dry-stone wall along the junction. The build had a 1.7-2.2 m stone wall inferred
behind the left boards and open woodland floor on the right. Two `scenery.survey_edge_fixes` (59,868-59,900): L hedge
high at 1 m, R sod bank high at the road (the map's wall stands behind it). The survey rows were already right. The bare
"pole" trunks the review saw are the tree rules and the far woods, left alone here; the left hedge now hides their feet.

Cost (section build, `tools/view_budget.py --step 25`, worst 180-degree view): 536,606 -> 541,492 triangles (+4,886,
most of it the part 3 hedge and bank), 317 -> 323 objects. Check in the game: the pad's join to the course's edge and to the verge (no step or gap), the
bales and boards in the game's lighting, and that the far wall does not block the dip's exit line.

## 14 Dec: rule-made signs against the films; side-road stop lines (docs/sign-audit.md)

Chris (card, 14 Dec): only signs an onboard film shows. All 427 rule-made signs of 0.24.0 (speed terminals and repeaters,
bend and junction triangles, chevrons, give-way and stop, school, Belisha, bus flags) checked in the 2023 film at full
resolution: 42 kept, 385 removed, 12 added (`data/sign_audit.csv`; `config/signs.yaml` `sign_audit.modes`, `rule` per type
gives 0.24.0 back). Added from review-v0.24.0: the Braddan mini-roundabout signs (2,628 L at 75.8 s; give-way over the
blue disc at 2,785 L and the disc at 2,790 R at 81.45 s).

**Road paint (reason, as the rules ask):** review-v0.24.0 found 16 of the 18 side roads with a stop sign painted with
give-way dashes. In film mode the stop signs the films do not show are dropped (all but one: the films show give-way
dashes or nothing there), so dashes and signs agree. Where a film shows a STOP sign or the STOP word the mouth now gets the
single solid stop line (diagram 1002.1) and the STOP word on its approach half (diagram 1022, new
`markings.text_across`; `stop_word_at_side_roads`, default on): Ballaleigh Road 20,334 L (2023 film 421.5 s, the word
plain; the survey row was a give-way line) and Alexander Drive 1,705 L (STOP sign at 45.3 s; line ESTIMATED), plus the
survey's existing stop-line rows (1,282 L, 27,513 R, 30,934 L, 30,937 R, 38,586 R, 38,833 L), which had the line but no
word. Section build `sa_ballaleigh` (20.0-20.7 km): one stop line with its word. Check in the game: the word reads the
right way for traffic leaving the side road (not rendered offline: the section texture build ran too long).

## 14 Dec: review-v0.25.0 plan items 3, 4, 6 and 7 (Governor's wall, the Nook blocks, Kate's, Grandstand run-in)

Checked against the 2023 onboard (frames in the scratchpad, not committed). Each has its own switch; off = 0.25.0.
House brands stay on the boards (Chris's card): no Arai or Carole Nash boards.

1. **Governor's Dip entry, 59,868-59,900 R** (regression 59,890 R). SEEN 1243.2 and 1244.2 s: grass verge, a grass bank
   rising to a dry-stone wall along its top, the blue boards of the road above on the wall's top at the hairpin end only.
   The 0.25.0 fix (`sod_bank`) drew the bank alone; its note "the wall behind is the map's" was wrong, no map wall stands
   there. New `wall_behind` on the fix: a 1.3 m stone wall on the bank's top (at 0.6 of its half width back, 0.8 of its
   height up) and `board_blue` boards on it to 59,885. Switch `scenery.survey_edge_wall_behind`. ESTIMATED: heights, the
   boards' end. Section build: 40 m of wall, 26 m of boards.
2. **The Nook blocks, 59,497-59,513 L.** SEEN 1229.0 s (zoomed): a white-wrapped block with grey diagonal wrap bands,
   black-wrapped bales behind it, a pale block with one black chevron pointing right; red-and-white barriers beyond.
   The row is now drawn thing by thing (`dressing._wrapped_blocks`, `street_furniture.wrapped_block`): a 2.4 x 1.0 x 1.0 m
   block in `block_white_wrap` (pattern `wrap_diagonal`), two `bale_black_wrap` round bales, a 2.0 m block in
   `block_chevron` (pattern `chevron_right`, the chevron points along the road on the face toward it). Switch
   `config/dressing.yaml` `race_day.survey_barriers.wrapped_blocks` (match on "white-wrapped blocks"). ESTIMATED: sizes,
   gaps, two bales. +2 small textures (vinyl bump, about 0.7 MB).
3. **Kate's.** (a) The turn-right / One way sign: SEEN 1127.1 s, a blue disc with a white arrow over a white "One way"
   plate on one yellow board, on the bank on the left; row `mandatory_signs,turn_right,54618` in `data/sign_audit.csv`
   (verdict add), face `backed_disc` from the existing disc and plate drawers; switch `sign_audit.modes.mandatory_signs`
   (`docs/sign-audit.md`). ESTIMATED: station (about 10 m ahead of the camera at 1127.1 s), board size 0.75 x 1.05 m.
   (b) 54,680 R (regression): SEEN 1128.20-1128.56 s, open grass falling to the fields up to about 54,688, then the low
   bank with its hedge top. A `survey_edge_fixes` entry `open_grass` 54,680-54,688 R (cell 54,680-54,690).
4. **Grandstand run-in.** (a) 60,553 R: the 1,107 m2 mapped outline (64 x 35 m, 35 corners) drew one blank white
   two-storey box with a flat roof. SEEN 1264.5 s: a two-storey house behind tall clipped hedges, upper storey and gable
   dark navy over a white ground floor, slate gabled roof. `data/building_fronts.csv`: `remove a5072edd`, `add` a 12 x 8 m
   house 21 m back, two storeys, new look `render_navy` (one colour per house: the white ground floor is not drawn),
   slate, gabled, with windows. New column `enabled` (false = the row is left out; empty = on). ESTIMATED: size,
   set-back, what stands behind in the rest of the outline (hidden by the hedges; not drawn). (b) The paddock: SEEN
   1264.5 s, a row of white marquees with peaked roofs. `scenery.marquees` cuts the two mapped outlines (5aba0f7c,
   87ee44cf) into 5.5 m modules, each its own marquee: one storey, no windows, `canvas_white` roof (new flat atlas cell in
   bld_roof), pyramid on a near-square module, gabled across the row on a deep one, 32 degrees; 20 modules.

Check in the game: the wall on the bank at Governor's against the film from the hairpin; the Nook chevron's way round;
the sign's height on the bank at Kate's; the navy house and the marquee row from the run-in.

## 14 Dec: Bray Hill houses, Braddan Bridge railings, painted kerbs (landmarks-top20 items 6, 13, 12)

Checked against the 2023 onboard, Harrison 2025 and (reference only) Higgins 2016; frames in the scratchpad, not
committed. Each has its own switch; off = 0.26.0.

1. **Bray Hill as 1930s suburbia, 420-1,240 m** (`scenery.house_types.semi_1930s`, `pipeline/house_types.py`). SEEN
   (2023 s_00620-s_01240, Harrison s_00720): pairs of semis and bungalows, hipped roofs of brown and terracotta tile,
   two-storey canted bays, brown pebble-dash, cream and grey render, red brick, mock-Tudor gables at about 915 R. 0.26.0
   drew grey pebble-dash and grey tile (film_buildings reads "pebble-dash" as grey and a bare "tile" as grey tile), red
   tile-hung aprons on every bay, the rule's pastels and Manx stone on the houses behind, three-storey semis and
   two-storey "villas" with tall sashes where the film has bungalows. Now: brown pebble-dash where a row says
   pebble-dash without grey; the street's palette where no film colour reached the house; tile from the street's mix
   unless the row names slate, red or grey tile; hipped; at most two storeys; 0.9 m canted bays on semis, detached
   houses and bungalows, 40 % of the bays tile-hung between floors; a detached house, not a villa, unless the row says
   villa, Victorian or large; two houses re-typed by hand from s_00880 (about 900 L bungalow, 923 R mock-Tudor). ESTIMATED: the
   palette weights, bay depth, which house gets which colour.
2. **Braddan Bridge railings** (`scenery.railing_bars`). SEEN 74.7 s (s_02600): white railings of close upright bars on
   a low wall on the left before the roundabout; 0.26.0 drew posts and two rails, which read as timber post-and-rail.
   Now bars every 0.12 m between a bottom and a top rail on the runs 2,590-2,670 L. SEEN 79.2 s (s_02700): the bridge's
   rubble parapet on the right is topped with a white steel mesh railing, which 0.26.0 left off (a railing on top was
   only read on garden walls); `parapet_rails` puts it on (mesh as uprights 0.08 m apart, 0.6 m), and on the Union Mills
   parapet (4,141-4,165 L, "dark steel railing on top" in the 2023 row).
3. **Painted kerbs** (`markings.kerb_pass_14dec`; rows tagged `[kerb pass 14 Dec]` in `data/road_paint_survey.csv` and
   `data/paint_survey_additions.csv`). **Reason for the road-paint change:** the 2023 frames show black-and-white
   painted kerb blocks, between the double yellows and the pavement, on Bray Hill's left at 730-865 m (s_00740-s_00840,
   27.2-29.6 s; none at 560-720 or 860-900) and on its right at 939-963 m before the crossroads (s_00920, 31.0 s). The
   survey had logged them as "bold white dashes along kerb" (edge, broken), which drew a white dashed edge line; there
   they are now a painted kerb and no separate edge line. ESTIMATED: the ends (+-10 m). Checked and left as they are:
   Quarterbridge (2,000-2,040 L already painted; none on the approach, s_01920-s_01980), Braddan (2,700-2,745 R already;
   none at the left-hander, s_02600), Ballacraine (none, s_12180-s_12280), Parliament Square (38,103-38,164 R already;
   the left before the square, s_38080-s_38100, reads as the survey's "thick white dashes ~1 m in from kerb", not
   certain enough to change), Governor's (59,806-59,828 L and 59,842-59,888 L already).

Section build 0.30-2.95 km, switches off against on (`tools/view_budget.py` method, per 180-degree view every 100 m):
the houses cost less (-1.0 to -2.2 k triangles from 300 to 1,300 m: bays replace the villas' trim); the railings add
one Walls object's +5.9 k triangles in the views from 900 to 2,700 m (most of it the mesh on the Braddan parapet, 100 m
of uprights 0.08 m apart); objects +0 to +2. Worst view of the section (2,000 m): 806,331 -> 811,870 triangles,
578 -> 577 objects. Houses at 420-1,240 m (175): grey tile roofs 62 -> 17, brown and red tile 54 -> 147, slate 58 -> 10,
grey pebble-dash walls 45 -> 14, villas 31 -> 17, three-storey 14 -> 10 (rows that count three).

Check in the game: the house colours and roofs at 700, 900 and 1,100 m against the film (the offline render grades
saturation x1.5); the bars at Braddan from the approach; the kerb blocks on Bray Hill at speed.

## 14 Dec: filling stations, one per site, with their brands; the Spar at Union Mills

Chris (14 Dec): the Union Mills petrol station rendered twice, and a Spar stands opposite. He has the permission of
Spar, EVF and Manx Petroleum. Checked against the 2023 onboard, Harrison 2025 and (reference only) Higgins 2016;
frames in the scratchpad, not committed. Each change has its own switch; off = 0.27.0.

1. **The double** (`config/dressing.yaml petrol_one_per_site`). Three generators draw forecourts: film_buildings turns
   the mapped canopy footprint ("roof") beside a 2023 `petrol_station` row into a canopy on posts (4 on the lap),
   landmarks draw Parliament Square's (`model: forecourt`), and `dressing.petrol` adds a canopy by rule at each map
   gas-station place and each film sighting more than 150 m from its own. It never looked at the other two. At Union
   Mills it put a second canopy at 4,227 L from the 2023 row (112.8 s), in front of the grey terrace, 45 m before the
   film canopy on the mapped footprint at about 4,270 L, which is where the films have it (after the terrace, 112.8-113.5 s;
   Harrison 94.9-95.4 s). Now dressing.petrol stands back within 150 m (either side) of a film or landmark forecourt,
   and drops a map place where the films cover both sides and log no filling station within 200 m. In 0.27.0 that
   removes 4 of 4 rule forecourts: Union Mills 4,227 L; Kirk Michael 24,002 R and Ramsey 38,186 R (map points on the
   wrong side; the films show both forecourts on the left, 499.6 s and 772.9 s, and Ramsey's sat on Parliament Square's
   landmark forecourt at 38,224 R); Ellan Vannin Fuels 23,510 L (houses only in the 2023 onboard at 489.5-492.5 s).
2. **Brands** (`config/course.yaml scenery.petrol_brands`; panels in `config/branding.yaml`, drawn by us, no logo files).
   SEEN: St Ninian's 415 R EVF (21.2 s), Union Mills 4,250 L Kaneens with Manx Petroleum's red emblem (112.8-113.2 s;
   Harrison 95.0 s), Kirk Michael 24,025 L EVF (499.6 s), Ramsey 38,100 L EVF (772.9 s). EVF: the fascia all red, the
   white EVF board (chevron, EVF in blue) on its approach end and road face, an orange EVF totem by the road past the
   forecourt. Kaneens: white canopy with the red stripe (as before), the emblem board on the fascia, the white totem
   with the emblem, KANEENS, three price windows and the red "Thank you for keeping it local!" panel. ESTIMATED: sizes,
   places, the emblems' exact curves. Parliament Square keeps its plain white canopy with the red band (a Spar shop under
   its back, 779.3 s; its emblem too small to read).
3. **Spar, Union Mills 4,200-4,212 R** (`scenery.brand_fascias`; `fascia_image: spar_fascia` on the landmark). SEEN 2023
   111.3-111.8 s: white two-storey shop, a red SPAR board and the green tree on white over the door. 0.27.0 drew the
   whole ground-floor front red with strokes; now a white front with the Spar board.

Check in the game: one forecourt at Union Mills, its totem by the wall at the far end; the EVF fascias at St Ninian's,
Kirk Michael and Ramsey; the Spar board from the approach.

## 14 Dec: review-v0.27.0 findings 4, 7, 8 and 9 (sign pads, Ballacraine stack, the Nook, corner board sketches)

Checked on section builds (59.1-59.8, 11.85-12.45, 49.25-49.8 km) and offline renders against the 2023 onboard (full
frames; frames in the scratchpad, not committed). Every change has a switch; "as 0.27.0" is the value given.

- **Sign pads (finding 4).** `config/dressing.yaml` `race_day.sign_pads` (tie_to_signs: false = 0.27.0). A film pad
  "round a sign post" is no longer drawn on a 2.6 m grey post of its own: `pipeline/dressing.py` queues it and
  `pipeline/signs.py` `sign_pads` wraps the post of a sign the build draws within 15 m on that side (road sign,
  direction sign, bus stop flag or TT corner board), stopping under the lowest plate; no sign there, no pad. SEEN in the
  2023 frames of the 13 lone pads: every one that a frame shows clearly stands on a real sign post (the Douglas Rugby Club
  board with a red MOTUL pad 1,999 R at 59 s; a chevron 14,102 L at 293 s; a round limit sign 34,938 L at 706 s; an
  orange-and-white plate 11,090 L at 226.6 s), signs the audit could not draw, so no pad either. One pad stands on a pole
  of its own: 13,509 R, a tall slim galvanised pole by the bridge wall with a red-and-white pad (276.3 s): `own_pole`,
  drawn as before on a 5 m pole (height ESTIMATED). Bungalow section: 2 pads queued, 1 drawn on the Sulby Glen Road
  warning post (49,523 L), the 49,555 L slab gone (the frame at 1026.5-1027.2 s shows no padded post there).
  Not done: the audit misses the chevron at 14,102 L and the rugby club board at 1,999 R (both SEEN).
- **Ballacraine stack (finding 7).** `config/signs.yaml` `stack_under` (enabled: false = 0.27.0). SEEN 2023 film 244.7 s
  (full frame, the clearest): under the green stack on the same two posts a brown panel (white border, heritage V left,
  white arrow right, two lines not readable) and a blue panel ("POLICE" at the top, a pale bar and two lines not
  readable). Drawn as plain panels with only what is legible (`sign_faces.draw_under_panel`); sizes scaled from the 1.76 m
  stack in the frame and the lower edge 1.0 m ESTIMATED.
- **The Nook bales (finding 8).** `race_day.survey_barriers.wrapped_blocks`: `round_bale` (16 sides, a shading normal per
  corner so the barrel is lit as a cylinder, material `bale_wrap_gloss`: detail `wrap_smooth`, normal 0.06, broad soft
  sheen) and `after_panels` / `clear_of_panels_m`. The "rock" look was the vinyl grain's normal map (0.8) under a sharp
  specular. The things are placed after the crowd barriers and moved clear of them (0.15 m) and of the carriageway (0.3 m):
  toward the road where there is room, else behind the panel line. First try moved them toward the road only and put the
  bales half in the road (`clear_carriageway` cut them open: `carriageway_cleared.csv`). Now: the chevron block in front,
  the white block and both bales behind the barrier (there is about 1 m between barrier and road edge). The film has them
  in the mouth of the closed main road in front of the barriers (1229.0 s): a better spot needs the run itself moved
  (next). `bale_wrap_gloss` needs its maps from `pipeline/textures.py` in the next lap build (checked offline with maps
  made the same way).
- **The Nook painted kerb (finding 8; road paint, reason).** The survey already had a black-and-white painted kerb at
  59,452-59,500 L (med) and, on the same stretch, a broken white edge line whose note says "white blocks along the kerb;
  may be painted kerb". The 2023 full frames (1228.3-1229.0 s) show one thing: black-and-white kerb blocks about 1 m long
  from the start of the yellow barriers to the mouth of the closed main road, and no separate edge line. So the kerb row
  is high confidence and the edge row is `none` there (rows tagged "[Nook kerb 0.29]"; `config/track.yaml`
  `markings.nook_kerb_029`, false = 0.27.0). The kerb is still drawn as flat paint at the road edge, as at Bray Hill; the
  film shows a raised kerb painted on its face (ESTIMATED to read the same from the bike).
- **Nook block materials.** `block_white_wrap` and `block_chevron` are in `tools/material_classes.py` `NONEDGE_MATS`
  (confirmed on this branch); `bale_wrap_gloss` is classed by its `bale_` prefix.
- **Corner board sketches (finding 9).** `config/signs.yaml` `tt_corner_boards.schematic` (enabled: false = 0.27.0's raw
  centre line). The 36 boards without a shop sketch draw a simplified bend (`corner_boards.schematic_sketch`): a lead up
  from the foot, each bend one arc in its own direction and angle (at least 30 degrees, at most 150), tighter for a
  tighter corner, centred in the panel. The bends come from our centre line smoothed over 30 m (`corner_turns`), or from
  the audit row's new `sketch_turns` where a 2023 frame shows the face: Quarterbridge `R180/20` (an arch up the panel,
  47.4 s; 0.27.0 hooked back in the bottom 40 %), Ballacraine `R90/20` (245.5 s), Governor's Bridge `R170/12 L80/25`
  (1237.2 s), Braddan Bridge `L45/30 R45/30` (67.9 s; the audit note's S). SEEN in outline for those four; the rest
  ESTIMATED. Gorse Lea's face (226.8 s) reads as a '7' sharper than our fast right; left to the centre line.

## 14 Dec: the signs under the lone pads, and the Nook mouth (0.29)

- **Signs under the film pads** (`docs/sign-audit.md` "film pads round sign posts"): the 13 lone pads of 0.27.0 now each
  have their sign or a reason. Added: the Douglas Rugby Club board 1,999 R, a plain plate 3,322 R, a plain brown board
  29,015 R (`other_boards`, new face `board`), a roundel pair 34,938 L/R (number ESTIMATED 40); two triangles moved onto
  their pad's post (11,692 L, 45,936 L); 532 R and 1,192 L re-read as pads on a timber pole and a lamp column. The
  reverse check now lists lone pads (`sign_reverse.py --pads`). Section build 1.75-2.35 km: `sign_pads_drawn 2` (the
  Quarterbridge board and the rugby club board). The new board faces need the sign atlas from the next lap build
  (`textures.py`); the offline render with 0.27.0's textures shows the old atlas on them.
- **The Nook mouth (finding 8)**: the 2023 film (1228.6-1229.4 s) has the yellow barriers along the left edge only up
  to the near corner of the closed old road's mouth, turning back into it; the white block, two black bales and the
  chevron block stand across the mouth at the line of the road edge, marshals and the blue box behind. The survey row
  "yellow barriers across junction mouth" drew the panels across the mouth, about 1 m from the edge, with the blocks
  behind. `race_day.survey_barriers.clip` 59,495-59,518 L, kinds `[panels]` (enabled: false = as 0.28): section build
  59.1-59.8 km renders the barrier ending at the mouth and the four things in front at the road edge. Still open: the
  mouth itself is not drawn as an opening (the hedge runs on behind the blocks), and the bales show white offline until
  `bale_wrap_gloss` gets its maps in the lap build.

## 15 Dec: pit exit, timber staging, Braddan and Bray Hill (review-v0.28.0 findings 3, 4, 6, 7, 8; 0.29)

Section build `pkstart` (0-2.95 km with the pit and grandstand), offline renders against the 2023 onboard. Every change
has a switch (as 0.28.0 when off).
- **Pit exit (finding 4)**: past the line the strip was drawn about 14 m wide in pale concrete; the 2023 film (11.3,
  12.5, 14.06, 15.1 s) shows one grey lane of 3-4 m between the road and the stone wall. `sections.lap.pit.exit_lane`
  (course.yaml): from 0 m past the line the strip narrows to 4.0 m in `road_asphalt` (object `PitLane_*_exit`), the pit
  wall, fuel stands and hut end at the line, xpitout and PITLIGHTOUT move to the narrowing, and the garages close up
  to 15 m spacing (boxes -160 to -10). AIW check on the 0.28.0 centreline: OK, lane waypoints 7.4 m out to +5 m, then
  1.7 m to +45, rejoining at +85; lap 18:55.2. SEEN: the lane's width and colour; ESTIMATED: where it narrows.
  The race boards on that stretch (Harrison film row -2-30 L) stood at the road edge across the lane's mouth;
  `race_day.survey_barriers.clip` 0-30 L `[boards]` (2023 12.5-14.06 s: no boards, stone wall and crowd). SEEN.
- **Start crowd (finding 3)**: `film.cap.heads_fixes` 30-70 L = 100 heads (2023 13.9-14.06 s; the note said 30). With the
  wall now 4 m off, the step left heads 0.01-0.03 m under the wall (22 of 172 seen). `start_finish.step` raise_max_m
  0.9 (was 0.5), `test_back: true`, `clear_m: 0.2` (new): 100 people at 30-69 L, all 100 seen, step up to 0.72 m.
  ESTIMATED: the step.
- **Timber staging (finding 7)**: `edges.support.staging.min_people: 3`: a staging run under 3 people becomes a bank
  (9 runs here, 143 m); 0-2.95 km staging 19 runs (8 under 3 people) -> 12 (none). `cap.top_up.min_heads` 1.0 (was
  3.0) tops up the one- and two-head stretches: stretches under 0.9 seen 11 (5 under 3 heads) -> 10 (2).
- **Braddan (finding 6)**: right parapet 2,670-2,690 `bridge_parapet` mid; 2,690-2,762 low grey wall with galvanised
  tubular rails and mesh uprights (`survey_edge_fixes` new `rail: "metal_grey+V|TOP"`). The Harrison boards 2,690-2,714 R
  clipped (2023 79.7-80.6 s: air fence ends at 2,690, then the bare parapet). The low wall fix ends at 2,830 (was 2,850;
  the 2,840 L regression). Seated rows use white plastic chairs (`film.busy.seated.white_chairs`, 2023 82.28 s SEEN):
  **needs `textures.py` in the next lap build** (the crowd atlas; the offline render with 0.28.0's atlas shows the old
  colours). The campsite field 2,650-2,780 L: `spot_vehicle_fixes` moves the vans 45 m in, 30 m deep (ESTIMATED).
- **Bray Hill (finding 8)**: `front_garden_walls` 690-737 L Manx rubble 1.0 m with piers and two gates (2023 26.77 s);
  726-803 R low dark grey rendered walls with square piers (new look `render_dark_grey`, 0.47; 2023 28.11 s). The cream
  two-storey block at 918 L (map 3923520e) is a grey single-storey hipped hut 3 m back (`data/building_fronts.csv`; 2023
  30.9-31.0 s), so the crowd on its lawn is gone; 914-960 L `pavement_only`; the film stretch 920-969 L draws 48 people
  for its 30 heads, 25 seen. ESTIMATED: gate places, heights, the hut's size.
- Budget: support triangles 5,034 -> 4,828; scenery objects 634, faces 531 k for the section (flat).
  Renders (scratchpad, not committed): v2_40, v2_760, v2_900, v2_2700 against 0.28.0's r_40, r_740, r_900, r_2680.
  Still open: the Braddan rails read pale at distance (check in the game); the hut keeps the map's 136 m2 footprint.

## 14 Dec: sheet heights, film-clear boards, weak-evidence crowds, banner print (review-v0.29.0 findings 1 and 3; 0.30)

Each change has its own switch in `config/`; with all of them off the build matches 0.30.0.
- **Sheets at the film height** (`dressing.yaml` `survey_barriers.sheet_heights`): a sheeted fence takes the height its survey note states, then "over the barriers" (1.1 m), then its class (low 0.7, mid 1.1, high 1.8). SEEN: Union Mills Spar, 2023 111.5 s, about 1.1 m, so the shop front shows over it; also 603 s.
- **Boards where both films show none** (`race_day.boards_by_film`): bridge parapet boards are dropped on cells where both films have barrier rows and every row says none at med/high. Strict count 170 m lap-wide, not the review's 0.58 km. Added: Union Mills bridge 4,100-4,166 R (2023 110.15 s, bare stone parapet; Harrison out of frame). Kept: Sulby Bridge 32,240-32,290 R, where 2023 648.7 s shows boards and the survey row is wrong; the TT Shop footbridge and the Glen Helen stand fascia are not parapet boards. Kept as weak evidence: 2,000 L, 2,670 L and 59,950-59,960 R.
- **Rule crowds at 0.5 where "empty" rests on weak Harrison rows** (`crowds.yaml` `film.weak_empty`): out of frame, camera roll, blur. 34.9 side-km lap-wide (27.7 off the Mountain). About +880 people estimated lap-wide; sections gave +26 at Union Mills and +18 at Ballacraine.
- **Film floor** (`film.cap.top_up.floor`): a film stretch with 1 or more heads that places nobody gets up to 3 people within 10 m. **Wall-top supports** (`edges.support.wall_top`): Handley's 19,120 R places 4 people on the raised wall top (2023 399.4 s); before this the sight test hid them all.
- **Banner print** (`banner_boards.print`): the white lettering on the blue race-day banners (2023 30.3 s, 656-660 s, 763.4 s). The art is drawn by hand and lives only in `private/`; without it the build uses a plain board colour. The material `af_banner_print` keeps the crowd behind it the same.
- To check in the game: the Union Mills Spar crowd stands about 1.6 m up on supports (the film shows nobody there). The Handley's people are not visible from road level, because the model draws a tall wall where the film shows a grass bank.

## 15 Dec: 0.34.1 patch (hedgerow plant card UVs; no full review)

review-v0.34.0 finding 1: `veg_hedge` was missing from write_obj's atlas UV keep list (`pipeline/scenery.py`), so the
~152,000 hedgerow plant cards took metre UVs and each showed a 3 x 3 block of the 4 x 4 plant atlas: the dark squares
and "stickers" on banks and walls, seen in 0.33.0 and 0.34.0 renders. 0.34.1 adds it (test `test_hedge_atlas_uv.py`).
Film check identical to 0.34.0 (97.3 / 92.1 / 19, 0 regressions); pre-flight GO. To see in game: single plants on
bank faces, no grids of different plants in one card.

## 15 Dec: 0.35.1 patch (0.35.0 film-check regressions; no full review)

review-v0.35.0: 12 race barriers lost behind backing edges (`barrier_backing_from_film` at Laurel Bank exit; the
neighbour fallback copying 2022 fence set-backs at the Bungalow and Kate's car park). 0.35.1 floors any backing edge
at the barrier's set-back + 0.5 m, joins short edge pieces at mouths, re-anchors the 2023 film at the Laurel Bank
cottage (it ran ~48 m late), and draws the Crosby bus bay along the road. Film check like for like vs 0.35.0: 22 fixed,
0 regressed (97.4 / 88.6 / 20). In game: barriers at 14,110 L, 49,560 R and 54,300 R stand in front of the fences.

## 15 Dec evening: load crash was the audio device, not the track

0.35.1 crashed on load four times with `onFatalError 11` (access violation at `rFactor2 Mod Mode.exe+0x7003cb`), always
right after the car's sound init; so did a core-only scene, everything on legacy materials, and stock Loch Drummond.
The trace says `Failed to initialise audio device for OpenAL!` (13 Dec's good run: "Using default device: Headphones
(2- Arctis 7 Game)"). rF2 crashes loading the car's sounds when Windows has no working default playback device.
**Check the headset is on (or pick a connected default output) before blaming a build.** The 13 Dec crashes of 0.18.0
and 0.19.1 hit the same address: the scenery-IBL diagnosis of that night may have been this too (unproven). Bisect
helpers in `out/scn_bisect/` (not committed). 0.35.1 restored as installed afterwards (92 JSONs, original .scn).

## 15 Dec night: crossfall and banking from the 13 Dec car runs (reason for the road-surface change; test build, branch crossfall)

**The change.** The generator can now bank a bend and set the crown per station (`pipeline/road_crossfall.py`,
`data/crossfall.csv`, switch `road.crossfall_table`, on; `docs/crossfall.md` has the gates and results). Where no
`use` row acts the road is bit-identical to `grip-and-events` (MEASURED: the profile-only lap's zc, Z, E, N, off2,
width and line are identical with the switch off, and with it on everything outside the three places below).

**The reason (CLAUDE.md road-surface rule): new real-world data.** Chris's phone-logger runs of 13 Dec
(`work/car_runs`, private), read by `tools/car_run_crossfall.py` from the accelerometer and gyro. Half the difference
of the race and reverse passes is the tilt free of the phone's mount angle and the crown. Only rows that passed the
gate fixed before the results were seen act: driven both ways and |tilt| > 2 sigma (sigma 0.8-1.0 %). The film
channel (2022 car film) and a curvature rule for unmeasured bends both **failed** their gates and are off
(`road.crossfall_film: false`, `road.crossfall_rule: false`). The guides' adverse rows act as in 0.35.1.

**Where the road changed (MEASURED on the built profile; edges relative to the centre line, 0.35.1 in brackets):**

| Map m (with eases) | Place | Peak tilt | Crown | Left / right edge at the peak | Largest height change |
| --- | --- | --- | --- | --- | --- |
| 916-994 | bottom of Bray Hill, right-hand sweep | +2.27 % at 965 (falls right) | 2.5 % | -0.008 / -0.174 m (-0.091 / -0.091) | 8.3 cm |
| 1,785-1,845 | between Selborne Drive and the Quarterbridge braking | +1.94 % at 1,815 (falls right) | 1.74 % | +0.007 / -0.136 m (-0.092 / -0.092) | 10.0 cm |
| 2,466-2,574 | approach to Braddan Bridge, left-hander | -2.14 % at 2,535 (falls left) | 1.33 % | -0.132 / +0.031 m (-0.095 / -0.095) | 12.7 cm |

- Tilt changes at most 0.114 %/m in these runs (limit 0.15 %/m, ESTIMATED from highway practice). The lap's
  largest twist, 2.25 %/m, is the existing guide row at the Quarterbridge exit (1,965-1,980), unchanged.
- The centre line does not move; the lap closes exactly (0 mm); 249 stations of 60,799 change; plan positions,
  width and line are identical.
- Vertical load in the lane centres (+/-1.75 m): the right lane at Bray Hill bottom (966 m) +0.075 g (1.29 to
  1.37 g), the left lane -0.075 g; the lap's extremes are unchanged (-1.39 / 2.53 g). MEASURED on the profile.
- **Weak result, stated plainly:** 10 of 299 both-way bins passed, no more than chance gives at 2 sigma (4.6 %).
  Bray Hill (3 bins) and Braddan (6 bins) agree in sign in both directions and are probably real; the single bin at
  1,815 m is probably noise. The measurement attenuates features under 80 m, so these tilts are lower bounds.
- The crown at the use rows comes from the two lanes against an assumed 2.5 % mean (ESTIMATED absolute) and has no
  gate of its own: Braddan's 1.3-1.8 % and 1,815 m's 1.7 % act; Bray Hill's 2.8-3.0 % is clipped to 2.5 % because
  the generator only lowers the crown.

**The AI file** (same switch): the racing line, grid, pit boxes, garages and aux spots now sit on the true plane,
including the guides' adverse tilt that 0.35.1 ignored; `wp_normal` leans with the bank. Pit boxes come down 9.8 cm
and garages 28.5 cm onto the strip (0.35.1 floated them). AI lap 18:55.6 against 18:55.2, all at the guide rows
(up to 7.6 km/h slower at Sky Hill). Off restores the 0.35.1 `.aiw` byte for byte (MEASURED by the generator step).

**Checks on the built test lap** (worktree `build/lap`, not numbered, not exported; section 1 OBJs against the
main checkout's 0.35.1, changed stretch 880-2,620 m and a control stretch 3,000-4,500 m; `out/crossfall/geom_*.json`):
- Road vertices moved only at 916-2,574 m, at most 12.7 cm; no vertex moved in plan; none elsewhere in section 1.
- Paint sits 8.0 mm above the road (1st-99th percentile 7.49-8.51 mm on the changed stretch; 0.35.1 7.49-8.50).
- Road edge against the verge, kerb and mouth meshes: every matched boundary vertex has a 0.0 mm step before and
  after; unmatched boundary vertices 126 before and after (the same junction mouths). Kerbs and pavements keep their
  118.8 mm upstand (the largest moves by 1.7 mm with the bank). Side-road vertices next to the road: unchanged.
- AI waypoints on the road surface: within 0.53 mm before and after.
- Budgets: RaceSurface and Markings triangles in the worst view are unchanged (76,256 and 7,004). Worst view
  1,249,967 triangles and 883 objects against 1,274,643 and 911 in 0.35.1: that drop is race-day life off on
  `grip-and-events`, not crossfall. Textures were not built. Warnings as before.

**What Chris should feel** (drive these, not the whole lap):
1. **Bray Hill bottom, 920-990 m:** the road falls a little to the right through the right-hand sweep at the
   bottom; the compression feels slightly heavier on the right side of the road, lighter on the left.
2. **About 1,815 m, before the Quarterbridge braking:** a slight fall to the right for about 60 m. If it feels like
   a twitch with no reason, that is the probably-noise bin: say so and it is held.
3. **Approach to Braddan Bridge, 2,470-2,570 m:** the road falls to the left into the left-hander, with less crown;
   the right edge sits about 13 cm higher than in 0.35.1.
4. AI cars a little slower through the guides' off-camber places (Sky Hill most), and the pit and garage spots on
   the ground.

## 15-16 Dec night: crossfall review findings settled (reason for the road-surface change; test build, branch crossfall)

The review of the crossfall branch found that none of its three banked places is safe to apply, and a twist in the
guides' tilt that 0.35.1 already had. Settled the same night; details and numbers in `docs/crossfall.md`,
"Post-hoc holds" and "Results".

**The measured banking is withdrawn from the road: every `data/crossfall.csv` row is now `held`.** Reasons, each
written in the row's note and marked post-hoc:
- Bray Hill bottom (935-975 m): a race pass restarted there after a stop; the race contribution spikes in the
  two bins after the restart and the at-rest reading disagrees by about 2 %. Bins within 100 m of an on-course stop
  are now held.
- 1,815 m: the tail of the held Selborne plateau, on a straight. The Selborne hold now runs to 1,840 m, and a lone
  10 m departure is held.
- Braddan approach (2,495-2,555 m): the race car drove within 1 m of the map line, on the crown, so the crown reading
  (1.3 %) was a lane artefact and the tilt carries a lane term (sigma 1.56-1.73 % against -2.1 %). Held.
- Body roll: every first-run use row needed k >= 0 %/g, and the estimators span -7.7 to +7.5 %/g; sigma_k is now 5.89.

**Reason for the one road-surface change that does act (CLAUDE.md road-surface rule): a defect in the generator,
MEASURED on the built lap, not new real-world data.** The guides' adverse tilt follows its bend through
tanh(curvature x 300 m), so where a bend changes hand under a guide row the tilt flipped within a few metres:
Quarterbridge exit -2.94 % at 1,964 m to +2.47 % at 1,968 m, and back from +2.34 % at 1,978 m to -2.24 % at 1,982 m
(2.25 %/m, about 34 cm of opposite edge lift in 4 m, edge-height second difference 79 mm/m2, the lap's largest; the
same in 0.35.1). New switch `road.guide_tilt_rate_limit` (on; false restores the flip) limits the guides' tilt to
0.15 %/m, the table's own limit. It only ever cuts a peak, never raises one.

**Where the road changed against 0.35.1** (MEASURED: RaceSurface vertices of all 13 sections of the test build against
the main checkout's 0.35.1; every vertex matched in plan within 1 cm; `out/crossfall/road_vs_0351.json`):

| Map m | Place | Before (0.35.1) | Now | Largest height change |
| --- | --- | --- | --- | --- |
| 1,900-2,099 | Quarterbridge exit (guide row 1,960-2,060) | flip -2.9 / +3.0 / -3.0 % in 4 m steps | ramp through zero, +1.0 % at most between the two adverse stretches; -2.8 % kept before, -2.9 % after | 15.8 cm (320 vertices) |
| 38,800-38,999 | Whitegates (guide row 38,800-38,900) | -2.2 to +3.0 %, 0.48 %/m | -0.8 to +2.9 %, 0.15 %/m | 5.3 cm (136 vertices) |
| 54,200-54,399 | Keppel Gate (guide row 54,220-54,300) | 0.17-0.18 %/m | 0.15 %/m | 0.5 cm (67 vertices) |

Everything else: under 1 mm. Centre line, plan, width and the start-line closure: unchanged (MEASURED,
`build/lap/centreline.csv` x, y, z, width and map station identical to 0.35.1). The lap's largest tilt rate is now
0.15 %/m (was 2.25). The first branch build's changes at Bray Hill, 1,815 m and Braddan are gone.

**The AI file:** pit, garage and aux spots on the strip now have their own switch, `road.pit_spots_on_plane` (on;
false = 0.35.1 heights, 10-29 cm above the strip), so `crossfall_table` off/on compares only the crossfall.
MEASURED against the first branch build: lap waypoint positions, pit, garage, grid and aux spots identical; 73
`wp_normal` change (the withdrawn banking and the Quarterbridge, Whitegates and Keppel Gate ramps). Against 0.35.1:
PitPos 11 of 11 lower by up to 9.8 cm, GarPos 33 of 33 by up to 28.5 cm, 2 aux spots by 9.8 cm, onto the strip;
524 `wp_normal` lean with the guides' tilt and the crown. AI lap 18:55.6 (0.35.1 18:55.2).
Build checks: worst 180-degree view 1,249,963 triangles, 883 objects (first branch build 1,249,967 and 883);
collision 1,414,938 triangles in 3,153 objects; warnings as before. `python -m pytest -q tests`: 329 passed, 1 skipped.

**What Chris should feel** (drive these, not the whole lap):
1. **Quarterbridge exit, 1,960-1,990 m:** no sideways jolt as you leave the roundabout; the off-camber is still there
   before and after. If the exit felt like a jolt in 0.35.1, this is the fix: say whether it is gone.
2. **Whitegates, 38,800-38,900 m:** the change of camber through the bend is smoother.
3. Bray Hill bottom, 1,815 m and the Braddan approach are as in 0.35.1 again (the first branch build banked them).

## 17 Dec: the road from Chris's 16 Dec lap both ways (reason for the surface, banking and line changes; test build, not exported)

**Reason (CLAUDE.md road-surface rule): new real-world data.** A whole lap in each direction with the phone logger. Record,
tests and limits: `docs/car-run-20261216.md`. Chris approved the crests, the banking and the bend below Kate's on cards,
17 Dec.

- **Heights:** crests and dips from the accelerometer; 29 guessed ones dropped. Lap-wide height change 0.35 m RMS, 1.53 m at
  most (47,970 m). Vertical g at the build's speed: 0.136 RMS, was 0.164 with the guesses on top of the measured road.
- **A step at the start line**, found and fixed before the build: the new solve treated the lap as open-ended and left 0.6 m
  between its ends (3 g at 240 km/h). It now solves the lap as a loop.
- **Banking:** 25 bends, 3.84 km including ramps, 5.9 % at most, never faster than 0.15 %/m.
- **Line:** two places moved, nothing else (MEASURED against 0.35.1): Ginger Hall 32,435-32,669 m by up to 1.25 m, below
  Kate's 54,565-54,709 m by up to 1.34 m.
- **Surface:** Waterworks, Whitegates approach and 13th Milestone approach are plain (measured smooth); 20,800-21,200 m bumpy.
- **AI:** lap 18:45.1 (the 15 Dec branch build 18:55.6): banking and gentler crests. Its flat-out zone at Ballacrye moved to
  the measured crest; without that it lifted by 12 km/h there.
- **Test build** (main code of 17 Dec, own worktree, no textures or packaging): worst 180-degree view 1,271,430 triangles and
  886 objects (2,250 m); film check 97.4 / 88.4 / 20 runs (0.35.1: 97.4 / 88.6 / 20); nothing new stands in the road
  (`tools/road_clear_check.py`: the same 7 small overlaps as 0.35.1).
- **Film check fix:** it read 501 of the new stone-topped walls at half their height, because the stones crowd the top with
  vertices. Fixed in `tools/film_check.py`. About 110 of those walls still read short of the film's class: open.

**What Chris should feel** when this is exported: Ballacrye's crest 150 m later; no jump at Black Dub (say if that is wrong);
Barregarrow with one clean dip; gentler crests almost everywhere; support from the road in Creg-ny-Baa, Windy Corner,
Brandish, Hillberry and the Verandah; a tighter left below Kate's.

## 17 Dec, later: measurement before driver notes (reason for more surface and camber changes; not exported)

**Reason: Chris's rule** (`CLAUDE.md`, `docs/decisions.md`): the notes are mostly from bikers, and the rigs race four-wheeled
cars of every type and speed, so they are not valid for road design. What still rested on them after the entry above:

- **Short bumps:** 13 the car crossed both ways without a trace and 2 felt in one direction only are gone. Eight stand where
  the car felt them (sizes ESTIMATED). Ballaugh Bridge stays: its jump is sized from film of a car.
- **Adverse camber:** every guide row is off (`config/track.yaml` `camber.guide_rows`; `all` restores them) but Selborne Drive,
  which the 13 Dec runs measured. The Quarterbridge exit, Appledene, Black Dub, Sarah's Cottage, Douglas Road Corner, Glen
  Tramman, Sky Hill and Whitegates are on the plain crown. No reading at Glen Tramman: plain because nothing is measured.
- **Bumpy surface:** only the nine stretches (6.6 km) the car measured as the roughest fifth of the lap. New against 0.35.1:
  Westwood, Kirk Michael, Ballaugh, before and after Ballacrye, Parliament Square to May Hill.
- **Not changed:** grip, which nothing has measured (Chris, 17 Dec: keep all the zones). The high-grip, polished and damp stretches still come from the
  films and guides.

Test build again (own worktree): worst view 1,271,442 triangles and 882 objects;
AI lap 18:44.1. Frame rate not measured.

## 17 Dec, later still: short bumps with their own size (reason for a surface change; test build, not exported)

Chris: "Why would we add a fixed size to bumps?" The eight short bumps built that morning were sized from the g a car felt
at an assumed speed. Reason for the change: a bump is a shape in the road, and the recording can give it.

- **MEASURED**: 29 bumps, 6 to 38 mm, worked back from the jolts of both lanes through the car's own springs and wheelbase
  (`tools/car_run_bumps.py`, `data/measured_bump_shapes.csv`, switch `elevation.measured_bumps`). No speed in them.
- **Gone**: the eight speed-sized lips. Ballaugh Bridge stays, sized from film (ESTIMATED).
- **Not built**: 11 places where the two lanes differ, 8 felt in one direction only.
- **Not a clean pass**: two of the four marks set beforehand were missed, and the method was adjusted after that.
  Chris chose "on, marked provisional". Table and limits: `docs/car-run-20261216.md` 1b.
- **Test build**: all 29 stand in the built road at 92 to 102 % of their size; worst view 1,271,442 triangles / 882 objects;
  AI lap 18:44.0; `road_clear_check.py` finds 3 overlaps of 0.10 m, all yellow barriers. Frame rate not measured.
- **To check in the game**: 18,725 m, 42,065 m, 42,400 m and the Bungalow tram crossing (49,648 m) should be felt, not jumped.

## 17 Dec: 0.36.0 built and reviewed (export and install approved by Chris)

- **Bumps are not counted twice.** The review read them x1.26 too large by comparing the built road with the added short
  part alone. Against the whole road from the jolts (8-30 m band): 0.94, r 0.96 (medians). 36,400 m stands out at x1.38.
- **The profile's own short crests are about a fifth too strong** (slope 1.2 in that band, MEASURED): the shape fuse takes the car
  as following the road, but at 18 m/s it rides a 26 m wave at x1.16 and a 20 m wave at x1.29. It offsets the shapes' loss
  at the bumps; away from them short crests may be a little high. To do with the 9-26 m waves: divide by the car's response there too.
- **Banking is mild**: the tilt ramps inside each bend, so its mean is 64 % of the measured figure (median of 25). Next: start the
  ramp before the bend.
- **Stone walls "reading low" is the film check's fault**: 36,880 L checks at 0.60 m and stands 1.14 m; 54,500 R 0.61 and 1.47.

## 0.36.0 full lap (17 Dec evening, Chris driving; captures `out/capture/drive_20261217_1952_20261217_1952`, 934 stills)

**Chris's verdict (17 Dec): "the track felt very good after our recent modelling work"**, nothing immediate to do on the road itself.
So the measured crests, dips and banking of 0.36.0 stand. The 29 short bumps stay on; he did not name any of them.

His list, each with its task. SEEN = checked the same evening in his stills, most beside the 2023 film:

| Chris | Seen | Task |
| --- | --- | --- |
| Junctions feel like race-track corners: Quarterbridge, Braddan, Ballacraine, Parliament Square, Signpost, the Nook | SEEN at Ballacraine, Parliament Square, the Nook | T-009, T-033 to T-037 |
| Trackside trees, hedges and foliage need an upgrade, as the stone walls had | SEEN: bare trunks and pine-like crowns where the film has broadleaf trees full to the ground | T-015, T-014, T-012 |
| Distant views from the Mountain far too basic: must be prioritised | SEEN: one smooth grey-brown, tile grid at 49,558 m, pale sea | T-029 |
| Shrubs popping in over the Mountain | Draw distances 80 to 240 m | T-039 |
| Trees flashing | Cannot show in stills; cause not known | T-038 |
| Tarmac grain a little repetitive, worst with HDR off | SEEN: even white speckle | T-040 (**reason for a road-surface change**) |
| Line paint too perfect | SEEN | T-041 (**reason for a road-paint change**) |
| Cube tops on Kirk Michael's zebra beacons; bus stop lettering the wrong way round; signal head missing at Glen Vine; grass through boards after Sarah's Cottage | Cubes 22,944 m and grass 15,841 m SEEN | T-042 |
| House before milestone 7 sticks out: realistic? | **No.** The film at 11,215 m has a low wall and a house set back, no porch | T-042 |
| Are lamp posts too frequent? | 180 drawn, 118 confirmed by film (build log) | T-043 |
| St Ninian's school; Black Dub building; Glen Helen car park drops away; Milntown entrance missing; pit lane exit | School, Black Dub and car park SEEN | T-044 to T-048 |

Found on the way: the Parliament Square shop sign reads "Kestrel Insuraurance" though the config spells it right (T-042).

From the logs:

- **Loaded and exited cleanly**: the trace ends in the normal shutdown, with no error from the track. One full lap, 19:55 to 20:27.
- **fps** (detail setting not logged, taken as Full, as the 0.35.1 run): whole lap 225 average, 1 % low 140, 0.1 % low 76 (0.35.1: 232,
  142, 86). All seven named places pass.
- **Under the 110 floor (1 % low; 0.35.1 in brackets):** 13.5-14.0 km 93 (83), 2.0-2.5 km 95 (101), 13.0-13.5 km 106 (121),
  57.5-58.0 km 108. The review expected 13.5-14.0 km to gain and stay short. 2.0-2.5 km holds the build's worst view for triangles
  (2,250 m, 1,410,714). One run each, so differences of a few fps may be chance. Task T-002.

## Not done yet

- `.rfcmp` package (MAS2 has no command line) and ModMgr install.
- Driving checks 4c to 4g on the v4 build.

## For the Python pipeline

Dated reasons for changes to the road paint and layout, newest last, then the historical list.

12 Dec: road paint re-stationed with the film survey (reason: s2/s3 paint rows sat 72-185 m from the film's place;
give-ways re-snapped). 414 paint rows moved more than 3 m (s1 69, s2 275, s3 66, s4 4; most 186 m, at Barregarrow):
the s1 rows follow seven new map-checked anchors for the 2023 film between the Highlander and Greeba Bridge
(8.7-10.3 km, up to 110 m). Check in the car: centre lines and give-ways at Glen Helen, Barregarrow, Kirk Michael
(Station Road, Slieau Curn Park, Orrisdale), Sulby, and Greeba Castle.

14 Dec: **Governor's dip exit centre line moved to the films (Chris 14 Dec card: move to the films).** Reason: the
solid line with the broken line on its right, where the dip joins Glencrutchery Road, started at 60,090 m, about 85-90 m
later than both films show. SEEN: 2023 onboard 1251.5-1252.0 s (the dip's right-hand line turns into the solid line and
the broken line opens on its right, beside the bike at 1252.0 s = 60,000 m by the checked anchors 1247.1 s = 59,918 and
1252.7 s = 60,009) and Harrison 2025 onboard 1036-1037 s (60,030-60,050 m: the pair already under and to the right of
the bike). Only that row's start moves, 60,090 -> 60,000 (its end, 60,130, and every other paint row stay; the dip's
left edge line and the no-centre-line run are still held). Kept by a row in `data/paint_survey_additions.csv` so a
`film_survey.py merge` leaves it; the hold at 1252.32 s in `data/paint_survey_holds.csv` stays for the other rows.
ESTIMATED: the start +-10 m. Check in the car: the double line begins at the Victoria Road mouth, not 90 m on.
Held, unchanged (Chris: hold): the unpainted left edge run at 2,856-3,517 m; its rows stay in the held list.

14 Dec: **Kirk Michael, 23.9 km R: the blue house (Chris 14 Dec card).** The first house of the terrace after the
village (map 312edf9d, 23,889-23,918 R) was `stone_manx`; the 2023 onboard at 497.0-497.4 s shows its front painted a
mid blue with white bays and a blue front wall (SEEN). `data/building_fronts.csv` now gives it `render_blue`, a new
textured-family look (`pipeline/styles.py` FAMILY_ONLY, 0.44, 0.53, 0.71, from the film's sunlit front about 112, 136,
180; ESTIMATED value). The machine-traced footprint ran about 16 m on past the blue house into the darker stone house
with red window surrounds, so it is split: a `remove` row drops 312edf9d and two `add` rows put back the blue house
(23,889-23,902 R, 3.5 m back, `render_blue`) and the stone house (23,902-23,918 R, 6.5 m back where the outline steps
back 3.4 m, `stone_manx`), both two storeys, slate, SEEN at 497.0-497.7 s; depths (8 m) and set-backs ESTIMATED.
`pipeline/scenery.py` lets an add stand where a footprint named by a `remove` row was (the room check skipped it).
Section build 23.3-24.5 km: blue house 104 m2 at 3.6 m, stone house 128 m2 at 6.7 m; no other building changed.
14 Dec: **side-road give-way lines now cover the approach half only** (reason: Chris, 14 Dec: "the double dashed
white painted line runs all the way across the junction in many places; a typical junction would only use this half
way across"). Cause: `pipeline/markings.py` drew the two broken lines (diagram 1003) along the whole mouth that
`scenery.junctions()` builds, which is the side road's width plus a bellmouth splay each side, so they ran kerb to
kerb and past both kerbs. The course itself has no give-way across it: the course-lane ones (Quarterbridge, Braddan,
Ballacraine, Signpost) were already one lane wide. Now (TSM chapter 5): the lines run from the side road's centre to
its kerb on the approach half (left-hand roads: the half further along the lap; right-hand roads: the half before),
with a 2 m, 100 mm centre line back from them (length ESTIMATED); the exit half is bare. Stop lines (diagram 1002.1)
are unchanged. Exceptions a film shows painted the whole way across are in `data/give_way_width.csv` (SEEN: Crosby
right arm 165.9 s, the Bungalow's Sulby Glen Road 1029.5 s). Switches: `markings.give_way_half_width` (false = as
0.22.0), `markings.give_way_centre_m` (0 = no centre line). No triangle (diagram 1023) is drawn on side roads (none
ever was); the course-lane give-ways keep theirs on the entry side. Film check (2023 onboard, full-resolution
frames; not committed): the table is in `docs/road-paint.md`. Check in the car: Snugborough
(3,619 R), Ashlar Drive (3,752 L), Crosby (7,664 R), Kirk Michael (22,694 R), the Bungalow (49,697 R).
Checked on the `pilot` section (2.8-7.8 km): 20 side-road give-ways half width, 1 full (Crosby), paint
14,774 -> 14,098 triangles; top-down plots of the built paint at 3,622 R, 3,756 L, 6,648 R and 7,668 R show the
lines on the correct half (left roads: the half further along; right roads: the half before) with the centre line
at the mouth's centre. Not checked with `tools/render_offline.py`: the pilot texture build ran out of memory.

15 Dec: **survey and check tools made reliable (no content change).** (a) The committed survey is the source:
`merge` never moves a locked row (`placed` hand/kept; 154 rows locked on staging-0.36, the ~150 a plain merge would
have moved, up to 212 m) and `ingest` reads each `work/` stretch file once (`data/survey_ingested.csv`); a `merge
--dry-run` now moves 0 rows (docs/film-survey.md "The committed survey is the source"). Kept rows to release in a
build that checks them: 2025 race-day rows Hawthorn-Ballacraine (184-208 s, 69-212 m ahead of the film) and 2023
race-day/paint rows Keppel Gate-Creg and the Nook. (b) `merge --dry-run` no longer writes
`build/lap/survey_alignment.csv` (it wrote into the build being exported). (c) `texgen.strokes` blades are lines, not
dots (`settings.strokes_solid`; in the build only the straw grain changes). (d) `film_check.py` finds the previous
build in the main checkout and other worktrees, skips tags whose accuracy.csv is gone, takes `--prev`, and stops
without a history row when accuracy_check fails.

Items 1-5 below are all in the pipeline (checked 15 Dec: `RealRoadTD="natural"`, `wp_pathinfo2` with time and speed,
`autogengridf=(-1.0, ...)` and the BLOCK path, the RDLT start lights, the stock header keys and `[AUX]`); kept for the
record.

### Historical: the list from Runs 5 to 7 (8 Dec)

Kept for the record. Items 2 to 5 were built in v6 to v12 (see the race-start notes in
`docs/history/handoff-log-to-20261215.md`); item 1 (`.wet` presets) was not checked on 15 Dec.
New generator work goes in `docs/tasks/`, not here.

No generated file was edited by hand. Needed from the cloud build:

1. **`.wet` Real Road presets** (`pipeline/rf2_files.py`): the game looks for `preset:Light.rrbin`
   in the layout folder and does not find it. Allow `natural` (no preset; the public-road case) and
   quote the value as the stock files do (`RealRoadTD="natural"`). A real preset needs an `.rrbin`
   saved from a ModDev session on this track and shipped in the layout folder.
2. **`.aiw` path speed and time** (`pipeline/aiw.py`): write `wp_pathinfo2=(path, offset, time_to_next_s,
   speed_mps)` on every racing-line waypoint for every path, instead of `-1,-1`. Speed from the
   speed profile (`ai_line.csv`; LEFT/RIGHT can take the same speed), time = distance to the next
   waypoint on that path / speed. Keep `-1,-1` only on pit-lane waypoints, as the stock files do.
3. **`.aiw` start settings** (`pipeline/aiw.py`), to match the stock and working files: `autogengridf=(-1.0,
   ...)` and `autogenaltgridf=(-1.0, ...)` so the game uses our `[GRID]` spots; a fourth path
   `definepath=BLOCK` (its own `pathtime`, and `wp_pathinfo2`/`wp_oriantation`/`wp_pathflags` for
   path 3 on every waypoint; the racing line itself will do); `StartingStretch=20`;
   `LaneSpacing=4.50`. Possibly `teleportwp=(-1)`.
4. **Start lights** (`pipeline/build_track.py` / `rf2_files.py`): a `StartLight` object over the start
   line (a gantry, out of the car's way), written to an OBJ with one material per light named
   `RDLTA`, `RDLTB`, ... (as many as `NumStartingLights`, now 2), and an `Instance=StartLight` in the
   `.scn` with `MeshFile=StartLight.gmt CollTarget=False HATTarget=False`. `windows/export_gmt.py`
   gives each material a flat texture named after it (`RDLTA.tga`), dark red. Optional: `PITLIGHTIN`
   / `PITLIGHTOUT` at the pit lane ends, same idea.
5. **`.aiw` values that differ from every working file** (run 7 table): `wp_pitlane=(1)` on every
   waypoint, `pitlanepaths=(2,3)`, a `trackstate` like the stock ones (395), the last pit waypoint
   pointing on to another pit waypoint or back to the racing line rather than to itself, an `[AUX]`
   section, and the four missing header keys (`DelayPitCrewLoad=0`, `ultracarefulyellow=0`,
   `SafetyCarReleaseDist=(0.8500, 0.9500)`, `AIDraftStickiness=(4.0000)`).

## 17 Dec, Ballacraine (T-009): junction layout (reason for road paint changes; test section only, not exported)

Chris after driving 0.36.0: Ballacraine should be "a proper 4-way signalled junction"; the side roads "drop away
dramatically" and the markings are wrong for the type of junction. New `pipeline/junction_layouts.py` from
`data/junction_layouts.yaml`, switch `scenery.junction_layouts` (method `docs/junction-layouts.md`, plan
`docs/junctions/ballacraine.md`). The course's line, heights and camber are not changed.

Paint changes and their reasons:

- **Course signal stop line moved 12,213-12,219 m to 12,228-12,234 m** (`data/road_paint_survey.csv`,
  `data/paint_survey_additions.csv` row 102). New real-world evidence: the 2022 car film frame at 755.17 s, matched to
  the build at 12,219 m by the former hotel's size in frame, shows the stop line 9 to 10 m ahead of the car; the
  OpenStreetMap signal node stands at 12,231 m. The old row came from the film's time placement, which lags here.
- **Rule give-way line across the Curragh Road mouth (12,262 m) removed**: the junction is signalled (SEEN 2022 car
  film 754-759 s; photos 2011 and 2023). `markings.py` drops rule give-way lines at mouths a layout owns.
- **New side-road paint** (drawn by the layout, not on the course): signal stop lines on the approach halves of the
  St John's and Curragh arms, centre lines on both, the white edge line along the hotel forecourt (SEEN photo 2011).
  The crossing itself stays unmarked (SEEN 2022 755.5-758.1 s).

Checked in a section build (11.6-13.0 km) beside the 2022 and 2023 films at three points on the approach; budget
+2 objects and about +5,000 triangles per 180-degree view. To check in the game: the open, level junction, no drop
down St John's or Curragh Road, signals on every approach, the moved stop line.

## 18 Dec, six small faults from Chris's 17 Dec drive of 0.36.0 (T-042; test sections only, not exported)

Reason for the one road paint change, and what was found for the others. The course's line, heights, camber and
stations are not changed.

- **BUS STOP lettering turned to read from the driver's seat** (`pipeline/markings.py`, switch
  `markings.bus_bay_driver_text` in `config/track.yaml`; false = as 0.35.1-0.36.0). Chris: "bus stop text needs
  rotating to read from driver's view". New real-world evidence: the 2022 car film at 496.7 s (Crosby, 7,560 m L) shows
  each word across the bay, upright to the driver, BUS the farther word and STOP the nearer, both reading left to right
  from the seat (SEEN); the 2023 film is not sharp enough there to read. 0.35.1 had read the words along the bay from the
  footway. Drawn bays: 4,191 m L, 7,555 m L, 60,477 m R (the right-hand bay reads for traffic going against the lap, as
  the real one does). ESTIMATED: letter size (0.42 m wide, 1.6 m long) and 2.2 m between word centres.
- **Belisha beacons**: the amber lamp is a globe (144 triangles), not the 0.30 m box (`config/signs.yaml`
  `belisha_globe`). 2022 car film notes "amber globe" (data/signs_manual.csv, 22,980 m).
- **Glen Vine signals (5,969 m L)**: a film padding row for a traffic light pole with no mapped signal head within 8 m
  drew a bare 3.2 m grey post. Now such a row draws the full signal pole and head (`config/dressing.yaml`
  `race_day.signal_pad_heads`). SEEN 2023 film 140.0 s and 2022 car film 381 s: heads on both left poles.
- **Kennaa cottages (11,200-11,228 m L)**: the white "porch" was the generic gabled porch, 1.5 m proud, on a building
  whose front is at the road's edge, so it stood on the footway. A porch now needs 2.2 m to the road edge
  (`scenery.porch_room_m`); the two buildings are styled from the 2023 film 230.1-230.2 s (white gabled cottage at the
  road, grey render house set back, `data/building_fronts.csv`), and the low white wall with piers in front of the grey
  house is a `front_garden_walls` run (switch `scenery.kennaa_cottages`).
- **Grass through the boards after Sarah's Cottage (15,832-15,865 m L)**: hedge, shrub and tuft cards stood in front of
  and through the boards set against the hedge. The build now removes plant faces in front of or through any race
  board, barrier or air fence face above 0.3 m from its foot (`scenery.keep_barriers_clear`; trees are left, a cut
  trunk would float). `tools/barrier_clear_check.py` on the 0.36.0 lap: 224 places, 683 m along 6,070 m of boards and
  barriers. Section 15.4-16.2 km: 10 places, 65 m without the guard; 0 with it.
- **"Kestrel Insuraurance" at Parliament Square (38,174 m)**: not a model fault. The panel, the atlas, the game's DDS
  and the exported face all read Kestrel Insurance, and offline renders read it correctly. The drive still (c026_006)
  puts the seam between the left and centre screens across the sign: each screen is its own camera, and the board
  is drawn twice where they meet. `tools/sign_lettering_check.py` on the 0.36.0 lap: 43 of 47 panels compared with
  config/branding.yaml, 0 differ (the 4 Ginger Hall blackletter panels need BRANDING_FONTS to compare); 178 bld_brand
  triangles, 0 across two panels, upside down, mirrored or squeezed.

## 18 Dec, Quarterbridge (T-033): junction layouts for both mini-roundabouts (reason for road paint changes; test section only, not exported)

Chris after driving 0.36.0: "Quarterbridge roundabouts not aligned properly". Two new layouts in
`data/junction_layouts.yaml` (Quarterbridge (Peel Road) and Quarterbridge (New Castletown Road)), behind the existing
switch `scenery.junction_layouts`; plan `docs/junctions/quarterbridge.md`. The course's line, heights, camber and
stations are not changed. An overlay of the 0.36.0 build on OpenStreetMap registers to about 1 m here; the course
line runs about 2 m smoother than the mapped line between 1,955 and 2,000 m (the map is the line's source); no error
to correct.

Paint changes and their reasons:

- **Second disc moved from 1,989 m, 3.5 m left, 3.0 m across, to 1,993.5 m, 4.0 m left, 3.8 m across** (the course
  is 12 m wide here, so it stays on the course; a disc that crossed the edge would be clipped there and its outer part
  painted on the layout's pad). New evidence: Chris's aerial of 13 Dec read against the mapped pub and our stations (+-3 m)
  puts its centre about 4.3 m left at 1,993.5 m and its size about 4 m against the aerial's 5 m scale bar; the 2023
  onboard shows it about 10 m ahead at 58.06 s (1,985 m) and beside the rider at 58.57 s (1,995 m); the map's
  mini-roundabout node lies on our line at 1,993.0 m. In 0.36.0 it was drawn 4.5 m short of that and 1 m smaller.
- **First disc unchanged** (1,950 m on the line, 3.5 m; map node at 1,947.7 m; aerial 13 Dec; 2022 car film
  153-155 s); it is now drawn by the layout's hand-off, clipped at the course's edge.
- **New side-road paint** (drawn by the layouts, not on the course): give-way lines (two broken lines, TSRGD 1003) and
  a give-way triangle (1023) on the Peel Road (south) arm 9 m out; give-way lines on New Castletown Road 10 m out
  (SEEN aerial 13 Dec: across two entry lanes); the pelican crossing's two rows of studs and both stop lines 51.5 m
  along New Castletown Road (MAP node 9895780118 and its two signals); centre lines on both arms.
- **Not changed**: the hatched area and the course's give-way lines and triangles between the two discs
  (1,962-1,982 m, from the 13 Dec aerial). The refuge island they surround (MAP crossing island at 1,964 m) and its
  bollards are present in the 2022 car film (157.5-160.2 s, open roads) and absent in the 2023 onboard (56.8-58.1 s,
  race day): it is recorded in the layout as lifted for racing and not drawn.

Checked in a section build (1.25-3.45 km) beside the 2022 car film and the 2023 onboard at five points on the
approach and from above beside the map; budget +4 objects and about +4,000 triangles in the busiest 180-degree view
of the section. To check in the game: both discs where the films have them, the two side roads open and level at
their mouths with kerbs, footways and give-way lines, the crossing signals on New Castletown Road.

## 18 Dec, Braddan Bridge and Kirk Braddan (T-034): junction layouts (reason for road paint changes; test section only, not exported)

Chris after driving 0.36.0: "Wall at Jubilee Oak roundabout is incorrect" and "Braddan mini roundabout not properly
aligned with junction". Two new layouts in `data/junction_layouts.yaml` (Braddan Bridge (Jubilee Oak) and Kirk Braddan
(Saddle Road)), behind `scenery.junction_layouts`; plan `docs/junctions/braddan.md`. The course's line, heights,
camber, stations and the Jubilee Oak island (`road.islands`) are not changed.

What was wrong: at Braddan Bridge the survey's stone wall on the right ran along the course's edge across the mouth of
Braddan Road and round to the island, and there was no Braddan Road at the ring; the films show the road opening wide
to the right with the wall turning up Braddan Road behind its east footway (SEEN 2022 car film 196.0-197.9 s, 2023
onboard 74.6-75.5 s). At Kirk Braddan the disc was painted at 2,813 m, 36 m past the map's mini-roundabout node
(2,776.9 m), with the course's give-way line at 2,786 m, 9 m past the node.

Paint changes and their reasons:

- **Kirk Braddan disc moved from 2,813 m to 2,776.5 m** (on the line, 3.0 m), drawn by the layout (the
  `markings.mini_roundabouts` entry at 2,813 m is replaced inside the layout's radius; the switch's false restores it).
  Evidence: the map node at 2,776.9 m; the 2022 car film's rows (paint survey) put the give-way line at 2,770 m and
  the disc at 2,770-2,782 m (211.1-211.9 s); the 2023 onboard's rows here are placed about 16 m late (its give-way at
  82.2 s placed 2,786 m, its triangles at 82.3 s placed 2,792 m, after the line).
- **Course give-way line moved 2,786 m to 2,770 m and its triangles 2,792 m to 2,766 m** (`data/road_paint_survey.csv`,
  the two video_2023 rows at 82.2 s and 82.3 s; held there by four rows in `data/paint_survey_holds.csv` so that a
  re-run of the survey placement gives the same). Evidence as above: a give-way line must lie before the disc it
  serves, and the 2022 car film's rows put them at 2,770 and 2,766 m.
- **New side-road paint** (drawn by the layouts): give-way lines at Braddan Road's ring entry and on Saddle Road
  (with a triangle), centre lines on both (Braddan Road's from 13 m, past its splitter island).
- **Not changed**: the course paint at Braddan Bridge.

Not paint: the Braddan Road east retaining wall (stone, 2.2 m, behind the east footway from 2,597 m and 70 m up
Braddan Road); Braddan Road's splitter island with a yellow keep-left bollard and a white bollard (SEEN 2022 car film
196.0-197.9 s, MAP crossing island); the Kirk Braddan approach island recorded as lifted for racing (SEEN 2022
208.9-211.1 s, gone in the 2023 onboard 81.2-81.6 s).

Checked in the section build beside the 2022 car film and the 2023 onboard (2,576-2,621 m and 2,746-2,761 m) and from
above beside the map; budget for the four layouts together +6 objects and about +4,800 triangles in the busiest
180-degree view of the section. To check in the game: Braddan Road open and climbing to the right with the wall up its
east side, the island with its bollards, the Kirk Braddan disc where the junction is and the give-way line before it.

## 18 Dec, Signpost Corner (T-036): junction layout (reason for road paint changes; test section only, not exported)

What was wrong (Chris's still c035_004 of 17 Dec, 0.36.0; section build of 0.37.0's code at 58.30-59.35 km): the A39
straight on was the map's ribbon with a 21 m rule bellmouth, stone wall returns at its mouth, a rule stone wall 0.8 m
behind each kerb and no island; the rule bellmouth paved a fan of the course's verge north of the mouth; a green-roofed
stone barn (rule) and a two-storey white house (rule) stood on the left where the 2022 car film shows bungalows.

Paint changes and their reasons:

- **The A39's give-way line** is now drawn by the layout across the A39's approach half, 6 m out from the map node at
  the A39's splitter island (TSRGD 1003), in place of the survey row's side-road give-way line along the course's left
  edge across the mouth (`give_way_side_road_half` at 58,902, drawn by markings.py; the layout owns the mouth, as at
  Quarterbridge and Braddan). Evidence: SEEN 2022 car film 3,189.0 s (frame 58,890), the double broken line runs from
  the A39's island to its north kerb, at the A39's own mouth, not along the course.
- **New side-road paint**: a centre line on the A39 from 12.5 m (past its island) to 200 m; the studs and stop lines of
  the A39's pelican crossing 145 m out (MAP).
- **Not changed**: the course's own paint (the give-way line and triangle at 58,890-58,902, the disc at 58,905 on the
  line 3.0 m, the hatch, the ghost island, the painted kerb), its line, heights and camber.

Not paint: the A39 as a level 7 m arm (held at the corner's level for 30 m, then the ground, 0.36 m down at 60 m), kerbed
both sides with grass verges, its line moved 2 m north from 40 m out (the map's own south footway and hedge lay inside
a 7 m road on the mapped line); kerb radii 40 m (the north kerb flowing on from Hillberry Road) and 8 m (round the grass
triangle); the A39's splitter island with a white bollard (SEEN 2022 3,188.3-3,189.0 s); the approach splitter island
on the course recorded as lifted for racing (SEEN 2022 3,187.1-3,189.0 s, gone in the 2023 onboard 1,208.3-1,210.3 s);
a low dry-stone wall in the grass triangle (SEEN photo 2014, 2022 3,189.0-3,189.9 s); a lamp column and a grit bin
(SEEN 2022 3,189.0 s); the blue mini-roundabout disc (611.1) on a post at 58,893 L (SEEN 2022 3,185.8 s, 2023 1,210.3 s);
the left-hand houses as bungalows (`data/roadside_survey.csv`, SEEN 2022 3,187.1-3,189.3 s). Plan and table:
`docs/junctions/signpost.md`.

To check in the game: the A39 straight ahead from the approach (level, verges, island and white bollard, lamp, grit
bin), no paved block beyond the corners, the blue disc on the left before the junction, the course line and paint as
on 17 Dec.

## 18 Dec, Parliament Square (T-035): junction layout (reason for road paint changes; test section only, not exported)

What was wrong (section build of 0.37.0's code at 37.60-38.70 km; brief `work/junction_briefs/parliament-square.md`):
Bowring Road and Parliament Street were the map's ribbons with rule bellmouths; a rule give-way line ran along the
course's left edge across Bowring Road's mouth at a signalled junction; two signal heads where the films show four or
more poles; no lamp island or blue bollards in the square (the landmark lamp stood 13.7 m right of the course, on the
Swan's side, where the films and the map have it left, in the square).

Paint changes and their reasons:

- **Removed: the rule give-way line along the course's edge at Bowring Road** (`give_way_side_road_half` at 38,142,
  basis `rule`, drawn by markings.py). Parliament Square is signalled (MAP signal nodes 1732876913, 10867731362,
  1747483681; SEEN 2022 car film frames 38,110-38,150, signal heads left and right), so Bowring Road traffic stops at
  its own signal stop line, not at a give-way line along the course. The layout owns the mouth, as at Ballacraine.
- **New side-road paint**: on Bowring Road the pelican crossing's studs at 14.7 m (MAP crossing node 10867731363) and
  its two stop lines, the approach one (17.8 m) doubling as the junction's signal stop line; a centre line from it to
  200 m. Parliament Street (one-way away from the square, MAP) gets no stop, give-way or centre line.
- **Not changed**: the course's own paint (centre dashes, the double yellow lines both sides, the painted kerb at the
  Swan), its line, heights and camber. Noted, not changed: the survey reads no yellow lines on the left from 38,140
  (car2022, med) where the build draws them through the square; the course's own crossing studs at 38,133 and 38,155
  (MAP) and the stop line at 38,140 (survey, high) are not drawn in the section (course paint, for the road lane).

Not paint: Bowring Road and Parliament Street as level arms with kerbs and footways (both within 0.4 m of the course's
level over 60 m); the square's open tarmac as one sheet with the pad; the lamp island (kerbed, paved, 55 m2) with a
blue three-armed lamp standard on the MAP point; nine blue bollards with chains along the exit's left; six signal poles
(MAP points and SEEN poles). Plan: `docs/junctions/parliament-square.md`.

Coordinator's review (same night): the race barrier panels along the square's front (data/raceday_survey.csv,
SEEN 2023 onboard 772.9-778.3 s), which the layout's mouth had cut from 38,145 to 38,186, are kept across it, and blue
padded covers stand round the lamp (SEEN 2023 776-777 s); switch scenery.parliament_square_race_barriers (false = the
open square). Not paint.

To check in the game: the yellow panels along the square's front with the covered lamp island behind them, the blue
bollards and chains on the left of the exit, signal heads on both sides, Bowring Road level with its crossing; the
course line and paint as before.

## 18 Dec, worn and discoloured road paint (T-041; reason for a road paint change; test sections only, not exported)

**Reason.** Chris, 17 Dec, after driving 0.36.0: "Line paintings are too perfect: we need to add some general wear and
discolouration to them." The places, shapes and widths of the paint do not change; only how it looks.

**Film evidence** (full frames, `work/worn_paint_t041/frames/`; table in `docs/road-paint.md` "Wear and
discolouration"): town and village paint is greyed, thinned and broken, yellows bleached pale (Bray Hill 2023 27.8 s;
Glen Vine 2022 382.4 s; Ballaugh Bridge 2022 1587.6 s, the centre line nearly gone; Ramsey 2022 2171.0 s). The Mountain
and the junctions repainted for the races are bright and crisp (2022 2547.2, 2746.0, 2859.4, 3189.0 s; 2023 55.4,
947.5, 1080.0 s). Kirk Michael's yellows are faint in April 2022 (1327.8 s) and fresh in race week 2023 (479.8 s):
much of the paint is repainted before the races. The 0.37.0 paint in the offline render: every line pure white
(255) and the yellows neon, wherever it is.

**What changed** (switch `config/track.yaml` `markings.worn`, on; false = the clean paint of 0.36.0-0.37.0):
- `line_white` and `line_yellow` get a worn base map (`config/materials.yaml` `macro_worn`, `texgen.macro_paint_wear`):
  grime mottle, blotches worn to the asphalt, chips, cracks, and broad pale patches on the yellow. 2048 px over a
  16 m tile in place of 1024 px: +4.2 MB per map, +8.4 MB in all (budget 3 GB, 2,064 MB used before).
- `data/paint_wear.csv`: wear by stretch from the films (11 SEEN rows, 10 ESTIMATED), drawn by `pipeline/markings.py` as
  vertex colour on the paint, patch by patch, deeper where wheel tracks cross a marking. No triangle added.
- Found on the way: the paint is stored at twice its colour (`two_stage_keep`), i.e. 1.0 in the map, and drawn far above
  the exposure's white (offline render: only marks darker than about 0.45 of it read as anything but white). So the
  worn levels are deep (worn blotches 0.25-0.3, a fully worn patch 0.25) and a patch has to be well worn before it
  shows: as in the films, where worn paint reads as grey breaks in a white line.

**In the game:** the paint is on the legacy two-stage shader (`L2BUMPSPECMAPT0XT1`). The base map is drawn today, so the
texture wear is certain to show. The stretch wear is vertex colour: the same shader drew the moor's vertex colour in
0.19.2 (SEEN), never yet checked on the paint (ESTIMATED, likely). Needs `textures.py --only line_` (the lap texture
build does it).

**To check in the game:** Bray Hill, Ballaugh Bridge and Ramsey: grey, broken patches in the white lines, the double
yellows duller and paler in places; the Mountain and Quarterbridge: lines still crisp and white; no line looks dirty
from a distance on the Mountain.

## 18 Dec, lowland verges and hedges round 2 (T-058; reason for a change to the verge surface; test sections only, not exported)

**The road itself is not changed:** no change to the line, heights, camber, paint or the road's surface.

**What changed off the road.** Below the moor line the land-cover map put "scrub" (the moor's ochre rough-grass mosaic)
into the strip beside the road at some places, for example Handley's (18,470 m) and Cronk y Voddy. SEEN in the 2023
onboard and the 2022 car film: green grass verges there. With `scenery.hedges_r2.lowland_verge` on, scrub within 4.9 m
of the road edge below the moor line is drawn, and driven, as the grass verge (rough grass -> grass). `false` restores
the scrub. ESTIMATED: the 4.9 m.

**Also in T-058 (look only):** grouped growth on banks and hedge faces, tall hedges at 3.0 m where the survey note says
tall, overgrown, dense or trees, garden shrubs behind low village walls, and Handley's left opened to grass up to
18,545 m (SEEN, both films). Details: `docs/hedges.md`, "Round 2".

**To check in the game:** a wheel on the verge at Handley's and Cronk y Voddy should feel like the other grass verges,
not like the rough moor.

## 18 Dec, tarmac grain (T-040; reason for a road surface change, look only; offline renders, not exported)

**Reason:** Chris, 17 Dec, after driving 0.36.0: "Tarmac grain needs slightly smoothing; it's a little repetitive on the
eyes, especially with HDR off." SEEN in his stills (drive 17 Dec, `c030_025.jpg`, the Mountain): an even white speckle
over the whole road, the near lane most of all.

**Not changed:** the line, heights, camber, grip (`config/surfaces.yaml`), the paint (its own `paint` grain), the road's
tone and colour, the 512 m wear macro (wheel tracks, patches, joints, edge grime), the RoadAge patches and the Real Road
maps. Map sizes unchanged: +0 MB.

**Cause (measured, texture space, `work/tarmac_t040`):** the 2 m grain tile (`texgen.tarmac_grain`, 2048 px) makes 6 % of
its chips 1.7x brighter, so the stored albedo reached 2.03x its mean at the 99th percentile and 2.41x at the 99.9th: on
the road colour, near white. That is the speckle. And on plain road (the Mountain, most of the country) nothing varies
the surface between the grain's 15 cm (`even_m`) and the wheel tracks, so the same chips come back every 2 m: two
neighbouring 2 m stretches of a lane correlate 0.97 at an 8 mm footprint (3-8 m ahead) and 0.72 at 6 cm (30 m on).

**Change** (switch `texture_budget.items.tarmac_grain_t040` in `config/materials.yaml`, on; `on: false` restores
0.36.0's grain, checked byte for byte on the road maps):
- the chips: brightness spread 0.13 -> 0.11, light chips 1.7x -> 1.35x (same chips in the same places, mean unchanged);
- the grain's normal map strength 1.0 -> 0.8 (fewer glints off chip edges);
- a soft brightness mottle, std 5 %, 0.7-8 m, through the road overlay (`smc_*_Ova`, which runs 512 m before it repeats;
  `pbr.road.grain_mottle`), the same on every road material so it runs on across their joins.
ESTIMATED: every value, chosen against the renders below, not measured on the real road.

**Measurements, before -> after.** Texture (stored albedo, luminance against its mean): std 0.290 -> 0.247 (1 mm),
0.142 -> 0.105 (16 mm); p99 2.03 -> 1.63, p99.9 2.41 -> 1.90; texels over 1.4x 5.9 % -> 4.4 %. Repeat (one lane over
200 m, correlation of each 2 m stretch with the next): 8 mm 0.97 -> 0.87; 3 cm 0.88 -> 0.59; 6 cm 0.72 -> 0.33.
Offline renders (driver's eye, 1.15 m, local contrast of the right lane): near (3-8 m) std 0.110 -> 0.080 (Bray Hill),
0.104 -> 0.076 (47,000 m), p99 1.44 -> 1.26 and 1.43 -> 1.28; at 16,000 m the tree shadows dominate (0.221 -> 0.206).
At 30 m the offline renderer averages the grain away (std 0.012-0.015 before and after), so it cannot show the far
repeat: the texture-space figures stand for it.

**What the offline render cannot show:** HDR, the game's tone mapping, its mip filtering and anisotropy (Blender
supersamples 32 times a pixel, so the far grain is smoother offline than in the game), and the game's specular on the
chips.

**To check in the game, HDR off and then on:** the near road on the Mountain (Mountain Box to the Bungalow) and a
village (Bray Hill): fewer white flecks, the grain still visible as stone chips, the same grey as 0.36.0. At 20-60 m
the road should no longer shimmer in one even pattern; a soft, faint unevenness along the lane is the new mottle. If
it looks too smooth or blotchy, set `on: false` and rebuild the road textures
(`python pipeline/textures.py lap --only tarmac,road_`).

## 18 Dec, the Nook to Governor's: the course moves onto the lane (T-037)

Reason for a change to the **driving line, the road width and the road heights** over about 59,524-59,928 m (section
build only, not exported). **New real-world data:** the 2023 onboard (1,228.4-1,241.6 s) and the 2022 road-car film
(3,224.8-3,228.5 s) frames in the research brief (work/junction_briefs/nook-governors.md, private), and the OSM lane
(way 160422203, "Old Bemahague Road"; OpenStreetMap contributors, ODbL). SEEN: the rider turns right off the wide road at
the Nook onto a narrower lane with edge lines both sides and no centre line; the A18 runs on beside it on the left,
beyond a kerbed grass strip, and rejoins at the roundabout. The 2022 car stays on the A18 with the lane's kerbed nose on
its right. Every build up to 0.37 drew the course on the A18. **Decision:** Chris, on a card, 18 Dec ("move onto the
lane"). His car laps of 13 and 16 Dec drove the A18 here, so their heights and camber are not the lane's.

What changed (switch `scenery.nook_lane` in config/course.yaml, on; `false` restores the 0.37 line, heights and
widths exactly, since the map line itself is not edited):
- **Line** (`road.reroutes`, `pipeline/build_track.py splice_reroutes`): the lane's 15 OSM nodes from the Nook node
  (map 59,563.78) to the ring node (59,853.83), fitted on their own and blended into the lap's line over 40 m before
  and the last 25 m before the ring. Outside 59,524-59,928 the built line is the 0.37 line to the bit. Largest offset
  from the old line: 25.3 m west, at 59,638. Tightest radius at the hairpin 7.9 m against 0.37's 8.0 m; the
  hairpin moves up to 1.7 m. ESTIMATED: the joins.
- **Stations** (`keep_stations`): measured along the old line, so the lap stays 60,790.103 m and every station-keyed
  file lands where it did beyond the span; inside it the rows are about 2.4 % further apart (the lane's true path is
  7.07 m longer). No data file was re-stationed.
- **Width**: 6.0 m on the lane (ESTIMATED from the 2023 frames against the edge lines, 5.5-6.5 m), eased over 25 m;
  edge lines both sides, no centre line (the paint rules for a narrow road).
- **Heights**: the logged heights (data/road_profile.csv) at 59,566-59,829 are the A18's and are left out; the lane
  is bridged straight between the measured heights at its ends (the height model there is a surface model, and its
  faded version put the lane 2 m above the A18, which the 2023 banks contradict). Result: the lane 0 to 1.5 m below
  the A18 (lowest at 59,748). ESTIMATED; a recorded pass is wanted (docs/real-world-data-plan.md).
- **Camber**: the 19 measured crossfall rows inside the span (A18) are left out; the lane takes the crossfall rule.
- **The A18** is drawn as the main road beside it (data/junction_layouts.yaml "The Nook and Bemahague Road"): 7.3 m,
  centre dashes, kerbs, footway on the east side, eight lamp columns, heights from the height model plus the A18's own
  logged heights (within 0.1-0.4 m of them). It never touches the ground under the course.
- **Race-day closure**: the 2023 rows of the Nook's closure move on 27 m (config/dressing.yaml race_day.mouth_fixes,
  same switch) to the A18's mouth, 59,530-59,577 L. ESTIMATED: the 27 m (from where the split falls in the frames).

To check in the game: the turn at the Nook onto a narrower lane with the A18 running on to the left; the lane's
gradient (no measured heights); the hairpin entry, which should feel as 0.37's.

## 18 Dec, the Nook: a gentler turn onto the lane, and the hairpin put back (0.39.1; reason for a change to the driving line)

Found by the review of 0.39.0 (`docs/reviews/review-v0.39.0.md`, finding 1) and measured by the coordinator on the lap's
built line. Not seen in the game: 0.39.0 was never exported.

- **What was wrong.** 0.39.0 left the A18 at the map's Nook node and followed the lane's first two mapped nodes. A map joins
  a side road to the centre line of the main road, so the course turned 45 degrees within 20 m: tightest 5 m radius 18.7 m
  at 59,557 m, where the A18 has 122 m. The AI braked from about 200 to 90 km/h (0.38.0: 174 through there).
- **New data (the reason).** SEEN, 2023 onboard 1,227.6-1,231 s: the rider peels right across the mouth without a hard
  brake. By the film's timing (anchors at 59,487 m and 59,847 m; the one at the Nook is +-10 m and looks 25-30 m early) the
  bike passes at about 125 km/h: ESTIMATED. A 45 degree turn at that speed needs a centre line of roughly 45-60 m radius
  on a road this wide.
- **What changed** (`config/course.yaml` `road.reroutes`): the course leaves the map line 17 m earlier, at its row
  59,546.66, and meets the lane at its third node. Tightest radius 46 m at 59,549 m. The road's inside edge runs up to
  3.7 m beyond the lane as mapped over about 70 m: that is the mouth's flare, and its real shape is ESTIMATED (no
  measurement, no aerial source we may use). A recorded pass on the lane, or the large-scale map (T-027), settles it.
  The A18 arm now starts at the same row, so the two roads part as a fork (`data/junction_layouts.yaml`).
- **The hairpin.** The corner ease re-solves Governor's hairpin from whatever arrives, and 0.39.0's came out up to 1.5 m
  right of the line Chris drove, with the pillar island narrowing the road to 5.25 m (0.38.0: 5.68 m). `rejoin_before_m`
  32 (was 25) gives the nearest to 0.38.0: within 0.45 m sideways from 59,845 m on, the road 5.81 m at the island. The
  result jumps about with that number (22 to 50 m tried), so a test now holds it (`tests/test_t037_nook_lane.py`).
- **Also:** the A18 arm ended 14 m beyond the course and left a patch of tarmac inside the hairpin beside the pillar
  island (8.5 m2 in 0.39.0); it now ends at the course (`run_m: 288`).
- **Unchanged:** every row of the lap outside 59,490-59,940 m; the lane's width (6.0 m), heights and camber, all
  ESTIMATED as before. Rows keyed by station inside the span slide up to 2 m along the road.
- **To check in the game:** the turn onto the lane should be a fast bend, not a flick; the hairpin as it felt in 0.36.0.

## 18 Dec, evening: the Nook lane and Governor's Bridge cannot be recorded by car

Chris, 18 Dec 2026: "I can't drive the Nook or Governor's Bridge. It's closed to the public." So the request for a recorded
pass on the lane (the sections above, CHANGES 0.39.0 and 0.39.1, `config/course.yaml` comments) cannot be met. The lane's
width (6.0 m), heights (joined between the measured ends), camber (rule) and the mouth's flare at the Nook stay ESTIMATED
from the 2023 onboard, the 2022 car film and the height model. The measured heights and camber of his laps there are the
A18's, as already recorded. Next source: the large-scale map with aerial photos (T-027). `docs/real-world-data-plan.md` B5.

## 18 Dec, evening: Chris's drive of 0.39.1 (full lap, the gaming PC)

0.39.1 was exported and installed at 20:36; Chris drove a full lap from 20:56. Capture: `out/capture/drive_20261218_2056_20261218_2056`
(1,118 stills, PresentMon), lap trace `out/rf2_state_20261218_2056.csv`. All of this is SEEN by him in the game unless marked.
No background build ran during the lap (the element session was stopped first).

**Frame rate (MEASURED, test PC, Track Detail as he runs it; `fps_report.md` in the capture, 500 m bins).** Lap 238 fps average,
1 % low 144 (0.36.0 on 17 Dec: 225 and 140). 13.5-14.0 km: 112 (was 93). 13.0-13.5 km: 112 (was 106). 57.5-58.0 km: 140 (was
108). **2.0-2.5 km: 99 (was 95): still short of the 110 floor, the only half-kilometre under it.** Next lowest: 34.5-35.0 and
35.5-36.0 km at 111. The rig figures stay ESTIMATED (test PC / 1.67-1.83).

**Good (his words):** "Road texture is good" (T-040, validated). "Aged road paints are good" (T-041, validated). "Sea colour and
horizon looks brilliant on drive into Kirk Michael" (T-052, T-064).

**His 33 points, in his order, and where each went:**

| # | Chris | Task |
| --- | --- | --- |
| 1 | Wall sticking out at Jubilee Oak | T-087 |
| 2 | Shrubs popping in too much around course | T-076 |
| 3 | 40 mph signs are different heights at Union Mills | T-075 |
| 4 | Distant scenery after Ballagarey builds too late, then pops in | T-078 |
| 5 | Crosby pub needs building properly | T-086 |
| 6 | Shade on trees still flickering | T-038 (needs his test with shadows at Low) |
| 7 | Road texture is good | T-040 validated |
| 8 | Aged road paints are good | T-041 validated |
| 9 | Random brown roadside gates need reviewing | T-083 |
| 10 | Windy road sign before Greeba doesn't accurately match the Highway Code variant | T-075 |
| 11 | Barriers are sunk into ground at Ballacraine junction | T-082 |
| 12 | Still no branding at Black Dub building in Glen Helen | T-045 (with T-086) |
| 13 | Random stone wall columns at side road entrances throughout course not connected to a wall | T-083 |
| 14 | Some isolated speed limit signs (typically they'd exist on both sides of the road) | T-075 |
| 15 | Unlevel 50 mph signs at start of Cronk-y-Voddy | T-075 |
| 16 | Trees look like interlocking slats now | T-074 |
| 17 | Sea colour and horizon looks brilliant on drive into Kirk Michael | kept; T-064 |
| 18 | Hedges generally look too blocky and underdeveloped, especially vs road | T-063, now priority 1 |
| 19 | Hedge collisions are too strong | T-079 |
| 20 | Famous house missing on way to Ramsey | T-086 (which house: asked) |
| 21 | Ramsey school is underdeveloped | T-086 |
| 22 | Bump on exit of Parliament Square needs removing | T-080 |
| 23 | Petrol station after Parliament Square needs improving | T-086 |
| 24 | Inside of Gooseneck landscape is see-through / textures are late to draw | T-077 |
| 25 | Review road signage over Mountain: one way signs etc seemingly placed at random | T-075 |
| 26 | Right hand edge of the Mountain road has more regularly spaced white posts with black and red tops; review their placement | T-084 |
| 27 | Two layers of wired fencing in some places along the Mountain, and some gaps too | T-084 |
| 28 | Remove shrubs over the Mountain: they're popping in too much and not adding much value | T-076; `docs/decisions.md` |
| 29 | Review gate on inside of left hand bend at Black Hut | T-083 |
| 30 | Buildings look like they're floating on water in distant view from Kate's Cottage | T-078 |
| 31 | Review stone walls in front of Creg-ny-Baa, the back road junction and the other building on the left just before the Creg | T-085 |
| 32 | Review junction at the top of Johnny Watterson's with the TT course, just before Signpost Corner | T-081 |
| 33 | Review give-way triangle and line markings at Signpost roundabout; lots of overlap, give-way line is too late | T-081 |

**Not remarked on, so not validated:** the Nook as a bend onto the lane and the hairpin (T-037), the blue strips from the
Mountain (T-059), the scenery's colours with vertex colour on (T-053), the junction layouts as junctions (T-009, T-033 to T-036),
the cypresses (T-060). To ask him.

**Read by the coordinator (ESTIMATED until looked at in the stills):** points 2, 4, 24, 28 and 30 are all things appearing late
or missing at a distance, and 16 and 18 are the cut-out foliage read up close: the two themes are draw distance and foliage
form. The road itself drew one fault (22), not found on 17 Dec in 0.36.0, and the road was proved unchanged outside the Nook:
so look first at what 0.38.0 added at Parliament Square (pad, kerbs, collision), not at the heights.

## 18 Dec, late: the bump leaving Parliament Square was a footway corner on the road (T-080)

Chris's point 22 ("Bump on exit of parliament square need removing"). MEASURED in the 0.39.1 lap's meshes
(`tools/pad_on_road.py`): the junction layout's footway (`SideRoads_153_pavement`, added in 0.38.0) had a corner standing up
to 8.0 cm above the road at 38,180-38,181 m, 1.94-3.13 m left of the centre line, 1.71 m inside the left edge. 0.36.0 does
not have it, and the road's own heights, width and camber there are identical in both builds: the road was not at fault and
is not changed. Cause: a kerb line that ends beside the course and turns towards it; its 2 m footway ran on into the
carriageway. The same at Braddan Bridge 2,645 R (9.4 cm, 0.59 m inside), the Nook 59,566 L (10 cm) and 59,823 L (6.4 cm).
Fix: every layout's kerbs, footways and verges stop 0.05 m short of the course (`scenery.junction_layouts.kerbs_clear_of_course`;
`false` = as 0.39.1). On the lap's own course arrays: 7 footway points inside the course before (deepest 1.72 m), none after.
Not yet in a lap build. Older, smaller and left for T-010: side-road tarmac 2-4 cm proud of the course at 806-894 R,
1,692 L, 33,029 L and 55,428 L (in 0.36.0 too).

## 18 Dec, night: Signpost Corner's give-way line and markings (T-081; reason for the road-paint change)

Chris's point 33 ("lots of overlap at the moment, give way line is too late"). **Reason for the change: the 2022 car
film, looked at again beside his still `c041_005`**, and a plan of the 0.39.1 lap's paint.

What 0.39.1 drew (MEASURED in the lap's `Markings_236` meshes; lap stations): a double white line down the middle from
58,863 to 58,901, a give-way triangle at 58,895-58,899, the disc at 58,899.2 (3.0 m), and a double broken give-way line
at 58,901.5-58,902, which is 2.5 m BEYOND the disc's centre and over its far half. So the triangle ran into the disc and
the line lay on it. Cause: the course's give-way row came from the 2023 race film (low confidence, logged where the bike
was when the line was seen), and the "pairs of parallel lines" that film logged on the approach were drawn as a double
white line.

What the films show (SEEN 2022 car film 3,187.1 s and 3,189.0 s, frames at 58,870 and 58,890; 2023 onboard 1,210.3 s):
one row of thick white blocks across the approach lane, from the left kerb to the splitter island, with a clear gap of
about one disc width before the disc; no triangle on the approach in either frame; the "parallel lines" are the two
borders of the splitter hatch that opens from the centre line to the island (the island is lifted for racing, the hatch
stays); beyond the roundabout a square-ended hatched strip starts at once (frames at 58,905 and 58,920).

Drawn now (five rows tagged `[Signpost 0.40]` in `data/road_paint_survey.csv` and `data/paint_survey_additions.csv`,
switch `markings.signpost_040`, `false` = the paint of 0.39.1):

| Item | Lap station | Basis |
| --- | --- | --- |
| Splitter hatch, opening from the centre line, square end | 58,863-58,895 | SEEN both films; ends +-3 m, width 1.3 m and bars ESTIMATED |
| Give-way line, one row of blocks 0.7 x 0.35 m, no triangle | 58,895 (2.7 m before the disc's edge) | SEEN 2022 3,189.0 s; station from the frame's perspective, +-1.5 m; block sizes ESTIMATED |
| No centre line across the roundabout | 58,895-58,905 | SEEN 2022 3,189.0-3,189.9 s |
| Give-way line of the oncoming entry (Bemahague Road) | 58,904 | ESTIMATED by rule: out of frame in both films |
| Splitter after the roundabout, square end at it, closing to the centre line | 58,905-58,971 | SEEN 2022 3,189.6 s, 3,190.8 s; 2023 58,916-58,971; far end and width ESTIMATED |

The disc is not moved (it is the junction layout's, at the map node). Not drawn: the three arrows round the disc.
New in `pipeline/markings.py`: survey values `mini_give_way_line`, `splitter`, `splitter_rev`. Checked on a section
build (58.30-59.35 km) in plan; **in a section build the survey's paint sits 5.8 m early here** against the layout's
disc and arm (the survey is in lap stations, a section runs in map stations: lap 58,899.1 = map 58,904.9 in
`build/lap/centreline.csv`), so the proof is the plan of the next lap build. Not yet in a lap build.

## 19 Dec, night: Johnny Watterson's Lane at Cronk-ny-Mona (T-081; reason for the road-paint change)

Chris's point 32 ("Review junction at the top of Johnny Watterson's with the TT course, just before Signpost Corner"; he
stopped at lap 58,428, stills `c040_012`-`c040_019`). **Reason for the change: the 2022 car film** (open roads, slow;
frames every 15-20 m at lap 58,300-58,470, 3,151.5-3,162.1 s, in `work/cronk_ny_mona_t081/car22`, private) **and the map
plan** (OSM: the lane's node on our line at map 58,370 = lap 58,364; its footways, the refuge crossing 11104970429 and the
give-way node), against a section build of the current code and the 0.39.1 lap's tables.

**The 2023 onboard runs about 50 m late here.** Its frame at "58,440" is the 2022 film's 58,390 (the conifer clump, the
second hatched island), "58,470" is 58,420 (the left gate pier with the ball finial, the hedge and bungalows on the
right), "58,400" is about 58,300. The build's own survey alignment says the same: "video_2023 junction 58442 R +71 m".
So every 2023 row from about 58,250 to 58,520 describes the place 50 m before it: its "right-hand junction mouth"
(58,407-58,447 R), the give-way line on the course's right edge at 58,442, the second island at 58,427-58,457, the
"small hatched diamond" at 58,482-58,517 (the island's tail) and the stone shelter at 58,474 R.

What 0.39.1 drew (lap stations): the lane as the map's ribbon with a 21 m rule bellmouth, no kerbs, no give-way line of its
own, rule wall returns at both corners; a hedge bank across the mouth (2023 row 58,337-58,428 R); a give-way line on the
right edge and a gap in the edge line at 58,407-58,447 where there is no road; the first hatched island running on to
58,348 over what is the right-turn lane; the second island 30 m late; a two-storey pebble-dash house 3.5 m from the edge
at 58,429 R and another at 58,445 R where the film shows bungalows behind a clipped hedge; and a stone bus shelter alone in
front of the hedge at 58,470 R (the road-car pass's row, given the 2023 station): the "lone pier" of his still.

Drawn now:

| Item | Where | Basis | Switch (`false` = 0.39.1) |
| --- | --- | --- | --- |
| The lane as a layout: widened mouth (10 m to 20 m out), 9 m corners, kerbs and footways, give-way line, refuge island with a lit keep-left bollard, lamp column, no rule wall returns | map 58,360-58,384 (lap 58,354-58,378) | MAP footways, crossing:island, give-way node; SEEN 2022 3,153.2-3,155.4 s; sizes ESTIMATED | `scenery.cronk_ny_mona_layout` |
| Course paint: chevron island ends at 58,270; right-turn lane (lane line) to the mouth with an ahead and a turn-right arrow at 58,320; centre dashes across the mouth; second island 58,395-58,440; warning dashes to 58,500; right edge line and painted kerb from the south corner (58,380) | lap 58,251-58,500 | SEEN 2022 3,148.7-3,164.0 s (rows tagged `[car2022 paint] [Cronk-ny-Mona 0.40]`, also in `paint_survey_additions.csv`); the turn arrow's head and the ends +-5 m ESTIMATED | `markings.cronk_ny_mona_040` |
| The ten 2023 rows they replace (tagged `[before Cronk-ny-Mona 0.40]`): drawn only with the switch off | lap 58,251-58,517 | the 50 m lag above | `markings.cronk_ny_mona_040` |
| Right side: grass round the mouth; a low stone wall behind the verge under the conifers; a clipped hedge behind the footway | lap 58,330-58,380, 58,380-58,396, 58,396-58,470 | SEEN 2022 3,153.2-3,158.9 s; ends +-5 m ESTIMATED | `scenery.cronk_ny_mona_layout` (survey_edge_fixes) |
| The 2023 row's late mouth at 58,442 R not cut (no gap, no piers) | lap 58,442 R | as above | same (survey_opening_drops) |
| The misplaced stone shelter at 58,460-58,480 R not drawn (the real one is the map's building on the lane's corner) | lap 58,470 R | SEEN 2022 3,154.5-3,155.4 s | same (log_skip_rows) |
| Houses on the right past the lane as white bungalows with grey roofs | lap 58,370-58,470 R | SEEN 2022 3,157.6-3,158.9 s, 2023 at its "58,470" | same (a forms_v031 range and two types) |

The road's line, heights, camber and width are not touched. The left side (the lay-by, the drives and the gate pier at
about 58,415 L, the houses the 2023 rows placed late) is not changed: open. Not yet in a lap build; checked on a section
build (57.70-59.10 km, map stations): `docs/junctions/cronk-ny-mona.md`.

## 19 Dec, night: build 0.40.0 (three laps, checks; not exported, not seen in the game)

Everything here is MEASURED by a tool on the built lap or SEEN in an offline render; nothing was seen in the game.
Detail: `docs/changes/CHANGES_v0.40.0.md`. Logs: `out/logs/build_v0.40.0/` (top level = first trial, `trial2/`,
`final/`; `ref_*.log` = the same tools on 0.39.1's backup).

- **Three laps.** A trial at 23:43-00:40 (commit 7342a3e), a second at 01:11-02:06 (0162b00, with the piers, the
  buildings and the Mountain's edge), the build itself at 02:11-03:05 (51176c5, with Creg-ny-Baa). Each about 55 min.
- **Faults the trials found, fixed before the build.** (1) `rf2_files.py` stopped on every lap after the far-views
  merge: a local named `reach` hid the function of that name; renamed, with a test that no local of `main` carries a
  module function's name. (2) Hedges round 3 took the collision solids from 217,153 to 276,670 triangles: hedge leaves
  now get an outline 0.3 m inside the leaves, simplified to 0.4 m (`collision.hedge_leaf_inset_m`, `hedge_leaf_tol_m`;
  0 restores 0.39.1's rule); 220,999 in the build. (3) The Nook's east fence crossed the mouth of the side lane at
  59,549-59,552 m (`walls_on_pad.py`): its start moved from 5 m to 16 m along its line.
- **The road was not changed.** AI lap 18:46.8 in 0.39.1 and here. Road paint changed only at Signpost Corner and
  Cronk-ny-Mona, with their reasons in the two sections above this one.
- **Parliament Square's lip (T-080) is gone:** `pad_on_road.py` 9 objects to 5; the five left are in 0.39.1 too
  (806-894 R 3.9 cm, 1,692 L 2 cm, 2,644 R 10 cm of pavement 0.34 m inside the edge, 33,029 L 4.1 cm). The lips at the
  Creg's Back Road (55,428) and the Nook (59,566, 59,823) went with the new layouts.
- **Stray piers (T-083):** 336 of 639 gate piers stood without a wall in 0.39.1's rules; 2 of 286 here.
- **With the piers gone the film check shows walls drawn too far back.** About 20 cells lost their "agree" because a
  pier 0.6 m from the kerb had been counted as the film's wall; the wall itself is 5.6-9.9 m back. T-090.
- **The Mountain (T-084):** 184 marker posts on the right at a median 40 m; doubled wire fence on the right 4,526 m to
  114 m. The edge-coverage figure for the right side moved 4.5 points from "film" to "open on film" for that reason
  (the mapped fence is kept, the film's duplicate is not drawn); the fence still runs 13,340 m with 136 m of open gaps.
- **Budgets:** worst view 1,033,079 triangles and 728 objects at 2,250 m (0.39.1: 1,010,862 and 715 at 2,000 m);
  textures 2,090 MB. The 2.0-2.5 km stretch, the only one short of the frame-rate mark in 0.39.1, carries about 2 %
  more triangles. ESTIMATED effect on frame rate: small; to measure on the next drive.
- **Seen in the renders and not right:** the filling station after Parliament Square stands on grass (as in 0.39.1)
  and its SPAR fascia hangs clear of the shop. To fix in 0.40.1.
- **Film anchors.** The 2023 onboard runs about 50 m late at 58,250-58,520 m (T-089); at Creg-ny-Baa the 2022 car
  film's frames sit 10-20 m beyond their labels and the 2023 onboard about 40 m later still. Survey rows there are
  late by those amounts; the layouts follow the 2022 car film.

## 19 Dec, 04:35: build 0.40.1 (patch; not exported, not seen in the game)

Built 03:32-04:28 at `f3515f4`; backup `out/backup/build_lap_v0.40.1`; `docs/changes/CHANGES_v0.40.1.md`.

- **Why.** The lap render of 0.40.0 at 38,205 m showed the filling station after Parliament Square on grass with its SPAR
  fascia hanging in the air (as the canopy stood in 0.39.1), and the review of 0.40.0 found the Crosby's red tree green.
- **The filling station's cause, found in a section build:** the old garage's footprint is 29.8 x 25.9 m with its longer
  side at right angles to the road, and the canopy took the longer side as its length. So it stood end-on, and the shop
  fascia "at the back" faced along the road. `along_road` on the landmark now turns the long side to the road.
- **MEASURED:** every check on the lap is identical to 0.40.0 line for line (edges and footways on tarmac, feet on pads,
  sign levels, pop-in, piers and gates, Mountain posts and fences, alpha cover); film check 0 cells fixed, 0 lost; worst
  view and textures unchanged; AI lap 18:46.8. 675 tests.
- **SEEN (offline renders of the lap):** the forecourt paved, the red band to the road, SPAR over dark glazing, the pole
  sign at the approach corner; the red-leaved tree in the Crosby's garden.
- **The road, its paint and the collision settings are unchanged.**
- **Found the same night, not in this build:** the Braddan Bridge wall "sticking out" is the bridge's left parapet standing
  in a mouth the side-road rule opened for a road that passes under the bridge (T-093, merged for the next build); the
  straight-edged panels in tree crowns at 2.2-2.3 km are the shadows of neighbouring trees' shade sheets (T-092, cause
  found, no fix merged: to test in the game with Shadows on Low).

## 19 Dec, 05:50: build 0.40.2 (patch; not exported, not seen in the game; 0.40.3 replaces it)

Built 04:34-05:32 at `08593a5`; backup `out/backup/build_lap_v0.40.2`; `docs/changes/CHANGES_v0.40.2.md`.

- **What it holds:** 0.40.1 plus Braddan Bridge without the two mouths of the TT Access Road, which passes under the
  bridge (T-093), and hedges round 4's first part (T-091: leaves kept off the edge line, the banks' seam made ragged).
- **MEASURED on the lap:** no wall on tarmac between 2,300 and 3,000 m (0.40.1: 98 vertices at 2,654-2,657); edges on
  tarmac 126 -> 116 objects; hedge objects on tarmac 23 -> 15; worst view 1,033,079 -> 1,031,127 triangles; film check
  97.22 % both, 0 fixed, 0 lost; hedge height misses 16 -> 13 (Kerrowmoar's hedge now reads 2.7 m, the foot rule);
  collision solids 220,569 triangles; AI lap 18:46.8; textures unchanged. Feet on pads, sign levels, piers, marker
  posts identical to 0.40.1.
- **MEASURED, and wrong:** `tools/alpha_cost.py` (leaf cover in view) rose at 2,000 m from 10.25 to 11.30 and at 2,250 m
  from 9.96 to 12.12: with the access road's ribbon gone, the woods were planted over its 840 m line (Trees and
  TreesNear +14,400 triangles in view at 2,000 m). That stretch was the only one under the frame-rate floor on the
  0.39.1 drive (99 against 110). The section builds of T-093 showed fewer triangles and did not run the leaf check.
  **Fix (for 0.40.3):** `scenery.dropped_road_keep_clear`: a dropped road marked `keep_clear` keeps its line clear of
  planting, as while the ribbon was drawn. On a section build 1.6-3.0 km: 10.13 / 9.93 with it, 11.27 / 11.94 without.
  The road is real and only lower than the course, so no tree stands on it. **Lesson: run `alpha_cost.py` on any
  section change at 2.0-2.5 km.**
- **SEEN (offline lap renders, `work/review_v0.40.0/p2/`):** Braddan Bridge clean on both sides; hedges at 9,594, 33,300
  and 34,106 clear of the edge line but still hard faceted masses with dark triangular patches (T-091 part 1); the
  growth over the bank seam looks natural at 14,900 and like dark flat clumps on the Nook lane's bank at 59,610.
  ESTIMATED until driven; switch `scenery.hedges_r4.bank_seam`.
- **The road, its paint and the collision settings are unchanged.**

## 19 Dec, 07:00: build 0.40.3 (patch; not exported, not seen in the game; 0.40.4 replaces it)

Built 05:49-06:48 at `ce7275a`; backup `out/backup/build_lap_v0.40.3`; `docs/changes/CHANGES_v0.40.3.md`.

- **What it holds:** 0.40.2 plus the kept-clear line of Braddan's access road, T-094 (Ramsey school, the Black Dub, the
  Crosby's corner, the pier check, the open roof behind the Swan), T-097 (Braddan Bridge's railing), T-095 (the single
  speed signs), T-098 (hedges cut at junction tarmac).
- **MEASURED on the lap:** leaf cost at 2,000 / 2,250 m 10.25 / 9.95 (0.40.2: 11.30 / 12.12; 0.40.1: 10.25 / 9.96), so
  the fix holds; worst view 1,018,963 triangles (0.40.2: 1,031,127; 0.40.0: 1,033,079); speed signs 24 pairs level, 0
  single faults, 6 single that the films show single; edges on tarmac 116 -> 113 (the Crosby's palisade and Governor's
  pad clear); `hedges_r4_mouth_cut_lines` 1, 12.8 m: the rule cut nothing but Governor's; collision solids 220,528
  triangles, 0 without outline; AI lap 18:46.8; textures unchanged.
- **MEASURED, and wrong:** `piers_gates.final_check` pruned 22 piers, not about 2: `tools/lone_piers.py` counts 264
  piers (286) and its "film piers" fell from 21 to 0. The check keeps a pier only for a masonry face within reach; a
  gatepost a film names at a hedge has none. The two it was written for: 38,859 L is gone; 19,995 L still stands alone
  (something holds it at build time that the check on the finished lap does not see). **Fix for 0.40.4:**
  `final_check_spares_film` spares a pier held as a film's or with a survey opening row within 15 m naming piers (the
  check's own test), and `piers_final_check.csv` in the build records what held each pier. The section builds could
  not show either fault. **Lesson: compare the pier total, not only the lone count.**
- **Film check:** 97.22 -> 97.20 %, two cells lost at 37,650-37,660 R, where the 2023 row has a white rendered wall
  with railings and Ramsey school's new corner has a low stone wall and a hedge (the row read as about 40 m late by the
  T-094 session: to settle against the 2022 car film, T-069).
- **SEEN (offline lap renders, `work/review_v0.40.0/p3/`):** each change above at its place; nothing looked wrong.
- **HDR stills test (T-088), 06:45, on Chris's word:** `windows/hdr_capture_test.py` got no frame in 25 s from either
  grab: the screens were asleep (HDR on for 3 of 3 screens, SDR white 240 nits). No result; to repeat with the screens
  awake.
- **The road, its paint and the collision settings are unchanged.**

## 19 Dec, 08:20: build 0.40.4 (patch; not exported, not seen in the game)

Lap built 07:01-08:00 from `57af91c`; backed up `out/backup/build_lap_v0.40.4`; `docs/changes/CHANGES_v0.40.4.md`.
No change to the road, its paint, surface or line. Read with `tools/build_compare.py` against 0.40.3 for the first time.

- **MEASURED, better:** piers 264 -> 283 with the 21 film piers back and 38,859 L gone; worst view 1,016,347 triangles /
  726 objects; leaf cost at the five places unchanged (10.25 / 9.95 / 14.50 / 12.97 / 17.52); film check 97.20 -> 97.25 %,
  6 cells fixed, 0 lost; hedge objects on tarmac 15 -> 11; collision 219,842 triangles, 0 objects without an outline.
- **MEASURED, not as the sections said:** three of T-090's walls are still 6-7 m back on the lap (13,760 R, 17,750 L,
  24,610 L). A section build is not proof for a wall cell.
- **FOUND:** the lone pier at 19,995 L is not in `piers_final_check.csv`: it is not made by the piers-and-gates rule
  (`Walls_079_bld_stone`), so the rule's checks never see it. Its maker is still to find (T-094).
- **SEEN offline:** St Ninian's brick is mauve, the films' is brown (T-044); Kate's outcrop is a flat grey slab (T-013);
  a green strip at the foot of Parliament Square's corner building where the films have pavement.
- **Chris, 08:05, on pavements** ("flat green patches between the kerbs and hedges in lots of places"): the films were
  never asked about the ground in front of the wall or hedge. `scenery.pavements()` uses the map alone (mapped sidewalks,
  buildings within 20 m), 18.3 km of side, always 2.0 m wide; the rest is grass. T-011 raised to priority 1 and started.
- **Chris, 07:40, on Milntown:** the entrance is the estate's own access at 37,179 R (his pin and two 2010 Street View
  screenshots, private), not Glen Auldyn Road at 36,890 where T-047 had put a board. T-047 reopened and started.
- **Chris, 07:30, the 2018 official game's lap video:** what it teaches, as technique only: `docs/game-video-2018-technique.md`.
- **HDR stills test** (T-088): ran 06:45 with the screens asleep, no frame; to repeat with the screens awake.

## 19 Dec, 08:30: yellow lines audited (T-101; the reason for the paint changes that follow)

Chris, about 08:15: "Also review our placement of yellow lines". A research session read the 2022 car film, the 2023
onboard and Harrison 2025 over the built-up 19.0 km of each side and measured the 0.40.4 meshes: `docs/yellow-lines.md`,
`data/yellow_line_audit.csv` (the audit took 12 minutes of machine time: its "none seen" verdicts in the villages rest
on sampled frames, not on every metre; 41.75 km of open road per side was not reached and is listed).

- **Where they run is nearly right** (MEASURED against the films): 18.8-18.9 km of each side agree; remove 48 m and move
  the ends of 153 m on the left; 142 m on the right still unclear. No yellow lines SEEN at Union Mills, Glen Vine, Crosby,
  Ballacraine, Ballaugh, Milntown or from Cronk-ny-Mona to Glencrutchery Road (cars park at the kerb in Ballaugh).
- **How they are drawn is wrong** (the reasons for changing the paint):
  1. White dashes drawn on the road inside the yellows are really the kerb's black-and-white paint: 26 runs, 1,524 m left
     and 782 m right (Kirk Michael 22,998-24,001 L and 23,053-23,218 R; Ramsey 37,834-38,122 L and 38,258-38,348 R; Sulby).
     The model shows a white, yellow, yellow stack about 0.5 m wide. The same mistake was fixed on Bray Hill on 14 Dec.
  2. The lines stop dead at 35 public side-road mouths; in both films they carry round the kerb into the side road.
  3. They sit too far out: the near line 0.23 m from the road edge, the pair reaching 0.46 m (MEASURED in the mesh); the
     films show the near line about 0.10-0.15 m from the kerb (ESTIMATED from frames).
  4. Union Mills, 4,176-4,224 L: a 48 m single yellow at the kerb where the 2023 film shows a yellow bus-stop bay.
  5. Colour: saturated lemon offline against pale cream (2022) or mustard (2023): ESTIMATED, to judge in the game first.
- **The films disagree** (2022 before the repaint, 2023 after): Bray Hill right 447-963 m (none in 2022, double in 2023,
  the 2023 version is drawn); Kirk Michael right 23,295-23,864 (the same); Ramsey 38,231-38,384 L (45 m apart). A photo of
  each from Chris would settle them: the six places are listed in `docs/yellow-lines.md`.

## 19 Dec, 09:20: three cards answered; junction-pads merged; a clean-up alarm checked

- **Governor's, paint on the course's own tarmac (the reason for the paint change that follows; T-071).** Chris, card,
  about 09:15: "Draw both". SEEN 2023 onboard 1,240.5-1,241.5 s (frames private, `work/junction_pads/f23_gov_a.jpg`): the
  A18's give-way dashes where it meets the ring (map 59,855), and a wide white hatched nose with a left-turn arrow between
  the course's lane and the A18. Neither is drawn in 0.40.5. To be added behind a switch (false = the paint as driven in
  0.39.1); the road's line, heights and surface are not touched. ESTIMATED until a full-resolution grab: the dash pattern,
  the nose's outline and the arrow's place.
- **Race furniture at four mouths (T-056).** Chris, card: "Race week, done properly". Ballacraine (A1 and A3), Ballaugh
  Bridge (the Raven's corner), Sulby and the Bungalow (49,640-49,670 R) stay closed as in race week; the rows of yellow
  crowd barriers and blue bales are to be replaced by what the race film shows at each place. Row in `docs/decisions.md`.
- **Clean-up (T-024).** Chris, card: remove the four old `agent-*` worktrees. Each branch was merged; the one changed file
  in each was temporary test sections in `config/course.yaml`, discarded. Three removed with the tool. **The tool raised
  "A PRIVATE FOLDER LOST FILES" (work 54,666 to 54,373) on `agent-a77b...` and stopped on `agent-a935...`.** CHECKED at
  09:20: three sessions were writing and deleting scratch frames in `work/` at the time (the total moved by 16 files in
  20 s with no tool running); the only folders in `work/` changed in the 25 minutes before were those sessions' own
  (`pavements_t011/part2`, `yellow_lines_t101/recheck`, `tarmac_triage_t096`) and the lap's renders; `work/refpack` 394,
  `work/car_runs` 22, `data/raw` 243, `data/drives` 8, `private` 197 as before. So the count is not a safe check while
  sessions are at work: remove worktrees when no session is writing to `work/`. `agent-a935...` is left for then.
- **junction-pads merged** (09:06, 780 tests): Milntown's flush tarmac apron under `milntown_gate`, and Glencrutchery Road
  from Governor's ring to the mini roundabout (T-071, second part; `course_contact: false` keeps the course's paint as
  0.40.4). Section evidence only; the lap is 0.40.6.

## 19 Dec, 09:30: build 0.40.5 (patch; not exported); race-week dressing decided

- **Chris, about 09:22** (`docs/decisions.md`, `CLAUDE.md` Priority 5, T-105): "let's add race-week dressing everywhere
  films confirm it exists. The only thing I don't want at the moment are crowds, campsites and cars etc. but we should add
  barriers, marshall huts, tyre walls, and bales (not an exhaustive list) wherever we're confident they exist". Today
  `race_day.life: false` switches off fixed dressing (marshal posts, huts, towers, stands) together with people, tents and
  vans; T-105 splits it. A research session is logging huts, tyre walls and bales from the two race films
  (`data/race_dressing_audit.csv`). Coordinator's reading, not yet confirmed: marshal figures, flags, bunting stay off.
- **0.40.5** (08:12-09:11 at `a3431c1`, checks to 09:21; `docs/changes/CHANGES_v0.40.5.md`; backed up). MEASURED against
  0.40.4 with `tools/build_compare.py`: worst view 1,025,877 triangles / 726 objects (+9,530 at 2,250 m); textures,
  AI lap, leaf overdraw at all five stations, piers (283, 21 film, 1 lone) and film coverage unchanged; collision
  219,321 triangles, 595 objects, 0 without outline; edges on side-road tarmac 107 to 102 (0 new; gone: Bray Hill's
  garden hedge and walls at 563-737 m, a brick wall at 38,416 R).
- **Its three marked lines, traced.** (1) 560 R and 670 R left "agree": both rows lie in the mouths of High View Road
  and Inner Circle, where the garden wall now stops as intended; accepted. (2) Height misses 14 to 20: six hedge banks
  already 0.5-0.6 m over the film's stated height rose 0.04-0.25 m with `hedges_r4.bush_form` (1,820 L, 2,920 L,
  2,980 L, 3,900 L, 36,660 R, 59,990 R): the new face should not raise a top (T-091). (3) Agreement 97.25 to 97.23 %:
  the same two rows.
- **Open:** `feet_on_pad` reads Governor's pillar (`Furniture_240`, 59,845) 4.6 m above the pad under it, though the
  renders at 59,825 and 59,850 show it standing on its island (T-071, to explain before an export); from 59,825 a blue
  band of sea shows beyond the roundabout (T-064); at 18,500 R the hedge's skyline is still straight and one flat
  grey-green panel shows low in the face (T-091). SEEN in renders only; nothing since 0.39.1 has been in the game.
- **Housekeeping:** `build_lap_v0.40.0` deleted under the keep rule (0.36.0, 0.39.1 and 0.40.1 to 0.40.5 kept).

## 19 Dec, 10:20: yellow lines redrawn at the kerb (T-101, road lane; the reason for these paint changes)

Reason: Chris's request of 19 Dec ("Also review our placement of yellow lines") and the audit of 08:30 above, checked
again run by run in full-resolution frames (2023 onboard, 2022 car film; `work/yellow_lines_t101/t101/`, not committed).
Not seen in the game yet. Four switches in `config/track.yaml` `markings`, all on, each `false` = 0.40.4
(`docs/yellow-lines.md` "Drawing fixes made", `docs/road-paint.md`):

- **Road paint changed:** the white dashes logged inside yellow lines (20 runs, 1,606 m L, 777 m R) are no longer drawn on
  the tarmac. They are the kerb's black-and-white paint (SEEN at each run, e.g. Kirk Michael 2023 482.9 s, Sulby 639.2 s,
  Ramsey 770.0 and 781.3 s, Bray Hill 24.4 s), now drawn as kerb blocks (1,646 m), or nothing where the frames show a
  plain kerb (353 m, 5 runs). One run is a real edge line and is kept (Kirk Michael 22,998-23,020 R, 481.3 s). No other
  white paint changed (face for face on five section builds).
- **Yellow lines:** 0.12 m from the edge (0.20 m beside kerb paint), was 0.25 m (ESTIMATED from the 75 mm lines in the car
  film); carried round the kerb about 10 m into the side road at 35 public mouths, 56 corners (SEEN at Kella Road, car
  film 1,818 s, and Kirk Michael 1,335 s; elsewhere by rule); the Union Mills bus stop's 48 m kerb yellow removed (2023
  111.5-112.1 s: the bay's broken border out in the lane, drawn by the bay row).
- **Road surface, line, heights, camber, width:** unchanged. Every RaceSurface object identical vertex for vertex on the
  five section builds, and with the four switches off the paint is identical face for face to 0.40.4's.
- **The "none seen" villages** were read again frame by frame (car film at 20 m, every frame through a detector): no
  yellow kerb lines at Union Mills, Glen Vine, Crosby, Ballacraine, Ballaugh, Hillberry, Signpost, Governor's or
  Glencrutchery Road. The audit stands.
- **To check in the game:** the black-and-white kerb blocks beside the yellows (Kirk Michael, Ramsey, Sulby, Bray Hill),
  the returns into the side roads at Kirk Michael and Ramsey, and the yellow's colour (still lemon offline).

## 19 Dec, 10:55: race-week dressing (T-105, section builds, no game run)

No road paint, surface or line changed. Race-week dressing drawn where the race films show it (Chris, 19 Dec; card
"Race week, done properly" for the four mouths): `race_day.life` stays false (people, figures, tents, toilets, vans,
campsites, the rule-placed posts, towers and enclosures); the film's posts (board only), huts, scaffold platforms and
camera towers come back under `race_day.fixed`; the audit's med/high rows nothing drew under `race_day.audit`; better
tyre, bale, air fence, pole pad and scaffold models under `race_day.models`. Proofs on 12 section builds:
RaceSurface identical; every new switch false = byte-identical output; zero people, vehicles, tents. Details,
weak spots and what is left: `docs/race-dressing.md`. To check in the game: Gooseneck tyre wall, the Raven's blue
corner padding, the Bungalow's shortened blue run, Governor's bale ring, bales looking chrome-glossy.

## 19 Dec, 11:25: build 0.40.6 (patch; not exported); kerbs verified raised; two films read

- **0.40.6** (09:41 to 10:56, checks to 11:10, at `7ca2cff`): Milntown's gate, the pavements from the films, Glencrutchery
  Road at Governor's. Detail and the table: `docs/changes/CHANGES_v0.40.6.md`. No road paint, surface or line changed.
- **A fault found by the film check and fixed for 0.40.7:** 37 station-sides left "agree". 31 are walls and hedges moved
  back to 4.1 m by `forecourt_paving`: a med or low `forecourt` row is one frame's reading of a drive or side-road mouth
  about 10 m long, spread over a 20-90 m cell (SEEN 2023 onboard 19.0 s at 260-300 R, 137.2 s at 5,750-5,806 L, 417.5 s
  at 20,110-20,160 L; a true apron at 9,846-9,884 R, 203.8 s). Now `scenery.pavements_film.forecourt_min_confidence:
  high` (7 rows, 370 m, two films agree); `low` = 0.40.6. Lesson: a survey cell's one reading is not its whole length.
- **Four race-week barriers follow the pavement, not their film row** (gone at 31,650 L, 55,370 L, 57,780 L; one new at
  7,530 L where the film has open verge): with the dressing session (T-105).
- **Seen in renders only:** Milntown's board, gate and apron at 37,176 R; the school's footway at 31,105-31,178 R and
  the right side at 2,400-2,560 paved to the hedge; Glencrutchery Road leaving Governor's ring. Still open at Governor's
  (T-071): `feet_on_pad` reads the pillar and the island's bales about 4 m above a pad; a blue board on end at the ring.
- **Kerbs (Chris, 19 Dec: "Lots of the black and white kerbs show flat in our renderings but they're actually painted
  raised kerbs in real life, so we need to verify that"):** verified. MEASURED in the build: 13,033 m of kerb paint is a
  flat band on the tarmac, 426 m raised blocks. SEEN in three films (`docs/kerb-form.md`): 13,461 m of 14,642 m is a
  raised kerbstone painted on face and top; 208 m is flush; 629 m has no kerb paint (survey or T-101 mistakes). This is
  the reason for the paint change to come in T-109 step 2: the blocks move from the tarmac onto a raised kerb.
- **Two films read** (T-108, `docs/film-mountain2025-hickman2023.md`): the race-week 2025 Mountain drive (218 dressing
  rows; Guthrie's white tops are whitewashed coping; the Gooseneck's black row is wrapped bales; marker posts differ
  from `mountain-edge.md` on four stretches) and Hickman's 2023 lap (a third witness for dressing and edges only).
- **Housekeeping:** `build_lap_v0.40.1` deleted under the keep rule (0.36.0, 0.39.1 and 0.40.2 to 0.40.6 kept); 366 GB free.


## 19 Dec, 11:30: T-106, walls and hedges out of side-road mouths (no game run)

No change to the road paint, surface or line: every RaceSurface object is identical before and after on ten section
builds. Reason for the edge changes: the onboard films (car2022, 2023), frame by frame at each place in
`docs/walls-on-pad-triage.md` ("What T-106 did"), show the openings at 13,437 L, 12,239 R, 38,849 R, 32,534 R,
52,470 L and the absence of mapped mouths at 14,309 L and 30,885/30,896 L; 1,193 R and 58,324 L are a gateway and an
apron, kept as short mouths. Switch `scenery.mouths_clear_t106` (false restores 0.40.5). Kirk Michael 21,949 R needs
the bridge parapet's `runs` shortened (objects lane). Not yet driven or built on the lap.


## 19 Dec, 12:25: T-109 step 2, raised black-and-white kerbs (section builds, no game run)

**Reason for the road-paint change** (the rule in CLAUDE.md): Chris, 19 Dec 2026: "Lots of the black and white kerbs show
flat in our renderings but they're actually painted raised kerbs in real life, so we need to verify that", and then
"Make the raised kerbs solid at real height". Step 1 (`docs/kerb-form.md`, `data/kerb_form_survey.csv`, SEEN in the
2023 race film, the 2022 car film and the 2025 360 lap) read 13,461 m of the 14,642 m of kerb paint as raised
kerbstones painted on face and top, 629 m as no kerb paint, 247 m dropped, 208 m flush.

**What changed** (switch `scenery.raised_kerbs_t109`, on; false = the flat paint exactly as 0.40.7, every pavement
kerb 0.12 m): the band on the tarmac goes where the survey reads raised, none or dropped (`markings.py`); the paint goes
onto the pavement's own kerb, which stands at the row's height, or onto a lone kerbstone of the row's height where no
pavement is built (`pipeline/kerbstones.py`, `scenery.kerb_raise`); dropped rows lower a pavement kerb to a crossover;
the yellows beside a moved kerb sit at their own 0.12 m inset. Flush and unread rows keep the band. The stones are the
corridor's drivable ground and its CollVerge mesh (MEASURED: CollVergeR at Sulby 30,000 R carries the 0.13 m top),
so a car meets them as it meets a pavement kerb. In a bend tight enough to squeeze the corridor's first verge column
inside 0.05 m (Signpost 58,885 R: 0.015 m) a surveyed kerb was a ramp; its top now stands on that column.

**Proof (seven section builds, before = the 0.40.7 code, worktree `raised-kerbs`):** RaceSurface identical vertex for
vertex on all seven; switch off byte-identical to before (apart from `build_info` `git_commit`) on all seven;
`pad_on_road`, `walls_on_pad`, `feet_on_pad` unchanged (one building's height above the tarmac 14.24 -> 14.25 m at
Ramsey, the pavement now 0.13 m). Per section (metres; triangles net of the removed band):

| Section | Pavement kerb painted | Lone stone | Dropped | None | In a mouth | Triangles | Objects |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bray Hill 0.3-1.1 km | 455 | 0 | 59 | 0 | 73 | +4,196 | +1 |
| Kirk Michael 22.8-24.1 | 925 | 4 | 40 | 188 | 78 | +515 | -2 |
| Sulby Straight 29.7-30.4 | 502 | 426 | 35 | 0 | 21 | +4,499 | +4 |
| Ramsey 38.0-38.5 | 362 | 12 | 16 | 0 | 79 | +790 | +2 |
| Hairpin to Waterworks 39.3-40.1 | 29 | 643 | 0 | 0 | 18 | +4,035 | +6 |
| Gooseneck 40.8-41.1 | 0 | 86 | 0 | 0 | 0 | +514 | +2 |
| Signpost to Governor's 58.8-60.1 | 155 | 175 | 0 | 0 | 43 | +772 | +6 |

Cost: 6.7 triangles a metre of painted kerb (skin), 4.1 net of the band. ESTIMATED for the lap: about 84,000 skin
triangles, about +51,000 net; drawn to 350 m (Markings), so a 180-degree view through Kirk Michael or Ramsey gains under
1,000 triangles and 2-4 objects. Renders beside film frames: `work/raised_kerbs_t109/sheet_*.jpg` (private).
Not yet built on the lap or driven: the lap must show its `raised_kerbs` totals, no stone across a mouth, and Chris's
drive must check a car clipping the Gooseneck (0.15 m) or Governor's (0.15-0.17 m) kerb is not launched.

## 19 Dec, 12:35: build 0.40.7 (patch; not exported); film anchors read twice; the 360-degree lap

- **0.40.7** (11:23 to 12:24, checks to 12:33, at `51b2244`): yellow lines at the kerb (T-101), race-week dressing first
  slice (T-105), forecourts paved only where two films agree. Table and traces: `docs/changes/CHANGES_v0.40.7.md`.
  The forecourt fault of 0.40.6 is gone (30 station-sides fixed, agreement 96.95 to 97.19 %). One row left "agree":
  49,630 R, the Bungalow's blue run ending 5 m short (slice 2). Two Glen Helen car park walls back on side-road tarmac,
  as 0.40.5. Race-week objects 497 to 614, none of them people, vehicles, tents, toilets, flags or bunting.
- **Seen in renders only:** double yellows tight to the kerb and turned into the side roads at Kirk Michael and Ramsey;
  the Gooseneck's tyre row and scaffold tower. The black-and-white kerbs are still flat in this build (raised in 0.40.8).
- **Merged after it started, for 0.40.8:** side-road mouths cleared at ten places (T-106, section above) and the raised
  painted kerbs (T-109 step 2, section above; Chris, 11:45: "Make the raised kerbs solid at real height").
- **Film placements (T-108), nothing applied:** a blind second reading supports 51 of the audit's 68 proposed anchors
  (`docs/film-anchor-second-reading.md`); a direct count of Glencrutchery Road's side roads in three films shows the
  checked 2023 anchor 1258.9 s = 60,358 is one junction early, so 2023 rows at about 60,040-60,460 are up to 150 m out
  (`docs/film-glencrutchery-count.md`). The anchors go in as one change once no session is placing from film rows.
- **The April 2025 360-degree lap** (`docs/film-lap360-2025.md`): aligned from map points; ground strip of both sides
  every 10 m (it and the map's tags agree on 94 % L, 86 % R; it sees a footway where our survey says none on 7.8 km L and
  11.1 km R); Mountain posts about 26 m apart on the right where consecutive (we draw 50-60 m; T-084 reopened); about
  1.2 km of 2023's "warning dashes" on the Mountain are lane dashes in both open-road films (no paint changed yet).
- **Housekeeping:** `build_lap_v0.40.2` deleted under the keep rule (0.36.0, 0.39.1 and 0.40.3 to 0.40.7 kept); 361 GB free.



## 19 Dec, 13:05: T-011 part 3, pavements from three witnesses (no game run; section builds only)

No change to the road paint, surface or line: RaceSurface has the same triangles, UVs and materials before and after on
eight section builds (4.4-5.8, 13.0-14.2, 14.5-15.4, 16.3-17.1, 19.1-20.4, 22.8-24.0, 26.5-27.0, 33.5-34.0 km). The road's
built-up test (wear layer, road age) keeps 0.40.8's pavements on purpose: the first try put the patched overlay on 1.1 km
of 4.4-5.8 km because the new footways made it "built-up".

- **Reason for the ground-strip change (new real-world data):** the April 2025 360-degree lap's ground strip
  (`data/ground_strip_lap360_2025.csv`, SEEN both sides every 10 m) and the course's own OpenStreetMap sidewalk tags
  (`data/map_sidewalk_tags.csv`, new, ODbL). Two agreeing sources with at least one film decide; a two-film survey row
  falls only to both (`scenery.pavements_film.witnesses`, `contested_strip`, `narrow_strips`; rule in
  `docs/pavements.md` "Part 3").
- **Lap estimate (COMPUTED, mouths not dropped):** pavement L 14.3 to 18.0 km, R 13.1 to 22.2 km; the lap build should
  show about L 16.7, R 20.6 km (0.40.7: 13.3, 12.1). Most of the gain is the contested 1.0-1.3 m kerbed tarmac strip in
  the country (L 3.5, R 8.8 km) and T-107's right-side runs (13,090-14,150, 14,570-15,360, 16,400-17,150, 4,470-5,750,
  17,200-18,750, 19,190-20,330 R), now kerbed footways where the films show them.
- **Walls:** a footway the 0.40.8 build did not draw is narrowed to stand in front of the roadside survey's wall, hedge or
  bank, never pushing it (the 0.40.6 lesson). `accuracy_check` on all eight sections: no station-side lost "agree".
- **Raised kerbs (T-109):** where a footway is added, the lone painted kerbstone becomes the footway's own painted kerb
  (e.g. 13.0-14.2 km: lone 649 to 92 m, pavement kerb 36 to 593 m); no stone inside a pavement (renders at 26,750 L and
  Kirk Michael 23,300 L).
- **To see in the lap and the game:** the right side from Ballacraine to Barregarrow and the left from Ballaugh to Ramsey
  should show a narrow grey kerbed strip where 0.40.8 had grass behind a painted kerb; Kirk Michael unchanged.

## 19 Dec, ~13:40: T-094, buildings and parapets off side-road tarmac (section builds, no game run)

No change to the road paint, the road surface or the driving line: RaceSurface identical vertex for vertex on every
section built. One switch, `objects_off_roads_t094: true` (config/course.yaml scenery block); `false` = exactly lap
0.40.8 (proved byte-identical on 9 sections, `build_info.yaml` apart). Each place checked against the films first
(SEEN, times in `docs/walls-on-pad-triage.md` "What T-094 did"):

- Ballaugh Bridge: the left railing ends where Station Road opens (27,505 lap) with no flare; the right one ends at
  27,505 and turns 100 degrees round the corner of Glen Road (2023 onboard 563.5-565.0 s, 2022 car film 1586.4-1588.5 s).
- Kirk Michael, Douglas Road bridge: the right parapet ends at 21,945 (car film 1271.5-1272.4 s, 2023 458.2-458.6 s).
- Parliament Square: the corner building is squared to the pavement only up to 38,230, where the one-way street
  leaves on the left (`data/building_fronts.csv`; car film 2176.9-2179.1 s, 2023 779.4-779.7 s).
- Start straight: the dark sponsor structure on the right moves from the lap's end (60,782) to station 10, off the
  service road's mouth (Harrison 2025 15.5-17.5 s; ESTIMATED +-20 m along the road).

Side-road tarmac under these objects on the lap's geometry, before -> after: 3.8 -> 0, 3.1 -> 0, 1.7 -> 0,
12.6 -> 0 and 2.3 -> 0 m2. pad_on_road and feet_on_pad unchanged. The lap must show no walls_on_pad row at
27,507-27,517 L or R, 21,947-21,950 R, 38,229-38,238 L or 60,782-60,789 R, and no new row. Still to check in the game:
Ballaugh's right railing turning into Glen Road (the map's mouth may be 2-3 m early), and the tower beside the big screen.

## 19 Dec, 13:45: build 0.40.8 (patch; not exported); objects off side roads merged

- **0.40.8** (12:35 to 13:33, checks to 13:42, at `25dc6f8`): the raised painted kerbs (T-109) and the ten cleared
  mouths (T-106) on a lap. Table and traces: `docs/changes/CHANGES_v0.40.8.md`.
- **Kerbs, MEASURED on the lap:** 12,876 m raised and painted (5,838 m pavement kerb, 7,038 m lone stone), 583 m of the
  films' raised kerb inside mouths and not drawn, flat kerb paint 14,581 to 1,750 m, 104,024 triangles of skin over the
  lap, worst view +1,085, collision 218,581 to 218,091 triangles. **Reason for the paint change:** Chris, 19 Dec ("Make
  the raised kerbs solid at real height"), after `docs/kerb-form.md` found 13,461 m of 14,642 m raised in three films.
  The blocks moved from the tarmac's outer 0.15 m to the stone; nothing else on the road changed.
- **Mouths:** edges on side-road tarmac 101 to 76, none new. Left at 32,534 R: the map's building wall (not an edge).
- **Film check 97.19 to 97.15 %, five rows left "agree", all traced:** 13,430-13,450 L and 12,240 R are the banks and
  hedge taken out of two mouths (the film rows read the bank beside the opening; the opening at 13,432 L is about 27 m
  on the lap, to be checked against the films, T-010); 58,920 R is a fence the films show 5.5 m back that was never
  built, hidden until now because the old kerb object counted as a fence. Height miss 9,420 R: the check's foot is now
  the kerb top (1.11 to 0.93 m; the wall was already low).
- **Seen in renders only:** kerbstones proud of the road at Bray Hill, Kirk Michael, Ramsey, Signpost, the Governor's
  dip and the Gooseneck; the side roads open at 13,415 L, 38,825 R and 32,520 R. Not seen in the game.
- **Merged for 0.40.9:** objects off side-road tarmac (T-094; section above), with dressing slice 2 and pavements part 3.
- **Housekeeping:** `build_lap_v0.40.3` deleted under the keep rule (0.36.0, 0.39.1 and 0.40.4 to 0.40.8 kept).

## 19 Dec, afternoon: film anchors applied (T-108; branch film-anchors, not built as a lap)

**Reason for the road paint moves:** new real-world data, the 51 film anchors that two blind readings support
(`docs/film-anchor-second-reading.md`), applied as `docs/film-anchors-applied.md` records. The paint rows are placed
from the films' times, so they move with the anchors; nothing else about the paint, the surface or the line changed.
RaceSurface is identical before and after in all seven section builds.

- **Paint rows moved more than 10 m:** 635 (2023 film 365, car film 270). At the start of the row, by section:
  1A 52 (largest +67 m, 2,315 C), 1B 108 (+69, 5,394 C car), 1C 44 (-70, 10,812 L), 2A 31 (+68, 12,820 L), 2B 27
  (+17), 2C 28 (-46, 23,160 C car), 3A 93 (+82, 29,013 L), 3B 90 (-107, 35,032 L, Garey Road), 4A 21 (-101,
  38,737 L, Seamount Road), 4B 4 (-47), 4C 0, 4D 25 (-155, 60,349 R, Glencrutchery Road).
- **Kept where they were (locked `hand`):** 37 rows governed by `data/paint_survey_holds.csv` (the hold and the new
  anchors would shift them twice), the Strang Road give-way (4,182 R), the Lheaney Road stop line (38,833 L) and the
  Jubilee Oak give-way with its centre row (2,623 C).
- **Give-way lines on a different mouth:** Glencrutchery Road 1259.0 s R, First Avenue -> Second Avenue (60,194; the
  anchors put the bike level with Second Avenue at 1258.6 s). First Avenue (60,349) has no survey line now; the 1261.8 s
  line snaps to the service mouth at 60,404 (was 60,462). The Cronk-ny-Mona 2023 line (off with the layout on) now
  snaps to Johnny Watterson's Lane (58,365). Lines lost: none drawn (34,655 L is a `none` row).
- **Peel Road lane line** (`config/track.yaml` markings.lanes) 2,420-2,566 -> 2,479-2,608, with the survey row it was
  read from.
- **Frames looked at (SEEN):** May Hill 791.9 s, a side road on the left with yellow barriers and a white mouth marking
  alongside, 1.2 s after Vernon Road: Seamount Road, as the new anchor says. Garey Road 708.3 s: a broken left edge
  line and a sign ahead on the left, consistent with Garey Road's mouth (34,914). Glencrutchery Road 1259.0 and
  1261.8 s: no mouth visible at the bike (chase camera); the direct count decides.
- **To check in the game:** Glencrutchery Road give-way lines (Second Avenue gains one, First Avenue loses one; the held
  line at 60,266 R stands where no mouth is mapped, as before), Seamount Road and Garey Road paint.

## 19 Dec, 14:55: build 0.40.9 (patch; not exported); a speed-sign pair out of level

- **0.40.9** (13:43 to 14:41, checks to 14:50, at `5b8c462`): pavements part 3, dressing slice 2 and the objects off side
  roads on a lap. Table and traces: `docs/changes/CHANGES_v0.40.9.md`.
- **Pavements, MEASURED on the lap:** 38.05 km of side (left 16.9, right 21.1; 0.40.8: 25.4); contested narrow strip
  3.5 km left, 8.8 km right; 1.6 km with no room before the edge, not drawn. No agreeing film row lost because a wall
  moved. Chris, 14:00: "Keep the narrow kerbed strip as a footway" (`docs/decisions.md`).
- **Fault found and fixed for 0.40.10:** the 50 pair leaving Crosby (8,796 L / 8,799 R) 0.20 m out of level. A footway
  under the right sign took the pair's common height to 2.1 m; levelling then needed a 0.83 m lift of the left plate,
  past `pair_level.max_raise_m` 0.8, so the rule left each on its own edge. Limit now 1.0 m (also levels Ballacraine's
  pair, unlevel since T-075). **Lesson: a new footway changes sign heights (1.5 to 2.1 m at eight pairs here); read
  `chk_sign_level.log` after every pavement change.**
- **Objects off side roads:** rows gone at Ballaugh (both railings), Kirk Michael, Parliament Square and the start
  tower; left at Ballaugh the rubble wall 27,507-27,508 L (edge lane). One film row left "agree", 27,510 L: the left
  railing's new end at 27,505 against a film cell that reads railings (the end is good to 3-4 m).
- **Dressing:** 661 race-week objects, by material no people, vehicles, tents, toilets, flags or bunting. **Still wrong:
  a blue board on end on Governor's island** (`RaceDay_240_board_blue`); slice 2's section build did not show it.
- **Seen in renders only:** the narrow grey strip behind the painted kerb at 26,750 L; the Bungalow's blue block run.
- **Housekeeping:** `build_lap_v0.40.4` deleted under the keep rule (0.36.0, 0.39.1 and 0.40.5 to 0.40.9 kept); 350 GB free.

## 19 Dec, ~15:00: T-091 part 3, hedge skyline and foot fixes (section builds only, no game run)

No change to the road paint, the road surface or the driving line: RaceSurface (`track.obj`) byte-identical on ten
section builds. Three switches under `scenery.hedges_r4`, all on, each `false` = exactly lap 0.40.8 (byte-identical
`scenery.obj`, `track.obj`, `lod1.obj` on seven sections): `skyline` (rounded tops on uncut hedges, a ridge point every
metre, the far side merged into one slope; Hedges triangles down 2-6 %, alpha unchanged), `foot_ground` (bush_form's foot
no longer sinks on slopes, the cause of 0.40.5's "raised" banks at 1,820, 2,920, 2,980, 3,900 L, 36,660 and 59,990 R)
and `foot_clear` (the hedge foot no longer buried in its bank: the grey-green panel at 18,500 R). Details, measurements
and the two heights to fix in the data (Signpost 58,870 L, Ballacraine 12,235 R, 2022 car film times): `docs/hedges.md`
"Round 4, third part". To see in the game: the tops of banked hedges at 15-60 m should rise and fall like separate bushes.

## 19 Dec, about 15:20: Governor's Bridge paint, the A18 give-way and the nose (T-071 third part; branch governors-paint, not built as a lap)

**Reason for the road paint change:** Chris's card answer "Draw both" (19 Dec): draw the A18's give-way line at the ring
and the white nose between the course's lane and the A18. Two new paint items, each behind its own switch in
`config/track.yaml` markings; no other paint, no surface and no line changed. RaceSurface is identical vertex for vertex
in a section build (59.3-60.3 km) with the switches on and off.

- **Films read (SEEN, frames private in `work/governors_paint/`):** 2023 onboard 1,238.5-1,242.5 s at full resolution,
  Harrison 2025 1,026-1,031 s, and the 2022 car film 3,232-3,251 s (the car leaves the course at the Nook and comes
  down the A18 into the roundabout, the only film that looks along the A18).
  - The nose is **flush white paint, not a kerbed island**: the bike's shadow lies across it (2023 1,239.1 s). It is a
    solid, worn white wedge from the yellow keep-left bollard at the planted island's tip (1,238.8 s) to a square end
    at the ring, about 25 m long. Two gullies lie along its A18 side (2022 car 3,245.5-3,247.0 s). **No hatch stripes
    can be read** in any of the three films, so it is drawn solid. The "narrow kerbed strip" in earlier notes is this
    paint.
  - The A18's give-way is **one broken line along the ring's edge across both A18 entry lanes** (2022 car 3,246-3,247 s;
    2023 1,240.5-1,241.2 s). The A18 has two entry lanes there; the near lane's arrow bends right (2022 car 3,246.5 s).
  - **No markings on the ring's circulating carriageway** (2022 car 3,247-3,251 s). Nothing drawn there.
  - **No separate A18 exit lane and no kerbed splitter** beyond the planted island already drawn (T-066): the films and
    the map (OpenStreetMap: the A18 ways two-way; Old Bemahague Road a two-way service road) agree. The keep-left
    bollard is the planted island's. So the A18 was not rebuilt.
- **Drawn** (sizes ESTIMATED from the films, placed in polar form round the landmark ring's moved centre):
  - `governors_a18_give_way`: 6 dashes 0.9 m by 0.2 m with 0.6 m gaps, on a 13.2 m radius from the nose's corner
    (137 deg from the away bearing) to 104 deg, 7.8 m; 0.92 m2. Drawn on the course where it lies over the course and on
    the landmark's level pad elsewhere.
  - `governors_nose`: a solid white area 24 m long, 3.4 m wide at the ring (r 13.5, 137-151.5 deg) narrowing to the
    island's tip (r 36.2 at 163.5 deg); 35.2 m2, worn at most 0.35 so the wear does not blacken it.
  - Together: +294 vertices and +98 triangles in Markings_line_white; no new object (worst view at most +98).
- **Check:** the 2023 survey row "59,845 C stop line, a broad single solid white line across the course at the hairpin"
  is probably the nose's long edge read as a line across. It was not changed (survey data); the coordinator decides.
- **To check in the game:** the nose from the course at 59,820-59,845 (left of the line, white, flush, ending square at
  the ring); the give-way seen from the ring. Both switches false = the paint as driven in 0.39.1 (byte-identical
  section build).

## 19 Dec, 15:47: T-010 slice 2, eight mouths and edges from the films (section builds only, no game run)

No change to the road paint, the road surface or the driving line: RaceSurface vertex for vertex (positions, colours,
UVs, normals, face counts) identical on eight section builds. One switch, `scenery.mouths_t010_2` (on; `false` = exactly
lap 0.40.10: every file byte-identical on the eight sections, `build_info.yaml`'s `git_dirty` apart). Each place read in at
least two of the 2022 car film, the 2023 onboard, Harrison 2025 and the April 2025 360 lap (frames private,
`work/mouths_2`); table, film times and before/after in `docs/walls-on-pad-triage.md` "What T-010 slice 2 did".
Changed: the Laurel Bank lane (13,432 L) turned 14 degrees off the course so the grass bank stands between them (the
27 m opening becomes the lane's own mouth); Ballacraine 12,190-12,244 R a low clipped hedge, not a 2 m mass; Kirk
Michael 21,934 R and Ramsey 37,655 R mouths dropped; the rule pier at 19,991 L dropped; Ballaugh's stone wall cut off
Station Road's tarmac; the old log's phone box at 32,722 R stood down; Signpost 58,820-58,880 L a 1 m bank and a stone
piece after the tall hedge, 58,872-58,935 R the fence 5 m back (Harrison's phantom right-hand mouth at 58,921 dropped).
Two film cells at 58,860-58,870 L now read "wrong" against the 2023 June row (pink shrubs on the bank): the 2022 car
film and the 2025 360 lap both show the grass bank and stone piece there, so the two films win.

## 19 Dec 2026, 15:59: T-102 corner planting (Governor's hairpin nose, Cronk-ny-Mona, the clipped-shrub primitive lap-wide)

No road paint, surface or line changed: `track.obj` (RaceSurface and all course paint) is byte-identical with the new
switch on and off, in section builds at Governor's (cp_g, map 59.3-60.3 km) and Cronk-ny-Mona (cp_c, 57.9-58.8 km).
Switch `scenery.corner_planting_t102` (on). With it false, both sections are byte-identical to HEAD, apart from
`build_info.yaml` git_dirty. Details: `docs/corner-planting.md`.

- **Films (SEEN; frames private in `work/corner_planting/f/`):**
  - Governor's nose: 2023 onboard 1,240.0-1,242.4 s and Harrison 2025 1,028.3 s. Boards along the in-leg's kerb; on
    the nose the round white pillar, a low white wall stub, and a big blue padded block with Arai print facing the
    riders; marshals' paving and trees behind. No hedge mass on the nose.
  - Cronk-ny-Mona: 2023 onboard 1,196.4-1,197.4 s and 2022 car film 3,152.0-3,154.0 s. A rubble wall with a row of
    tall clipped conifers on the lawn behind it.
- **Causes:**
  - The gem was hedges_r2's garden-shrub dome: six sides, a pointed apex, lit facet by facet. 2,895 of them lap-wide
    in 0.40.9.
  - Governor's "dark faceted mass" was a lone 3.5 m remnant of the survey hedge bank (59,669-59,864 R), 3 m high, on
    the hairpin's inside at 59,835 R.
  - The "blue board on end" was film_padding's 0.4 m pole sleeve for the pad at the wall end, standing alone on the
    lawn 5.4 m from the pillar (RaceDay_240_race_pad, not board_blue).
  - In a section, the pillar island's own clearing takes that pad, and the hedge remnant is not there either. So only
    the lap showed both.
- **Now:**
  - Every clipped shrub is rounded and lit as one volume (40 triangles, not 18; opaque).
  - Governor's nose: the remnant is cleared (3.5 m circle by map point), and a 2.0 x 0.8 x 1.2 m blue padded block
    stands 4.2 m past the pillar in place of the sleeve.
  - Cronk-ny-Mona: five clipped conifers 2.5-3.4 m high behind the wall (58,341-58,361 L).
  - The edge-lane file `pipeline/hedges_r2.py` got one guarded delegation line in `_dome`. Nothing else in the edge
    or road lanes changed.
- **Cost:**
  - Section cp_g +4,496 triangles, objects unchanged. alpha_cost at map 59,706 (lap 59,700): 16.517 before and after.
  - Lap 0.40.9 (s12-s13) with the two clears applied offline: 17.493 before and after at 59,700; 16.728 -> 16.619 at
    59,840.
  - Lap-wide about +64 k triangles. The worst forward view (38,340) is about +7.9 k.
- **To check on the lap build and in the game:**
  - 59,825-59,860: no lump behind the boards, no blue upright on the lawn, the blue block beyond the pillar.
  - 58,330-58,365 L: the conifers behind the wall.
  - Any garden at Bray Hill or Kirk Michael: the shrubs round, not cut gems.

## 19 Dec, 16:15: build 0.40.10 (the films re-anchored; the sign level limit), not exported

Patch build, so this section stands in for a review. Full table: `docs/changes/CHANGES_v0.40.10.md`.

- **Reason for the road paint that moved:** new real-world data. The film-anchor correction (T-108,
  `docs/film-anchors-applied.md`) re-placed every row read from a film, the paint rows with them (635 by more than
  10 m). No paint was redrawn, added or removed by hand; the surface and the line are unchanged (AI lap 18:46.8).
- **MEASURED on the lap:** all 24 speed-sign pairs level (was 2 out); worst view 1,029,531 triangles / 734 objects;
  film check 97.16 to 97.31 % overall; like for like (the 11,006 cells whose film row did not move) 97.36 to 97.31 %,
  10 fixed and 15 regressed; 55 station-sides left "agree" in all.
- **A fault, SEEN in the renders (36,862, both laps):** Glen Auldyn Road's mouth at Milntown, open in 0.40.9, has a
  bannered wall and a pier across it (36,870-36,892 R). The 2022 car film's anchor at the mouth is right (2081.39 s =
  36,890), but its estate-wall row starts at 2080.2 s, noted about a second before the car is abeam, so the row now
  starts at 36,866. The old anchor put it at 36,904 by luck. **Lesson:** an anchor moves a row's ends to where the
  note was taken, not to where the thing is; rows whose ends were noted looking ahead need their ends read again
  at each new anchor (the 5 m re-read planned for T-108's next slice does this).
- **Also for that slice:** the 2023 onboard has no anchor from 36,396 to 37,600 and reads the same mouth 18 m late;
  the 16 clusters of cells that left "agree" (list in the CHANGES); the pier pair at 28,706 R left against a hedge;
  the fence double at 58,290-58,320 L; the white wall at 38,842 R on side-road tarmac; the avenues' give-way lines
  on Glencrutchery Road, which the renders at 60,194 and 60,349 do not show.

## 19 Dec, 16:34: T-091 fourth part, hedge value and bushes measured against the films (section builds only, no game run)

No change to the road paint, the road surface or the driving line: `track.obj` byte-identical to the base on six section
builds. Measured first (`docs/hedges.md` "Round 4, fourth part"): in Chris's stills of 0.39.1 the hedge face is 0.27-0.30
of the road's luma where the 2022 car film, 2023 onboard and 2025 360 lap give 0.44-0.85 (tree crowns 0.78, verge 0.62
in the same game frames): the hedges are the darkest green on screen, and a dark even mass reads as a block. Changed:
`scenery.hedges_r4.bush_light` (each bush its own value and hue, the upper face lifted, normals toward the sky; vertex
colours and normals only), `scenery.hedges_r4.row_wander` (the face's middle rows rise and fall, heights only) and
`config/materials.yaml` `texture_budget.hedge_face_v4` (hedge albedo x1.45 linear, fringe with it). Switches false = lap
0.40.11, byte-identical. Triangles, alpha at the standard places, collision footprint, edge-line clearance and film
check heights unchanged. Offline the shaded faces at 33,300 R and 18,500 R go 0.24-0.25 -> 0.30-0.34 of the road; still
faceted masses. **To check in the game:** hedge brightness against the trees and verge at 3,137, 18,452 and 33,300;
sunlit hedges (9,200-9,600 R) not lime; the creases on the face at 5-30 m.

## 19 Dec 2026, 16:51: T-064 the sea where the films show land (horizon step on the 0.40.9 backup only, no game run)

- **Reason for the change** (no road paint, surface or line touched): review-v0.40.4 finding 7 and Chris's 0.39.1 drive
  ("buildings look like they're floating on water in distant view from Kate's Cottage"). Full write-up:
  `docs/far-view.md` "T-064 (19 Dec 2026): the sea where the films show land".
- **Measured:** line of sight over the 30 m DSM (curved earth, k 0.13) against what the game draws, every 250 m from
  39,000 to 60,750; renders with depth grids; the 2023 onboard and the 2025 360 lap at the same stations.
  - The sea is really in sight at Kate's, 54,500-55,750, the descent and Governor's. SEEN: 2023 1,133.4 s and 1,238.8 s,
    360 lap 3,414 s.
  - The model's far skyline is within 0.1 degrees of the DSM. It showed 21 % more sea than the DSM over 41-60 km.
  - Causes of the excess: the flat sea sheet's far edge 0.1-0.16 degrees above the true horizon, and land 5-15 m low
    at 3-5 km (the T-059 fill, a median 27 m under the land).
- **Changed** (`config/course.yaml` `horizon`, both on, `false` = 0.40.11; both off is byte-identical):
  - `fill_fit`: fill cells lowered only as far as each needs. Median drop 26.6 -> 8.3 m. Nodes within 150 m of the
    road unchanged. No near-ground vertex less than 6 m above the fill.
  - `sea_curve`: the sea sheet falls away with the earth's curve offshore, nil within 3 km of the shore.
  - Model-minus-DSM sea over 41-60 km: 322 -> 193 deg2. Worst view 54,750: 16.9 -> 8.0.
- **Cost:** +360 triangles (sea sheet), no object, no texture.
- **Not this lane, reported:**
  - Governor's band is open sea framed by missing or low near trees beyond the roundabout (edge lane).
  - At 54,500 a few far houses near Cronk-ny-Mona stand on the sea: their Terrain piece lies outside
    `far_view.ground_reach`'s 50,000-56,200 window (platform lane).
- **To check on the lap build and in the game:**
  - The sea from Kate's to Signpost a hair narrower, the land over Onchan and Douglas higher.
  - No fill showing through the near ground in valleys 0.5-3 km away.
  - The far coast still sitting on the sea.
  - The sea's look (dark, hazed) is the game's haze and Chris's call, not geometry.

## 19 Dec, 17:30: build 0.40.11 (hedge skyline, Governor's paint, eight mouths, corner planting), not exported

Patch build, so this section stands in for a review. Full table: `docs/changes/CHANGES_v0.40.11.md`.

- **MEASURED on the lap:** worst view 1,030,439 triangles / 734 objects; hedge triangles 490,736 to 476,372; edges on
  side-road tarmac 69 to 65 with none new; lone piers 2 to 1; film check over all 12,150 station-sides 97.15 to
  97.19 %, 4 fixed and none lost; AI lap 18:46.8, so the road is as it was. Every proof the four task logs asked of
  the lap is shown except cells 12,240 R and 58,920 R, which did not change.
- **SEEN in renders:** Governor's nose painted white on the tarmac, the island clear of the lump and the blue upright,
  a blue block beyond the pillar (59,815, 59,840); conifers behind the wall at Cronk-ny-Mona (58,325); hedge tops
  rising and falling (33,300); Laurel Bank's lane open (13,425).
- **A correction to the 16:15 section above:** "film check 97.16 to 97.31 % overall" is wrong. 97.31 % was the
  like-for-like figure (the 11,006 station-sides whose film row did not move). Over all 12,150 station-sides lap
  0.40.10 was 97.15 %, level with 0.40.9's 97.16 %. `tools/build_compare.py` took the like-for-like line for the lap's
  agreement; `tools/film_check.py` now prints the figure for all station-sides and the comparison reads that one.
  **Lesson:** when film rows move, the like-for-like set shrinks and its percentage is not the lap's.
- **Open, SEEN:** two large shrubs on Governor's left island still cut like gems (59,815); the island's pillar drawn
  square; hedge faces still faceted masses.

## 19 Dec 2026, 17:48: T-064 follow-up, no far house on the sea (horizon step and `ground_reach` on the 0.40.9 backup only, no game run)

**Reason** (no road paint, surface or line touched): Chris's 0.39.1 drive, "Buildings look like they're floating on
water in distant view from Kate's cottage". The full write-up is in `docs/far-view.md`, "T-064 follow-up".

**Measured:** an audit of what the game draws (near ground dropped 3 km from each piece's centre), every 250 m from
39,000 to 60,750.
- Before: 1,435 floating house-wall sightings, 162 of them with the sea behind.
- 1,398 of them are on 18 Terrain pieces the game had dropped: Onchan's Terrain_060 (every sea sighting but 8, from
  55,750 to 56,750), Douglas's Terrain_001, 002, 004 and 005 (56,750 to 58,500 and at 60,750), and Terrain_061.
- 37 are on the island mesh alone.

**Changed** (both on; `false` = 0.40.11, and off is byte-identical):
- `config/track.yaml` `far_view.ground_reach.pieces`:
  - The 18 named pieces are drawn to 3,200-4,450 m from their centre.
  - Nothing new is drawn from 2.0 to 2.5 km.
  - **Needs the GMT export.**
- `config/course.yaml` `horizon.building_foot`: far house walls reach down to the drawn island cells, by at most 16 m.

**After:** no floating wall in the audit. Renders:
- 54,500: houses on the sea 10 -> 0 px.
- 58,250: house feet over the far land 16 -> 0 px.

**Cost:**
- At most +43.9k triangles / +11 objects (58,300), under 1.5 M / 1,200.
- +10.3k / +2 at 0-200 m.
- None at 2.0-2.5 km.
- No texture.

**Haze by distance on the far ridges: not done.** It needs the game's fog. A baked map holds one distance per point,
and the far lane already bakes it.

**To check in the game, after the export:**
- From Cronk-ny-Mona to the Nook, Onchan's and Douglas's houses stand on ground.
- The near ground's edge at 3-4.4 km against the hazed far land.
- Frame rate at 2.0-2.5 km as in 0.40.11.

## 19 Dec, 18:00: T-108 slice 2, film anchors after lap 0.40.10 (section builds only, no game run)

Full record: `docs/film-anchors-applied.md` "Slice 2". Road line, heights, width and surface unchanged: RaceSurface
identical in all six section builds (Braddan, Union Mills, Ballaugh-Quarry Bends, Milntown twice, Glencrutchery).

- **Reason for the road paint that moved:** new real-world data, five twice-read film anchors (Glen Auldyn Road
  2023 747.95 s = 36,890; the Jubilee Oak 2023 76.10 s = 2,633; Quarry Bends car 1700.12 s = 29,568; Ballaugh's farm
  track 2023 586.13 s = 28,581; Hillberry Green Harrison 1039.22 s = 60,039). Paint rows read from those films moved
  with them: 92 rows by more than 1 m (47 by more than 10 m), at Braddan 2.4-2.8 km, Ballaugh 27-28.8 km, Milntown
  36.4-37.6 km and, for the car film, Quarry Bends 29-30.4 km: edge and centre lines and give-way rows marked `none`;
  no drawn give-way or stop line changed its mouth. `config/track.yaml` markings.lanes Peel Road 2,479-2,608 ->
  2,474-2,593 with the paint row it was read from. The Jubilee Oak give-way (locked at 2,623, the car film's line)
  stays; the 2023 film now puts it at 2,632, the mapped ring 2,633. Glencrutchery Road's paint holds of 14 Dec are
  NOT released (Chris's decision; the avenues' give-way lines still do not show at the right mouths).
- **The Milntown fault, SEEN:** the bridge's right parapet (map bridge, `landmarks.py`) across the Glen Auldyn Road
  mouth, switched on once the re-placed rows put a wall next to the bridge. The data now ends every row at the mouth's
  corners; the parapet needs the objects lane's mouth cut (patch proven in a section build: walls_on_pad 2 -> 0).
- **The lesson as a check:** `tools/film_mouth_ends.py` lists edge and barrier rows that an anchor moved into or across
  a mapped mouth (120 since `cc2393e`); the 49 at public roads were read in the frames, 15 ends read again.
- **Smaller items:** the 15,450 give-way snaps to the service mouth at 15,461 R in the 0.40.10 junction list (a `none`
  row, nothing drawn). `Walls_155_wall_white` at 38,842 R: SEEN 2023 797.1-797.5 s, the side street on the right is
  opposite Lheaney Road, about 38,828-38,837, and the low white wall begins at its far corner; the T-090/T-106 junction fix
  puts the mouth at 38,838-38,846 (read against the old placement, about 8 m late): for the edge lane. The pier pair at
  28,706 R, the fence double at 58,290-58,320 L and Kirk Michael's kerbs were not reached.
- **To check on the next lap:** walls_on_pad has no new row at 36,870-36,900 R only once the parapet cut is in; give-way
  and stop lines unchanged at Glencrutchery, Lheaney Road, Strang Road; film check within half a point of 0.40.10.

## 19 Dec, 18:25: T-091 fifth part, hedge bushes with their own shape (section builds only, no game run)

No change to the road paint, the road surface or the driving line: `track.obj` byte-identical to the base on eight
section builds. The study (`docs/hedges.md` "Round 4, fifth part"): in the films the plants part every 1.5-4 m, most at
their crowns; ours was one surface of 2 m quads with a tent ridge, a lit crown slope over the darker face split by one
long crease (MEASURED at 18,500 R: top edge 2.82 m, ridge 3.20 m, 0.53 m in). Changed: `scenery.hedges_r4.bush_shapes`
(uncut skyline hedges: shoulder and top edge at 1 m points, joins at the skyline's dips drawn in 0.35-0.6 m at the top,
each bush round in plan, its shoulder and top edge lowered toward the joins, normals split at the joins, the joins
darker). `false` = lap 0.40.12, byte-identical. Never out toward the road: no footprint area nearer the road, 0 vertices
over the edge line. Film check: 82 of 1,064 cells within the skyline's amplitude, misses 12 = 12. Alpha unchanged;
objects unchanged; hedge triangles +22 % (lap about 476,372 -> 581,000; worst view 2,000 m about +3,300-4,000).
Offline: a row of bushes at 10-40 m on the uncut hedges (33,300 R, 26,750 down the road); up close and under a lit
crown slope (18,500 R, 9,050 R) still a mass. The ragged top (fringe tips) not done: it needs `leafart.fringe`, outside
the edge lane. **To check in the game:** at 18,450 R, 33,300 R and 3,137 at speed, rows of bushes or stone blocks; the
dark joins in the game's light; pale facets on sunlit hedges.

## 19 Dec, 18:24: T-104 the Bungalow, the course's paint and the tram crossing read in four films (before the change)

Written before the paint is changed (CLAUDE.md). Reason: **film evidence**, the four films that pass the Bungalow read
per 10 m from 49,500 to 49,760 (lap stations). Frames in `work/bungalow/` (private).

- **L** = the April 2025 360 lap (`video_lap360_2025`, forward yaw 39 plus views abeam and down), aligned to map points
  here (rails 3,146.3 s = 49,644; Sulby Glen Road 3,150.3 s = 49,697; footbridge 3,153.8 s = 49,741).
- **M** = the June 2025 Mountain film (`video_mountain2025`), aligned to the same map points (315.85 s = 49,644).
- **C** = the April 2022 car film (fog), **O** = the 2023 race-week onboard. Both agree on what is painted; the 2023
  film's placement is 20-30 m early through the crossing (its rails, 1,028.6 s, sit at about 49,612 against the map's
  49,641-49,646, while its footbridge anchor 1,031.2 s = 49,747 is right): the survey's 2023 rows here sit early.

| Lap m | Centre | Left edge | Right edge | Across | Seen in |
| --- | --- | --- | --- | --- | --- |
| 49,500-49,600 | long warning dashes | solid, black-and-white kerb | solid | | L 3,138-3,144; M 308-314; C 2,736-2,741; O 1,025-1,028 |
| 49,600-49,610 | warning dashes end about 49,608 | solid | solid | | L 3,144.25-3,144.75 (abeam, down) |
| 49,610-49,620 | **double white begins** about 49,610 | solid; the kerb ends by the signal post, about 49,615 | solid | | L 3,144.75; M 314.0 |
| 49,620-49,630 | double white | **broken** from about 49,620 | solid | **stop line** across the course's lane, about 49,622 | L 3,145.0 (at the bonnet's front); M 315.0 (about 8 m ahead: 49,633); C 2,742.0 |
| 49,630-49,650 | double white over both tracks | broken (the tramway leaves the road on the left) | solid; the station forecourt beyond it (yellow box, words) is off the course | **rails, two tracks**, 49,638-49,650 | L 3,146.0-3,146.75 (abeam, down: two pairs of dark rails across the whole road); M 315.85 |
| 49,650-49,660 | double white | **solid** again from about 49,650 | solid | | L 3,147.0 (left view); M 317.0 |
| 49,660-49,670 | double white ends about 49,671 | solid | **broken** from about 49,664 | **stop line across the opposing lane**, about 49,667, from the double white to the right edge | L 3,148.0-3,148.25 (abeam); M 317.0 (about 7 m ahead: 49,676); C 2,744.0 |
| 49,670-49,712 | short lane dashes | solid | broken along the hatched merge with Sulby Glen Road (the hatching and the side road's give-way and triangle are beyond the edge) | Sulby give-way at the mapped mouth 49,697 (drawn) | L 3,148.5-3,151.0; M 318.0-319.5; C 2,745-2,746 |
| 49,712-49,760 | lane dashes | solid | solid | footbridge 49,747 | L 3,151-3,154; M 319.5-320.5 |

**What lap 0.40.11 draws** (the 2023 rows; renders `work/bungalow/render/b4011_*.png`): warning dashes to 49,600; double
white 49,600-49,649; stop line 49,606 (16 m early); lane dashes from 49,649 (the double white 22 m short, and no
opposing stop line); left edge none 49,619-49,672 (the films: broken to 49,650, then solid); right edge broken
49,550-49,600 (the 2025 films: solid), solid to 49,657, none 49,657-49,703 (the films: broken from 49,664 to 49,712).
**The rails on the road do not show at all**: `landmarks.py` lays them 4-5 cm over the road in the `tram_rail` look,
which is the road's own grey (0.35, 0.33, 0.32); at 49,634, 7-12 m from them, the render shows plain tarmac.

**The change** (rows in `data/paint_survey_additions.csv` tagged `[Bungalow T-104]`, film `video_lap360_2025`, the six
2023 rows they replace tagged `[before Bungalow T-104]`; switch `markings.bungalow_paint_t104`):
1. Double white 49,610-49,671 (SEEN L, M, C; ends +-5 m), warning dashes 49,600-49,610.
2. Stop line across the course's lane at 49,622 (SEEN L, M; ESTIMATED +-6 m) in place of 49,606.
3. Stop line across the opposing lane at 49,667 (SEEN L, M, C; +-6 m): new.
4. Left edge broken 49,619-49,650, solid 49,650-49,672 (SEEN L, M).
5. Right edge solid 49,550-49,664, broken 49,664-49,712 (SEEN L, M).
6. **The rails as flush paint** (switch `markings.tram_rail_grooves_t104`): each running rail of both mapped tracks
   drawn with its head between two thin dark lines (the flangeway groove, 40 mm, on the gauge side; the sealed joint,
   30 mm, on the field side), 8 mm over the road like every marking, not collidable, only on the carriageway. The
   road's mesh, heights and grip are not touched. SEEN L 3,146.25-3,146.75 (a crop beside the double white's 100 mm
   lines): each rail reads as a grey head between two dark lines, about 0.13-0.15 m in all. ESTIMATED: the widths and
   the darkness (`line_black`). (First tried as one 50 mm groove a rail: too faint beside the film.)

Not changed: the line, heights, width, camber, surface; the Sulby give-way (49,698, full width, as before); the
black-and-white kerb's end (49,606 in the data, 49,615 in L: within the survey's +-10 m). The station forecourt's
yellow box and lettering, the left lay-by and the hatched merge lie beyond the course's edge (a junction layout).

**Result (19 Dec, 18:36), section builds `bng_base` (the commit before, built from a clean tree), `bng_off` (both switches
false) and `bng_on`, 48.9-50.2 km (map stations, about 6 m after lap stations here):**
- Switch-off: `bng_off` byte-identical to `bng_base` in every file but the section's name (`build_info.yaml`, the title
  strip of `preview.png`) and `git_dirty`.
- Road unchanged: `track.obj` (RaceSurface and every other drivable mesh) byte-identical in `bng_on` and `bng_base`; so is
  `centreline.csv`; every non-paint object in `objects.csv` identical.
- Cost: paint 7,416 -> 7,855 triangles (+439), 8 -> 9 objects (+1, `Markings_004_line_black`, the rails' dark lines);
  nothing else grows. 4 rails, 1.9 m2 of dark line.
- `road_paint_items.csv`: the stop line 49,606 -> 49,622; a stop line at 49,667; the rails' lines at 49,649 and 49,652
  (section stations).
- `tools/film_survey.py merge --dry-run` against the 0.40.11 junction list: moved at all 0 in all three survey files.
- Renders beside the films: `work/bungalow/sheets/` (private). At 1920 px the rails read as faint dark lines at 2-15 m;
  further off they are under a pixel, as in the films' frames.

## 19 Dec, 18:55: build 0.40.12 (hedge faces, the far land's first part), not exported

Patch build, so this section stands for a review. Built 17:31 to 18:35 at `1612db9`, checks and renders to 18:46;
backed up to `out/backup/build_lap_v0.40.12`. Full record: `docs/changes/CHANGES_v0.40.12.md`. No game run.

- **Counts (MEASURED, `out/logs/build_v0.40.12/compare.log`):** no marked line. Worst view 1,030,439 to 1,030,799
  triangles (+360, the sea's curve), 734 objects; hedge triangles 476,372 near and 128,188 far, as 0.40.11; leaf
  overdraw, collision, AI lap, piers, signs, edges on tarmac all unchanged; film check 97.19 % over all 12,150
  station-sides, none fixed, none lost; height misses 24, runs 22.
- **The far fill** (`horizon.log`): 5,173 fill nodes raised to their ground (median 20.8 m), none above the near
  ground, no cell over its limit; the sea's curve drops 93.5 m at 40 km offshore.
- **Renders (SEEN, offline, not the game's light):** the hedges at 9,590 R, 23,900 L and 33,300 are a little brighter
  and greener than in 0.40.11 (mean colour of the 9,590 view 82/99/80 to 86/104/82). The sunlit hedge at 9,590 R is a
  strong yellow-green in both builds: the first place to look for lime in the game. From Kate's (54,500) 0.3 % of the
  view changed, all in the sea's band; the far coast sits on the sea.
- **Found, not new:** at 57,000 the long-grass cards on both verges end in hard upright rectangles (to T-012).
- **No change to the road's paint, surface or line** in this build.

## 19 Dec, 18:56: T-105 slice 3, race-week dressing and Governor's island (section builds only, no game run)

Full record: `docs/race-dressing.md` "Slice 3" and `docs/corner-planting.md` (Governor's). No change to the road
paint, the road surface or the line. RaceSurface and every Road object are byte-identical in all 16 section builds.

- **Bridge parapets stop at a junction mouth** (`scenery.bridge_parapet_mouth_cut`, its own commit, before the
  dressing). A map bridge's parapet is split where a road leaves the course on its side, and a piece under 2 rows is
  dropped. Parapets with explicit `runs` or a `flare` are left as they were (Ballaugh, Kirk Michael, Sulby): their
  section builds are byte-identical with the switch on.
  - The lap-wide cuts, each checked in a film frame:
    - Milntown, Glen Auldyn Road, 36,886-36,897 R (the fault): walls_on_pad and feet_on_pad rows 2 -> 0.
    - Greeba, Mill Road, 10,576-10,577 R: 2023 217.3-218.2 s.
    - Quarterbridge, 1,950-1,957 L: 54.4-55.3 s.
    - Union Mills, 4,174-4,177 R: 110.5-111.1 s.
  - Side effect: the parapet's banner boards are split again around the cut, so at Quarterbridge the brand slots
    change.
- **Governor's, SEEN 2023 1,241.8-1,242.4 s and Harrison 2025 1,028.3 s:** the pillar is a round whitewashed rubble
  drum, no longer the 16-sided render drum that read as a square. The blue padded block now has rolled edges, and the
  white oval with ARAI faces the riders, 1.8 m clear of the drum: as near as the island's 2.5 m clearing allows. A
  low rubble stub stands between the drum and the block. Against the pillar would need the road lane to cut
  `road.islands` `clear_margin_m` to 0.3, or to keep the block's materials. The film's "tyre stacks" are the sack ring
  (slice 2).
- **Added, every piece behind `race_day.slice3.*`, SEEN film and time on each:**
  - the sentry box at 59,806 L;
  - the Bungalow's far bales at 49,627 R;
  - Sulby's yard mouth, 31,647-31,660 L;
  - St Ninian's air fence, 395-430 R;
  - Barregarrow's white blocks, 20,880-20,900 R;
  - 5 audit mouth closures;
  - 7 pads round objects;
  - 5 scaffold stands, unpeopled.
- **Corrected from the frames:**
  - The audit's Black Dub run is on the right, and is already drawn.
  - Windy Corner's air fence starts at the shelter, as surveyed; the 2025 start is rejected.
  - The Bedstead footbridge was already drawn.
- **Proofs:**
  - With every switch off, 16 sections are byte-identical in every game file.
  - 0 life triangles in any section.
  - pad_on_road is unchanged.
  - No new object stands on the course's tarmac. The mouth closures stand across the side road's own tarmac, as the
    film shows them, with their feet within +0.01 to +0.07 m of it.
  - The worst view is the start: 351,944 triangles (+2.4 %).
  - Nothing was added between 2,000 and 2,500 m.
- **Side effect to check:** in section 15.6-16.0 km a 37-face patch of the bank at about 15,799 L changes from turf to
  mossy rock face with slice 3 on. The geometry is the same, and switching slice 3 off restores it. The only slice-3
  piece there is the telegraph pole's pad at 15,790 L.
- **To check on the next lap:**
  - Glen Auldyn Road's mouth is open.
  - Governor's nose reads like the film.
  - The start straight's stands do not fall in the pit rows.
  - Every walls_on_pad and feet_on_pad row for this slice is a mouth closure.


## 19 Dec, 19:03: T-110 the Bungalow as a junction, read from the same four films and the map (before the change)

Why: Chris's priority 1 (real junctions). At the Bungalow 0.40.13 draws the course's own paint over the tram crossing
(T-104) but grass from the right edge line outwards, the map's 7 m service mouth at 49,575 R and a 7 m rule ribbon for
Sulby Glen Road at 49,697 R. The films show a station forecourt, a merging arm round a kerbed grass island and a tarmac
strip on the left. The course's own line, heights, width, camber, surface and grip are not changed: everything below
lies beyond the course's edges, on a junction layout's pad that meets the edge flush (`pipeline/junction_layouts.py`).

Films (lap stations, map-aligned): 360 lap 2025 3,142-3,152 s (yaw 84 = 45 degrees right of forward, -16 = 55 left,
129 = right and down), Mountain 2025 312-320 s, car 2022 2,739-2,747 s, 2023 onboard 1,026.7-1,031 s. MAP: OSM extract
(Overture) of 17 Dec: the forecourt's parking polygon, the station lane, the grass island, Sulby Glen Road, the rails.

| Where | SEEN | MAP | Drawn (ESTIMATED where not seen) |
| --- | --- | --- | --- |
| 49,550-49,600 R | 360 3,142-3,143 s: tarmac 8-10 m beyond the solid edge line to grass with black bales and blue sheeting; 2023 1,026.7-1,029.3 s "wide tarmac apron"; car 2022 2,740-2,746 s "wide apron" | the station lane 7-8 m out (49,573-49,596), the 49,575 service way (3.5 m, its first 10 m on the apron) | apron from the course's edge to 10-11 m out, eased in from 2.5 m at 49,548 to 4.8 m at 49,566 and 10 m at 49,575 (so the 2022 survey's wire fence stub at 49,564-49,568 stays on grass); the 49,575 service way taken into it (its ribbon not also laid) |
| 49,596-49,650 R | 360 3,144-3,146 s: the forecourt wide to the blue fencing in front of the station; a yellow box with criss-cross lines over the rails, "AHEAD ONLY" with an arrow on the lane, a white line along the lane's far side | parking polygon 49,596-49,637, 9-17 m out; station 49,638-49,648, 31-47 m out; railway land and platforms 12-32 m out | forecourt to 17-18 m out at 49,600-49,632, to the station's palisade (29 m) at 49,634-49,648, clear of the stone hut (49,618-49,623, 24-28 m); its own white line along the parking's edge (9-12 m out); the yellow box (TSRGD 1043) over both tracks 4.5-11.5 m out, 49,632-49,650. The lettering and arrow are not drawn (layouts paint lines only) |
| 49,651-49,683 R | 360 3,147-3,148 s (yaw 84): a grass island with a black-and-white painted kerb, cones and the signal post on it | grass polygon 49,651.9-49,683, 6-42 m out | kerbed island, grass top, black-and-white kerb, cut out of the pad |
| 49,639-49,671 R, beyond the island | 360 3,147 s: the lane runs on to the station's apron behind the island | service way 49,639 (8 m out) to Sulby Glen Road at 49,671 (49 m out) | a 6 m lane on the pad round the island's far side |
| 49,662-49,690 R | 360 3,148 s (yaw 84), M 317-318 s: white diagonal hatching between the course's broken edge and the island, a solid white line round it | | hatched area (TSRGD 1040) between the course's edge and the island, its outline solid, stripes 2 m apart |
| 49,690-49,700 R | 360 3,150 s (yaw 84): the Sulby give-way pair across its mouth at an acute angle to the course, the give-way triangle beyond it, its centre line | Sulby Glen Road (primary) meets at 49,697; give-way node 5.2 m along it | arm 7.3 m wide, give-way at 5.5 m, triangle, centre line; held level with the course 35 m, then the ground model at no more than 5 % |
| 49,648-49,718 L | 360 3,146-3,152 s (yaw -16): a tarmac strip 2-3 m wide beyond the solid left edge line, grass behind it, a yellow marker on it; the rails cross it on a panel up to the tram gates | footway and fence 12-17 m out | strip to 5.3 m from the centre line (2 m beyond the edge line), tapering at both ends, kept inside the edge lane's wire fence at 5.5 m |

Drivable or fenced (the coordinator's question): the forecourt, the island lane, the Sulby arm and the left strip are
drivable tarmac flush with the course (the films show them open; the race-week blocks and bales on the forecourt are
the objects lane's, `config/dressing.yaml` T-105). The island is kerbed (0.12 m) as the films show it.

Not this lane's (briefs in the report): the tram's ballast bed and rails drawn by `pipeline/landmarks.py` `_tramway`
cross the forecourt as on open ground (ballast 4 cm and rails 10 cm over the ground, now under a pad held 0.25 m
above it); the signals at 49,622 L, 49,655 L and 49,660 R; the blocks and bales; the railway board at 49,625 R.

Switch: `config/course.yaml` `scenery.bungalow_layout_t110` (false = the Bungalow of 0.40.13).

Ground under the forecourt (found while building, 19:15): `corridor.ground_shapes` (config/course.yaml, 49,380-49,600 R,
a 0.23 m bank with a 25 m fade) is applied after the corridor's blend and laid its bank over the layout's level, so the
forecourt pad lay up to 1.5-2 m under the verge. `pipeline/build_track.py` now lays the layout's level again where the
profile moved a vertex beyond the edge; with no layout there Z is the profile's bit for bit (the switch-off build is
byte-identical). The course's own vertices are never touched.

### Result (19 Dec, 19:27; section builds 48.9-50.2 km, lap stations)

- Switch off: `track.obj` and `scenery.obj` byte-identical with the base (md5 ce206b5a..., 662dd63e...).
- Switch on: the six RaceSurface objects hash the same (4cdfabc767da, 5,200 faces, none gone or new). Only the verge
  chunks VergeL/R 003-004 differ (571 faces re-heighted, none inside the course's edges). Markings 7,373 to 7,975: 136
  gone (the map's Sulby ribbon paint, 49,694-49,713), 738 new, none on the course.
- Layout: pad 3,260 m2 (1,555 triangles), 172 paint pieces (hatch 18, box 15), island painted kerb 101 m, skirt 550 m,
  tram rails 127 m. `pad_on_road` 0 objects. `walls_on_pad` 2 (both the railway board landmark at 49,624-49,626 R, the
  objects lane's; base had 1, the wire fence at 49,578 now cleared).
- 180-degree view (tools/view_budget.py's count): 49,560 121 to 128 objects, 104,949 to 109,029 triangles; 49,650
  100 to 106 objects, 101,507 to 104,848 triangles. Well inside the budget.
- Sheets `work/bungalow/sheets/t110_{49600,49634,49650,49680,49667_left}.jpg` (private). 49,634 and 49,650: the
  forecourt, the yellow box and the island with its black-and-white kerb read as the 360 film. 49,680: the hatching
  and the Sulby mouth read as the film's ghost island. 49,667 left: the strip reads, a little wider than the film's.

## 19 Dec, 20:10: build 0.40.13 (far houses, film anchors slice 2, hedge bush shapes, the Bungalow's paint), not exported

Patch build, so this section stands for a review. Built 18:56 to 19:56 at `6f48f56`, checks and renders to 20:08;
backed up to `out/backup/build_lap_v0.40.13`. Full record: `docs/changes/CHANGES_v0.40.13.md`. No game run.

- **Counts (MEASURED, `out/logs/build_v0.40.13/compare.log`):** worst view 1,030,799 to 1,032,005 triangles, 733
  objects; near hedge triangles 476,372 to 582,168 (+22.2 %, forecast 22 %), far 128,188; collision triangles 221,096
  to 218,028 (hedge outlines drawn in); alpha unchanged (59,700 m 17.33); film check 97.19 to 97.24 % over all 12,150
  station-sides, height misses 24 to 21, runs 22 to 20; AI lap unchanged.
- **Marked lines, traced:** piers 284 to 276, film piers 24 to 23, gates 55 to 54. Every one that moved or went is in
  28,100-29,520 m, the stretch slice 2's anchors at 28,581 and 29,568 re-placed (lists of both laps compared). The
  lone pair of 0.40.10 at 28,706 R is gone. Not yet checked against the films: the gate at 28,332 R and single piers
  at 28,317 R, 28,578 L and 29,520 L, all gone.
- **Fault found:** the low rendered garden wall at 30,460 R (film row "low pale rendered garden wall by pavement")
  is no longer built and its pier pair at 30,477 R stands alone. Five other station-sides left "agree" because film
  rows moved onto them (3,860 R, 4,250 L filling-station fence, 4,290 R, 28,570 L, 29,450 L). To T-108.
- **Renders (SEEN, offline):** bush shapes show on the lap as on the sections: rounded bushes above, upright dark joins
  below that read as panels within 5 m. The Bungalow's double white runs over the crossing; the rails' lines do not
  show from 10 m. The Nook at 59,480 and 59,530 is as lap 0.40.11 but for the hedge faces: slice 2's 17 m move of the
  Harrison rows changed nothing visible there. Milntown's mouth is still walled (fixed in 0.40.14).
- **Road paint changed in this build:** the Bungalow only; reason in the section "19 Dec, 18:24" above.

## 19 Dec, 20:08: Sulby crossroads and the Bungalow's objects (T-103), section builds only, no game run

Section builds only (30.3-31.3 km and 48.9-50.2 km), no game run, no lap build, no export. No change to the road
paint, surface, line, heights, camber or grip: with every T-103 switch on, `track.obj` keeps every vertex and face;
only vertex colours of contact darkening differ on the verges and pads where walls, the fence, the board and the
blocks moved or went (Sulby 152, Bungalow 35). Switches off: both files byte-identical with the base builds.

- Sulby crossroads (`docs/landmarks/sulby-crossroads.md`): the spired church is Sulby Methodist (the review's "St
  Stephen's" is the white chapel at 31,166). Built on its map outline with tower, broached spire, lancets and porch;
  its lawn cleared of trees so the spire stands clear (SEEN 2022 car 1,767.9-1,770.8 s, 2023 625.9-626.7 s, 360 lap
  2,021.0-2,024.0 s, Harrison 512.2-512.8 s). The corner house grey under a steep dark roof; the pink-awning shop of
  2022-23 is gone by 2025 and is not drawn. The two "lone piers" were a mapped wall drawn as rubble and the rule's
  junction return: both gone, a low white wall drawn (2022 car 1,769.2 s).
- The Bungalow (`docs/landmarks/bungalow.md`): the riders' crossing signal at the stop line 49,622 L with its heads one
  above the other and the cross between (was side by side at 49,640 L); two signals for the other way at 49,655 L and
  49,660 R. With T-110's forecourt: no tram fence, ballast or rails on the pad; the railway board on the grass; the
  blue blocks across the station's front with open tarmac before them (2023 1,027.4-1,028.4 s); race runs and pieces
  stand on the pads' own height lap-wide.
- What the next lap build must show: the spire above the trees from 30,860 on and the church at 1,769.2 s as the car
  film; no rubble stubs at the near right corner; at the Bungalow an open crossing, the stacked signal at the stop line,
  the blue blocks set back across the station front.

## 19 Dec, 19:47: T-012 verges and ground cover at the feet of hedges, banks and walls (section builds only, no game run)

No change to the road paint, the road surface or the driving line: `track.obj` byte-identical to the base on nine
section builds with the switches on; the collision set (CollTarget/HATTarget instances) has the same names and the same
face geometry. With both switches off, `scenery.obj`, `track.obj` and `lod1.obj` are byte-identical (= lap 0.40.12/13).
Survey (`data/verge_survey.csv`, 560 rows, SEEN: 2023 onboard every 250 m, Harrison 2025 every 500 m): long grass
0.3-1 m with fern in the glens at the rural hedge and bank feet; nothing in the villages; no umbellifers in race
fortnight (the white is hawthorn); Laurel Bank is ivy and moss over rock, not fern. Added (`scenery.verge_foot`, on): a
strip of grass and fern cards at the feet (kind NearTufts, 16,318 cards over nine sections, 0 inside the clearance, 0 on
a pavement, junction, mouth or sign row; nothing in 2,000-2,500 or on the Mountain) and fern over the bank faces at
15,230-15,440 L and 59,590-59,720 L. Changed (`rough_verges_survey.lush.sward.ragged`, on): the long-grass sward at
57,000 lowered to 0.6 (SEEN 0.5 m) with wandering heights and tapered ends, so it no longer reads as a line of boards.
Alpha: the strip +0.0-0.25 screens; the fern banks +1.6-2.2 screens at 15,250-15,400 and 59,610-59,700; Governor's
59,850 and Braddan 2,250 unchanged. Busiest-view objects unchanged; lap about +160k triangles (ESTIMATED). Offline: the
fern banks, 13,450 L, 18,500 R, 2,560 L and 57,000 L changed toward the films; 33,300 R, 9,050 R, 26,750 L, 9,590 R
unchanged (the hedge stands at the kerb, no room). Details: `docs/verges.md`. **To check in the game:** the fern banks
at Glen Helen and the Nook (colour, see-through cards), the grass at 18,500 R and 57,000 at speed, no lime by sunlit hedges.

## 19 Dec, 20:19: T-012, the Nook lane's fern bank thinned for frame rate (section builds only, no game run)

59,700 is the lap's highest leaf overdraw (17.38 screens in the lap, the build check allows 17.51); the full fern bank
at 59,590-59,720 L added +1.97 / +1.79 screens at 59,610 / 59,700. Each fern bank now has its own `enabled` and numbers.
The Nook's is two rows of smaller fronds every 1.2 m, all fern, with no foot strip under them (`replace_strip`): +0.24 /
+0.23 / +0.19 at 59,610 / 59,650 / 59,700, 59,850 +0.02 (section 59.3-59.95). It reads as faint fronds over the lower
bank, not the film's full cover (SEEN 2023 1231.8-1234.4 s). Glen Helen and the eight other sections byte-identical to
the first T-012 result; `track.obj` and the collision set unchanged.

## 19 Dec, 20:12: T-071 fourth part, Governor's Bridge read again in three films (before the change)

Films: 2023 onboard (`video_2023`) 1,240.6-1,243.2 s at full resolution, 2022 car film (`video_car2022`, open roads,
April) 3,245.5-3,256.0 s, Harrison 2025 1,028.3 s. Frames and sheets in `work/governors_4/f/` (private). Reasons for
the changes of the fourth part, written before them; nothing here changes the course's own paint, surface or line.

- **The pillar island and the padded block.** 2023 1,241.0-1,241.8 s: the whitewashed rubble drum on the island's
  black-and-white kerb, a short white rubble stub, then the blue Arai block wrapping the end of the rubble wall that
  carries the boards along the nose's in-leg side (1,242.8 s: that wall with the boards on it, seen across the island).
  The block's near end is about 0.4-0.6 m beyond the drum's face, about 1.2-1.4 m from the drum's centre (ESTIMATED from
  the drum's 1.5 m). The model's island clearing (`road.islands`, radius 1.5 + margin 1.0 = 2.5 m, kinds RaceDay and
  Crowds) leaves out any race-day face nearer than 2.5 m: it keeps the block 3 m off and, as built, cuts 22 faces of the
  block's own ARAI print, whose face stands 2.48-2.52 m from the pillar (section g4_base). A smaller margin (0.3, 1.8 m)
  would still cut the block where the film has it, so the block's two looks (`board_blue`, and the print's
  `score_white`) are kept by the clearing instead, as `island_bales` are. Nothing else race-day lies within 2.5 m of
  the pillar on the section or on lap 0.40.12.
- **The ring's own markings: none, confirmed.** 2022 car film 3,247.0-3,251.5 s (the car goes round the ring and back
  up the A18) and 2023 1,241.0-1,241.8 s: no paint on the circulating carriageway, no arrows, no disc. The centre is a
  raised island (setts, a black-and-white kerb, red brick, keep-left and white bollards), not a painted disc: Chris's
  "painted white discs" (18 Dec) are the mini roundabouts (Signpost, the top of the Dip), not this one. Nothing drawn.
- **Governor's Road's entry.** 2022 car film 3,250.5-3,252.0 s (a car waiting to enter): one row of long broken white
  dashes along the ring's edge, as at the A18 (third part), not the double line of diagram 1003 the layout drew; the
  splitter island before it is pale and paved, not grass (with the keep-left bollard on its nose, 3,250.0 s). 2023
  1,241.4-1,241.8 s: the same pale patch beside the yellow barriers at that side of the ring (the dashes not resolved
  at that distance). So: one row of 0.9 m dashes with 0.6 m gaps (the A18's), and the island paved. The triangle stays
  ESTIMATED (behind the waiting car; not seen).
- **The A18 at the ring.** 2022 car film 3,245.5-3,247.0 s and 2023 1,240.5-1,241.2 s: the A18's two lanes run straight
  into the ring between the white nose (137 degrees from the course-to-island bearing) and the A18's east kerb, which
  meets the ring's edge where the give-way dashes end (104 degrees, third part). On this build the A18's mapped line
  bends into the course from 59,822 m, so its east kerb reaches the ring at 145 degrees, about 9.7 m round from 104
  (grass between, behind 5 m of the course's paved mouth). Change: the A18's tarmac widened on its east side, a straight
  kerb and its footway from where the mapped kerb bends (its node at 59,820) to the ring at 104 degrees; cut at the
  ring's outline and at the course's edge (the course is not touched). ESTIMATED: the kerb's line between the two
  ends.
- **Still open (not changed):** the hedge at 59,985-59,999 L stands on the rule mouth of Glencrutchery Road at the mini
  roundabout on laps 0.40.12 and 0.40.13 (`chk_walls_on_pad`: `Hedges_240_hedge` 127 vertices, up to 1.25 m above the
  tarmac). 2023 1,249.5-1,252.5 s: the left hedge runs unbroken up the Dip to the corner where the road opens at the top.
  The rule mouth (21 m, a trunk's) reaches back into the hedge; trimming it moves the rule give-way line there, which is
  the course's paint (frozen at that mouth by `course_contact: false`), so it is left for its own change.

## 19 Dec, 20:39: T-071 fourth part, what was built (section build 59,300-59,950, not driven)

- Pillar island: `keep_looks` keeps the blue block and its print through the clearing (RaceDay faces removed 35 -> 13).
  The block still stands about 2.5 m from the pillar: its move is the objects lane's (`pad3` in config/landmarks.yaml).
- Ring: no paint drawn (two films agree there is none).
- Governor's Road entry: one row of dashes and a paved splitter (`governors_entry_seen`).
- A18 at the ring: the east-side tarmac (`governors_a18_mouth`) stops 1.9 m short of the stone wall the build has at the
  ring's north-east, so its kerb meets the ring at about 125 degrees, not the films' 104: the wall stands where the
  films show the A18's footway. Course paint, RaceSurface and the course's mouth rows unchanged; the course's verge is
  paved where the new tarmac meets it (59,836-59,847 L).
- Glencrutchery's rule mouth at 59,985-59,999 L still cuts through the hedge (laps 0.40.12 and 0.40.13): not changed.
  Trimming it moves the course's rule give-way line there, which is frozen; left for the edge lane.

## 19 Dec, 20:57: film anchors slice 3 (T-108), section builds only, no game run

Branch `film-anchors-3`. Full record: `docs/film-anchors-applied.md` "Slice 3". No lap build, no export, no game run.
- Two twice-read 2023 anchors: Ballacaley Road's mouth 619.17 s = 30,462 (was +5 m) and the Bungalow's rails
  1028.60 s = 49,644 (was -35 m). Rows re-placed; keyed entries as ledger pass 5 (`film_rekey.py undo` restores).
- **Road paint: unchanged.** Every 2023 paint row the anchors would move (61) is kept at its 0.40.13 station
  (`hand@`), so the Bungalow's T-104 paint and all other paint stand as the base. The road surface and line are
  unchanged (RaceSurface identical in four section builds).
- The Bungalow's 2023 roadside and race-day rows (49,500-49,760) are kept where T-103/T-104/T-105/T-110 fitted them.
- Lap 0.40.13's "lost wall at 30,460 R" was no loss: the films end the garden wall before Ballacaley Road; the lone
  pier pair at 30,477 R came from the lane's mouth misread as a drive (fixed).
- What the next lap build must show: no lone pier pair at 30,473-30,477 R; gates 28,319 R and 28,409 L as on the
  sections; film check within 0.1 point of 0.40.13 (97.24 %); the Bungalow's objects, paint and film-check verdicts
  as 0.40.13; `merge --dry-run` 0 rows.

## 19 Dec, 21:21: build 0.40.14 (patch on 0.40.13), lap build and checks only, no game run

Dressing slice 3 (T-105) and the Bungalow as a junction (T-110). Not exported. Full record:
`docs/changes/CHANGES_v0.40.14.md`.
- **Road surface, line and paint:** all 401 RaceSurface objects are vertex for vertex those of 0.40.13. The only new
  paint is the Bungalow layout's (forecourt edge line, yellow box, hatched triangle, Sulby Glen Road's give-way): SEEN
  in the 2023 and 2025 films, reason in `docs/junctions/bungalow.md`.
- Milntown's mouth at 36,886-36,897 R is open (SEEN, render 36,862); the wall no longer stands on the tarmac. The film
  check now wants the yellow pedestrian barriers the film shows across it (36,890 R): to dressing slice 4.
- **Fault, the Bungalow's left strip 49,690-49,720 L:** its tarmac replaces the low grass and heather bank the films
  show, and a second fence stands 2.2 m from the edge in front of the one at 10.6 m. Two station-sides left "agree".
  Road lane, with the "AHEAD ONLY" lettering.
- Until 0.40.15 (T-103): blue blocks and the tramway's fence cross the new forecourt, and the railway board stands on
  its tarmac (49,618-49,620 R).
- **Not new, first seen now:** the air fence at 59,854 L has holes showing hedge, in laps 0.40.11, 0.40.13 and 0.40.14
  alike, larger since the bush shapes. ESTIMATED cause: bushes proud of the fence's face. To dressing slice 4.
- Numbers: worst view 1,033,973 triangles / 734 objects; alpha unchanged (59,700 m 17.33 screens); film check 97.23 %.

## 19 Dec, 21:27: T-012 part 2, a grass skirt at the hedge's foot by the kerb and a continuous band (section builds only, no game run)

No road paint, surface or line changed. Two switches, both on (`scenery.verge_foot.skirt` and `.band`; false = lap
0.40.15). The skirt puts long-grass cards on the lower face of a hedge or hedge bank that stands at the kerb, never nearer
the road than the face, where the June films show growth there. It lands at 33,200-33,900 R (269 m) in the nine study
sections; elsewhere our hedges stand 1-2 m off the edge, behind footways, or the film shows bare earth (9,050 R). The
band fills SEEN long-grass verges at least 1 m wide with wider cards (18,500 R, 2,508-3,129, 56,600-57,400, 9,620-9,890).
Its sod ground strip barely shows and costs +7 objects in the 18,500 view, so it ships off. Alpha rises: 33,300 +0.122,
18,500 +0.284, 18,600 +0.070, 56,800 +0.068, all else at most +0.004 (59,610-59,850 and 13,500-13,850 at most +0.004).
`track.obj` and the collision set unchanged; switches off byte-identical. Detail: `docs/verges.md`, part 2.

## 19 Dec, 21:52, T-061 (junctions-road): the Bungalow's left strip, "AHEAD ONLY", Parliament Square's stop line (reason for a road paint change; section builds only, not exported)

**1. The Bungalow's left strip (lap 49,644-49,716 L; fault of lap 0.40.14).** Cause: T-110's strip made mouth rows on the
course's left (junction_layouts contact_rows), so the film survey's bank (2022 car row 49,659-51,490 L, "low grass/heather
bank 1-1.5 m") was not drawn there, the cells were neither lined nor surveyed, and `scenery._roadside` filled them from the
old roadside log (49,600-50,000 L "fence posts") at the Mountain's `edge_to_boundary_m` 2.2 m: the fence at 2.2 m beside
the mapped fence at 10.6 m. The layout's level also flattened 17 m of hillside behind the 2 m strip (shoulder 3 + fade
14 m). Films: SEEN 2025 360 lap 3,149.0 s (yaw 20, the strip ahead narrowing into the edge line where the road bends
left), 3,150.5-3,152.5 s (yaw -40, abeam: wide with its yellow marker at about 49,700, about 1-1.5 m at 49,706, a 0.5 m
margin at 49,719-49,725, a grass bank about 1 m rising behind it from about 49,700, one post-and-wire fence 8-12 m back);
2022 car film 2,746 s (the strip narrowing ahead, the bank behind, no fence near it). Change (switch
`scenery.bungalow_left_strip_t061`, false = lap 0.40.14): the strip's outer edge narrows from 1.8 m at 49,696 to nothing by
49,716 (was held to 2.2 m to 49,712, ending at 49,720; ESTIMATED +-0.5 m across, +-5 m along); the strip makes no mouth
(`course_contact: false`); new `edges_behind: true`: the survey's edges stand behind the strip (scenery.island_edge_pull,
also for cut slopes: one line in scenery.py) and the ground is held only under the strip and 1 m beyond. Result (section
48.9-50.2 km against the same section at b2a2a57): the 2.2 m fence gone (no doubles on the left), the bank back at
1.8-2.0 m beyond the course's edge at 49,690-49,700 and 0.5-0.8 m from 49,710, the film check's three lost station-sides
at 49,690-49,710 L agree again (wrong 5 -> 2 in the section). No course paint, line, height, width, camber or surface
changed: the six RaceSurface objects identical, vertex for vertex.

**2. "AHEAD ONLY" and its arrow on the Bungalow's forecourt: read, not drawn.** SEEN 2025 360 lap 3,145.0-3,145.5 s
(yaw 84-92): two words, AHEAD then ONLY, and one straight-ahead arrow, in the forecourt's lane between the course's right
edge line and the forecourt's own line, read by forecourt traffic heading towards the yellow box (the course's direction
of travel); the arrow's tip at the box, AHEAD behind the arrow, ONLY behind AHEAD. Not drawn: only the 360 film shows it
(the Mountain film 2025 has it under race barriers, the 2022 and 2023 films do not look that way), and its ground
projection is not consistent enough to place it within 2 m: two readings gave the arrow 0.8-1.1 m long (TSRGD 4-6 m) and
the camera height 1.7-2.2 m. A photo from the forecourt (or Street View down the lane) showing the arrow's and words'
lengths and their distance from the box's near edge would settle it. The lap has carriageway lettering (markings.text,
FONT) and layouts have arrows (`marks`), so drawing it later is data, not code; FONT lacks H, D, N and Y.

**3. Parliament Square: the course's signal stop line (new paint).** SEEN 2022 car film 2,169.5 s (a line across our lane
from the left kerb to the centre line, level with the left signal pole, about 8 m ahead; the survey's row 38,140 high),
2023 onboard 774.5 s (the same line at the signal, with the same short diagonal from its centre-line end back towards
the lane line) and 2025 360 lap 2,458 s (ahead) and 2,463-2,470 s (the car stood at it, the line beside its front wheel;
map point 2,472.2 s = 38,144). The "white rectangle" of 18 Dec is this line and its diagonal, plus a detector-loop
outline in the lane before it (2025 360 2,458 s: thin pale lines, a rectangle with a diagonal slot: cut and sealed
tarmac, not paint; not drawn). No studs and no zig-zags on the course in any of the three films. Change (switch
`markings.parliament_stop_line_t061`, false = the paint of 0.40.14): one 0.2 m stop line (TSRGD 1001, width ESTIMATED)
across the course's lane at lap 38,140, the row appended to data/road_paint_survey.csv and data/paint_survey_additions.csv
("[car2022 paint] [T-061 stop line]"). The diagonal is not drawn (its form is not resolved). Section 37.6-38.6 km: +4
faces in Markings, RaceSurface identical. Black-and-white kerbs (scenery.junction_bw_kerbs): the 2025 360 lap shows them
on both sides at the signals as drawn; the ends were not re-measured closer than the 18 Dec +-8 m, so not changed.

## 19 Dec, 21:49: race-week dressing slice 4 (T-105), section builds only, no game run

Branch `race-dressing-4`. Full record: `docs/race-dressing.md` "Slice 4". No lap build, no export, no game run.
- **Road paint, road surface and line: unchanged.** RaceSurface identical on and off in every section built
  (Governor's, the Bungalow, St Ninian's, Union Mills, Kirk Michael, Milntown). `track.obj` differs only in the baked
  contact shade of verges and terrain beside the moved race pieces (Governor's 59,8xx L, the Bungalow's forecourt,
  St Ninian's 395-430 R).
- With every slice 4 switch off, five section builds are byte-identical to the base (scenery, track, rf2 files).
- Nothing new on the course's tarmac. The Governor's closure now stands on the A18's tarmac at its own height
  (feet median -0.13 m before, -0.02 m now); Milntown's new closure stands on Glen Auldyn Road's mouth (+-0.02 m).

## 19 Dec, 22:44: build 0.40.15 (patch on 0.40.14), lap build and checks only, no game run

Sulby crossroads and the Bungalow's objects (T-103), verges part 1 (T-012), Governor's part 4 (T-071), film anchors
slice 3 (T-108). Not exported. Full record: `docs/changes/CHANGES_v0.40.15.md`.
- **Road surface, line and paint: unchanged** (no road change was merged into this build).
- Sulby Methodist's spire shows above the trees from 30,860 (SEEN, render); the Bungalow's crossing and forecourt are
  clear with three signals and the blocks behind the apron (SEEN, renders 49,606 and 49,639).
- The film check loses 49,590-49,620 R: its rows expect the blue blocks at the road's edge; the frames and the build
  have them across the apron. A reading of the check (T-069), not a fault.
- Piers 276 to 273, none lone. The pier that went at 30,744 R is not yet checked against the films (T-108).
- Leaf overdraw +0.18 to +0.22 screens at 13,500, 13,850 and 59,700 m from the verge cards; 59,700 m is 17.55, the
  lap's highest. First switches if the fps run is short there: `scenery.verge_foot`, the Nook's `fern_banks` entry.
- **The holed air fence at Governor's is still there** (about 59,860-59,875 L): hedge through its face. The fence
  slice 4 removed is a different one (the island's, 59,796-59,824 L). Read again on 0.40.16.

## 19 Dec, 22:49: T-091 sixth part, the hedge's lower face without panels (section builds only, no game run)

No road paint, surface or line changed (`track.obj` byte-identical on seven sections). One switch, on
(`scenery.hedges_r4.lower_face`; false = this part's base, 9cc5e48). MEASURED causes of the panels within 5-15 m: the
foot-to-bulge quad one upright plane 2 m wide; normals and tones split at every 2 m point by the fifth part's bush choice;
normals leaning to the sky, so each plane showed one grey sky sheen at the driver's grazing angle; and the sprays' solid
lower edge drawn as a straight shelf. Now the bulge at 1 m points drawn in by a 0-0.22 m relief, one normal and colour per
point turned out of the sky, the sprays split with their tips hanging at the lower edge (back faces dropped, so their
triangles stay). Straight vertical edges in the close views 5-15 -> 0, saturation 0.33-0.38 -> 0.44-0.50. Hedge triangles
+6-11 % a section (lap about +52,000, +9 %); alpha within +0.074 (32,850), 0.000 at 2,000-2,500, 13,500-13,850 and the
Nook. To check on the drive: 33,300 R, 18,450 R, 9,050-9,600 R at speed and for lime; the sod bank's dark triangles at the
foot at Kerrowmoar are left. Detail: `docs/hedges.md`, "Round 4, sixth part".

## 19 Dec, 22:44: the Conker Fields' left kerb and edge paint (T-111), section build only, no game run

Branch `conker-fields`. Full record: `docs/landmarks/k-tree.md`. No lap build, no export, no game run. **Road line,
width, heights, camber and surface: unchanged** (RaceSurface's 5,200 faces vertex for vertex identical, section
35.3-36.6 km; `track.obj` byte-identical).

- **Kerb (reason: two films, new reading).** The left kerb is painted black and white on the stone, top and face, at
  35,685-35,790 (SEEN 2022 car film, April, 2,022.0-2,026.5 s close up; 2023 onboard 724.9-726.4 s) and 35,862-35,920
  (SEEN 2023 727.9-728.9 s; faint traces only in April 2022, 2,032.5 s). It is plain at 35,790-35,862 (both films).
  0.40.16 drew it as a flat band on the tarmac over 35,700-35,850 (`data/road_markings.csv`, Harrison, +-150 m).
  Change: kerb-form rows T111A-C appended to `data/kerb_form_survey.csv` (raised 0.12 m, T-109's way; none between);
  switch `scenery.raised_kerbs_t109.row_switches.T111`, false = the kerb of 0.40.16.
- **Edge paint (reason: the same frames).** The 2023 paint-survey rows' "thick dashes at the kerb", 35,660-35,810 and
  35,861-35,920 L, are those kerb blocks, not a line on the tarmac. The 2022 frames show no line beside the kerb there.
  This is the misreading T-101 fixed under yellow lines. Change: two rows tagged `[T-111 kerb]` appended to
  `data/road_paint_survey.csv` (edge none, 35,680-35,800 and 35,862-35,920 L); switch `markings.conker_kerb_t111`,
  false = the paint of 0.40.16. The 2023 solid edge line at 35,810-35,861 L is kept.
- With every T-111 switch off, the section build is byte-identical to the base (only `build_info.yaml`'s git flag
  differs).

## 19 Dec, 23:32: photo textures off the road (T-113), offline renders only, no game run

Branch `photo-textures`. Full record: `docs/photo-textures.md`. No lap build, no export, no game run.
- **Road surface and road paint: unchanged.** No item touches a road material, the tarmac or paint grains, or the
  road's PBR maps (tests/test_photo_textures.py checks it).
- Changed, each behind a `texture_budget.items.photo_*` switch: kerbstones (CC0 concrete scan, darker), footways (CC0
  worn asphalt), woodland floor (CC0 leaf litter), render walls (no black speckle), whitewash, stone wall hue.
  Grass chroma tried and left off (no visible difference).
- Switches off: the lapview's 111 textures byte-identical to 0.40.14. Geometry: section 59.3-59.95 km identical on and
  off apart from textures. Texture memory +28.7 MB, alpha cost unchanged (59,700: 17.311 screens).
- To check in the game: kerb brightness in sun, render walls with normal maps, stone hue, footway repeat at 4 m.

## 20 Dec, 00:05: build 0.40.16 (patch on 0.40.15), lap build and checks only, no game run

Built 19 Dec 22:45 to 23:52 at `2302608`, checks and renders to 00:04; backed up; **not exported**. Content: verges
second part (T-012), the Bungalow's left strip and Parliament Square's stop line (T-061), dressing slice 4 (T-105).
Full record: `docs/changes/CHANGES_v0.40.16.md`.

- MEASURED (`tools/build_compare.py` against 0.40.15): no marked line. Worst view 1,034,353 triangles / 734 objects,
  unchanged; scenery objects 12,886 to 12,893; collision 219,606 to 219,741 triangles; fence doubles left 206 to 178 m;
  film check 97.22 to 97.24 %, three station-sides fixed (36,890 R; 49,690 and 49,700 L), none left "agree"; leaf
  overdraw at 59,700 m 17.55 to 17.58 screens, the other four stations unchanged; pop-in p95 1,592 to 1,599.
- MEASURED: `verge_foot` 113,762 cards (band 24,557, skirt 1,567), `verge_foot.py check` passes, nearest 0.097 m.
- SEEN (offline renders): the holed air fence at Governor's (59,860-59,875 L on 0.40.15) is gone at 59,854; Milntown's
  yellow barriers at 36,880; St Ninian's cushion at 400; the Bungalow's left strip against a bank with one fence at
  49,680 (the bank's start is a blocky end, its face blotchy); the verge band at 18,500; the stop line thin at 38,135.
- Road paint: one change, the stop line at 38,140 (reason in "19 Dec, 21:52"). Road surface and line: none.
- ESTIMATED until driven: everything above. Not seen in the game.

## 20 Dec, 01:10: photo textures round 2 (T-113): hedge face, leaves, bark, painted kerbs; offline renders only, no game run

Branch `photo-textures-2`. Full record: `docs/photo-textures.md` "Round 2". No lap build, no export, no game run.
- **Road surface and road paint: unchanged.** No item touches a road material, the tarmac or paint grains or the road's
  PBR maps. The painted kerb blocks move off `line_white` onto `kerb_paint_white` / `kerb_paint_black` (the kerb's own
  skin, `course.yaml` `raised_kerbs_t109.kerb_paint_t113`); `line_white` itself is unchanged.
- On: hedge face from a CC0 beech hedge photo (Commons), the hedge fringe and the near leaf clusters filled with the same
  leaves (alpha untouched), smooth bark from ambientCG Bark005 and darker, plain kerb a step darker. Off: the same fill on
  the tree crowns (flattens their sub-clumps).
- Texture memory +0 MB; alpha cost unchanged (59,700: 17.562 screens on 0.40.16); with the items off the touched DDS are
  byte-identical to 0.40.16.
- To check in the game: hedge face at speed (shimmer, repeat), tall hedges' evenness, kerb tone in sun, beech trunk hue.

## 20 Dec, 01:23: build 0.40.17 (patch on 0.40.16), lap build and checks only, no game run

Built 20 Dec 00:05 to 01:09 at `2a6b782`, checks and renders to 01:22; backed up; **not exported**. Content: the
hedge's lower face (T-091), the K tree and the Conker Fields (T-111), Bishopscourt (T-112), photo textures round 1
(T-113), hedges behind the race barriers and the edges at the Conker Fields and Bishopscourt (T-049). Full record:
`docs/changes/CHANGES_v0.40.17.md`.

- MEASURED (`tools/build_compare.py` against 0.40.16): worst view 1,034,353 to 1,036,021 triangles, 734 objects;
  textures 2,090.3 to 2,119.0 MB (651 to 654 DDS); collision 219,741 to 220,545 triangles; leaf overdraw unchanged at
  all five stations (17.58 at 59,700 m); pop-in p95 1,599 to 1,613; fence doubles and gaps unchanged.
- MEASURED (`tools/hedge_barrier_check.py`): foliage vertices inside race barriers 1,439 in 133 clusters (0.40.16) to
  6 in 2 clusters (0.40.17), both `veg_shrubs`. Hedge faces on the lap 370,572 to 398,094 (+7.4 %; the lower face).
- MEASURED, three marked lines, one cause: six film-check station-sides left "agree" (25,200 L; 25,340-25,380 R),
  where the 2023 rows say lawn and gravel apron and the model now draws the low walls the 2022 car film and the 360
  lap show (T-049's fixes). The check reads stale rows (T-069). Film check 97.24 to 97.19 %.
- SEEN (offline renders): no upright panels on the hedge's lower face at 33,300 R; whole air fences at 9,338 and
  39,845; the K tree, avenue, railings and raised painted kerb from 35,720; Bishopscourt's house over the wall at
  25,190; the glen piers at 25,350 with a wall-end pier close beside them. The Conker Fields' right bank shows dark
  upright cards (refined after this build: `conker_bank_neat_t049`, in 0.40.18).
- Road paint: the edge dashes off the tarmac at the Conker Fields' left kerb (reason in "19 Dec, 22:44: the Conker
  Fields' left kerb and edge paint"). Road surface and line: none.
- ESTIMATED until driven: everything above. Not seen in the game.

## 20 Dec, 02:07: photo textures round 3 (T-113): hedge masses, fringe shade, shrubs, grass clumps; offline renders only, no game run

Branch `photo-textures-3`. Full record: `docs/photo-textures.md` "Round 3". No lap build, no export, no game run.
- **Road surface and road paint: unchanged.** No item touches a road material or its maps.
- On: the hedge two-stage with a 128 m macro of bushes over the photo leaves (BLEND shader, as the banks), the fringe darker
  at its foot, the shrub atlas's broadleaf bushes in photo leaves, the grass macros with clumps. Off: a second try at the
  crowns (no visible change).
- In the game: +4.6 MB of IBL maps; alpha and draw calls unchanged; with the items off the touched DDS are byte-identical
  to round 2.
- To check in the game: the hedge masses at speed, clipped hedges not too mottled, the band at 33,300 R, the grass.

## 20 Dec: buildings from photographs (T-115), offline only, no game run

Branch `bld-photo`. Three switches in `config/materials.yaml` `texture_budget.items`, all on, each `false` = 0.40.17:
`photo_windows` (window glass from CC0 photos of real glass), `photo_doors` (door leaves shaded from a photographed
four-panel door, each door's own colour kept), `photo_roofs` (the slate scan at 8 m a tile, Welsh-slate size). Record:
`docs/photo-textures.md` "Buildings (T-115)".

- Road paint, road surface and line: none.
- MEASURED: windows 2.1 % of the screen (6.7 % at 400, 4.6 % at 38,140), doors 0.3 %, slate 0.8 % on the 0.40.17 lap;
  slate scan 29 courses a tile (0.138 m courses at 4 m). Texture memory +0 MB, draw calls +0; switches off: the 26
  window, door and slate DDS byte-identical to 0.40.17.
- SEEN (offline renders, sheets `work/bld_photo/sheets/`): shopfront glass reads as reflecting glass at Bray Hill and
  Parliament Square; slate rows legible on near roofs; the Kirk Michael oak door shows its mouldings; sashes seen edge-on
  unchanged (the glass is mostly reflection there).
- ESTIMATED until driven: glass brightness against the films (the films' glass is darker), doors at speed, the slate
  rows' look under game light, any moire at distance. The slate scale reaches the game with the next export (UV scale).

## 20 Dec, 02:40: build 0.40.18 (patch on 0.40.17), lap build and checks only, no game run

Built 20 Dec 01:23 to 02:27 at `2c080ba`, checks and renders to 02:39; backed up; **not exported**. Content: photo
textures round 2 (T-113), marshals' huts (T-105 slice 5), the Conker Fields' neat bank and Bishopscourt's fence line
(T-049 round 2). Full record: `docs/changes/CHANGES_v0.40.18.md`.

- MEASURED (`tools/build_compare.py` against 0.40.17): no marked line. Worst view 1,036,021 to 1,035,883 triangles,
  734 to 736 objects; textures 2,119.0 to 2,125.7 MB (654 to 660 DDS: the painted kerbs' two materials; the hedge,
  leaf and bark photographs are +0 MB); scenery objects 12,896 to 12,997 (painted kerbs split their Markings chunks;
  five huts); collision 220,545 to 220,563 triangles; leaf overdraw unchanged at all five stations; pop-in p95
  1,613 to 1,598; film check 97.19 % both, none left "agree"; marker posts, fence doubles and gaps unchanged.
- MEASURED (`tools/hedge_barrier_check.py`): foliage vertices inside race barriers 6 in 2 clusters, as 0.40.17.
- SEEN (offline renders): clipped hedges of photographed leaves read as real at 33,300 L; the tall hedge at 9,590 R
  reads as an even wallpaper; a lighter band at 33,300 R where the fringe hangs over the face (round 3, merged
  02:28, is in 0.40.19). The Conker Fields' right bank neat at 35,752 and 35,960, bark on the K tree and the great
  trunks. Huts at 11,355 L, 20,315 R, 36,065 L and 39,312 R read as the films' huts; the 11th Milestone's store
  (18,350 R, 15 m back) does not show from the driver's eye at 18,342 behind the wall (its edge is opened in 0.40.19).
- Road paint, surface, line: none.

## 20 Dec: banks round 2 (T-013), section builds and offline renders, no game run

Section builds at 33.15-33.65, 44.55-45.05, 49.35-49.95 and 53.50-54.35 km, switches `scenery.banks_r2` off and on;
offline renders at 0.9 m against the 2023 onboard and the 2022 car film. Detail: `docs/scenery.md` "Banks round 2".

- MEASURED: the Bungalow bank's sheer end (49,690 L) is the rows' 0.12 m lift to the ground round them while the face's
  depth ran out with its height; Kerrowmoar's olive triangles (33,300 R) are the sod bank's rings showing through the
  shaped hedge's lower face, drawn in up to 0.30 m. Both fixed behind their own switches (`end_taper`,
  `hedge_bank_clear`); Mountain cut-bank faces get a wandering crest and a swelling face (`face_shape`), rock cuttings
  rock blocks (`outcrop_blocks`), every wire fence a whole post at each end and no doubled posts (`fence_ends`).
- Second pass (coordinator's review of the first sheets): the first pass's solid lumps on the bank faces read as faceted
  boulders within 3-10 m (54,200 L): taken out (rates 0), the face's own rows swell instead. At the Bungalow the first
  pass drew a fence on the run-out's tie line, on the verge in front of the bank, with wires past its first posts: no
  fence on a run-out now, the mapped fence carries on at ground level.
- MEASURED: `track.obj` byte-identical on and off in all four sections; off = 0.40.19 byte for byte (two sections);
  no alpha added; worst view +8 and +232 triangles at the two Mountain sections, one object more where rock blocks are.
- Road paint, road surface, driving line: none changed.
- Brief for the hedge lane: at about 33,300-33,320 R the shaped hedge's lower face leaves a triangular hole at its foot
  (render with `--hide Walls` shows the ground through it); the bank behind fills it as a dark patch. In
  `pipeline/hedge_bushes.py` (not edited here).
- ESTIMATED until driven: everything above. Not seen in the game.

## 20 Dec: buildings from photographs round 2 (T-115): weathered walls, painted trims; offline only, no game run

- Why: the coordinator's reading of round 1's sheets, "the houses still read as flat-coloured boxes". Audit of lap
  0.40.18 (offline, six village places): rendered walls 12.6 % of the screen (26 % at Kirk Michael and Parliament
  Square), the flat `bld_wall` atlas 3.2 % (8.8 % at Bray Hill).
- Found: `bld_render` is L2IBLSTANDARD in the game with the grain's albedo alone (4 m tile); its 32 m wall macro is drawn
  only by the legacy shader, so every rendered house showed one even tone with a fine speckle.
- Changed (both switches on, `config/materials.yaml` `photo_walls_weather`, `photo_trims`): `bld_render`'s IBL albedo is
  one map over 32 m on UV_A with tone drift, repairs and faint rain runs (CC0 ambientCG leak decals); `bld_wall` cells
  get grime toward each face's foot and a scan's grain, their colours kept. +0 MB, +0 draw calls, no geometry.
- To see it: `textures.py lap --only smc_` for the walls (no export needed); the trims come with the next lap build and
  export. Readings and sheets: docs/photo-textures.md "Buildings, round 2".
- Road paint, surface, line: none.
- ESTIMATED until driven: every amount. Check at Ballaugh (27,450) that the shaded white gables do not read dirty.

## 20 Dec, 03:40: the open moor's hillsides, 100 m to 3 km (T-064 moor_far); offline renders only, no game run

Branch `moor-far`. Full record: `docs/far-view.md` "T-064 (20 Dec 2026): the open moor's hillsides". No lap build, no
export, no game run.
- **Road surface, road paint and the driving line: unchanged.** No item names a road material; the sea, the far coast
  and `moor_value` are untouched.
- On: `moor_far_luma` (the open moor's IBL overlay in brightness only: the fine orange-and-blue speckle on the hillsides
  was the overlay's chroma, verified by render) and `moor_measured.near_reach` (Sentinel-2's measured moor colour eased in
  at 20-70 m from the centre line, not 40-160 m: Kate's right-hand heather, SEEN in the 2023 onboard at 1,116.7 s).
- Cost: +0 MB, +0 triangles, +0 objects, alpha unchanged; near_reach changes vertex colours only.
- To check in the game: no speckle on the slopes at 44,800 R and Windy Corner; Kate's right-hand moor dark heather-brown
  beyond the green verge, not orange; no hard edge where it meets the verge.

## 20 Dec: photo textures round 4 (T-116): close-board fences and wire-fence posts from CC0 photographs; offline only, no game run

- Why: the coordinator's reading of the 0.40.18 sheets: the close-board at Ballaugh (27,450 L) a flat orange-brown
  slab (12.9 % of the screen there), the Mountain's fence posts brown where the films show silver-grey.
- Changed (two switches on, `config/materials.yaml` `photo_fence_boards`, `photo_fence_posts`): the `fence` material's
  grain is a 2 m tile of 18 vertical feather-edge boards (96-123 mm) laid from two CC0 Poly Haven plank scans
  (`tools/board_tile.py`, `assets/cc0/fence_boards`), colour [112, 94, 72] -> [104, 94, 82]; the wire-fence posts are a
  photographed board in weathered grey. +4.5 MB, +0 draw calls, +0 objects, no alpha, no geometry.
- Road paint, surface, line: none.
- To see it: `textures.py lap` (or `--only fence,closeboard`) and the export. Readings: docs/photo-textures.md "Round 4".
- ESTIMATED until driven: the colours (the fence sits between the films' brown and grey ones) and board widths. Check
  Ballaugh 27,450 L at speed for shimmer or a 2 m rhythm, and the posts at 44,800 in sun.

## 20 Dec, 04:10: build 0.40.19 (patch on 0.40.18), read offline, no game run

- Built 02:41 to 03:46 from `staging-0.40` at `4831f5f`; backed up; **not exported**. Records: `docs/changes/CHANGES_v0.40.19.md`.
- Holds: photo textures round 3 (T-113), the Mountain's moor from photographs (T-114), the Mountain's marker posts
  and fences round 2 and the edges at two huts (T-084), buildings' glass, doors and slates (T-115 round 1).
- Road paint, surface, line: none.
- Against 0.40.18, four marked lines, all traced. Marker posts 23 / 183 to 78 / 766 (intended: the films' posts, not
  solid). Film check 97.19 to 97.18 %, one cell left "agree": 11,370 L, where the check's row says "stone gate pier
  and wall". SEEN again by the coordinator, 2022 car film 704.1 s and 2023 onboard 232.5 s: a low sod bank to the
  pole, then the verge near road level with the "7" board and black wrapped bales, no stone wall on the left. The
  model stands; the row is stale (T-069).
- Textures 2,125.7 to 2,160.2 MB: `d_hedge.dds` 22.4 MB (the two-stage hedge's detail in the legacy slot, 2048 px
  uncompressed), the moor bank's new grain set 9.3 MB, overlays. 8.8 MB of `*_moor_tussock` files are stale: a lap
  build does not clear `build/lap/textures`, so files no material names stay and are counted (T-118).
- Worst view unchanged (1,035,883 / 736 at 2,000 m); leaf overdraw unchanged; collision 220,544 / 622 / 0;
  `hedge_barrier_check` 6 vertices in 2 clusters, as before.
- Seen in renders (`work/review_builds/v0.40.19/`): tall hedges no longer an even wallpaper, patches of 2-4 m, strong
  close to (9,590 R); clipped hedges mottled (33,300 L); the marker posts every 8 m on the right (45,000, 54,200);
  Gorse Lea's left open with the hut, pole and bale (11,355).
- **Fault found:** at 18,330 a grey pebble-dash outbuilding (the map's 10 m2 outline at 18,340 R, rule look) stands
  right behind the 11th Milestone's new low wall; the hedge hid it before. SEEN 2023 onboard 384.3 s and 2022 car
  film 1,084.5 s: open field behind the wall, the green store further on by the gate. The outline is the store drawn
  twice; passed to T-117 to leave out (landmark `omit`).
- ESTIMATED until driven: everything above. In the game: tall hedges at speed (bushes or blotches?), frame rate with
  766 posts from the Gooseneck to Brandywell.

## 20 Dec 2026: T-117, objects follow-ups (section builds only; no lap build, no game run)

Branch `objects-fixes`. Each change ships on, behind its own switch; `false` = as lap 0.40.20. Not changed: the road
line, heights, width, camber, surface and paint. In every on/off pair the `track.obj` RaceSurface groups are identical.

| Item | Films (SEEN) | Done | Switch | Section cost (on against off) |
| --- | --- | --- | --- | --- |
| Bray Hill EVF, 395-425 R | car2022 39.5-42.5 s; 2023 21.4-21.8 s | canopy with the totem at the approach corner, two-storey red-brick shop, paved forecourt (`docs/landmarks/bray-hill-filling-station.md`) | `scenery.bray_evf_t117` | +218 tris, +3 objects |
| Crosby roofs, 7,575-7,634 L | 2023 164.2-165.2 s; car2022 494.8-496.7 s | five houses white render and grey slate (`data/building_fronts.csv`) | `scenery.crosby_roofs_t117`, `hand_typed_t117` | 0 tris, 0 objects |
| Bishopscourt post box, 25,200 L | 360 lap 1,722.5-1,724 s; car2022 1,462.5 s; 2023 522.35 s | left: drawn by `scenery.py` (brief in `docs/landmarks/bishopscourt.md`) | none | none |
| Pier beside the glen piers, 25,350 R | car2022 1,470.5 s; 2023 524.9 s | already gone in the base | none | none |
| Hailwood's sentry box, 50,532 L | 2023 1,045.6-1,046.5 s (race week, before the sign); car2022 2,782.5 s (April, after it) | left: race week is right | none | none |
| Glen Tramman store, 35,078 R | 2023 712.0 s; 360 lap 2,272.5 s | drawn (`data/marshal_huts_t117.csv`) | `race_day.t117` | +50 tris, +1 object |
| Milntown sheeting, 36,586-36,604 L | 2023 742.1-743.1 s | the row moved to the cottage front, hedge after it | `race_day.t117` | +48 tris, 0 objects |
| Bedstead scaffold, 59,129 L | 2023 1,218.6 s; Harrison 1,007.9 s | dropped (it is the footbridge's ramp) | `race_day.t117` | -440 tris, -1 object |
| K tree scrub, 35,752 L | 2023 724.9-729.7 s; car2022 2,021.5-2,038 s | left: not the objects lane's; far cards (brief for the far lane) | none | none |
| 11th Milestone outline, 18,340 R | 2023 384.0-384.3 s; car2022 1,084.5 s | the grey outbuilding left out (`omit` landmark); the green store still stands | `scenery.milestone11_omit_t117` | -60 tris, 0 objects |
| Victory Cafe neighbour, 49,518 R | 2023 1,022.3 s, 1,023.5 s (car2022 in fog) | the map's "Rotor Radar Stand-by Set House" drawn as the cafe (low, flat, clad, no windows), not as a cream house | `scenery.victory_annex_t117` | -285 tris, -3 objects |

**Off-state proof.** Section 0.25-0.75 km was built with every switch off and compared with the same section built from
the base code before any edit. All 55 files are byte for byte the same, `rf2/` included. Two files are left out of
the comparison: `build_info.yaml`, and `preview.png`, whose title carries the section's name.

## 20 Dec: hedges round 5 (T-091): the band at Kerrowmoar, the hole at the foot, clipped garden hedges, Conker tone; section builds only, no game run

Branch `hedges-r5`. Full record: `docs/hedges.md` "Round 5". No lap build, no export, no game run.
- **Road surface, road paint and the driving line: unchanged.** track.obj identical on and off in five section builds.
- On (switch `scenery.hedges_r5`, four parts; false = as lap 0.40.20, byte-identical): `spray_tone` (the band at
  33,300 R was the leaning sprays, white and sky-lit, not the top strip), `foot_on_bank` (the foot read the bank before it
  was set back; now it sits on it), `clipped_material` (clipped garden hedges ≥20 m in `hedge_clipped`, no macro),
  `conker_tone` (the Conker Fields' bank stone darker and mossier).
- Cost: triangles unchanged, objects +2-4 per view, alpha unchanged, +22.4 MB (one albedo). Collision unchanged.
- To check in the game: no lighter scalloped layer two-thirds up at 33,300 R and 9,590 R; no gap under the hedge at
  33,300-33,320 R; clipped garden hedges even, not blotchy; the Conker bank stone not too dark.

## 20 Dec 2026: T-120, roofs drawn by rule and the QA's building actions (section builds only; no lap build, no game run)

Branch `roofs-rule`. Each change ships on, behind its own switch; `false` = as lap 0.40.20.
Road paint, surface, line: none. In every on/off pair `track.obj` is byte for byte the same.

**Roof shares** (`scenery.roof_rule_t120`). Why: the rule made one in two of the roofs nobody names red, brown or grey tile.
Counted from lap backup 0.40.19 (the rule re-run on every map outline and joined to `buildings.csv`; a roof counts as the
rule's where it equals the generic pick and no film note names a roof, Bray Hill's 1930s ranges left out): 825 roofs,
410 of them tiled, 182 tiled within 25 m. (T-117 counted 321 by another method.) The sample: 70 of the 182, spread over
the lap, read in the April 2022 car film and the 2025 360 lap (2023 onboard below 3 km). 360 times come from the QA's
station-time pairs (ESTIMATED to a few seconds). 26 were hidden. Of the 44 read: 34 grey slate, 4 grey concrete tile,
3 brown and 3 red tile (`data/roof_rule_sample.csv`). So only 10 of 44 rule-tiled roofs are really tiled, 6 of them
warm. No clear difference between town and country, or by kind, in a sample this size: one table lap-wide,
slate_grey 6.5, slate_dark 1.2, tile_grey 0.9, tile_brown 0.9, tile_red 0.5. The Ramsey edge, 38,900-39,600 (lap
stations), takes tile_brown 3, tile_red 2, tile_grey 1, slate_grey 2 (QA 360 2587.5 and 2629.8-2632.6 s; sample 39,169 R).
Seeded by the building's id alone; the old draw is still made, so every later choice is unchanged.

| Rule roofs | slate_grey | slate_dark | tile_grey | tile_brown | tile_red | tiled |
| --- | --- | --- | --- | --- | --- | --- |
| Lap-wide, before | 335 | 80 | 178 | 165 | 67 | 410 |
| Lap-wide, after | 525 | 104 | 72 | 76 | 48 | 196 |
| Within 25 m, before | 161 | 40 | 76 | 87 | 19 | 182 |
| Within 25 m, after | 248 | 48 | 29 | 34 | 24 | 87 |

Cost: none. Section 58.3-58.95 km with only this switch on: 99,595 scenery faces and 223 scenery objects, as off.

**Barns that are houses** (`scenery.barn_fix_t120`). Why: QA (T-119) found houses drawn as farm barns with metal roofs.
A footprint over 140 m2, longer than 1.9 to 1, out of town, was a barn even when the map tags it a house or it stands in
residential land. Now those are houses (aspect over 4, a row of garages, stays a barn; farmyard land stays barns).
Lap-wide 60 outlines change kind in the rule; 25 of them were drawn as barns (the rest already took their kind from a
film row or landmark). Checked in the films: 58,712, 58,734, 58,755 R bungalows (360 3620.0 s), 30,719 R house (360
2009.2 s), 6,499 R white houses behind walls (360 661.5 s), 59,165 R mock-Tudor and white houses (car 3204.4 s), 39,309 R
a house roof below the road (360 2612.6 s): houses, 7 of 7. 4,165 R, 7,976 R, 22,769 L: hidden (hedges, trees). None was a barn.

**QA actions** (`scenery.qa_buildings_t120`, `hand_typed_t120`). Done by map id: the six Mountain shelters as glazed stone
huts with dark slate roofs (Mountain Box, Black Hut, 50,792 R, Cronk-ny-Mona 58,377 R, 54,251 R, George's Folly), the
green steel stores (42,039 R, 55,360 R, 19,681 R, 3,252 R), the stone hut at 56,934 R, Kate's Cottage's north outbuilding,
the farmhouse at 56,048 R; two outlines left out (25,120 R, 25,162 R); 20 houses styled by rows appended to
`data/building_fronts.csv` (keeping their house type). `pipeline/landmarks.py` now matches an entry by `map_id`.
Film times are the QA's; this session looked again at the 360 lap for the worst five and Kate's Cottage.

Section cost (58.3-58.95 km, all three on against off): +937 scenery faces, -1 scenery object.

**Off-state proof.** Section 58.3-58.95 km built with the three switches off and compared with the same section built from
the base code (9c07ea6): all 53 files byte for byte the same (`build_info.yaml` and `preview.png` left out; `rf2/` not
built, its inputs being identical).

- ESTIMATED until driven: the weights; which outline is which film building. In the game: the Ramsey edge's red tile
  (the atlas's tile_red is brighter than the film's), the bungalows at Signpost, the shelters on the Mountain.
## 20 Dec 2026: T-121, the K tree's field (far lane; horizon rerun and section builds only, no lap build, no game run)

Branch `ktree-field`. Road paint, surface, line: none.

- **Fault:** tall spiky plant cards across the field on the left at the K tree and the Conker Fields (35,650-36,100 L).
  They were the far woods' cut-out flank cards (`FarWoods`, `pipeline/horizon.py`), 125-290 m off, not scrub.
- **Films (SEEN):** 2023 onboard 724.9-729.7 s, 2022 car film 2,021.5-2,038 s: mown or grazed parkland, single big
  trees, a low tree line at the back of the field.
- **Change:** `scenery.parkland_far_woods_t121` (on): no FarWoods within 300 m of the centre line where the film survey
  names parkland or pasture on that side and no woods within 60 m. Six places lap-wide, 125 cells, -728 triangles, no
  object added or removed. `false` = as 0.40.20. Details: `docs/far-view.md`, T-121 section.
- ESTIMATED until driven: within_m (300 m, the cut-out cards' reach).

## 20 Dec, 05:36: build 0.40.20 (patch on 0.40.19), read offline, no game run

- Built 04:11 to 05:19 from `staging-0.40` at `7ce1706`; backed up; **not exported**. Records: `docs/changes/CHANGES_v0.40.20.md`.
- Holds: banks round 2 (T-013), buildings round 2 (T-115: the rendered walls' weathering, painted trims), the far
  hillsides (T-064), timber from photographs (T-116).
- Road paint, surface, line: none.
- Against 0.40.19, two marked lines, both from `scenery.banks_r2.end_taper` (52 strip ends):
  fence open gaps on the left 66 to 126 m (a fence is not drawn on a run-out: 50,808-50,854 L new, 47,046-47,086 L
  longer; at the Bungalow about 15 m of bare tapered bank between the ground fence and the bank-top fence; SEEN 2023
  onboard 1,028 s and 1,051 s, read by the edge session: one continuous fence), and film height misses 21 to 22
  (54,640 R: film sod bank about 1.0 m, built 0.09 m; 51,430 L and 52,440 L fell further). Both passed to the edge
  lane (T-122 parts 6 and 7, not yet done).
- Worst view 1,035,891 / 736 at 2,000 m; textures 2,164.7 MB (+4.5, the close-board set); leaf overdraw unchanged;
  collision 220,536 / 622 / 0; `hedge_barrier_check` 6 vertices in 2 clusters; `banks_r2_strip_ends` 52,
  `banks_r2_outcrop_blocks` 34 (408 triangles), `banks_r2_hedge_bank_clear_m` 32,664.
- Seen in renders (`work/review_builds/v0.40.20/`): the Bungalow's bank runs out smoothly (49,680); wire-fence posts
  single (49,470); far hillsides smooth (52,212); Ballaugh's fence as weathered boards (27,450).
  **Kate's outcrop blocks (53,706 L) read as large angular grey-blue slabs**; SEEN 2022 car film 2,922 s: a dark
  heathery bank with a few small pale rounded rocks at its foot. Kept on for the drive, with its switch named.
- The lap's offline render does not show the rendered walls' weathering (it is in the game's albedo): judge in the game.
- ESTIMATED until driven: everything above.

## 20 Dec 2026: T-122 timber fences and small edges (edge lane, section builds only)

Switch `scenery.fences_t122` (all parts on except `bray_wall`). Details, costs and readings: `docs/fences.md` "T-122".

- Close-board the survey notes call grey, weathered, silver or pale draws in a new grey material, `fence_grey`; the
  red-brown fence at 33,241-33,280 R in `fence_stained`. Reason: the films (2023 onboard 561-562 s, 673.6-674.4 s; car film
  2,238.8 s) against round 4's olive-brown `fence`.
- Ballaugh 27,412-27,455 L: the fence 5 m back behind the car park and 1.7 m tall (was 1.5 m back, about 1.8 m). 33,241-
  33,280 R: 1.2 m on a concrete gravel board under a white capping rail (was about 2 m, no rail).
- Post-and-rail at Bishopscourt and the Conker Fields, and any the notes call grey: atlas grey `ballast`, not `pole_wood`.
- Bishopscourt's post box in a capped pier at the wall's head (25,194 L), not on the lawn.
- Bray's brick wall (386-400 R): built and left off; no clear gain.
- Road paint, surface, line: none. `track.obj` RaceSurface groups identical on and off in all six sections; verge groups
  change only where the Bray fix was on (it ships off).


## 20 Dec 2026: T-123, buildings round 3: a film row on its own building, the QA's leftovers, the red tile (section builds only; no lap build, no game run)

Branch `buildings-r3`. Each change ships on, behind its own switch; `false` = as lap 0.40.20.
Road paint, surface, line: none. `track.obj` is the same with the switches on and off.

**A film row styles what it describes** (`scenery.film_match_t123`, `pipeline/film_buildings.py` `t123_reject`). Why: QA
actions 11 and 31 (`docs/reviews/qa-buildings-v0.40.19.md`). A survey row styled every map outline on its side within
12 m of its stations and 45 m of the edge. Three limits now. (1) A row about one building (a hall, a shop, a public
building, "other") logged at the footway (set-back 0-2) styles no outline 14 m or more back. Homes keep their own kerb
rule. (2) A row whose subject is a portaloo, a tent, a marquee, a stall or a bus shelter styles no outline over 12 m2.
(3) Such a row styles one outline of any length, plus the outlines sharing a wall with it, unless its notes say several.
Before, that held only for rows up to 30 m. It picks among outlines no better row already holds. A landmark in reach
takes the row and nothing else is styled.
Lap-wide (replayed on lap 0.40.19's `buildings.csv`; ESTIMATED): 5 outlines lose a row by (1), 4 by (2). Up to 20 more
are in rows that (3) narrows, most of them kept as parts of one building. By (1): the two houses behind the Old
Courthouse (22,977 / 22,985 R), the Greeba Castle gate row on a barn 40 m back (9,366 R), a stone outbuilding row on an
outline 20 m back (21,788 L), a shed row on a house 15 m back (1,876 L). By (2): the steel store at 42,039 R, two houses
at 6,392 / 6,415 L painted green and timber by a "green timber bus shelter" row, a house at 33 L painted by the
Grandstand marquee row. Checked in the films: 22,977 / 22,985 R (360 1577.6 s, car 1330.6 s: white render, grey slate),
42,039 R (the QA's three films). Section 38.15-38.4 km: the flats (38,233-38,246 L) and the showroom keep their look; one
outbuilding 40 m back changes cream from grey.
Cost: Kirk Michael section (22.7-23.2 km) 122,782 scenery faces against 122,830, 153 objects both.

**The QA's leftovers** (`scenery.qa_buildings_t123`, rows appended to `data/building_fronts.csv`, `hand_typed_t123`).
- Action 31, done: 651d7a4c and e6ed0571 white render, grey slate, gabled (SEEN 360 1577.6 s, car 2022 1330.6 s).
- The Mitre drawn twice: not seen. Render of section 22.7-23.2 km from 23,000 m: the Mitre once, its south wing apart.
- 39,239 R `2aea51fa` (55 m back, cream, slate, hipped): 360 2606.0 / 2609.0 s show red tile bungalows and a dark
  grey-brown tiled house there; car and 2023 see hedge and trees. Which outline is which: cannot tell. Left.
- 58,665 R `2a3fe608` (white, tile_brown): 360 3614.5 s a red-brown tile roof behind the wall; car and 2023 hedge. Keep.
- Behind the Courthouse, `dbbe8fd1` (T-120 action 30, slate_grey): 360 1578.9 s shows its roof red-brown tile. One film; left.
- Actions 20, 21, 22, 29, 35, 36, 37: not read again in this round (time). Still low confidence.

**Buildings the map lacks**: none added. Each was seen in one film only.
- 19,040 L, the green-and-blue hut: 360 1370.3 / 1370.7 s, about 25 m back beyond a slate roof below the road. Car 2022
  1119.5-1120.5 s and 2023 397.1 s: hedge and trees on the left.
- 20,010-20,030 L, the whitewashed cottage: 360 1423.9-1424.6 s, close beside the camera, slate roof, glass-block window.
  Car 2022 1168.6-1172.2 s and 2023 415.0-415.8 s: a hedge, then a low stone wall under trees on the left. If it is
  there, the hedge screens it from a driver's seat. The 360 times are ESTIMATED to a few seconds.
- 26,830-26,850 R, the dark timber shed: car 2022 1555.6 / 1556.7 s, plain, a small gabled shed on the right verge. The
  2023 film (550.4-551.0 s) shows a tunnel of leaves; the 360 (1800.6-1802.6 s) trees. The car's place is ESTIMATED.

**The red tile** (`scenery.tile_red_t123`, `pipeline/styles.py` `tile_red_brown`). tile_red rendered a bright orange (Ramsey
edge, offline: 200, 120, 80; G/R 0.60, B/R 0.40). In the 360 lap at 39,205-39,239 R (2606.0, 2609.0 s) the red tiles
read 143, 96, 93 and 166, 117, 109 (G/R 0.67-0.70, B/R 0.65). Every textured tile_red roof is now drawn in tile_red_brown
(0.46, 0.31, 0.28), under the family's brightest look, so no other tint moves. ESTIMATED: the albedo. Cost: none
(section 38.8-39.3 km: 115,681 faces, 164 objects, on and off). Bray Hill's semis were not read (time).
The Ramsey edge's left side (car 2022 2229.5 / 2231.0 s, 360 2588.0 s): dark grey-brown concrete tile, one red tile
roof, white walls, some slate. T-120's zone stands. tile_brown renders a light tan there; the films' brown tile is
darker (tile_dark_brown). That is a next step.

**Off-state proof.** Section 22.7-23.2 km built with the three switches off, compared with the same section from the base
code (grip-and-events 363963b): all 46 files byte for byte the same (`build_info.yaml`, `preview.png` left out).

- ESTIMATED until driven: the limits (14 m, 12 m2), the albedo. In the game: Kirk Michael behind the Courthouse, Ramsey's
  red roofs, 6,392 / 6,415 L (no longer green).

## 20 Dec, 06:00: three cards answered by Chris

- **Export:** "Newest clean lap, 15:00". The last lap of the day must be built, read and backed up by 14:45; the export
  starts at 15:00 and is installed by about 17:30 for his evening test.
- **The logger commit** (`6d09caf`, Course Logger 1.1.0, pushed straight to `origin/grip-and-events` at 05:35 from a cloud
  session; merged in as `d61cd35`): "Keep it". T-023 is merged; the app build and a test recording are still owed.
- **Sulby crossroads, near right corner:** "The 2025 house". It stays as built (`sulby_corner_house_t103`, a plain grey
  new house, SEEN April 2025 film); the cream shop with the pink awning of the 2022 and 2023 films is not drawn.

## 20 Dec 2026: banks round 3 (T-124), section builds 46.5-55.0 km, offline renders

No change to the road's paint, surface or line. Lap 0.40.20's run-outs (banks_r2.end_taper) dropped the wire fence where
a cut bank tapered and lowered the bank inside the stretch a film row still gives it. `scenery.banks_r3` (docs/scenery.md
"Banks round 3"): the fence carried over the run-out on the ground and onto the next fence's line (fence_runout); the
run-out moved outside the surveyed end where the side is free (runout_outside); Kate's outcrop blocks as a few small
round rocks (kate_rocks). Section 46.5-55.0 km, off against on: left open fence gaps (under 100 m) 148 to 74 m, right 72 m
both, no doubles; film height misses 5 to 2, within class 96.4 to 99.0 %; worst view -149 triangles, -1 object.
Renders against the 2023 onboard and the 2022 car film (work/bank_runouts/sheets/): 47,030 L the fence now runs on to the
Black Hut as the films show; 50,800 L the fence carries on past the wall's end over open moor (2023 film: fence and stile
there); Kate's 53,680 L the slabs are gone, a few small rocks remain, but the grey rock band itself (cuttings.outcrops)
still reads as one hard slab, unlike the films' heather with rock showing through. Not seen in the game.
At the Bungalow (49,660 L) it is no clear gain: the bank now starts nearer and the fence reaches it, but over the short
run-out it bends in to the 5 m film fence beside it and back up to the bank's tie line at 10 m. The 2023 film (1,028 s)
shows one fence about 10 m up the slope and no near fence there. Room for a next step: the Bungalow's own fence rows.

## 20 Dec: the Mountain's verges as moor, not lawn (T-127, far lane)

**Why** (no road paint, surface or line touched): the QA of lap 0.40.20 (`docs/reviews/qa-lap-v0.40.20.md`, far action 1)
found the verge from the road's edge to the fence, and a little beyond, drawn as a bright even lawn on the Mountain.

**What drew it** (verified on the 0.40.20 lap OBJ: recomputing `vcol.colours` for its ground vertices reproduces the
OBJ's colours exactly). The ground is `moor_verge` (0-4.9 m past the edge) and `moor_grass` (beyond), both on
L2IBLSTANDARD with AlbedoMultiply over a near-neutral albedo (`moor_film` [94, 91, 78], the grain brightness only), so
their colour is their vertex colour. Near the road neither gets the measured Sentinel-2 pattern (`moor_measured`
eases in from 20 m) and only half the film tone, so the made-up drifts show: moor_verge's greener grass and a green
flush on 25 % of it, moor_grass's flushes (flush_rgb G/R 1.22), and the km drift's hue. At 47,250 the lap's verge vertex
colour averaged G/R 1.07 and rendered G/R 1.09-1.18 (road 1.09 in the same render); the 2023 film (980.3 s) reads the
verge 1.01-1.11 and the straw inside and behind the fence 0.95-1.04 (road 0.98). The hill beyond, with the measured
pattern and full tone, renders olive. The drifts run on the build's local coordinates, so a section build draws the
same place in another phase (straw at 47,250 where the lap is lawn): the fault is the share of green, not one place.
Before and after sheets therefore re-render the 0.40.20 lap itself with its moor ground recoloured by the new code
(exact, as above), not a section build.

**Change** (`scenery.mountain_verges`, `pipeline/moor_verge.py`, on; false = as lap 0.40.21): on stations 42,700-55,950
(eased over 300 m) and within 20 m of the centre line (eased out by 50 m, where the measured pattern takes over),
moor_verge, moor_grass and scrub keep their vertex colour's brightness but go 0.9 of the way to the film's straw-olive
hue; moor_verge starts from moor_grass's colour at the same point (no line at 4.9 m); a faint green band along the first
metre at the tarmac. Vertex colour only: no texture, no geometry, no new material.

**Readings** (offline, ESTIMATED against the game; sheets `work/mountain_verges/sheets/<station>.jpg`, private):
47,250 clearly better (olive verge running into the olive hill, no seam; was lawn); 50,620 and 48,375 better (the green
patches inside the fence gone); 45,320 small change (it was already straw); 43,010 slight; 42,264 unchanged (outside
the window: the 2023 film there shows green grass and gorse at the verge, the 2022 film brown heather, so it was left).
The verge still reads smooth: the grain is fine and even, and the tussock clumps are sparse. That is the next step.

- In the game: the verge on the Mountain, 43-56 km, in sun: olive-straw like the hill, no lawn strip; no line where the
  verge meets the moor. Lowland verges (Brandish's rough verges, 56,426 m on, use moor_verge) unchanged by design.

## 20 Dec 2026: T-128, edges drawn too tall or closed (section builds only; no lap build, no game run)

No change to the road's paint, surface or line. Measured lap-wide in the 0.40.20 meshes (`tools/edge_height_audit.py`):
33.3 km of film-hedge side-cells stand over 2 m; 8.7 km of them where every other film reads the edge lower, 3.3 km made
3.0 m by the word "trees" alone, 6.0 km the open-ended class high drawn 2.3-2.4 m. `scenery.edge_heights_t128`
(docs/hedges.md "T-128"): contested class-high hedges at 1.8 m, clipped ones at 1.9 m, "trees" no longer tall, wall
ivy "in places" at a fifth, and fixes read off both films at 16,800, 4,850, 21,740, 19,010, 34,115, 37,171 and 40,390.
About 8.75 km of hedge lowered lap-wide (ESTIMATED from the meshes). Sections 16.0-17.3, 4.4-5.3, 21.3-22.1, 18.7-19.3,
29.7-30.3, 33.8-34.4, 36.85-37.45, 40.05-40.65 km built off and on; sheets in work/edge_heights/sheets/ (private).
Note for reviewers: the offline renders' eye (0.9 m) sits well below the 2023 onboard's camera and the 2022 car's,
so a 1 m edge reads taller in a render than in the films. In the game: Cronk-y-Voddy should read open over a low
hedge on the left and a bank under trees on the right; Ballahutchin open on the right.

## 20 Dec 2026: T-129, the QA of lap 0.40.20 at its buildings and race-week barriers (section builds only; no lap build, no game run)

Objects lane, branch `objects-qa`. Every place read again in the 2023 onboard and the 2022 car film, several frames either
side (sheets: `work/objects_qa/sheets/`, private). Switches: `scenery.qa_buildings_t129`, `race_day.t129`,
`pieces_t129` (config/dressing.yaml, top level), `texture_budget.items.air_fence_print_t129`; each false = as lap 0.40.21.
No change to road paint, surface or line.

Changed:
- **Glen Vine, 6,620-6,676 R.** SEEN 2023 150.7-151.3 s, car 2022 437.1-439.9 s: low whitewashed cottages (upper windows
  under the eaves), big gable stacks, gabled slate roofs, behind gardens on a stone-based bank. Drawn: a two-storey white
  terrace, the nearest 2.9 m from the edge, one under a pyramid roof. Now 1.5 storeys, gabled, the nearest moved back
  (row asks 6 m; the move stops at 4.8 m where its neighbours stand). The stacks stay the house generator's (smaller than
  the films'). The L side (bungalows on lawn against the films' close-board fence and conifers) is the edge lane's.
- **7,636 L, `fd2a6568`.** SEEN car 2022 498.3-500.0 s and 2023 165.6 s: a dark green steel store in the field. Drawn: a
  white box, styled by the 2023 row "white, far side of side road" (the houses across the junction). `film_match_t123`
  let it through because that is a home row (`house_detached`): its kerb rule covers only non-home rows at set-back 0-2,
  its `one` rule only one-building rows, its `portable` rule only portaloo-type rows. Now `cladding_green`, flat roof.
  The rule is not widened here: a home row 6 m back on an 8 m2 outline is a pattern worth a lap-wide count first.
- **Sulby, 32,098 R (`70079105`).** SEEN 2023 643.8 s: warm off-white render (sunlit gable 231, 224, 216), pale brown
  concrete-tile hipped roof; car 2022 1,834.5 s the same. Drawn: blue-grey pebble-dash, grey roof. Now `render_putty`,
  `tile_brown`, hipped.
- **Gorse Lea air fence, 11,458-11,594 L.** Ends at 11,539 as the 2023 film shows (the 2025 row 11,540-11,594 dropped:
  the same fence about 50 m late); drawn as a 1.1 m cushion in the new printed red cover. Detail in `docs/race-dressing.md`.
- **Milntown, 37,148 L and 37,166 L.** The QA's "bench and blue grit bin" are real: SEEN 2023 752.9 s a bright blue bin on
  the verge; car 2022 2,098.4 s the bin, 2,099.7 s a timber bench (survey rows 37,140 L, 37,165 L). Neither was drawn
  (survey furniture rows are not drawn, only map points and junction rules). Now one bin (round, sign blue) and one bench.
- **Kate's Cottage, 54,680 R.** The green cabin is in neither film; the 2023 row is dropped. Detail in `docs/race-dressing.md`.

Read again, not changed:
- **Rhencullen, 23,895 R: the blue house is real.** SEEN 2023 497.0-497.4 s: a mid-blue house with white bays and a blue
  front wall (Chris's 14 Dec card). The car film (2022, 1,392.3-1,393.0 s) shows the same house white: it was repainted
  between the films, and the newer film decides. The film's sunlit front reads hue 217-221, saturation 0.38-0.47; the
  look `render_blue` (0.44, 0.53, 0.71) is hue 220, saturation 0.38. The QA's "saturated sky-blue" is the offline render
  (hue about 195), not the albedo. The white picket between square piers is the edge lane's (the films: a low wall with
  white railings on the blue house in 2023, black railings in 2022; a short white picket only at the cottage near 23,965).
- **Ballaugh, leaving, 27,985 R (`67d29dda`): the house is there.** A white two-storey house behind a low wall, 3 m from the
  edge. The car film puts it at about 27,985-27,995, the 2023 film about 10 m later; the QA's render at 28,003 had passed
  it. 2023 reads it cream, the car film white: left white.
- **Snugborough, 3,743-3,773 L.** The houses stand where the map has them (15-19 m from the edge). The films show them
  behind garden trees and shrubs; the render shows bare lawn in front. A brief for the edge lane (trees, garden shrubs),
  not a move.
- **Churchtown, 35,048-35,141 R.** SEEN 2023 712.1-713.6 s and car 2022 1,990.9-1,993.4 s: red-and-white padded blocks,
  about 1 m high: the form drawn (`barrier_red_white`) is right. The white modules render grey, read as concrete; the
  film's white is clean. Lap-wide material (`barrier_red_white`, platform lane): brief.
- **Not reached:** Ballaspur's full run (12,580), Greeba Castle's blue texture (9,650), the Creg's boards (55,380), the
  grey panel by the Swan (38,140: not seen in a section render at 38,135; not identified).
- **Edge-lane geometry, by the render only:** the lone stone-wall stub at the junction mouth 22,860 L, the wall cube
  26,984 R, the hedge block on the hedge top at 32,950 R (hedge material), the stone pillar 60,599 R: none is an objects
  file's; not checked in the data.
- **Renders** (section builds oq_a, oq_d, oq_f, oq_g, oq_i; textures of lap 0.40.20 plus the section's own
  `air_fence_print_red`): Glen Vine reads as a row of low cottages behind gardens (stacks still small); 7,636 L a dark
  green store as both films; Sulby's bungalow beige under a brown tiled roof; Gorse Lea a red cushion in modules with white
  block capitals, ending in a rounded end where the 2023 film's fence ends. Honest reading: close up the stand-in capitals
  read as nonsense words; at speed they read as lettering. Not seen in the game: check the new material's colour and
  print at Gorse Lea in the next drive.

## 20 Dec, 07:21: build 0.40.21 (patch; not exported)

Built 05:47 to 06:59 from `20cb768`; checks and renders to 07:19; backed up to `out/backup/build_lap_v0.40.21`.
`docs/changes/CHANGES_v0.40.21.md`.

- **Four marked lines, none new:** the Bray Hill filling station's shop on the crossroads' side-road tarmac
  (`Buildings_001`, was `Walls_001`), the grey fence at 39,111 L (was `fence`), the clipped hedge at 59,985-59,999 L
  (was `hedge`). Each stood on that tarmac in 0.40.20.
- **Textures +52.0 MB, not the +30.4 the sessions reported:** `hedge_clipped` has a colour map and a game albedo of
  22.4 MB each. Noted on T-118.
- **Read in the renders:** the filling station (395), the 11th Milestone without the grey outbuilding (18,330), the
  band cured at 33,300 R, no Mountain shelter drawn twice. **The Mountain Box's bales read as a black ball from the
  approach (46,170)**: a brief for the objects lane.
- Fence gaps (126 m left) and height misses (22) are 0.40.20's: T-124's fix is merged for 0.40.22.

## 20 Dec 2026: the Mountain's verges round 2, rough not mown (T-130, far lane, offline)

**Why** (no road paint, surface or line touched): the coordinator's reading of T-127's sheet at 47,250, still a smooth
mown surface where the 2023 onboard (980.3 s; also 904.3, 945.0, 1,002.3, 1,047.6 s) shows rough tussock grass in straw
and green clumps, rush and peat from the white line to the fence.

**Found:** (1) the verge's ground pattern never reached the game: `moor_verge` shared scrub's 256 m moor mosaic, whose
tussocks are drawn at 6 cm a texel but sent through a 512 px IBL overlay (50 cm a texel), so only the 4 m grass grain
showed. (2) Between the fringe's broken ribbons and its tussocks (within 2.4 m) there was bare turf, and nothing from
2.4 m to the fence. (3) `scenery.mouth` marks any mapped track within 9 m (57 of 99 stations at 47,230-47,330 R), so the
fringe skips long stretches of open verge; the new tufts use the junction mask and `on_side_road` instead.

**Change:** `scenery.mountain_tufts` (low tussock and rush cards, dense at the tarmac and thinning past the fence) and
`texture_budget.items.moor_verge_rough` (the verge's own mosaic at 3 cm a texel through a full-size overlay); both on,
false = lap 0.40.22. Details, budget and readings: `docs/photo-textures.md` "Mountain verges", round 2.

**Measured** (section builds, `tools/alpha_cost.py`): 47,250 +22 objects, +17,490 triangles, +0.89 screens of leaf
overdraw; 45,320 +17, +12,468, +0.42. Texture +10.9 MB.

**What to judge in the game:** the verge from 43 to 56 km in sun: rough, tufted, no lawn; whether the tufts pop in at
60-90 m (LOD0 to 60 m plus the cell, then a quarter of them as one card); frame rate on the Mountain (the tufts are the
Mountain's largest alpha cost in view, about 0.9 of a screen); dark overlay patches on near slopes (45,320 L); the Brandish and
Cronk-y-Voddy rough-verge strips, whose turf takes the new grain.

## 20 Dec 2026: T-131, hedges over film rows of another kind (section builds only; no lap build, no game run)

No change to the road's paint, surface or line. T-128's 6.8 km of hedge over 2 m on film rows of another kind, split by
what drew it (0.40.20 meshes): 5.4 km the winning row's own note puts the hedge on or behind the wall, bank or fence (most
right on both films), 0.9 km hedges behind race barriers (T-049, kept), the rest alignment slivers, T-128's fixes and 0.17 km
of map and unexplained. `scenery.edge_kinds_t131.contested_top`: where only that note puts the hedge there and every other
film reads the edge bare, a low growth on top instead of a 1.6-2.5 m hedge (about 0.9 km lap-wide, ESTIMATED). Handley's
19,004-19,045 R: a timber rail on the bank (fix). Sections 58.4-59.1, 36.95-37.55, 31.85-32.45, 16.0-17.3, 40.25-40.85,
34.85-35.45 km off and on, 39.6-40.2, 12.45-13.05, 6.6-7.2, 18.7-19.4, 29.7-30.3 km on; docs/hedges.md "T-131".
In the game: 37,275 R and 32,150 R should show lawns and houses over the slate walls, not a green mass.

## 20 Dec, 07:50: Chris's rule for kerbs and broken edge lines (a reason to change road paint)

Chris, 07:44: "I think we're confusing black and white painted kerbs for a broken white painted line at the edge of the road
in a lot of places. It's very hard for you to see from the onboard footage. As a general rule, if we're modelling a raised
kerb, it's likely that it has black and white paint, rather than a broken painted line next to it. Check where we might be
guilty of this and fix it."

This is the written reason for the paint change of T-135: where the build stands a raised kerb and the paint survey read a
broken white edge line along it, the kerb is painted black and white and the line is not drawn. It widens T-101's finding
(the survey's "white dashes beside double yellow" were kerb paint; SEEN in the frames listed there) from the yellow-line
stretches to every raised kerb, on Chris's knowledge of the road (ESTIMATED where no frame settles it). Dashes across
mouths, gateways and laybys, and the listed real lines (K005, K025, K062, K068 in `docs/kerb-form.md`), stay.

Measured from the data (10 m cells, ESTIMATED until the build's rows are read): the survey reads a broken edge line on
13.0 km left and 14.1 km right; 8.1 km left and 10.4 km right of that have no kerb paint row, no yellow line and no kerb
form row: the suspects, among them Lezayre Road 36,040-37,620 L and Braddan to Union Mills 2,860-3,800 R. Cronk-y-Voddy
16,100-17,410 R has no kerb and is probably a real edge line. The lap QA's call to remove black-and-white kerbs at
23,928 L, 26,984 L, 29,022 L and 59,870 L is not acted on.

## 20 Dec 2026: the Mountain's verges round 3, the long-grass band and the verge's own material (T-134, far lane, offline)

**Why** (no road paint, surface or line touched): round 2's reading at 47,250, separate clumps on smooth turf where the
2023 onboard (980.3 s; also 889.6, 945.0, 1,047.6 s) shows a continuous band of long green grass in the first 1-2 m at
the tarmac and straw beyond; and round 2's verge texture had reached the lowland `moor_verge` strips (Brandish,
Cronk-y-Voddy, Rhencullen) and the Bungalow green.

**Change:** `scenery.mountain_band` (six overlapping wandering rows of the long-grass strip, 0.06-1.95 m past the edge,
at most 0.35 m tall, the turf under it greener; the first band of round 2's tufts thinned) and
`scenery.mountain_verge_material` with `texture_budget.items.moor_verge_rough` (the Mountain verge at 42,700-55,950 in
`moor_verge_mtn`, round 2's maps; plain `moor_verge` back on lap 0.40.22's). Details, budget and readings:
`docs/photo-textures.md` "Mountain verges", round 3. Found on the way: `build_track` declares materials in the MTL from
`scenery.COLOURS` and `course.yaml materials`, so a new ground material needs declaring there (done only when drawn).

**Measured** (section builds, `tools/alpha_cost.py`, against round 2): 47,250 -1,996 triangles, -0.12 screens of leaf
overdraw; 45,320 -1,902, +0.10; 50,620 -1,226, +0.09. Brandish section byte-identical with the switches on and off.

**What to judge in the game:** the green band at the tarmac from 43 to 56 km (continuous, not combed rows; its green
against the film's); pop-in where LOD0's six rows switch to LOD1's one at about 60-100 m; the marker posts and fence
wires readable; the material seam at 42,700 and 55,950 (the verge's grain changes there); frame rate on the Mountain.

## 20 Dec, 08:48: build 0.40.22 (patch; not exported)

Built 07:22 to 08:29 at `e88aa9c`; read and backed up (`out/backup/build_lap_v0.40.22`). Holds T-124, T-125, T-127, T-128,
T-129. Worst view 1,036,301 / 737; textures 2,216.7 MB (unchanged); collision 220,394 / 622 / 0. Four marked lines, all
traced (`docs/changes/CHANGES_v0.40.22.md`): the film check's 8 station-sides that left "agree" are T-128's corrections
from both films against older single-film rows (4,840-4,890 R, 21,700 R, 34,110 L), stale rows for T-069; the fence gaps
fell on the left (126 to 100 m) but a new 50 m gap stands at 51,434-51,484 L and 4 m at 48,830 R (edge lane).
`tools/edge_height_audit.py`: hedge over 2 m 27.7 km (was 33.3; the session forecast 27.2). SEEN in the offline renders:
Ballahutchin open as the films; the Mountain's verge straw-olive but smooth; Kate's slabs gone; the cushion plain red;
a broken white edge line beside a raised kerb at 16,800 R, 6,612 R, 7,636 R, 33,300 L, 37,171 L (T-135). Nothing seen in
the game.

## 20 Dec 2026: the Mountain's verges round 3, second pass: the band as one sward, not terraces (T-134, far lane, offline)

**Why** (no road paint, surface or line touched): the coordinator's reading of the first pass (sheets 47,250 and 45,320,
eye 1.2 m): the band's six rows read as terraces, stepped level ridges with a flat face each, and lime against the
film's deeper, slightly bluer green; the 2023 onboard (980.3 s) shows one ragged sward, straw-olive through it at
47,250 L.

**Cause:** long cards at near-constant offsets with level tops and a dark foot each, over the strip art's solid lower
part (alpha 0.9-1.0). Not the ground tint (smooth with distance).

**Change:** `scenery.mountain_band` as short slanted pieces at varied heights, green or straw, the colour toward the
film; `mountain_tufts` 0.15-2.0 m thinned. Details: `docs/photo-textures.md` "Mountain verges", round 3.

**Measured** (against round 2, lap 0.40.23's content): leaf overdraw 47,250 -0.12, 45,320 +0.16, 50,620 +0.24,
48,375 +0.10 screens; triangles down 1,600-3,200 at each. Brandish and Cronk-y-Voddy byte-identical.

**T-138, traced (not fixed):** the black curve seen from 44,301 and 44,810 R (and the dark line on the left skyline)
is scenery `Walls` (renders of lap 0.40.21 with `--hide`: gone with Walls hidden, not with Rail or Water): object
`Walls_181_wall_moor` (s10), a mapped stone wall drawn in `wall_moor` 400-1,400 m off across the open hill (also
`Walls_183/185`). The wall is likely real (the Mountain's hill walls); the fault is that at that range it draws as a
black line. The yellow-orange field at 52,839 R is the far land (`Horizon` objects, gone with them hidden): its
colour comes from the Sentinel-2 image (`pipeline/farland.py`, 16 May 2025), likely a crop or bare field that month,
where the June films show green.

## 20 Dec, 08:36: T-135 built (section builds only; no lap build, no game run)

Road paint change, reason above (Chris's 07:44 rule). Switch `scenery.kerb_edge_paint_t135`, on; `enabled: false` = the
paint of lap 0.40.22. Where the build stands a raised kerb (pavement kerb or lone kerbstone) and the survey's broken white
edge line runs along it, the line is not drawn and the kerb is painted (block colours from the nearest surveyed painted
kerb on that side within 300 m, else black and white). Lap scan: broken edge line 15.72 -> 5.26 km; 10.85 km of guilty runs
(4.30 L, 6.55 R, of which 0.44 L / 1.05 R were dashes drawn beside an already painted kerb); 8.65 km of kerb newly painted;
353 m stays a plain kerb with no line (SEEN in 2023 frames: 19,499-19,678 R, 23,880-23,970 R, 60,130-60,214 L).
Kept: dashes across every mapped road, lane, track and drive mouth, the pit strip, kerb-form none/dropped/flush rows, T-101's
listed lines, and 23,020-23,030 R (SEEN line). Solid edge lines, centre lines, yellow lines, give-ways, the line, heights
and surface are unchanged. Correction to the entry above: Cronk-y-Voddy 16,317-17,403 R is not a real edge line; 2023
355.0 s and the 2025 360 film at full resolution show white blocks on a low kerb, so it is painted.
In the game: Lezayre Road (Milntown 36,860 L), Rhencullen 24,300 L, Sulby, Braddan to Union Mills R, Glen Helen R and
Crosby R kerbs should be black and white with no dashes beside them, dashes only across side-road mouths and drives.
Runs, frames and confidence: `docs/kerb-form.md` "T-135".

## 20 Dec 2026: T-133, faceted lumps and flat hedge walls (section builds only; no lap build, no game run)

No change to the road's paint, surface or line, and no edge lowered: heights as the rows give them (film_check
`--heights-only`: no new miss on eleven sections). The pale pyramids on hedge tops were the crown strip of
`hedges_r4` (top edge up to 0.9 m under the ridge, V notches, 1 m points) and `hedge_billow`'s hard-max crowns; the flat face
at 30,040 R was the 2023 row's set-back 0 winning over car2022's "wooded bank behind a 2 m grass verge".
`scenery.hedge_forms_t133` (all on; false = lap 0.40.23): round_crowns, billow, crown_sprays, fringe_trim, wooded_banks,
relief. Lap ESTIMATED +56,000 triangles (crown sprays), objects equal, worst view about +0.1 %; leaf overdraw at 2,000 and
13,500 unchanged, 59,700 +0.36 %. Details, sheets and what is still blocky: docs/hedges.md "T-133".
In the game: hedge tops at 33,300 R, 3,750 R and 10,640 L from the rider's eye (leafy outline, no pale planes); Quarry Bends
right (a grass verge before the bank); frame rate in the hedged lanes (crown sprays are cut-out cards).

## 20 Dec, 09:52: T-137 built (section builds only; no lap build, no game run)

QA round 2 of lap 0.40.22, objects lane. No change to the road line, heights, width, camber, surface or paint.
Switches, all on: `scenery.paint_t137`, `scenery.qa_buildings_t137`, `scenery.gates_t137` (`config/course.yaml`) and
`race_day.t137` (`config/dressing.yaml`); `false` = as lap 0.40.22. Details, film times and counts:
`docs/race-dressing.md` "T-137".
- Pastel fronts: lap 0.40.22 had 49 of 2,213 buildings in paint colours (36 from 19 film rows reaching every building
  near them, 13 by rule) plus about 30 terrace units, in tones stronger than the films. Now one building per colour row,
  the rest white/cream or the row's plain look, tones toned down, rule paint at weight 0.2; grey tile roofs no longer olive.
- Race week: Ballaugh blue sheeting (R), the Ballacrye scaffold tower, Barregarrow yellow mouth barriers, Ginger Hall
  order (R) and end (L), the Mountain Box blue barrier at the wall's end and the bales in two pairs, Ballaspur continuous.
- Buildings: Barregarrow chapel modelled, Crosby house dark taupe, the Swan's wall whitewashed, Ballahutchin field gate.
In the game: Union Mills, Kirk Michael and May Hill fronts mostly white and cream; check the chapel at Barregarrow and
the blue sheeting at Ballaugh Bridge.
Briefs: edge lane, Handley's 19,000-19,040 R cream wall along the side lane (likely `side_road_boundaries` town flavour;
car 2022 1,119.4 s shows a concrete apron and a grass bank); platform, Greeba 9,650 `air_fence_blue` texture; hoardings,
the Creg 55,380 board art and setback.

## 20 Dec, 10:18: build 0.40.23 (patch; not exported): the kerb paint on the lap

Built 08:56 to 10:01 at `4b8d45c`; read and backed up (`out/backup/build_lap_v0.40.23`). Holds T-135, T-130, T-131, T-134,
T-139. No marked line. Worst view 1,036,983 / 737; textures 2,232.8 MB (+16.1, `moor_verge_mtn`); scenery objects 14,389
(+1,331, the Mountain's tufts and band). **Road paint, MEASURED on the lap** (`build_info.yaml`, `kerb_edge_paint.csv`):
broken edge line 15.28 to 5.25 km; dashes removed 4,272 m L and 5,756 m R; 8,647 m of kerb newly painted; solid edge line
60.81 km and the give-way lines (96 half, 108) unchanged. SEEN in the offline renders at 16 stations: kerbs black and
white with no line beside them; the dashes run across the Milntown side-road mouth. Still drawn beside a pavement kerb:
387 m, each with a reason (kerb-form rows `none` 116 m at 7,285-7,357 R, 23,030-23,052 R, 35,800 L, 38,951 R; flush paint
K025 179 m; dropped and unread 54 m; kept lines 33 m). Under Chris's rule the `none` rows are worth a second look on a
later film pass (ESTIMATED either way). Nothing seen in the game.

## 20 Dec, 10:27: T-136, edges too open (section builds only; no lap build, no game run)

No change to the road's paint, surface, line, heights, width or camber: only the ground beyond the shoulder. Switch
`scenery.edges_open_t136` (all parts on; false = lap 0.40.23). Why film hedges and banks set back behind a verge read as
lawn: the corridor ground beyond the 2 m shoulder may fall at 1 in 2 to the 30 m grid, so they stood with the foot up to
1.2 m under the road and the top hidden (Doran's Bend 13,190-13,250 R, Laurel Bank, Quarry Bends L; lap 0.40.22: 1.7 km of
side-cells). `level_verge` holds the verge in front of such an edge level with the road (SEEN in both films at those
places); ESTIMATED about 6.6 km of road side lap-wide (an upper bound), 4.1 km measured over 25 km of section builds.
Twenty fixes from both films' frames at the QA's places (14,240 R clipped hedge, 15,205 R stone wall, 16,285 R gorse
bank, 21,375 L hedge with trees, 35,642 R untrimmed hedge, 11,100 L, 6,071 R, 33,532 R, 34,624 L, 3,210 L, 31,510 R,
41,617 L, 58,055); the QA was wrong at 250 R, 7,121 R and 12,070 L (nothing changed). Fence gaps 51,434-51,484 L and
48,830-48,834 R closed. Budgets unchanged at 2,000, 13,500 and 59,700. Details: docs/hedges.md "T-136".
In the game: Doran's Bend and Laurel Bank right (a level verge, the hedge and wall standing up behind it), 21,375 L,
14,240 R, 35,642 R; 17,160 R (built on no section); the verge in front of set-back hedges should not be a step or a
terrace; frame rate in the lanes where hedges were added.

## 20 Dec 2026, 10:28: T-138, far field colours and far mapped walls (section builds and offline renders; no lap build, no game run)

No change to the road's paint, surface or line, and none to any wall within 60 m of the centre line. The far sea's colour
is unchanged. `horizon.far_land.june_fields_t138` (on; false = the May 2025 colours of lap 0.40.22): the far land's
mapped field parcels with a hue under 76 (bare soil, straw, flowering crops of 16 May 2025: 9.9 % of the far land seen
from the course, 10.8 % from the Mountain, MEASURED by viewshed) are mapped into a pale yellow-green, order kept, the
barest ones darkened toward the moor's lightness; 50 of 55 far-land tiles change, +0 MB. `scenery.far_walls_t138` (on;
false = the walls of 0.40.22): the black curve over the hill (QA 44,301 R and 44,810 R) was mapped hill walls 150-1,500 m
off showing their shaded face in dark slate, darkened again at the foot (MEASURED, offline renders). Faces over 150 m
from the line go to their own objects per 2 km cell, without the foot darkening, normals bent toward the sky; beyond
2,300 m not drawn. Sections: +14 to +27 objects, LOD0 triangles equal. Details, counts and what still looks dark:
docs/far-view.md "T-138". In the game: 52,800-53,500 R (no orange field), 44,300-44,800 R (no black line on the hill),
and whether far wall cells pop when driving the Mountain.

## 20 Dec, 11:41: build 0.40.24 (patch; not exported): hedge tops and the second QA round's objects

Built 10:18 to 11:25 at `dbbd73d`; read and backed up (`out/backup/build_lap_v0.40.24`). Holds T-133 and T-137. No change
to the road's paint, surface, line, heights, width or camber. No marked line. MEASURED on the lap: worst view
1,037,687 / 736; textures 2,232.8 MB (=); scenery objects 14,390; film check 97.14 %, height misses 21 to 14; leaf
overdraw at 59,700 17.58 to 17.66 (crown sprays); painted buildings kept 30 (22 + 8 rows; the session estimated 20-25),
17 to plain, 26 back to the rule. SEEN in the offline renders at 25 stations: hedge tops rounded, no pale pyramids; the
faces below still large flat planes (33,300 L, 32,950, 19,010 L, 28,512 L, 59,700 L: T-140). Dressing in place at
Ballaugh, Ballacrye, Ginger Hall, Barregarrow, the Mountain Box. Still wrong (T-141): the Halfway House stand is a bare
scaffold with a black board; the Mountain Box's upright bales read as black drums (46,130 R); the roofs at 37,170 L are a
pinkish grey. Chris, about 10:45: no new work today; one final lap (0.40.25) with T-136, T-138, T-143 and T-140, then the
export. About 11:20: Greeba 9,884-10,063 R is a raised kerb, painted black and white; May Hill 38,462-38,530 L and Glen
Helen 10,745-10,755 R are painted in race week (his word, a reason for the paint there; passed to T-143). Nothing seen
in the game.

## 20 Dec 2026, 11:21: T-143, kerb paint corrections from the second reading (lap scans and section builds; no lap build, no game run)

Road paint only. No change to the road line, heights, width, camber, surface, centre lines, yellow lines or give-way lines.

- **Switch:** `scenery.kerb_fixes_t143`, on. `false` restores lap 0.40.24's kerb paint and edge lines; a lap scan showed
  them byte-identical.
- **Source:** the independent QA of T-135 (T-142). Each correction was read again by this session in the 2023 race
  onboard, the witness for race-week paint, and applied only at high or medium confidence. Where the reading did not
  settle it, Chris's rule (a raised kerb is painted, no broken line beside it) stands.

Reason for each kind of change:
- **Plain kerbs** (`plain_m`, 21 runs, 679 m): SEEN in the 2023 race onboard a plain kerb and no line on the tarmac.
  - Crosby after K017: 161.37 s.
  - Kirk Michael, Methodist chapel to the parish church: 486.4-487.6 s.
  - Sulby Methodist church: 627.1 s.
  - Conker Fields: 727.0 s.
  - Others: listed in docs/kerb-form.md "T-143".
- **Lines on the tarmac** (`line_m`, 8 runs, 246 m): SEEN a broken line flat on the tarmac in front of a plain kerb, or
  across a mouth.
  - Highlander 8,008-8,085 R, 0.75 m in: 171.2 s.
  - 22,062-22,150 R: 462.1 s.
- **Kept lines that were wrong** (`painted_m`):
  - The Mitre forecourt 23,005-23,035 R, painted: 481.55 s.
  - C07 19,655-19,678 R, painted: 410.16 s.
- **Solid edge lines** (`solid_m`, 17 runs, 678 m): SEEN a solid line on the tarmac beside a painted kerb. Places
  include Rhencullen, Cruickshank's, the Hairpin, the Gooseneck and Hillberry.
  - T-135 had dropped these with the dashes.
  - They are drawn at the inset seen; the kerb keeps its paint.
- **New painted kerbs** (kerb-form rows T143-01 to T143-09): SEEN a black and white or white-block kerb where the build
  stood none.
  - N02, 94.6 s.
  - Crosby, 160.8 s.
  - Cronk-y-Voddy: a low kerb with white blocks and long plain gaps, 355-366 s.
  - Barregarrow N04 and N09: raised is ESTIMATED; 0.06 m high.
  - The Mitre and K041's end: 481.6-485.2 s.
  - N05 (24,839-24,980 L) was built and then taken out: the 2022 car film shows a line on the tarmac and no kerb there.

In the game:
- the Mitre forecourt and Kirk Michael village (painted, then plain with yellows, then painted again);
- the Highlander's inset line;
- Cronk-y-Voddy's sparse white blocks (16.1-17.4 km R; cannot be section-built);
- Barregarrow's low kerbs (they should not stand proud);
- the solid lines at Rhencullen and Ramsey Hairpin.

Settled by Chris (20 Dec, about 10:55; his word, not a film reading):
- **Greeba K025, 9,884-10,063 R:** a raised kerb painted black and white, no line beside it. Built as kerb-form row
  T143-11; the height is ESTIMATED by the rule.
- **May Hill 38,462-38,530 L:** stays painted.
- **Glen Helen 10,745-10,755 R:** stays painted.

Still open: the A32 start 16,480-16,540 R, and the others listed in docs/kerb-form.md "T-143".
In the game, also: Greeba Castle 9.9-10.1 km R (a painted kerb, no band on the tarmac).

## 20 Dec 2026, 11:22: T-140 step 1, three wall faults on the Mountain (section builds and offline renders; no lap build, no game run)

No change to the road's paint, surface, line, heights, width or camber. Switch `scenery.wall_faults_t140` (on; false =
lap 0.40.23). The black rectangle in the left bank at 44,301 was the foot-band peat scar (data/moor_scars.csv
44,170-44,342 L) painted up the whole drain side and part of the cut face in near-black: now 0.3 m of wet dark brown at
the drain (SEEN 2023 928.6-930.2 s). The wall at 53,469 L stood 11-19 m out and 2.6-4.8 m up: moved to about 9-11 m,
on the bank's crest, top 2.1-3.0 m over the road (SEEN 2023 1101.4-1105.4 s, car 2022 2910.4-2912.0 s, 2025 360
3342.8-3345.7 s). Walls 30-150 m from the line (41,500, 44,810 L, 55,000) no longer read black from 100-400 m: foot
darkening lifted and normals bent toward the sky, eased in with distance; walls beside the car untouched. No object
added. Details: docs/stone-walls.md "T-140". In the game: 44,300 L (a thin dark drain, not a black slab), 53,400-53,650 L
(the wall on the bank's crest, no kink at its ends), and the Mountain's walls 50-150 m off from a distance.

## 20 Dec 2026, 12:14: T-140 step 2, hedge bodies (section builds and offline renders; no lap build, no game run)

No change to the road's paint, surface, line, heights, width or camber. Switch `scenery.hedge_bodies_t140` (on; false =
lap 0.40.23; each part has its own `enabled`). Shaped hedges: bulge, shoulder and top edge drawn in (never out) by
2.4 and 1.2 m noise 0.08-0.22 m deep, top line rising and falling 0.06-0.18 m, pockets darker; the last 1.8 m of a run
drawn in and lowered. Every hedge end, shaped or clipped, closed by a low four-face dome instead of a flat full-height
quad. Clipped hedges: the face drawn in by up to 0.12 m as one sheet, the top wandering 0.08 m. 19,003-19,133 L: one
overgrown hedge under ash trees, high, replacing the survey's "tall clipped hedge" that stood 1.1 m above the bushes in
front as a cut-faced box (SEEN 2023 396.6-397.4 s, car 2022 1116.3-1123.9 s). Objects equal; triangles +12 to +76 a
view; leaf overdraw equal; hedge tops mean -0.01 m. Only 19,010 L reads clearly different; the rest is small against
the texture and sprays. Details and what still reads wrong (22,300 L and 57,025 R called clipped hedge where the films
show wild hedge or none): docs/hedges.md "T-140". In the game: 19,010 L (no box under the trees), hedge ends anywhere
(rounded, not cut), and frame rate in the hedged lanes.
