# Offline renderer: what it predicts of the game (13 Dec 2026)

`tools/render_offline.py` (+ `_blender.py`) renders a rider's-eye still of a build in Blender 4.2 EEVEE, so a build
can be judged when nobody can run rFactor 2. Since 13 Dec (evaluation-20261213 plan item 3) its defaults aim to
predict the game, not to flatter or understate it.

    python tools/render_offline.py <build> <station> <out.png> [--triple] [--height 0.9] [--side -1.3]

## What the defaults do now, and the flag for the old behaviour

| Aspect | Default now | Read from / measured | Old behaviour |
| --- | --- | --- | --- |
| What is drawn | `--draw game`: each instance's level from the build's `.scn`: LODIn <= d < LODOut, d from the camera to the object's centre (`objects.csv`), as rf2_files writes LODOut = draw_m + radius; ground without LODOut to the view's far clip (13 km); VisGroups at `--detail full`; far land, far woods, far hedges and the sea from `scenery_horizon.obj` (mist shells only with `--mist`: EEVEE draws them as dark smudges); LOD1 where the game switches | the `.scn` (performance.draw_m, draw_m_material, lod.kinds, detail in config/track.yaml) | `--draw reach` (600 m disc, LOD0, no far land, no mist) |
| Shadows | only levels with `ShadowCaster` whose `ShadowGroups` include `--shadows medium` (player.JSON Shadows 2 on the test PC; docs/performance.md rig advice), within `MaxShadowRange` (500 m); tree hulls (`ShadowObject`) cast and are not seen | the `.scn` | every object cast (`--draw reach`) |
| Alpha | `--alpha clip`: cut-outs opaque where alpha >= `alpha_ref`/255 (191, as stock); blend materials (mist) stay blended | materials.json `alpha_ref` | `--alpha dither` (soft edges) |
| Normal maps | on: legacy `sBump` maps (DirectX green flipped) | materials.json | `--no-normals` |
| Sky and sun | `--sky june`: sun 55 degrees up from 200 (`--sun-az`), Nishita sky light 0.12, sun lamp 4. The sky the camera sees is a gradient from sRGB 159, 201, 239 at the horizon to 134, 178, 223 at 27 degrees up, measured in the 2023 film (every 8th of 1,289 frames, blue-sky pixels, median; IQR about +-25) | work/video_2023/frames | `--sky legacy` (sun 28 degrees, pale grey sky, AgX) |
| Tone | Standard view, then a grade fitted to the v16q captures: x 2^1.0, blue x 0.8, saturation x 1.5 about the luminance (`--exposure`, `--wb`, `--saturation`) | section below | AgX (legacy sky) |
| Camera | `--triple`: the rig's three screens from rF2 `ViewParams` (default the test PC's 0.597 x 0.341 m screens, eye 0.69 m, sides turned 48 degrees, 7 mm bezel: 27.8 degrees high, 46.8 wide each, side lenses shifted 1.6 %), side by side in one image as the captures are; `--height 0.9` for the car's eye | windows-findings run 11 | one 20 mm view, 1.15 m |
| Leaf cards | drawn double-sided with their back faces unculled (both coplanar faces of each card, the far one lit with its normal flipped) | | `--cull-cards` (T-074): back faces of `veg_*` culled, as the game culls them |
| Sea | scaled 2 % away from the camera (same picture, a depth bias), near clip 0.3 m | | not drawn |

Still not modelled: the mist shells' haze, the game's IBL probe and reflections, fog and haze (`.gdb`), mipmaps and anisotropic filtering,
MSAA, the game's sky and clouds, the IBL materials' own normal maps, Solid-versus-Texture shadow casters (all cut-out
materials cast their leaf shape). **Sheen on legacy materials** (15 Dec, edge faces v2): every legacy material is a
Principled BSDF at roughness 0.85 with Blender's default specular (IOR level 0.5), so at a grazing angle its Fresnel
reflects the sky: the sky-facing crown of a tall hedge reads pale grey-green (59,400 L, render with and without that
specular), which looks like a lichened rock top. The game's legacy bump shader has a flat 0.08 Blinn specular and no
Fresnel; 0.32.0+ draws hedges and banks on L2IBLSTANDARD, which does have Fresnel, at the Mr map's roughness (0.8-0.95).
So the grey is stronger offline than in the game, but not absent there: judge hedge tops in the game. Python side: about 60 s a station (it reads every OBJ the view needs, the
128 MB horizon file included); Blender 15-30 s.

## How close it comes to the game (v16q captures, 5 stations)

Captures: `out/capture/drive_20261211_2129_20261211_2129` (Chris's v16q lap, 3840 x 720, three screens). Station of
each still: the player's x, z in `out/rf2_cars_20261211_2129.csv` at the still's time (chunk start + index x
chunk length / 30), less **2 s**: the renders at the logged time were 50-65 m ahead of the still at Kirk Michael
(`c013_006`) and Glen Helen (`c010_002`), found by rendering every 20 m and matching by eye. Stations (v16q built
metres): `c006_018` 5,227; `c010_002` 14,692; `c011_020` 18,619; `c013_006` 22,770; `c018_006` 36,221 (`c015_008`
dropped: no placement matched). The match is close at Kirk Michael, Glen Helen and 36.2 km (seen), looser at the
other two.

Region compared: the top 430 rows of all three screens (above the cockpit and mirrors), the ModDev menu and the
rear-view mirror left out. Classes per pixel: sky (blue or near-white bright), vegetation (green-dominant), the rest.
Numbers: saturation and value (HSV max) of everything not sky, of the vegetation, and the sky's share.

Mean over the five stations, render minus game (signed / absolute). Old = `--draw reach --sky legacy --alpha dither
--no-normals`; new = the defaults. Same camera (`--triple --height 0.9`) for both.

| Build rendered | Renderer | Saturation, not sky | Value, not sky | Vegetation saturation | Vegetation value | Sky share |
| --- | --- | --- | --- | --- | --- | --- |
| v16q (the build in the captures) | old | -0.24 / 0.24 | +0.00 / 0.05 | -0.25 / 0.25 | -0.03 / 0.06 | +0.04 / 0.05 |
| v16q | **new** | **+0.02 / 0.03** | +0.01 / 0.07 | **+0.01 / 0.03** | -0.01 / 0.04 | +0.03 / 0.07 |
| v16v (prediction) | old | -0.31 / 0.31 | -0.05 / 0.08 | -0.34 / 0.34 | -0.04 / 0.09 | +0.04 / 0.11 |
| v16v (prediction) | new | -0.13 / 0.13 | -0.05 / 0.08 | -0.16 / 0.16 | -0.05 / 0.08 | +0.02 / 0.12 |

Per station, game against v16q new (saturation not sky; vegetation saturation): `c006_018` 0.61 / 0.61 against
0.63 / 0.62; `c010_002` 0.70 / 0.81 against 0.75 / 0.82; `c011_020` 0.60 / 0.60 against 0.61 / 0.61; `c013_006`
0.36 / 0.35 against 0.46 / 0.48; `c018_006` 0.52 / 0.52 against 0.56 / 0.54. Mean colour of everything not sky at
`c018_006`: game sRGB 51, 79, 40; v16q old 65, 79, 60; v16q new 51, 77, 41. Sky: game 158-201, 199-219, 224-233
(its own sky, with cloud); new 147-168, 189-202, 230-233 (the film's); old 201-213, 204-214, 208-216 (grey).

- **Colour and saturation**: on the same build the new defaults land within 0.03 of the game's saturation (was
  0.24-0.25 short) and within 0.04-0.07 in value. Computed, on 3 x 1280 x 430 pixels a station.
- **v16v prediction**: rendered the same way, v16v is 0.13 less saturated than v16q was in the game (vegetation 0.16):
  the look pass's darker, less saturated greens (hedge_mass, leaf atlases) will read that much calmer in the game,
  if the IBL materials take the same tone as the legacy ones (not yet seen).
- **Draw distance**: what is drawn now follows the `.scn` (v16q at 36,221: 1,793 objects, far land to 21 km, trees
  to 2.4 km, 48 casters and 5 hulls in shadow range; v16v at 14,691: 1,278 objects, Tufts to 177 m). Seen at
  `c018_006`: the game shows a flat-topped hedge box floating above the trees ahead (a hedge drawn at LOD1) and the
  new render shows the same box, which the old 600 m LOD0 cut did not; the far land on the left (pale band at the
  horizon) is now drawn where the old renders showed sky. The sky share is within 0.07 of the game on average
  either way, because at these lowland stations near hedges and trees fill most of the frame; the far land matters
  most on the Mountain, where no capture exists yet.
- **Placing**: the remaining value differences (up to 0.13 at Kirk Michael, where the render is 10-20 m off and
  catches more white house) are placing, not tone.

The grade was fitted on the same five v16q stations (grid search on the four colour numbers). Held out one station
at a time, the fit chose exposure 1.0-1.25, saturation 1.5, blue 0.8 every time, and the held-out error (sum of the
four) fell from 0.48-1.06 to 0.07-0.35: the grade generalises across these stations. It is a fit to the game's
picture on the v16q materials (mostly legacy shaders); the v16v IBL scenery has not been seen in the game, so its
grade is unproven.

## Using it

- Compare builds with the same flags. To match a capture: `--triple --height 0.9 --res 1280x720` and the station
  and side of the still.
- For the old look, add `--draw reach --sky legacy --alpha dither --no-normals`.
- `views` in the spec renders several camera places from one cut (used to place the stills above).
- Finding what draws something (0.19.0): `--hide FarHedges,FarWoods` leaves out objects whose names start with those
  prefixes, `--only Terrain,Walls` draws only those; render once per guess and compare (the Quarterbridge slab was
  found this way: gone with `--hide FarHedges`, there with `--hide FarWoods`). `--horizon <file>` reads the far
  objects from another `scenery_horizon.obj` (a `horizon.py` change tried on a copy of `build_info.yaml` and
  `centreline.csv` in a scratch build folder, without copying the lap). The temporary cut now goes to its own folder
  per output name, so two renders of one station can run at once.
- Comparing with the film: open the frame for the true station (`tools/film_survey.py frame`, docs/film-survey.md),
  never `s_<station>.jpg` by name; the film's view is about twice as wide as the render's.

## Rendering a section build (14 Dec 2026)

A section build (`pipeline/build_track.py <section>`) has no textures of its own until `pipeline/textures.py <section>`
runs (10-20+ minutes), so agents borrowed a lap's `textures` folder. That folder carries the lap's `materials.json`,
which marks every road material `pbr: L2IBLROAD`, but the IBL material JSONs that name the road's PBR albedo are
written to `build/<b>/materials/`, beside `textures/`, not in it. The section had no `materials/`, so `pbr_road()`
fell back to the legacy two-stage maps (`b_*` x `d_*` x 2, the about sRGB 183 of road-surface-v16s section 1), and
under the June grade the road rendered near white (sRGB 254, against 144-150 on the lap at the same place).

How to render one now:

    python tools/render_offline.py build/<section> <station> out.png --textures out/backup/build_lap_v0.26.0/textures

- `--textures DIR[,DIR]`: fallback folders, searched after the build's own `textures/` for each map and each
  `materials.json` entry (the build's own win), and their sibling `materials/` for the IBL JSONs. The section's own new
  atlases stay in its `textures/`; nothing has to be linked or copied.
- A junction or symlink to a lap's `textures` still works (the link is followed to that lap's `materials/`); a plain
  copy works for the road (its PBR maps are found by the names `materials_json.write_road` gives them) but its IBL
  scenery falls back to legacy maps: prefer `--textures`.
- The script prints where it read textures and material JSONs from, and a WARNING per road material it can only
  draw from the legacy maps.
- Section stations are map stations; the lap's are about 3 m less near Union Mills (compare `map_station_m` in the
  two `centreline.csv`). Section builds have no `.scn`, so they render as `--draw reach`: compare with the lap at
  `--draw reach` too.
- Check (rtest section, Union Mills 4.0-5.6 km, against v0.26.0 at the same map stations, tarmac-only patches,
  median sRGB): town 4,220 section 147,157,148 vs lap 144,154,146; country 5,000 section 149,162,156 vs lap
  148,162,157. Before the fix both sections read 254-255. `tests/test_render_offline_road.py` covers the lookup.
