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

## The Mountain (T-029 and T-039, 17-18 Dec 2026)

Chris after 0.36.0: the hills within a mile or so of the Mountain road read as one smooth grey-brown, and shrubs pop in
over the Mountain. What was found, what changed, and what only the game can show. **Seen** = measured from Chris's
game stills, a film or Sentinel-2. **Estimated** = a fit or a guess.

### Why the hills were one colour

- **Seen, in the game:** Chris's 0.36.0 stills at 46,284, 48,347, 49,558 and 52,122 m (c029_021, c030_012, c030_025,
  c031_026): the moor slopes are one flat grey, hue 85-95, saturation 0.05-0.09, no patch at all (e.g. the hill left of
  the Verandah 108, 114, 102, standard deviation about 4). The 0.19.2 stills (legacy shader, 13 Dec, c026-c029) drew
  the same slopes olive-brown with visible patches. The 2023 film: 122-130, 120-124, 87-95, hue 50-56, saturation 0.27-0.29.
- **Cause (strong lead, not proved):** since 0.32.0 the moor ground is on the IBL shader (`vcol_group: true`). Rendering
  0.36.0 offline without the moor's vertex colour (`tools/render_offline.py --no-vcol`) matches the game's uniform slopes;
  with it, it does not. So the IBL shader appears to ignore VERTEXCOLOR (the untested question in docs/pbr-materials.md),
  and its grain albedo repeats every 2 m with a 512 px overlay, so past 100 m it is one colour. The fine regular grid
  on Snaefell's flank in c030_025 (Bungalow, about 5-6 m apparent pitch) fits that 2 m tile at low mips (estimated).
- **Likely the same on the lowland fields**: `field_parcels` vertex colour sits on IBL ground too. Not checked here.

### What changed (each switch on; `false` restores 0.36.0)

| Switch | File | What it does |
| --- | --- | --- |
| `pbr.scenery.moor_ground_legacy` | `config/materials.yaml` | scrub, moor_grass, moor_verge back on the legacy two-stage shader: the 4096 px moor mosaic over 256 m times vertex colour (seen drawing in 0.19.2). moor_bank and moor_earth stay IBL. Textures: about -17.8 MB (their `_Alb` and `_Ova` maps go) | **Off since T-077 (18 Dec, below)** |
| `moor_measured` | `config/materials.yaml`, `pipeline/moortint.py` | each moor vertex beyond 40 m from the centre line takes Sentinel-2's colour (16 May 2025, 20 m; seen) against the median moor round the Mountain road (sRGB 106, 109, 82), eased in to full at 160 m: heather blocks (Slieau Ouyr, Clagh Ouyr, North Barrule) dark, Snaefell's grass pale, intakes green. The made-up drifts kept at half strength there. Luma spread over the moor p10 0.83, p90 1.07 (estimated knobs: luma_k 0.85, chroma_k 0.7, clip 0.5-1.4) |
| `moor_measured.film_tone` | same | the moor ground's vertex colour x (1.04, 0.97, 0.95), verge (1.04, 0.94, 0.92): warmer, less green. Estimated from the sheets below |
| `horizon.far_land.sea_blue` | `config/course.yaml` | sea 50, 96, 146 and at most 0.35 of the horizon colour baked in (was 64, 100, 132 and 0.6). Seen: game sea 121, 160, 181 (sat about 0.2) at 52,122 m against the film's 115-140, 172-178, 213-220 (sat about 0.4) |
| T-039 `draw_m`, `draw_jitter`, `lod.kinds` | `config/track.yaml` | MoorCover 80 -> 400, MoorMid 140 -> 420, MoorTall 240 -> 460, MoorFringe 200 -> 400; jitter 0.3 -> 0.2; a far level (one card per plant) beyond 60 / 90 / 120 m for the first three |

Haze: `HazeBaseScale` stays 0.8. The film's valley 3-4 km off is well hazed (134, 144, 130), and the grey slopes
were the shader, not the haze (0.19.2 drew olive slopes under haze 1.2). Hill fog (`mist.draw`) stays off.

### Proof

`python tools/mountain_views.py sheet <film frames> <0.36.0 build> <after build> <out> --before-no-vcol --lap-ref <lap build>`
writes film | before | after at ten places from Guthrie's (43,066 m) to Creg-ny-Baa (54,900 m); offline renders, **no
game haze**, 13 mm lens at 2.2 m. The before pane is rendered without the IBL moor's vertex colour, as the game draws it.
Film frames: `tools/mountain_views.py frames` (not for release; kept under `work/`).

Moor ground in the ten sheets (mean over the slope boxes; offline render grade fitted to the legacy shader):

| | far slope: hue / sat / patchiness | mid slope: hue / sat / patchiness |
| --- | --- | --- |
| 2023 film | 50 / 0.27 / 0.088 | 56 / 0.29 / 0.149 |
| 0.36.0 (render as the game draws it) | 67 / 0.25 / 0.091 | 68 / 0.20 / 0.108 |
| after (section build, 18 Dec) | 59 / 0.27 / 0.119 | 64 / 0.24 / 0.126 |

The renders sit about 0.1 lighter than the film throughout (render exposure, docs/offline-render.md), so level is
not judged from them. The render's grade over-saturates the mosaic's warm drifts (orange-yellow patches near the road
at Windy Corner, saturation 0.5 against the film verge's 0.32); 0.19.2's game stills of the same mosaic show olive-brown,
not orange. Skyline: the hills named in `work/refpack/mountain_views.csv` (30 m DSM, estimated) stand where the film
puts them; the far land covers the whole island, so South Barrule and the southern hills close the view from
Hailwood's, Windy Corner and Kate's.

Pop-in, `python tools/popin_check.py <build> --from 41800 --to 56200` (reads the built `.scn`: nearest switch-in =
LODOut - the cell's radius, and a 10 m walk along the road):

| | 0.36.0 lap | after (Mountain section) |
| --- | --- | --- |
| nearest switch-in, MoorCover / MoorMid / MoorTall / MoorFringe | 56 / 98 / 177 / 140 m | 320 / 339 / 368 / 330 m |
| walk: nearest switch-in ahead | 48 m | 311 m |
| walk: moor-plant triangles in view (mean / max) | 13,713 / 19,150 | 18,669 / 25,912 |
| walk: moor-plant objects in view (mean / max) | 30 / 40 | 84 / 112 |
| walk: triangles switching per 10 m (p95) | 2,352 | 750 |

Budget: no moor plant lies near the lap's worst view (2,250 m); 0-5 km and 13-14 km carry none. On the Mountain
(0.36.0 worst 48,750 m: 591,240 triangles, 395 objects) the change adds about 7k triangles and 72 objects at most:
well inside 1.5 M and 1,200. Textures about -18 MB. 2,317 two-level plant cells.

Still drawn nearer than 300 m: `Tufts` (0.15-0.35 m verge tufts, edge lane, drawn 100 m). Most are under 0.3 m; the
tallest are at the limit. Left for the edge lane.

### Check in the game

1. 46-55 km: the slopes olive and gold with darker heather blocks (Slieau Ouyr east of the Bungalow, Clagh Ouyr
   above the Mountain Box), not one grey. If still grey, the legacy shader is not drawing the vertex colour either.
2. The Bungalow (49,558 m): no fine grid on Snaefell's flank.
3. The sea from the Verandah, Windy Corner and Kate's: blue, darker than the sky, not grey.
4. No moor plant switching in nearer than about 300 m; no sudden lines of plants.
5. fps over the Mountain: 1% low above 150 (T-029) and 130 (T-039) on the test PC.

### Round 2 (T-052, 18 Dec 2026): landmarks and the sea in view

Each viewpoint from the 2023 onboard film (SEEN, frame at the lap station; the 2022 road-car film was in fog over the
Mountain and confirms only near things) against the 0.37.0 lap build (offline triple render, eye 0.9 m).

| Station | Film shows (SEEN, 2023) | 0.37.0 had | Added |
| --- | --- | --- | --- |
| 43,066 Guthrie's | North Barrule's flank right, the northern plain, sea far behind | flank, plain | far clip 40 km (the sea beyond 13 km) |
| 44,500 Mountain Mile | moor ahead, Snaefell's masts on the skyline ahead (-4 deg) | moor, no masts | Snaefell masts (`FarMasts`) |
| 46,284 Mountain Box | Clagh Ouyr, the masts ahead right | no masts | masts |
| 47,100 Black Hut | a mast on the hill ahead | no mast | masts |
| 47,840 Verandah mid | green verge, olive-straw slopes, the sea far left | ochre verge, cyan sea | review items below |
| 48,347 Verandah | the sea far left, the mountain railway a dark line across the left hill, two masts right | sea (only to 13 km), no railway beyond 600 m, no masts | railway bed beyond 400 m (`FarRail`), its poles beyond 90 m (`FarPoles`), masts |
| 49,594 Bungalow | station gable, green poles, tram line climbing left | station, near tramway | railway and poles on up the slope |
| 50,800 Hailwood's | the south of the island, Carnane mast far ahead | south hills, no mast | Carnane mast (ESTIMATED by sight line) |
| 52,212 Windy Corner | sea left, Laxey valley fields right, hazy far hills | sea within 13 km only, far land dark-green | far clip; mountain haze |
| 53,600 Keppel to Kate's | valley fields, plantation, bluish far hills | dark, saturated far land | mountain haze |
| 54,200 Kate's | sea and Douglas Bay ahead left | no sea (beyond 13 km) | far clip |
| 54,900 Creg-ny-Baa | sea across the horizon, Onchan and Douglas, Creg mast left, field walls right | no sea; no mast | far clip; Creg mast; land across the sea (`FarCoasts`) |

Already present and confirmed by the films (nothing added): the Snaefell summit and Bungalow buildings (FarBuildings),
plantations (FarWoods and the far land map), Sulby and West Baldwin reservoirs (far land map), farms and towns.

**Why the sea was missing at 48,347 and 52,212 m.** Two causes. (1) The far clip was 13 km (`.scn` ClipPlanes, and the
offline renderer used the same): Douglas Bay lies 18-26 km from Windy Corner, the sea horizon from Kate's and Creg
further, so both were cut. (2) At the Verandah the sea lies 66-117 deg left of the road (viewshed from the 30 m DSM): within
13 km only at -75 to -114 deg, outside the test PC's +-71 deg three screens, so it shows only as the road turns. Chris's
0.36.0 still c031_026 does show sea left at about 52,122 m. Now: the clip is 40 km and the sea is in view at 47,840,
48,347 (as the road turns), 52,212, 54,200 and 54,900 m.

#### What changed (each switch on; `false` restores 0.37.0)

| Switch | File | What it does | Cost |
| --- | --- | --- | --- |
| `far_view` | `config/track.yaml`, `pipeline/rf2_files.py` | ClipPlanes far 13,000 -> 40,000 m, Horizon drawn to 41,000 m. The sea sheet's edge at 40 km sits about 0.6 deg down from 420 m, near the true horizon dip. Near plane stays 0.5 m | no objects; the horizon's 136k triangles drawn further (the worst Mountain view counts them already) |
| `horizon.far_marks.masts` | `config/course.yaml`, `data/far_marks.csv`, `pipeline/farmarks.py` | five lattice masts: Snaefell summit (two, SEEN 2023 977.4 s and 1,001.8 s), Creg-ny-Baa (SEEN 1,133.4 s), Carnane and Beary Park (ESTIMATED). Positions OSM (ODbL), heights ESTIMATED | 4 objects, 120 triangles |
| `horizon.far_marks.mountain_railway` (+ `poles`) | same | the Snaefell Mountain Railway's bed (dark 3.2 m strip) beyond 400 m from the course and a pole every 30 m with its arm beyond 90 m, along OSM's line, drawn to 5 km / 1.5 km | 14 objects, 4,936 triangles, 243 poles |
| `horizon.far_marks.coasts` | same, `data/far_coasts.csv`, `tools/far_coasts.py` | land across the sea, faint pastel blue: Galloway, Cumbria, Lancashire, Anglesey and Snowdonia, the Mournes; skyline angles from Copernicus GLO-30 seen from the Bungalow with refraction k 0.13 (467 bearings), drawn as one strip 27-33 km out | 1 object, 922 triangles |
| `horizon.far_land.mountain_haze` | `config/course.yaml`, `pipeline/farland.py` | far land's baked haze reckoned from max(distance from the course, 0.85 x distance from the Mountain road 44.0-56.2 km), so land near Crosby but 5 km from Windy Corner is hazed as seen from the Mountain | none (texture contents only) |
| `moor_measured.film_tone_near` = 0.5 (review-v0.37.0 item 2) | `config/materials.yaml`, `pipeline/moortint.py` | the warm film tone on scrub and moor_grass halved within 40 m of the centre line, easing to whole at 160 m; `moor_verge` loses it (was 1.04, 0.94, 0.92). 1.0 = 0.37.0 | none |
| `horizon.far_land.sea_blue.sea_rgb` (review item 12) | `config/course.yaml` | sea 38, 70, 124 (was 50, 96, 146): darker, hue 218 not 210 | none |

Draw budget, section build 41.8-56.2 km (`rf2_files.py`), full detail: worst 557,226 triangles, 340 objects at 42,050 m
(T-029 section: 553,948 / 312). `tools/view_budget.py build/mountain`: worst 494,825 triangles at 54,500 m, 367 objects
at 54,250 m. Textures: none new (far land maps rebuilt at the same sizes, 293 MB). Nothing new depends on vertex colour:
masts, railway and coasts use the legacy `bld_wall` atlas cells; far land and sea are baked textures. The moor tone
changes do (the moor ground's vertex colour on the legacy shader, as T-029).

#### Proof

Sheets (film 2023 | film 2022 | 0.37.0 | after), `python tools/mountain_views.py triple <frames> <before> <after> <out>`,
three screens of the test PC (142 deg), eye 0.9 m, offline, no game haze: `work/mountain_views_t052/sheets/01..13*.jpg`
(not in git). `--depth-grid` writes each render's distance per pixel, and `mountain_views.py landcol` measures the land
by distance.

Far land (Horizon and Terrain pixels), mean sRGB / saturation / hue, render grade (about x1.5 saturation):

| | 3 km | 5 km | 8 km |
| --- | --- | --- | --- |
| 2023 film (above) | 132, 143, 112 / 0.22 / 79 | 136, 150, 162 / 0.15 / 208 | 152-168, 175-192, 192-216 / about 0.2 / about 205 |
| 0.37.0, Windy Corner to Creg (52,212-54,900) | 145-155, 163-194, 102-132 / 0.32-0.38 | 149-164, 180-194, 118-143 / 0.28-0.34 / 90-94 | 136-152, 153-182, 91-114 / 0.38-0.41 / 76-86 |
| after, same places | 147-155, 181-194, 115-134 / 0.31-0.38 | 160-166, 194-197, 145-150 / 0.23-0.26 / 96-103 | 166-179, 202-214, 166-181 / 0.16-0.20 / 121-141 |

At 8 km the land now reads hazy (saturation in the film's range, hue moving from olive towards the film's blue-grey). At
5 km saturation fell from 0.31 to 0.25: divided by the render's x1.5 it is 0.17 against the film's 0.15 (ESTIMATED
within range); the hue stays green, the game's own haze is not in the render. 3 km is mostly near terrain, unchanged.

Review items: at 47,840 the verge is now green and the slopes beyond 160 m straw; the bank right of the road
(`moor_bank`, IBL, edge lane) keeps yellow-orange patches: its drift colours are neutral (grass 1.0, 0.99, 0.94, heather
0.70, 0.68, 0.60), so the orange is in its albedo and the render's grade; left for the edge lane. The sea renders at hue
207 against the film's 208-210 (was 196); the render draws it brighter than its sky (the texture itself is 74, 103,
146), so judge its level in the game. North Barrule from 40,800 m (outside this section) is tan because the measured moor
colour (Sentinel-2, 16 May) is warm there (vertex multipliers about 1.0, 0.9, 0.8 beyond 160 m); film_tone adds only 4 %
red. Not changed: a seasonal question for the moor_measured lane.

#### Check in the game

1. The sea from the Verandah (left, as the road turns), Windy Corner (left), Kate's and Creg (ahead): blue, darker than
   the sky. The far coastline across the sea: faint, steady, no flicker at 30 km (depth precision at the 40 km clip).
2. Snaefell's masts from the Mountain Mile and Black Hut; the Creg mast left at 54.9 km; Carnane far ahead from Hailwood's.
3. The railway: a dark line with poles up Snaefell's flank from the Verandah and the Bungalow.
4. Far land from Windy Corner to Creg: hazier and bluer at 5-8 km.
5. Verges at the Verandah and the Bungalow green, not ochre.
6. fps over the Mountain: the far clip adds draw distance only to the horizon; 1% low as T-029.

#### Left

- The Laxey Wheel, Douglas's sea front, the Bungalow and summit buildings' detail from afar; the Snaefell mast heights.
- Field walls up the slopes and fences beyond 40 m: edge lane or a later far round.
- North Barrule's colour (above); `moor_bank`'s orange drifts (edge lane).

### T-077 (18 Dec 2026): the moor ground back on IBL

Chris, drive of 0.39.1 (the first build with `moor_ground_legacy` he drove): "Inside of Gooseneck landscape is see-through /
textures are late to draw". **SEEN** in his stills (`out/capture/drive_20261218_2056_*`, private): on the legacy shader the
moor ground draws dark and flat, not olive with patches. The hill behind the Gooseneck and the slopes at 41,839 m (c029_004,
c030_006) read sRGB about 63, 70, 57 with no texture; 0.36.0 (IBL, no vertex colour) drew the same ground pale grey
(c027_021, c028_004) and 0.19.x (legacy, 13 Dec, c024_010) olive-brown and textured, about 95, 104, 69. Inside the bend the
scrub ground shows as dark brown bands between bright gorse, the walls and the upper arm of the road, so the gorse seems to
stand over nothing. A pixel-by-object render (`work/far_views_t077/label_40914.jpg`: still | offline render | object map)
puts `Terrain_041_scrub` there, with `Walls_163_moor_bank`, the verge and the road's upper arm. **Ruled out:** a missing
piece or a short range. Every ground piece in view from 40,914 m has its centre within 3,000 m (largest 2,420 m,
`Terrain_044_scrub`), the moor plants are drawn to 350-490 m (`.scn`), and the material and its maps are installed (GMT:
`L2BUMPSPECMAPT0XT1` with `b_scrub`, `d_moor`, `s_scrub`, `n_moor`, all in ModDev; no stale `scrub.json`), normals face
up. **Not known:** why the legacy shader now draws it so dark (lighting changed since 13 Dec; the far land, also legacy, has
haze baked in bright). The offline renderer does not show it (it draws the legacy moor pale straw).

**Change:** `pbr.scenery.moor_ground_legacy.enabled: false`. T-053's `AlbedoMultiply` was validated in 0.39.1, so on IBL the
moor now draws its vertex colour, which carries `moor_measured`'s heather blocks and drifts: the reason for legacy is gone.
The JSONs are 0.36.0's with `VERTEXCOLOR: AlbedoMultiply` (checked by building them alone). Cost: textures +17.8 MB (three
`smc_*_Alb` 5.6 MB, three `_Ova` 0.35 MB); no objects, no triangles; no GMT export (the JSONs are read by name).
`true` = as 0.37.0-0.39.1. The same material covers the whole Mountain (40-58 km, 308 pieces, 369k triangles) and 68 lowland
pieces (5-40 km), so the change is lap-wide. ESTIMATED until Chris drives it.

Check in the game: the inside of the Gooseneck and the hill behind it olive to straw with darker heather patches, ground
under the gorse; the Mountain's slopes not one flat dark grey; frame rate unchanged.

## The course's ground beyond 3 km: the fill (T-059, 18 Dec 2026)

**The draw distance of ground in the game (SEEN, 18 Dec).** The game honours the GMT's own range: a ground piece whose
`.scn` line has no `LODOut` (every build up to 0.38.0, and this one) is drawn only while its centre is within 3,000 m of
the camera (`windows/export_gmt.py` gives it 0-3,000 m). Test: three of Chris's 0.36.0 stills from the Mountain (c032_010
about 53,540 m, c032_023 about 54,580 m, c034_010 about 56,790 m), each with 5-12 km2 of course ground 3-13 km away in line
of sight (30 m height model, ESTIMATED), rendered from the 0.36.0 backup with ground to the 13 km clip (A) and with ground
cut at 3,000 m from its centre (B) (`work/far_ground_t059/finding2/sheet_*.jpg`: still | A | B | still with A != B marked).
All three stills show what only B shows, at B's places: a pale blue strip in the land right of the road (c032_010), a
cyan patch right of Kate's Cottage (c032_023), and a blue sheet ahead with Onchan's houses standing in it (c034_010).
A shows land at each. The match is in shape and place; the renders' framing differs a little (station known to +-90 m).
So the pale blue strips the owner has seen from the Mountain are the sea sheet through a hole in the island mesh.

**The hole.** The island mesh (`Horizon_*`, 150 m cells, sunk 6 m) leaves out every cell with a corner more than 300 m
inside the near terrain (`horizon.py` `keep`), a band 2.5-3 km wide along the whole course. Beyond 3 km from the camera
the near ground is gone and the sea sheet (-0.5 m ASL) shows through.

**Change** (`config/track.yaml` `far_view.ground_fill`, on; `enabled: false` = the hole, as every build to 0.38.0, after
re-running `horizon.py`). It is read on its own, so it works with `far_view.enabled: false` (13 km clip) too.

- Ground, road and verges are drawn exactly as before: their `.scn` lines are left as they are (no `LODOut`), so the GMT
  export keeps 0.36.0's 0-3,000 m and nothing about drivable surfaces changes. (Writing `LODOut=(3000.0)` would say the
  same thing twice, and the exporter would then read 3,000 from the scene file instead of its default: no gain, a new
  path to test.)
- `horizon.py`: the hole's cells that touch land (`fill_mask`: with `keep` it covers every land cell, never both) are
  added to the island tiles themselves (`Horizon_NNN`, the same 55 objects, the same far-land map and material, drawn
  to the Horizon's distance). **No new objects**, 6,118 cells, 12,236 triangles; the far-land PNGs are unchanged.
- **The fill lies under the near ground everywhere**, so it can be drawn at every distance with no `LODIn`. Each fill
  node's height is the lowest vertex of the near ground (Terrain, road, pit lane, verges, side roads, rivers: the
  `track_s*`/`scenery_s*` OBJs, 1.36 M vertices) within `reach_m` (210 m: the node's four cells and any triangle reaching
  into them, binned at 30 m), less `margin_m` (6 m). Drop below the old island height: median 26.6 m, 95 % 88.8 m, max
  148.5 m (deep valleys: the fill follows the valley floor across the whole cell). From 3 km away land a few tens of
  metres low is far better than sea.
- **The coasts** (`sea_floor_m` 0.3 ASL, the island mesh's own land line). Where the near ground runs down to the shore
  (Douglas, Kirk Michael, Ramsey), the margin would put fill nodes under the sea sheet: the sea came back there and
  dragged the island cells round it under (SEEN in a first render at Kate's Cottage: 21 depth samples island -> sea). So no
  node goes below 0.3 m ASL (or its old height if that was lower), and none above the lowest near ground round it: 334
  of 6,572 nodes are held there, 6 m to 1.5 km from the road (median 571 m); there the fill is less than 6 m under the
  near ground (never above it).
- **Depth precision** (ESTIMATED: 24-bit depth, 0.5 m near plane; the game's format is not known): step about
  d^2 / (0.5 x 2^24): 0.12 m at 1 km, 0.48 m at 2 km, 1.07 m at 3 km, 2.98 m at 5 km. Near ground is drawn to at most
  about 5 km (centre within 3 km, pieces up to about 2 km across), so 6 m is twice the worst step. At the sea-floor
  nodes the gap is smaller, but they lie by the shore where the near ground is flat and the camera rarely looks along it
  from 3-5 km at a grazing angle.
- `tests/test_ground_fill.py`: switch on by default and independent of the clip; the fill covers the hole and nothing
  else; synthetic valley and cutting under the ground by the margin; the coast floor; the built nodes
  (`build/lap/horizon_fill_nodes.npz`) all under the near ground by the margin or held at the floor, none above it.

**`draw_budget` now counts what the game draws** (`rf2_files.py`): ground, road and verges whole while their centre is
within 3,000 m (`GMT_DEFAULT_M`) and in front. The old rule (Terrain to the far clip, road and verges to 4 km) is kept as
`old_rule_*` columns in `draw_budget.csv` and lines in the detail block, and the build log prints both worst views.

Scene-file truth (same counter for all three: `.scn` levels and LODs, `objects.csv`, ground to 3,000 m from its centre;
0.37.0 and 0.38.0 recomputed from their own files, `work/far_ground_t059/v2/scn_truth_037_038.txt` and `v2/on/scn_truth.txt`):

| Worst 180-degree view | 0.37.0 | 0.38.0 | This branch, fill on |
| --- | --- | --- | --- |
| Full | 983,273 / 680 (2,000 m) | 995,742 / 710 (2,000 m) | 1,000,186 / 710 (2,000 m) |
| High | 923,061 / 671 | 935,004 / 701 | 939,448 / 701 |
| Medium | 896,819 / 630 | 908,170 / 655 | 920,406 / 655 |
| Low | 795,677 / 584 | 807,028 / 609 | 819,264 / 609 |
| Full at 38,750 m (Ramsey) | 800,322 / 533 | 821,971 / 565 | 828,215 / 563 |

`draw_budget` (game rule; old rule in brackets, as printed up to 0.38.0), this branch:

| Detail | Fill off | Fill on |
| --- | --- | --- |
| Full | 987,882 / 707 | 1,000,118 / 707 at 2,000 m (old rule 1,521,810 / 1,042) |
| High | 927,144 / 698 | 939,380 / 698 at 2,000 m (old rule 1,461,072 / 1,033) |
| Medium | 908,102 / 679 | 920,338 / 679 at 2,250 m (old rule 1,440,020 / 1,014) |
| Low | 804,706 / 619 | 816,942 / 619 at 2,250 m (old rule 1,336,376 / 952) |

The fill adds 12,236 triangles and no objects in every worst view (scene file: off 987,950 / 710, on 1,000,186 / 710 at
Full). The two counters differ by a few objects in how they merge verge parts. What the branch carries over 0.38.0
besides the fill is other sessions' work merged since (far hedges 237 -> 226 objects). Every view is well inside
1.5 M triangles and 1,200 objects; the old rule's 1.52 M / 1,042 were never drawn.

**Checks (offline renders, `--draw game`, `work/far_ground_t059/v2/renders/`).**

- Poke-through from the car (eye 1.15 m; fill off | on | difference, depth sampled every 6th pixel): Glen Helen 15,522 m,
  Laurel Bank 13,868 m, Ballaugh Bridge, Sulby Bridge, the Gooseneck, the Verandah, Kate's Cottage, Governor's Dip, the
  pit area, and on the coasts Douglas (1,700 m), Kirk Michael (23,900 m) and Ramsey (38,750 m)
  (`sheet_poke_*.jpg`, `v2/poke_result.txt`). Nine of twelve places: 0-28 pixels differ by more than 30 of 765, none
  nearer than 3 km. **Nowhere does the fill show over the near ground.** Two kinds of change nearer than 3 km, both the
  fill showing where the sea sheet showed before: through hairline cracks in the near ground (Ramsey, 89 pixels along the
  grass edge 6-170 m away) and at Kate's Cottage (sea to land from 223 m on). Kate's Cottage: 6,346 pixels, the blue
  patches towards Onchan and Douglas 3-5 km away become land (117 depth samples sea to island); 21 samples at 4.6-5.2 km
  on Douglas Bay's shore go island to sea, where the near ground runs below sea level and the fill follows it down: the
  shore there moves inland by part of a 150 m cell.
- The three stills' places, case B (`sheet_still_*.jpg`: still | fill off | fill on | ground to the clip): all three blue
  places of Chris's 0.36.0 stills are land with the fill on (c032_010 2,946 pixels changed, c032_023 8,474, c034_010
  7,321, all of them 3 km and more away; magenta on the sheet).
- The hand-over at 3 km: the same sheets' last row draws the near ground to the clip
  (what the game does not do) against the fill: the difference (cyan, 3,900-9,700 pixels) is the land beyond 3 km a
  little lower and a little lighter, the far-land map's colour; no gap and no sea. It is a change of shade at the join,
  not a step you can see from the car in these renders (ESTIMATED for the game's lighting and haze).

**Seen from the car: the course's ground beyond 12.2 km never (ESTIMATED).** Line of sight over the 30 m height model from
the eye (1.2 m) at every 250 m of the lap to the course's ground: the farthest in sight are the Verandah's slopes from
Quarterbridge (12.0-12.2 km) and Ballacraine from Glencrutchery Road (11.5-11.8 km). Ground 3-12 km away is in sight
in many places, and that is where the fill shows.

**Superseded.** A first version cut the near ground at 13 km (`LODOut`) and added fill pieces from 13 km
(`ground_handover`). Against what the game really draws (3 km) that would have added +871,455 triangles and +550 objects at
2,000 m (`work/far_ground_t059/finding2/cost_vs_gmt3km.txt`), so it was replaced by this design before merging.

### Check in the game

1. From the Mountain (53-57 km: the Bungalow to Kate's Cottage and Creg-ny-Baa) look down at Douglas, Onchan and the
   valleys: no pale blue strips or patches in the land.
2. Watch the land about 3 km away as you drive: where the near ground ends the land is lower, tens of metres in
   valleys. A visible step or seam there is the price of the fill; say where it is worst.
3. No flicker or green patches coming through the near ground, especially across valleys 2-5 km away and on the
   coasts at Douglas, Kirk Michael and Ramsey.
4. fps at Quarterbridge (2,000 m) and Ramsey (38,750 m): the same as 0.38.0 (+12k triangles, no objects).

## T-078 (18 Dec 2026): far scenery switching in, houses on the sea from Kate's Cottage

Chris, drive of 0.39.1: "Distant scenery after Ballagarey builds too late, then pops in" and "Buildings look like they're
floating on water in distant view from Kate's Cottage".

**After Ballagarey: the far hedge lines (MEASURED on the 0.39.1 `.scn` and OBJs; not caught in a pair of stills).**
`FarHedges` (the field boundaries and copses on the hill sides beyond the roadside, `horizon.py`) were drawn to 800 m +
radius from their centre, the shortest of every far kind and shorter than the roadside hedges (900 m). Walking the lap
every 10 m (each switch-in while any part is within +-71 degrees of ahead, nearest part at that moment): from 6,108 m,
just past Ballagarey, to 9.4 km a hedge line switches in every 300-400 m, its nearest part 800-935 m away and 1-7 degrees
up the hill sides of Crosby and Greeba (19 events); 181 from 1 to 40 km, median 830 m. The other far kinds switch in
further: ground 2.2-2.9 km (its pieces' nearest part, the 3,000 m rule), far houses 2.5 km, TreesFar 2.65 km, FarWoods
3.0 km. The stills (one per 30-90 m, the views often blocked) do not show a clean before/after pair.
Change: `performance.draw_m.FarHedges` 800 -> 2,000 and `draw_jitter.FarHedges` 0.15 (each line 1,700-2,300 m, so they
never appear along one line). 800 (and no jitter) restores 0.39.1. Cost (ESTIMATED from `objects.csv`, front
half-plane): +14.5k triangles and +15 objects at most (2.0-2.2 km), +6k / +6 at 6-9.5 km. Not changed: the ground's
3,000 m rule after Ballagarey (the hills there are near terrain; drawing it further costs ~+40-90k triangles where the
frame rate is short) and the other far kinds.

**Kate's Cottage: the houses on the sea (SEEN in still c037_025 at 54,639 m, where he stopped; reproduced by an offline
render as the game draws).** Onchan's far houses (`FarBuildings_167`, drawn to 2,500 m + their 717 m radius) stand 3.1-3.4
km off on the ground of `Terrain_059*`, whose centres are 3.08-3.30 km away, so the game no longer draws it. The T-059 fill
is there (it covers every cell, checked on a 25 m grid) but 30-40 m lower: it keeps under the lowest near ground within
210 m on Onchan's slope. From 300 m up that is below the line of sight, which runs on over it to the sea 5.5-6.5 km away
(`render_offline --depth-grid`: rays under the houses hit `Sea` at 5.5-6.5 km). So the houses stand on the sea.
Change: `far_view.ground_reach` (on; `config/track.yaml`, `pipeline/rf2_files.py` `ground_reach`). Each Terrain piece
within reach of the course from 50,000 to 56,200 m (the high views over Douglas and Onchan) is drawn to 3,000 m +
min(0.5 x its radius, 400 m) from its centre: 95 of 496 pieces, 3,002-3,400 m; the `.scn` line gets LODIn/LODOut, which
`windows/export_gmt.py` writes into the GMT (**needs the GMT export**). `enabled: false` = as 0.39.1. Rendered from the
0.39.1 build with the new `.scn` ranges (hard-linked copy): land under every house (`work/far_views_t078/sheet_kates_reach.jpg`,
private). Counted over five Mountain views (offline, `--depth-grid 2`: building pixels whose first non-building pixel
below is `Sea` more than 300 m further): Windy Corner 52,212 0 -> 0, Kate's 54,200 0 -> 0, Kate's stop 54,639 261 -> 0,
Creg-ny-Baa 54,900 201 -> 0, 56,000 0 -> 0. Cost (ESTIMATED, `objects.csv`, front half-plane): +25k triangles and +7 objects at most (2.5 km, Onchan's pieces
seen from Douglas), +24k / +5 at Kate's, none at 34.5-36 km. The 2.0-2.5 km bin was already under the test PC's floor
(99 fps): check it on the next fps run.

Check in the game: from Kate's Cottage and the Creg, Onchan and Douglas on land down to the shore; after Ballagarey, the
hedge lines on the hills present well before you reach them; fps at 2.0-2.5 km and 54-55 km.

## T-064 (19 Dec 2026): land colour at the Gooseneck, Windy Corner and Kate's; the far coast

From review-v0.40.0 plan 8 and review-v0.38.0 plan 12-13. Film frames, renders and three sheets (film | before | after,
measured boxes marked): `work/moor_colour_t064/` (private). Offline renders: `render_offline.py --triple --res 1280x720
--height 0.9`, no game haze, the renderer's grade (saturation 1.5, blue x 0.8). Terrain colours below are the mean of the
pixels the depth grid calls Terrain or Verge, 30-800 m (or the band given), on the side named; film boxes by hand.

| Place | 2023 film (SEEN) | Render before | Render after |
| --- | --- | --- | --- |
| Gooseneck, inside the bend (41,000-41,100, left) | 866.7 s: 156,150,115 and 122,115,85; hue 50, sat 0.27-0.31, R/G 1.04-1.06, B/G 0.73-0.77 | lap 0.40.1: 145,168,92, hue 79, sat 0.45, R/G 0.86. Section: hue 60-83, sat 0.32-0.46, R/G 0.82-1.00 | section: 156,148,106 hue 51 (41,100) and 153,155,112 hue 63 (41,000); sat 0.27-0.32, R/G 0.99-1.05, B/G 0.71-0.73 |
| Windy Corner, the hill ahead left (52,212) | 1078.6 s: 133-136, 123-129, 97-104; hue 43-49, sat 0.24-0.27, R/G 1.05-1.08 | 160-600 m: 151,147,116, hue 53, sat 0.23, R/G 1.03; 40-160 m hue 60 | not changed |
| Kate's Cottage, the moor right (54,200) | 1116.7 s: 107,101,88 hue 40 sat 0.18 (heather); 118,116,88 hue 57 sat 0.25 | 40-160 m: 155,145,99 hue 49 sat 0.36; 160-600 m: 149,138,106 hue 45 sat 0.29; R/G 1.07-1.08 | not changed |

Second film: the 2022 car film at the same stations is at dusk under cloud (whole frame sat 0.05), so it was looked at,
not measured; it shows olive-brown verges and gorse inside the Gooseneck, not green.

**Gooseneck: the cause (SEEN) and the change.** The ground inside the bend and on up towards Guthrie's lies at 160-200 m,
under `horizon.moor_above_m` (230), and the map calls it grass, so `build_track.ground_mats` drew it as `field`: the
lowland pasture's green, a park. Sentinel-2 (16 May 2025) measures it as moor: 107-112, 106-119, 85-90 (G/R 0.95-1.10),
against the moor's reference 105,109,82 (`moor_measured`), while the pasture across the road is 73,99,66 (G/R 1.35).
`config/materials.yaml` `rough_grazing` (on; `pipeline/moortint.rough_ground`, called at the end of `ground_mats`):
field and grass_terrain faces whose nearest course station is 40,800-43,100 m, 4.9 m or more past the road edge, with a
Sentinel-2 G/R at or below 1.15, are drawn as `moor_grass` (the moor's look, which `moor_measured` then patterns from
the same Sentinel-2 map; the same grass surface in `config/surfaces.yaml`, so nothing drives differently). The pasture
right of the road stays `field`. Rests on data (a land-cover class from a measured colour): safe. The hue the game shows
is ESTIMATED until driven. ESTIMATED: the window (kept short, as ploughed land lower down would pass the colour test)
and max_gr. `false` = as 0.40.3. Seam: the far land past 1.5 km already carries Sentinel-2's colour, and the moor above
230 m was already `moor_grass`, so the change removes a green step rather than adding one; inside the window the edge
between kept pasture and moor follows the 20 m Sentinel-2 pixels.

Cost (section 40.3-41.9 km, switch off against on): 71 -> 81 objects in `track.obj` (5 drawn `*_moor_grass` pieces,
5 collision pieces split by material), 42,807 -> 42,855 faces (+48, the splits); no new texture (moor_grass shares
scrub's maps), no plants (the moor plants are placed by the scenery's own map classes, not by this material).

**Windy Corner: left.** The hill is within about 5-10 degrees of the film's hue (render 53 against 43-49) and at its
saturation; the render is about 0.1 lighter throughout, as every offline render is. A warmer moor_grass would push Kate's
further from the film, so nothing was changed.

**Kate's Cottage: left.** The hue is in the film's range (45-49 against 40-57); the excess is saturation, 0.29-0.36
against 0.18-0.25, most within 160 m where the mosaic's warm drifts and half the `film_tone` warming sit. The
renderer's grade raises saturation 1.5 times, and earlier game stills drew the same mosaic olive-brown (above), so the
offline render cannot say how orange the game draws it: judge it in the game before changing `moor_measured.film_tone`
or `scrub.moor_patches`.

**The far coast at Creg-ny-Baa: what is white.** The pale strip on the horizon (render 219-248, 233-250, 248-253) is
`FarCoasts_01` (`horizon.far_marks.coasts`, 0.37.0): the land across the sea, Copernicus heights (SEEN), drawn in the
atlas cell `pastel_blue` (colour ESTIMATED). Not a defect in our data (no no-data value is drawn): it is the chosen
colour, paler than the film's sky at the horizon (166,197,229 at the Creg). The sea beside it is 135-139, 192-199,
250-253 in the render. Left as it is: sea and coast change only on Chris's word. If he finds it white in the game,
`coasts.enabled: false` takes it away, or a darker look in `pipeline/farmarks.py` (`look`).

Check in the game: inside the Gooseneck and up to Guthrie's, straw-olive grazing under the gorse, not lawn green; the
pasture to the right still green; no colour step where the moor_grass meets the kept fields or the far land.

## T-064 (19 Dec 2026): the sea where the films show land

Review-v0.40.4 finding 7 and Chris on 0.39.1 ("buildings look like they're floating on water in distant view from
Kate's Cottage"): from Kate's (53,720-53,780) a sea band across the horizon where the 2023 onboard shows hazy hills,
from 54,900 and the Creg a band far wider than the film's line, and at Governor's (59,825) a band beyond the roundabout.
Sea colour, far coast and sky not touched (Chris: "Sea colour and horizon looks brilliant on drive into Kirk Michael").
Frames, renders, sheets and scripts: `work/far_land/` (private).

**How it was measured.** (1) Line of sight, every 250 m from 39,000 to 60,750 (`work/far_land/scripts/los.py`):
rays over the forward 142 degrees (the test PC's three screens), eye 0.9 m. *Truth* = the 30 m Copernicus DSM, raw,
with the earth's curve and refraction k 0.13, the near 1.5 km from the build's own ground. *Model* = what the game
draws at that camera (`render_offline.game_choice`: near ground pieces within 3,000 m of their centre or their own
LODOut), the island mesh from `scenery_horizon.obj`, the sea sheet to the 40 km clip, a flat world. Both are bare
ground: neither counts trees, houses, walls or boards. The measure is the solid angle of sea under the skyline
(degrees squared), and where the model shows more sea than the truth, what blocks the truth's sight line and how much
lower the model is there. (2) Offline renders with a depth grid at every 250 m (0.40.9 backup, 960 x 540) and before /
after pairs at eight places (1280 x 720, `--horizon`). (3) Film frames at the same stations: 2023 onboard (fisheye),
the April 2025 360 lap cut as the three screens (yaw 39 +- 48, 46.8 x 27.6 degrees each; yaw offset by a landmark
where known), the 2025 Mountain film.

**What it found (MEASURED unless marked).**

- **The sea is really there at every named place.** By the height model the sea is in sight from Kate's (24 deg2
  at 53,750, a band 0.4-0.8 degrees over the right half), from 54,500 to 55,750 (110-158 deg2, 1-2 degrees ahead and
  right over Douglas Bay) and down to Signpost (59,250: 71 deg2). SEEN: the 2023 onboard at 1,133.4 s and the 360 lap
  at 3,414 s show a broad dark sea band from the Creg; at Governor's the 2023 frame (1,238.8 s) shows a thin sea strip
  between the trees beyond the roundabout. At Kate's the films' "hazy hills" band at the horizon is where the height
  model puts the sea 20-30 km out: on a hazy day it reads as haze (ESTIMATED; the 360 frame is not clear enough to say).
- **The model's far land matches the height model.** Skyline right of the Creg (54,900, 40-100 degrees right): model
  within 0.0-0.1 degrees of the DSM at every bearing. Before this change the model showed 1,887 deg2 of sea against
  the DSM's 1,565 over 41,000-60,000 (+21 %), at most +17 deg2 in one view (54,750).
- **Where the excess came from** (sight lines where the model shows more sea than the DSM):
  1. *The flat sea* (about 40 % of the excess, most of it below 300 m eye height): the sheet's far edge at 40 km
     stood 0.1-0.16 degrees above the true horizon (from the Creg at 240 m: -0.34 against -0.46; from Governor's at
     85 m: -0.12 against -0.28). Where the far-coast strip (`FarCoasts`, 27-33 km) lies across the view, its foot is
     the sea's top edge and is already near the true horizon (the Creg looking south-east).
  2. *Land 5-15 m low at 3-5 km* (about 60 %): the island mesh where the near ground has been dropped (3 km rule),
     the T-059 fill (a median 27 m, 95 % 89 m under the land) and the 6 m sink. Part of the gap is the DSM's own
     trees and roofs, which the bare model draws as separate objects.
- **Ranked: model sea minus DSM sea, before -> after (deg2 of the forward view)**: 54,750 16.9 -> 8.0; 54,500 16.0 ->
  8.2; 55,000 15.2 -> 7.2; 55,250 14.8 -> 7.3; 57,000 14.3 -> 7.3; 55,500 14.2 -> 8.9; 55,750 13.9 -> 8.7; 59,250
  13.1 -> 5.6; 58,750 12.3 -> 6.2; 56,500 12.2 -> 7.7; 56,000 11.9 -> 7.0; 56,250 11.8 -> 6.9; 56,750 10.7 -> 6.6;
  46,000 8.1 -> 6.4; 59,500 7.8 -> 3.3; 57,250 7.7 -> 3.7; 42,500 7.5 -> 5.6 (Ramsey Bay, real: the right-hand
  plantation ridge stands 13-17 m higher in the DSM at the 3 km hand-over, trees); Kate's 53,750 6.0 -> 4.5 (all
  flat-sea edge). Lap total 41-60 km: 322 -> 193 deg2 (the fill alone: 322 -> 315; the sea curve does most).
- **Governor's (59,825): not far land.** The bare height model has no land over the sight line 0-32 degrees left of
  ahead: Douglas Bay is open beyond the roundabout (ground-only render, `pairs/ground_59825.png`). The film's thin
  strip is the sea framed by near trees on the far side of the roundabout; the render has a 1.5-degree band where
  those crowns stand lower or are missing. **Edge lane** (trees at 40-250 m beyond the roundabout), not changed here.
- **Houses on the sea:** in the eight renders none, except 54,500: about 10 grid pixels (depth grid 3) of far houses
  3.2 km off near Cronk-ny-Mona / Signpost (270-490 m from the road at 58,400-58,800) with the sea 6.4 km off under
  them, before and after. Their ground is a Terrain piece the game drops at 3 km, outside `far_view.ground_reach`'s
  window (50,000-56,200). Closed by the follow-up below (the coordinator gave this lane the `far_view` block).

**Changed (each on; `false` = as 0.40.11; both off: `scenery_horizon.obj`, `.mtl`, `horizon_info.yaml`,
`horizon_fill_nodes.npz` and every far-land PNG byte-identical to the unchanged code's output, checked 19 Dec).**

| Switch (`config/course.yaml` `horizon`) | What it does | Cost |
| --- | --- | --- |
| `fill_fit` (`pad_m` 45, `keep_within_m` 150) | Each T-059 fill cell lowered only as far as it must be to lie under every near-ground vertex in it and 45 m round it by `ground_fill.margin_m` (6 m), on either diagonal of the quad; sea floor and beaches as before. Fill nodes within 150 m of the centre line keep the old height (eased over the next 150 m). Fill drop under the island's height: median 26.6 -> 8.3 m, 95 % 88.8 -> 39.2 m; 5,173 of 6,572 nodes higher (median +20.8 m), 336 lower (65 by more than 5 m), 1,063 unchanged (811 within 150 m: max change 0.0 m). Checked: no near-ground vertex in any of the 6,118 fill cells is less than 6 m above the fill (max violation 0.000 m; 350 cells held at the sea floor excepted, as before) | none: same cells, same 12,236 triangles |
| `sea_curve` (`cell_m` 5,000, `from_coast_m` 3,000, k 0.13) | The sea sheet in 5 km cells, each node lowered by the earth's curve over its distance offshore beyond 3 km (93.5 m at 40 km offshore; 0 within 3 km of the shore, so the coast and the island cells that dip under the sheet are as before). Same map, same UVs, same colour | Sea 288 -> 648 triangles, 1 object as before |

**Not changed:** the near ground, road, verges and their OBJs (`track_s*`, `scenery_s*`: the horizon step only reads
them); `RaceSurface` and the collision ground's 150 m band; sea colour, far coast, sky, far-land maps (MD5 identical).
**Budget:** +360 triangles in every view (the sea sheet), no object, no texture. 880 horizon objects, 506,114 ->
506,474 triangles in `scenery_horizon.obj`. The lap's worst view (draw_budget 1.0 M / 710 at 2,000 m) +360.

**Renders, before -> after** (sea pixels on the depth grid; `work/far_land/pairs/`): Kate's 53,780 2,274 -> 2,019;
54,500 11,293 -> 10,568; 54,750 12,267 -> 11,338; 54,900 11,084 -> 10,786; Creg 55,390 5,179 -> 5,051; 57,000 1,637 ->
1,482; Governor's 59,825 1,456 -> 1,269; 42,500 1,180 -> 1,180. Poke-through (the depth grids, before against after, 12 views: these eight and Glen Helen 15,522, Kirk Michael 23,900, Ramsey 38,750, the Verandah 48,347): no pixel changes kind nearer than 3 km, and the island mesh nowhere replaces anything but sea or sky. The whole-range render sweep (0.40.9, every 250 m, 960 x 540) is in `work/far_land/sweep_before/`. Sheets (2023 | 360 as the three screens | before |
after): `work/far_land/sheets/sheet_<station>.jpg`. Offline renders have no haze: the game's haze will soften the far
sea and the far land alike, which is most of what the films show differently (dark, hazy sea, no hard line).

**Reading.** The sea band in our view is the right height to within about 10 % now; what still separates it from
the films is tone, not geometry: the films' sea 20-40 km out is dark and hazed into the sky, ours is a clean bright
blue with a sharp edge (offline; the game's haze is not in the render). That is Chris's call (sea colour stays as he
likes it at Kirk Michael), and the haze-by-distance item below.

**Check in the game:** from Kate's, 54,500-55,750 and the descent to Signpost, the sea's top edge a hair lower and the
land over Onchan and Douglas higher than in 0.40.11; no ground showing through the near ground anywhere (the fill is
higher now: look at valleys 0.5-3 km away on the Mountain descent, Glen Helen, Sulby, Kirk Michael); the far-coast
strip still sits on the sea, with no sky under it.

**Left:** haze by distance on the far ridges (each paler and bluer than the one in front; see the follow-up below); the
Governor's trees (edge lane). `ground_reach` beyond the window: done in the follow-up.

## T-064 follow-up (19 Dec 2026): no far house stands on the sea

Chris, 0.39.1: "Buildings look like they're floating on water in distant view from Kate's cottage". T-078 drew the
ground from 50,000 to 56,200 further; this closes the rest of the lap's far views.

**Audit (MEASURED, private script `work/far_land/scripts/floaters.py`).** Every 250 m from 39,000 to 60,750:
- The objects the game draws at each camera (`render_offline.game_choice`: near ground dropped 3 km from each piece's
  centre), the far houses binned 30 m with their lowest vertex.
- A wall bin floats when its foot is more than 3 m over what is drawn under it (drawn near ground, else the island mesh,
  else the sea) and in sight within +-71 degrees.
- Roof bins and bins holding only a gable's apex do not count: they sit above walls that reach the ground.

**Found on 0.40.9 with T-064's first part, before:** 1,435 floating wall-bin sightings, 162 with the sea behind them.

| Piece that should carry them | Sightings (sea behind) | Far houses | Stations | Gap (median / max) |
| --- | --- | --- | --- | --- |
| Terrain_004 (Douglas) | 625 (0) | FarBuildings_106, 119, 120 | 56,750-58,250 | 8.9 / 18.7 m |
| Terrain_060 (Onchan) | 415 (154) | FarBuildings_134, 152, 166, 178 | 55,750-56,750 | 7.9 / 19.0 m |
| Terrain_002_lawn, Terrain_002, _woodland, _hardstanding | 162 (0) | FarBuildings_132 | 58,500 | 9-12 / 22.6 m |
| Terrain_061, _woodland, _carpark | 103 (0) | FarBuildings_152 | 56,000-57,000 | 10-16 / 15.5 m |
| none: the island mesh only | 37 (8) | FarBuildings_104, 121, 124, 131, 148, 178 | 52,500-60,750 | 3.6 / 8.8 m |
| Terrain_005, _lawn, _field, _woodland | 50 (0) | FarBuildings_105, 106, 120 | 56,750-60,750 | 7-25 / 31.0 m |
| Terrain_004_woodland, _field, _lawn | 37 (0) | FarBuildings_119 | 58,000-58,250 | 17-19 / 21.1 m |
| Terrain_001 | 5 (0) | FarBuildings_134 | 56,250-56,750 | 17.9 / 18.3 m |
| Terrain_059_lawn | 1 (0) | FarBuildings_167 | 54,500 | 12.6 m |

The worst views: 56,250 (Cronk-ny-Mona: 246 sightings, 77 with sea, Onchan's Terrain_060) and 58,250 (Signpost to
Bedstead: 269, all over Douglas, Terrain_004/005). At 54,500 (Kate's) one was left after T-078, on Terrain_059_lawn.

**Two fixes, each on, each with its own switch.**

| Switch | What it does | Cost |
| --- | --- | --- |
| `config/track.yaml` `far_view.ground_reach.pieces` (`avoid_m` [[2000, 2500]], `lod_m` for 18 named pieces, 3,200-4,450 m) | The named Terrain pieces get a LODOut of `lod_m` from their centre: the furthest camera that saw a floating house on the piece, + 150 m. Never lowers what the window gives. Each LODOut is cut so that no station from 2,000 to 2,500 m draws anything it does not draw now. Missing names are reported by `rf2_files.py`. | ESTIMATED, `objects.csv`, front half-plane, as T-078: worst +43,851 triangles / +11 objects at 58,300 (the 55-60 km bin's worst view is 0.84 M / 491, so at most 0.89 M / 502 there, under 1.5 M / 1,200); +10,284 / +2 at 0-200 m (the start: at most 1.04 M / 732, the 0-5 km bin's worst view being 1.03 M / 730 at 2,000 m); nothing from 200 m to 55,500, nothing at 2.0-2.5 km. No texture. NEEDS THE GMT EXPORT |
| `config/course.yaml` `horizon.building_foot` (`below_m` 0.3, `max_m` 16) | A far house's walls reach down to the lowest node of the drawn island cells under it, `below_m` under it, by at most `max_m`. Where near ground is drawn, the extra wall lies under it. | None: same faces and triangles (506,474 in `scenery_horizon.obj`, 880 objects), only wall heights change; 17,788 of 17,937 houses lowered, median 14.3 m, max 16.0 m (the cap) |

**After (the same audit, both on):** no floating wall left. 44 wall-bin sightings remain flagged, all bins that hold
only a gable's apex: the vertex 5-15 m over the island, with the walls under it reaching the ground. One roof-only
sighting on Terrain_059_lawn remains, with its walls on the island.

**Proof.**
- `building_foot` off: `scenery_horizon.obj`, `.mtl`, `horizon_info.yaml`, `horizon_fill_nodes.npz` and every
  far-land PNG are byte-identical to the T-064 first part's output (19 Dec).
- `pieces` off: `ground_reach` returns the same 98 pieces and LODOuts as 0.40.11 on the 0.40.9 objects, so the `.scn`
  is the same. On: the same 98, plus 18 named pieces.
- The road, RaceSurface, verges and near ground are not touched: `rf2_files` changes only the 18 Terrain instances'
  LODOut, and the horizon step only reads the near OBJs. The collision ground and its 150 m band are untouched.
- Tests: `tests/test_far_houses_ground.py`.

**Renders, before and after** (the 0.40.9 objects with T-064's first part, against the same plus the 18 new LODOuts in
a hard-linked copy's `.scn`, and the horizon with `building_foot`). They are in `work/far_land/houses/`:
`before_<station>.png`, `after_<station>.png`.

Two measures, taken on the depth grid (3 px):
- **On sea:** house pixels standing on the sea (`depthstats`).
- **Feet over far ground:** house pixels whose next pixel down is ground more than 300 m further away.

| Station | On sea, before -> after | Feet over far ground, before -> after | What shows |
| --- | --- | --- | --- |
| 54,500 Kate's | 10 -> 0 | 7 (6 over sea) -> 2 (1 over sea) | Onchan's skyline houses: the one left stands on the crest with the bay behind it |
| 58,250 Signpost to Bedstead | 0 -> 0 | 16 (over the island) -> 0 | Douglas's houses on the near ground's fields, not hanging over the pale far land (`zoom_58250.png`) |
| 55,750 and 56,250 Cronk-ny-Mona | 0 -> 0 | 0 -> 0 | The audit's sightings there are hidden behind the near trees and hedges, which the audit does not count. Nothing changes |

The sea is unchanged in every view (54,500: 10,568 -> 10,563 px).

**Seen in `zoom_58250.png`:** the near ground drawn at 3-4.4 km carries no haze, and the island behind it does. Its
edge shows as a darker band against the pale far land. T-078's pieces at Kate's do the same. Judge it in the game,
where the sky's haze covers both.

**Check in the game (needs the GMT export: the LODOuts go into the GMTs):**
- From Cronk-ny-Mona (56,000-56,750), Onchan's houses stand on green ground, with no sea under them.
- From Signpost to the Nook (57,000-58,500), Douglas's houses stand on the town's ground, not over a lower floor.
- From Kate's (54,500), as T-078 left it.
- At 2.0-2.5 km the frame rate is as in 0.40.11: nothing new is drawn there.

**Haze by distance on the far ridges: not done. It needs the game's fog.** Each ridge paler than the one in front
is a function of the distance from the camera, which changes along the lap. A baked map or vertex colour carries one
distance per point of ground. The far lane already bakes the best fixed one: `farland` haze, plus `mountain_haze`
reckoned from the Mountain road. A second baked layer would make the same ridge too pale from Kate's or too clear from
Windy Corner.

What it would take:
- The track's fog in the GDB (fog start, density and colour, `pipeline/rf2_files.py` / lighting lane): the game hazes
  every far object by its distance from the camera.
- The far land's baked haze (`horizon.far_land` haze, `mountain_haze`) lowered by the same amount, so nothing is hazed
  twice.
- A drive to set it against the 2023 film at Windy Corner, Kate's and the Creg. The offline renderer has no fog.

## Not done

- The near terrain (road to 1.5 km, `build_track.py`): done 14 Dec, each field parcel tints its vertex colours
  (`pipeline/fieldtint.py`, `config/materials.yaml` `field_parcels`; docs/scenery.md "Moor plants, moor water, far slabs
  and fields"). The parcel edges are as sharp as the terrain's vertices.
- Single far trees (`TreesFar`, `Trees`) carry no distance tint.
- The Laxey wheel, Douglas's sea front: not modelled as landmarks from afar (masts and the mountain railway: T-052).
- Six of the twelve places are not rendered; no second film was measured.

## T-064 (20 Dec 2026): the open moor's hillsides at 100 m to 3 km (moor_far)

Scope 40.5-56.5 km, the open moor (`scrub`, `moor_grass`, `moor_verge`) seen from the road. Road surface, paint and line,
the sea, the far coast, the far land and `moor_value` untouched. Offline renders (`render_offline.py --triple --res
1280x720 --height 0.9`, no game haze, the renderer's grade) of the 0.40.17 lap geometry with textures built in the worktree;
the near-reach change on two section builds of 51.7-55.7 km (`--draw reach`). Sheets, film frames and scripts:
`work/moor_far/` (private). Films for observation only: 2023 onboard (863-1144 s), 2022 car film (fog at most stations).

**1. The speckle: cause verified, then cured (`texture_budget.items.moor_far_luma`, on).** The open moor's IBL overlay
(`smc_<m>_Ova`, the 256 m moor mosaic at 512 px) is the mosaic divided by its mean per channel, so its colour layers
became per-channel multipliers: chroma std 0.022 (R) and 0.035 (B) against 0.005 (G), i.e. blue +-7 % against red +-4 %,
on an orange-against-blue axis (the mosaic's heather and sward against straw, and its 7-40 m drift's hue term
`[1.0, 0.2, -1.2]`). Proof at 44,800 R (hillside box 100-500 m): with the overlay grey (no macro) the fine orange-and-blue
speckle goes and the hill turns smooth; with brightness only (`overlay_chroma` 0) it goes and the tussock and drift
texture stays; at 0.35 it is fainter but still there. Fine chroma (std of chroma minus its 9 px blur, sRGB): 4.42
(0.40.17), 3.99 (0.35), 3.88 (0), 3.82 (grey: the rest is the grain and the renderer); brightness grain 4.39 -> 4.42;
mean colour unchanged (164,158,117 -> 163,158,117). So the hue is left to the measured colours (`moor_film`, the
vertex colour of `moor_measured`). Code: `materials_json._overlay_chroma`, key `pbr.scenery.materials.<m>.overlay_chroma`
(absent = the old formula). Cost: +0 MB (same three files and sizes), no geometry, no draw call, no alpha.
`on: false` = the 0.40.17 overlays: a texture build with the item off wrote smc_scrub/moor_grass/moor_verge_Ova
byte-identical to 0.40.17's.

**2. Kate's: the measured heather started too far out (`moor_measured.near_reach`, on).** Depth grid at 54,200 (0.40.17):
the moor right of the road is `moor_grass`, 86 % of it at 30-160 m, where the measured pattern was eased in from 40 to
160 m (weight 0-0.5 over most of that band), so it drew the straw mosaic and the made-up drifts. SEEN: the 2023 onboard at
54,200 m (1,116.7 s) shows dark heather from about 20-30 m off the road on that side, behind a green verge; Sentinel-2
(16 May 2025) shows the same heather block reaching the road. `near_reach` eases the measured pattern (and the made-up
drifts' hand-over) in at 20-70 m; the film tone keeps 40-160 m; `moor_verge` (the green 5 m strip) is not a listed
material. Section 51.7-55.7 km, off against on: `track.obj` differs in 8,931 vertex-colour lines only (no position,
face or object; `scenery.obj` and `lod1.obj` identical). Moor right of the road at 54,200, 30-160 m: 149,149,108 hue 60
sat 0.27 -> 145,143,109 hue 57 sat 0.25; 160-600 m: hue 46 -> 44 (film: heather 107,101,88 hue 40 sat 0.18, grass
118,116,88 hue 57 sat 0.25; renders sit about 0.1 lighter than the film throughout). Windy Corner (52,212) right
160-600 m: hue 52 -> 51. Darker and browner where the films show heather: a step toward the film, not all the way.
ESTIMATED: 20 and 70 m. `enabled: false` = 40-160 m (tests/test_moor_far.py: vertex colours identical to before).

**3. A far-moor macro from a CC0 photograph: not done.** Past about 300 m the overlay is mipped to texels of 8-64 m, so
what shows is the vertex colour; a photo could only add the 2-40 m layer, which needs a top-down picture of moorland
at about 0.5 m a pixel over 256 m. T-114 found none under CC0, and a search on 20 Dec found none either (Geograph moor
photos are CC-BY-SA; Unsplash after 2017 is not CC0). A ground-level heather photo quilted to 256 m would be the wrong
scale. The 20-300 m pattern (heather sheets, bracken beds, intakes) is the measured vertex colour's job (2 above).

Readings (sheets `work/moor_far/sheets/sheet_<station>.jpg`: 0.40.17 | moor_far_luma | section near_reach off | on |
films; the section panes draw only what is in reach, and their cut banks in 0.40.17's maps, so compare them with each
other only). 44,800 R and 52,212 hill: **better**, the orange-and-blue speckle on the slopes gone, same colour, texture kept.
41,000, 46,200, 49,300: the same at a glance (the speckle was faint there). 54,200 R: **better**, the moor beyond the
verge browner and darker, nearer the film's heather; still lighter and more straw than the film. 53,700: slightly
browner. 55,400 (the Creg): the moor is not in view; nothing to judge. Still unlike the films everywhere: the
hillsides are smooth sheets with soft drifts; the films' sharp-edged heather blocks, bracken beds and the bright green
intakes below the mountain wall (54,200 R, 2 km) are softer here (20 m data on a 30 m terrain grid beyond 250 m).

Budget: textures +0 MB; triangles +0; objects +0; alpha unchanged. Tests `tests/test_moor_far.py`.

Judge in the game (the offline renderer has no haze or the game's tone mapping): the hillsides at 44,800 R and Windy
Corner free of speckle and not flatter than before; Kate's right-hand moor (54,200) dark heather-brown beyond a green
verge, not orange; no hard line where the heather now meets the verge 20-30 m out.

## T-121 (20 Dec 2026): no far-wood cards across the K tree's field (parkland_far_woods_t121)

**What was wrong.** From the K tree (35,752 L) tall spiky green cards stood across the field on the left, taller than
the parkland trees. They were the far woods (`FarWoods_074`, `pipeline/horizon.py`), 125-290 m off. The canopy data
has a real tree belt 150-250 m back. The shell's road-facing flank within `near_flanks.cutout_within_m` (300 m) is one
leaning card of the crown strip, stretched from the ground to about 25 m: a curtain of flame shapes. The 0.27 rule
`film_woods_only` did not clear it, because the 2023 survey's `trees_back` row there ("parkland oaks and sycamores in
pasture") counts as woods. Found by rendering the lap 0.40.19 backup with `--hide FarWoods`, `--hide FarHedges`.

**What the films show** (observation only). SEEN 2023 onboard 724.9-729.7 s and 2022 car film 2,021.5-2,038 s: mown
or grazed grass under big single parkland trees, cattle in April 2022, the avenue and the K tree at the fence; at the
back of the field a low line of round crowns. No scrub, no wood edge near the road. ESTIMATED: the back line is the
canopy data's belt at 150-250 m.

**The change** (`scenery.parkland_far_woods_t121`, on; `false` = the far woods of 0.40.20). Where a film survey row
names parkland or pasture on a side (`data/roadside_survey.csv` notes, `note: "parkland|pasture"`) and no row there
names woods within 60 m, no FarWoods cell nearer the centre line than 300 m. The cells it drops still keep FarHedges
off them, so no copse block takes their place. The far hedges and tree lines (FarHedges) stay: they now draw the low
line at the back of the field. A `trees_back` row does not count as woods here (in parkland it is the parkland's own
trees). Code: `parkland_open_mask` in `pipeline/horizon.py`. Tests: `tests/test_t121_parkland_far_woods.py`.

**Where it changes** (lap horizon rerun on the 0.40.19 backup's inputs): 125 FarWoods cells out of 9,226, -728
triangles, objects unchanged (880), FarHedges unchanged, far land textures unchanged. Six places: 9,787-9,889 L,
21,177-21,220 R, 31,030-31,132 R, 34,698-35,019 R, 35,179-35,210 R, 35,656-36,136 L (the K tree's field, most of it).
Films at the five others: 9,840 L open pasture under hills (2023 203.6 s); 21,200 R an open field (2023 442.1 s);
31,080 R lawn and parkland with houses (2023 628.7 s, car 2022 1,777.8 s); 34,850 R parkland lawn behind the wall
(2023 706.1 s); 35,195 R bank and garden trees, the pasture row ends at 35,190 (2023 715.3 s). From the road at those
five the renders before and after look the same: nearer trees and hedges hide the cells.

**Proof.** Section build 35.5-36.2 km with the switch off: 132 files byte-identical to the base code's (all but
`build_info.yaml` and `preview.png`). The lap horizon rerun with it off is byte-identical to the 0.40.19 backup's
`scenery_horizon.obj`. Switch on, the section's 180-degree view at 35,500: triangles 276,371 to 275,947, objects 212 to
212. Leaf overdraw (`tools/alpha_cost.py`, 35,752 and 35,880): 2.634 and 2.369 screens, unchanged (the tool does not
count the far_treeline cards; fewer of them can only lower the fill). Sheets: `work/ktree_field/sheets/`.

**Check in the game** at 35,700-35,950, looking left: open grass under the parkland trees, a low tree line at the back
of the field, no tall green flames. Also a glance left at 9,840 and right at 34,850.

## T-138 (20 Dec 2026): June field colours and the far mapped walls (far lane; section builds and offline renders, no lap build, no game run)

### Field colours

**Audit** (MEASURED, `work/far_colours/`, private). The far land's field parcels take Sentinel-2's colour of 16 May 2025
(`data/far_land_colour.png`, mean per Overture field parcel, times the far-land gain). Of 14,574 parcels (275 km²), 12.7 % of
the area has a hue under 55 (brown to orange-yellow): 11.7 km² under 40 (median RGB 133, 113, 84: bare soil, freshly cut or
ploughed) and 23.4 km² at 40-55 (straw, a crop in flower). Saturation is not the problem (p5-p95 0.33-0.45 everywhere).
Viewshed (100 m DEM, eye ground + 3.2 m, no trees or buildings in the way, so an upper bound): from viewpoints every 500 m
round the lap, 180 of the 410 km² of far land (beyond 1.5 km of the course) is seen. Out-of-season colour (hue < 55,
saturation > 0.25) covers 9.9 % of that seen far land, 19.2 % of the seen field parcels, 13.9 % weighted by how many
viewpoints see each cell. From the Mountain (40,800-56,200 m, every 250 m): 146 km² seen, 10.8 % out of season (20.1 % of
the fields, 12.6 % weighted). SEEN in the June 2023 onboard (52,839 R, 1092.0 s; 53,469 R, 1102.1 s): green fields of
several shades and a few pale ones (cut grass), no orange or brown field.

**The change** (`horizon.far_land.june_fields_t138`, on; `enabled: false` = the May colours, byte-identical far-land maps;
code `farland.june_fields`). Only mapped field parcels; the moor, plantations, heath, towns, beaches, cliffs and the sea
(`Land.sea`, `sea_blue`) are not touched. A parcel colour whose hue is under `hue_knee` (76) has its hue mapped into
`hue_floor`-`hue_knee` (62-76, a yellow-green), keeping the order of hues, so the fields still differ from one another;
its saturation capped at `straw_sat` (0.22) at the floor, easing to `free_sat` (0.38) at the knee; and, for the warmest
(more than 15 degrees under the knee), its lightness above `value_ref` (0.40) cut by 60 %, so a bare field reads as a pale
cut field and not as a bright lime patch. Greens (hue 76 and up) are unchanged; the map is continuous at the knee.
First try (floor 50, knee 66) drew a lime-yellow field at 52,839; the second (62/76, no lightness step) a field much
brighter than its neighbours. ESTIMATED: the six numbers, tuned on the offline renders against the 2023 film.

**Result.** 50 of the 55 far-land tiles change; 10.4 % of all far-land texels. Out-of-season share after: 0 % by
construction (no field hue stays under 62). Texture memory +0 MB (same maps, same sizes). Not changed and not measured: the near terrain's field
tint within 1.5 km (`pipeline/fieldtint.py`), which also takes the May colours. In the renders, pixels changed:
52,839 0.33 %, 53,469 0.47 %, 46,170 0.13 %, 54,640 0.08 %, 55,380 0.01 %, 44,300 and 50,620 none (no such field in view).

### Far mapped walls that draw black

**Cause** (MEASURED, offline renders of lap 0.40.22). Mapped walls are loaded when any part of them is within
`scenery.reach_m` + 50 m of the line and drawn whole, so the Mountain's hill walls run out to 1.5 km: 27.0 km of mapped
wall stands over 150 m from the centre line on the Mountain (11.4 km at 150-400 m, 12.9 at 400-800, 2.7 at 800-1,500,
0.5 beyond), 9.0 km in the lowlands. From the road the rider sees the face turned from the sun (`Walls_181_wall_moor`
at 600 m from 44,301: face ENE, sun SSW), in the Mountain's dark slate (`wall_moor` [90, 86, 80], linear 0.10) and darkened
again at the foot (`contact_ao`, 0.65-0.82). At 2-3 px only that face shows: sRGB 34, 40, 20. Not the cause: normal maps,
shadows, sun side, faceting, texture filtering (a 400 mm lens shows the same black). `Walls_181` is also one object of
13,486 triangles and 1,060 m radius, roadside and hill walls together, so it stays at LOD0. SEEN, 2023 onboard 937.9 s
(44,810 R): the far hill walls are a faint line a little paler than the moor.

**The change** (`scenery.far_walls_t138`, on; `enabled: false` = the walls of lap 0.40.22; code `pipeline/far_walls.py`,
one hook in `scenery.Scenery.build` after the contact darkening). Every `wall_moor` and `stone_wall` face more than
`from_m` (150 m) from the centre line (never under 60 m: no roadside wall changes) goes to its own object, one per wall
object and 2 km cell of ground (a cell over 16,000 triangles cut in four), in its own material, without the foot
darkening, its shading normal bent toward the sky by up to 75 % (eased in from 150 to 400 m): lit about as the ground
it stands on. Faces beyond 2,300 m (a 1.2 m wall under a pixel) are not drawn (none in the three sections tried). A far
cell whose LOD1 is no lighter than its LOD0 keeps one level. Tried and not kept: `to: stone_wall` (near-white line);
`cell_m` 400 and 1,000 (+40 and +19 objects in one section; 2 km keeps far cells drawn as far as before).

**Counts** (section builds from lap 0.40.22's code and data, off then on; all `rf2_files` checks pass):

| Section | Objects | Triangles (all levels) | Largest far object |
| --- | --- | --- | --- |
| 40.6-43.4 km (Guthrie's) | 536 -> 563 | 626,672 -> 601,024 (LOD1 -25,648; LOD0 equal) | 8,688 |
| 43.4-46.6 km (Mountain Mile) | 620 -> 634 | 612,529 -> 612,529 | 13,392 |
| 53.6-56.0 km (Creg) | 629 -> 647 | 579,620 -> 579,620 | 7,542 |

ESTIMATED for the lap: +60 to +100 objects, most of them far wall cells drawn only within 1 km plus their radius,
so a 180-degree view gains perhaps 10-20; LOD0 triangles equal; OBJ size within 2 MB per section.

**Renders** (sheets: `work/far_colours/sheets/walls_*.jpg`, private). 44,301 R: the black curve over the hill is a
faint grey line. 44,810 R: the far curve gone. 41,500 L (Guthrie's): the upper skyline wall paler; two dark lines lower
on the slope stay (not traced; ESTIMATED nearer than 150 m). 55,000 L: the upper skyline wall softened, a dark segment
nearer the road stays. Still dark: the left skyline wall at 44,810, which is `Walls_007`'s part within 150 m of the line
(the edge lane's).

### Traces for the far lane's other two items

- **44,301, the valley right.** The DEM drops from 366 m at the road to 162-180 m at 600-800 m out, hills of 267-318 m
  beyond. At eye 1.2 m the depth grid jumps from the verge 6-10 m away straight to ground 740-860 m off: the valley floor
  is behind the verge's crest. At eye 2.0 m the valley shows. The far land is there; the occluder is the near verge
  cross-section, with the 30 m DEM's smoothing and a car's eye lower than the film's. Road and edge lanes.
- **53,469 L, the wall.** In 0.40.22 `Walls_213_wall_moor` stands 11.4-13.7 m from the centre line, top 2.9-3.2 m above
  the road, and `Walls_215` 12.3-14.8 m, top 3.6-4.1 m; the moor bank at 4-5 m. The survey rows say a dry-stone wall on
  top of the bank (2023: "4-8 m behind on top of slope"); in the film frame the wall is nearer and lower. Edge lane.

**Check in the game**: from 52,800-53,500 looking right, no orange or brown field, the patchwork still in several greens;
from 44,300 and 44,800 looking right, no black line on the hill; at 41,500 and 55,000 the skyline walls; and whether far
wall cells pop in or out when driving the Mountain (each is now its own object).
