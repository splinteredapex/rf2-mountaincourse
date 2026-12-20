# Photo textures off the road (T-113 trial, 19 Dec 2026)

Chris, 19 Dec 2026, after comparing another author's track: better "texture usage... more photography... kerbing and
road lines"; card "Trial CC0 photos, off the road"; "photographic textures work is going to be critical".
The other track was observed only; nothing of it was opened or copied.

**The road surface (tarmac) and the road paint (lines and markings) are not touched.** Every change here is a
`texture_budget.items.photo_*` entry in `config/materials.yaml` (one switch each; `on: false` restores the 0.40.14
textures byte for byte). Sources are CC0 scans from Poly Haven, credited in `assets/cc0/CREDITS.md`.

## How it was measured

- **Audit**: the 0.40.14 lap backup rendered offline (`tools/render_offline.py --triple --depth-grid`, eye 0.9 m) at
  10 stations; the depth grid now also records the **material** seen in each cell (cut-outs alpha-tested, shadow hulls
  skipped), so the share of the screen per material is counted, not guessed.
- **Before/after**: a hard-linked copy of the lap backup (`build/lapview` with the switches on, `build/lapview_before`
  with them off, only `textures/` rebuilt with `textures.py lapview --only ...`), rendered at 1920 x 1080 per screen.
  Sheets (private, not committed): `work/photo_textures/sheets/`. The offline renderer is not the game: albedo, alpha and
  simple light; its grade saturates sunlit whites; normal and roughness maps are only partly shown.

## Audit: share of the screen by material (mean of 10 stations, 0.40.14)

| Material | Share | Note |
| --- | --- | --- |
| road tarmacs (all) | ~20 % | out of scope (road surface) |
| hedge | 12.1 % (11.1 % within 15 m) | edge lane; no CC0 hedge or ivy scan exists; blotches are the deliberate `hedge_face_v3` masses |
| veg_crowns | 10.7 % | edge lane (leaf-scan composition) |
| veg_clusters | 5.1 % | edge lane |
| bld_render | 3.7 % | **changed** (photo_render) |
| hedge_edge | 3.5 % | edge lane |
| bank_rock | 3.2 % | tried mossy_rock: rejected |
| field | 3.1 % | grass chroma tried: no measurable effect |
| stone_wall | 2.7 % | **changed** (photo_stone_colour) |
| moor_grass | 2.2 % | unchanged |
| bld_wall | 2.2 % | unchanged |
| pavement | 2.0 % | **changed** (photo_footway) |
| woodland | 1.5 % | **changed** (photo_woodland) |
| tree_bark_smooth / rough | 1.2 / 0.5 % | already CC0 bark |
| veg_moor, veg_hedge, bank, moor_verge, veg_shrubs | 0.8-1.0 % each | unchanged |
| kerb | 0.7 % | **changed** (photo_kerb) |
| bld_slate, wall_white, bld_stone, grass_verge | 0.3-0.6 % each | wall_white **changed** (photo_whitewash) |

At the trial stretch (32,700 m) the hedge alone is 43 % of the screen and hedge_edge 16 %: the hedge face is the biggest
single texture gap on the lap, and it belongs to the edge lane.

## Changes (all on unless marked)

| Switch | What | CC0 source | `on: false` restores |
| --- | --- | --- | --- |
| `photo_kerb` | Kerbstones: new grain `kerbstone` from a concrete scan, colour 150,148,140 -> 110,109,104 (was glaring white beside the road) | Poly Haven `concrete_floor_02` (Rob Tuytel), 2 m, 2048 | the old `concrete` grain and colour |
| `photo_footway` | Footways (`pavement`): new grain `footway` from a worn asphalt scan, 4 m tile | Poly Haven `asphalt_04` (Jenelle van Heerden, Sergej Majboroda), 2048 | the tarmac grain shared with the road |
| `photo_woodland` | Woodland floor: leaf-litter scan in place of the old grain | Poly Haven `forest_leaves_02` (Rob Tuytel), 4 m, 2048 | the old `forest` grain (mud_forest) |
| `photo_render` | Rendered walls: contrast 0.55, scan occlusion kept at 0.4 (`ao_keep`, new key), weaker normal: no black speckle | existing set | the speckled render |
| `photo_whitewash` | Whitewashed walls: paint cover 0.93, softer contrast and occlusion | existing set | the old whitewash |
| `photo_stone_colour` | Stone walls keep 30 % of the scan's own colour (`chroma 0.3`): varied grey-brown stones | existing set | grey-only stones (0.5 tried: rust-orange) |
| `photo_kerb_paint` | Materials `kerb_paint_white` / `kerb_paint_black` (painted concrete) for the black-and-white kerbs | `concrete_floor_02` | nothing: no mesh uses them yet (markings lane) |
| `photo_grass_colour` | **off**: chroma on verge, sod, pasture, lawn | existing sets | (off by evidence: no visible difference) |

Rejected and not committed: Poly Haven `mossy_rock` on the rock banks (lichen reads as camouflage; the films show ferns
and moss), `asphalt_02` for footways (its cracks repeat every 4 m).

New code: `cc0_detail` key `ao_keep` (`pipeline/textures.py`), the material pass of the offline depth grid
(`tools/render_offline_blender.py`, `tools/render_offline.py`).

## Readings (offline renders; sheets in `work/photo_textures/sheets/`)

- 38,140 Parliament Square: render walls lose the black speckle and read as smooth painted render; whitewash softer;
  footway shows worn stains. Clearly better.
- 25,300 and 9,590: stone walls show varied grey-brown stones; kerbs a quieter grey. Better.
- 35,880 parkland: kerb darker (render 232 -> 184 against the road's 151) but still lighter than the film in offline
  sun. Judge in the game.
- 32,700 trial: woodland floor loses its blue-green glitter, natural brown-green. Slightly better.
- 33,000-33,600 trial, 59,480 Nook: hedge-dominated; little change. 15,300 glen and 53,300 Mountain: no change.

## Budgets and proofs

- Texture memory: **+28.7 MB** lap-wide (kerb 1.3 -> 5.3 MB colour and spec, new kerbstone and footway maps, woodland
  maps 2048). Kerb paint adds ~7 MB only when a mesh uses it. Budget was 250 MB.
- Repo: +17.4 MB (three sets of `albedo.jpg`, `normal.jpg`, `rah.jpg`).
- No geometry: section `pt_nook` (59.3-59.95 km) built on and off: all 54 non-texture files identical. No new
  materials on any mesh, no new draw calls, no alpha: alpha cost at 59,700 stays 17.311 screens, 33,300 5.853.
- Switches off: all 111 textures of the lapview byte-identical to the 0.40.14 backup.
- Tests: `tests/test_photo_textures.py` (items on, switch-off identity of the config, road materials and tarmac/paint
  untouched, sets committed and credited, grain mean 1).

## What is left (briefs for other lanes)

- **Edge lane**: the hedge face (12 % of the screen, 43 % on hedged lanes) reads as blotches; the tree crowns are
  painterly. No CC0 hedge scan exists, so the answer is leaf-scan composition, not a library set. Rock banks at the
  Glen want fern and moss, not lichen.
- **Markings lane**: the painted black-and-white kerbs are `line_white` (road paint) and `trim_black` in
  `pipeline/kerbstones.py`; switching that skin to `kerb_paint_white` / `kerb_paint_black` gives painted concrete
  without touching road paint.

## What to judge in the game

Kerb brightness in sun beside the tarmac; the relief of render walls with normal maps on; stone hue under game light;
footway stains and the 4 m repeat; the woodland floor; how the new maps hold at speed (mips, shimmer).

## Round 2 (20 Dec 2026): the hedge face, the leaves, bark and the painted kerbs from photographs

Sources (all checked on the file's own page; credits in `assets/cc0/CREDITS.md`, each set's `source.json`):

- **hedge_photo** (new, 13.3 MB): Wikimedia Commons "20250630 Fagus sylvatica beech hedge Panewniki Katowice 02.jpg",
  author Abraham, **CC0**, 4000 x 3000. Two crops, light evened over 0.6 m, quilted into a seamless 4 m tile (4096 px)
  by `tools/photo_tile.py` (toroidal image quilting with minimum-error cuts; normal and height from the evened
  luminance; normal and rah stored at half size). Real size ESTIMATED (2,300 px a metre, from the leaf size).
- **Bark005** (new, 2.6 MB): ambientCG Bark005, **CC0**. The 2048 x 1024 map stacked into a 2 x 2 m square. Real size ESTIMATED.
- Searched and not usable: Poly Haven and ambientCG have no hedge, ivy-face or crown scans (ambientCG "Foliage" is grass
  blades; LeafSet are single leaves, already used). Other Commons CC0 hedges were in shade or seen at a grazing angle
  (observation only). Nothing from the films, the owner's photos or any game.

Changes (`config/materials.yaml` `texture_budget.items`; each `false` = the textures of round 1, byte-identical):

| Item | What | State |
| --- | --- | --- |
| `photo_hedge_face` | `cc0.details.hedge` = hedge_photo (chroma 0.35, normal 0.6); the mean colour still from the material | **on** |
| `photo_hedge_edge` | the cut-out fringe (hedge_edge) keeps its drawn sprays' light, colour and alpha; the leaves inside come from the same photo (`textures.photo_fill`) | **on** |
| `photo_clusters` | the same fill on the near leaf clusters (veg_clusters) | **on** |
| `photo_crowns` | the same fill on the tree crowns (veg_crowns) | **off**: flattens the drawn sub-clumps into an even leaf blanket at 1:1, no better against the sky at 2,200 or 35,880 |
| `photo_bark` | `bark_smooth` = Bark005, colour [115,112,104] -> [94,92,84] | **on** |
| `photo_kerb_tone` | plain kerbstone [110,109,104] -> [98,97,92] | **on** |
| `course.yaml` `raised_kerbs_t109.kerb_paint_t113` | painted kerb blocks on `kerb_paint_white` / `kerb_paint_black` instead of `line_white` / `trim_black` (`pipeline/kerbstones.py`, material names only) | **on**; false = the skin of 0.40.16 |

`photo_fill` (pipeline/textures.py) = low-pass of the drawn atlas x high-pass of the photo, on green texels only, so limbs and
bark keep their drawing and **alpha is never changed** (trims, outlines and overdraw exactly as drawn).

Readings (offline renders, 1920 x 1080 a screen, 0.9 m eye; sheets and 1:1 swatches in `work/photo_textures/sheets2/`;
rendered with crowns on, which the final config turns off):

- Hedge face: the lime-and-black blotches are gone and the face reads as leaves with depth at 3-15 m (33,300 R, 25,300,
  the Conker Fields' clipped hedge at 35,880 R, the grazing view at 33,150); no repeat visible along the hedge, including
  at a grazing angle. Weakness: on tall hedges (9,590 R, 18,450 R) it is an even "wallpaper" with less mass-scale light
  than the blotchy face had. A light wander inside the 4 m tile would repeat every 4 m, so that form belongs to the
  hedge macro (smc_hedge) and the bush geometry (edge lane), not the tile. The lime at 9,590 R is gone.
- Hedge edge and clusters: real leaves, matching the face; outline unchanged. Clearly better at 1:1.
- Bark: the pale speckled "concrete pillar" trunks (Conker Fields' beech at 35,960 L, the woodland at 25,300) are now a
  smooth mid grey-tan with no lichen blobs. Better; the hue under game light is to be judged.
- Painted kerbs (35,752, 35,880, 38,140): the white a painted grey-white rather than road-paint white, the black a dark
  grey; less glaring. Plain kerb a step darker.

Budgets: texture memory **+0 MB** (27 DDS on the p2f pack, sizes identical on and off); repo +15.9 MB (hedge_photo 13.3,
Bark005 2.6). Alpha cost unchanged by construction (no cut-out geometry or alpha changed; the atlases' alpha checked
byte-identical): lap 0.40.16 at 59,700 = 17.562 screens, 33,300 = 5.931, 13,500 = 14.717. Draw calls: the painted
kerb skin adds the two `kerb_paint_*` materials to Markings chunks with painted kerbs (up to +2 per such chunk).
Switch-off proof: with the round 2 items off, every DDS they touch (c_hedge, n_hedge, s_hedge, smc_hedge_*, hedge_edge,
veg_clusters, veg_crowns, the bark_smooth maps) is byte-identical to lap 0.40.16's; `tests/test_photo_textures.py`
checks that all items off = the config without them.

What is left: the tree crowns' look is limited by the card shapes and mass form (edge lane), not the leaf texture; the
tall hedges' mass-scale light (macro or bushes, edge lane); the verge grass at the road's edge (not started).

What to judge in the game: the hedge face at speed (shimmer, mips, any 4 m repeat), tall hedges' evenness, the fringe
against the sky, painted and plain kerb tone in sun beside the tarmac, the beech trunks' hue.

## The Mountain (T-114, 20 Dec 2026)

Chris, 19 Dec: "photographic textures work is going to be critical"; distant views from the Mountain are critical for
immersion. Scope 40-57 km: the moor ground, the cut-bank faces and the moor plant cards. Three
`texture_budget.items.moor_photo_*` switches in `config/materials.yaml` (a block of their own after `moor_face_v3`, away
from the T-113 `photo_*` block), each on; `on: false` = the 0.40.16 textures byte for byte (measured: with the three off,
all 29 moor DDS files of a texture rebuild are identical to the 0.40.16 backup). Road surface and paint untouched
(`tests/test_moor_photo.py`). Colours unchanged: every moor material keeps `moor_film`'s [94, 91, 78], the vertex colour
(`moor_measured`, Sentinel-2) and the drifts; the photos bring structure, and every grain is normalised to mean 1.

### Audit (0.40.16 lap backup, offline, eye 0.9 m, `--depth-grid 8`; share of the screen, three screens)

| Material | Mean | Within 15 m | 41,000 | 44,800 | 49,680 | 52,212 | 54,200 | Made from (0.40.16) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| moor_grass (open moor) | 15.1 % | 1.0 % | 8.2 | 17.2 | 19.9 | 22.0 | 8.1 | grain `moor` = private photo grain (Poly Haven sparse_grass) at 4 m; 256 m drawn mosaic as a 512 px overlay; Sentinel-2 vertex colour |
| road (all tarmac) | ~24 % | ~23 % | | | | | | out of scope |
| moor_bank (cut faces) | 7.4 % | 6.6 % | 7.2 | 15.8 | 2.5 | 0.1 | 11.3 | drawn tussock grain (`moor_tussock`) under the drawn face macro (`moor_face_v3`, 1024 px overlay) |
| moor_verge | 5.3 % | 4.5 % | 0.0 | 8.4 | 3.2 | 8.3 | 6.7 | as moor_grass, greener vertex colour |
| scrub | 1.6 % | 0.0 % | | 5.6 | 2.0 | | | as moor_grass |
| wall_moor | 1.2 % | 0.4 % | | | | 1.6 | 4.3 | T-113 (stone scan) |
| veg_moor (plant cards) | 0.9 % | 0.7 % | 0.6 | 2.0 | 0.1 | 0.5 | 1.2 | drawn atlas (`moorart.py`) |
| far_land tiles | ~1.5 % | 0 | | | | 3.0 | 4.2 | far lane (farland.py) |

So the Mountain's screen is the open moor (one grain, one macro, vertex colour), the cut faces and the verge; the plant
cards are under 1 %. SEEN in the films (2023 onboard 863-1117 s; 2022 car film in fog at 49,680; observation only): at
3 m long green grass with straw blades and seed heads at the verge; at 30 m rough grass, bilberry and earth scars on the
cut faces (44,800 L); at 300 m an even olive-straw sward with faint streaks; at 3 km olive and brown, heather darker
on the tops (54,200 L).

### Items (all on)

| Switch | What | CC0 source | Reading (sheets `work/moor_photo/final`, private) | `on: false` restores |
| --- | --- | --- | --- | --- |
| `moor_photo_ground` | Open moor, verge and scrub grain (`moor`): the same CC0 scan from the committed set, retiled 2 x 2 (4 m tile, as before), shading blotches over 0.5 m evened, contrast 0.8 | Poly Haven `sparse_grass` (Amal Kumar), already in `assets/cc0` | **Better**: the yellow glints like water caustics on the sunlit verge at 5-30 m (44,800 R, 49,680 L) are gone; the stalks stay at 2-5 m (grazing view 49,300). The PC and the cloud now build the same grain | the private photo grain (`private/photo_textures/moor`) |
| `moor_photo_bank` | Cut-bank faces (`moor_bank`): new grain `moor_bankgrass` = Grass004 long grass with grass_ground straw patches (0.7 m, a third of the face), 30 % of the scans' own colour; the face macro kept at half contrast with fewer, softer heather clumps | ambientCG `Grass004`; Poly Haven `grass_ground` (Charlotte Baglioni), new | **Clearly better** at 41,000 R, 44,800 L, 49,680 L: the camouflage blotches are gone, the faces read as grassed banks with soft drifts, as the films. At 54,200 L the heather character of the top bank is weaker than before (the film shows heather there): judge in the game | `moor_face_v3` (drawn tussock grain and face) |
| `moor_photo_plants` | Plant cards: gorse, bracken (green and dead) and bilberry filled from CC0 photos (`cc0.moor_photo`, built 13 Dec, off until now), drawn silhouettes and mean colours kept | Wikimedia Commons CC0: the 13 Dec gorse / bracken photos; bilberry new (Cultureel Gelderland) | **Better** on the atlas (leaves, spines and fronds where the cards were flat-shaded domes); under 1 % of the screen, so small in the views. Alpha coverage lower (gorse 0.551 -> 0.504, bilberry 0.302 -> 0.260 of the cell) | the drawn atlas |

Tried and **rejected** (not committed): Poly Haven `grass_ground` alone as the moor grain (matt and natural at 5-30 m
but soft and mushy at 2-5 m, retiled or not); ambientCG `Grass004` blended with `grass_ground` or `sparse_grass` as the
moor grain (large dark blotches at the driver's eye); a stronger heather macro on the banks (contrast 0.7, clumps 0.35:
no visible difference: the brown drifts are the vertex colour's); the 13 Dec ling photo for the heather cards (mostly
bilberry leaves, 3 cm leaves on a 0.4 m mound) and four other CC0 ling photos (flower close-ups); a rush photo on the
rush cards (no visible change on 2-6 px stems). Not found as CC0: a frame-filling photo of purple moor-grass, hair-grass
or ling out of flower; a CC0 aerial of moorland that would not tile at 256 m.

**The far hillside (0.5-5 km)** is the same material: at that range the grain is mipped to its mean, so what shows is
the Sentinel-2 vertex colour and the 256 m macro. The long-lens views (44,800 R and 52,212 L, 0.3-2 km) show no tiling,
banding or shimmer before or after. T-114 does not change the far look; the orange-and-blue mottle of the macro overlay
(`smc_scrub_Ova`, drawn `macro_moor_mosaic`) is the next lever there (brief below).

### Budgets and proofs

- Texture memory: **+0 MB** at the same sizes (d_/n_ 2048, overlays 512 and 1024, atlas 2048). The bank's new grain
  (d_/n_moor_bankgrass, smc_moor_bankgrass_Aos/_Mr) replaces the tussock grain's, which no material draws while the item
  is on (8.8 MB either way). Lap: 2,090.3 MB (0.40.16), unchanged. Repo: +6.5 MB (`grass_ground`), +0.2 MB (bilberry photo).
- No geometry, no new material on any mesh, no draw call; alpha quads unchanged (`tools/alpha_cost.py` at 44,800 and
  52,212, sections s09-s11: 0.084 and 0.032 screens, identical before and after, the cards' geometry is the same);
  covered texels lower (atlas opaque share 0.343 -> 0.337).
- Per station (sheets `work/moor_photo/sheets/sheet_<station>.jpg`, three screens at 1920 x 1080, before / after / film):
  41,000 better (the Gooseneck bank), 44,800 better (bank and verge), 49,680 better (verge glints gone, the Bungalow
  bank), 52,212 the same (open moor, no bank; the hill's look is the macro and vertex colour), 54,200 bank calmer but
  less heathery than the film: judge in the game.
- Tests: `tests/test_moor_photo.py` (switches on, off = base, road untouched, sets and photos committed and credited,
  grains keep the mean and the 4 m tile, card alpha not higher, no pale fringe); `test_faces34`, `test_mountain_faces`
  accept the new bank grain name.
- Credits: `assets/cc0/CREDITS.md`, regenerated with `python -I tools/cc0_import.py credits` (on a merge conflict, run it
  again: it rewrites the file from every `source.json`).

### Briefs

- **Edge lane** (`pipeline/scenery.py`): the cut bank at the Bungalow (49,560-49,640 L) ends in a blocky wedge with a flat
  sloping end face (render 49,680); a tapered end into the verge would read as a bank. Not a texture matter.
- **Far lane**: the 256 m moor macro overlay (`macro_moor_mosaic` -> `smc_scrub_Ova`, 512 px) carries an orange-and-blue
  chroma mottle that reads as speckle on the hillsides at 100-500 m (44,800 R). A luminance-only overlay, or a weaker one
  (`pbr.scenery.materials.scrub.overlay`), would leave the hue to the measured vertex colour. Needs a game check.
- **Moor plants**: tussock and heather stay drawn; a square-on photo of Manx ling out of flower and of a purple
  moor-grass tussock (Chris's own, or a CC0 find) would let `plantphoto.py` fill them.

### What to judge in the game

The verge and moor grain at 2-30 m in sun (no glitter; stalks visible), the cut faces at 41,000, 44,800 and 54,200
(grass, not camouflage; enough heather on the high banks?), the gorse and bilberry cards beside the road, and the
hillsides at speed for any shimmer.

## Round 3 (20 Dec 2026): light and shade across the hedge, the grass in clumps

The coordinator's reading of round 2: the clipped hedges read as real leaves, but the tall field hedges (9,590 R, 18,450 R)
were an even wallpaper beside the films' broad masses, and at 33,300 R a lighter band ran along the top of the face.
No new photographs: every change is generated or reuses round 2's CC0 hedge photo. Sheets (before = round 2, after,
films for observation) and 1:1 swatches in `work/photo_textures/sheets3/`; offline renders, 1920 x 1080 a screen, 0.9 m eye.

| Item (`texture_budget.items`) | What | State |
| --- | --- | --- |
| `photo_hedge_masses` | the hedge goes two-stage (L2IBLSTANDARDBLEND, as the banks): the 4 m photo leaf tile on UV_B times a 128 m macro of bushes on UV_A (`texgen.macro_hedge`: domes 1-3 m, broken outlines, lit from above, dark hollows, +-40 % in linear light) | **on** |
| `photo_fringe_shade` | the fringe strip (`hedge_edge`) darker at its foot (x0.55 at v 0, none by v 0.75) | **on** |
| `photo_shrubs` | the shrub atlas's broadleaf bushes (cells 10-15) filled with the photo's leaves, as the clusters (alpha untouched) | **on** |
| `photo_verge` | `tufts` in the grass macros (verge 64 m, fields 256 m, lawns 32 m; IBL overlay 1024): clumps 0.3-3 m, +-25-30 % | **on** |
| `photo_crowns_detail` | the crown fill the other way round (drawing kept down to 5 texels, half its own detail kept, photo leaves finer) | **off**: renders the same as round 2 against the sky |

Readings:

- Tall hedge, 9,590 R and the grazing view at 9,560: the even wallpaper is gone; lit masses and dark hollows run along the
  face with no repeat visible down the hedge. Clearly better and closer to the films (2023 onboard, 2022 car film).
  The masses read a little like soft dapple rather than separate bushes; the bush geometry (edge lane) carries the rest.
- Clipped hedges (33,300 L, 35,880 R): now mottled too (one material, so they cannot be told apart in the texture);
  acceptable beside the 2022 car film at 33,300 L, but the strongest it should be. If the game reads it as camouflage,
  lower `amp` (0.4) first.
- The band at 33,300 R: a material-coloured render showed it is the fringe strip hanging over the face of a tall hedge (sunk
  up to 0.72 m), toned and lit as the crown, not the shrub cards. The shade softens it; it is not gone. The cure is in
  scenery.py (brief below).
- Grass, 35,880 and 18,500: the parkland field and the verge now show clumps where they were one flat green. 25,190 (field
  material) likewise. Moderate; judge in the game.
- Crowns (2,200, 35,880 against the sky): no visible difference; left off.
- Not done: the Conker Fields' ivy and stone (item 4): its materials are lap-wide (stone wall, ivy), so it belongs with the
  edge lane's bank.

Budgets (p3e pack, on against off): in the game (IBL maps) +4.6 MB (four 1024 overlays); the legacy maps the IBL shaders do
not use: c_hedge becomes d_hedge (same size), s_hedge -1.3 MB, b_hedge +1.4 MB. Repo +0 (no new assets). Draw calls
unchanged; alpha unchanged (no geometry or alpha changed; lap 0.40.16: 59,700 = 17.562 screens, 33,300 = 5.931, 13,500 =
14.717). The hedge's shader becomes BLEND: one more texture sample a pixel on the hedge (the banks already pay it).
Switch-off proof: with the round 3 items off, every DDS they touch is byte-identical to round 2 (hedge maps against the
round 2 pack; shrubs, grass maps and crowns against lap 0.40.16).

Code: `pipeline/texgen.py` `macro_hedge` (new), `macro_ground` (`tufts`, default none), `MACRO["hedge"]`;
`pipeline/textures.py` `photo_fill` (`replace`, `cells`; defaults as round 2), `hedge_edge` (`settings.hedge_edge_shade`).

What to judge in the game: the hedge masses at speed (any 90 m repeat, shimmer), clipped hedges not too mottled, the fringe
band at 33,300 R, the grass clumps at grazing angles, and that the BLEND hedge loads (the banks use the same shader).

## Mountain verges (T-127, 20 Dec 2026, far lane)

The QA of lap 0.40.20 (far action 1): from the road's edge to the fence the Mountain read as a bright even lawn
(42,264-50,620) beside T-114's olive moor. Not a texture: `moor_verge` and the near `moor_grass` take their colour from
vertex colour over the neutral `moor_film` albedo, and near the road that is the made-up drifts' green (no measured
pattern within 20 m, half the film tone; `docs/windows-findings.md` 20 Dec T-127 has the numbers). `scenery.mountain_verges`
(`pipeline/moor_verge.py`, on; false = as lap 0.40.21) pulls their hue to the film's straw-olive on 42,700-55,950 within
20-50 m of the road, brightness kept, the verge starting from the moor's colour so there is no seam, with a faint green
band at the tarmac. +0 MB, no geometry, no alpha (the moor cards' tint follows the ground's through `scenery._moor_tint`:
colour only). Sheets `work/mountain_verges/sheets/` (lap 0.40.20 re-rendered with its ground recoloured, beside the 2023
onboard): 47,250 clearly better, 48,375 and 50,620 better, 43,010 and 45,320 small, 42,264 left (the 2023 film is green there).
Left: the grain still reads mown (fine and even at 2-10 m). A rough verge needs tussock tufts at the edge
(`moor_cover` bands, edge lane / `moorart.py`) or a coarser verge macro with straw and peat patches; not done for time.
The fence posts' size and tone are not config values (`pipeline/scenery.py`): brief to the edge lane.

### Round 2: rough, not mown (T-130, 20 Dec 2026)

T-127's sheet at 47,250 still read as a smooth mown lawn against the 2023 onboard (980.3 s: rough tussock grass in straw
and green clumps, rush, a brighter green strip at the tarmac, peat between, from the white line to the fence). Two
switches, both on:

| Switch | What | `false` restores |
| --- | --- | --- |
| `scenery.mountain_tufts` (`config/course.yaml`, `pipeline/moor_verge.py` `tufts`, one call in `scenery._moor_fringe`) | Low tussock and rush cards from the `veg_moor` atlas, 42,700-55,950, in bands from the edge (m2 per tuft): 0.15-1.2 m 0.26, 1.2-3 m 0.4, 3-5.5 m 1.0, 5.5-9 m 3.5; gathered in clumps (`moorart.patch_keep`, 1.5-9 m), 0.10-0.40 m tall, three tones over the ground's tint (greener within 1.2 m), 80 % tussock 20 % rush. Kind `MoorCover` (draw 400 m +-20 %, LOD0 crossed cards to 60 m + cell), a quarter of the taller with one LOD1 card. Not on the carriageway, side roads or gravel strips, not within 0.4 m of a fence, wall, hedge or barrier line, not up a cut bank (rise over 0.3 m a metre) | lap 0.40.22 |
| `texture_budget.items.moor_verge_rough` (`config/materials.yaml`) | `moor_verge` gets its own `moor_mosaic` macro (64 m tile, 2048 px, 3 cm a texel; denser tussocks, some rush, peat, no heather or paths) and its IBL overlay at 2048 px, 1.5 x strength, brightness only (as T-064). Was scrub's 256 m mosaic at a 512 px overlay (50 cm a texel: the tussocks averaged away) | lap 0.40.22 |

**Budget** (`tools/alpha_cost.py`, section builds, all alpha kinds in view; before = `mountain_tufts` off):

| Station | Objects | Triangles | Leaf overdraw (screens) |
| --- | --- | --- | --- |
| 47,250 | 8 -> 30 (+22) | 3,482 -> 20,972 (+17,490) | 0.044 -> 0.937 (+0.893) |
| 45,320 | 6 -> 23 (+17) | 2,304 -> 14,772 (+12,468) | 0.057 -> 0.474 (+0.418) |

Texture memory +10.9 MB (`b_moor_verge` and `smc_moor_verge_Ova` at 2048 px). About 10,000-11,500 tufts in 700 m of
open Mountain (both sides), 6,500-7,000 where a cut bank or wall takes a side.

**Reading** (sheets `work/mountain_verges2/sheets/`, private; section builds, offline): the verge now reads as rough
grass with tufts of mixed height and tone to the fence and a little beyond, and the ground mottled at 2-10 m, where it was
an even lawn. It is **not yet the film**: the tufts stand as separate clumps with smooth turf between them, where the
film's first metre or two is a continuous band of long green grass and the straw beyond is unbroken. Closing that needs
a continuous long-grass band (the fringe ribbons denser, not broken) rather than more cards, and the overlay's peat
and rush patches can read as dark stains on a near slope (45,320 L, 50,620 L).

**Also changed:** `moor_verge` is the turf of the lowland rough-verge strips (`scenery.verge_strips`: Brandish 56,736-
57,080, Cronk-y-Voddy 16,825-17,150) and the Bungalow's green; the texture item changes their grain too (texture only,
sheet `56900_brandish_texture_only.jpg`: a little greyer and mottled). The tufts do not reach them.

### Round 3: the long-grass band at the tarmac, the Mountain verge on its own material (T-134, 20 Dec 2026)

Round 2's reading: rough, but separate clumps on smooth turf, where the 2023 onboard (980.3 s at 47,250; 889.6, 945.0,
1,047.6 s) shows an unbroken band of long green grass in the first 1-2 m at the tarmac and straw beyond. And round 2's
texture reached the lowland `moor_verge` strips and the Bungalow green. Two switches, both on:

| Switch | What | `false` restores |
| --- | --- | --- |
| `scenery.mountain_verge_material` (`config/course.yaml`; `pipeline/moor_verge.py` `own_material`, one call in `build_track`'s ground classification) and `texture_budget.items.moor_verge_rough` (`config/materials.yaml`) | The moor verge faces (0-4.9 m past the edge, above the moor line) whose nearest course station is in 42,700-55,950 are drawn in `moor_verge_mtn`: a copy of `moor_verge` as the earlier items leave it (`pipeline/texbudget.py` `copy_of`: colour, vcol, moor_patches, pbr entry, group vcol) carrying round 2's maps. Plain `moor_verge` is back on scrub's maps. Same vertex colour (`vcol` alias), same surface (`config/surfaces.yaml` grass). Not in `pbr.scenery.group_members` (it exists only through the item, as `hedge_clipped`): group "other", which `ibl_switch.py --legacy all` covers. Declared in the MTL only when a face uses it | course switch: the verge in plain `moor_verge` on lap 0.40.22's maps; item off: no `moor_verge_mtn` at all |
| `scenery.mountain_band` (`pipeline/moor_verge.py` `band`, one call in `scenery._moor_fringe`; `moorart.ribbon` gains `v_from`, default 0 = unchanged) | Short pieces (1.2-3.5 m) of the long-grass strip, about 10.5 card-metres a metre of road, slanting up to 0.35 m a metre across the band 0.06-1.95 m past the edge (more of them at the edge), 0.15-0.31 m tall per piece and per card, never over 0.35 m; green (`fringe_green` x [0.88, 1.0, 0.92]) or straw (`fringe_straw` x [0.90, 0.88, 0.84]: 15 % at the edge to 60 % at 1.95 m, more or less along the road over 25-120 m). Broken for 4 % (each piece on its own pattern) and where the side is not open moor; junction rows and side roads excluded (`on_side_road`), not the over-wide `scenery.mouth` mask; 0.4 m clear of fence, wall, bank and barrier lines; not on gravel strips or a cut slope's face. The turf under it (`moor_verge_mtn` only, to 1.7 m) x [0.90, 0.97, 0.90]. Kind `MoorCover`: every piece at LOD0 (to 60 m + cell), a quarter of them end to end at LOD1. `mountain_tufts` 0.15-2.0 m thinned to 1.0 m2 a tuft (was 0.26 to 1.2 m and 0.4 to 3 m): the band replaces the dark clumps there | no band, the verge's ground as lap 0.40.23 (put the tufts' [0.15, 1.2, 0.26], [1.2, 3.0, 0.4] back) |

**Second pass** (coordinator's reading of the first pass's sheets): the six long rows read as terraces, stepped level
ridges along the road with a flat face each, and the band lime against the film's deeper, bluer green. CAUSE (checked
in the atlas and the geometry): the rows were 10 m cards at near-constant offsets with level tops (the height wave
was gentle) and a dark foot (0.7) each, over the strip art's solid lower 40 % (alpha 0.9-1.0): a row of opaque faces,
each with a dark line at its foot. The ground tint is a smooth function of distance, not per row, so not the cause.
Now short slanted pieces at varied heights (no offset holds a run along the road), a lighter foot (0.85), the
strip's foot padding left off (`v_from` 0.06; cropping more, 0.12-0.35, thinned the band to a few blades), and the
colour toward the film (47,250 R: film G/R 1.12, B/G 0.56; render 1.14, 0.55, from 1.19, 0.46).

**Budget** (`tools/alpha_cost.py`, section builds, all alpha kinds in view; before = round 2, lap 0.40.23's content):

| Station | Objects | Triangles | Leaf overdraw (screens) |
| --- | --- | --- | --- |
| 47,250 | 30 -> 30 | 20,972 -> 18,424 (-2,548) | 0.937 -> 0.822 (-0.115) |
| 45,320 | 23 -> 22 | 14,772 -> 12,946 (-1,826) | 0.474 -> 0.632 (+0.158) |
| 50,620 | 27 -> 26 | 22,776 -> 21,188 (-1,588) | 0.685 -> 0.929 (+0.244) |
| 48,375 (not tuned on) | 26 -> 28 | 20,564 -> 17,334 (-3,230) | 0.771 -> 0.866 (+0.095) |

Nearly all of the band's cost is 5-25 m from the eye (`--bands`: at 50,620 MoorCover 0.57 screens at 5-10 m against
0.28 before). 14 card-metres a metre read denser but cost +0.62 at 50,620: over the +0.3 limit. Texture:
`moor_verge_mtn` takes round 2's four maps (b, s, smc _Alb, _Ova 2048: 16.1 MB); plain `moor_verge` keeps its lap
0.40.22 smc _Alb and 512 px _Ova (5.9 MB), so about +6 MB over round 2 for the lap.

**Lowland proof** (section builds of the final code against lap 0.40.23's config, commit fb95ece): Brandish 56.6-57.2 km
and Cronk-y-Voddy 16.7-17.3 km: `track.obj`, `track.mtl`, `scenery.obj`, `scenery.mtl`, `lod1.obj`, `lod1.mtl`,
`objects.csv` and `rf2/` byte-identical; `smc_moor_verge_Alb.dds`, `smc_moor_verge_Ova.dds` and
`materials/moor_verge.json` from `textures.py --only moor_verge` byte-identical to the lap 0.40.21 backup's (moor_verge's
maps did not change between 0.40.21 and 0.40.22). The Bungalow green (landmarks, `moor_verge`) is not reassigned and its
vertex colour is unchanged (the band's ground tint is `moor_verge_mtn` only).

**Reading** (sheets `work/mountain_verges3/sheets/`, private; section builds, offline, eye 0.9 and 1.2 m, at 45,320,
47,250, 50,620 and 48,375): one ragged sward of long grass at the tarmac on both sides, green and straw mixed, no
terraces, straw tussock beyond; the marker posts stand clear. Still short of the film: the green is a touch lighter and
yellower than the film's (section builds draw another colour phase than the lap); some pieces' tops still show as
short straight edges at 5-15 m; the sward is thinner than the film's lush grass (the budget's limit: denser costs
more than +0.3 screens); round 2's dark tussocks still stand in it here and there.

## Buildings (T-115, 20 Dec 2026): window glass, door leaves and slate size from photographs

Chris, 19 Dec: "more photography, rather than building vectors"; the photographic work is "critical". Scope: the houses'
windows (`bld_window`), doors (`bld_door`) and roofs. Three `texture_budget.items` switches in `config/materials.yaml`, in
a block of their own directly after `moor_photo_plants`, each **on**; `on: false` = the 0.40.17 maps byte for byte
(measured: with the three off, all 26 window, door and slate DDS of a texture build equal lap 0.40.17's). New module
`pipeline/bldphoto.py` (the `plantphoto.py` pattern: the photo fills a drawn cell; the cell keeps its layout, outline,
UVs, colours and depth), hooked into `textures.windows()` and `doors()` by two marked lines each.

### Audit (0.40.17 lap backup, offline, eye 0.9 m, `--depth-grid 8`; share of the screen, three screens)

| Material | Mean | 400 | 3,137 | 7,400 | 23,300 | 27,600 | 38,140 | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bld_render | 10.8 % | 4.8 | 0.0 | 0.1 | 26.3 | 6.9 | 26.8 | rendered walls: already a CC0 scan (T-113 `photo_render`) |
| bld_wall | 3.6 % | 8.8 | 0.1 | 0.3 | 1.3 | 1.9 | 9.3 | flat atlas cells: poles, trims, fascias, surrounds (not house walls) |
| bld_window | 2.1 % | 6.7 | 0.0 | 0.3 | 0.5 | 0.5 | 4.6 | **changed** (`photo_windows`); mostly school sashes and shopfront glass |
| bld_pebbledash | 2.0 % | 2.9 | | 0.2 | 0.3 | 8.4 | 0.1 | already a CC0 scan |
| bld_slate | 0.8 % | 2.0 | | 0.5 | 0.3 | 0.6 | 1.3 | **changed** (`photo_roofs`) |
| bld_door | 0.3 % | 0.2 | | | 0.7 | 1.1 | | **changed** (`photo_doors`) |
| bld_tile | 0.2 % | 0.9 | | | | | 0.3 | unchanged (Poly Haven `roof_tiles`, plausible 0.17 m courses) |

So the windows are the building part with the screen share that still drawn art holds; roofs and walls were already scans.

### Items (all on)

| Switch | What | Source (CC0, each file's own licence line) | `on: false` restores |
| --- | --- | --- | --- |
| `photo_windows` | Every glazed block of each window style takes a crop of real glass: the upper sash reflects trees and sky or the houses opposite, the lower sash shows nets, curtains or a dark room, each shopfront column a street reflection above darker glass. Crops chosen per style by eye: none with a car, a clapboard house or blinds. Scaled to the drawn glass's mean brightness x 0.85, 70 % of its own colour. Frames, bars, rails, sills, reveal ring, normal map, AO, head and jamb shadow and the spec map (glass 0.85) are drawn over it unchanged; each style keeps its frame colour | Commons: "Newtown thatched cottage detail" (A.-K. D.); "Windows, 2120 East Carson Street", "Front window, house on Jane Street", "Front Door, South Side, 2019-10-07, 05", "Sharpsburg reflected in the window of a building on Main Street" (Cbaile19) | the drawn glass |
| `photo_doors` | The leaf takes the light and shade of a photographed Georgian four-panel door, warped piecewise-linearly so its panels sit on the drawn panels; its brass filled from the rails, its light falloff evened (0.12 of the height), contrast 0.7. Luminance only, mean 1: the eight paint colours stay. Relief, normal, spec, fanlight, letterbox and knob as drawn | Commons: "Door of 12 Carlton Terrace, Edinburgh" (Christoph Braun) | the drawn leaf |
| `photo_roofs` | Slate roofs (`bld_slate`, `roof_slate`): the scan already used (`roof_slates_03`) laid at 8 m a tile instead of 4 m. MEASURED on the scan: 29 courses a tile, so 0.138 m courses and 0.108 m slates; now 0.276 m and 0.216 m, the size of the 20 x 10 in to 24 x 12 in Welsh slates of Manx roofs (gauge 0.21-0.27 m). ESTIMATED: the slate size (standard sizes; the films show slate rows only as texture) | Poly Haven `roof_slates_03` (Rob Tuytel), already in `assets/cc0` | the 4 m tile |

Photos: `assets/cc0/building/<name>/photo.jpg` (whole frame, longest side 1,600 px) with `source.json`, imported with
`python -I tools/cc0_import.py <download> 1600 --photo 0,0,1,1 --building --name <name>`; credits in
`assets/cc0/CREDITS.md` ("Building photos"). Searched and not usable: ambientCG `Facade*` (office glazing), `Door001/002`
(continental doors); Commons CC0 Pittsburgh six-panel doors (keypads, notices), the Dublin door (eight panels, intercom);
an Unsplash-origin shop reflection (rate-limited, and `Sharpsburg` covers it). Nothing from the films, the owner's
photos, Mapillary, Google or any game.

### Readings (offline renders, 1920 x 1080 a screen, eye 0.9 m; sheets `work/bld_photo/sheets/`, private)

The offline renderer draws low-roughness glass mostly as a reflection at angles past about 45 degrees (Fresnel), as the
game's IBL shader should: on facades seen edge-on the glass changes little whatever its albedo. The photo glass shows
where a window faces the driver.

- 400 Bray Hill (`sheet_400`): the shopfront at 25 m is clearly better (a building reflected over darker glass where the
  drawn glass was greenish blotches); the church arch in one reflection is legible at 1:1. School sashes about the same.
  Slate rows on the school roof legible at 1:1 (better).
- 38,140 Parliament Square (`sheet_38140`): shop glass slightly better (faint reflections, reads as glass). The Swan's
  sashes at 60 degrees: the same.
- 23,300 Kirk Michael (`sheet_23300`): the oak door shows mouldings and grain (better at 10-15 m); the red door the same;
  windows edge-on, the same.
- 7,560 Crosby (`sheet_7560`): porch and house slate a little better (rows visible); windows the same at 40-80 m.
- 27,450 Ballaugh (`sheet_27450`): slate a little better at 1:1; otherwise the same.
- 4,100 Union Mills (`sheet_4100`): one house at 150 m, no visible change.
- 1:1 crops of the four: `sheet_1to1.jpg`. Nothing read worse. Changed pixels: 4.3 % (400), 2.3 % (38,140), under 1 %
  elsewhere.
- Films (observation only): the glass is darker than the drawn glass (glass-to-wall linear ratio 0.19-0.25 at
  Parliament Square and Kirk Michael; upper sashes reflecting sky 0.47). The photo glass is 16 % darker than the drawn
  in the atlas (sRGB luminance 109 -> 92); the render's grade makes both olive. A darker `level` is the next lever.

### Budgets and proofs

- Texture memory **+0 MB**: the same 26 DDS at the same sizes on and off (18,965,752 bytes). Repo +3.7 MB (six photos).
- Draw calls **+0**: no new material, no geometry. `photo_roofs` changes only the slate detail's UV scale in
  `materials.json` (UV_B 1/4 -> 1/8 for `bld_slate`, `roof_slate`); the IBL material takes it from the mesh, so the game
  shows it after the next export.
- Tests: `tests/test_bld_photo.py` (switches on; off = base config and the generators' output identical to the code
  without the hooks; on, only glass pixels and leaves change, spec and normal maps identical, each door keeps its paint;
  slate tile 8 on, 4 off; every photo committed, CC0, credited and used; no road material or detail touched).

### What to judge in the game

Shopfront glass at Parliament Square and Bray Hill (reflection reads as glass, no obvious repeat along one shop row);
whether the house glass is dark enough against the films (`level`); the doors at 5-15 m in Kirk Michael and Ballaugh;
slate rows on near roofs and any moire at distance (the 8 m tile at 128 px a metre).

## Buildings, round 2 (T-115, 20 Dec 2026): weathered walls and painted trims

Round 1's sheets read as "flat-coloured boxes": the gap was the walls, not the glass. Two `texture_budget.items`
switches in `config/materials.yaml`, directly after `photo_roofs`, each **on**; `on: false` = 0.40.18 byte for byte.
Code: `pipeline/bldphoto.py` (round 2 block: `walls_cfg`, `weather`, `wall_albedo`, `trims_cfg`, `trim_cells`), one marked
hook in `pipeline/textures.py` (the IBL scenery write), an `albedo_uv` argument in `pipeline/materials_json.py`
(`write_scenery`, `standard_json`; None = as before) and one marked hook in `pipeline/styles.py` `write_atlases`.

### Audit (0.40.18 lap backup, offline, eye 0.9 m, `--depth-grid 8`; share of the screen)

| Material | Mean | 400 | 3,137 | 7,560 | 23,300 | 27,450 | 38,140 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bld_render | 12.6 % | 4.8 | 0.0 | 10.6 | 26.3 | 7.0 | 26.8 |
| bld_wall | 3.2 % | 8.8 | 0.1 | 0.7 | 1.3 | 1.0 | 7.3 |
| bld_slate | 1.0 % | 2.0 | | 0.8 | 0.3 | 1.6 | 1.3 |
| bld_pebbledash | 0.6 % | 2.9 | | | 0.3 | | 0.1 |
| bld_brick_buff | 1.2 % | 7.2 | | | | | |
| bld_tile | about 0.6 % | 0.9 | | 1.0 | | | 0.3 |

bld_wall at Bray Hill and Parliament Square: the signal and lamp poles, the white frames of the gantries and stands,
window surrounds, sills, fascias (mask `work/bld_photo2/audit/m400.jpg`).

**Finding:** in the game `bld_render` is L2IBLSTANDARD (`pbr.scenery.materials.bld_render: {standard: true}`, the
vertex-colour test material of v16r) with the grain's albedo alone on UV_B, a 4 m tile of one even tone. Its 32 m wall
macro (`macro: {gen: wall ...}`) is drawn only by the legacy shader, which the game no longer uses for it: every
rendered house on the lap was one flat tone with a fine speckle. The other house families are BLEND and draw their
macro through Overlay (512 px over 32 m).

**Films (observation only; 2023 onboard and the 2022 car film at 23,300, 38,140, 7,560):** the painted render is kept
clean, but never one tone: a gable drifts paler and greyer across its width and toward its eaves; no heavy stains;
smooth at 10-40 m (no speckle). Rain runs under sills are too fine to resolve in the films at these distances
(ESTIMATED from how rendered walls weather; kept faint).

### Items (both on)

| Switch | What | Source | `on: false` restores |
| --- | --- | --- | --- |
| `photo_walls_weather` | `bld_render`'s IBL albedo becomes one 2048 px map over the macro's 32 m tile on UV_A (the mesh's UV_A is already 1/32: no export), the grain repeated inside it, times a weathering layer of mean 1: broad tone drift (std 0.05, 1.5-10 m, taller than wide), soft repair patches, and faint rain runs, each a crop of a leak decal 0.5-1.5 m wide and 1.2-3.5 m tall with its top faded in, darkening 8-18 %, blue a little more (a warm grey run). The UVs are world metres (`scenery.metre_uvs`), so every wall shows its own part of the 32 m map: no two neighbours carry the same mark, and the map repeats only every 32 m along a terrace. Normal, AO and roughness stay on the grain's UV_B | ambientCG `Leaking001`-`005` (CC0), masks in `assets/cc0/weathering/leak_00N/` | the grain albedo on UV_B |
| `photo_trims` | The `bld_wall` atlas cells (each quad face maps a whole cell, `styles.cell_uv`) take a painted part's light and shade, mean kept at the cell colour: grime toward the foot of each face (x0.88 at the foot, over its lower 20 %), a faint shadow line under its top (5 %), the brightness grain of the white_stucco_02 scan (std 0.04). No side rim (it would stripe a pole's facets). Lamps, lenses, window and shopfront cells unchanged | Poly Haven `white_stucco_02` (CC0), already in `assets/cc0` | the flat atlas |

Decals: `python -I tools/cc0_import.py <download> 1024 --decal --name leak_00N` (new mode: the opacity mask and the
stain's mean colour only; `source.json`; credits section "Weathering decals"). ambientCG lists them as "Decal, a photo
texture with PBR maps"; its API gives the creation method as PBRProcedural, so how much is photographed is not stated.
Searched and not used: Poly Haven plaster and concrete-wall scans (2-4 m tileable scans, even by design: no wall-scale
marks), ambientCG `Leaking006`, `010A`, `011A` (stains below a pipe outlet), `007`-`009` (a splash band at the foot: it
needs the wall's foot, and v is world height, not height above the ground), `012A`-`019A` (near-white, too faint),
`PaintedMetal004/006/009/017` (rust and a danger sign: Manx trims are kept painted).

### Readings (offline, 1280 x 720 a screen, eye 0.9 m; sheets `work/bld_photo2/sheets2/`, private)

The offline renderer draws the IBL albedo as the game's JSON says (albedo on UV_A here), x vertex colour; not the game.

- 23,300 Kirk Michael (`sheet_23300`): the cream gable and the terrace at 8-20 m lose the even "sandpaper" speckle and
  read as smooth painted render with a soft vertical drift (a paler and a greyer band down the gable), faint runs on the
  upper storey of the terrace. **Better**, closer to the films' clean smooth render; the houses are still boxes (no
  plinths, no sills on gables: geometry, not texture). Changed pixels 6.1 %.
- 38,140 Parliament Square (`sheet_38140`): the white shop fronts and their parapet carry a soft grey drift, the green
  and cream gables faint runs from the eaves, the Swan smoother. **Better** (less sterile); no repeat along the shop row.
  10.8 %.
- 27,450 Ballaugh (`sheet_27450`): the shaded white gables at 30-60 m show grey vertical drift, the strongest effect at
  the six places; reads as weathered gables, at the edge of dirty. **Better, judge in the game**: if it reads dirty,
  `tone` 0.05 -> 0.03.
- 7,560 Crosby (`sheet_7560`): faint drift on the cream house at 40-80 m; the sunlit white gables clip to white in the
  render and do not change; roofs unchanged. **The same to slightly better.**
- 400 Bray Hill (`sheet_400`): the white shop wall smoother; the cream shopfront frame and the white posts (bld_wall)
  darker toward their feet. **A small gain**; signal poles the same. 2.2 %.
- 3,137 Union Mills: no rendered wall or trim in view; unchanged (no sheet).
- Tuning (recorded): a first pass with runs at 14-30 % and 3.5 per 100 m2 read dirty at Kirk Michael (a brown run
  mid-wall on a plain wall at 12 m, dark runs on the terrace's upper storey; `work/bld_photo2/ab/final`), so the runs
  were calmed to 8-18 %, 3 per 100 m2, and less warm. Nothing read worse at the settled values.

### Budgets and proofs

- Texture memory: `smc_bld_render_Alb.dds` 2048 px either way, 5,592,580 bytes (5.3 MiB) on and off: **+0 MB**.
  `px: 4096` keeps the grain's 7.8 mm texel in the albedo for +16 MB (21.3 MiB): compared at 1920 x 1080 at 23,300 (`work/bld_photo2/ab/c_px.jpg`),
  no difference a driver sees at 5 m and over; the grain's relief is in the normal map on UV_B either way.
  `bld_wall.tga` the same 512 px: +0 MB. Repo +1.2 MB (five decal masks).
- Draw calls and objects **+0**: no new material, no geometry. Triangles +0.
- `photo_walls_weather` needs only `textures.py lap --only smc_` and the JSONs (no Blender export: the mesh's UV_A is
  unchanged). `photo_trims` is written by the lap build (`styles.write_atlases`) and reaches the game with the export.
- Off: `tests/test_bld_photo_r2.py` (the config with both off equals the config without them; the JSON with
  `albedo_uv` None equals the old one; the atlases with the hook off are byte-identical to the code without it).
  On a texture build with both off, `smc_bld_render_Alb.dds` and `materials/bld_render.json` equal lap 0.40.18's
  (measured: `smc_bld_render_Alb.dds`, `bld_wall.tga`, `bld_roof.tga`, `veg_leaf.tga`,
  `materials/bld_render.json` and `materials.json` byte-identical; on, the only JSON change is `ALBEDOUV` UV_B -> UV_A).

### Left off, and why

- Roofs (`bld_tile`, `bld_slate`): 0.6-1.0 % of the screen. The orange-brown hipped roof at Crosby (7,560) reads flat
  mainly by its colour, and the houses in view in the films at 7,560 have grey roofs: worth checking the roof look
  there (a data question, not a texture one). A roof weathering through the BLEND overlay is possible (same layer, `macro` gen) but was not tried.
- Brick and pebble-dash (`bld_brick_buff` 7.2 % at Bray Hill, `bld_pebbledash` 2.9 %): already CC0 scans with their own
  macro drawn through Overlay; no sheet showed a gain worth a change at 5-40 m.
- A damp band or splash line at the foot of each wall: the wall UV's v is world height, so a texture cannot find the
  foot. The lap's contact AO (`course.yaml` `contact_ao.objects` Buildings, x0.75 at the foot to 1 at 1.2 m) already
  darkens it by vertex colour.
- Rain runs starting exactly under sills and copings: the same reason (no anchor in the UVs); they fall where the 32 m
  map puts them.

## Round 4 (T-116, 20 Dec 2026): timber beside the road

The coordinator's reading of the 0.40.18 sheets: the close-board fence at Ballaugh (27,450 L) was "a tall flat
orange-brown slab with a faint grain" where the 2023 onboard shows weathered grey boards; post-and-rail, gates, wire-fence
posts and the marshals' huts were flat browns. Two `texture_budget.items` switches in `config/materials.yaml`, directly
after `photo_trims`, both **on**; `on: false` = lap 0.40.18 byte for byte. Code: `tools/board_tile.py` (new: lays the
board tile), `pipeline/textures.py` `wire_fence(post=...)` and `wire_post` (one marked call). Sheets (private):
`work/photo_textures/sheets4/`; offline renders at 1280 x 720 a screen, eye 0.9 m, the lap 0.40.18 backup with only the
named textures rebuilt (`build/lapview4`, switches on; `build/lapview4_off`, off).

### Audit (lap 0.40.18, offline, `--depth-grid 8`; share of the screen, three screens)

| Material (what draws it) | 27,450 | 25,150 | 35,752 | 35,960 | 11,355 | 39,312 | 44,800 | 7,560 | 23,300 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `fence` (close-board: survey `fence_timber`, fences on wall tops, staging) | **12.9** (all within 15 m) | | | | | | | | 0.04 |
| `fence_wire` (post-and-wire strip, posts in the texture) | | | 0.5 | 0.5 | | | 1.3 | | |
| `bld_wall` atlas (`pole_wood` rails and posts, poles, trims) | 1.0 | 2.2 | 1.6 | 1.5 | 0.7 | 0.3 | | 0.7 | 1.3 |
| `bld_timber` (huts and other `timber_dark` looks; WoodSiding008 scan) | | | | | 5.4 (the Gorse Lea hut) | 0.5 | | | |

Lap-wide (face area in the 0.40.18 OBJs): `fence` 2,356 m2, `fence_wire` 124,858 m2, `bld_timber` 31,549 m2. The
close-board is rare but where it stands it fills the near screen; the wire fence is everywhere on the Mountain at 5-50 m.

### Items (both on)

| Switch | What | Source (CC0) | `on: false` restores |
| --- | --- | --- | --- |
| `photo_fence_boards` | `fence` takes a new grain `closeboard`: a 2 m tile of 18 vertical feather-edge boards, 96-123 mm showing, laid by `tools/board_tile.py` (boards cut between the scans' seams, a 300 mm board split down its grain; each board its own cut, roll, mirror, tone x0.88-1.12 and warmth; a 3 mm lap shadow at each thick edge and the feather-edge taper in the normal map). 60 % of the scans' own colour around [104, 94, 82] (was the generated 1 m `timber` streaks at [112, 94, 72]) | Poly Haven `brown_planks_03` (13 boards) and `wood_planks_grey` (5), Rob Tuytel, CC0; `assets/cc0/fence_boards` | the `timber` grain and colour |
| `photo_fence_posts` | each wire-fence post is one board of the same tile, squeezed to the 11 cm post, 30 % of its own colour, in [0.39, 0.37, 0.34] (sRGB 99, 94, 87; was a drawn orange-brown 107, 89, 69), lit as a round post; strands and barbs as drawn; alpha byte-identical | `assets/cc0/fence_boards` | the drawn post |

SEEN (films, observation only): 2023 onboard 561.7 s, Ballaugh 27,428-27,451 L: silver-grey weathered boards about
100-150 mm, x1.25 the road in linear light; 674 s, 33,241-33,280 R: red-brown stained boards under a white capping
rail; 695 s, 34,314-34,359 L: dark stained; 2022 car film 2,238 s, 39,000-39,060 L: pale grey; 2023 937 s, 44,800 L:
the Mountain's posts silver-grey, 1.1-1.3 x the road, greyer than it; car film 2,034 s, 35,960: grey field-fence posts.
Survey notes on close-board rows: 764 m brown or stained, 255 m grey or weathered, 1,511 m no colour.
ESTIMATED: board widths (a standard 125 mm feather-edge board lapped about 20 mm), the colours (the fence's sits between
the brown and the grey fences: one material cannot be both), the tones, the post shading.

### Readings (sheets `work/photo_textures/sheets4/sheet_<station>.jpg`: before, after, a one-screen crop, both films)

- **27,450 Ballaugh** (`sheet_27450`, `sheet_1to1`): the orange slab becomes a fence of weathered boards at the right
  scale at 3-15 m, varied board to board, splits and knots legible. **Clearly better.** Weaknesses: it reads olive
  grey-brown where the film is silver-grey (the colour compromise above); a pale board comes back every 2 m, a faint
  rhythm along 40 m at a grazing angle; the shape is still a flat-topped 1.8 m slab with no capping rail or wall under
  it (geometry, brief below).
- **33,260 R** (`sheet_33260`, in shade): boards in place of a brown slab. **Better as timber, further in hue**: the film's
  fence is red-brown stained and lower (about 1.2 m, the white house showing over it); ours is greyer and taller.
- **39,060 L** (`sheet_39060`, 30-60 m): reads as a boarded fence, closer to the car film's pale grey. **Better.**
- **32,440 R** (`sheet_32440`, shade, 10-40 m): boards where there was a brown block; the car film calls it "tall pale
  close-boarded". **Better.**
- **35,960 L** (`sheet_35960`, `sheet_1to1`): the field-fence posts at 15-60 m turn from brown to grey, as both films.
  **Better, small** (0.5 % of the screen).
- **44,800 L** (`sheet_44800`): the posts at 5-40 m stand against the sun in this render, so both are dark; after is a
  little greyer. **The same to slightly better**; the film's posts are sunlit, judge in the game.
- Nothing read worse. Not judged offline: shimmer at speed (the 2 m tile is 512 px a metre, the same density as before).

### Budgets and proofs

- Texture memory: **+4.5 MB** (lapview 2,125.7 -> 2,130.2 MB): c_fence and smc_fence_Alb 512 -> 1024 px (+1.0 MB each with
  mips), new n_closeboard, smc_closeboard_Aos (0.67 MB each) and _Mr; `timber`'s maps stay for marshal_hut and scoreboard.
  fence_wire: same 512 x 256 map, +0 MB. Repo: +2.9 MB (`assets/cc0/fence_boards`).
- Draw calls +0, objects +0, triangles +0: no new material on any mesh, no geometry, no UV change. Alpha: none added;
  fence_wire's alpha channel byte-identical on and off (`tests/test_photo_textures_r4.py`), the close-board stays opaque.
- Switch-off proof on a real texture build (`textures.py lapview4_off --only fence,closeboard,timber,smc_bld_render` with
  both off): c_fence, s_fence, n_timber, smc_fence_Alb, smc_timber_Aos/_Mr, fence_wire, s_fence_wire, b_/smc_bld_timber
  and materials/fence.json, marshal_hut.json and every materials.json entry byte-identical to lap 0.40.18 (the only
  differences, smc_bld_render_Alb and bld_render.json, are T-115 round 2, merged after 0.40.18).
- To ship: `textures.py lap` (or `--only fence,closeboard`) and the export; the materials' UV scale (1/2 m) is in
  materials.json, the mesh UVs are already metres.

### Left off, and why

- **The marshals' huts** (`bld_timber`, 5.4 % at the Gorse Lea hut): already a CC0 scan (WoodSiding008), drawn dark
  brown as the hut survey says ("brown stained", "dark timber"); the render shows boards. No clear gain in reach.
- **Post-and-rail fences and field gates**: drawn with flat atlas looks (`pole_wood`, dark orange-brown; gates' posts
  `sill_stone` since T-083) in `bld_wall` cells that map one whole cell per face, so a grain cannot be oriented along a
  rail; the gap is the colour (the films show grey weathered rails at Bishopscourt 25,150), which is the look the edge
  lane chooses (brief). `pole_wood` also draws telegraph poles, which are brown: not recoloured.
- **Part B (roofs, brick, pebble-dash weathering)**: checked: the BLEND overlays (`smc_bld_slate_Ova`, `_tile_`,
  `_brick_buff_`; 512 px over 32 m) hold a slow drift of +-8 % (std 0.042), pebble-dash +-4 %. Roofs are 0.3-1.7 % of
  the screen and all beyond 15 m at the nine places; the films at 7,560 and 27,450 show even grey slate at 20-80 m; a
  lichen or streak layer at 6 cm a texel would be a few pixels. Not tried: no sheet would show a clear gain.
- A grey fence material: one `fence` cannot be the brown and the grey fences at once (brief below).

### Briefs for other lanes

- **Edge lane** (`pipeline/scenery.py`, not edited here):
  1. Grey and stained close-board: route `fence_timber` rows whose notes say grey, weathered, silver or pale (Ballaugh
     27,428-27,451 L, 39,000-39,115 L, 32,415-32,440 R, 33,248 R Harrison) to a `fence_grey` material, as the "D" flag
     routes dark ones to `bld_timber`: a materials.yaml entry `fence_grey: {shader: bump, detail: closeboard, colour:
     [110, 107, 100], spec: [0.05, 8]}` plus `pbr.scenery.materials.fence_grey: {}` and the `kit` group member (texture
     lane can add it with the routing). Red-brown stained ones (33,241-33,280 R) would want [100, 70, 56].
  2. Shape at Ballaugh 27,450 L: the fence stands as one flat-topped 1.8 m slab on the ground; the film shows it on a
     low stone wall behind the car park with an uneven top. At 33,260 R the film's fence is about 1.2 m with a white
     capping rail (ours about 1.8 m, hiding the house). A capping rail (a thin `pole_wood`/white box along the top) and
     a gravel board would read as a fence at 3-15 m; v is world height, so the texture cannot draw them.
  3. Post-and-rail ("rp" in `_survey_edges`, `sf.railings(..., look="pole_wood")`): the films show grey weathered timber
     (25,150 Bishopscourt, 35,960): `sill_stone`, the look T-083 gave the gate posts, or a new grey timber look.
- **Objects lane**: field gates (`dressing.field_gates`, `five_bar_gate(look=...)`): timber ones in `pole_wood`; the
  films' gates are mostly galvanised or grey timber.

### What to judge in the game

The Ballaugh fence at 3-15 m and at speed (board shimmer, the 2 m rhythm), its colour against the film's silver-grey;
the posts along the Mountain in sun (44,800, 41,000), grey not brown; nothing else changes.

## Round 5 (T-125, 20 Dec 2026): the whole lap audited; the hedgerow plants and the gorse from photographs

Chris, 19 Dec: "the photographic textures work is going to be critical". This round measures, on the whole lap, what is
still drawn rather than photographed, and does the largest of it that an earlier round did not try and reject.
Sheets and audit renders (private): `work/photo_textures/audit5/`, `work/photo_textures/sheets5/`.

### Audit (lap 0.40.20 backup, offline, `--triple --res 1280x720 --height 0.9 --depth-grid 8`; share of the screen)

20 stations over the 12 sections: 395, 2,250, 5,400, 7,560, 9,590, 13,500, 17,000, 20,500, 23,300, 27,450, 30,700,
33,300, 35,880, 38,140, 42,040, 46,170, 50,800, 54,250, 57,500, 59,700. "Photo" = the grain is a CC0 scan or photo (the
round named); "drawn" = our own drawing (some stamp CC0 single-leaf scans inside drawn shapes); "part" = some cells or
layers of the map photographed.

| Material | Mean | Within 15 m | Highest at | Made from (0.40.20) |
| --- | --- | --- | --- | --- |
| sky | 15.3 % | | | out of scope |
| road tarmacs, paint, mouths (all) | ~22.9 % | | | out of scope (road surface and paint, untouched) |
| veg_crowns (tree crowns) | **8.35 %** | 1.82 % | 36.1 (2,250), 23.4 (13,500) | **drawn**: leaf-scan composition; photo fill tried in rounds 2 and 3 and left off |
| hedge | 7.78 % | 7.29 % | 31.7 (33,300) | photo (round 2 face, round 3 masses) |
| hedge_edge | 4.49 % | 4.20 % | 23.3 (5,400) | photo (round 2 fill) |
| stone_wall | 4.15 % | 3.72 % | 18.7 (23,300) | photo (rock_wall_05; round 1 colour) |
| bld_render | 3.85 % | 1.54 % | 26.8 (38,140) | photo (round 1; T-115 round 2 weathering) |
| field | 2.81 % | 0.95 % | 16.1 (35,880) | photo grain (Grass001); drawn macro (round 3 tufts) |
| veg_clusters | 2.71 % | 0.33 % | 10.5 (13,500) | photo (round 2 fill) |
| veg_hedge (hedgerow plant cards) | **2.61 %** | **2.36 %** | 12.1 (57,500), 9.3 (20,500) | **drawn** (blob-leaf sprigs, flat gorse): **this round** |
| moor_grass, moor_verge, scrub, moor_bank | 2.27, 1.96, 0.52, 0.41 % | | 13.9 (54,250) | photo (T-114); verges now T-127 (far lane) |
| pavement | 1.98 % | 1.85 % | 6.4 (7,560) | photo (round 1) |
| bank (sod banks) | 1.79 % | 1.72 % | 18.5 (59,700) | photo grain (Grass004 + rock_wall_05 blend); see "Left off" |
| veg_shrubs | **1.74 %** | 1.54 % | 12.5 (59,700) | **part**: cells 10-15 round 3; gorse 0-3 **this round**; heather, bracken, grass drawn |
| woodland | 1.66 % | 1.03 % | 8.9 (27,450) | photo (round 1) |
| air_fence_blue | 1.39 % | 1.32 % | 15.1 (42,040), 11.3 (395) | **drawn** (generated `vinyl_soft`) |
| bld_wall | 1.25 % | 0.48 % | 8.4 (395) | part (drawn atlas cells, T-115 round 2 scan grain) |
| kerb, kerb_paint_* | 0.90, 0.61 % | | | photo (rounds 1, 2) |
| veg_moor | 0.73 % | 0.65 % | 8.3 (17,000) | part (T-114) |
| tree bark (smooth, rough) | 0.67, 0.48 % | | | photo |
| fence, fence_wire | 0.65, 0.15 % | | 12.9 (27,450) | photo (round 4) |
| bld_window | 0.59 % | | | photo (T-115) |
| far_treeline | 0.34 % | 0 | | drawn (far lane) |
| barrier_yellow, carpark, race_pad, bld_brick_buff | 0.27-0.32 % each | | | drawn (generated metal, tarmac, pads, brick) |
| everything else | under 0.25 % each | | | |

**Headline.** The non-road, non-sky screen is 61.8 % of the view. Of it, **70.0 % is photographed**, 6.3 % part and
23.8 % drawn (within 15 m: 76.5 % photographed, 7.2 % part, 16.4 % drawn). After this round's two items: 70.0 %
photographed, 10.5 % part, **19.6 % drawn** (within 15 m: 13.3 % part, **10.2 % drawn**). The five largest drawn or part
materials: veg_crowns 8.35 %, veg_hedge 2.61 %, veg_shrubs 1.74 %, air_fence_blue 1.39 %, bld_wall 1.25 %.
The crowns alone are 42 % of what is still drawn; they are the next lever, and not a texture one (below).

### Items (both on)

Neither needs a download: both reuse CC0 photos already committed and credited (round 2's `hedge_photo`, Wikimedia
Commons CC0, author Abraham; T-114's `assets/cc0/plants/gorse`, Wikimedia Commons CC0). Code: `pipeline/textures.py`
`plant_fill` (new; `plantphoto.fill_cell` with the ragged edge off and the drawn alpha written back), one marked hook in
`tree_atlases` and one in the `veg_hedge` branch (composed into its grade callback; `pipeline/hedgeart.py` untouched).

| Switch | What | `on: false` restores |
| --- | --- | --- |
| `photo_hedgerow` | veg_hedge cells 0-3, 8, 9 (hawthorn, hawthorn in blossom, shoot, bramble, the foxglove and campion rosettes) take the hedge photo's leaves under the drawing's masses (`photo_fill`, scale 0.45, keep 16 px; blossom, flowers and stems as drawn); cells 4, 5 (gorse) the gorse photo at the drawn mean colour, contrast 0.8, highlights held to 1.6 x the median (`clip`: the photo's sunlit flower turned into a lime glow at 15 m, 20,500 first render), drawn flowers kept | the drawn atlas (lap 0.40.21) |
| `photo_shrubs_gorse` | veg_shrubs cells 0-3 (gorse, gorse in flower) take the gorse photo the same way | the drawn cells (lap 0.40.21) |

Tried and left drawn (atlas previews `work/photo_textures/r5/atl/`): veg_hedge ivy (13, 14) and nettle (15), whose
stamped CC0 single-leaf scans already read as ivy and nettle and which the beech photo blurred into a generic hedge; the
shrubs' heather (4, 5) from the 13 Dec ling photo, which is mostly bilberry leaves (greener, broad leaves; T-114 rejected
it for the same reason); the shrubs' bracken (6, 7), lime blotches on the fine fronds, no gain.

### Readings (sheets `work/photo_textures/sheets5/sheet_<station>.jpg`: before, after, a 1:1 crop, both films)

- **Atlas at 1:1**: clearly better. Hawthorn, shoot and bramble sprigs show real leaves with light and dark gaps where
  they were flat blobs; the flame-shaped gorse cards show spines and stems where they were an even green fill.
- **In the views the gain is small.** Changed pixels 1.2 % (20,500), 0.9 % (57,500), 0.6 % (59,700), 0.3 % (5,400),
  0.2 % (13,500). At 20,500 R the gorse card at 15 m reads spiny rather than flat; at 59,700 (the Nook) the sprigs on the
  hedge face read a little more leafy; at 57,500 no difference a driver would see. The look of these plants is set by
  their card shapes (the flame-shaped gorse, the crossed cards; QA "palm-like plants" at 15,770 and 56,300), which is the
  edge lane's geometry, not the texture.
- Nothing read worse after the highlight clip. Not judged offline: shimmer at speed (same texel density as before).

### Budgets and proofs

- Texture memory **+0 MB**: veg_hedge 2048 and veg_shrubs 4096, the same sizes and formats (5,592,560 and 22,369,776
  bytes on and off). Repo +0 (no new assets). Draw calls +0, objects +0, triangles +0: no material, mesh or UV change.
- Alpha byte-identical by construction and by test (`tests/test_photo_textures_r5.py`), so `tools/alpha_cost.py` is
  unchanged (the cards' geometry and alpha are the same).
- Switch-off proof on a real texture build (`textures.py lapview5_off --only veg_hedge,veg_crowns,veg_clusters,veg_shrubs`
  on a hard-linked view of lap 0.40.20, both items off): veg_hedge, veg_shrubs, veg_crowns, veg_clusters and their four
  `smc_*_Alba` maps, and every `materials/*.json`, byte-identical to lap 0.40.20. On: only the veg_hedge and veg_shrubs
  maps change.
- Game risk: **texture only** (four DDS; no materials.json or material JSON change, no export of meshes needed beyond
  carrying the new maps). `--only veg_shrubs` alone does not rebuild the tree atlases: include `veg_crowns` (they are
  written together).
- Tests: `tests/test_photo_textures_r5.py` (on after `fences_t122`; off = the config without them; only the plant
  settings change; photos committed, CC0, credited; plant_fill never changes alpha, keeps flowers and the cell mean;
  veg_hedge alpha identical and only the named cells changed; no road material).

### Left off, and why

- **Tree crowns** (veg_crowns, 8.35 %, the largest drawn material): the photo fill was tried in rounds 2 and 3 and read
  no better against the sky; there is no CC0 crown scan on Poly Haven or ambientCG. Not repeated: the crowns' look is
  their card shapes and mass form (edge lane).
- **Sod banks** (bank, 1.79 %, 18.5 % at the Nook): already a CC0 scan blend. The QA review of lap 0.40.20
  (`docs/reviews/qa-lap-v0.40.20.md`, finding 2) calls banks lichen-grey (14,640, 15,770: that is `bank_rock`, Rock030 with
  generated moss, 0.16 % of this audit) or zigzag-striped (59,870, 48,375, 54,640). At 59,700 the render shows the bank as
  a smooth sheet with long diagonal light bands; the stripes look like the bank mesh's UVs or facets, not the grain.
  Not done in the time; brief below. The Mountain banks belong to T-127.
- **Air fences** (air_fence_blue, 1.39 %, in two places): printed vinyl; a CC0 fabric or plastic scan would add only a
  faint weave under the print. No clear gain expected; not tried.
- **bld_wall** atlas cells: one whole cell a face (round 4, "Left off").

### Briefs for other lanes

- **Edge lane** (`pipeline/hedgeart.py`, `pipeline/hedgerow.py`, `pipeline/trees.py` shrub cards): the gorse cards are
  drawn as a flat flame-shaped silhouette (veg_hedge cells 4, 5) and the QA's "palm-like" plants at 15,770 and 56,300 are
  these and the fern cards; a rounded, ragged mound outline (as `plantphoto.fill_cell`'s ragged edge does for veg_moor)
  would read as gorse. That changes alpha and coverage (overdraw), so it is a geometry and alpha matter.
- **Edge lane** (`pipeline/scenery.py` bank faces): the striped bank at 59,700-59,870 R and the flat pale terraces; check
  the bank faces' UV scale and facet normals before any texture change.

### What to judge in the game

The hedgerow sprigs and gorse at 5-20 m (leafy, spiny, not lime), shimmer on the cards at speed.
