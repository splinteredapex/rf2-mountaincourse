# rFactor 2 capability audit and spec for tonight's build (items 2-6)

13 Dec 2026. Read-only audit of `grip-and-events` at `9962364` (v16u). Target (Chris, 13 Dec): **a steady 60+ fps on an
RTX 3080 at triple 2560 x 1440**, plus the per-view budgets in `docs/performance.md` (1.5 M triangles, 1,200 objects,
1 GB textures). `docs/performance.md` still gives 120 fps on 5760 x 1080 projectors: update it when this lands.

**Seen** = measured tonight from the build (`build/lap/objects.csv`, `draw_budget.csv`, `out/logs/build_v16u.log`),
from the code, or from earlier stock measurements recorded in `docs/pbr-materials.md` and `docs/windows-findings.md`.
**Doc** = from Studio 397's developer guide. **Estimated** = reasoning, not yet seen in the game.

Stock `.scn` files were **not** read tonight. ModDev was off limits. The installed stock and mod tracks
(`Installed/Locations`: Spa 2020, Bathurst24, the Pearson IoM) are compressed `.mas`, with no plain `MeshFile` or
`LODOut` text in them (grep, seen). The `ModMaker.chm` help would not decompile here. So how the game does multi-level
LOD comes from Studio 397's page
[Export an Object LOD](https://docs.studio-397.com/x/kgFDAg) (doc). See 2.1.

## 0. Answer in one paragraph

No, we are not using rFactor 2's graphics to the full. We use the cheap structural features well: batching,
`VisGroups`, per-kind `LODOut`, `ShadowCaster`/`ShadowGroups`, shadow-only hulls, the L2IBLROAD road and the `.gdb`
haze keys. We do not use:
- **multi-level LOD** (`ObjectLodding`);
- the **IBL shaders for scenery** (1 of about 60 scenery materials is on L2IBLSTANDARD; Loch Drummond has 45 on IBL);
- **L2IBLTERRAIN** (splat and anti-tiling);
- **half of L2IBLROAD** (details, groove, wet, marbles: generated but switched off);
- **BC5/BC7** maps;
- **contact darkening** of any kind.

The worst view is also badly shaped. **Of 1,164 objects at 2 km, 483 are ground (184 Terrain, 299 drawn verges) and
382 of those are more than 1 km away** (seen). Merging the drawn verges into their terrain piece frees about 250
objects at no visual cost. That is the headroom the near-field detail needs.

## 1. Capability table

Look gain and cost are estimated. Cost is for the 3080 at 7680 x 1440 (60 fps = 16.7 ms). At that resolution the
GPU is the limit, so pixel cost (overdraw, alpha test, shader samplers) matters more than the triangle and object
counts. The CPU is still the limit on the Sim Centre's 5800X3D at 120 Hz.

| rF2 capability | What stock tracks do (measured) | What we do | Gap | Look gain | fps / load cost | Effort |
| --- | --- | --- | --- | --- | --- | --- |
| Per-instance draw range (`LODIn`/`LODOut` on `MeshFile`) | Doc: the exporter sets LOD In/Out per mesh | `LODOut` per kind + radius; `LODIn` always 0 (seen, `rf2_files.py` 497-508) | None on distance. Detail-only parts (bark, doors, windows) are drawn as far as the whole kind | 0 | Negative: −45 objects and −58 k triangles at 2 km if bark goes at 600 m, doors at 500 m, windows at 1 km (seen, computed) | S |
| Multi-level LOD in one instance (`ObjectLodding=True`, several `MeshFile` lines) | Doc: LOD0 is the first `MeshFile`, LOD1 the next; LOD0's LOD Out must equal LOD1's LOD In or the track fails to load; distances from one point for all levels; `Render` and `VisGroups` belong to the instance. Stock use not measured | Not used: one `MeshFile` per instance; `export_gmt.lod_out` maps instance name to one `LODOut` (seen) | Full | High, because it pays for near detail (item 3) | Saves triangles beyond the switch distance. Adds about 950 GMT files (Walls + Hedges); load time +1-2 s (estimated) | M |
| Batching (one object per chunk × material) | Stock: hand-built objects | 250 m chunks, `chunk_merge` for BldBack, Roofs, Buildings, Walls, HouseTrim (seen) | **Ground not merged.** 299 drawn verge objects + 184 terrain in the worst view, 382 of them beyond 1 km | 0 | **Frees about 246 objects** at 2 km (1,164 → 918; seen, computed) | S-M |
| Detail setting (`VisGroups` 32/33/34/36) | Seen: 32 always; +1 Full only, +2 High up, +4 Medium up | Same pattern (seen, `VIS`) | None. Which level each bit cuts in at is still not seen in the game | | | |
| Shadows (`ShadowCaster=(Static, Solid/Texture)`, `ShadowGroups`, `ShadowObject`) | Seen in stock `.scn` (recorded) | Used per kind; tree hulls as `ShadowObject`; `MaxShadowRange` 500 (seen) | None in kind. Shadow maps never reach a wall foot finely enough to darken it | Mid | Shadow casters are the costliest draw calls | |
| Contact darkening / baked AO (vertex colour) | Stock bakes AO into maps (`_AOS` G about 0.87, seen) and probably into vertex colour (not measured) | Vertex colour carries only km-scale drift and tints (`vcol.py`, seen). Nothing darkens where walls, hedges and buildings meet the ground | **Full** | **High**: walls and hedges sit on the ground, not on it | **Zero**: vertex colour is already written and read | S-M |
| L2IBLSTANDARD / STANDARDBLEND (PBR scenery) | Loch Drummond: 30 + 12 materials on them, 3 L2IBLTERRAIN (seen) | `bld_render` only; everything else on the legacy two-stage shader (seen, `pbr.scenery.materials`) | Large | High: stone, leaves and render respond to the sky | Small per material; maps add textures | M-L (not tonight; it waits on the `bld_render` vertex-colour test) |
| L2IBLTERRAIN (four world-planar albedos, splat, random anti-tiling) | 3 materials at Loch Drummond (seen) | Not used | Full | High on the far moor and fields (repeat) | Small | L (later) |
| L2IBLROAD maps | Seen at Loch Drummond `ROADA_WET`: every map on; details `UV_D`, groove `UV_C`, `USEOVERLAYMASK` with the mask in the wet map's R | albedo, normal, aospec, overlay on; **details, groove, wet, marble off** though generated (`materials_json.road_detail_maps`, seen) | Partial | Mid dry (edge grit, wheel tracks); high wet (darker edges and low spots); the rubber line can build | Small: two more samplers on the road's pixels (estimated < 0.3 ms); textures < 1 MB | S |
| Real Road groove and marbles effects | `RRGROOVE`, `RRMARBLES` on in stock (seen) | Effects on, but `GROOVEMASK` off, so the groove may have nowhere to draw (estimated) | Partial | Mid (dark line in race sessions) | none | S (with the line above) |
| BC5 normals, BC7 albedo | Stock: BC5 `_NM`, `_AOS`, `_MR`; BC7 sRGB albedo (seen) | DXT1/DXT5 (seen) | Format | Low-mid (normal banding) | Same memory; needs texconv | M (later) |
| Foliage translucency, `BILLBOARD: Pointy` | Stock TREES (seen) | Only on IBL materials, which our foliage is not on | Full | Mid (back-lit leaves) | Small | M (with the PBR move) |
| Scene fog (`FogMode` … in `.scn`) | **Stock scenes write none** (seen) | `scene_fog` switch, off, untested (seen) | Untested | Mid (depth), if honoured | Near zero | S (an A/B variant, see 6) |
| `.gdb` haze (`HazeBaseScale` …, `AirPollution`) | Loch Drummond: `HazeBaseScale` 0.8, no brackets (seen) | 1.2, written as stock (seen) | Never judged in the game | Mid | 0 | S (variants) |
| HDR / tone mapping | Player-side profile (`player.JSON` "Enable Legacy HDR Profiles": false, seen); a track cannot ship one | Albedos calibrated to Loch Drummond's levels (seen) | Rig settings not written down | Mid on projectors | 0 | S (doc for the Sim Centre) |
| Reflection and irradiance probes | Stock: a global `IRRADIANCE_PROBE` on every track (recorded) | One global probe + `STATIC01` cube (seen) | Probably fine for a 60 km lap | Low | | |
| Player auto-detail (`Auto Detail Framerate`) | Game option (seen in `player.JSON`) | Not set | Rig safety net | 0 | Saves frames under load | S (Sim Centre setting) |

## 2. Implementation spec, ranked by realism gained per frame-rate cost

Every change is switchable off in config, and the defaults below are the values for tonight. Each item names the
files and functions it touches; "A" and "B" are the two agents (section 4).

### Rank 1 (A): item 2a, free objects: merge drawn ground, give detail parts their own draw distance

Two changes, and neither has a transition that can pop or crack.

**2a-1 Drawn verges into their terrain piece.**
- **What.** A drawn verge object is `VergeL/R_<k>[_<mat>]` where chunk `k` has a `CollVerge` (241 of 244 chunks, so
  it is `scenery_ground` and never collides). Append its faces to the object `Terrain_<(k-1)//4+1>[_<mat>]` of the
  same material. `corridor`/`far_terrain.split_m` is 1,000 m, so 4 chunks make one terrain piece, and pieces line up
  with the 5 km sector files (20 chunks).
- **Where.**
  - In `pipeline/build_track.py`, a pre-pass in `Obj.write` (the class at about line 466) before `_write_one`: rename,
    concatenate vertices, UVs, faces, normals and vertex colours, and re-index.
  - Keep the 3 chunks without `CollVerge` (10 objects, kind `ground`) as they are.
  - Keep `cn` (the shared smooth normals) as computed: merging must not re-smooth.
  - If a merged object passes 16,000 triangles, split it as `Layer` does (`#2`). 5 pieces pass 16 k; the largest
    is 27 k (seen).
- **Config.** `corridor.ground_merge: {enabled: true, verges_into_terrain: true, max_tris: 16000}`.
- **`rf2_files.py`.** Nothing has to change: `Terrain` is already `scenery_ground` with no collision. The
  `coll_chunks` logic for verges still holds for the unmerged ones.
- **Effect (seen, computed with the `draw_budget` method).** Worst view 1,164 → **918 objects**; 38,750 m 914 → 733;
  60,500 m 788 → 643. Triangles unchanged, except that merged verges are now drawn to 13 km instead of 4 km
  (a few thousand far triangles: the log will show it).
- **Not tonight.** Pairing terrain pieces into 2 km pieces gives 833 objects, but 26 pieces pass 16 k and need
  splitting, and culling gets coarser.

**2a-2 Draw distance per kind and material.**
- **Where.**
  - `pipeline/rf2_files.py` `main` and `draw_budget`: the limit becomes
    `draw_m_material.get(kind, {}).get(material, draw_m[kind])`.
  - `material` is already in each row (`scan`). For `#2` splits, strip the `_2` suffix.
- **Config.** `performance.draw_m_material` in `config/track.yaml`:
  `{Trees: {tree_bark_rough: 600, tree_bark_smooth: 600, tree_bark_plates: 600, tree_bark_cherry: 600, tree_bark_birch: 600},
  Buildings: {bld_door: 500, bld_window: 1000}, BldBack: {bld_door: 500, bld_window: 1000}}`.
  Rule: about 1.5 px at 1,886 px per radian (2560 px over the 77.75° `FOV`) and the part's contrast. A 0.4 m trunk
  under a crown is 1.3 px at 600 m; a dark 1.2 m window at 1 km is 2.3 px.
- **Effect.** With 2a-1: **873 objects, 1,149,886 triangles** at the 2 km worst view (seen, computed).
  1.11 M triangles of the lap's 1.70 M tree triangles are bark (seen).
- **Off switch.** Delete the key.

### Rank 2 (B, with a hook from A): item 4, contact darkening baked into vertex colour

Zero objects, zero triangles and zero texture memory. It is the cheapest large gain on the list.

**Ground side.**
- `pipeline/vcol.py`: add `contact(xy, feet) -> factor (n,)`, where
  `factor = 1 - s * exp(-d / falloff)`.
  - `d` is the distance to the nearest foot segment, from a `cKDTree` over points resampled every 0.5 m.
  - `s` is the strength: walls 0.35, hedges and banks 0.40, buildings 0.30, race barriers 0.20.
  - `falloff` is 0.6 m (walls), 0.9 m (hedges, which overhang), 0.5 m (buildings).
  - Multiply the result into the existing `colours()` result, or white.
- `feet` comes from `Scenery.edge_log` (walls, hedges, banks, barriers, with height and base) and the building
  footprints that `_building` places. B writes it to `build/lap/contact_feet.npz` at the end of `Scenery.build`.
- **Order (A, `build_track.py`).** Today `obj.write(out / "track.obj")` (about line 1441) runs **before**
  `scn.build(...)` (about line 1453). Move the write after the scenery build. Then pass the feet into
  `_write_one`, which calls `vcol.contact` for ground materials only. That means names starting `Verge`,
  `Terrain`, `SideRoads`, never `RaceSurface`: the road surface is untouched.
- **Mesh density.** The verge mesh has columns at 0.05, 0.5, 2, 5 m … and rows every 5 m beyond 0.5 m
  (`coarse_rows` 5). So the darkening is a 0.5-2 m band, smeared about 5 m at gate gaps (estimated: acceptable).
  Do not densify the mesh tonight.

**Object side (B, `scenery.py`).**
- **Walls, banks, hedges** (`_wall` and its helpers): darken the vertices on the bottom 0.4 m to about 0.65 and fade
  to 1 by 1.0 m. Add one vertex ring at 0.4 m where a face spans its whole height today (+2 triangles per segment
  face). Hedge faces under an overhang (`_hedge_over_bank`): 0.6 at the foot.
- **Buildings** (`_building`): one ring at 0.5 m; 0.75 at the foot.

**Shader caveat.** Vertex colour is read by the legacy two-stage shaders, which carry the km drift today (estimated
strong). `bld_render` is on L2IBLSTANDARD with `VERTEXCOLOR` on, which is still unconfirmed (`docs/pbr-materials.md`).
So the building AO may not show on rendered houses: note it in CHANGES as a thing to check.

**Config.** `scenery.contact_ao: {enabled: true, ground: {walls: [0.35, 0.6], hedges: [0.40, 0.9], buildings: [0.30, 0.5],
barriers: [0.20, 0.4]}, objects: {foot: 0.65, ring_m: 0.4, fade_m: 1.0}}`.

**Verify.** `tools/render_offline.py build/lap <st> out/renders/ao/<st>_after.png` (it multiplies vertex colour) at
14,700, 16,780, 23,400, 28,500, 37,690, against the v16u renders at the same stations. Also: the build log's mean
vertex colour of ground within 1 m of a foot, which should be 0.6-0.75.

### Rank 3 (A builds the plumbing; B fills it): item 2b, two-level instances for Walls and Hedges, the budget for item 3

Tonight only kinds that are all `visual` (never `CollTarget`) get levels: **Walls** (766 objects, all visual,
collision via `CollSolid`) and **Hedges** (188, all visual). Trees, Buildings and BldBack use 2a-2 instead. Never put
levels on a drivable or collidable instance (road, verge collision, gates, the 5 solid Buildings).

**2b-1 OBJ naming and files (A).**
- `Layer.mesh(kind, material, e, n, lod=0)` in `pipeline/scenery.py`. Parts with `lod=1` are keyed separately. LOD0
  and LOD1 of one instance must cover the same chunk, so they share its centre, as the game measures both from one
  point (doc).
- `write_obj` writes LOD1 parts to their own files, **`lod1_sNN.obj`** (not `scenery_*`), named
  `<kind>_<chunk>_<mat>_LOD1`. Every other tool that globs `scenery*.obj` (`collision.py`, `crowds`,
  `tools/accuracy_check.py`, `film_check`, `normals` welding) then ignores them, so no duplicate hulls or edges.
- `rf2_files.scan` adds `lod1*.obj`. `export_gmt.main` adds `lod1_` to its file filter.
- A LOD1 mesh with no LOD0 partner is an error, and so is a name over 31 characters. Check both in `rf2_files`.

**2b-2 `.scn` lines (A, `rf2_files.main`).**
- For a row with a LOD1 partner and `performance.lod.enabled`:
  - `sw = lod.kinds[kind].switch_m + radius_LOD0`, rounded `f"{sw:.1f}"`;
  - `out = draw_m[kind] + radius_LOD0`, the same as today.
- Write:
  ```
  Instance=Walls_041_stone_wall
  {
    ObjectLodding=True
    MeshFile=Walls_041_stone_wall.gmt CollTarget=False HATTarget=False ShadowCaster=(Static, Solid) ShadowGroups=(15) LODIn=(0.0) LODOut=(476.0)
    MeshFile=Walls_041_stone_wall_LOD1.gmt CollTarget=False HATTarget=False ShadowCaster=(Static, Solid) ShadowGroups=(15) LODIn=(476.0) LODOut=(1226.0)
  }
  ```
  - `VisGroups` goes on the instance (none for Walls; Hedges are visual, so `VisGroups=(32)` as today).
  - Shadows on both levels. The switch is inside `MaxShadowRange` 500 m for the near side of a 2-chunk wall, so the
    shadow must not vanish at the switch.
  - The doc example has no `LODIn`/`LODOut` on the lines (they live in the GMT). Writing both is safe only if they
    are **identical strings** to the GMT values (next step).
- `objects.csv` gains `lod` (0/1) and `lod_of` (LOD0 name).

**2b-3 GMT export (A, `windows/export_gmt.py`). This is critical.**
- Replace `lod_out(scn)` (instance → first `LODOut`) with `lod_ranges(scn)`: **GMT file name → (LODIn, LODOut)**,
  parsed from every `MeshFile=` line.
- In `export_file` set `e["LOD_In"], e["LOD_Out"] = ranges[name]`.
- Today a LOD1 GMT would match no instance and get the default `LOD_Out` 3000 with `LOD_In` 0. That is the
  documented load error (LOD0 Out ≠ LOD1 In).
- If `tools/gmt_normals.py` can read the header, extend it to print the GMT's LOD range, and check every
  `ObjectLodding` pair after export.

**2b-4 Budget (A, `rf2_files.draw_budget`).**
- An instance with levels counts **one object**.
- It counts LOD0's triangles while `dist(car, centre) < sw`, otherwise LOD1's.
- Print a new log line: `LOD: n instances with 2 levels; worst view LOD0 x tris, LOD1 y tris`.

**2b-5 Build-time lint (A, in `rf2_files` `problems`; it fails the build).**
- Every `ObjectLodding` instance has its LOD0 `LODOut` string == LOD1 `LODIn` string.
- No `CollTarget=True` on any level of an instance with levels.
- Every `MeshFile` has an OBJ object.
- LOD1 triangles < LOD0 triangles.
- At most 2 levels.

**Distance bands (config `performance.lod`).**
```yaml
lod:
  enabled: true
  object_lodding: true        # false: write LOD0 only, with today's single range (needs a GMT re-export: the GMT carries the range)
  kinds:
    Walls:  {switch_m: 250}   # LOD0 0-250 m (+radius): coping, batter, stone relief, foot ring; LOD1 to 1,000 m: plain extrusion
    Hedges: {switch_m: 200}   # LOD0 ragged volume and leaf cards; LOD1 today's slab, top lowered by 0.15 m
```
`Walls` keep `chunk_merge: 2` (500 m objects, radius about 176 m median). So the switch is measured from the
centre: LOD1 shows only once the wall's centre is 250 m + radius away. That is conservative (no coarse wall
near the car) but saves less.

**Expected worst-view effect of rank 1 + 3 + item 3 (estimated).**
- Objects about 873 → 890-950. New near kinds (tufts) add a few; LOD adds none.
- Triangles 1.15 M → about 1.25-1.30 M. Item 3 adds about +100-150 k within 250 m; LOD1 takes about 15-30 k off walls
  and hedges at 250 m-1 km (they are 56 k + 12 k in the 2 km view today).
- **Hold:** at Full, ≤ 1.40 M triangles and ≤ 1,050 objects at the worst view. That keeps 100 k triangles and 150
  objects in reserve for the unmeasured frame rate. At Medium, ≤ 1.30 M.

### Rank 4 (B): item 3, near-field 3D on Walls and Hedges first, then verge tufts, then houses

All of it goes into LOD0 meshes, **in existing materials**, so no new objects. Each part has its own switch under
`scenery.near_detail` in `config/course.yaml`.

1. **Hedges** (`_wall`, the `mat == "hedge"` branches) (`hedges: {ragged_top: true, ...}`).
   - **Volume.** 3-5 lateral columns with a bulged cross-section: +0.15 to 0.3 m at mid-height, held inside the
     bank foot as `_hedge_over_bank` does now (hedges collide through `CollSolid`, so the hull must not grow toward
     the road).
   - **Ragged top.** Height noise ±0.25 m at 1.5-4 m wavelength, plus 0.3-0.6 m dips every 8-25 m. Seeded by
     `rng_for` from position, so builds repeat.
   - **Gaps.** None new: openings stay from the film survey.
   - **Cost.** About 3× today's hedge triangles within 200 m. Review-v16u rank 4 and plan 7: low, uneven hedgerows
     on banks; check Cronk y Voddy 16,780 m against film frame 358.1 s.
2. **Stone walls** (`walls: {coping: true, batter: 0.08, relief: true}`).
   - **Batter.** Faces lean in 8 % (Manx dry stone walls taper; estimated).
   - **Coping.** A 0.12-0.2 m upright-slate or rounded-turf top, wider than the wall by 0.04 m each side, in
     `stone_wall` or `grass_verge` (whichever the survey row gives).
   - **Relief.** Vertex jitter of ±2 cm on the face, with the 0.4 m ring from rank 2.
   - Leave the collision hull (`CollSolid` from drawn solids) unchanged, built from LOD0. Batter and coping stay
     inside today's footprint plus 4 cm, or `collision.py` grows the hull: check `near_edge_m` does not change by
     more than 0.05 m.
3. **Verge tufts** (`tufts: {enabled: true, per_m: 1.2, draw_m: 100, height_m: [0.15, 0.35]}`).
   - **Kind** `Tufts`, cut-out cards from the existing `veg_shrubs`/moor atlas: no new texture.
   - **Placement.** In the 0.3-1.5 m band off the road edge and at wall and hedge feet, both sides, only where the
     ground is grass (`face_material`). None on the Mountain's `moor_verge` (it has `MoorCover`).
   - `performance.detail: {Tufts: full}` (`VisGroups` 33), `draw_m: {Tufts: 100}`, no shadows. That is about 2-4
     objects in view.
   - **Pixel cost.** Alpha-tested cards at the camera's feet are the overdraw risk at 7680 x 1440 MSAA 4×. Keep them
     short and sparse.
4. **Houses** (`_building`) (`houses: {reveals_m: 0.08, sills: true, gutters: true}`). Only if time remains.
   - **Reveals.** Recess each `bld_window` quad 0.08 m, with 4 reveal faces in the wall material.
   - **Sills, gutters** (0.1 m boxes) in `HouseTrim` (draw 250 m, exists; `bld_wall` material).
   - Not on the 5 solid Buildings.
   - Windows already go at 1 km by 2a-2.
5. **Tree crowns.** Not tonight. `TreesNear` clusters already carry the near crown. More crown cards are pixel cost.

**Verify.** `tools/render_offline.py` at 14,700, 16,780 (hedges), 23,400 (houses), 28,500, 37,690, and 50,000 (moor:
no tufts). LOD1 is not in the offline render. **A adds `--lod far`**, which swaps each instance whose centre is
beyond its switch to its `_LOD1` object. Render 2,000 m with `--reach 1200 --lod far` to see the far walls, and look
for gaps or floating walls where LOD1 meets LOD0.

Budget gate: the draw budget line at Full ≤ 1.40 M / 1,050, and the per-kind columns in `draw_budget.csv` for Walls,
Hedges and Tufts.

### Rank 5 (A): item 5, road shader maps

The maps already exist. `materials_json.road_detail_maps` writes `smc_road_Rdt` (R dust, G wheel tracks, B wear,
A low spots), `smc_road_Gr` (groove allowance, all 1), `smc_road_Bwm` (R overlay mask = 1, G wet) and `smc_road_Mdm`.
`road_json` turns each switch on from `pbr.road.maps`.

**Change.** `config/materials.yaml` `pbr.road.maps: [albedo, normal, aospec, overlay, groove, wet, details, marble]`,
with `wheel_track_strength` **0.3** (was 0.6) and `dust_edge` 0.07 for tonight.
- `wet` turns `USEOVERLAYMASK` on. The mask's R is 1, so the overlay is unchanged (read the DDS mean to confirm).
- Keep `ROADDETAILSFROMUV` `@Undef`, as now.

**Why it is safe.** The JSONs install with `build_mod.py --skip-gmt`, so the fallback is one config line and a
minute. Each map can be dropped from the list alone.

**Risk.** What each channel of the details map does in the shader is estimated, not measured. The stock road puts
details on `UV_D`; we put them on `UV_C`. Before the drive, the Windows side should read (read-only) the channel means
of Loch Drummond's road details map and compare. Do not touch the road albedo, paint or line (CLAUDE.md).

**Verify offline.**
- JSON diff against v16u: only the four switches and the `USEOVERLAYMASK` line change.
- `python pipeline/textures.py lap --only smc_` log: the map sizes are under 1 MB.
- `render_offline` cannot show these maps. For Chris's checklist in CHANGES: dry road unchanged in tone; slight grit
  at the edges; in rain, wetter edges and low spots; with Real Road, the groove line appears in race sessions.

### Rank 6 (A): item 6, sky, haze and fog as switchable A/B variants, not a default change

None of this can be judged offline (fog and haze are game-side; `docs/far-view.md`), so tonight's build ships it as
variants that Chris can swap in a minute with `windows/layout_only.py`.

`rf2_files.main` also writes `build/lap/rf2/variants/`:
- **`fog_exp.scn`.** `scene_fog.enabled: true`, EXP, density 0.00014, colour (196, 213, 237), with the game's
  lighting (no `FIXED_LIGHTING`). The v14 over-exposure came from our own sun and ambient, not from the fog line.
- **`fog_exp_half.scn`.** Density 0.00007.
- **`haze_stock.gdb`.** `HazeBaseScale` 0.8 (Loch Drummond's) against our 1.2.

The default `.scn`/`.gdb` stay as v16u's. The variants differ only in those lines: generate them from the same
`lines` list. Config: `scene_fog.variants: [0.00014, 0.00007]`, `sky_variants: {haze_stock: {HazeBaseScale: 0.8}}`.

If fog is honoured, lower `horizon.far_land.haze_strength`, which is already baked into the far maps, or the far land
gets hazed twice.

Write a short "rig settings" note in `docs/performance.md` for the Sim Centre: HDR profile, Track Detail,
`Auto Detail Framerate` 60, Shadows Medium, MSAA. The track cannot set these.

## 3. Risks

| Risk | Could break | Keep conservative |
| --- | --- | --- |
| `ObjectLodding` ranges mismatch between GMT and `.scn` (LOD1 GMT getting the 3000 default) | **Track fails to load** (doc) | 2b-3 and the 2b-5 lint are mandatory. One level pair only. Walls and Hedges only. Round to 0.1 m in one place and reuse the string |
| `ObjectLodding` not honoured, or behaving differently from the doc (stock use not measured) | Walls or hedges drawn twice (z-fight) or missing | `performance.lod.object_lodding: false` gives one level back (GMT re-export of `scenery_*` and `lod1_*`, no other change). Log the GMT export time so the fallback cost is known |
| A collidable instance given levels | Car through a wall, or no collision cache | Lint: no `CollTarget=True` with levels. LOD1 files outside every tool that builds collision |
| Ground merge breaks normals or vertex colour at the verge-terrain seam | Visible seam lines, dark stripes | Merge after normals and colours are computed; never re-smooth. Render 14,700 and 2,000 before/after. Keep the 3 non-`CollVerge` chunks out |
| Merged ground pieces over 20 k triangles | GMT exporter crash (`MAX_TRIS`) | Split at 16 k. `rf2_files` already reports objects over 20 k |
| Moving `obj.write` after `scn.build` in `build_track.py` | Something between the two reads `track_*.obj` from disk | A checks for readers of `out/track*.obj` between lines 1441 and 1453 before moving it |
| Near-field foliage overdraw (hedge cards, tufts) | **GPU-bound fps drop at 7680 x 1440 MSAA 4×**, the 60 fps target's real limit | Tufts Full-only, ≤ 100 m, ≤ 0.35 m tall. Hedge volume from geometry, not more cards |
| Batter and coping widen walls into `CollSolid` hulls | Collision closer to the road than the drawn wall face | Batter inward only; coping +4 cm; `near_edge_m` change check |
| Road `details` channel meanings estimated | Odd road tone (the driver rates the road highly) | Wheel tracks 0.3; each map separately removable; fix is `--skip-gmt` |
| Load time: +about 950 LOD1 GMTs (Walls + Hedges), offset by fewer ground GMTs (about 1,400 drawn verge objects merged away) | Warm load over 20 s | Net GMT count about flat (estimated). Measure with `windows/load_time.py` at the first drive |
| Everything above unseen until Chris drives | Several unknowns land at once | Each piece has its own config switch, and CHANGES lists them in the order to switch off. Default fog off, haze as v16u |

## 4. Two-agent split

| Agent | Owns (files) | Items, in order |
| --- | --- | --- |
| **A: engine and budget** | `pipeline/build_track.py`, `pipeline/rf2_files.py`, `windows/export_gmt.py`, `pipeline/materials_json.py` (config only, if any), the `Layer`/`write_obj` LOD plumbing in `pipeline/scenery.py`, `tools/render_offline.py` (`--lod far`), `config/track.yaml` `performance`, `scene_fog`, variants | 2a-1 ground merge; 2a-2 material draw distances; 2b plumbing (OBJ naming, `.scn` lines, GMT ranges, budget, lint); the contact hook in `_write_one` and the write-order move; item 5 road maps; item 6 variants |
| **B: look, near field** | `pipeline/scenery.py` (`_wall`, `_building`, new `_tufts`; not `Layer`/`write_obj`), `pipeline/vcol.py` (`contact`), `pipeline/street_furniture.py` if barrier feet need it, `config/course.yaml` `scenery.near_detail`, `contact_ao` | Item 4 contact feet and the object-side AO; item 3 hedges, then walls (LOD0 rich, LOD1 plain, via `lay.mesh(..., lod=1)`), then tufts, then houses if time remains |

**Contract, agreed first.** A lands the `Layer.mesh(..., lod=...)` signature and the `lod1_*.obj` writing in its
first commit, with LOD1 empty when nothing calls it. B builds against that. `build/lap/contact_feet.npz` holds
`{p: (n, 2) foot points every 0.5 m, kind: (n,) str, h: (n,)}`. B writes it; A's writer reads it if it exists.

**Merge order.** A first (it frees the budget), then B, then one full build. The build log must show the Full-detail
line at ≤ 1.40 M triangles / 1,050 objects, the lint clean, and the LOD line.

Source: Studio 397, [rFactor 2 Developers Guide, "Export an Object LOD"](https://docs.studio-397.com/x/kgFDAg)
(ObjectLodding, LOD In/Out matching, per-instance `VisGroups`/`Render`).
