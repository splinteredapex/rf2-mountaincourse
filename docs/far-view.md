# The far view: what lies beyond the roadside

12 Dec 2026, after v16r (review-v16r rank 8: "hills one colour; no haze"; plan-review-look-pass 7 and 8: solid far
canopy, far trees as saturated as near ones). **Seen** = measured from a film, the map or the satellite.
**Estimated** = a fit or a rule. Nothing here has been seen in the game yet.

## What the films show (2023 onboard, clear day; 9 x 13 texel means)

| Place, film time | What | sRGB | Saturation |
| --- | --- | --- | --- |
| Windy Corner, 1090 s | moor beside the road | 139, 125, 80 | 0.42 |
| | fields about 3 km off | 132, 143, 112 | 0.22 |
| | ridge about 5 km off | 136, 150, 162 | 0.15 |
| | farthest ridge | 168, 192, 216 | 0.22 |
| | sky at the horizon | 221, 240, 255 | |
| Creg-ny-Baa approach, 1134 s | moor beside the road | 115, 115, 74 | 0.36 |
| | the plain towards Douglas, 4 to 8 km | 114, 127, 117 | 0.10 |
| | sea at the horizon / sky above it | 114, 158, 195 / 166, 197, 229 | |
| Verandah, 993 s | grass beside the road | 125, 119, 96 | 0.23 |
| | sea / sky above it | 113, 168, 217 / 169, 203, 238 | 0.48 |
| Cronk-y-Voddy, 376 s | grass / woods 500 m / far fields / horizon | 105,114,63 / 98,100,79 / 152,175,192 / 196,213,237 | 0.44 / 0.22 / 0.21 |
| May Hill, 802 s | hedge / wooded hill 1 km / hill 3 km | 130,142,72 / 76,88,53 / 103,114,106 | 0.49 / 0.40 / 0.10 |
| Gooseneck, 867 s | field / northern plain | 135,140,83 / 151,164,170 | 0.41 / 0.11 |

So on a clear day land loses half its colour by 3 km, is grey-green by 5 km and blue-grey by 8 km; the hue
swings from 50-80 degrees to about 208; the sea is a strong blue, darker than the sky above it. Field parcels
3 km away are still told apart by their dark boundary lines (Windy Corner). Distances are estimated from the map.
The 2025 film (behind a screen, banked) shows too little of the horizon to measure.

**Fit (estimated):** share of horizon colour = 1 - exp(-(d - 1.2 km) / 7 km): 0.23 at 3 km, 0.42 at 5 km, 0.62 at 8 km.

## What the build draws now

| Layer | Before (v16r) | Now | Source |
| --- | --- | --- | --- |
| Island beyond 1.5 km (`Horizon_*`) | four flat materials (field, moor, wood, town), 60 objects | one colour map per 4.2 km tile, 55 objects (`far_land_<i>_<j>`): 14,574 mapped parcels each in its measured colour, bank and hedge lines, woods, 42,281 roofs, roads | parcels, roofs, roads, hedges, walls: OpenStreetMap via Overture (seen). Colours: Sentinel-2, 16 May 2025, per parcel and per 20 m (seen). Canopy heights: Meta/WRI (seen). Bank line round every parcel, roof colours: estimated |
| Haze | none | baked into those maps, the sea map and the far woods' and houses' vertex colours, by distance **from the course** | fit above (estimated). The rider is never nearer than that, so it under-states: the game's haze adds the rest |
| Sea | the river material, grey-teal | its own map (`far_land_sea`): blue, lighter over the shallows Sentinel-2 shows, towards the horizon colour far out | colour: film, scaled to our ground level (estimated); shallows: seen |
| Far woods, hedge lines (`FarWoods_*`, `FarHedges_*`) | boxes with flat lids: hard straight skyline | sloped flanks; a cut-out strip of crowns on every outside edge and across every 18 m of canopy (`far_treeline`); paler with distance | shapes estimated; places and heights seen (canopy data) |
| Far houses | one brightness at any distance | walls and roofs paler with distance | estimated |

Colour level: the maps are scaled so the median parcel equals the near terrain's grass (`grass_terrain`), so the
join at 1.2 to 1.5 km is a change of detail, not of colour. Knobs: `config/course.yaml` `horizon.far_land`,
`soft_treeline`, `canopy_rgb`; every default is in `pipeline/farland.py`.

Refresh the satellite colours (rare): `python pipeline/farland.py fetch` (open internet, 2 minutes).

## What the game offers for haze (found, not yet tested)

- `.gdb` sky keys (`config/track.yaml` `sky`): `HazeBaseScale` 1.2 and the rest, against Loch Drummond's 0.8
  (plan-review-look-pass). Read without complaint (Run 3); what they do to distant land has never been judged:
  review-v16r still says "no haze".
- `.scn` fog (`FogMode`, `FogIn`, `FogOut`, `FogDensity`, `FogColor`): stock scenes write none. We wrote one up to v14
  only together with our own sun and ambient, which over-exposed the scene (Run 14), so fog alone is untested.
  `config/track.yaml` `scene_fog` now writes the fog line by itself (off). Density 0.00014 = the film fit.
- Fog is a game setting: no offline render shows it. If either turns out to work, lower `haze_strength`.

## Proof and budget

`python tools/far_view.py sheet build/lap <before scenery_horizon.obj> <after scenery_horizon.obj> out/renders/far_view`
writes film | before | after for each place (offline render, road and terrain only, **no roadside scenery, no game
haze**; film frames are not for release). Rendered: Cronk-y-Voddy, May Hill, Gooseneck, Verandah, Windy Corner,
Creg-ny-Baa. Not rendered: Bray Hill, Ballacraine, Barregarrow, Sulby Straight, Mountain Mile, Bungalow (the list
and look directions are in `tools/far_view.py`).

Per 180-degree view, `tools/view_budget.py` method, horizon objects only (the rest of the build is unchanged):

| View | Objects | Triangles |
| --- | --- | --- |
| 2,000 m (worst of the lap) | 115 -> 109 | 173,252 -> 191,444 (lap worst about 1,214,000 -> 1,232,000 of 1,500,000) |
| 38,750 m (worst of 35-40 km) | 94 -> 95 | 60,350 -> 76,634 |

Textures: +192 MB (31 maps at 2048, 16 at 1024, 8 at 512, the sea, the crown strip; DXT5). `px_near: 1024` makes it 80 MB.

## Check in the game

1. Windy Corner, Creg-ny-Baa, Cronk-y-Voddy: does the far land read paler and bluer, and is it too much with the
   game's own haze on top? (`haze_strength`.)
2. The join 1.2 to 1.5 km from the road: a change of colour or brightness there means the two-stage colour
   convention differs between near and far (it should not: same shader, same grain).
3. Tile edges every 4.2 km: any line across the hills is the map's edge texel showing (mips).
4. Crown strips seen end-on stand as thin slivers; flanks facing the sun are lighter than their neighbours. Both
   want up-facing normals on `FarWoods_*` and `FarHedges_*` (the OBJ writers carry none: with the smooth-normals work).
5. The sea from the Verandah and the Bungalow: blue, not grey; no hard line at the horizon.
6. Frame rate at 2,000 m and load time with the extra 192 MB.

## Not done

- The near terrain (road to 1.5 km, `build_track.py`): done 14 Dec, each field parcel tints its vertex colours
  (`pipeline/fieldtint.py`, `config/materials.yaml` `field_parcels`; docs/scenery.md "Moor plants, moor water, far slabs
  and fields"). The parcel edges are as sharp as the terrain's vertices.
- Single far trees (`TreesFar`, `Trees`) carry no distance tint.
- Snaefell's summit buildings and masts, the Laxey wheel, Douglas's sea front: not modelled as landmarks from afar.
- Six of the twelve places are not rendered; no second film was measured.
