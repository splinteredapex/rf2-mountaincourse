# Scenery lighting pass: IBL scenery back on, test plan (14 Dec 2026)

Chris's call (14 Dec night): **everything on**. From this commit the scenery is drawn with the game's IBL shaders
(`L2IBLSTANDARD`, `L2IBLSTANDARDBLEND`), every group, with the load-crash fix, and two film-matched lighting settings
are on. Each piece has its own switch, and the shader choice can be flipped back to legacy **on the installed track in
seconds**, without a build or an export. Seen = read in files; estimated = inferred. No game run was made for this.

Exports and ModDev installs happen only when Chris says he is ready (CLAUDE.md). Everything below that writes to
ModDev (`build_mod.py --moddev`, `layout_only.py`, `ibl_switch.py` without `--venue out`) is for that moment.

## 1. What differs from stock, and the likely cause of the 0.18.0 / 0.19.1 crash

Compared field by field (14 Dec): our generator (`pipeline/materials_json.py`, `pipeline/textures.py`), what 0.19.1
wrote (`out/backup/build_lap_v0.19.1/materials/*.json`, `.../textures/smc_*.dds`, read-only), and Loch Drummond's loose
files in `ModDev/Locations/LochDrummond/Assets/Materials` (53 JSONs: 30 STANDARD, 12 BLEND) and `.../MAPs` (read for
calibration only, nothing copied). Every loose `.dds` under the rF2 folder was scanned for its format (734 files; no
`.mas` opened).

| # | Difference | 0.19.1 (ours) | Stock / what loads | Could it crash the load? |
| --- | --- | --- | --- | --- |
| 1 | **Opaque albedo format** | BC1_UNORM_SRGB, DX10 header (DXGI 72), all 30 scenery `_Alb` | Stock: BC7 sRGB / linear (DXGI 99 / 98) or plain DXT1 FourCC. Our road: BC3_UNORM_SRGB (DXGI 78), loads since v16a. **No loose DDS anywhere in the rF2 folder uses DXGI 72** (seen) | **Most likely cause.** The 0.19.1 dump's render-thread stack names `smc_water_Alb` (the first scenery IBL mesh in the `.scn`) right before the game's deliberate stop after `ELSLog Err: Failed`; 0.18.0 died at its first scenery material too (road_mouth, also DXGI 72). Fixed 13 Dec: `albedo_format: bc3_srgb` |
| 2 | Texture list length | STANDARD 4 entries, BLEND 5 | STANDARD 4-6 (ARMCOA: 4 maps then `:5`, `:6` inactive); **BLEND always 9** (5 maps then `:6`, `:7`, `:8` NONTEXTUREDMAP, `:9`); our road's L2IBLROAD file has stock's 11 and loads | Possible for BLEND (positional sampler list, ours short); low for STANDARD (stock TREES and TREEWALL have 4). **Fixed now:** `stock_slots: true` pads to 6 / 9 |
| 3 | `normalAltMap` slot on TexChannel 0 with NORMALALTMAP off (BLEND) | present up to 0.19.1 | absent when off | Low; removed 13 Dec |
| 4 | Preprocessor flags | as stock | 13 of 30 stock STANDARD also carry `AOSPECALTMAP @Undef` / `AOSPECALTUV UV_A`; 17 do not | No (both forms load in stock) |
| 5 | `cbParameters` | Material_Adjust (with IOR), UV_Scale, Translucency on leaves | the same blocks; `Base_Material` only where a map is off; IOR in some files | No |
| 6 | Shader names, blend | `L2IBLSTANDARD` / `L2IBLSTANDARDBLEND`, src ONE / dst ZERO, sortOffset 0, six CUBEMAT flags | identical | No |
| 7 | Slot fields | Flags AUTOMIPMAP, TRILINEAR, OWNEDBYMATERIAL, NOZBUFFERREQUIRED (+CHROMAKEY on cut-outs), MipLevels -1, StageType, TexChannel 0/2/3/4 (BLEND 0/1/2/3/5) | identical | No |
| 8 | AO/spec and metal/rough maps | DXT1 FourCC | BC5 (stock); our road's `_Aos` is DXT5 | Low: DXT1 FourCC loads everywhere (our legacy maps; 249 loose stock files) |
| 9 | Normal map shared with the GMT's legacy material (`n_<grain>`) | shared | stock never shares with a GMT; **but our road JSON names `n_tarmac`, shared with its GMT, and loads** (seen) | Ruled out |
| 10 | `VERTEXCOLOR @Null` (vertex-colour groups, bld_render) | on | never on in stock | Not a load risk; a look risk (the shader may ignore vertex colour: houses one colour, ground without its km drift). Test 2 below |
| 11 | DDS header | depth 0, flags 0xA1007, caps 0x401008, full mip chain | stock depth 1, same flags and caps | No (the road's maps have depth 0 and load) |
| 12 | GMT vertex layout / UV sets | every mesh gets UV_A..UV_D (`windows/export_gmt.py set_uv_layers`); the add-on writes about 114 B a corner whatever the mesh holds (11 Dec finding); legacy bump and two-stage shaders both carry tangents | STANDARD uses UV_A (bld_render UV_B), BLEND UV_A + UV_B | Low (estimated): no mesh asks for a UV set the two-stage road meshes lack |

**Verdict:** the albedo format (1) is the likely cause, **medium-high confidence**: the dump points at that exact file,
the only material class that ever loaded uses the neighbouring format, and nothing in the rF2 folder uses DXGI 72. It
is not proven until a build with the fix loads. The short BLEND list (2) is the next suspect, now also fixed. Both
fixes are switches: `pbr.scenery.albedo_format` (`bc3_srgb` | `dxt1` | `bc1_srgb` = as 0.19.1) and
`pbr.scenery.stock_slots` (`false` = as 0.19.1).

## 2. The switches (config/materials.yaml `pbr.scenery`; config/track.yaml `lighting_film`)

| Switch | Default now | Off = |
| --- | --- | --- |
| `pbr.scenery.enabled` | `true` | every scenery material on legacy (as 0.19.2-0.32.0) |
| `pbr.scenery.groups` | `[all]` | list the groups to keep on IBL, e.g. `[kit, water]`; `[]` = none |
| `pbr.scenery.vcol_group` | `true` | the vertex-colour groups (ground, walls, houses, bark) stay legacy whatever `groups` says |
| `pbr.scenery.legacy` | `[]` | names listed stay legacy (per material) |
| `pbr.scenery.only` | `[]` | the 13 Dec bisect list: when set, only these go on IBL |
| `pbr.scenery.albedo_format` | `bc3_srgb` | `dxt1` (plain FourCC, as stock Barriers_Concwall_Alba), `bc1_srgb` (as 0.19.1: crashed) |
| `pbr.scenery.stock_slots` | `true` | 4 / 5 texture entries, as 0.19.1 |
| `lighting_film.haze_base.enabled` | `true` (HazeBaseScale 0.8) | `sky.HazeBaseScale` 1.2, as 0.32.0 |
| `lighting_film.probe_sky.enabled` | `true` (probe 6 m up) | `probe.above_m` 2.0, as 0.32.0 |

The groups (`pbr.scenery.group_members`; every material in exactly one, checked by `tests/test_lighting.py`):

| Group | Shader | Members |
| --- | --- | --- |
| `kit` | STANDARD | air fences, boards, bales, blocks, banner, awning, barriers, metal, fences, marshal hut, scoreboard, sign, signal, post, straw |
| `water` | STANDARD | water (the exact material 0.19.1 died on) |
| `buildings` | STANDARD | window, door and brand atlases; bld_render (VERTEXCOLOR on) |
| `foliage` | STANDARD, cut-out, translucent | tree_crown, far_canopy, veg_crowns, veg_clusters |
| `junctions` | BLEND | road_mouth, road_side (0.18.0 died on these first) |
| `ground` | BLEND / STANDARD, VERTEXCOLOR | verges, fields, lawn, moor, scrub, woodland floor, rock, car parks, far town, banks |
| `walls` | BLEND / STANDARD, VERTEXCOLOR | hedges and fringe, shrubs, stone, moor, house, white, industrial, brick walls |
| `houses` | BLEND, VERTEXCOLOR | roofs and house wall finishes (pebbledash, stone, brick, cladding, timber, concrete, slate, tile, metal and flat roofs) |
| `bark` | STANDARD, VERTEXCOLOR | trunks and the five bark species |

Not on IBL whatever the switches say (on purpose): the road and its paint, kerbs, pavement, pit lane (the driver rates
them), crowd, far treeline and far land, road signs, flags, mist, bld_wall, bld_roof, veg_leaf, veg_moor (drawn
without a JSON by the generator).

## 3. The one-command fallback (no build, no export)

The game reads `Assets/Materials/<name>.json` in place of the GMT material of that name; every GMT still carries its
full legacy material. So the shader choice lives **only in the JSON files**, which `windows/ibl_switch.py` moves:

```
python windows/ibl_switch.py --status                        # groups on IBL / parked
python windows/ibl_switch.py --legacy all                    # every scenery material on legacy = the 0.19.2 shaders
python windows/ibl_switch.py --ibl water                     # one group back on IBL
python windows/ibl_switch.py --legacy foliage,junctions      # two groups off
python windows/ibl_switch.py --ibl all                       # everything back
```

It works on the installed ModDev track by default (`--venue out` for the staging copy, `--dry-run` to see what would
move). Files go to `ModDev/Locations/SnaefellMountain/_ibl_parked/`, outside `Assets`, so the game never reads them.
The road's `L2IBLROAD` files never move. Close the game first, or restart it after a flip. A flip lasts until the next
`build_mod.py --moddev`; to make it permanent, set `pbr.scenery.groups` (or `enabled: false`) and rebuild.

One look caveat (estimated, small): with a group on IBL the scenery build leaves contact darkening out of the vertex
colour of non-vertex-colour IBL materials (kit, water, foliage, the atlases, junctions), so after a flip those show no
darkening at their feet. A rebuild with the group off restores it.

## 4. Test plan for Chris (one export, then flips only)

**Build:** one normal build (next minor) with the defaults: full `build/lap` (the scenery OBJs change: contact
darkening follows the IBL selection), `pipeline/textures.py lap`, `pipeline/rf2_files.py lap`, GMT export and install
when Chris says he is ready. That is the only export in this plan; every later step is `ibl_switch.py` or
`layout_only.py`.

**Step 1: does it load?** (2-3 minutes; first load is cold, about 2 minutes.)
- Loads: go to step 2.
- Crashes: copy `ModDev/UserData/rFMini.dmp` and the newest trace in `ModDev/UserData/Log` to `out/logs/`, then
  `python windows/ibl_switch.py --legacy all` and load again. That is the 0.19.2 shader state and should load. Then
  bisect with `--ibl`, one load each, in this order: `water` (the 0.19.1 material) / `kit,buildings,foliage` /
  `junctions` (the BLEND shader) / `walls,ground,houses,bark` (VERTEXCOLOR). The first group that crashes is the one;
  leave it parked, put the rest back (`--ibl` for each other group), and send the dump. If even `water` alone crashes,
  set `albedo_format: dxt1`, run `python pipeline/textures.py lap --only smc_` and `python windows/build_mod.py
  --skip-gmt --moddev` (no GMT export), then `--legacy all` and `--ibl water` again.

**Step 2: looks** (one lap, HDR as on the rigs; stills with Windows HDR off, docs/knowledge.md).
| Where | What to look at | Bad sign | Flip |
| --- | --- | --- | --- |
| Union Mills, Ballacraine, Kirk Michael | houses in several colours, not one pale colour; walls with mossy, shaded courses | every house the same tint = the shader ignores VERTEXCOLOR | `--legacy houses,walls` |
| Glen Helen, Ballaugh, verges | grass and verge km drift, dark contact at wall feet | one flat green | `--legacy ground` |
| Any wood, Sulby straight | tree crowns lit through from behind, no hard halos, no shimmer | black or white crowns, flicker | `--legacy foliage` |
| Douglas, Ramsey | windows reflect the sky; doors and brand signs not glowing | white or mirror windows | `--legacy buildings` |
| Junctions (Quarterbridge, Ballacraine, Ramsey) | junction mouths the same asphalt as the course | a seam or colour step at the mouth | `--legacy junctions` |
| Sulby reservoir / water | sky reflection, not a flat paint | black or mirror-white water | `--legacy water` |
| Barriers, air fences, boards | galvanised Armco a little metallic, boards matt plastic | chrome barriers, shiny boards | `--legacy kit` |

Anything that looks wrong but loads can be tuned live in the Material Editor (`http://localhost:5397/materialeditor/`);
`build_mod.py` keeps any file edited there (`out/backup/materials_<time>`), so copy the values into
`config/materials.yaml` afterwards.

**Step 3: frame rate** (`docs/fps-run.md`, one lap at Full). The IBL shaders cost more per pixel than the legacy
ones, above all on the cut-out foliage and the ground that fills most of the screen. Pass = 60 fps on the 3080 estimate.
If it fails, flip `foliage`, then `ground`, and drive the worst stretch again: the group that buys the frames back is
the one to optimise (or leave on legacy).

**Step 4: lighting** (layout files only: `python windows/layout_only.py`, a minute, no export).
- Haze: default 0.8 now; the old 1.2 is `python windows/layout_only.py --variant haze_v032`. Compare the far hills
  from Windy Corner and the Verandah with the 2023 film; `--step 0` goes back.
- Probe: to see the old 2 m probe, set `lighting_film.probe_sky.enabled: false`, run `python pipeline/rf2_files.py lap`
  and `python windows/layout_only.py`. Look at wall and hedge faces in shade and the road under trees: the film shows
  blue-grey shade, never green.

**Rollback, all of it:** `ibl_switch.py --legacy all` (shaders, seconds); `lighting_film.*.enabled: false` +
`rf2_files.py lap` + `layout_only.py` (lighting, a minute); for a build that is 0.32.0's in every respect,
`pbr.scenery.enabled: false` and the two lighting switches off, then a normal rebuild.

## 5. Lighting knobs we control, and film-matched settings to try

| Knob | Where | Now | Film / stock evidence | Proposal |
| --- | --- | --- | --- | --- |
| Sun path (place, date, time zone, DST) | `.gdb` from `track.yaml location` | June 6, GMT+0, DST | TT fortnight is late May / early June (seen) | keep |
| Session start times | `.wet` from `track.yaml weather.*.start` | practice 10:20, qualifying 18:20, race 10:45 | race-day mornings and evening practice (estimated from the TT schedule) | keep |
| Cloud per slot (`Sky` 0 clear .. 4 overcast) | `.wet` `weather` | race 1,1,1,2,1 | open-road days sunlit, some overcast stretches (docs/film-2026-explained.md) | keep |
| Sky haze (`HazeBaseScale`, Cloudy, Storm, Dawn) | `.gdb` `sky` | 1.2 / 1.3 / 1.5 / 1.3 | far land already carries the film's 7 km haze (docs/far-view.md); Loch Drummond 0.8 / 1.0 / 1.0 / 0.5 | **ON: base 0.8** (`lighting_film.haze_base`); the others untouched until seen |
| `AirPollution`, `NightLightPollution` | `.gdb` `sky` | 0.15, 0.6 | stock 0.1, 1.0; the film's horizon sky 221, 240, 255 is pale | keep (no clear film case) |
| Global irradiance probe (the ambient) | `.scn` `IRRADIANCE_PROBE`, `track.yaml probe` | Bishopscourt, 2 m up | film shade blue-grey, never green; stock global probe 4.8 m up | **ON: 6 m** (`lighting_film.probe_sky`) |
| Local probes with influence hulls | `.scn` (`INFLUENCE_VOLUME`, a `*_IPB` hull) | none | stock has one for its pit lane | later: darker ambient in the pit garages, under Ballaugh Bridge, in the Glen Helen trees (needs hull meshes) |
| Shadows: range, casters, groups | `.scn` `MaxShadowRange`, `performance.shadows` | 500 m, groups by kind, tree hulls | stock 500 m; film: hard-edged sun patches under trees, lit 5-6 x shade | keep; tree hulls already give the patches |
| Reflection mappers | `.scn` STATIC01 (512 cube), REFMAP0 (1024 cube, tracking, rate 100) | as stock Joesville | Loch Drummond has none in its `.scn` (seen) | later: an fps test without REFMAP0 (the IBL shaders reflect the game's sky probe) |
| Scene fog | `.scn` `scene_fog` | off | untested with the game's lighting (docs/far-view.md) | keep off; variant `fog_exp` to try |
| Fixed sun / ambient | `.scn` `scene_lighting` | `game` | Run 14: overexposed, green | keep `game` |
| HDR profile / tone map | player-side (`UserData/player` "Enable Legacy HDR Profiles"; `Locations/default.hdp` is the generic "Automation" profile) | game default | not ours to ship | the rigs keep the game default; captures with Windows HDR off |
| Material response (albedo level, roughness, metal) | `pbr.scenery` per material | calibrated to Loch Drummond levels | film colours in docs/film-2026-explained.md | tune after step 2, in the Material Editor first |
