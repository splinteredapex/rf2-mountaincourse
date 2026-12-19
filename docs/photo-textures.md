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
