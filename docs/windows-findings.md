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
| 2 | Not run yet (axis fix). |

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

## .tdf

A copy of the stock `ModDev\Locations\Joesville\Joesville_Speedway.tdf`, with our material names
added to the `Materials=` line of stock surfaces (`SURFACES` in `windows/build_mod.py`): roads
(`road_*`, `carpark`, `hardstanding`), painted kerb (`kerb`, `pavement`), grass (`field`, `lawn`,
`grass_terrain`, `water`), rough grass (`woodland`, `scrub`), gravel (`sand`), concrete walls
(walls, `hedge`, `bank`, `rock`), hay bales (`straw`), tyre wall (`air_fence`), guardrail
(fences, barriers, banners). Grip is stock; nothing tuned.

## Not done yet

- `.rfcmp` package (MAS2 has no command line) and ModMgr install.
- Driving checks: pit strip on the driver's right, timing gates in order, frame rate, shaking far
  from the origin, AI.

## For the Python pipeline

Nothing yet: no generated file needed a hand edit.
