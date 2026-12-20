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
