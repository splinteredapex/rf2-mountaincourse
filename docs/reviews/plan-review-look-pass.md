# Plan review: the look pass (after v16q)

11 Dec 2026. Independent check of the seven-step look plan. Read-only; nothing was built or run.
**Seen** = read from a file or a capture today. **Estimated** = inferred, not tested in the game.

## Verdict

The diagnosis is half right. Materials matter, but the "1997" look in the v16q captures comes first from
**what the textures show** (procedural patterns, not photographs) and from **vegetation and people built as
solid shapes**, and only then from the shader. The plan converts the procedural textures to PBR (step 4)
before replacing them (step 5), which polishes art that is about to be thrown away. CC0 photo sets for 14
surfaces are already on this PC and v16q did not use them. Swap the order, prove the look on one kilometre
before converting the lap, and move trees and hedges ahead of facades and clutter.

## What the captures show (seen)

Frames: `out/capture/drive_20261211_2103_20261211_2103/c003_015, c004_018, c005_005, c006_022, c007_013`.

| # | What makes it look old | Where |
| --- | --- | --- |
| 1 | Stone walls and sod banks are Voronoi cells with pale mortar: plainly computer-made | c004_018 right, c006_022, c007_013 |
| 2 | Verges and banks are a confetti of large leaf blobs in lime and yellow | c005_005 left, c007_013 |
| 3 | Tree crowns are solid blobs with painted leaf dots, no see-through, no light through the leaf | all |
| 4 | Hedges are extruded boxes: flat tops, knife edges, one flat colour per face | c005_005, c007_013 |
| 5 | Spectators are low-polygon figures and flat cut-outs a few metres from the camera | c004_018, c006_022 |
| 6 | Blank white boxes and board backs with no texture | c003_015 right, c006_022 centre |
| 7 | Buildings: flat walls, saturated yellow brick, no reveals, no grounding where wall meets grass | c007_013 |
| 8 | Far trees are as lime as near ones: little colour loss with distance | c004_018, c007_013 |

Shadows do work: walls and trees shade the road in c004_018 (right of centre). The road and paint look good.
The sky is fine. Anti-aliasing is on (`MSAA=4`, seen in ModDev `Config_DX11.ini`), so "polygonal" is the
shapes in rows 3 to 5, not jagged edges.

## Where the brief's evidence is wrong or incomplete (seen)

- **"Albedos are not too bright" misses saturation and hue.** Our crown is (51,70,34): saturation 0.52, hue
  92 degrees. Loch foliage (71,81,50) is saturation 0.38, hue 79. Ours is darker but a third more saturated
  and greener-yellow. `c_hedge` 0.52, `b_grass_verge` 0.48, `b_bank` 0.41.
- **Buildings are too bright.** `b_bld_render.dds` is pure (255,255,255); `b_bld_brick_buff.dds` is
  (248,218,163), value 0.97. No real wall is above about 200.
- **The detail map is not mid-grey.** `d_verge.dds` averages 189, not 128, so base x detail x 2 brightens by
  about 1.5 (bank 98,114,68 becomes about 145,169,100: lime). Estimated to hold for other `d_` maps; check.
- **Every surface in v16q is procedural**: `build/lap/textures/materials.json` gives `source: procedural`
  for 91 of 141 materials, including stone_wall, grass_verge, hedge, tree_crown, bld_render.
- **Photo sets are already fetched**: `private/photo_textures/` holds 2048 px albedo, normal and roughness
  for bark, brick, concrete, forest, gravel, lawn, moor, pasture, render, rockface, slate, stone, tarmac,
  verge (Poly Haven / ambientCG, CC0). `pipeline/textures.py lap --photo` exists; handoff item 10 says the
  photo set "was not wired in".
- **The film sheets have no build frame.** `out/sheets/01_Bray_Hill.jpg` and `09_Glen_Vine.jpg` say "our
  build: no still within 40 m". Step 1 cannot be done from them as they stand.

## What Loch Drummond does that we do not (seen, files read only)

| Area | Loch Drummond | Ours (v16q) |
| --- | --- | --- |
| Albedo source | Photographic; BC7 sRGB (`dx10:99`) | Procedural; DXT5 |
| Normal, AO/spec, metal/rough | Separate maps, all BC5 | Normals in DXT1; the pipeline writes only DXT1 and DXT5 (`textures.py` lines 12, 72-99) |
| Trees, shrubs | `L2IBLSTANDARD`, `BILLBOARD: Pointy`, `TRANSLUCENCY` and `TRANSLUCENCYALBEDO` on, cut-out alpha (chroma key flag), 4096 x 2048 atlas, `ShadowCaster=(Static, Texture)` | Solid crown meshes, legacy bump shader, no translucency; crowns do not cast (invisible hulls do, within 60 m) |
| Tree line | `TREEWALL` cut-out strip with translucency | Solid far canopy |
| Grass | `L2IBLTERRAIN`: four grass albedos, splat map, `SPLATTERPATTERNRANDOM` (breaks tiling), two normals, `BAKEDSHADOWS`, translucency | One macro x one detail map |
| Verges, buildings | AO map on its own UV (`AOSPECUV: UV_C`) in `TERRAIN_VERGES`, `CASTLE` and others | No AO anywhere |
| Two-layer surfaces | 12 `L2IBLSTANDARDBLEND`: a second albedo, normal and roughness set blended by `MultiplySquare` or `Overlay` (dirt, wear) | None |
| Crowd | `BILLBOARD: Cylindrical`, 4096 x 2048 photo atlas with normal map | Figures and flat cards |
| Vertex colour | `VERTEXCOLOR` and `VERTEXALPHA` are flags of `L2IBLSTANDARD`; all 30 Loch materials leave them `@Undef`. `AlbedoTint` per material is there too | Colour comes from vertex colour |
| Texture memory | About 876 MB for 3 km | About 288 MB for 61 km |
| Probes | Global irradiance probe plus one pit-lane probe; static cube map; planar `REFLECTEDENV` | One global probe and one static cube map, both at the start line |
| Sun, haze | `HazeBaseScale=0.8`, 12:00 in March at 56.8 N | 1.2, 10:20 in June: not the cause |
| Post-processing | Same ModDev settings as ours (`EPostProcessingSettings=1`) | Same: not the cause of the difference |

So the brief's risk "IBL shaders may ignore vertex colour" has an answer in the files: the shader has a
`VERTEXCOLOR` switch. Stock never turns it on, so how it behaves is **estimated** until one material is
tested. The fallback, `AlbedoTint`, costs one material per colour.

## The plan, step by step

| Step | Verdict |
| --- | --- |
| 1 Benchmark | Keep, but half a day, and fix the sheets first so each has a build frame. Add saturation and hue, not only brightness |
| 2 Shadows and AO | "Ensure casting" is done (seen). Baked AO maps need a unique unwrap per object: not workable for a generated 61 km course. Replace with contact darkening (below) |
| 3 Colour | Right, and cheap. Do it first, together with the photo textures, on the present shaders |
| 4 PBR conversion | Right goal, wrong input. Deriving normal, roughness and AO from the procedural textures keeps the Voronoi and confetti patterns. Feed it the photo sets |
| 5 Photo textures | Move to the front: the files are here and the switch exists |
| 6 Models | Split it. Trees and hedges are the largest shapes on screen: move up. Facades after |
| 7 Clutter | Last. Cars, bins and signs help; wires, drains and grime are invisible at racing speed: cut for now |

## Missing from the plan

1. **A test slice.** One kilometre (for example Union Mills to Glen Vine), every step applied, driven and
   compared with Loch and the films, before any lap-wide conversion. Each lap build plus export plus cold
   load (96 s) is too slow a loop for tuning colour.
2. **Texture formats.** BC5 for normal, AO/spec and metal/rough maps and BC7 for albedo, as Loch has. DXT1
   normals band and block. Needs a writer (texconv on the PC, or a Pillow that writes BC5/BC7: estimated).
3. **Cut-out, translucent foliage.** The single largest difference from Loch.
4. **Anti-tiling on grass**: the terrain shader's splat and random pattern, or at least two grass sets.
5. **Spectators near the road** as cylindrical billboards from our own photo-like atlas, or moved back.
6. **Untextured white objects** (rows 6): a bug list, half a day.
7. **Distance**: desaturate and lighten far foliage (far canopy texture, haze) so depth reads.
8. **Load time and memory check per step.** BC7 at 2048 px for 30 surfaces with three maps each is roughly
   300 to 400 MB more (estimated); inside the 1 GB budget, but the cold load must be re-measured.

## Risks

- **Vertex colour in IBL** (estimated): if `VERTEXCOLOR` only multiplies albedo it works as now; if it is
  treated as AO or ignored, colours move to `AlbedoTint`, one material per colour. Each extra material on a
  tile is an extra object; only 45 objects are spare in the worst view. Test before designing atlases.
- **Export**: `windows/export_gmt.py` already assigns JSON materials for the seven road materials (seen in
  the build), so the path exists; texture slot order and `TexChannel` for `L2IBLSTANDARD` (albedo 0, AO/spec
  2, metal/rough 3, normal 4, seen in `TREES.json`) must match exactly or the game loads defaults silently.
- **`BILLBOARD: Pointy`** needs the mesh laid out the way the shader expects (estimated). Fixed cross-cards
  with alpha and translucency avoid that risk and are enough.
- **Alpha-tested foliage costs fill rate** on three screens with MSAA 4 and Transparency AA on. Measure fps
  at Glen Helen and Lezayre on the slice before the lap.
- **Shadow cost**: `ShadowCaster=(Static, Texture)` on every card is dearer than the present hulls. Keep the
  hulls for casting.
- **One global probe at the start line** lights the whole island. With IBL materials this matters more
  (estimated): a probe beside the grandstand tints the ambient light. Move it to open ground.
- **Two agents in `pipeline/` and `config/` at once** while the look is being retuned: the PBR agent's
  calibration will be invalidated by the photo switch. Agree the order before it goes further.

## Revised plan, in order

| # | Work | Days (estimated) | Why here |
| --- | --- | --- | --- |
| 1 | Slice: pick 1 km; fix sheets to include a build frame; record Loch and film brightness, saturation, hue per surface | 0.5 | Fast loop; a target to hit |
| 2 | Photo textures on (`--photo`), on the present shaders; colour fix: render to about 190 to 200, brick down, greens to saturation 0.40 or less and hue near 80, detail maps averaged to 128 | 1 | Largest gain per day; no new risk |
| 3 | One IBL test material with `VERTEXCOLOR` on; BC5/BC7 writer | 0.5 | Settles the main risk before the conversion |
| 4 | PBR conversion from the photo sets (albedo, normal, roughness as fetched): walls, verge, bank, render, slate, brick, bark | 2 | The work in progress, with the right input |
| 5 | Trees and shrubs as alpha cross-cards with translucency; hedges with broken tops and an alpha fringe; grass with two sets | 2 to 3 | Biggest shapes on screen |
| 6 | Contact darkening where wall, hedge, building and tree meet the ground: vertex colour if step 3 passes, otherwise a dark strip in the verge mesh (no new objects) | 1 | Grounds everything; replaces baked AO |
| 7 | Near spectators as billboards; white-object bug list; far foliage desaturated | 1 | Removes the worst single frames |
| 8 | Lap-wide build, fps and cold-load measurement, Fable review | 0.5 | Pass/fail gate |
| 9 | Facades: reveals, sills, eaves, chimneys, merged per tile | 2 to 3 | Villages |
| 10 | Clutter: parked cars, bins, signs only | 1 to 2 | Last |

Cut for now: baked AO maps, overhead wires, drains, road-edge grime, per-colour albedo atlases (unless step 3
fails).
