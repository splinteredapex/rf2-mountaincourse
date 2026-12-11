# Frame rate: budgets and the knobs

The Sim Centre runs triple-screen rigs, so the budget is for a view 180 degrees wide: everything in
draw range that is not behind the car.

| Per view | Budget | How it is counted |
| --- | --- | --- |
| Triangles | 1,500,000 | Objects whose nearest part is in draw range and not behind the car |
| Objects (one draw call each, more with shadows) | 1,200 | The same |
| Texture memory | 1 GB (was 256 MB) | All textures of the lap; they are shared, so this does not change round the lap |

**The TT rig (Sim Centre owner via Chris, 11 Dec 2026):** RTX 3080 (10 or 12 GB to confirm), Ryzen 7 5800X3D, three
1080p projectors at 120 Hz, 5760 x 1080 in all. **Target: 120 fps on the rig** (8.3 ms a frame). Against the test PC
(RX 7900 XTX, 9800X3D, three 2560 x 1440 screens, 7680 x 1440), estimated, not measured:
- GPU about even: the rig draws 56 % of the test PC's pixels on a card about 60 % as fast.
- CPU the tight part: the 5800X3D is about 20-30 % slower a thread, and rF2's draw calls and physics run on few
  threads, so the object count is the budget that decides it.
- **Pass mark on the test PC: about 160 fps** at its own screens and the same settings (120 x 1.3), worst point
  included (Douglas, 2 km).
- Projectors: lower contrast and different gamma from monitors, so the final look of the road and light is checked on
  the rig itself.

**Texture budget 1 GB (Chris, 11 Dec 2026: "we know we're targeting a 3080")**, provisional until the 3080's memory
(10 or 12 GB) is confirmed. Estimated split of 10 GB at 7680 x 1440: render targets, HDR and shadow maps about 1.5 GB,
32 cars with liveries 2-3 GB, driver and UI about 1 GB, so the track could take more; 1 GB is set by load time, not
memory: every texture is read and uploaded at load, and the warm scene load must stay under 20 s. Spend it where the
eye is: the road (albedo, all tarmacs on PBR), verges, walls and buildings by the road. Check the load time after each
big texture increase. **Load time pass mark (Chris, 11 Dec 2026): warm scene load under 20 s on the test PC** (`windows/load_time.py`, the "scene" column; 11-12 s so far). **Rule of thumb: the test PC must show about 1.7 times the rigs' target** (90 fps on the rigs = about 150 fps on the
test PC, same settings and screens). Texture memory (214 MB of 256) is small against 10 GB.

The budget figures are guide values for 90 fps and more on a mid-range card, not measurements. The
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
