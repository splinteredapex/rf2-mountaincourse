# Frame rate: budgets and the knobs

The Sim Centre runs triple-screen rigs, so the budget is for a view 180 degrees wide: everything in
draw range that is not behind the car.

| Per view | Budget | How it is counted |
| --- | --- | --- |
| Triangles | 1,500,000 | Objects whose nearest part is in draw range and not behind the car |
| Objects (one draw call each, more with shadows) | 1,200 | The same |
| Texture memory | 1 GB (was 256 MB) | All textures of the lap; they are shared, so this does not change round the lap |

**The TT rig (Sim Centre owner via Chris, 11 Dec 2026):** RTX 3080 10 GB (Chris, 11 Dec: assume 10 GB), Ryzen 7 5800X3D, three
1080p projectors at 120 Hz, 5760 x 1080 in all. **Target: 120 fps on the rig** (8.3 ms a frame). Against the test PC
(RX 7900 XTX, 9800X3D, three 2560 x 1440 screens, 7680 x 1440), estimated, not measured:
- GPU about even: the rig draws 56 % of the test PC's pixels on a card about 60 % as fast.
- CPU the tight part: the 5800X3D is about 20-30 % slower a thread, and rF2's draw calls and physics run on few
  threads, so the object count is the budget that decides it.
- **Pass mark on the test PC: about 160 fps** at its own screens and the same settings (120 x 1.3), worst point
  included (Douglas, 2 km).
- Projectors: lower contrast and different gamma from monitors, so the final look of the road and light is checked on
  the rig itself.

**Texture budget 1 GB (Chris, 11 Dec 2026: "we know we're targeting a 3080")**, stays: Chris (11 Dec) says plan for the 10 GB 3080.
Estimated split of 10 GB at 7680 x 1440: render targets, HDR and shadow maps about 1.5 GB,
32 cars with liveries 2-3 GB, driver and UI about 1 GB, so the track could take more; 1 GB is set by load time, not
memory: every texture is read and uploaded at load, and the warm scene load must stay under 20 s. Spend it where the
eye is: the road (albedo, all tarmacs on PBR), verges, walls and buildings by the road. Check the load time after each
big texture increase. **Load time pass mark (Chris, 11 Dec 2026): warm scene load under 20 s on the test PC** (`windows/load_time.py`, the "scene" column; 11-12 s so far). v16g: textures 404 MB of the 1 GB budget (macro maps 2048; review-v16g: 164 MB of that shows no visible gain, so
1024 again if the load time is tight).

The triangle and object figures are guide values, not measurements; the pass mark is the TT rig's 120 fps above. The
gaming PC run replaces them with real ones: `performance.budget` in `config/track.yaml`.

`python pipeline/rf2_files.py lap` prints the worst point of the lap at each detail setting and writes
`build/lap/draw_budget.csv`: the worst point of each 5 km, by kind of object.

## What keeps the numbers down

- **Draw distance per kind** (`performance.draw_m`): paint 350 m, leaf clusters 350 m, furniture 400 m,
  shrubs 450 m, barriers and bales 700 m, hedges 900 m, walls 1,000 m, buildings 2,000 m, tree crowns
  2,200 m. Each object's `LODOut` is this distance plus its own size, so nothing vanishes while part
  of it is still in range.
- **Trees have two levels**: crossed crown cards out to 2,200 m, leaf clusters only within 350 m.
- **Batches, not single items**: every kind is merged into one object per 100 m of road and material
  (a tree is not an object; the trees of one stretch are). That is what keeps the object count in the
  hundreds with 40,000 trees and 6,500 buildings. The game culls each batch against the view, sides
  included.
- **Detail setting** (`performance.detail`): leaf clusters appear at Full; shrubs and tram rails at
  High; street furniture and water at Medium. Nothing the car can hit depends on the setting.
  *Unconfirmed in the game:* the `VisGroups` numbers used for this.
- **Textures**: DXT1 or DXT5 with mipmaps, one grain per surface kind shared round the whole lap.
- **Shadows** to 500 m (`MaxShadowRange`), mirrors to 500 m, fog out at 5 km.

## Photo-realism phase, engine side (13 Dec 2026; `docs/reviews/rf2-capability-audit.md`, items 2a, 2b, 4, 5, 6)

Every piece has its own switch; set it off and rebuild (or re-run the step named) to get v16u's output back.

| Item | Switch | What it does | Off = |
| --- | --- | --- | --- |
| 2a-1 ground merge | `corridor.ground_merge.enabled` (course.yaml) | The drawn verge of each chunk with a collision verge goes into its 1 km `Terrain_<piece>[_<mat>]` object, one material per object as before; split at `max_tris`. About 250 fewer objects in the worst view | One object per chunk, side and material (rebuild) |
| 2a-2 detail draw distance | `performance.draw_m_material` (track.yaml) | Bark 600 m, doors 500 m, windows 1 km, the rest of the kind as `draw_m` | Delete the key (rf2_files only) |
| 2b two-level instances | `performance.lod.enabled` / `object_lodding` (track.yaml) | Walls and Hedges: LOD0 to `switch_m`, LOD1 to `draw_m` (`ObjectLodding=True`) | LOD1 not built / not written (see below) |
| 4 contact darkening, ground | `scenery.contact_ao.enabled` (course.yaml) | Ground vertex colour darkened near the feet in `build/<section>/contact_feet.npz` | No darkening (rebuild) |
| 3 near detail | `scenery.near_detail.enabled` (+ `hedges`, `walls`, `tufts`) (course.yaml) | Field hedges and rural stone walls: rich LOD0 (section rows, ragged rounded hedge tops; battered walls with copings from the film notes), today's plain shape as LOD1. Needs `performance.lod` on | Plain shape in LOD0 only, as before (rebuild) |
| 5 road maps | `pbr.road.maps` (materials.yaml) | groove, wet, details, marble switched on; wheel tracks 0.3 | Drop a map from the list (`build_mod.py --skip-gmt`) |
| 6 fog and haze variants | `scene_fog.variants`, `sky_variants` (track.yaml) | `build/lap/rf2/variants/`: A/B layout files for `windows/layout_only.py` | Default `.scn`/`.gdb` are v16u's |

The draw budget keeps counting merged verges as verges (4 km, as before), from the `# ground_merge` line in the OBJ.
In the game ground instances carry no `LODOut` in the `.scn`; the GMT's own range (0-3,000 m, the exporter's default)
applies, merged or not.

### Fog and haze A/B (item 6)

`rf2_files.py` writes `build/lap/rf2/variants/`: `fog_exp.scn` (EXP 0.00014, colour 196, 213, 237, the game's
lighting), `fog_exp_half.scn` (0.00007) and `haze_stock.gdb` (HazeBaseScale 0.8, Loch Drummond's, against our 1.2).
Each differs from the default file in that line only. The default `.scn` and `.gdb` stay as v16u's. In the game:
`python windows/layout_only.py --variant fog_exp` (add `--variant haze_stock` for both), back with `--step 0`. If the
fog shows, lower `horizon.far_land.haze_strength`, or the far land is hazed twice.

### Rig settings for the Sim Centre (the track cannot set these; estimated, to confirm on the rig)

Target from 13 Dec: a steady 60+ fps on an RTX 3080 at triple 2560 x 1440 (16.7 ms a frame). Player-side: HDR profile
as the game's default (`player.JSON` "Enable Legacy HDR Profiles": false), Track Detail Full (High if short),
`Auto Detail Framerate` 60 as a safety net, Shadows Medium (casters are grouped so Medium sheds the small ones),
MSAA 2x before 4x at 7680 x 1440 (alpha-tested foliage is the pixel cost).

### Contact darkening (item 4): the file the scenery build writes

`build/<section>/contact_feet.npz`, written at the end of `Scenery.build` (deleted by `build_track` before the scenery
build, so only this build's feet count): `p` (n, 2) foot points every 0.5 m in **world easting/northing** (as the
generators use, before the origin is taken off), `kind` (n,) str (`wall`, `hedge`, `bank`, `building`, `barrier`;
anything else counts as wall), `h` (n,) height. The track's ground is now written **after** the scenery build;
`build_track.load_contact` darkens vertex colour of `Verge*`, `Terrain*` and `SideRoads*` only (never the road, pit
lane or collision verges): `1 - s * exp(-d / falloff)`, the darkest group wins, `s, falloff` from
`scenery.contact_ao.ground` or the audit's values. The log prints feet, vertices darkened and the mean factor within
1 m of a foot (audit: 0.6-0.75 wanted). Pilot test with every wall and hedge vertex as a foot: 0.81.

Object side (`Scenery._contact_objects`): materials the game draws without vertex colour (on an IBL shader with
`VERTEXCOLOR` off: `textures.vertex_colour_ignored()`, from `config/materials.yaml` `pbr.scenery`, the same code that
writes the JSONs) are left alone, so no darkening is written that the game would drop (review-v16v 5: race barriers, air
fences, the timber fence, doors). Switch: `contact_ao.objects.skip_without_vertex_colour`.

What the scenery build writes (Agent B, 13 Dec, `Scenery._contact_feet`): both foot lines (w/2 out from the logged centre
line) of every wall, bank, hedge on the ground and race barrier in `edge_log` (wire fences, tape and open panels left out;
a hedge on its bank counts through the bank), the toe of each Mountain cut slope (not its crest), and every building
footprint. Ground strengths in `scenery.contact_ao.ground`: walls 0.50/1.0 m, hedges and banks 0.55/1.2 m, buildings
0.45/0.9 m, barriers 0.25/0.5 m: pilot mean within 1 m **0.697** (was 0.735 at 0.45/0.9 m).

Object side (`Scenery._contact_objects`, `vcol.contact_factor` / `vcol.split_faces`): the vertex colour of Walls,
Hedges, RaceDay, Buildings and BldBack darkens toward the ground (height above the terrain under each vertex): foot
factor below 0.1 m, smoothstep back to 1 at the fade height; `scenery.contact_ao.objects.kinds` {Kind: [foot, fade m,
[rings]]}: Walls 0.65/1.0 m, Hedges 0.6/1.0 m, RaceDay 0.75/0.8 m, Buildings and BldBack 0.75/1.2 m. Rings are rows of
vertices cut into LOD0 faces at those heights so the fade sits low (Walls 0.4 m, Buildings 0.5 m, never past 19,000 triangles in an object; guard-rail `metal` left out; LOD1 is
darkened on its own vertices). Printed boards, windows, wire and cards are left alone. `bld_render` is on L2IBLSTANDARD
and may not read vertex colour (unconfirmed): check the house feet in the game. `contact_ao.enabled: false` (or
`objects.enabled: false`) gives the previous output.

### Two-level instances (item 2b): how a generator uses them

`Layer.mesh(kind, material, e, n, lod=0)` in `pipeline/scenery.py`:

| `lod` | Goes to | Drawn | With LOD off for the kind |
| --- | --- | --- | --- |
| `0` (default) | LOD0, `scenery_sNN.obj`, object `<Kind>_<chunk>_<mat>` | car to `switch_m` (+ radius, from the object's centre) | car to `draw_m`, as today |
| `1` | LOD1, `lod1_sNN.obj`, object `<Kind>_<chunk>_<mat>_LOD1` | `switch_m` to `draw_m` | thrown away |
| `"both"` | the same faces in both levels (only `.face()`; other reads see LOD0) | car to `draw_m` | LOD0 only |

- Only kinds in `performance.lod.kinds` (Walls 250 m, Hedges 200 m; MoorCover 60 m in v16w only) get levels; Trees,
  Buildings, BldBack use 2a-2. MoorCover (Mountain look v2, `scenery._moor_cover_v2`) marks every LOD0 face near detail
  (`mesh.mark_near`), so `_lod_fill` copies none of it into LOD1: LOD1 is one single-sided card a plant, facing the
  oncoming rider. From v16x MoorCover has one level again: it is cut into 60 m cells (`scenery.chunk_grid`) and drawn
  to `draw_m` 40 + the cell radius, about 80 m (review-v16w 2: whole-chunk objects ~160 m in radius carried cards to
  375 m). After the 0.19.2 lap (pop-in) the plants go by size into MoorCover / MoorMid / MoorTall (80 / 140 / 240 m, cells
  40 / 80 / 120 m, `performance.draw_jitter` +-30 % an object): docs/scenery.md "Pop-in fix". The game reads draw and LOD ranges from the `.scn`, and `export_gmt.py` writes the same ranges into the GMTs
  (`lod_ranges`): change them with a full export. `windows/layout_only.py` now refuses a layout whose two-level
  instances' ranges differ from the installed `.scn` (`--force` to override).
- LOD1 is keyed like its LOD0 partner (same chunk, same `#k` split), so both are measured from one point. Emit a
  segment's LOD0 faces before its LOD1 faces, so they land in the same split.
- Collision hulls (`collision.py`), crowds, film checks and every tool that reads `scenery_*.obj` see LOD0 only.
  Keep LOD1 inside LOD0's footprint: the car hits LOD0's hull.
- LOD1 must have fewer triangles than LOD0, and a LOD1 without LOD0 faces is dropped at write time.
- A collidable instance never gets levels: rf2_files writes it single-level and counts it in the `LOD:` line.
- `.scn` (rf2_files): `ObjectLodding=True`, then two `MeshFile` lines with `LODIn=(0.0) LODOut=(sw)` and
  `LODIn=(sw) LODOut=(out)`, the same `sw` string on both; `VisGroups` and shadows as the kind has them today.
- GMTs (`windows/export_gmt.py`): each GMT's `LOD_In`/`LOD_Out` from its own `MeshFile` line (`lod_ranges`); the export
  stops if any pair has LOD0 Out != LOD1 In (the game refuses the track then: Studio 397, "Export an Object LOD").
- Lint (`rf2_files.lint_lod`, fails the build): ranges match as strings, no level collides, every MeshFile has an OBJ
  object, LOD1 lighter than LOD0, two levels at most, no LOD1 without LOD0.
- Budget: an instance with levels counts one object, LOD0's triangles within the switch and LOD1's beyond. The log
  prints `LOD: n instances with 2 levels; worst view LOD0 x tris, LOD1 y tris`.
- Offline render: `tools/render_offline.py` now draws each instance's level from the `.scn` by default (`--draw game`,
  docs/offline-render.md); with the old `--draw reach`, `--lod far` draws LOD1 where the game would.
- `object_lodding: false` with LOD1 files built: rf2_files writes LOD0 alone with its full range; re-export the GMTs
  (`build_mod.py` without `--skip-gmt`) because each GMT carries its range. `enabled: false` stops LOD1 being built.

### Near detail (item 3): what LOD0 adds

`Scenery._wall` draws a field hedge (the `hedge_shaggy` shape) or a rural stone wall (the `wall_ridge` shape) twice when
`scenery.near_detail.enabled` and its kind is in `performance.lod.kinds`: the plain shape as before into LOD1
(`lay.mesh(..., lod=1)`), and a richer one into LOD0 (`_near_hedge`, `_near_wall`), its faces marked `Mesh.near_f`.
`Scenery._lod_fill` then copies every other LOD0 face of the object into its LOD1, so nothing a generator without a
near shape drew goes missing at the switch; a LOD1 no lighter than its LOD0 is dropped. `Layer.reserve` starts a new
object split before a run's LOD0 is added, so both levels of a run share one split (a run over about 600 m is resampled
more coarsely, to 3 m at most, to stay under 16,000 triangles).
- Only runs within `near_detail.reach_m` (8 m) of the road edge: a field wall or hedge further back is never seen near
  (first lap test with every run and 1.0/1.5 m steps: +4.7 M triangles lap-wide; now +2.9 M).
- Hedges: resampled every 1.5 m; on the face that looks at the road five rows (foot, low bulge to 0.4 m, full bulge at
  half height, shoulder, top edge), a rounded crown, a top ragged at 1.5-4 m (0.04 m clipped, 0.16 m ragged, 0.11 m
  otherwise), a lean wandering by 0.08 m. Never further toward the road than the plain hedge's bulge (the hedges'
  collision hulls are built from LOD0). About 20 triangles a metre against 4-5.
- Walls: resampled every 2 m; faces battered 8 % inward, rows at 0.4 m (the contact ring) and mid-height with stones
  2 cm in and out (inward only); the coping from the film note of the stretch (grass/fern/ivy on top: sod in
  `grass_verge`; railings, hedge or slab on top: flat slab; coping, rounded, mortar: rounded cap; rubble, rough, dry
  stone: stones on edge), else by `coping_share` (cap 0.4, rough 0.35, sod 0.25, ESTIMATED). Cap and slab stand 4 cm
  proud of the face. About 17 triangles a metre against 5.

- **Hedges off from 13 Dec** (`near_detail.hedges.enabled: false`; review-v16v 3): the LOD0 hedge cost about 1.6 M lap
  triangles and the renders at Cronk y Voddy did not change (v16u against v16v; again 13 Dec, section build with and
  without). Hedges are one level again; their form comes from `scenery.hedge_form` (shoulder and crown, +2 quads a 2 m
  segment). Walls keep their LOD0.
- Lap (worktree build, 13 Dec): 31.7 km of wall and 62.8 km of hedge with LOD0 (1,132 runs beyond reach), 378
  two-level instances, lint clean, no object over 20,000. Full-detail worst view (2,000 m) **1,213,920 triangles, 853
  objects** (after item 2: 1,151,792 / 853); LOD0 57 k, LOD1 22 k there. Lap-wide drawn triangles +2.9 M (Walls +0.86 M,
  Hedges +0.97 M, LOD1 copies +0.73 M, Tufts +0.35 M): GMT size and load time to measure (`windows/load_time.py`).
- Tufts (`scenery.near_detail.tufts`, `Scenery._tufts`): two-card clumps of the shrub atlas's long grass, 0.15-0.35 m,
  kind `Tufts` (Full detail only, `draw_m` 100 m, no shadow), 0.8 a metre a side on average in the 0.3-1.5 m band past
  the road edge (in groups, a quarter of the stations bare), and at the road-facing foot of stone walls every 1.5 m
  (half of them). None on pavement, mouths, side roads, the pit strip, or above `moor_bank_above_m` (MoorCover). Pilot:
  2,394 tufts, 19 k triangles over 5 km. Alpha cards at the camera's feet are the pixel cost at 7680 x 1440: keep them
  short and sparse; `tufts.enabled: false` or `detail` to drop them.

## Not done

- Lower-detail copies of buildings and walls for the distance (they are already a few faces each).
- Game instancing of one tree mesh many times: batching draws fewer objects than 40,000 instances would.

## v12 (8 Dec 2026)

New kinds and their draw distances (`performance.draw_m`): Signs 300 m, FarHedges 800 m (High and
Full), FarBuildings 2,500 m (Medium up), FarWoods 3,000 m, Horizon 14 km, Sea always; Poles, Wires,
TreesNear, TreesFar, BldBack, SideRoads from the dressing and junction work. The far distance is
0.51 M triangles in 842 objects for the whole island, 10 km tiles for the ground and 1 km tiles for
the houses, so only a few are in view.

Predicted worst view at Full: 685,000 triangles and 1,075 objects at 2.0 km (Quarterbridge);
Gooseneck 576,000 / 804; Ramsey 532,000 / 783. The object count is the tight budget (1,200). First
things to hide if the frame rate is short: Wires, TreesNear, FarHedges, FarBuildings.

Collision: 2.04 M triangles collide (v11: 3.29 M); predicted `.cbash` 123 MB by proportion to v11's
199 MB. `config/track.yaml`, `collision`.

## v13: separate collision meshes (branch `claude/v13-collision-mist`, not yet in a build)

What the car touches is no longer what is drawn, except the road itself.

| What | Drawn | Collision (never drawn, `Render=False`) |
| --- | --- | --- |
| Road | `RaceSurface_*` | the same mesh: the driving surface is untouched |
| Verges | `VergeL/R_*` | `CollVergeL/R_*` from `build_track.py`: every row kept at the road edge (no crack), rows further out only where the ground departs from a straight line by `verge_tol_m` (2 cm, to 2 m out) or `verge_far_tol_m` (10 cm); same materials at the same places, so grip matches what is seen |
| Walls, hedges, buildings, barriers, poles | as before | `CollSolid_*` from `pipeline/collision.py`: the outline of each chunk's solids, pulled up from base to top; a lid on anything lower than 1.6 m |
| Bridges, and anything over the road (158 objects: lamp arms, footbridges) | as before | themselves, as in v12 |
| Pit lane chunks | as before | themselves |

Knobs: `collision` in `config/track.yaml`; `mesh: false` gives v12 behaviour back.
Build order: `build_track.py`, `collision.py`, `horizon.py`, `rf2_files.py`.

Not proven in the game: that `Render=False` objects with `CollTarget=True HATTarget=True` are driven
on (the timing gates use `Render=False` and work); that the cache size follows the triangle count.

A stock track's 8 MB is for about 5 km of road. v12's predicted 123 MB over 60.7 km is already about
2 MB per km, so the floor for this lap is tens of MB while the road keeps its 1 m rows (486,000
triangles, about 29 MB by the same proportion). The next lever, if load time still fails, is a
collision road within 2 to 3 mm of the drawn one; not done, because it touches the driving surface.

## v13 crowds (8 Dec 2026)

`pipeline/crowds.py` (`docs/crowds.md`): 38,300 people, 4,200 parked cars, vans and bikes, 840 campsite
items, 560 sheep, all on one cut-out atlas, so each 100 m chunk is one object per kind (Crowds High,
Parked Medium, Livestock High). Measured on the full lap build: worst view at Full 693,000 triangles /
1,081 objects at 2.0 km (v12: 685,000 / 1,075). First things to hide if the frame rate is short:
`density_scale` in `config/crowds.yaml`, or raise Crowds to `full` in `performance.detail`.
