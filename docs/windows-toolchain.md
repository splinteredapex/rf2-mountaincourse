# Windows stage: from the built meshes to one install file

The Linux pipeline ends at `build/lap/`: OBJ meshes per 5 km sector, `objects.csv`, a draft `.scn`
and `.gdb`, and `centreline.csv`. Everything after that needs the game's own tools, so it runs on a
Windows PC with rFactor 2 installed. This page is the plan for that stage and the handover for
whoever (person or coding assistant) scripts it on that PC.

**Status: nothing on this page has been run yet.** The method is taken from reading a working
open-source converter, [HelmetPlusOne/ac2rf2](https://github.com/HelmetPlusOne/ac2rf2) (GPL-3.0),
which does the same job for Assetto Corsa tracks without any paid tool. It is a format and method
reference only. Do not copy its code into this repository: this project is not GPL.

The target is one command, `windows\build_mod.py`, that turns `build/lap/` into
`SnaefellMountain_v0.x.rfcmp`: one file to install.

## One-off setup

| What | Why | Note |
| --- | --- | --- |
| rFactor 2 with Developer Mode | ModMgr.exe, MAS2.exe, a stock `.tdf`, ModDev for testing | Steam, Tools, "rFactor 2 Dev Mode" or launch option |
| Blender **3.6 LTS** | Runs the GMT exporter headless | The exporter supports 3.3 to 3.6 only, not 4.x |
| Studio-397 Blender add-on `io_rf2_gmt_release` | Writes `.gmt` meshes | Free, from the Studio-397 forum "Blender tools" thread |
| Python 3.11+ | Runs the stage | |

3DSimEd is **not** needed (earlier notes said it was).

## Steps the stage must do

### 1. Meshes: OBJ to GMT (Blender, headless)

`blender --background --python windows/export_gmt.py -- build/lap out/Assets/GMTs`

- Import each `track_*.obj` and `scenery_*.obj` with Blender's default axes. The OBJ is written
  y-up; after import Blender has x east, y north, z up. The exporter writes Blender (x, y, z) as
  game (x, z, y), which is the game's x east, y up, z north. No mirroring needed. **Check this
  first** with one sector: the Grandstand pit strip must be on the driver's right.
- Enable the add-on: `addon_utils.enable("io_rf2_gmt_release", default_set=True)`.
- Let the add-on build its own template once (`bpy.ops.mesh.add_rf2_object()`), and copy the custom
  properties it puts on the mesh and its parent empty. The exporter reads those properties.
- One GMT per parent empty. On the empty: `File_Name` = object name, `rFactor = "2B"`. On the mesh:
  `rFactor = "2B"`, `me["Normals"] = 0`, `LOD_In` / `LOD_Out`.
- Materials: build each with the add-on's own node builder
  (`io_rf2_gmt_release.rF2_Nodes_Stuff.CreateNodeTree(mat, ob, "BUMP", shader)`). Every texture slot
  the shader has must be filled, or the scene fails to load. Start with one flat texture per
  material name in `objects.csv`.
- Export with `bpy.ops.export_scene.export_gmt_override(filename=...)`.
- A GMT indexes vertices with 16 bits. Keep every mesh at or below 20,000 triangles; the exporter
  crashes a little above that. `pipeline/rf2_files.py` reports every object over the limit; split
  those in Blender by station before export and add the pieces to the `.scn`.
- GMT output is not byte-reproducible between runs (the exporter leaves uninitialised padding).
  Compare by positions, not bytes.

### 2. Scene and database

`pipeline/rf2_files.py` already writes `SnaefellMountain_Lap.scn` and `.gdb` with collision,
drivable and timing flags per object. Copy them into `out/SnaefellMountain/SnaefellMountain_Lap/`
and add instances for any meshes split in step 1.

Names: SCN instance names at most 31 characters; the venue folder name at most 32.

### 3. Terrain data file (.tdf)

Copy a stock `.tdf` from an installed Studio-397 track and keep its surface definitions. Map our
material names (`road`, `pit`, `verge`, `grass` and so on, listed in `objects.csv`) onto its
existing road, kerb and grass entries. Do not write a `.tdf` from scratch.

### 4. AI line and spots (.aiw)

Generate from `build/lap/centreline.csv` (station, position, width, every 2 m) and
`build_info.yaml` (pit strip position and side). Format facts, from the reference converter:

- Header line `//[[gMa1.002f (c)2015    ]]`, then `[Features]`, `[GRID]`, `[ALTGRID]`,
  `[TELEPORT]`, `[PITS]`, `[Waypoint]`.
- Each waypoint: `wp_pos`, `wp_perp` (unit vector to the driver's **right**), `wp_normal`,
  `wp_width`, `wp_dwidth`, `wp_pathinfo2`, `wp_test_speed`, `wp_score`, `WP_PTRS` (next, previous,
  pit branch).
- An empty `[GRID]` or `[TELEPORT]` crashes the game. Put grid, garage and pit spots on the pit
  strip and the start straight from the centreline.
- Take waypoints every 5 to 10 m (about 6,000 to 12,000 for the lap). `FuelUse` is about
  length in metres times 15.5.
- A 60.7 km lap is far outside what stock tracks use. Expect to tune AI speeds in the ModDev AIW
  editor; get a drivable track with timing first, AI second.

### 5. Package

- MAS archives: `ModMgr.exe -m<out.mas> <folder>\*.*` (in `Bin64`). One for GMTs, one for textures
  and materials, one for the layout files. A MAS file must stay under 4 GiB.
- RFCMP: there is no command line for it. `MAS2.exe` is driven by window messages (WM_COMMAND
  32824, then dialog controls 1109 and 1056) after writing `%APPDATA%\cmpinfo.dat`. Until that is
  scripted, build the package once by hand in MAS2 ("Create single cmp package").
- Install: `ModMgr.exe -i"<file.rfcmp>"`.

### 6. Test order

1. ModDev, one sector only (sector 0, the Grandstand): loads, car sits on the road, pit side right.
2. All sectors: frame rate, any shaking at standstill (precision far from the origin; the lap spans
   about 21 km by 17 km, so the far end is about 10 km from the origin).
3. Timing: a full lap crosses `xsector1`, `xsector2`, `xfinish` in order.
4. Package and install as an `.rfcmp`.

If it fails to load, set `trace=3` and read the end of `UserData\Log\trace.txt`.

## Known risks

| Risk | Sign | Fallback |
| --- | --- | --- |
| About 3.7 million triangles | Low frame rate, long load | Coarser verge and terrain mesh (`config/course.yaml`), shorter draw range |
| Precision 10 km from the origin | Car shakes when parked at Ramsey | Nothing known in rFactor 2; measure first |
| Collision cost of a 60 km drivable surface | Stutter | Narrower collidable terrain; only road, verges and walls collide |
| AIW at this length | AI will not start or crawls | Ship without AI first |
