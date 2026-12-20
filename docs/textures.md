# Textures and materials

Every material the build writes is drawn with a real texture set instead of a flat colour.

```
python pipeline/ground_tint.py           # once: Sentinel-2 ground colours -> data/ground_tint.csv (committed)
python pipeline/build_track.py lap       # OBJ with UVs in metres
python pipeline/textures.py lap --preview  # build/lap/textures: DDS maps, materials.json, textures_preview.png
```

On the gaming PC (open internet), optional photo upgrade of the grain textures:

```
python pipeline/textures.py fetch        # CC0 photo sets from Poly Haven / ambientCG -> private/photo_textures
python pipeline/textures.py lap --photo  # same set, photo grain where a photo was fetched
```

`windows/export_gmt.py` reads `build/lap/textures/materials.json`, copies the DDS files to
`Assets/MAPs` and builds each material with the shader and UV layers it names.

## How a surface is made

| Shader | Used for | Stages |
|---|---|---|
| `L2BUMPSPECMAPT0XT1` (two stage) | road, verges, fields, moorland, walls, roofs, pavements | `sBase` macro colour (UV_A, 16-64 m tile) x `sBase1` grain (UV_B, 1-4 m tile), `sSpec` (UV_C, macro scale), `sBump` normal map (UV_D, grain scale) |
| `L2BUMPSPECMAPT0` (bump) | hedges, trees, bales, air fence, barriers, banners, kerbs, signs | one colour map with the grain baked in, normal, spec |
| `L2DIFFUSET0` (plain) | start-light lamps (RDLTx), gantry, gates; the scenery atlases (bld_wall, bld_roof, veg_leaf) | one texture |

Two stages are what stop 60 km of tiling showing: the grain repeats every 2 m, the colour drift every
32-64 m, and the two never line up. The road texture spans the carriageway (u = 0..1 across), so it
carries wheel tracks (two per lane, darker and more polished), grit and dirt at the edges, a centre
joint and cracks; `tarmac_bumpy` adds square repairs and bitumen crack sealing, `tarmac_shaded` moss
and leaf debris at the edges, `tarmac_highgrip` is buff high-friction surfacing.

Colours: ground hues are the median Sentinel-2 colour of each land-cover class within 250 m of the
course (16 May 2025, ten days before the TT; the Mountain's grass is its own "moorland" class),
scaled to rF2 brightness. Walls, roofs and race kit use set colours (`config/materials.yaml`), to be
checked against the onboard films in the game.

Memory: 130 DXT1 files with full mips, about 44 MB of video memory for the whole lap (all shared:
one grain per surface kind, not per stretch).

## Tuning

Everything is in `config/materials.yaml`: colour or Sentinel class + luminance, tile sizes,
generator settings, spec level and power, `albedo_gain` for overall brightness. Rebuild textures
only (30 s) and re-run the export. Tile sizes must divide `settings.period_m` (512 m).

## Trees and wire fences (alpha cut-outs)

Trees are leaf cards, as stock rF2 tracks draw them (`pipeline/trees.py`):
- `veg_crowns`: 3 crossed side-view silhouettes per tree, one atlas cell per species (15: oak, ash,
  ash with dieback, sycamore, beech, copper beech, lime, cherry, hawthorn, Douglas fir, spruce,
  larch, pine, leylandii, cordyline). Drawn at every distance, in the `Trees` objects.
- `veg_clusters`: 6 leaf-cluster cards on each broadleaf crown for volume up close, in `TreesNear`
  objects with LODOut 350 m (optional `rf2: tree_near_lod_out_m` in `config/course.yaml`).
- Budget: 40,000 trees. About 0.7 M triangles in `Trees` across the whole lap, of which roughly
  10-20 k are in view at once. `TreesNear` adds about 0.8 M in total, but only the trees within 350 m draw.
  At about 1/3 of a stock track's foliage overdraw, cut-outs cost far less than alpha blending.
- Every leaf and needle is drawn by our own code: no library texture.
- `fence_wire`: Mountain post-and-wire fences are one cut-out strip with 5 strands and a barbed
  top wire. Posts are every 2.5 m. Since T-116 (20 Dec, `texture_budget.items.photo_fence_posts`) each post is one
  photographed board of `assets/cc0/fence_boards` in the films' weathered grey (was a drawn orange-brown); alpha unchanged.
- `fence` (close-board timber: survey `fence_timber` rows, fences on wall tops, timber staging): since T-116
  (`photo_fence_boards`) the grain `closeboard`, a 2 m tile of 18 vertical feather-edge boards (96-123 mm) laid by
  `tools/board_tile.py` from two CC0 Poly Haven plank scans, colour [104, 94, 82] (was the generated `timber` grain at
  [112, 94, 72]). docs/photo-textures.md "Round 4".
- Cut-out materials: DXT5, ColorKey on, Alpha_Reference 191, and no LinearFilter on the cut-out map.
  Mips keep their alpha coverage so trees don't thin out with distance.
- `scenery.leaf_cards: false` brings back the old solid crowns.

## Shrubs, buildings, walls

- `veg_shrubs`: gorse (with a few late flowers), heather (not yet in bloom in early June) and bracken,
  two drawings each, as 2-3 crossed cut-out cards per clump. They are in the `Shrubs` objects and cost
  fewer triangles than the old domes.
- Buildings use textured families (`styles.FAMILY`): render, pebble-dash, coursed stone, red brick,
  buff brick, profiled cladding, weatherboard, concrete, slate, clay tile, metal roof and flat roof.
  UVs are in metres, so brick courses and slate rows keep their real size on every building. Each look
  (cream, pastel blue, pink...) and each house is tinted by vertex colour from the family's brightest
  colour, so one material covers every paint colour and no two neighbours match exactly. The tint is
  stable per map id. Thatch, copper, glass, doors, signs and chimneys stay as flat atlas colours.
- `bld_window`: a 4 x 2 atlas with white sash, uPVC casement, timber sash, dark modern, cottage
  small-pane and black sash windows, plus two shopfronts. The glass carries a baked reflection of sky
  and trees and some curtains, with spec 0.9. Each house uses one style. Since 13 Dec (village depth pass,
  `config/materials.yaml` `village_depth`, docs/scenery.md "Village depth") each cell but the shopfronts has a
  painted reveal ring, a raised frame, the glass set back with a head and jamb shadow, net curtains in about half,
  and the terrace opposite reflected; its own normal map `n_bld_window.dds` (legacy sBump and the IBL normal) and
  AO. The door atlas `bld_door` the same (`n_bld_door.dds`).
  Since T-115 (20 Dec, `texture_budget.items.photo_windows`, `pipeline/bldphoto.py`) the glass of each style is a crop of
  a CC0 photograph of real glass (reflections, nets, curtains; `assets/cc0/building`), drawn over by the same frames,
  bars, reveal and maps; `photo_doors` gives the door leaves a photographed four-panel door's light and shade in each
  door's own colour; `photo_roofs` lays the slate scan at 8 m (Welsh-slate size). docs/photo-textures.md "Buildings (T-115)".
  Round 2 (`photo_walls_weather`, `photo_trims`): the rendered walls' IBL albedo (`bld_render`, L2IBLSTANDARD) is one
  2048 px map over the 32 m macro tile on UV_A, the grain inside it times a weathering layer (tone drift, repairs, faint
  rain runs from CC0 ambientCG leak decals, `assets/cc0/weathering`); the house keeps its paint by vertex colour. The
  flat `bld_wall` atlas (poles, frames, fascias, sills, surrounds; each quad maps a whole cell, so a cell's top is the
  face's top) keeps its 512 px and its cell colours as the mean, with grime toward each face's foot, a faint line under
  its top and a scan's brightness grain. docs/photo-textures.md "Buildings, round 2".
- Stone walls and sod banks: the height wanders by +-10-20 % over 2-13 m. The sides lean in (a sod
  bank is half as wide on top, stone walls slightly battered), and sod banks are grassed on top
  (`grass_verge`) with a gorse, bracken or heather clump every 3-9 m.

- Branding (`bld_brand`, 13 Dec): one 2048 x 1024 alpha-tested atlas of panels from `config/branding.yaml`
  (`pipeline/branding.py`): the Grandstand tower's RST, Monster Energy and Sure bands, the Quarterbridge's
  OKELL'S / FINE ALES / THE QUARTERBRIDGE, Creg-ny-Baa's gable names, the Bungalow footbridge banner. Logos and
  sources in `assets/branding` (SOURCES.md); a landmark puts a panel on with `image:` (wall texts, gable signs,
  banners) or `images:` (tower bands). About 2.8 MB legacy + 2.8 MB PBR albedo. `enabled: false` there brings the
  block letters back. After changing a panel: `python pipeline/branding.py` (re-renders `assets/branding/panels`).
- Doors (`bld_door`): four-panel doors with a glazed fanlight, letterbox and knob, in 8 colours, one
  per house. Chimneys use the house's wall family, with a cap and 1-3 terracotta or buff pots.
- Hedges: the height wanders like the walls, and a cut-out leafy fringe (`hedge_edge`, 4 m seamless
  strip, in `Shrubs`) breaks the flat top line.
- Any atlas look that has a textured family uses it everywhere (`Layer.look`), so bridge parapets and
  landmark stonework are textured too.
- `python tools/view_budget.py lap` estimates objects and triangles per 180-degree view, to check
  against the triple-screen budget (1,200 objects, 1.5 M triangles, 1 GB textures).

## Bark and tree variety (v12)

- Every 3D trunk is drawn in a real bark texture, one material per bark family, tinted per species by vertex
  colour (pipeline/styles.py FAMILY, config/materials.yaml `tree_bark_*`, generators in pipeline/texgen.py):
  `tree_bark_rough` (oak, ash, lime, hawthorn, spruce, alder, willow, elder: vertical furrows, some moss),
  `tree_bark_smooth` (beech, sycamore, rowan, holly: grey with lichen), `tree_bark_cherry` (horizontal
  lenticels), `tree_bark_birch` (white, dark lenticels and patches), `tree_bark_plates` (pine, Douglas fir,
  Monterey cypress: red-brown plates). UVs in metres, v up the trunk. All drawn by our code.
- Trunks and branches drawn on the leaf cards carry the same bark colours with streaked shading (trees.py
  `_trunk`, `_barkify`).
- Species: 22 (new in v12: horse chestnut, alder, willow, rowan, holly, elder in flower, Monterey cypress).
  Shares per stretch in config/scenery_style.yaml (ESTIMATED).
- Shape variety: the crown atlas `veg_crowns` is now 8 x 4 cells (4096 x 2048, DXT5, about 11 MB with mips):
  the 10 commonest species have a second drawing (older, high-crowned, lopsided), and each tree mixes both
  drawings on its three crossed cards, with card width and height varied per tree.
- Check in the game: bark reads as bark at 2-10 m (not a flat stripe), no visible seam on the 3-sided trunk,
  the second drawings do not look like a different species.

## Hoardings (partner brands)

`config/hoardings.yaml` defines 18 slots:
- House brands: slots 01-04 and 18, using Chris's own artwork.
- Partner brands, from the approved logos Chris supplied on 2026-12-08: Monster Energy (two boards),
  RST, Arai, Sure, Honda, Milwaukee, Motul, Sena, RL360, Opul, Metzeler and PE.
- Brands named earlier without a logo (Alpinestars, BMW Motorrad, Continental, Dunlop) get a slot
  when their logo arrives.

Partner logos and the boards made from them are never committed to this public repo:
- Logos: `private/brand_logos/` or the project's shared `brand_logos` folder.
- Boards: `private/hoardings/`.

`pipeline/adverts.py` places the boards. Hotspots are the Grandstand, Bray Hill, Ballaugh, Parliament
Square, the Bungalow, Creg-ny-Baa and every named TV camera corner (`config/cameras.yaml`). Within
450 m of a hotspot, house brands are weighted x3 and every air fence and bridge is dressed.

| Carrier | Boards | Share printed |
|---|---|---|
| Banner runs | one board per ~12 m | all |
| Air fences / tyre barriers | `af_ad_NN` | 50 %, 95 % at hotspots |
| Bridge parapets | banners on the road side | 60 %, all at hotspots |
| Footbridge side panels | one board per ~6 m | all |
| Grandstand fascia and front rail | one board per ~8 m | all |

Sim Centre building (v12): the map's "The Sim Centre - Isle of Man" point sits inside the white industrial
unit at the Union Mills industrial estate mouth (station 4,194, left, 16 m from the centre line).
config/landmarks.yaml gives it a `brand:` style key: slot ad_02 painted as a sign (4:1, `sign_h_m` tall) on
the wall facing the road and the wall facing oncoming cars (scenery.py `_brand_signs`). Any landmark can use it.
House boards 03 (The People's Bike) and 04 (3LEGS4WHEELS Formula 1 Podcast) use Chris's logos from
assets/hoardings/source.

## What only the game can confirm

- The add-on builds `L2BUMPSPECMAPT0XT1` / `L2BUMPSPECMAPT0` headless (`rF2_Nodes_Stuff.CreateNodeTree`).
  If not, the export prints `TEX ... plain shader instead` and those materials fall back to their
  colour map on `L2DIFFUSET0` (still textured, no grain or normal map).
- Two-stage blending is a plain multiply (base x grain); grain is stored at mean 0.75 to leave headroom.
- Normal map green channel direction (DirectX convention assumed): if bumps look lit from below, flip.
- Cut-outs: trees and wire fences show holes, not black or white boxes (export sets ColorKey,
  Alpha_Reference 191, mat.CarBody). If they draw as solid cards, check that ColorKey survived the export.
- Brightness against the stock tracks (target 65-80 for grass and ordinary surfaces).
- Real Road: the race surface uses the two-stage shader, not the Real Road road shader (`L2IBLROAD`).
  Rubbering and wet sheen stay as rF2 draws them on any shader; moving to the road shader needs a
  ModDev Material Editor JSON, a later step.

## Look pass, stream C (v16r, 11-12 Dec 2026)

Chris on v16q: "a game from 1997", "budget polygonal bushes that look like they belong on a gameboy", "the tarmac
grain repeats very quickly". Capture review: `docs/reviews/run-v16q-captures.md` items 2, 3, 4, 10, 15.

- **Foliage from scanned leaves** (`pipeline/leafart.py`). Crowns, leaf clusters, shrubs, the hedge face and the
  hedge fringe are composed from single-leaf scans (ambientCG LeafSet, CC0) stamped at real size in depth layers:
  dark leaves deep in the crown, lit leaves on the outside of each bough, sky between the boughs, low boughs
  hanging under the crown. v16q drew flat ovals 20 to 30 cm across in three greens. `settings.leaf_art: false`
  brings the old drawing back. Without the scans (the cloud) a drawn leaf is stamped the same way.
  Fetch: `python pipeline/textures.py fetch --only leaves` (to `private/photo_textures/leaves`; a copy fetched by
  the look worktree is in `work/look/leafsets`, which the build also reads).
- **Tree form v2** (`leafart.crown_v2`, `pine_v2`, `settings.tree_form_v2`, 15 Dec): broadleaf crowns drawn from a
  branch skeleton per species with leaf masses, sky windows and a crown-scale occlusion; Scots pine with flat plates on
  a red-topped stem; clusters with lobed outlines and leaf-edged windows. Same files (`veg_crowns`, `veg_clusters` and
  their `smc_*_Alba` PBR copies), rebuilt by the texture step (`textures.py <section>`); details in docs/scenery.md
  "Tree form v2".
- **Hedges** (`scenery.py _wall`): held to `scenery.hedge_max_m` (2.6 m; the height lost comes back as hedgerow
  trees every 7 to 16 m, `hedge_tall_tree_every_m`), ends rounded down over 1.4 m (`hedge_round_ends`), fringe
  strip 8 m x 1.0 m (was 4 m x 0.65 m). Estimated shapes: check against the films. Not done: hedges that pass
  through a building wall.
- **Hedge face** (13 Dec, `details.hedge` gen `hedge_mass`, `leafart.hedge_mass`): boughs 0.2-0.6 m across in three
  depth layers over a dark interior that shows through the gaps, lighter yellower tips on the front boughs, and a
  normal map from the bough domes (up to 0.33 m), on a 4 m tile at 512 px/m. The old face (`leaf_mass`) varied only
  at leaf scale, so past ~20 m the mips made it one flat green and the hedge read as a planed slab (hedge stream,
  Kerrowmoar 32,960 R, 2023 669.5 s). Measured: luminance p10/50/90 at 0.12 m 64/81/101 against the film's 47/79/106
  (the film's includes its lighting); mean linear Y of the map 0.085 (Loch foliage 0.083; the fringe calibrated to
  the same). Cost: +10.5 MB (colour, spec 2048 instead of 1024; normal 2048). Back to the old face: the commented
  `leaf_mass` line above it in `config/materials.yaml`. Knobs: `args` of `details.hedge` (`bough_m`, `layers`,
  `gap`, `tips`, `dome_m`). `tools/render_offline.py` lights the legacy bump maps in the offline renders (default since 13 Dec; `--no-normals` for the old look).
- **Stone and banks**: `stone` is a coursed flat-stone wall (Poly Haven rock_wall_05), `stonework` mortared slate
  courses (castle_wall_slates), `sod` earth-and-grass turf (grass_ground), `moor` rough grass (sparse_grass),
  `forest` a dark woodland floor (mud_forest), `slate` even grey slates (roof_slates_03). `photo_detail` takes the
  folder that holds the first asset listed in `photo:`; sets fetched by the look worktree are in
  `work/look/photo_textures`. To put them in `private/`: `python pipeline/textures.py fetch`.
- **Tarmac**: the 512 m wear macro is back on the PBR road as the overlay map (`pbr.road.maps`), which stock
  uses the same way (Loch Drummond ROADA_WET: overlay on, map centred on mid-grey: measured, not copied). The
  grain tile holds nothing coarser than 15 cm (`details.tarmac.even_m`); its mean colour and chip contrast are
  unchanged (std 0.2899 -> 0.2897). Grip, paint and line are untouched. **Not yet seen in the game.**
- **Fresh tarmac** (`tarmac_fresh`, macro `kind: fresh`; 12 Dec, review-v16t 4.1): the fresh test stretch (Ramsey
  Hairpin to Waterworks, 39,340-39,860) carries no resurfacing runs, overbands, joints, cracks or oil in its 512 m wear
  macro, only faint wheel tracks and edge grime (the other tarmacs: see Wear layer below). Each end of a
  `tarmac_fresh` stretch gets a sealed transverse joint across the road (`road_age.fresh_joint_m` 0.25 m, `age_seal`;
  item `joint_seal_across` in `road_age_items.csv`). SEEN: such joints in the films; ESTIMATED: width, square across.
- **Wear layer** (12 Dec, Chris approved; review-v16t 4.2): the 512 m overlay no longer paints resurfacing runs,
  transverse joints and cracks every ~110 m on every road. Every tarmac draws `kind: plain` (wheel tracks, edge
  grime, ragged margin). In the patched zones (`config/track.yaml wear_layer`: built-up stretches from
  `pav_area` inside the `data/scenery_style.csv` stretches whose built form is village, town or suburban, Glencrutchery Road from `road_age.seal_zones_m`, the `patched` rows of `data/road_resurfaced.csv`)
  each surface is swapped for its `*_patched` twin (`kind: patched`: repairs about 50 per km, crack sealing, a
  sealed centre joint on some runs; still no transverse joints). A twin shares its surface's maps (`maps_of`) and
  grip group; it adds only its `_Ova` (0.17 MB). Resurfacing joints are drawn only by RoadAge at the ends of
  film-seen fresh tarmac. `build_info.yaml wear_layer` gives the patched metres per surface.
  Note (offline renders, 12 Dec): the two pale rectangles at Cronk y Voddy 16,780 in review-v16t stay with the
  overlay changed and go when the render's sun casts no shadow: they are sunlit gaps between the shadows of the
  flat-topped hedges in `render_offline` (sun 28 deg, SW), not the overlay. The overlay itself is subtle offline.
- **Colour**: brick, buff brick, clay tile and pebble-dash less saturated (estimated; no film value measured).

## CC0 scanned sets (13 Dec 2026, photo-realism phase 1)

Chris, 13 Dec: source high-quality textures instead of the generated ones. Scanned CC0 PBR sets from Poly Haven and
ambientCG, processed by `tools/cc0_import.py` and **committed** under `assets/cc0/<set>/` (18 MB in git; the cloud and
the PC now build the same thing, where the older `photo:` grain lives only in `private/` on the PC). Credits:
`assets/cc0/CREDITS.md`. Switch: `config/materials.yaml` `cc0` (`enabled: false` for all, `enabled: false` on a line
for one detail, or `python pipeline/textures.py <section> --no-cc0`); without a set the photo grain or the generator is
used as before. Order: CC0 set, then the private photo grain, then `pipeline/texgen.py`.
Wikimedia Commons files are also a source when the file's own page says CC0 or public domain (T-113 round 2, 20 Dec
2026: the beech hedge face `hedge_photo`, quilted into a seamless tile by `tools/photo_tile.py`); never CC-BY or CC-BY-SA.
The same photo fills the leaf atlases' leaves through `textures.photo_fill` (alpha untouched): `docs/photo-textures.md`.

How a set is used (`pipeline/textures.py` `cc0_detail`): the scan's colour map is normalised to mean 1 and made
**brightness only** (`chroma: 0`, evaluation-20261213: colour belongs to the macro and vertex colour), so every material
keeps its own film-calibrated `colour`/`tint`; the scan brings structure, relief (its normal map), roughness and AO.
Half the scan's AO is baked into the grain (the legacy shader has no AO slot); the rest goes to the IBL `_Aos` map
(`materials_json.GRAIN_AO`). `retile: 2` makes a 2x larger tile from shifted copies of a stochastic scan (grass, rock)
under smooth variance-preserving weights, so it does not repeat every 2 m; walls are never retiled (stones would ghost),
`even_m` flattens their coarse tone blotches instead. The road surface and paint (`tarmac`, `paint`) are refused.

Inventory and ranking (rough screen share of opaque non-road surfaces, pilot 2.8-7.8 km, rider cameras every 50 m,
no occlusion: `work/cc0/scripts/coverage.py`; Mountain 44.5-47.5 km: moor ground ~34 % of everything in view):
hedge 17 %, rendered houses 16 %, fields 14 %, lawns 11 %, rough bark 7 %, stone walls 5 %, building stone 5 %, smooth
bark 4 %, pebble-dash 4 %, slate roofs 3 %, clay tile, banks, hardstanding, cladding 2 % each. Hedges (leaf scans) and
the moor are other streams' work; concrete is shared with the kerb (protected), so it stays.

| Detail (materials) | Set (library) | Tile | Size | Why (films, 2023 onboard) |
| --- | --- | --- | --- | --- |
| `stone` (stone_wall) | rock_wall_05 (Poly Haven) | 2 m | 2048 | dry slate walls of thin flat courses, dark joints (f_0036, f_0374) |
| `stonework` (bld_stone) | castle_wall_slates (Poly Haven) | 2 m | 1024 | grey slate rubble in pale lime mortar |
| `render` (bld_render, wall_house, wall_white) | white_stucco_02 (Poly Haven) | 2 m | 1024 | white roughcast (f_0118, f_0374); was a 4 m blotch pattern |
| `slate` (bld_slate, roof_slate) | roof_slates_03 (Poly Haven) | 4 m | 1024 | even grey slates (f_0374) |
| `pasture` (field, grass_terrain), `lawn` | Grass001 (ambientCG) | 4 m retiled / 2 m | 1024 | fields and lawns |
| `verge`, `sod` (grass_verge, bank) | Grass004 (ambientCG) | 4 m retiled | 2048 | long verge and bank grass with dead blades |
| `bark` (tree_bark_rough, tree_trunk) | bark_brown_02 (Poly Haven) | 1 m | 1024 | furrowed oak/ash bark with moss (chroma 0.4: bump, no macro) |
| `rockface` (rock) | Rock030 (ambientCG) | 4 m retiled | 2048 | broken grey-brown rock in cuttings (Glen Helen 14.5 km) |

SEEN: the kinds of surface in the films. ESTIMATED: scale (tile from the scans' real size, +-20 %), contrast, AO share.
Memory: pilot texture set 308.6 -> 333.6 MB (+25 MB, measured; the grains are shared lap-wide, so the lap rises by about
the same, ~516 -> ~545 MB of the 1 GB budget). No objects or triangles added.
Offline renders (`tools/render_offline.py`, before = `--no-cc0`; out/cc0, not committed): rendered houses lose the 4 m
blotch tiling and show a fine roughcast; building stone reads as grey slate with mortar; walls, verges similar at that
distance (the renderer draws no normal maps, so most of the gain, relief, shows only in the game).

Not from CC0 (gaps), and how to get them: heather and bilberry in leaf, gorse in bloom, bracken, rush clumps and Manx
moor tussock (no scanned CC0 set is close; the moor-ground stream paints them; cards from CC0 single-plant photos
or Chris's own square-on photos, `## Optional: photos` above); Manx sod bank with its stone face showing through turf;
whitewashed rubble walls (paint over stone); Manx slate hedges ("hedges" of turf on slate); fuchsia hedges in flower.
Next: smooth bark (beech), pebble-dash, clay tile, cladding, timber and gravel sets; BC5 normals (`bc5_normals`) to
keep the scans' relief; a game check of the relief at 2-10 m.

## CC0 re-texture phase 2 (13 Dec 2026, for 0.18.0)

Approved by Chris on 13 Dec. Same method as phase 1: brightness-only grain, film-calibrated colours unchanged, one line
per detail under `config/materials.yaml` `cc0` (`enabled: false` on a line = the generator again), credits in
`assets/cc0/CREDITS.md` (`python -I tools/cc0_import.py credits` rewrites it from every `source.json`).

**A. More scanned sets** (chosen against the 2023 onboard: pebble-dash and tile roofs in Union Mills and Kirk Michael,
sheds and farm units, timber sheds, gravel yards):

| Detail (materials) | Set (library) | Tile, size |
| --- | --- | --- |
| `bark_smooth` (tree_bark_smooth: beech, sycamore, rowan, holly) | chinese_hackberry_bark (Poly Haven): smooth grey bark with lichen | 2 m, 1024 |
| `pebbledash` (bld_pebbledash) | pebble_cemented_floor (Poly Haven): small stones set in cement | 2 m, 1024 |
| `rooftile` (bld_tile) | roof_tiles (Poly Haven): rows of small tiles | 2 m, 1024 |
| `cladding` (bld_cladding, bld_metalroof) | CorrugatedSteel006A (ambientCG): box profile, vertical ribs | 4 m (ESTIMATED: 16 ribs), 1024 |
| `boards` (bld_timber) | WoodSiding008 (ambientCG): horizontal weatherboard | 4 m (ESTIMATED), 1024 |
| `closeboard` (fence; T-116, 20 Dec) | fence_boards: boards cut from brown_planks_03 and wood_planks_grey (Poly Haven), laid at 100-130 mm by `tools/board_tile.py` | 2 m, 1024 |
| `gravel` (roof_flat, bld_flatroof, far_town) | gravel_floor_02 (Poly Haven) | 2 m, 1024 |
| `yard` (hardstanding; new detail, was `concrete`, which the protected kerb shares) | granular_concrete (Poly Haven) | 2 m, 1024 |

**C. Surfaces with no CC0 photo found** (Wikimedia Commons searched for Cornish/sod hedges and whitewashed rubble: no
usable CC0 file), made from two CC0 scans instead:
- `sod` (bank): Grass004 with **rock_wall_05 showing through in patches** (`mix`, 15 % of the bank, patches ~0.8 m).
  SEEN: Manx sod banks show their slate face through the turf. ESTIMATED: share and patch size.
- `whitewash` (wall_white; new detail, was the house `render` grain): castle_wall_slates under **whitewash** (`paint`:
  the paint hides 88 % of the stone's own tone, joints and relief stay, 4 % flaked to bare stone). ESTIMATED levels.
- Fuchsia hedge: a CC0 photo exists (Commons "Fuchsia Magellanica Purranque.JPG"), but the hedge face is one shared
  leaf-mass texture (`hedge`, another stream's work) with no per-stretch species: a fuchsia hedge needs a hedge-species
  key in the survey and its own material first. Not done.

**C. Moor plant cards from CC0 photos** (`cc0.moor_photo`, `pipeline/plantphoto.py`; **default off**: the drawn atlas
stays). No CC0 photo of these plants has a clean cut-out, so each card keeps the drawn silhouette and takes its texture
from a frame-filling Wikimedia Commons CC0 photo: heather (ling with bilberry), gorse (spiny, a few flowers), bracken
green, bracken dead (russet, its own hue toned to 0.55 saturation). Colour is scaled to the drawn cell's mean, which was
set against the film, so the moor's colour does not move; mounds get a ragged top edge cut from the photo's own gaps.
Alpha test as before (alpha_ref 191). Same atlas, size and UVs: 0 MB, no geometry change. Compare: set
`moor_photo.enabled: true`, `python pipeline/textures.py <section> --only veg_moor`.

**B. BC5 normal maps** (`pbr.scenery.bc5_normals`, already in the pipeline; **left off**). Evidence: stock Loch Drummond
stores its IBL `_NM` maps as BC5 (seen, docs/pbr-materials.md), so the IBL shaders read BC5; and our encoder keeps a
scan's normal to 2.8 of 255 levels in X and Y, against 22.7 for the DXT1 `n_` maps (tests/test_cc0.py, stone scan,
decoded). Not yet seen in the game: our channel order and Z rebuild. It only affects materials on the IBL shaders; of the
scanned grains only `render` (bld_render) is on IBL until `vcol_group` is turned on. Chris's test: set
`bc5_normals: true`, rebuild `--only smc_`, look at a rendered house wall at 2-5 m in low sun: roughcast relief crisper
and lit from the sun's side = keep; flat, inverted or blotchy = off.

Measured (section texture builds, no-CC0 -> phase 1+2): pilot 340.7 -> 374.2 MB, of which phase 2 ~+8.5 MB (bark,
pebble-dash, cladding, boards, whitewash at 1024 instead of 512; rooftile, gravel, yard the same size as the generators
they replace); lap estimate +10 MB with the new `yard` grain. No objects or triangles. Renders: out/cc0_p2 (not
committed). Rendered and pebble-dash houses lose the 2-4 m blotches (fine roughcast and pebbles); stone walls coursed.
Kirk Michael 343.9 -> 377.4 MB; Mountain 45-53 km 377.5 MB with either moor atlas (photo atlas +0 MB). Worst view
unchanged by texture work: Kirk Michael 446 objects / 534 k triangles, Mountain 173 objects / 260 k triangles.

## Mountain look v2 (13 Dec 2026)

- **Moor mosaic** (`details`-free macro `gen: moor_mosaic`, `texgen.macro_moor_mosaic`): one 4096 px map over the
  256 m tile shared by `scrub`, `moor_grass`, `moor_bank`, `moor_verge` (`maps_of: scrub`; `textures.py` makes and
  writes a shared ground macro once and deletes the old per-material copies). Macro `size:` sets one macro's own
  resolution. +15.8 MB against the four 1024 copies.
- **Luminance-only grain** (`details.<name>.luma_only: true`): the grain keeps brightness and drops the photo's chroma.
  On `moor` only.
- **Moor plants** (`veg_moor`, `pipeline/moorart.py`): 2048 px cut-out atlas, twelve 512 px plant cells (tussock x3,
  rush x2, heather x3, bracken x2, gorse, bilberry) and two 2048 x 256 long-grass strips that tile along their length
  (the verge fringe). Every blade and twig drawn by our code. Legacy shader (vertex colour: ground tint, dark feet);
  DXT5, alpha_ref 191. +5.6 MB.

## Hedgerow plants (14 Dec 2026, near-field foliage)

- **`veg_hedge`** (`pipeline/hedgeart.py`, placed by `pipeline/hedgerow.py`, docs/scenery.md "Near-field hedgerow
  foliage"): 2048 px cut-out atlas, sixteen 512 px cells: hawthorn sprig, hawthorn in May blossom, whippy shoot, bramble
  cane, gorse in flower and dark, male fern, hart's-tongue fern, foxglove, red campion, cow parsley, long grass x2 (the
  second with buff heads and a dock leaf), ivy trailing and ivy mat, nettle and dock. Stems, fronds, flowers, ivy leaves
  and grass blades drawn by our code; the hawthorn, shoot, bramble, campion, nettle and foxglove leaves stamped from the
  CC0 ambientCG LeafSet scans (`pipeline/leafart.py`; a drawn leaf when the scans are missing). Legacy shader as
  `veg_moor` (vertex colour: tint, darkened feet), DXT5, alpha_ref 191. About +5.6 MB.
- **How to build it:** it is made with every other texture by the full texture step of a build
  (`python pipeline/textures.py <section>` after `build_track.py <section>`; the material appears in the build's
  `.mtl` when `scenery.near_tufts.enabled`). For an offline render of a section build without that step:
  `python pipeline/hedgeart.py <dir> --png` writes `veg_hedge.dds`, `s_leaf.dds`, a `materials.json` with its entry and a
  preview PNG into `<dir>`; pass `--textures <dir>,out/backup/build_lap_vX.Y.Z/textures` to `tools/render_offline.py`.

## White paint (13 Dec 2026, for 0.20.0; capture review 0.19.2 WP3)

White render and whitewash read grey in the game on 44 captures. Switch: `settings.white_paint` in
`config/materials.yaml` (`enabled: false` = as 0.19.2). Shared materials changed lap-wide: `bld_render` (every
rendered house and landmark, the `render_*` and pastel looks) and `wall_white` (whitewashed walls and parapets).

**Measured** (Chris's 0.19.2 captures, HDR off, the scenery on the legacy shaders; 2023 onboard at the same
stations; linear luminance against the sunlit road in the same frame):

| Place | Game | Film |
| --- | --- | --- |
| Kate's Cottage c029_009 / 1127 s, both walls in shade | sRGB 80, 97, 98; 0.64 of the road | 119-151, 138-162, 163-179; 0.8-1.1 of the road |
| Kirk Michael c013_029 / 489 s, fronts in shade | 60-100 (blue-grey) | near white |
| Ballacraine c009_021, front in sun | 172-183; 2.2x the road | white |

So sunlit white is about right; the faces turned from the sun are what goes grey. Causes, by size:

1. **Legacy ambient on shaded faces.** The game's sky term alone lights them: there is no bounce from the sunlit road
   and ground. `Ambient_Color` is already 1 in every GMT material and cannot go higher.
2. **The albedo chain.** `bld_render` 236 x `render_white` 0.97 x the per-house paint-age shade 0.86-1.0
   (`scenery._building`) comes to about 205 sRGB. `wall_white` 214 x its vcol drift (mean 0.90) comes to about 193.
   The road is 186.

**Ruled out:**

- texture mips: the grain keeps mean 127 at every level;
- dirt overlays: none on these materials;
- contact darkening: it covers only the bottom 1.2 m.

Some houses the films show white are styled `pebbledash_grey` or `stone_manx`, for example 29 of 98 in Ramsey. That is a
survey and style choice, not a material fault: see `film_buildings`.

**Fix (all ESTIMATED until seen in the game):**

- `colour`: `bld_render` 250 and `wall_white` 242 while the switch is on. The other looks of the family keep their
  albedo: their tint is scaled by old / new colour (`styles.family_of`).
- `looks`: `render_white` albedo 0.97 (was 0.89 after the tint).
- `house_shade` 0.3: white looks keep 30 % of the per-house darkening (`styles.paint_house`).
- `vcol: {wall_white: 0}`: no darkening drift.
- `fill` 0.18: the legacy material's emissive colour (`materials.json` `emissive`, written as GMT `Emit_Color` by
  `windows/export_gmt.py`) stands in for the missing bounce light. Its size: a shaded white wall should read about
  the sunlit road (film 0.8-1.1), and a wall facing the sun should stay under clipping (film 240-250).
  - It lifts every look of `bld_render`, including cream, pastels and lilac (Ballacraine).
  - Unproven: whether `L2BUMPSPECMAPT0XT1` honours `Emit_Color`.
  - If the white walls glow or the coloured houses look washed out, lower `fill` (0 = off) and re-export the GMTs.
- `tools/render_offline.py` draws `emissive` as Blender emission at 1.3 x fill (approximate).
- Rendering a section build that has no texture build of its own: `tools/render_offline.py ... --textures
  out/backup/build_lap_vX.Y.Z/textures` (the road's PBR JSONs live in `materials/` beside `textures/`; borrowing only
  `textures/` rendered the road near white). docs/offline-render.md, "Rendering a section build".

The fill needs a GMT export (`build_mod.py`, not `--skip-gmt`). The colours need the scenery rebuilt and
`textures.py`.

## Race-day ageing and camp kit (13 Dec 2026, for 0.20.0)

Chris, 0.19.2 lap: the barriers, pole pads and hoardings "look too perfect", and the camper vans, tents, motorbikes and
toilets need better models and textures. All of it is on the **legacy shaders** (the scenery IBL materials are off):
the wear lives in the colour maps.

- **Ageing** (`pipeline/wear.py`; `config/materials.yaml` `ageing`, each part switches alone, `enabled: false` = 0.19.2).
  Layers: sun fade (stronger high up), blotchy grime, rain runs from the top seam, road film over the bottom 30-50 cm with
  a ragged top and a caked 10 cm foot, spray speckle to about 0.7 m, black tyre and footrest smears low down, scratches,
  crease shading and a crease normal map; dirt is matt in the specular map. Calibrated by eye against the 2023 slow lap
  and Hickman onboard (sheets `03_Quarterbridge`, `04_Braddan_Bridge`): SEEN where the dirt sits and its colour,
  ESTIMATED every amount.
  - `barriers`: `air_fence*`, `board_*`: one 16 m x full-height map each (4096 x 512, specular and normal 1024 x 128).
    `street_furniture.air_fence` / `sheeted_barrier` now always give UVs (u metres along from a place-dependent start,
    v foot to top); the OBJ writer uses them only for these materials while ageing is on.
  - `pads`: pole pads and the red-and-white foam blocks move from flat atlas colours to one atlas material `race_pad`
    (2048 x 1024: four worn red and four white 2.7 m blocks, eight 1.6 m pads in red, blue, banded, white, black), the
    cell picked by place so neighbours differ. Soft on impact like the air fences (Chris, 13 Dec card): `config/surfaces.yaml` `soft_pads` moves `race_pad` to the `air_fence` surface (stock `twal`), so each chunk's pads and blocks join its `CollSolid_<chunk>_air_fence` object; the pole, lamp column or wall inside stays its own hard object. Off: `race_pad` stays in `wall`. Pads with ageing off use shared sign colours and stay hard.
  - `hoardings`: `textures.advert` wears each print (fade, lifted blacks, slack between ties, stains, run marks, a
    dirty foot) from the art in `private/hoardings` at texture time; two differently worn prints per 8 m map.
- **Camp kit** (`pipeline/camp_kit.py`; `config/crowds.yaml` `camp_kit`): one opaque 2048 x 2048 atlas `camp_kit`, our
  own drawings: camper and motorhome sides in four plain liveries (white, cream, white with blue, silver; no brands),
  their fronts and backs; dome, tunnel and bell tent fabric (seams, pole sleeves, doors, guy lines drawn on, dirty
  hems; coloured by vertex colour); toilet side, door and roof (moulded ribs, vents, no logos). Motorbikes stay in the
  crowd cut-out atlas, drawn afresh (`camp_kit.draw_bike`), with a solid tank-and-seat box and bars.

## Texture memory: IBL albedo formats (15 Dec 2026)

0.32.0's textures rose 1,711 -> 2,186 MB (review-v0.32.0 section 4); 410 MB of it are the IBL maps written beside the
legacy ones for `windows/ibl_switch.py --legacy`. Counted on `out/backup/build_lap_v0.32.0/textures` (COMPUTED):

| Maps | Format | Count | MB | As BC1 |
| --- | --- | --- | --- | --- |
| Opaque albedo `smc_*_Alb` (all referenced by a JSON) | BC3 sRGB (DXGI 78), alpha 1 | 70 | 371.7 | 185.8 |
| of which `smc_stone_wall_Alb`, `smc_wall_moor_Alb` | 8,192 px | 2 | 170.6 | 85.3 |
| Cut-out albedo `smc_*_Alba` (leaf atlases, banner...) | BC3 sRGB, alpha = cut-out | 5 | 93.3 | keeps alpha |
| Road `smc_*_Albr` | BC3 sRGB, alpha = roughness | 8 | 42.7 | keeps alpha |
| Stale `smc_air_fence*_Alb`, `smc_board_*_Alb` | BC1 sRGB (DXGI 72), no JSON names them | 6 | 1.0 | left from before 13 Dec |

Why the opaque albedos are BC3 and not BC1 (verified 15 Dec from the history): BC1 with the sRGB mark is DXGI 72, the
format every scenery albedo had when 0.18.0 and 0.19.1 died loading their first scenery IBL material (c3bb119; docs/
lighting-test.md section 1: no loose DDS in the rF2 folder uses DXGI 72). The fix wrote them as the road's BC3 sRGB
(DXGI 78), the one albedo format seen to load, at alpha 1. The only BC1 the game is known to load is plain DXT1 FourCC
(our legacy maps; 9 of Loch Drummond's 177 albedos, e.g. MarshHut_Alb, Props_Main_Alb, Barriers_Concwall_Alba). A
FourCC header has no colour-space mark; stock marks its colour maps sRGB and its data maps linear in the file
(review-v16a 2.1 a), so the game may read a FourCC albedo as linear: sRGB 92 drawn as 0.36 where 0.11 is meant, pale.
Nobody has seen it either way (the road's plain-vs-sRGB A/B, v16e, was never driven).

So "BC1, keeping sRGB" is not on offer: the sRGB BC1 is the crash suspect, the loadable BC1 drops the mark. Switches
(`config/materials.yaml pbr.scenery`): `albedo_format: dxt1` writes all 70 as DXT1 FourCC (-185.8 MB; stock slot
padding and the JSONs are unchanged, only the DDS); `albedo_dxt1: [names]` writes only those, for a one-material
check in the game (e.g. `[stone_wall]`, -42.7 MB: the moor and stone walls side by side, same colour = safe to switch
all). Default bc3_srgb and [] (as 0.32.0) until that check. Either needs the `smc_` maps rebuilt (`textures.py lap
--only smc_`) and `build_mod.py --skip-gmt`. Whether the legacy maps are resident beside the IBL ones (the GMTs name
them; the game draws the JSON's) is for the lighting test's VRAM reading; if they are not, the IBL set is the only
one costing VRAM.

## Faces pass (15 Dec 2026, review-v0.33.0 findings 3 and 4)

Three `texture_budget.items` in config/materials.yaml, each on, off = as 0.33.0. Geometry switches of the same pass are
in docs/scenery.md "Faces pass". Same map sizes except where said; no new alpha (all opaque two-stage materials).

**Mountain cut-bank tussocks** (`moor_face_v2`). CAUSE: the 0.33.0 grain `moor_face` drew each 8-24 cm blade as 10
samples along an 80-240 px line, so the blades came out as dotted lines: at 3-15 m a fine speckle over soft blotches,
smooth sand (SEEN in the decoded d_moor_face, and the 0.33.0 renders at 46,550, 52,640, 53,600 L); the macro's detail
was also lost in the 512 px overlay. SEEN (2023 onboard 967-1126 s, 46,500-54,570): grass tussocks and heather clumps,
blades falling down the face, dark shoots, shaded gaps; no gravel. Now:
- grain `details.moor_tussock` (`texgen.moor_tussock`, 4 m tile, 2048 px, normal 0.8): about 16 clumps a square metre,
  10-26 cm; grass clumps of continuous tapered blades 7-22 cm (`_blades`, one sample a pixel) rising or drooping and
  leaning out, each clump its own straw share; heather clumps 1.25 x wider with ragged lobes and dark 1.5-5 cm shoots
  with lit tips; gaps a shaded green-grey, never black; ambient occlusion by clump dome. The palette is drawn as
  multipliers around grey (G/R 1.04, B/G 0.76 drawn) and normalised to a mean of 1, so the material colour [94, 91, 78]
  sets the mean as before;
- macro `moor_face` with `clump_heather` 0.30, `clump_m` 0.8: soft 0.8 m clump tones and heather drifts on top of the
  0.33.0 macro (blurred, ragged: no cell edges); default 0 = the 0.33.0 macro;
- `pbr.scenery.materials.moor_bank.overlay_px` 1024 (materials_json: the BLEND overlay's size, default 512).
Map means (sRGB): smc_moor_bank_Alb 93.5, 91.0, 76.9 -> 94.3, 91.2, 77.0 (linear Y 0.111 -> 0.116), luma std 20.6 ->
26.8; overlay 127.3 mid-grey both. On screen (left face box): 52,640 L 100, 107, 86 -> 100, 107, 85; 53,600 L 112, 119,
92 -> 114, 121, 93: the same brightness, now clumped. `moor_value` untouched. Cost +1.0 MB (the overlay 0.34 -> 1.33 MB;
d_/n_/smc_ Aos/Mr of moor_tussock replace moor_face's at the same sizes). The same dotted-blade bug in
`strokes()` (grass, sod_bank, moorland, moor_face, straw) was fixed on 15 Dec: one sample a pixel along each blade
(`settings.strokes_solid`, default true; false = dotted as before, the same random draw). Measured on the drawn strokes:
coverage straw 0.68 -> 0.99, verge grass 0.16 -> 0.73, moor_face 0.21 -> 0.98; a grass blade was 3 px pieces, now one
line. In the build only `straw` (the straw bales' material, 1 m tile at 512 px) is drawn by it; the grass, sod and moor grains are CC0
scans or photos and use `strokes()` only where no scan or photo is found. Tests: `tests/test_texgen_strokes.py`.

**Bank face v3** (`bank_face_v3`). CAUSE: `bank_face_v2` lifted the lowland bank face to [92, 104, 60] with straw
patches [1.12, 1.05, 0.82]: smc_bank_Alb mean 84, 98, 57 -> 91, 105, 61 (the mean's hue 80 -> 76 degrees; median texel hue 78.7, 62.5 % of
texels yellower than hue 80); the Glen Helen bank (15,280 L) rendered lime. SEEN (2023, sRGB medians): shaded banks 306 s 30, 45,
20; 322 s 29, 41, 19; 445.6 s 33, 50, 23 (G/R 1.4-1.5); sunlit 358 s 104, 120, 69. Now colour [78, 94, 54] (hue 84, the
hedge face's 83) and patches [1.05, 1.04, 0.92]; v2's macro var 0.12 / hue 0.04 (no teal blotches) and 5 % stone stay.
smc_bank_Alb 91.3, 105.1, 61.1 -> 79.8, 94.4, 54.7; texels with hue under 80: 62.5 % -> 29.3 %. Render 15,280 L (bank
box): 116, 134, 43 (linear Y 0.211, B/G 0.32) -> 104, 123, 45 (0.174, B/G 0.37) against the road's 0.287. +0 MB. Still
open: in the film this bank is in the trees' shade; offline it stands in sun (canopy shade on bank faces is lighting).

**Mountain wall albedo** (`wall_moor_v2`). CAUSE: 0.18.0 set `wall_moor` to [78, 75, 70] (linear 0.069, 0.63 of the
road map's 0.110) from one shaded and one sunlit frame. SEEN (2023, face against the sunlit road in the same frame,
linear Y): the Verandah 47,820-47,880 R in shade 0.07 and 0.10-0.11 (992.0, 993.1 s), Kate's 54,570 R in shade 0.083
(1126.5 s); the rubble wall 53,340-53,400 L in sun 0.56-0.57 (1100.5, 1101.6 s). The 0.33.0 renders: Kate's 0.063,
53,300 L 0.08 (both shade), 53,300 L lit (`--sun-az 100`) 0.24. Now [90, 86, 80]: smc_wall_moor_Alb 77.6, 75.3, 69.2 ->
89.7, 86.2, 79.3, linear Y 0.075 -> 0.099 (x1.33), 0.85 of the road. Renders (face against road, linear Y): Kate's 54,570 R 0.063-0.082 -> 0.076-0.097 (film 0.083), 53,300 L
in shade 0.080 -> 0.098 (film shaded faces 0.07-0.11), 53,300 L lit (`--sun-az 100`) 0.24 -> 0.30 (film 0.56-0.57,
sun at another angle), the Verandah 47,780 R (half lit offline) 0.18 -> 0.22. +0 MB. ESTIMATED: the level
between the shaded (x1.1-1.3) and sunlit (x1.4 or more) evidence; the game's light decides.

## Bank faces 0.36 (15 Dec 2026, review-v0.35.0 ranks 4 and 9)

Geometry and switches: docs/scenery.md "Bank faces 0.36". Two texture changes, no new alpha (opaque two-stage materials).

**Mossy rock bank face** (`materials.bank_rock`, grain `cc0.details.rockmoss`). SEEN (2023 onboard, Laurel Bank
13,720-14,150 L and the Glen Helen cutting 15,240-15,340 L; the 2022 car frames at the same stations): dark green moss
over grey rock, ivy and fern patches, earth in the hollows; not grass and not a brown earth face. The grain is the CC0
scan `Rock030` (ambientCG, credited in `assets/cc0/CREDITS.md`) with a moss layer drawn in colour by
`textures._cc0_moss` (the new `moss:` key of a `cc0_detail`): moss lies on the ledges and upper faces of the scan's
height (`ledge`), in cushions with a drift between `moss` and `moss_dark`, over `share` of the face at `scale_m`; ivy
blots with leaves (`ivy`, `ivy_m`, `ivy_leaves_m2`); earth in the low hollows (`earth`). Under the moss the normal map
is flattened (`flatten`) and the roughness raised. The material colour [92, 97, 80] (ESTIMATED: a grey-green that the
shaded film faces, sRGB 51, 54, 30 at 13,720 and 29, 42, 25 at 15,280, reach under the canopy tint) with `vcol` 0.22.
Every moss share, size and colour is ESTIMATED from those frames. Cost: d_/n_rockmoss, smc_bank_rock Alb/Ova,
smc_rockmoss Aos/Mr, b_/s_bank_rock: +15.9 MB.

**Mountain cut faces** (`texture_budget.items.moor_face_v3`, on; off = `moor_face_v2`). CAUSE: the faces still read
as a smooth pale bank at 10-40 m (0.35.1 renders 46,550 L, 54,450 L) though their mean colour matches the film (face
against road, linear Y: film 0.49-0.66, render 0.44). SEEN (2023: 46,550 L 967.2 s, 52,640 L 1088.5 s, 54,450 L
1123.7 s; survey 54,456 L "earth and rock face, rust and dark soil, heather top"): heather in dark brown-olive clumps,
bilberry, straw, peat and stone showing. Now the macro has more and bigger heather clumps, browner (`heath_tone`) and
shaded deeper between them, more bilberry, dark peat scars (`peat_m`, `peat_c`) and grey-brown stones with a lit top
and a shaded lip (`stones`, `stone_m`); the grain more heather and darker gaps. Render at Kate's (54,450 L, face box
against the road): face/road linear Y 0.44 -> 0.49 (film 0.49-0.66); luma SD 23.0 -> 31.5 (film 24.8); hue unchanged.
Same map sizes: +0 MB.

Total for the pass: +15.9 MB (lap set about 2.2 GB of the 3 GB cap).

## Tarmac grain T-040 (18 Dec 2026)

Chris, 17 Dec: the grain "a little repetitive on the eyes, especially with HDR off". Switch
`texture_budget.items.tarmac_grain_t040` (`on: false` = 0.36.0): the grain's light chips 1.7x -> 1.35x and its chip
spread 0.13 -> 0.11 (`texgen.tarmac_grain` `light_gain`, `tone_sd`), its normal 1.0 -> 0.8, and a 5 % mottle at
0.7-8 m in the road overlay (`pbr.road.grain_mottle`, `materials_json.grain_mottle`). Same map sizes. Cause,
measurements and what to check in the game: `docs/windows-findings.md`, "18 Dec, tarmac grain (T-040)".
`textures.py <section> --config <course config> --only a,b` now writes only the named maps into that section's own
build folder and leaves the other materials unmade (T-031 hazard).

## Sources and credit

- Procedural textures: generated by `pipeline/texgen.py` (ours).
- Photo textures (when fetched): Poly Haven and ambientCG, CC0, no conditions. `private/photo_textures/<detail>/source.json`
  records each asset; credit them in the release notes as a courtesy. Used from v16r (`settings.use_photo`,
  skipped: tarmac, forest; verge and lawn borrow pasture): Poly Haven bark_willow_02, red_brick_03,
  concrete_floor_02, rock_wall_08, white_plaster_02, roof_slates_02, stone_wall; ambientCG Grass001
  (pasture, verge, lawn), Gravel022. The photo is used for its grain only: each map is normalised and
  coloured by the material's own `colour`/`tint`.
- Leaf scans (v16r, `pipeline/leafart.py`): ambientCG LeafSet001, 004, 005, 010, 013, 014, 016, 019, 022, 024 (CC0).
  Each crown, cluster, shrub and hedge texture is our own composition of these scans. The hedgerow plants atlas (`veg_hedge`, 14 Dec) uses
  LeafSet016, 024, 001, 022 and 013 the same way.
- Photo grain added in v16r: Poly Haven rock_wall_05 (stone walls), castle_wall_slates (building stone),
  grass_ground (sod banks), sparse_grass (moor), mud_forest (woodland floor), roof_slates_03 (slate roofs). CC0.
- T-113 (19 Dec 2026, `docs/photo-textures.md`): Poly Haven concrete_floor_02 (kerbstones, kerb paint),
  asphalt_04 (footways), forest_leaves_02 (woodland floor), committed under `assets/cc0/`. Details may now keep part
  of the scan's own colour (`chroma`) and part of its occlusion (`ao_keep`); switches `texture_budget.items.photo_*`.
  The road surface and road paint use none of them.
- IBL material structure (slots, switches, map packing) learnt by reading Loch Drummond's JSON files;
  nothing copied (`docs/pbr-materials.md`).
- Far land (v16s, `pipeline/farland.py`, `docs/far-view.md`): per-parcel and 20 m colour statistics from the same two
  Sentinel-2 scenes (`data/far_land_colour.png`), parcels and roofs from OpenStreetMap via Overture; the crown strip
  `far_treeline` is drawn by our code.
- Ground colour: Contains modified Copernicus Sentinel data 2025. ESA WorldCover 2021 (CC BY 4.0).
- Shader names and slots learnt from the ac2rf2 project's notes (format reference only, no code used).

## Optional: photos that would beat any library texture

Square-on, flat overcast light, phone held level, a 30 cm ruler or a foot in one corner for scale.
Drop them in the project files; they become our own grain textures and landmark references.

1. Road surface, straight down from 1 m: lowland A18, Mountain section, a patched stretch, a high-friction (buff) approach.
2. Manx sod bank (stone face and turf top), a dry-stone wall, a white rendered cottage wall, a slate roof from the road.
3. Verge grass at Glen Helen, moorland at the Bungalow.
4. Landmarks from the driving line: Ballaugh Bridge, Ramsey Hairpin, Bungalow tram crossing, Creg-ny-Baa, Grandstand.

## PBR material files (v16a)

`config/materials.yaml` `pbr:` lists the materials that get a game material file
(`Assets/Materials/<name>.json`, written by `pipeline/materials_json.py` into `build/lap/materials/`). The game
uses it in place of the GMT's material of the same name. So far only `road_asphalt`, shader `L2IBLROAD`, with
maps `smc_road_asphalt_Albr` (colour, roughness in alpha), `n_tarmac` (normal), `smc_tarmac_Aos` (R specular,
G occlusion), and, written but switched off until proved: `smc_road_asphalt_Ova` (512 m wear macro),
`smc_road_Rdt` (R dust at the edges, G wheel tracks, B wear, A puddles), `smc_road_Gr`, `smc_road_Mdm`,
`smc_road_Bwm`. `maps:` switches them; every slot always names a file. Layout and slot names:
`docs/reviews/review-v15.md` 4.3.
