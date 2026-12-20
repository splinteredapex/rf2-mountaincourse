# Track settings: what can be tuned, and where

Shape comes from data (`config/course.yaml`). Everything else is a setting in two files:

| File | Sets | Written to |
| --- | --- | --- |
| `config/surfaces.yaml` | grip and feel per surface | `.tdf` (on Windows, from a stock one) |
| `config/track.yaml` | Real Road, place and sky, weather, AI, track limits, pits, session, timing, Grandstand | `.gdb`, `.wet`, `.aiw`, meshes |

Change a number, rebuild (`build_track.py lap`, `rf2_files.py lap`, `aiw.py lap`), run
`windows\build_mod.py --skip-gmt --moddev` if no mesh changed. Mesh changes (shaded road, sector
gates, Grandstand) need the full export.

**Status.** Key names come from the Studio-397 developer guide (GDB, WET, TDF and track limits pages)
unless marked *unconfirmed*. None of it has been checked in the game yet. `gdb_extra` in
`config/track.yaml` writes any line to the `.gdb` as is, so a wrong key name is fixed without code.

## 1. Real Road

| Setting | Where | Notes |
| --- | --- | --- |
| Rubber at the start of each session | `real_road.presets` → `.wet` `RealRoadTD/P1..4/Q1..4/WU/R1..4` | `natural` (default, written `"natural"`) = no preset. A name such as `Light` is written `"preset:Light.rrbin"` and that file must be in the layout folder: the game looks nowhere else (confirmed in the game, run 3) |
| Base road grip and fine bumps | `real_road.trackvars` → `.tdf` `[TRACKVARS]` | `RoadDryGrip`, `RoadBumpAmp`, `RoadBumpLen` |
| Damp under trees | `real_road.shaded` → material `tarmac_shaded`, grip in `surfaces.yaml` (`road_shaded`, `Wet: 0.72`) | Tree cover from the canopy-height data, over the road itself |
| Rain | `weather.*.rain_change`, `rain_density` → `.wet` | Default dry |

Not possible from track files, as far as the documentation goes:

- **Drying rate per stretch.** The game dries the whole road by one rule. The shaded surface is the
  stand-in: same dry grip, less wet grip, so tree-covered stretches stay the slippery ones.
- **Rubber build-up rate.** That is the session's Real Road time scale (game UI or `player.JSON`),
  the same for every track.
- **A starting wetness without rain.** Needs a saved `.rrbin` made in the game: run a wet session in
  ModDev, save the Real Road state, put the `.rrbin` in the layout folder and name it in `real_road.presets`.

For Real Road to show at all, the road objects must be named `RaceSurface_*` (they are), exported
with *Deform* ticked and given a Real Road shader. That is a Windows-stage job (`windows/export_gmt.py`).

## 2. Place, sun, sky and weather

`.gdb`: `Latitude`, `Longitude` (middle of the course, from the build), `Altitude`, `RaceDate`,
`TimezoneRelativeGMT = 0.0`, `DSTRange` (British Summer Time), and the haze block (`AirPollution`,
`NightLightPollution`, `Haze*Scale`, written without brackets as the stock tracks do). Session start times are local time. The sun's position follows
from these; nothing else is needed.

**Orientation (checked 13 Dec 2026, 0.19.3).** The model is laid out on the British National Grid (EPSG:27700, Ordnance
Survey; `TO_GRID` in `pipeline/scenery.py`), with its origin at the middle of the lap's box (54.23905 N, 4.50325 W, 6 m
above sea level; `build_info.yaml`). Game axes: x = grid east, y = up, z = grid north (`rf2_files.py`; the OBJs carry
(x, up, -north) and the Blender export swaps them). The start line comes out at 54.1674 N, 4.4793 W, Bray Hill heads
226-238 degrees and Quarterbridge is at 54.1560 N, as on the map. Grid north is not true north: on the island it lies
2.0 degrees west of it (meridian convergence -2.03 at the origin). Every bearing in the model is therefore 2.0 degrees
more than the true one (Grandstand to Snaefell summit 6.2 true, 8.2 in the model; to Douglas Head 159.1 and 161.1; to
Ramsey harbour 20.8 and 22.8). The horizon, sea, land and roads all come from the same grid, so they sit correctly
relative to each other and to the road; only the sun is affected, if the game takes +z as true north: its azimuth is
then 2 degrees off against the scenery, about 8 minutes of sun time, which no one can see. The .gdb has no north or
heading key; nothing to fix. Sun check: on 6 June at 10:45 BST (race start) the sun stands at azimuth 123, elevation 48;
riding down Bray Hill (heading about 228) it is 105 degrees to the left and a little behind, so the houses on the left
(south-east) side throw their shadows across the road to the right. Chris's capture of 13 Dec (`c004_003`, about 430 m)
shows exactly that; a mirrored or turned axis would put the sun ahead or on the right.

`.wet`: five 30-minute slots per session with `Sky`, `RainChange`, `RainDensity`, `Temperature`,
`Humidity`, `WindSpeed`, `WindDirection` (`weather` in `config/track.yaml`).

## 3. AI line and speed

`pipeline/aiw.py` works the fastest path out from the road's shape:

1. **Line**: the smoothest closed line that keeps the car's centre `ai.edge_margin_m` inside the road
   edges (measured widths where the film gave them), and off the pit side beside the pit strip. Solved `ai.line_passes`
   times, each point weighted by (5 m / its spacing) ** `ai.line_even_power`, so the line no longer cuts inside the
   road's own centre at slow corners (12 Dec; `docs/flow-check.md`).
2. **Speed**: corner limit from `ai.grip_g` and radius; less over crests and more in dips (this is
   where the road events act, since they are in the heights); then braking (`ai.brake_g`) and
   acceleration (`ai.accel_g`, `ai.top_speed_kph`) either side of each corner; all times `ai.speed_scale`.

`build/lap/ai_line.csv` lists offset and speed every 5 m. *Unconfirmed in the game:* that a positive
path offset is towards `wp_perp` (driver's right), and that `wp_test_speed` is read rather than worked
out again by the game. If the AI drives the wrong side of the road in corners, flip the sign in one
place (`off` in `aiw.py`). Walls are not separately avoided: the margin from the road edge is the
only clearance, because wall positions are placed by rule, not measured.

## 4. Track limits and pits

`.gdb` (all documented): `CutLeavingScalar` (2.0 car widths; default 0.5), `CutJoiningScalar`,
`CutNextLapThreshPractice/Qualifying/Race` (50000 = never void the next lap), `CutPitlaneLimits*`
(0 = no pit-exit line penalty). There is no documented switch that turns on-track cut detection off
completely; the session's track limits rule (None / Relaxed / Default / Strict) is chosen in the game.

`.aiw` corridors: `limits.legal_beyond_edge_m` and `drivable_beyond_edge_m` set how far past the
road edge counts as track and as escape room.

Pit lane: `pits.speed_limit_kph` → `RacePitKPH`, `NormalPitKPH` (*unconfirmed key names*, from
rFactor 1 files). Pit entry and exit are the `xpitin` / `xpitout` gates at the ends of the strip.

Pit layout (`config/track.yaml` `pits`, read by `pipeline/aiw.py`), across the strip from the road edge:

| Key | Value | Meaning |
| --- | --- | --- |
| `layout` | `boxes_at_wall` | From 12 Dec, as the real pit lane: wall, pit boxes beside the refuelling stands, fast lane, garage spots. `lane_at_wall` (or no key): the layout up to v16r, lane beside the wall and boxes beyond it |
| `wall_gap_m` | 2.1 | Road edge to the pit side of the wall |
| `box_from_wall_m` | 1.8 | Box row centre beyond `wall_gap_m` (3.9 m from the road edge) |
| `box_zone_m` | 3.3 | `wall_gap_m` to the fast lane's near edge (lane 5.4 to 9.4 m, centre 7.4) |
| `lane_width_m` | 4.0 | The fast lane |
| `garage_from_lane_m` | 2.0 | Garage row centre beyond the lane's far edge (11.4 m; the strip is 14 m) |
| `team_spacing_m` | 17.0 | One box per team along the wall; five stand pitches (`grandstand.fuel_stands.pitch_m` 3.4) |

All estimated. `aiw.py` stops if a car on a box would reach into the lane or a garage car past the strip, and prints
the layout it wrote. The strip itself (`config/course.yaml` `pit`) and the gates are not part of the layout.

## 5. Session and timing

- `session.max_vehicles`, `race_laps`, `attrition`, `starting_lights`, `headlights_required`.
- `session.formation_and_start` → `FormationAndStart` (*value meanings unconfirmed*: 0 standing).
- `session.grid.pattern`: `pairs` or `single_file`. The game has no timed interval start;
  `single_file` puts the cars one behind another, and a qualifying session is the true time trial.
- `pits.team_spacing_m`, `garages_per_team`: pit boxes and garage spots along the strip.
- `timing.splits`: two named points (the game has three sectors). Defaults: Glen Helen and Ramsey.
  Ballaugh and the Bungalow are defined and can be swapped in. The gates move with them.

## Grandstand, pit lane and paddock

| Item | Source |
| --- | --- |
| Pit lane on the driver's left, in front of the Grandstand | Map (Grandstand building, fence between road and pit lane) and film (wall in front of the grandstand, left) |
| Pit strip extent, 310 m long and 14 m wide | Fitted between the road and the mapped walls behind the pit lane |
| Pit wall, 150 m | Map: a fence in this position. Height estimated |
| Grandstand and neighbouring buildings | Map footprints. Grandstand height (12 m) estimated |
| Scoreboard opposite the Grandstand | Estimated: not on the map |
| Paddock: hard ground behind the Grandstand plus the mapped playing fields beside it | Fields from the map; the band behind the buildings and its depth estimated |
| Paddock awnings (race-day layer) | Estimated layout |
| Access roads | Mapped service roads (side-roads layer) |

The paddock is ordinary terrain with a hard surface, so it can be driven on; nothing routes the AI there.

## Road paint and race-day barriers

Road paint is in `markings` in `config/track.yaml`; what is drawn, and on what evidence, is in
`docs/road-paint.md`. Temporary barriers and spectator fences are yellow crowd-control barriers
hooked end to end (2.3 m panels, 1.1 m high; `PANEL` in `pipeline/scenery.py`).

## Start lights and pit lights

A race does not start unless the scene has an instance named `StartLight` whose mesh has one lamp
material per starting light, named `RDLTA`, `RDLTB`, ... (found in the game, run 6). The build writes
`track_lights.obj`: a gantry 6 m past the start line with `session.starting_lights` lamps facing the
grid, and a post with a lamp at each end of the pit lane (`PITLIGHTIN`, `PITLIGHTOUT`). Sizes and
position are in `start_lights` in `config/track.yaml`. *Unconfirmed:* what material names the game
looks for on the pit lights; ours is a plain green lamp (`pitlight_lamp`).

## Corner pace notes

`data/pace_notes.csv` (published corner guides, 61 corners; see `docs/pace-notes.md`) feeds three things:

| What | Where it is set | Notes |
| --- | --- | --- |
| Jumps, crests and bumps | `data/pace_events.csv`, same columns as `data/road_events.csv` | A row here replaces the film row with the same `corner` name. Crosby crest is now a jump, the Union Mills bump is larger, Glen Duff has a crest, Waterworks is bumpy. Sizes are guesses 
| | two optional columns (12 Dec) | `full_height` 1: add the whole height even where the logged drives already show part of it (the drives smooth a short dip; Barregarrow bottom, Crosby). `size_at_kph`: size the event for the speed a film shows the place is taken at, not the build's estimate (Ballacrye, 258 kph) |
| Off-camber corners | `camber.overrides` in `config/track.yaml` | Appledene, Black Dub, Sarah's Cottage. The road tilts down to the outside of the bend on top of the crown. The guides give no angle: 3 % (2 % at Sarah's) is a guess |
| AI caution | `ai.caution` in `config/track.yaml` | Ten corners where the guides say to brake early or that catch drivers out: softer braking over the approach and a slower apex |
| Jumps taken flat | `ai.crest_flat_at` in `config/track.yaml` | Built stations and half-lengths where the 2016 record car is flat over a jump (Ballacrye, Crosby): the crest neither caps the AI's speed nor takes its grip |

Speeds in the notes are superbike figures, so none is used as a target. The whole AI profile is set
against one car reference, the 19:15.9 production-car lap (117.5 mph): `ai.grip_g`, `ai.accel_g` and
`ai.speed_scale` are chosen so the predicted lap lands near it.

### Corner positions: the map line decides

Where two data files disagree on where a corner is, the bend on the map line
(`data/centreline_v1.csv`) is the reference. Settled on 7 Dec:

| Corner | On the map line | Was wrong in | Fix |
| --- | --- | --- | --- |
| Quarterbridge | junction bend, tightest at 1,948 m | `pace_notes.csv` (2,650) | station set to 1,948; the two "Quarterbridge approach" commentary rows moved before the bend |
| Braddan Bridge | left at 2,626 m, right at 2,722 m | `pace_notes.csv` (2,890) | station set to 2,626 |
| Creg-ny-Baa | right-hander at 55,458 m | film rows: roadside log had it near 55,100, the commentary anchor at 55,813 | 15 roadside rows between Kate's Cottage (54,264) and Brandish (56,948) re-spaced; the braking-zone surface moved to end at the bend |

`data/pace_notes.csv` is now edited by hand; the one-off generator from PR 9 was retired so it cannot overwrite these corrections.

Moved on 8 Dec from the captions of the open-roads film (`data/corner_names_film.csv`), approved by Chris:
Mountain Box 43,710 to 46,165; Black Hut 46,328 to 47,470; Keppel Gate 53,680 to 54,275; Rhencullen
23,894 to 24,500; Appledene 10,542 to 9,980; Ballaspur 36,366 to 12,580 (it is just after Ballacraine);
Barregarrow split into the top (20,310) and Barregarrow Bottom (20,925, the compression); Hailwood's
Rise (49,710) split from Hailwood's Height (50,686). Re-anchored with them: the three Barregarrow
events, one Rhencullen jump, the Keppel Gate grip surface and the Appledene camber (rows say so in
their notes).

Road events: `damp_patch` rows use the shaded-road surface, `adverse_camber` rows add to
`camber.overrides`, and a `pace_events.csv` row replaces a `road_events.csv` row for the same corner
when both change the height or both are the same kind of event.

## Replay cameras, draw distances and the install file

| What | Set in | Written by | Notes |
| --- | --- | --- | --- |
| TV replay cameras | `config/cameras.yaml` | `pipeline/cameras.py` → `<layout>.cam`, `build/lap/cameras.csv` | 183 tracking cameras cover the whole lap, one trigger point every 50 m. 39 stand at named spots (side, height and distance are estimates), the rest are automatic, on the outside of the bend. Block layout from the Studio-397 guide's example. *Unconfirmed:* Orientation convention |
| Draw distance per kind of object | `performance` in `config/track.yaml` | `pipeline/rf2_files.py` → `LODOut` in the `.scn`, `build/lap/draw_budget.csv` | Distance is from the car to the nearest part of the object. Ground is always drawn. The budget file gives the triangles in range at the worst point of each 5 km |
| Loading screen, thumbnail, map, credits, version | `config/package.yaml` | `pipeline/package_files.py` → `build/lap/packaging`, copies in the layout folder | *Unconfirmed:* the file names the game looks for (`_loading.jpg`, `Thumb.jpg`, `mini.tga`) |

`cameras.py` and `package_files.py` need only the build zip, so they can be re-run on the gaming PC.
