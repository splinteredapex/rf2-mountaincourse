# Windows stage: findings from the first runs

What happened when `docs/windows-toolchain.md` was first run on a Windows PC with rFactor 2. Read
this with that page. Update it after each in-game test.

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



### Real Road on the meshes: not done

`docs/track-settings.md` says Real Road needs the road GMTs exported with *Deform* and a Real Road
shader. `windows/export_gmt.py` still uses the template's `L2DIFFUSET0` shader with no Deform flag.

## Not done yet

- `.rfcmp` package (MAS2 has no command line) and ModMgr install.
- Driving checks 4c to 4g on the v4 build.

## For the Python pipeline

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
