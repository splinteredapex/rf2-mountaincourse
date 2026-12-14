# Texture budget plan: where the extra 2.4 GB goes (13 Dec 2026)

Chris, 13 Dec: textures may use **3 GB** (was 1 GB); load time is not critical; **60+ fps on the RTX 3080 rigs is
pass/fail**. Chris: "Anything we see regularly (grass verges, stone walls, advertising hoardings, tyre barriers etc)
would be high on the list, surely?" It is: the measurements below put exactly those at the top.

**The scenery IBL materials are off** (`pbr.scenery.enabled: false`, they crashed on load), so everything here is
spent on the **legacy shaders**: colour (`c_`/`d_`), normal (`n_`) and specular (`s_`) maps. What changes if IBL comes
back is at the end.

## 1. Inventory (0.19.2 build/lap/textures, main checkout, read only)

487 DDS, **600.5 MB** (video memory = file size: DXT1/DXT5 with full mips). By kind:

| Group | MB | What |
| --- | --- | --- |
| `b_far_land_*` (45 tiles, 2048, DXT5) | 240 | far land beyond 1.5 km, 4.2 km tiles = 2 m a texel (`pipeline/farland.py`) |
| `smc_*` (PBR maps) | 94 | road IBL (used) + scenery IBL (written but not drawn while IBL is off) |
| other `b_` macro maps (1024, one per material) | 50 | colour drift: ground 256 m tile = 4 texels/m, walls 32 m tile = 32 texels/m |
| `d_` detail grain | 49 | the near look: see table below |
| `n_` normal maps (DXT1) | 32 | at the grain's size |
| `s_` spec maps | 31 | |
| `c_` one-stage colour (barriers, hedge, bark, kerb, hoardings) | 28 | |
| leaf atlases `veg_*` | 27 | crowns 4096 x 2048 (32 cells of 512 px), clusters, shrubs, moor plants 2048 |
| `crowd.dds` | 21 | 4096, people cells 256 x 512 px |
| `road_signs`, `flag_anim*`, `bld_*`, `age_*`, rest | 29 | |

Full table (file, size, format, MB, texels per metre from the UV scale, materials):
`python tools/texture_inventory.py build/lap/textures out/tex_inventory.tsv`. The near-surface rows that matter:

| Surface (material) | Map | Size, format | Tile | Texels / m |
| --- | --- | --- | --- | --- |
| verge (`grass_verge`) | `d_verge` + `n_verge` | 2048 DXT5 / DXT1 | 4 m (Grass004, 1024 scan retiled 2 x 2) | 512 |
| sod / hedge bank (`bank`) | `d_sod` | 2048 | 4 m | 512 |
| dry stone wall (`stone_wall`, `wall_moor`) | `d_stone` | 2048 | 2 m (rock_wall_05) | 1024 |
| hedge face (`hedge`) | `c_hedge`, `s_hedge`, `n_hedge` | 2048 | 4 m | 512 |
| hedge top fringe (`hedge_edge`) | | 2048 x 256 | 8 m | 256 |
| Mountain verge and moor (`moor_*`, `scrub`) | `d_moor` | 1024 | 4 m | 256 |
| fields (`field`, `grass_terrain`) | `d_pasture` | 1024 | 4 m | 256 |
| house fronts (render, pebble-dash, stonework, whitewash) | `d_*` | 1024 | 2 m | 512 |
| air fences, boards (0.20.0 aged) | `c_air_fence*`, `c_board_*` | 4096 x 512 per 16 m x 1.3 m | 16 m | 256 along, 394 up |
| hoardings (`ad_NN`, `af_ad_NN`) | `c_ad_NN` | 1024 x 256 per 4 m print (art drawn at 2048 x 512) | 4 m | 256 |
| tree crowns (`veg_crowns`) | atlas cell | 512 px per crown | ~8-12 m crown | ~50 |
| leaf clusters, shrubs | atlas cell | 512 px | 2-3 m card | ~200 |
| kerb (`kerb`) | `c_kerb` | 1024 | 2 m | 512 |
| road (`road_asphalt` ...) | `d_tarmac` | 2048 | 2 m | 1024 (protected) |

Note: the committed CC0 scans were stored at 1024 (rock_wall_05 2048) although 2K downloads existed
(`work/cc0_dl`); the 2048 grains were 1024 scans retiled, so their **real information** was 256-512 texels/m.

## 2. What the screen needs, and what the rider sees

**Pixel density.** The test PC's view is 46.8 degrees a screen over 2560 px (windows-findings run 11; the same
`ViewParams` the offline renderer uses): 54.7 px a degree. A surface square to the view at r metres needs about
**3,130 / r texels a metre** (1,570 at 2 m, 630 at 5 m, 310 at 10 m). (The brief's "1 m at 5 m = 200 px" assumes about
140 degrees a screen; at 60 degrees a screen it is 490 px, at the rig's 46.8 degrees 630 px.) Ground seen ahead is
foreshortened by about eye height / distance, so the road and verges ahead need far less along the view; **the side
screens** see walls, hedges, banks and verges nearly square-on at 1-4 m, and they are **two thirds of the pixels**.

**Screen share over the lap (SEEN, Chris's 0.19.2 lap, `out/capture/drive_20261213_2007_*`, every 3rd of 990 stills,
cockpit, mirrors and overlay masked, colour-keyed; ESTIMATED class boundaries):**

| Class | Share | Left / centre / right screen |
| --- | --- | --- |
| trees and foliage above the horizon line (crowns, clusters, tall hedges) | 28.4 % | 24 / 33 / 29 |
| near green below it (verges, banks, hedges) | 19.6 % | 23 / 11 / 24 |
| neutral below it (stone walls, house fronts, banks, kerbs) | 18.8 % | 22 / 14 / 19 |
| sky | 16.0 % | 13 / 24 / 12 |
| neutral above (roofs, upper walls, trunks, far hills) | 8.8 % | 9 / 8 / 9 |
| road and paint (the cockpit hides most of it) | 3.4 % | 3 / 6 / 3 |
| moor, dry grass, earth | 3.2 % | 5 / 2 / 3 |
| barriers, boards, hoardings (saturated red, blue) | 1.7 % | 2 / 2 / 2 |
| yellow (crowd barriers, hi-vis) | 0.2 % | |

Barriers and hoardings are a small share of pixels but sit at 1-5 m at every slow corner, carry text the eye reads,
and are what Chris named: they score on closeness, not share.

## 3. Scoring

Score = share x blur, with blur = texels needed at the typical distance / texels present (1 = sharp). Typical distances
from the stills and films (ESTIMATED): walls, banks, hedges 1.5-3 m on the side screens; verges 2-4 m; barriers 1.5-3 m
at corners; hoardings 3-6 m; house fronts 3-8 m in villages; crowns 10-30 m; fields 10+ m.

| Surface | Share (class) | Distance | Need | Had | Blur before | After tier 1 | Repetition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hedge face | high (both green classes) | 2.5 m | 1,250 | 512 | 2.4 | 1.2 | 4 m tile, procedural: low |
| sod bank | high (near green) | 2 m | 1,570 | 512 (256 real) | 3.1 (6) | 1.5 | 4 m retiled: low |
| verge | high (near green) | 3 m | 1,040 | 512 (256 real) | 2.0 (4) | 1.0 | 4 m retiled: low |
| stone wall | high (neutral below) | 2 m | 1,570 | 1,024 | 1.5 | 0.8 | **2 m tile, high** (not fixed by size) |
| tree crowns | highest (foliage) | 15 m | 210 | 50 | 4.2 | 2.1 | 32 drawings: medium |
| clusters, shrubs | high | 6 m | 520 | 200 | 2.6 | 1.3 | medium |
| Mountain verge / moor | medium (moor + near green) | 3 m | 1,040 | 256 | 4.1 | 2.0 | 4 m, macro mosaic breaks it |
| air fences, boards | low share, very close | 2 m | 1,570 | 256 / 394 | 6 / 4 | 3 / 2 | 16 m: low |
| hoardings | low share, read as text | 4 m | 780 | 256 | 3.1 | 1.5 | prints repeat by design |
| house fronts | medium (neutral) | 5 m | 630 | 512 (256 real) | 1.2 (2.5) | 0.6 | 2 m: medium |
| fields | medium | 15 m | 210 | 256 | 0.8 | 0.4 | low value |
| far land 1.5-3 km | medium (neutral above, hills) | 2 km | 1.6 | 0.5 | 3.2 | (tier 2) | none |
| kerb | low, 1.5-3 m | 2 m | 1,570 | 512 | 3.1 | (candidate only) | 2 m |
| road surface | 3 % | ahead | foreshortened | 1,024 | ~1 | not touched (rule) | even_m handled |

## 4. Ranked plan (realism per MB), cumulative to 3 GB

MB = legacy video memory added. Base: the 0.20.0 code's textures.py output on the 0.19.2 lap, 572 MB (far land included;
a full 0.20.0 build adds a few MB of new atlases).

| # | Item | MB | Why | Cumulative add |
| --- | --- | --- | --- | --- |
| 1 | **Hedge face** x2 (4096, 1,024 texels/m; colour, spec, normal) | +40 | biggest near surface on the lanes, both screens | 40 |
| 2 | **Sod banks** x2 (Grass004 at full 2K, 4096) | +24 | side-on at 1-3 m, was 256 real texels/m | 64 |
| 3 | **Verges** x2 (same) | +24 | seen every metre of the lap | 88 |
| 4 | **Stone walls** x2 (rock_wall_05 4K scan, 2,048 texels/m) | +24 | walls at 1-2 m fill the side screens in villages and glens | 112 |
| 5 | **Leaf atlases** x2 (crowns 8192 x 4096, clusters and shrubs 4096) | +64 | 28 % of the screen; blobby crowns in the stills | 176 |
| 6 | **Hoardings** at the art's own 2048 x 512 a print | +36 | text and logos read at 3-6 m (Chris) | 212 |
| 7 | **Air fences and boards** 8192 x 1024 a 16 m map | +50 | 1.5-3 m at every slow corner; the new ageing needs the pixels (Chris) | 262 |
| 8 | Mountain moor grain x2 | +6 | Mountain verges at 1-5 m were 256 texels/m | 268 |
| 9 | House fronts x2 (render, pebble-dash, stonework, whitewash; 2K scans) | +24 | village streets at 2-5 m | 292 |
| 10 | Fields and lawns x2, bark x2, hedge fringe x2 | +44 | cheap, smaller gain (fields are far; bark fine already) | 336 |
| | **Tier 1 implemented: +336.5 MB measured** | | | |
| 11 | Stone wall **variety**: a 4 m x 2 m tile from rock_wall_05 + a second dry-slate scan joined on height-blended seams, or 2-3 wall materials by place | +24-48 | the 2 m repeat of long walls; resolution does not fix it | ~380 |
| 12 | Crowd atlas 8192 (people 512 x 1024 px) | +64 | people at 2-10 m (Chris: "2D, red eyes": the drawing matters more) | ~445 |
| 13 | Road sign atlas 4096 x 8192 | +32 | legible at 10-30 m | ~475 |
| 14 | Kerb, pavement edge x2 | +8 | **candidate only**: road edge rule, needs a reason in the findings | ~485 |
| 15 | bld_window / bld_door / bld_brand atlases x2 | +15 | pub signs and windows at 3-10 m | ~500 |
| 16 | Moor mosaic macro 8192 (`b_scrub`, 3 cm a texel) | +64 | Mountain mid-ground 10-80 m | ~565 |
| 17 | Verge and bank variants by area (lowland long grass, mown village verge, Mountain) as material variants | +60-100 | repetition across 60 km; costs draw calls where two meet | ~650 |
| 18 | **Far land near tiles 4096** (31 tiles) | +496 | the 1.5-3 km hills on the Mountain are 3x under-resolved; source is mapped vectors (hedges, parcels, roofs), so it gains real detail | ~1,150 |
| 19 | Grain at 8192 / 8 m tiles for verge and sod (less repetition and 1,024 texels/m) | +200 | diminishing returns | ~1,350 |
| | Stop: total about 572 + 1,350 = **~1.9 GB**, well inside the 2.5 GB line | | | |

Beyond about +1.35 GB nothing found adds visible realism per MB: the remaining blur is in the drawings and the
geometry (crowd, camp kit, flags), not in texel counts. **Do not fill the 3 GB for its own sake**: each byte is read
at load and adds residency the 10 GB 3080 shares with 32 liveried cars.

Not recommended:
- **BC7**: stock Loch Drummond uses BC7 under DX10 headers, but only on IBL materials; whether the legacy shaders and
  our DDS writer handle it is unproven, and the 0.18/0.19.1 crash was a DX10 format. Not used.
- **DXT1 for opaque legacy maps**: would halve memory, but the legacy shader reads the colour map's alpha as reflection
  (Run 11: alpha 1 mirrored a green world). Keep DXT5 with alpha = `reflect`.
- **Mip / LOD bias**: unchanged. Sharper textures come from more texels, not a negative bias (which shimmers and costs
  bandwidth at every distance).
- Spec maps at full grain size (`s_hedge` 4096, 21 MB; bark): could be quartered for ~-25 MB if memory ever matters.

## 5. Implemented: tier 1 (+336.5 MB)

`config/materials.yaml` `texture_budget` (read by `pipeline/texbudget.py` in `textures.py` and `wear.py`): each item
sets config values by path; everything else in the file keeps the old values, so `enabled: false` (all) or
`on: false` (one item) builds the 0.20.0 maps exactly. New settings with the old values as defaults:
`settings.leaf_atlas_scale: 1`, `hedge_edge_px: [2048, 256]`, `hoarding_px: [1024, 256]`.

| Item | Sets | MB |
| --- | --- | --- |
| verge | `cc0.details.verge.size` 2048 -> 4096 | +24 |
| sod | `cc0.details.sod.size` 2048 -> 4096 | +24 |
| stone | `cc0.details.stone.size` 2048 -> 4096 | +24 |
| hedge | `details.hedge.size` 2048 -> 4096 | +40 |
| hedge_edge | `settings.hedge_edge_px` [2048, 256] -> [4096, 512] | +2 |
| hoardings | `settings.hoarding_px` [1024, 256] -> [2048, 512] | +36 |
| barriers | `ageing.barriers.size` [4096, 512] -> [8192, 1024] | +52 |
| leaf_atlases | `settings.leaf_atlas_scale` 1 -> 2 | +64 |
| moor_grain | `details.moor.size` 1024 -> 2048 | +6 |
| pasture | `cc0.details.pasture.size`, `lawn.size` 1024 -> 2048 | +12 |
| building_fronts | `cc0.details.render/pebbledash/stonework/whitewash.size` 1024 -> 2048 | +24 |
| bark | `cc0.details.bark/bark_smooth.size` 1024 -> 2048 | +28 (c, s, n; tree_trunk shares bark) |

Scans re-imported at the resolution downloaded (`tools/cc0_import.py`, credits regenerated): Grass004, Grass001,
castle_wall_slates, white_stucco_02, bark_brown_02, chinese_hackberry_bark, pebble_cemented_floor at 2048 (from
`work/cc0_dl`, 2K); rock_wall_05 at 4096 (Poly Haven 4K set, CC0, fetched 13 Dec). With the switch off the build
downsamples them to the old sizes (Lanczos, same as before; differences invisible). Repo: about +50 MB of JPEGs.

No geometry, UV or object change: leaf-atlas cells keep their place and padding share (`trees.ATLAS_SCALE`), barrier
and hoarding maps keep their metres. So a textures rebuild and `windows/build_mod.py --skip-gmt` install it.

**Cost measured** (worktree, whole lap, textures.py on the 0.19.2 OBJs): 390 DDS, **572.3 -> 908.8 MB**
(+336.5 MB); generation **7 min 41 s -> 11 min 20 s**, disk the same as memory. Lap total, far land included, about
**0.91 GB of 3 GB**.

**Before/after** (offline renders, `--triple --height 0.9 --side 1.5`, 0.19.2 geometry, worktree code): Quarterbridge
approach 1,880, Union Mills 4,150, Kirk Michael 23,450, Windy Corner 52,050; full triples and 2-5 m crops in
`out/tex_budget/` (not committed). The renderer has no mipmaps or anisotropic filtering (docs/offline-render.md), so
it shows what the texels hold, not the game's filtering: judge sharpness in the game.

Seen in the crops (`closeup_<station>_<L|R>.jpg`, before left, after right): the hedge face at Quarterbridge 1,880 R
reads as smaller, crisper leaf masses (a new random layout of the same metre-sized boughs; tone unchanged: luminance
p10/50/90 28/64/122 -> 31/65/118, mean colour equal); the Mountain verge at 52,050 L finer blades; walls, house render
and the Union Mills hoarding change little in these renders at 2-5 m (the renderer shows the texels without mips, so
the gain at the rig's density is under-shown). Grains keep their mean exactly (verge, stone 127.4 / 127.2 both).

## 5b. Implemented: tier 2 (Chris approved 13 Dec, in this order; +656 MB measured, +32 MB more with signs)

| Item (`texture_budget`) | What | MB |
| --- | --- | --- |
| `wall_variety` | `d_stone`/`n_stone` a 4 m tile of two dry-stone scans, [rock_wall_05 stacked_stone_wall / reverse], joined along stone edges by height (`textures._cc0_pair`; both scans brought to one mean and contrast first). 8192 keeps 2,048 texels/m. stacked_stone_wall: Poly Haven 4K, CC0, credited | +96 |
| `signs` | the scenery build also draws `sign_atlas_x2.png` (4096 x 8192, 440 px/m faces), same packing and UVs (asserted face by face; `sign_faces.Faces(scale=2)`). Needs a **full build** (scenery): a textures-only rebuild on an older scenery prints "missing" and keeps x1 | +32 |
| `crowd_atlas` | crowd atlas 8192, every cell drawn at 2x at 2x its place, UVs unchanged. Vehicles, tents, bikes, flags, sheep gain; the rendered people (256 x 512 a person, re-rendered 13 Dec by another stream) are only enlarged until they are rendered and packed at 512 x 1024, which the atlas then uses as is | +64 |
| `far_land` | the 31 far-land tiles within 3 km 2048 -> 4096 (2 m -> 1 m a texel). `farland.tiles` reads the switch, so it is made in the **horizon step** of a full build (horizon UVs move under half a 2 m texel) | +496 |

Lap textures, worktree, 0.19.2 geometry: **908.8 -> 1,564.8 MB** (signs not included: their x2 atlas needs the
scenery step; +32 MB in a full build, so about **1.6 GB of 3 GB**). Generation 11.3 -> 18.0 min (that run shared the
CPU with other builds); the 31 far-land tiles at 4096 take 7.5 min in the horizon step.

Renders (`out/tex_budget/t1_<station>.png` / `after_<station>.png` = tier 1, `t2_<station>.png` = tier 2, crops
`t2close_*.jpg`): Verandah 47,500 for the far land; Quarterbridge 1,880, Union Mills 4,150, Kirk Michael 23,450,
Windy Corner 52,050 for walls and crowd. Seen in the stone grain itself: the two scans alternate every 2 m with
irregular joins along stone edges; their characters differ (flat slate courses beside rounder stones), so a wall
reads as built in stretches, not as one 2 m panel repeated. ESTIMATED: that this reads as one wall in the game. In the renders: the Verandah's Mountain wall
(47,500 R, `wall_moor` on `d_stone`) shows mixed courses with more stone-to-joint contrast; the Union Mills strip
(4,150 L) is not `stone_wall` and does not change. The far land does not show in these five views (the hills in
them are the near terrain to 1.5 km), so the far-land item is unproven in renders: judge it from high ground
(Mountain Mile, Bungalow, Creg) in the game. Signs are not in the renders (no scenery rebuild here).

## 5c. Trims (14 Dec; review-v0.21.0 5, "about 200 MB buys nothing"): -183 MB

Rule: a map needs no more pixels a metre than the rig resolves at the **nearest place the surface is seen from**. The
rig: 54.7 px a degree (section 2). A surface d m to the side, seen at the side screen's outer edge (70 degrees), needs
about 2,770 / d px a metre along it and 2,950 / d up it; in the middle of a side screen about half that.

| Item (`texture_budget`) | Maps | Before | After | MB | Why it buys nothing |
| --- | --- | --- | --- | --- | --- |
| `mtn_wall_trim` | `c_wall_mtn_white` | 8192 (2,048 px/m on its 4 m tile) | 4096 (1,024) | -64 | nearest about 2 m (0.6 m behind the edge; ESTIMATED rider's line 1.4 m in, 2023 film 919.2-919.6 s): 1,400-1,500 px/m at the screen's very edge, under 1,000 elsewhere. The half it drops holds 3.8 / 255 rms (rubble grain under the paint) |
| `mtn_wall_trim` | `s_wall_mtn_white` | 8192 | 1024 | -84 | spec 0.05, power 8: the gloss map moves the face by under 1 % |
| `spec_trim` | `s_hedge` | 4096 | 1024 | -20 | spec 0.08, power 8 |
| `spec_trim` | `s_tree_trunk`, `s_tree_bark_rough`, `s_tree_bark_smooth` | 2048 | 512 | -15 | spec 0.03-0.05 |

Measured in a section build (43.15-44.10 km, `out/mtn_mile_tex`, not committed): c 85.3 -> 21.3 MB, s 85.3 -> 1.3,
s_hedge 21.3 -> 1.3, each bark spec 5.3 -> 0.3. Triple-screen offline renders at the rig's 2560 x 1440 a screen, rider
2 m right of centre at 43,585 (right wall at about 1.5-2 m): mean difference 0.04 / 255 over the frame; the 1:1 crop
of the nearest wall shows no change. UVs unchanged (the maps are drawn at the detail's size and box-reduced:
`textures._cap_px`, material keys `map_px`, `spec_px`).

**Not trimmed, checked:**
- `d_stone`, `n_stone` 8192: 2,048 px/m on `wall_variety`'s 4 m pair tile (not 4,000 on 2 m, as the review read), from
  a scan with that much real detail (half size drops 9 / 255 rms of 27), for lane walls at 1-2 m that need
  1,400-2,800 px/m.
- `crowd` 8192 (`crowd_atlas`): 94 % of it is people enlarged from 256 x 512 (no new detail until
  `tools/render_crowd.py` renders them larger), but the vehicles, tents and bikes in the rest need it at 15-20 m.
  `on: false` saves 64 MB more at a small loss on those; left on.
- Far land at 4096 (+500 MB): seen from the Mountain; fair (review).

## 6. Frame-rate risk

- **Bandwidth**: with mips, the GPU samples the mip level matching the screen, so far surfaces cost the same as
  before; only surfaces close enough to use the new top level read more (the top mip is 4x the bytes, but it is only
  chosen where it is needed). Expected cost: small (texture cache misses on the side screens at slow corners).
  ESTIMATED; measure fps at Quarterbridge, Union Mills and in a hedge-lined lane (Glen Helen) against 0.20.0.
- **VRAM**: +0.34 GB, total about 0.91 GB of the 10 GB on a 3080 (render targets ~1.5 GB, 32 cars 2-3 GB): no
  paging risk.
- **Draw calls, triangles, objects**: unchanged (no new materials).
- **Load**: about +0.34 GB read at load; not critical (Chris).
- Mips kept; no LOD bias change.
- Fallback: `texture_budget.enabled: false`, or `on: false` on `leaf_atlases` first (largest, alpha-tested overdraw
  reads the biggest maps), then `barriers`, then `hedge`.

## 7. If the scenery IBL comes back on

Each IBL material gets its own `smc_<name>_Alb` (BC3 sRGB, 8 bits a texel, the grain's size), a normal (DXT1 or BC5)
and Aos/Mr maps capped at 1024/512. The tier-1 grains would then also be written as 4096 IBL maps for every IBL
material on them: roughly +1.5x the tier-1 cost (about +0.3-0.5 GB more), still inside 3 GB. The leaf atlases'
`smc_*_Alba` copies double too (+48 MB). The plan's order holds; recheck the total with `bc5_normals` before switching.

## 8. What Chris should look at in the game

1. Side screens at Union Mills, Kirk Michael and a glen lane: walls, banks and hedges at 1-3 m read as stone, turf and
   leaves, not smears; any shimmer on the walls (stone at 2,048 texels/m) means mips are fine but the normal map is
   too strong.
2. Trees overhead and beside the road: crowns and clusters crisper, no thinner or haloed edges (alpha-tested at twice
   the size).
3. Hoardings at Quarterbridge, Braddan, Creg: text sharp at 3-6 m.
4. Air fences and boards at Quarterbridge and Windy Corner: the ageing marks crisp, no stretching.
5. fps against 0.20.0 at the same places (Track Detail Full): any drop over 2-3 % -> switch off `leaf_atlases` first.
