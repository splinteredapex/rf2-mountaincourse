# Evaluation, 13 Dec 2026 (morning): the build against the objective, and the Mountain question

Read-only evaluation by an Opus session. This file is its only repo output; nothing was built, installed, committed
or pushed, ModDev and rFactor 2 were not opened. It repeats last night's exercise
(`docs/reviews/rf2-capability-audit.md`) on the current state: **v16v as built** (`out/backup/build_lap_v16v`)
**plus v16w merged** (`out/logs/CHANGES_v16w.md`) **plus two commits after v16w** (`ad84521`/`ea425e6`: `hedge_mass`
leaf clumps with a normal map, stone walls lighter; and a new `--normals` switch in the offline renderer).

Objective (CLAUDE.md; Chris, 13 Dec): the most realistic rFactor 2 model of the TT Mountain Course, for The Sim
Centre; **a consistent 60+ fps on an RTX 3080 at triple 2560 x 1440** and a prompt load are pass/fail.

Words: **seen** = read in a file, mesh, texture, render or film frame; **computed** = measured here with throw-away
scripts (session scratchpad, not in the repo); **estimated** = judgement. Stations are metres along the lap.

Sources: the 2023 onboard lap (`work/video_2023/survey/frames/s_NNNNN.jpg`, frames looked at and measured here,
never copied); the v16q in-game captures (`out/capture/drive_20261211_2129_*`, Chris, 11 Dec); Loch Drummond's
measured levels in `docs/pbr-materials.md` (measurements only); the shader slot notes in `docs/reviews/review-v15.md`
section 4.3 (from Studio 397's developer guide); Poly Haven / ambientCG CC0 textures as listed in
`config/materials.yaml`.

Renders written for this evaluation (`out/eval_mountain/`, not for committing):
- `42500.png`, `45000.png`, `47500.png`, `49000.png`, `51000.png`, `53500.png`: `tools/render_offline.py` on the
  v16v backup, defaults (reach 600 m, LOD0, no normal maps), the Mountain sector OBJs only.
- `45000_reach1500.png`, `51000_reach1500.png`: the same with `--reach 1500`.
- `42500_skyfar.png`, `47500_skyfar.png`, `51000_skyfar.png`: a **scratch variant of the renderer** (kept in the
  session scratchpad, not in the repo) that adds what the game draws and the tool leaves out: the far land
  (`scenery_horizon.obj`, out to 13 km; the sea sheet left out because EEVEE drew it over the valley floor, a renderer
  artefact: the sheet sits at -6.5 m, the valley at 150 m and more), near files to 4 km, the legacy normal maps
  (`sBump` on the detail UV), sun at 52 degrees and AgX "Punchy". Lighting is still not the game's.

---

## 1. The Mountain question, in one paragraph

**Mostly it is our assets, not Blender, and the game will not rescue it.** The offline renderer does make the
Mountain look worse than the game will in four ways: it draws nothing beyond 600 m (so the valleys and far hills that
fill half of every film frame on the Mountain are missing), it paints a pale, white-grey sky, it ignores every normal
map (stone walls and ground lose all relief; with normal maps on, the Mountain wall at 47,500 goes from a smooth slab
to coursed stone, seen), and AgX takes about a fifth off the saturation. But three things the renders show are real,
and the game will show them more harshly, not less: **(a) the ground is one 25 cm-a-pixel macro over a 2 m grain,
with no structure between 0.3 m and 10 m**, so from 10 m to 300 m the moor is a smooth painted sheet where the films
show tussocks, rushes and heather in a fine mosaic; **(b) the moor vegetation is sparse, discrete leafy blobs and
bright straight-bladed cards** (37,500 clumps, a clump every 5 m² at best, none in the first 2.2 m), which read as
dots on a lawn, and in the game they will have **no shadows** (`MoorCover` casts none; Blender gives them soft ones)
and hard alpha-test edges (`alpha_ref` 191; Blender dithers); **(c) the colour is a saturated olive-mustard albedo with
a detail map that carries lilac-and-green chroma**, on the legacy shader, so the IBL sky light that the 13 Dec move
gave barriers and trees does not reach a single Mountain ground or shrub material. The v16q captures confirm the
direction: in the game our textures come out crisper and more saturated than in Blender ("a game from 1997"), so
repeats, flat cards and colour errors show more. So yes: **the quality and textures of the Mountain ground and its
low vegetation need a substantial rebuild**, but not a "dramatic" budget: the Mountain views use 560-610 k triangles
and 350 objects against 1.5 M and 1,200, the texture total is 516 MB of 1 GB, and what binds is per-pixel cost
(alpha cards at the side screens) and lap load time. The plan in section 5 does it in four steps: luminance-only
moor detail and a real moor macro (no cost), a continuous long-grass fringe and new moor clumps with two levels,
the ground on `L2IBLTERRAIN` blended by vertex colour (as stock grounds are drawn), and the renderer made to match the
game so the next round can be judged offline.

---

## 2. Scores, area by area (0 = absent, 10 = the north star)

Each score is for **what the game would show today if v16w were built**, judged against the films. "Unseen" means
no in-game evidence since v16q (11 Dec): **v16r to v16v (six builds) have not been driven.**

| Area | Score | Change since v16u | Evidence and what holds it back |
| --- | --- | --- | --- |
| Road (surface, paint, shape) | **7** | +0.5 | Paint from the continuous survey; PBR road with groove, wet, details and marble maps on (v16v, seen in JSONs, unseen in game); village repair marks gone (Chris approved). Open: Barregarrow crest, junction radii, Braddan island (Chris), the details-map B channel's meaning (estimated). |
| Roadside edges (walls, hedges, banks, fences) | **7** | +0.5 | Film-sourced 82.3 % L / 82.9 % R, 0 bare runs over 100 m, edges agree 96.7 % (Mountain 98.2 %); heights now to the survey class (78.0 -> 94.7 % within class, v16w); walls battered with copings (v16v). Open: hedge form unseen (v16w rounded shoulder + `hedge_mass`), wall relief only visible with normal maps, Mountain hill fences and walls beyond the roadside only where mapped. |
| Near vegetation (verge grass, shrubs, hedge faces) | **4** | +0.5 | Lowland tufts (43,933 clumps, Full only); shrub atlas of painted leaf blobs (seen, `veg_shrubs.dds`); v16q in game: "low-polygon bushes like a gameboy" (Chris, seen in captures). **None of the near-field work reached the Mountain** (tufts excluded by design). |
| Trees and woods (mid, far) | **5** | +0.5 | Leaf-scan crowns and clusters, crowns on IBL with translucency (unseen; biggest per-pixel risk, review-v16v 2.3), bark to 600 m. Not re-rendered here; score carried from reviews v16r-v16v. |
| **Terrain and moorland** | **3.5** | 0 | Section 3. Form and layout right (cut slopes merged, moor where the map has no pasture, verge green, drifts); surface and low vegetation well short. |
| Buildings and landmarks | **6.5** | +0.5 | Building agreement 89.5 % lap (v16v); 92.7-94.8 % in section builds after v16w's hand-matched fronts; Creg-ny-Baa, Grandstand tower, Quarterbridge pub, Bungalow footbridge and tram rebuilt to films (renders in review-v16v; v16w unrendered). Window glazing still atlas-flat; houses have no reveals (audit item 3.4 not done). |
| Branding | **5** | +0.5 | Real branding allowed (13 Dec): OKELL'S, CREG-NY-BAA, MONSTER ENERGY on the Bungalow bridge; 18 hoarding slots rotated by weight, not placed from the films; partner logos rightly in `private/`. Lettering is a 5 x 7 block font. |
| Race-day dressing | **6** | 0 | Barriers, air fences, boards and bales placed from the films; marshals; film pads; the Mountain closed to spectators. Unseen in game since v16q, where barriers were "thin sheets" (fixed in v16r, unseen). |
| Crowds | **5** | 0 | 31,405 cut-out people, 5 in front of an edge (log). Flat cards; the Grandstand crowd was "a flat picture" in v16q (seen); unseen since. |
| Sky, light, fog | **3** | 0 | The game's sky; `.gdb` haze 1.2 vs stock 0.8; fog and haze variants exist but untried; **hill mist shells drawn by default at Medium and up** (26 `Mist` instances, `VisGroups=(36)`, seen in the `.scn`) where the 2023 film has clear tops; rig HDR profile not written down beyond `docs/performance.md`'s estimate. Only the IBL materials get sky light; the ground, walls, hedges and moor do not (`vcol_group` off). |
| Far views | **5** | 0 | 55 far-land tiles in Sentinel-2 parcel colours with baked haze (189 MB), far woods, hedges, roofs, sea; seen in the scratch renders from 42,500 and 51,000 as plausible shapes and colours; unseen in game. The default offline tool never shows them. |
| Performance | **4 (unproven)** | -0.5 | Worst view (v16w) 1,211,284 triangles / 856 objects, 516 MB textures: inside the budgets (seen). But no fps since v12, and every recent addition is per-pixel (IBL foliage with translucency, tufts, four road maps, `hedge_mass` normal maps). 60 fps at 7680 x 1440 on a 3080 is a GPU fill test we have never run. |
| Load time | **4 (unproven)** | 0 | Lap 13.92 M triangles (v16w; 12.16 M v16u, 15.05 M v16v; last timed 8.4 M at 11-12 s warm). Estimated **15-19 s warm** against the 20 s pass mark (scaled by triangles and GMT bytes, as review-v16v). |
| Reliability | **5** | 0 | Good build-time lints (ObjectLodding pairs, film check, regressions line), the v16v crash caught before install. But `ObjectLodding` has no stock precedent, `VERTEXCOLOR` on IBL is untested, and six builds of change are stacked unseen. |

**Overall: about 5 / 10 against the north star.** The layout, edges and buildings are well ahead of the look; the
look is held back most by the ground (especially the Mountain), low vegetation, light, and the absence of any
in-game measurement.

### What last night's phase achieved against the audit's plan

| Audit item | Planned | Done | Result |
| --- | --- | --- | --- |
| 2a-1 ground merge | verges into terrain pieces | yes (v16v) | worst-view objects 1,163 -> 853 (seen) |
| 2a-2 draw distance per material | bark 600, doors 500, windows 1,000 | yes | in the budget; crown-without-trunk look unseen |
| 2b two-level walls and hedges | plumbing + lint | yes, 378 pairs | lint clean, byte check clean (review-v16v); game acceptance unseen |
| 4 contact darkening | ground + object feet | yes | ground mean 0.665 within 1 m; the IBL kit lost it (fixed in v16w by skipping); low walls over-dark (fixed v16w) |
| 3.1 hedge near detail | ragged volume | done, then **dropped** in v16w | cost 1.6 M triangles for ~0.1 m change (review-v16v); replaced by `hedge_form` + `hedge_mass` texture |
| 3.2 wall batter, coping, relief | yes | yes | visible at 32,300 (review-v16v) |
| 3.3 verge tufts | lowland only | yes | 43,933 clumps, Full only; **none on the Mountain** |
| 3.4 house reveals, sills | if time | **no** | |
| 5 road maps | groove, wet, details, marble | yes | unseen |
| 6 fog/haze variants, rig note | variants + note | yes | untried |
| (not in plan) 30 scenery materials on IBL | | yes | per-pixel cost unseen |
| L2IBLTERRAIN, BC5/BC7, `vcol_group` | later | **no** (switches exist, off) | this is where the ground's look is |

The phase spent its effort where the audit put it: cheap structure (objects freed, LOD, darkening) and the lowland
near field. It did not touch the ground shader or the Mountain's vegetation, which is why the Mountain is where the
gap is now most visible.

---

## 3. The Mountain in detail

### 3.1 What the offline renderer does and does not show (read from `tools/render_offline.py` and `_blender.py`)

| Aspect | Offline renderer (default) | rFactor 2 | Effect on the Mountain verdict |
| --- | --- | --- | --- |
| Geometry range | Objects with a vertex within `--reach` (600 m); `scenery_horizon.obj` skipped by name; `Mist` and `Coll*` skipped | Everything to its `LODOut`: terrain to 1.5 km, horizon cells and far land to 13-14 km, mist shells | **Renderer understates**: the valleys and far hills that fill the films' frames are absent. Seen: `51000_skyfar.png` shows the Baldwin valley the default render leaves as sky |
| Sky and sun | Nishita sky, sun 28 degrees from 215, sun intensity 0.4, background 0.35, sun lamp 3.5; AgX view | The game's sky by time and weather; HDR per the player profile | **Renderer understates**: pale grey-white sky (seen in every default render) vs the films' deep blue |
| Tone | AgX (desaturates highlights) | Game tone mapping; v16q captures far more saturated (seen) | Renderer understates saturation; the vegetation pixels measure sat 0.22-0.27 in renders against 0.27-0.33 in the films (computed) |
| Normal maps | **Not used** by default (`--normals` added at 06:58 today in `ea425e6`, off by default) | Used on every bump/two-stage material (`n_moor`, `n_stone`, ...) | **Renderer understates relief**: Mountain wall at 47,500 smooth in the default render, coursed stone with normals (seen, `47500_skyfar.png`) |
| Specular | Principled roughness 0.85 fixed on legacy materials; `s_*` maps ignored | Legacy spec maps (moor spec 0.03) | small |
| IBL | No probe; scenery on IBL drawn as plain PBR | IBL ambient and reflections on the 30 IBL materials only | None of the Mountain's ground or clumps are on IBL: they get no sky light in the game either |
| Shadows | EEVEE soft shadows from **every** object, cut-outs with their leaf shape | Shadow maps to 500 m (`MaxShadowRange`), **only from kinds in `performance.shadows`**: `MoorCover` and `Tufts` are not listed | **Renderer flatters the clumps**: in the game they will float without a shadow |
| Alpha | Dithered alpha (soft edges) | Alpha test at `alpha_ref` 191 (`veg_shrubs`), MSAA | Renderer flatters: harder, more aliased card edges in game |
| LOD and draw distance | LOD0 everywhere, every kind to 600 m | `MoorCover` gone at 200 m, Medium detail up; walls LOD1 beyond the switch | Renderer flatters the 200-600 m band (clumps drawn that the game drops) |
| Texture filtering | Blender's own, full-resolution source | Mipmaps, anisotropic per player setting | about equal near; the game is sharper at grazing angles if 16x AF |
| Fog, haze | none | `.gdb` haze 1.2; fog lines off by default | renderer has no aerial perspective; the far land carries baked haze |
| Camera | 1.15 m eye, 20 mm lens (84 degrees across 2400 px) | 1.1-1.2 m eye, three screens of about 78 degrees | the films ride about 2 m up with a fisheye: they see more ground and over banks |

So the defaults make the Mountain look **emptier and greyer** than the game will (far views, sky, relief) but
**kinder to the clumps** (shadows, soft alpha, longer draw). The renders are a fair test of the ground textures and
vegetation, and a poor test of sky, far views and relief.

### 3.2 The Mountain assets, measured

| Asset | What it is (seen) | Against the films / stock (computed or seen) | Verdict |
| --- | --- | --- | --- |
| Moor ground base (`b_moor_grass`, `b_moor_verge`, `b_moor_bank`, `b_scrub`) | four identical 1024 px DXT5 maps over a **256 m** tile (UV_A 1/256): **25 cm a texel**; noise blotches | mean sRGB 102, 94, 49; Y 0.118; **saturation 0.52**. Loch grass A 0.19 / 0.23, grass C 0.12 / 0.47; film moor in frame sat 0.27-0.33, hue R about G > B (straw-green) | Too saturated and too mustard (blue channel low); far too coarse for 10-300 m; four copies of one map (4 MB wasted) |
| Moor grain (`d_moor`) | Poly Haven `sparse_grass` photo, 1024 px over a **2 m** tile, normalised to mean grey per channel | per-pixel chroma survives: mean abs(R-G) 16, abs(B-G) 27 of 255 (computed); looks **lilac with green blades** (seen). Multiplied x2 over the straw base, it tints the near ground lilac-grey and green | Fix: luminance-only detail. The soil blotches repeat every 2 m (estimated visible on the side screens) |
| Moor normal (`n_moor`) | 1024 px from the photo, DXT1 | ignored by the default renderer | fine; matters in game |
| Colour drifts (`vcol.py` moor patches) | heather 30 %, flush 13 %, straw between, as vertex colour | carried on the terrain mesh: **10 m grid within 250 m, 30 m beyond** (`far_terrain`) | patches can be no finer than 10-30 m; the films' mosaic is 0.5-5 m |
| Moor clumps (`MoorCover`, `_moor_cover`) | 37,500 clumps of 2-3 cards from `veg_shrubs` (2048 px atlas, 16 looks: hawthorn, gorse, heather, bracken, grass, fuchsia, holly); bands 2.2-8 m (5 m² per clump), 8-20 m (14 m²), 20-38 m (40 m²); drawn to 200 m; no shadow; 331 k lap triangles, 15-17 k in a Mountain view | heather look = a leafy olive ball 0.5-1.1 m wide; grass look = straight lime blades tinted (1.0, 0.90, 0.66); 0-2.2 m from the edge: **nothing** | Reads as dots on a lawn (renders 47,500, 51,000: dark balls every 5-15 m up the slope where the film shows an even sward). Films at 49,000 R and 53,500 L: long straw grass with seed heads to the tarmac |
| Cut slopes (`moor_bank`) | merged smooth strips, six rows across, moor ground material | film 42,500 L and 53,500 L: heather, bracken and long grass standing on the bank face | smooth sheets with a few cards; needs growth on the face |
| Walls on the Mountain | `stone_wall`, made lighter lap-wide in `ea425e6` (132, 126, 117) | film 47,500 R: dark weathered slate with a turf top; 53,500 L: grey rubble with a ragged top | the lighter lap tone may be wrong for the Mountain's walls (estimated; check in game) |
| Hill mist | 26 `Mist` shells at 470 m base, Medium up, drawn to 14 km | 2023 film: clear tops (seen, all six frames) | should not be default on a race day |

Pixels in the lower 65 % of each frame that are vegetation (hue 25-150 degrees, saturation over 0.15), film vs
default render (computed; the film's exposure is a camera's, so compare hue and spread more than level):

| Station | Film sRGB (sat) | Render sRGB (sat) | Luma spread film / render |
| --- | --- | --- | --- |
| 42,500 | 95, 93, 66 (0.31) | 103, 106, 81 (0.25) | 0.070 / 0.107 |
| 45,000 | 115, 112, 75 (0.33) | 101, 105, 79 (0.25) | 0.063 / 0.065 |
| 47,500 | 143, 137, 103 (0.27) | 124, 124, 99 (0.22) | 0.085 / 0.096 |
| 51,000 | 131, 125, 93 (0.27) | 105, 108, 83 (0.23) | 0.081 / 0.103 |
| 53,500 | 126, 116, 82 (0.33) | 92, 97, 72 (0.27) | 0.060 / 0.103 |

Reading: the films are warmer (R above G) and the renders greener-grey (G above R); the renders' larger spread
is the dark clumps against pale ground (the "dots"), not texture. Since the albedo itself is saturated mustard
(sat 0.52), the render's grey-green is mostly AgX and the lilac grain; **in the game the moor will probably read
more saturated and more yellow-olive than the film** (estimated from the v16q captures' behaviour). Target albedo for
the moor straw (estimated, from the film hue and Loch Drummond's grass levels, not copied): about sRGB 120, 114, 82,
Y about 0.16, saturation about 0.32; green flush about 96, 112, 68.

### 3.3 Which part of "underwhelming" is which

| Symptom in the renders | Renderer | Assets | In the game |
| --- | --- | --- | --- |
| Empty, pale sky; no valleys or far hills | **yes** | far land exists | far land drawn; sky the game's; mist shells may milk the tops |
| Walls and ground without relief | **yes** (no normal maps) | | relief from normal maps |
| Greyish, low-saturation ground | partly (AgX) | **partly** (lilac grain over a mustard base) | likely more saturated and more yellow than the film |
| Smooth "painted sheet" from 10 m to 300 m | | **yes**: 25 cm macro + 2 m grain, drift at 10-30 m | the same; the 2 m repeat may show more under anisotropic filtering |
| Dots of dark shrubs on a lawn | | **yes**: discrete leafy blobs, sparse, wrong form | the same, without shadows, harder edges, gone at 200 m |
| Bare first 2 m of verge; no long grass | | **yes**: no clumps under 2.2 m, no tufts on the Mountain | the same |
| Cut banks as smooth sheets | slightly (no normals) | **yes** | the same |

### 3.4 What it takes to make the Mountain look right in rFactor 2

Techniques available, with cost at the worst Mountain view (560-610 k triangles, 350 objects now; budgets 1.5 M,
1,200; the audit's hold 1.40 M, 1,050) and on load (about 1.4 s warm per extra million lap triangles, estimated
from the 8.4 M / 11-12 s point).

| Technique | Look gain | fps cost (3080, 7680 x 1440) | Load / memory | Unknowns |
| --- | --- | --- | --- | --- |
| Luminance-only moor grain; new moor macro (2048-4096 px over 256 m = 12.5-6 cm a texel) painted as a moor mosaic (tussocks 0.3-1 m, rush clumps, heather patches 1-5 m, sheep paths, peat) | High, 10-300 m | ~0 | +4-17 MB (one shared map instead of four copies) | none (legacy shader, same slots) |
| `L2IBLTERRAIN` for the moor (then all ground): four world-planar grounds (straw moor grass, green sward, heather, peat/rock) at 2-4 m tiles, height-blend mix map, `SPLATTERPATTERNRANDOM` anti-tiling, two normals, blend by **vertex colour** (`SPLATTERVC`, red/green/blue force grounds B/C/D) from the existing `vcol.moor_mix` | **Highest**: stock-quality ground, sky-lit, no repeat, sharp mosaic at every distance | ~8 samplers on ground pixels (40-50 % of the screen on the Mountain): 0.3-0.8 ms (estimated) | about 30-40 MB; fewer objects (ground no longer split by material) | `SPLATTERVC` with no splat map is unused in stock and untested (review-v15 4.3): one Material Editor test first |
| Long-grass fringe: continuous crossed-card ribbon 0-2.5 m from the edge where the survey says grass verge (49,000 R, 53,500 L); straw blades with seed heads, green bases | High on the side screens | alpha overdraw near the camera: 0.3-0.8 ms (estimated); Full detail | about 0.25 M lap triangles (2 rows x 4 triangles a metre, 2 sides, 15 km) | none |
| New moor clump set: tussock (5-6 bent crossed cards, straw over green), rush (dark vertical), heather (low 0.2-0.35 m mound, fine twig texture, 5 cards + cap), bracken in flushes and gullies, gorse on the lower slopes; card bases darkened by vertex colour to ground them; two levels (LOD0 full cards to 60 m, LOD1 one cross card to 250 m) | High 5-100 m; removes the "dots" | 0.3-0.7 ms (estimated) if clumps stay under 0.6 m | about 0.7-1.0 M lap triangles (+1.0-1.4 s warm) | the atlas: our own, from CC0 scans or procedural blades |
| Ground colour under clumps (darker patch at each heather or tussock) | Medium: grounds the clumps without shadows | 0 | 0 with `L2IBLTERRAIN` + pattern; else needs a denser ground mesh near the road (+30-60 k view triangles) | none |
| Shadows for clumps (`MoorCover: {cast: texture, groups: 8}`) | Medium | shadow pass with alpha: costly at Max | 0 | prefer the darkened bases |
| Growth on cut-slope faces (heather, bracken, grass cards on `moor_bank`) | Medium (42,500, 53,500) | small | +0.1 M | none |
| Sky: mist off by default on race day; fog/haze A/B | Medium | mist shells are layered alpha over the tops: off saves fill | 0 | judged in game only |
| Ground on IBL via `vcol_group` (if `VERTEXCOLOR` works) | Medium: sky light, wet response | small | +~90 MB with BC5 | the `bld_render` test |

---

## 4. Other areas: what is still missing (short)

- **Frame rate and load**: no figures since v12. The ranked switch list in review-v16v 2.4 still stands.
- **Lowland vegetation**: hedges after `hedge_form` and `hedge_mass` are unseen; the shrub atlas is painted leaf blobs
  (seen), and the v16q in-game complaint was low-poly bushes. The same clump work as the Mountain (section 3.4)
  applies to gorse banks (Cronk-y-Voddy, Creg to Hillberry) and verge weeds.
- **Light**: nothing has been judged in the game since "vivid, 1997" (v16q, HDR off). The rig note exists; the HDR
  profile and the in-game sky/haze/fog choices need one evening.
- **Buildings**: windows are atlas-flat, no reveals or sills (audit 3.4 open); iconic places rebuilt but unseen.
- **Crowds**: flat cards; acceptable at speed, weak at the Grandstand and Creg.
- **Package**: `.rfcmp`, AI pit paths, `.aiw` path speeds still on the Windows list.

---

## 5. Plan for the next phase, ranked by look gain per cost

Effort: S under half a day, M one to two days. "View" = the worst 180-degree view of the section concerned.
Every item behind its own config switch, off restores today's build.

### 1. Drive v16w and measure (Chris; S; blocks 5 and 7)

Before more stacking: build v16w, then in one evening:
- warm and cold load (pass under 20 s warm), fps at Full and High at the 2 km view, Glen Helen, Ballaugh, Ramsey and
  **Windy Corner**;
- **Mountain stills** (screenshots, all three screens) at 42.5, 45.0, 47.5, 51.0 and 53.5 km for direct comparison
  with `out/eval_mountain/`;
- in the Material Editor (`http://localhost:5397/materialeditor/`): (a) the `bld_render` `VERTEXCOLOR` test;
  (b) **`moor_grass` switched to `L2IBLTERRAIN` with `SPLATTERVC` on and four placeholder grounds** (any of our own
  albedos): does the blend follow the heather drifts? This settles item 5's one unknown in ten minutes;
- `Mist` on/off from the Verandah and Windy Corner (`VisGroups=(36)` = Medium and up, so Track Detail Low hides it
  with no rebuild; Low also drops other kinds, so compare the hill tops only) and the `fog_exp` variant.

### 2. Moor ground v2 on the legacy shader (S; no fps or load cost)

- `pipeline/textures.py` `photo_detail` (or a `luma_only: true` key on `details.moor`): keep luminance, drop
  chroma: `rgb = L / mean(L)` broadcast to three channels. Apply to `moor`, and check `verge`, `pasture`, `sod`
  for the same chroma (measure `abs(R-G)`, `abs(B-G)` as here; target under 4).
- New macro generator `gen: moor_mosaic` in `texgen.py` for `scrub`/`moor_*`: 2048 px over 256 m (12.5 cm a
  texel; 4096 if memory allows), layers: tussock cells 0.3-1.0 m with straw tops and darker green bases; rush clumps
  0.5-1.5 m dark green; heather patches 1-6 m dark olive-brown; sheep tracks 0.3 m wide paler; occasional peat or
  stone scars. Colours from the target levels in 3.2 (estimated; mark them so). One shared file for the four moor
  materials (`maps_of`).
- Re-level `tint_mul` so the base mean is about sRGB 120, 114, 82 (sat about 0.32); heather patch multiplier towards
  a dark olive (0.70, 0.68, 0.60), not brown-orange.
- Verify: renders at the six stations with `--normals` (and item 3's fixes), vegetation-pixel saturation within 0.05
  of the film, R about G; texture log under +20 MB.

### 3. Make the offline renderer predict the game (S; tool only)

In `tools/render_offline.py` / `_blender.py`:
- `--normals` on by default (it exists since `ea425e6`);
- read `scenery_horizon.obj` beyond `--reach` (to 13 km; the sea sheet drawn first or with a depth bias, since EEVEE
  drew it over the land here);
- respect the game's draw distances (`performance.draw_m`, `draw_m_material`, `--lod far` by default) and drop shadows
  from kinds not in `performance.shadows` (`MoorCover`, `Tufts`);
- alpha clip at the material's `alpha_ref` instead of dither;
- a clear-sky preset (sun 50-60 degrees, Nishita, AgX Punchy) and a `--triple` option (three 77.75-degree cameras, as
  the rig).
Verify: re-render 47,500 and compare with Chris's in-game still from item 1.

### 4. Mountain low vegetation v2 (M; fps 0.5-1.5 ms estimated, load +1-1.5 s)

- **Atlas** `veg_moor` (our own, 2048 px, `pipeline/leafart.py` from CC0 grass/heather scans or procedural blades):
  tussock straw-over-green with seed heads; rush; heather twig mass; bracken frond; bilberry; gorse sprig with a few
  flowers (June). Levels near Loch Drummond's foliage (Y about 0.08-0.12) but warmer for straw.
- **Fringe** (`scenery.moor_cover.fringe`): two rows of crossed cards 0.25-0.5 m tall, 0-2.5 m from the edge, wherever
  the survey says grass verge or open moor at 0-2 m; skip mouths, gates, pavements and furniture feet. Kind `Tufts`
  (Full, no shadow, draw 100 m) or a new `MoorFringe` with the same settings.
- **Clumps** (`_moor_cover`): replace the leafy-blob looks with the new set; bands 2.5-10 m at 2.5 m² a clump,
  10-25 m at 8 m², 25-50 m at 30 m²; heights tussock 0.3-0.6 m, heather 0.15-0.35 m (wide, low); clump colour
  follows the ground drift it sits in; card bases vertex-coloured 0.6 rising to 1.0 by 40 % of the height.
- **Two levels** on `MoorCover` through the existing `ObjectLodding` plumbing: LOD0 to 60 m (+ radius), LOD1 single
  cross card per clump to 250 m. Detail: fringe Full, clumps High.
- **Cut-slope growth**: heather, bracken and grass cards on `moor_bank` faces at 1 per 2 m² (42,500 L, 53,500 L).
- Budget gate: Mountain view at Full under 750 k triangles and 420 objects; lap triangles under +1.2 M.
- Verify: renders at 42,500-53,500 vs the film; the "dots" gone (luma spread within 0.02 of the film's); fps at
  Windy Corner with Full against High (fringe on/off).

### 5. Ground on `L2IBLTERRAIN` (M-L; only if item 1(b) passes; 0.3-0.8 ms estimated)

- `pipeline/materials_json.py` `terrain_json`: four `albedoRough*Map` (world-planar, 2-4 m tiles), `normalAMap`,
  `normalBMap`, `mixSpecularMap` (R mix height, G specular), `patternMap` with `SPLATTERPATTERNRANDOM`, `SPLATTERVC`.
- `pipeline/vcol.py`: for terrain materials, write the splat in vertex colour (mid-grey flood = ground A straw grass;
  R heather; G green flush; B peat/stone) from `moor_mix`; for lowland grounds (R field grass, G verge grass, B soil).
  The km-scale drift then moves to `Material_Adjust` or the pattern map.
- Start with the four moor materials (the Mountain is 15 km of the lap and all ground), then `grass_verge`,
  `grass_terrain`, `field`, `bank`. Ground chunks stop splitting by material: fewer objects.
- Textures: about 30-40 MB (BC7 when texconv arrives; DXT5 until then).
- Verify in game: the Mountain stills of item 1 again; the Material Editor's live tweak of the pattern strength.

### 6. Light and sky defaults for race day (S; gated on item 1)

- `mist.enabled: false` by default (or a `variants/mist.scn`), since the films show clear tops; keep it as a weather
  variant.
- Adopt whichever of `fog_exp_half` / `haze_stock` Chris prefers from Windy Corner; then lower `far_land.haze_strength`
  if the game's fog is on.
- Write the rig profile (HDR, Track Detail, Auto Detail Framerate 60, shadows Medium, AF 16x) into
  `docs/performance.md` as measured.

### 7. `vcol_group` and BC5 normals (S; gated on item 1(a))

If `VERTEXCOLOR` works: `pbr.scenery.vcol_group: true` (ground, walls, hedges, roofs on IBL, sky-lit), then
`bc5_normals: true`. If it does not: item 5 is the only way the ground gets sky light.

### 8. Mountain edges (S-M)

- Mountain walls: a `stone_wall_moor` variant (darker slate, turf or ragged-stone top) for walls above
  `moor_bank_above_m`, from the film notes; the lap-wide lighter `stone_wall` stays for the lowlands.
- Hill fences and the Windy Corner-Kate's wall from survey rows (open since 12 Dec, `docs/scenery.md`).
- Guthrie's white-topped wall (43,060 R).

### 9. Lowland vegetation with the same kit (M)

Reuse item 4's atlas and clump builder for gorse banks (`gorse_banks` stretches), verge weeds and hedge-foot growth;
replace the leafy-blob shrub looks (v16q "gameboy bushes"). Gate as item 4.

### 10. Load-time reserve (S, only if item 1 says load is short)

In order: tufts off; walls LOD0 detail off (`near_detail.walls`); trees' leaf clusters to 250 m. Each about
0.3-1 M lap triangles.

**Order and why.** 1 first: six builds are unseen and the Mountain question is finally settled only by in-game
stills. 2 and 3 cost nothing at run time and make every later judgement honest. 4 is the biggest Mountain gain that
does not depend on an unknown. 5 is the biggest gain overall but waits on a ten-minute test. 6-7 are switches.
Keep the Mountain view under 750 k triangles and the lap under about 15 M triangles until load is measured.

---

## Delta to the north star (by area, ranked by how far it holds the course back)

| Rank | Area | Missing or wrong | Plan item |
| --- | --- | --- | --- |
| 1 | Frame rate and load unproven | no fps or load since v12; 13.9 M lap triangles; per-pixel additions untested | 1, 10 |
| 2 | Ground surfaces (Mountain first) | legacy two-stage with a 25 cm macro and a 2 m chroma grain; no mid-scale mosaic; no sky light; colour too saturated and mustard | 2, 5, 7 |
| 3 | Low vegetation | Mountain clumps sparse leafy blobs with no shadow, bare first 2.2 m; lowland shrubs painted blobs | 4, 9 |
| 4 | Light and sky | mist shells on by default; haze and fog untried; HDR rig profile unmeasured | 6 |
| 5 | Nothing seen in game since v16q | `ObjectLodding`, IBL scenery, road maps, contact darkening, landmarks, hedges | 1 |
| 6 | Offline judgement tool | no far land, no normals, wrong shadows and alpha by default: renders mislead on the Mountain | 3 |
| 7 | Mountain edges | wall tone and tops, hill fences, Guthrie's | 8 |
| 8 | Building detail | flat windows, no reveals; iconic places unseen | audit 3.4 |
| 9 | Crowds, branding | flat crowd cards; hoardings rotated, not placed from films | later |
| 10 | Road shape and package | Barregarrow, junction radii, Braddan island (Chris); `.rfcmp`, AI paths | Windows list |
