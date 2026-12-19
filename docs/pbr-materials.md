# IBL (PBR) materials: what the stock shaders expect, and what we write

11 Dec 2026, look pass (v16r). **Seen** = read from the stock files on the test PC (structure and
measured levels only; no art or file is copied). **Estimated** = not yet seen in the game.

## How the game uses them (seen)

`Assets/Materials/<name>.json` replaces the GMT material of the same name: no GMT re-export is needed to
try one. `windows/build_mod.py` installs `build/<section>/materials/*.json` and the `smc_*.dds` maps,
also with `--skip-gmt`. Live tuning: the game's Material Editor, http://localhost:5397/materialeditor/.

Loch Drummond: 30 materials on `L2IBLSTANDARD`, 12 on `L2IBLSTANDARDBLEND`, 3 `L2IBLROAD`, 3 `L2IBLTERRAIN`.

## L2IBLSTANDARD (CASTLE, CONCC, GAR_WALLS, TREES, TREEWALL, SHRUBS)

| Slot | Stage | Channel | Map packing (measured on the stock maps) |
| --- | --- | --- | --- |
| `albedoMap` | `CUBETST_DIFFUSEMAP` | 0 | `_ALBR` colour (+ roughness), `_ALBA` colour + cut-out alpha; BC7 sRGB (DXGI 99) |
| `aoSpecularMap` | `CUBETST_BUMPMAP` | 2 | `_AOS`, BC5: R specular (foliage ~0.55), G AO (~0.87) |
| `metalRoughMap` | `CUBETST_BUMPMAP` | 3 | `_MR`, BC5: R metallic (0 foliage and concrete, 0.67 Armco), G roughness (0.78 foliage, 0.83 concrete) |
| `normalMap` | `CUBETST_BUMPMAP` | 4 | `_NM`, BC5 (RG) |
| `emissiveMap` | `CUBETST_BUMPMAP` | 5 | night lights only |

- Switches (`@Null` on, `@Undef` off): `ALBEDOMAP`, `AOSPECMAP`, `METALLICROUGHNESSMAP`, `NORMALMAP`; UV
  choice per map (`ALBEDOUV`, `AOSPECUV`, `METALROUGHUV`, `NORMALUV`: `UV_A`..`UV_C` or `WorldPlanar`).
- Foliage: `TRANSLUCENCY` and `TRANSLUCENCYALBEDO` on, `cbParameters.Translucency {Power 2, Scale 1}`,
  `Specular` 0.35; the albedo slot carries `CUBETF_CHROMAKEY` (the alpha test). TREES uses
  `BILLBOARD: Pointy` (needs a mesh laid out for it: estimated; we keep fixed cross cards).
- `VERTEXCOLOR` and `VERTEXALPHA` exist and are `@Undef` in every stock material. What they do is
  **estimated** until the bld_render test below is seen.
- `cbParameters.Material_Adjust`: AlbedoTint [1,1,1,1], IOR 1.5, Metallic 0.5, NormalIntensity 1,
  NormalShadowInfluence 0.5, Roughness 0.5, Specular 1 (0.5 metallic/roughness = maps unchanged: estimated
  from every stock file using these values with maps present). `UV_Scale` per map.

## L2IBLSTANDARDBLEND (GRVL_A, GRVL_VERGE and 10 more)

Slots: `albedoMap` 0, `albedoAltMap` 1, `aoSpecularMap` 2, `metalRoughMap` 3, `normalMap` 5,
`normalAltMap` (and `metalRoughAltMap`). `ALBEDOFUNCTION` / `NORMALFUNCTION` / `ROUGHNESSFUNCTION`:
`Multiply`, `MultiplySquare` or `Overlay`. The verges use Overlay with an `_Ova` map (colour around mid-grey,
roughness in alpha with `ROUGHNESSALBEDOALTALPHA`). Some carry `Base_Material` for absent maps.

## L2IBLTERRAIN (GRASSA, TERRAIN_HILLS, TERRAIN_VERGES)

Four world-planar albedos, two normals, a splat map on UV_C and a random pattern against tiling. Not used by us yet.

## Measured albedo levels (seen)

Mean linear luminance Y over the opaque texels; saturation of the mean sRGB colour.

| Map | sRGB mean | Y | Sat |
| --- | --- | --- | --- |
| Loch foliage atlas | 71, 81, 50 | 0.083 | 0.39 |
| Loch tree line | 77, 85, 55 | 0.088 | 0.37 |
| Loch grass A / C | 125,121,97 / 80,100,55 | 0.19 / 0.12 | 0.23 / 0.47 |
| Loch concrete wall | 139, 142, 142 | 0.29 | |
| Our v16q crowns / clusters / shrubs | 73,93,46 / 86,105,49 / 63,76,35 | 0.113 / 0.145 / 0.075 | 0.52-0.56 |
| Our v16q `b_grass_verge`, `b_bld_render` | / 255,255,255 | 0.116 / 1 | 0.48 / 0 |

## The legacy two-stage doubling (estimated, strong)

`L2BUMPSPECMAPT0XT1` shows base x detail x 2. v16q stored the detail at mean 0.75 and the base at
colour / 0.75, so every two-stage surface showed at about twice its colour (banks lime, rendered houses
clipped white). v16r: `settings.detail_mean` 0.5 and `two_stage_gain` 2 (the base is divided by it), except
`two_stage_keep` (road paint and edge, which the driver rates; unchanged). Check in the game.

## The stock road, measured 11 Dec (seen: Loch Drummond `ROADA_WET.json` and its maps; nothing copied)

- Every map is on: albedo on `UV_A`; overlay, normal and AO/specular world-planar at scale 0.25 (a 4 m tile);
  groove `UV_C`; details `UV_D`; `USEOVERLAYMASK` on with the mask in the wet map's R.
- The stock **albedo** is the large-scale colour (mean 94, 90, 89; contrast std 3; roughness alpha 190) and the
  **overlay** carries the chip grain around mid-grey (mean 133, std 39; alpha mean 130). Ours is the other way
  round: grain in the albedo (`UV_B`), the 512 m wear macro in the overlay (`UV_A`), also centred on mid-grey
  (127). So mid-grey is the overlay's neutral point (seen in stock), and v16r switches our overlay on.
- Estimated until seen in the game: the overlay without `USEOVERLAYMASK` (we leave the mask off), and on `UV_A`.
  To switch it off: `pbr.road.maps` in `config/materials.yaml`, or `OVERLAYMAP` in the Material Editor.

## What we write (pipeline/materials_json.py, config/materials.yaml `pbr.scenery`)

- `standard_json`, `blend_json`, `write_scenery`, `write_cutout`, `write_atlas`: slot order and channels as above;
  maps `smc_<name>_Alb` (sRGB), `smc_<name>_Alba` (sRGB, alpha-test coverage kept down the mips),
  `smc_<grain>_Aos` (DXT1: R specular, G AO; at most `aos_max`), `smc_<grain or name>_Mr` (DXT1: R metal, G
  roughness; per material when it has its own `roughness` or `metallic`), `smc_<name>_Ova`, normal `n_<grain>`
  (DXT1, shared with the legacy material) or, with `bc5_normals`, `smc_<grain>_Nm` (BC5, DXGI 83: X and Y, as
  stock stores its `_NM`). Scenery on a road grain (tarmac, paint) writes `smc_<grain>_s_*`, never the road's maps.
- BC5: our own encoder (`pipeline/textures.py` `write_bc5`; per 4x4 block min/max end points, eight-value mode).
  texconv is not on the PC (checked 13 Dec), so no BC7 albedo: BC7 stays a later item (it needs texconv or an
  equivalent; DXT1 sRGB albedo is what the road has drawn correctly since v16a).

## Scenery on IBL (13 Dec, photo-realism phase)

What is on which shader is decided by `pbr.scenery` (`pipeline/textures.py` `scenery_pbr_selection`):

| Group | Default | Materials | Why |
| --- | --- | --- | --- |
| the test | on | `bld_render` (VERTEXCOLOR on) | the vertex-colour test since v16r |
| no vertex colour | **on** | race-day kit (air fences, boards, bales, barriers, banners, awning, straw), `metal`, `fence`, `fence_mesh`, `sign`, `signal`, `post_red`, `marshal_hut`, `scoreboard`, `water`, `tree_crown`, `far_canopy`, leaf atlases `veg_crowns`, `veg_clusters`, window and door atlases | lap OBJs scanned 13 Dec: none carries a non-white vertex colour, so moving them loses nothing if the game ignores VERTEXCOLOR |
| `group: vcol` | **off** (`vcol_group`) | ground and moor, banks, hedges and their fringe, shrub cards, every wall, roof and building family, bark, carpark, hardstanding | their look needs vertex colour (drift, moor patches, house tints, mossy courses, contact darkening): 74-100 % of their vertices are coloured |
| never | legacy | the road and paint, kerb, pavement, road_side, pit lane; crowd, far land and tree line; road signs; flags, mist, wire, flat atlases | driven surfaces the driver rates; tinted far-view atlases; RETROREFLECTOR untested |

- Any material goes back to legacy on its own: add it to `pbr.scenery.legacy`, then `python pipeline/textures.py lap
  --only smc_` and `windows/build_mod.py --skip-gmt`. The GMTs do not change (the game swaps a material by name).
- Levels (ESTIMATED until seen): albedo is the legacy colour unchanged (the legacy two-stage x2 is already divided
  out, so `smc_<name>_Alb` = grain x colour = what the legacy shader shows); roughness from the grain, in a range per
  material (vinyl 0.35-0.6, painted metal 0.35-0.55, galvanised steel metallic 0.65 after stock Armco 0.67, still
  water 0.02-0.10, default 0.70-0.97 as stock concrete 0.83 and foliage 0.78); window glass albedo x 0.45 and
  roughness 0.05, because the legacy atlas paints a sky into the glass and the IBL shader reflects the real one.
- Moving a material does not add draw calls or triangles (same objects, same material count). The IBL shaders cost
  more per pixel than the legacy ones (estimated small; Loch Drummond runs ~45 such materials). Texture memory, lap:
  512 MB with the defaults (+32 MB of scenery maps; 16 MB of it the two leaf atlases); about 600 MB with
  `vcol_group` and `bc5_normals` on (measured on the lap texture build, 13 Dec).
- `tools/render_offline.py` draws IBL scenery from its JSON (albedo, overlay, metal/rough; vertex colour only where
  VERTEXCOLOR is on); `--legacy-scenery` draws the old look from the same build. No IBL probe in that renderer, and the
  IBL materials' own normal maps are not read (the legacy ones are): see docs/offline-render.md for how near it comes to the game.
- Not done: `L2IBLTERRAIN` (four world-planar grounds, splat, anti-tiling). Its slots are known (review-v15 4.3),
  its constant buffer is not, and the ground it would draw depends on vertex colour (drift, moor patches, contact
  darkening), so it waits on the same test as `vcol_group`.

## Vertex colour was never drawn on IBL (T-053, 18 Dec 2026)

- **SEEN:** in 0.36.0 the game draws vertex colour on none of the 51 IBL scenery materials. Chris's stills of 17 Dec match
  offline renders made without vertex colour (`tools/render_offline.py --no-vcol`): every field one green (Glen Vine,
  16,854 m), every lamp post one grey (Ramsey, 38,268 m), houses pale (Kirk Michael, 23,502 m), the moor one tone
  (49,552 m). Stills of 0.19.2 on the legacy shader show the tints. Work files: `work/vcol_check_t053/` (private).
- **SEEN:** `VERTEXCOLOR` is a mode. The game's shader cache (`ModDev/UserData/Log/Shaders/dynamic.cache`) lists
  `@Undef`, `AlbedoMultiply`, `AlbedoOverlay`, `AlbedoMultiply_MaskAlbA`, `AlbedoOverlay_MaskAlbA`, `AoMultiply`.
  We wrote `"@Null"`, which is none of them.
- **ESTIMATED (about 80 %):** writing `AlbedoMultiply` makes the game draw it. From 0.37.0 that is the default:
  `pbr.scenery.vertex_colour_mode` in `config/materials.yaml` (`"@Null"` restores 0.36.0). Expect scenery 10-25 % darker.
- **Two-minute test in the game, on any installed build:** at Ramsey (about 38,270 m) open the Material Editor
  (`localhost:5397`), pick `bld_render` or the lamp posts' material, set "Vertex Color" to AlbedoMultiply. Lamp posts
  turning teal and houses taking their colours = it works.
- If it works, the moor's ground can come back from the legacy shader (`moor_ground_legacy`, T-029; done in T-077, 18 Dec) and `L2IBLTERRAIN`
  is no longer blocked by this.

## Test in the game (v16r pilot or lap)

1. Rendered houses (`bld_render`, L2IBLSTANDARD, `VERTEXCOLOR` on): several colours = vertex colour
   works; all one pale colour = ignored.
2. In the Material Editor on `bld_render`: set `AlbedoTint` to 0.7: does the colour drop? Turn
   `VERTEXCOLOR` off and on: does anything change?
3. Is the white-ish render now ~200 (not clipped)? Are banks and verges no longer lime?
4. (13 Dec) Race-day kit, barriers, signs, fences, crowns, windows on IBL (default on): plausible, not glowing or
   black? Galvanised barriers grey steel (not chrome, not dark)? Windows reflect the sky (not flat grey)? Leaves
   lit through from behind against the sun? Water reflects? If one looks wrong, put it in `pbr.scenery.legacy`.
5. Then flip, one at a time, rebuilding `--only smc_` + `build_mod.py --skip-gmt` each time:
   a. `vcol_group: true` only if test 1 passed (houses in several colours). Check: moor heather drifts still
      there; walls keep their mossy courses; the wall and hedge feet still darker; verges not one flat green.
   b. `bc5_normals: true`: stone, bark and verge relief up close as before or crisper; flat or inside-out = off.

