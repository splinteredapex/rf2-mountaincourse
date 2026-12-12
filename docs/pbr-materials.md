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

- `standard_json`, `blend_json`, `write_scenery`, `write_cutout`: slot order and channels as above; maps
  `smc_<name>_Alb` (sRGB), `smc_<name>_Alba` (sRGB, alpha-test coverage kept down the mips),
  `smc_<detail>_Aos`, `smc_<detail>_Mr`, `smc_<name>_Ova`, normal `n_<detail>`. DXT1/DXT5, not BC5/BC7:
  the road's `L2IBLROAD` reads DXT maps correctly (seen, v16a to v16q), so the format is not a blocker;
  BC5 normals would band less (a writer needs texconv on the PC: later).
- v16r converts **one** material, `bld_render`, as the vertex-colour test. The rest follows the photo
  sets (plan-review-look-pass step 4): leaves, walls, ground.

## Test in the game (v16r pilot or lap)

1. Rendered houses (`bld_render`, L2IBLSTANDARD, `VERTEXCOLOR` on): several colours = vertex colour
   works; all one pale colour = ignored.
2. In the Material Editor on `bld_render`: set `AlbedoTint` to 0.7: does the colour drop? Turn
   `VERTEXCOLOR` off and on: does anything change?
3. Is the white-ish render now ~200 (not clipped)? Are banks and verges no longer lime?
