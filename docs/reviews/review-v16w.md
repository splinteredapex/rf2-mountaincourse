# Review of full-lap v16w (13 Dec 2026)

Written 13 Dec 2026, late morning, by a review session (Opus; read-only; this file is its only repo output). Nothing
was built, exported or installed; ModDev and rFactor 2 were not opened. Follows `review-v16v.md` and
`evaluation-20261213.md`.

v16w stacks every merge since v16v (`build/lap/CHANGES.md`): Braddan island and layout, Quarterbridge paint and the
lap-wide paint pass, junction surfaces on IBL, CC0 scanned textures, branding images and the TT sign, the Grandstand
tower reshape, Mountain look v2 (moor mosaic, moor plants, straw grass, darker walls, mist off), the renderer update,
pit lane and footpath colour, building sites as grass, hedges and walls, buildings, the Bungalow footbridge and tram.
Built about 09:00, exported by 10:16, installed in ModDev. **Not driven. Nothing since v12 has a measured load time or
frame rate; v16r to v16w (six builds) are unseen in the game.** Chris drives at 20:00.

Read: `CLAUDE.md`, `build/lap/CHANGES.md`, `out/logs/build_v16w.log` against `build_v16v.log`, `film_check_v16w.log`,
`export_v16w.log` (head, tail, grep), `install_v16w.log`, `docs/reviews/review-v16v.md`,
`docs/reviews/evaluation-20261213.md`, `docs/handoff.md`, `docs/windows-findings.md` (load times, run 12 frame rate,
"For the Python pipeline"), `docs/offline-render.md`, `docs/car-run-20261213.md` (summary only), the v16w `.scn`,
`objects.csv`, `draw_budget.csv`, `junctions.csv` against `out/backup/build_lap_v16v/`, the new material JSONs and
`textures/materials.json`, the `.tdf`, `out/film_check/v16w/*` and `history.csv`, `config/course.yaml` (moor and
islands), `config/track.yaml` (draw and detail), `config/materials.yaml`, `pipeline/build_track.py` 955-1210,
`windows/export_gmt.py` (LOD lint).

Words: **SEEN** = read in a file, log, mesh, texture, render or film frame; **COMPUTED** = worked out here with
throw-away scripts (session scratchpad, not in the repo); **ESTIMATED** = my judgement. Stations are metres along the lap.

Sources credited: the 2023 onboard lap (`work/video_2023/survey/frames/s_NNNNN.jpg` at 1,900, 1,960, 2,620, 12,240,
16,100, 47,500, 49,500, 52,120, 55,360, 60,640; looked at and measured here, never copied); the survey rows from it and
from the Harrison 2025 onboard (`data/roadside_survey.csv`, `data/road_paint_survey.csv`); OpenStreetMap (ODbL) via
`build/lap/junctions.csv` and `buildings.csv`; Poly Haven and ambientCG (CC0) per `assets/cc0/CREDITS.md`; the branding
sources in `assets/branding/SOURCES.md`. Renders: the ten in `out/renders/iconic_v16w/` (main session) and six made
here in `out/review_v16w/` (`windy_52120_sat1`, `braddan_2600`, `quarterbridge_1950`, `moor_47500`,
`ballacraine_12215`; not for committing, some hold hoarding logos).

Limits: the offline renderer (`docs/offline-render.md`) predicts the game's saturation within 0.03 on the v16q
lowland captures, but its grade was fitted there, on legacy shaders; it does not draw IBL lighting, fog, mipmaps,
pop-in, frame rate or load time. The film camera rides about 2 m up behind the rider; film-to-station placing is good
to about 20 m (worse in places: the 55,360 frame shows Creg-ny-Baa much further off than the render at 55,370).

## 1. Summary, most important first

1. **Nothing found that should stop the track loading** (SEEN, COMPUTED). 11,693 instances, longest name 31
   characters, none over, no duplicates; 286 two-level instances (Walls 184, MoorCover 102), every one with exactly
   two `MeshFile` levels and LOD0 `LODOut` equal to LOD1 `LODIn`; the export's own lint passed ("286 LOD1 levels",
   no "LOD RANGES WRONG"); all 11,979 `MeshFile` GMTs present (26 extra GMTs are the `Mist` shells kept for
   `variants/mist.scn`); export exit 0, preflight clean, "No geometry issues found"; every texture the 48 material
   JSONs name is in `Assets/MAPs`; `road_mouth` and `road_side` are in the `.tdf` road feedback line. The closed-lap
   fix is right (below). The install log no longer reports false "edited in ModDev" files (review-v16v finding 10:
   fixed).
2. **The numbers in the handoff are right; the "runs 21" is not bare runs** (SEEN). Worst 180-degree view at Full
   1,218,225 triangles and 870 objects (2,000 m; 81 % and 73 % of budget); lap 14,812,463 triangles; textures 588.1 MB
   (479 DDS; 59 % of 1 GB); film check edges 96.8 %, buildings 92.3 %. The 21 are runs of 30 m or more **where the
   built edge disagrees with the film**; bare runs over 100 m with no edge are **0** on both sides.
3. **The Mountain's yellow is mostly the renderer's grade on a film-matched albedo, but the game will probably show
   the same, and the patchiness and dark dots are the assets** (COMPUTED). The moor albedo `b_scrub` averages sRGB
   134, 125, 93, saturation 0.30, and its grain `d_moor` is now luminance-only (|R-G| 1.6), matching the 2023 film's
   moor pixels (120-133, 119-128, 86-102, saturation 0.24-0.31). Rendered at saturation 1.0 the moor at Windy Corner
   reads 0.27-0.28 (film 0.28-0.31); with the default grade (x1.5) it reads 0.47-0.49. But that grade was fitted to the
   game's own captures on the same legacy shader family, so it is the renderer's best prediction of the game: the
   material was matched to the film's **pixels**, not to "film pixels divided by the game's tone". Patchiness is
   independent of the grade: luma spread 0.20-0.22 in the render against 0.05-0.10 in the film, from the 7-40 m colour
   drifts and **dark clumps carried as one-card LOD1 out to 250-375 m** where the films show smooth, even slopes
   (47,500 and 52,120). Chris judges it in the game tonight; the fixes are cheap (section 5).
4. **Load time is unchanged in the estimate, still at the pass mark** (COMPUTED, ESTIMATED). Against v16v: lap
   triangles 15.05 M to 14.81 M (-1.6 %: hedge near detail -1.16 M, moor plants and fringe +1.02 M), GMT folder
   3.97 GB to 4.05 GB (+2 %), textures 516 MB to 588 MB (+14 %), collision 1.33 M to 1.34 M triangles (cache about
   81 MB). Warm scene load, scaled from the 11-12 s measured at about 8.4 M triangles: **about 16-21 s, central
   about 19 s, against the 20 s pass mark**; cold over 100 s likely. The biggest single geometry lever is now
   `MoorCover` (1.26 M lap triangles), not tufts (0.35 M).
5. **Frame-rate risk moved to the Mountain's alpha cards, and it has a no-rebuild test** (ESTIMATED). Mountain views
   stay light in counts (worst 618,394 triangles / 367 objects at 48,750; 586,089 / 345 at 50,750), but they now carry
   about 39-45 k triangles of alpha-tested moor cards and 3.6-4.3 k of straw fringe right beside the camera on the side
   screens. Alpha test disables early depth rejection on those draws, so cost scales with screen area, not triangles.
   Track Detail Full to High drops the fringe and tufts; High to Medium drops `MoorCover` too (`VisGroups` 33 and 34,
   SEEN in the `.scn`). That gives Chris a three-step fps test at Windy Corner with no rebuild.
6. **Junction side roads: eight lengthened or shortened, all explained, no lap-wide sprawl** (COMPUTED). Of 385
   junction rows, widths, mouths and classes are unchanged; 8 side roads changed built length (36,337 m to 37,371 m in
   all): Braddan A23 14 to 299 m (the intended fix), Ballacraine St John's Main Road 24 to 298, Alexander Drive
   (1,700 L) 59 to 249, Westbourne Road 16 to 150, Barrule Park 37 to 149, two service roads to 59, 59,842 L 14 to 31;
   High View Road 149 to 95. Each is a real arm the rider sees; all within the 300 m cap. Two Braddan rows moved 1-2 m
   (2,629 to 2,627, 2,639 to 2,640). The road-joining change also split side roads by material: collidable `SideRoads`
   objects 149 to 300 (same triangles, +17 objects in the worst view).
7. **New materials: two first uses on IBL, both unseen in the game** (SEEN). `road_mouth`, `road_side` on
   `L2IBLSTANDARDBLEND` (first use on this track; stock precedent 12 materials at Loch Drummond): albedo on UV_B (2 m),
   Overlay map on UV_A (64 m), `VERTEXCOLOR` off. They meet `road_asphalt` on `L2IBLROAD` and the legacy, doubled
   `tarmac_*` surfaces, so a tone step at the mouth join is possible and they will not take the road's wet or groove
   response in rain. `bld_brand` is a cut-out on `L2IBLSTANDARD` through the albedo's chroma-key flag, the same untested
   path as the tree crowns moved to IBL in v16v: the drive is the first sight of IBL cut-outs at all. `veg_moor`
   (cut-out, `alpha_ref` 191) and `wall_moor` stay on legacy shaders: low risk.
8. **Film coverage held and the building gap closed** (SEEN). Edges: film 82.3 / 82.9 %, film-open 10.0 / 10.3 %,
   map 3.3 / 2.9 %, old log 0.2 / 0.0 %, rule 4.2 / 3.9 % (L / R); unchanged from v16v. Against the films: edges
   agree 96.7 to 96.8 % (Mountain 98.2 %); buildings present 89.5 to 92.3 % (Ballacraine-Ballaugh 84.5 to 91.4 %,
   Mountain 89.7 to 94.8 %); runs 22 to 21; heights now checked, 94.7 % within class. One station-side left "agree":
   2,620 R, the Braddan island (the wall is measured from the new island kerb; ESTIMATED to be a checker artefact).
9. **Braddan, Quarterbridge and the tower read right in kind** (SEEN in renders against the film). Braddan 2,600: white
   railings on a low wall left, tall rubble retaining wall with people right, give-way dashes and triangle across the
   course at about 2,623, the oak before the red-brick house, Metzeler-style boards ahead: all as the film at 75.7 s.
   Quarterbridge 1,950: OKELL'S / FINE ALES in serif on the buff end, give-way with triangle, Peel Road hatched island,
   red water-filled barriers. The Grandstand tower now has the brick block, glazed box and RST / Monster / Sure
   logos; the three-claw banner's presence today is ESTIMATED (2010 Street View).
10. **The closed-lap fix in `build_track.py` (`dee9ed1`) is correct** (SEEN). `pe0`/`pn0` (the pre-island line) are now
    trimmed with the other per-station arrays, so `ease_shift` gets 60,791 rows, not 61,991. `width0` is not trimmed
    but is only used before the trim (`shaded_road`, line 1040). Build reports closed lap, closure 0.01 mm, length
    60,790.1 m unchanged, 12,158 waypoints, AI lap 18:56.0 to 18:56.1 (the island).

## 2. Load and run risk

### 2.1 Checks

| Check | Result | Evidence |
| --- | --- | --- |
| Instance names | 11,693; max 31; 0 over; 0 duplicates | COMPUTED over the `.scn` |
| `MeshFile` names | stems up to 31; files up to 35 with `.gmt` (as in builds already loaded) | COMPUTED |
| Two-level pairs | 286 (Walls 184, MoorCover 102); all 2 levels; LOD0 Out == LOD1 In 286 / 286 | COMPUTED; export lint line 45 |
| Hedges | single level now (near detail dropped); no Hedges pairs in the `.scn` | COMPUTED |
| GMTs | 11,979 referenced, all present; 26 extra (`Mist_*`, for the variant) | COMPUTED |
| GMT folder | 4.05 GB (3.8 GiB) | COMPUTED |
| Textures named by the JSONs | all present in `Assets/MAPs` | COMPUTED |
| `.tdf` | `road_side`, `road_mouth` on the road feedback line; three stock-token notes, as before | SEEN |
| Export | exit 0; preflight; "No geometry issues found"; packed quads with 3,175 collision meshes left as triangles | SEEN |
| Install | no "edited in ModDev" false alarm | SEEN |
| Pre-existing warnings | "bend tighter than the corridor"; 7 "Bridge: Mountain Road" landmarks not found; 101 verge steps over 1 m | SEEN; identical in v16v |

### 2.2 Triangles, files, load

| | v16v | v16w | Note |
| --- | --- | --- | --- |
| Lap triangles | 15,053,477 | 14,812,463 | Hedges -1,161,040; MoorCover +926,460; MoorFringe +92,802; Shrubs -113,228 |
| GMT files / folder | 11,895 / 3.97 GB | 12,005 / 4.05 GB | side roads split by material (+151 objects), Hedges LOD1 levels gone, 26 mist GMTs for the variant |
| Collision | 1,332,430 tris, 3,024 objects | 1,340,253 tris, 3,175 objects | SideRoads 149 to 300 collidable objects |
| Textures | 516.1 MB, 467 DDS | 588.1 MB, 479 DDS | moor mosaic 4096 px, CC0 scans, branding atlas, `hedge_mass`, junction maps |
| Worst view Full | 1,216,950 / 853 | 1,218,225 / 870 | 2,000 m both |
| Worst Mountain view | 609,211 / 348 (46,000) | 618,394 / 367 (48,750) | MoorCover 17 k to 39-45 k triangles in view |

Warm load (ESTIMATED): v16v's 16-21 s band stands; this build trades 0.24 M triangles for 72 MB of textures, about
even. Cold load: collision cache unchanged (about 81 MB), so the cold penalty should be as v16v's (unknown; over 100 s
plausible). If the warm load is over 20 s, the levers in order of size: `scenery.moor_cover.v2.enabled: false`
(back to v1: about -0.93 M), `near_detail.tufts.enabled: false` (-0.35 M), then wall near detail; each needs a rebuild
and GMT export. **Changing `MoorCover` draw distance alone in the `.scn` is not safe**: its LOD ranges are written into
the GMTs too (export lint), so re-export after any change.

### 2.3 Frame rate (ESTIMATED)

Target: a consistent 60+ fps on RTX 3080 rigs at 7,680 x 1,440. The test PC (RX 7900 XTX, same three screens) is
roughly 1.6-1.8 times a 3080 in raster work, so read **about 100-110 fps as the floor on the test PC** at the worst
places, and look at the 1 % lows, not the median. Last measured (v12, 8 Dec): median 234 fps, 5 % of seconds below
167, at 8.4 M lap triangles and legacy shaders.

| Item | Where | Cost (ESTIMATED) | Test with no rebuild |
| --- | --- | --- | --- |
| Moor fringe (straw cards 0-2.5 m) | Mountain, side screens | mid: large screen share, alpha test | Full to High |
| Moor plants LOD0 (to 60 m) and LOD1 (to 250 m) | Mountain | low-mid | High to Medium |
| Tufts | lowland verges | low-mid | Full to High |
| Foliage on IBL (v16v), now with IBL cut-out logos | Glen Helen, Ballaugh, Lezayre, start | highest per pixel, unmeasured | `pbr.scenery.legacy` list, `--skip-gmt` |
| Crowds and caravans at Windy, Bungalow | Mountain | low | Detail Medium drops Crowds |

## 3. Closeness to reality (films first)

| Place | Film (2023) | v16w render | Verdict |
| --- | --- | --- | --- |
| Quarterbridge 1,900-1,960 | 53.2 s: The Nook (white, art-deco) left behind a red Motul board, double yellow left; 57.9 s: mini-roundabout disc, give-way dashes on the Peel Road arm, stone pillars and railings right | 1,950: OKELL'S / FINE ALES serif on the buff pub, give-way with triangle across the course, Peel Road hatched island, red water-filled barriers both sides; The Nook built (1,910 L, flat-roofed white) but reads grey in shade | Paint now as Chris's aerial; the give-way across the rider's own lane at 1,941 is not visible in the 57.9 s frame (taken past it): check on the drive. Red barrier, not Motul boards (partner art stays private; fine) |
| Braddan 2,560-2,640 | 75.7 s: white steel railings left, the oak on a kerbed grass island before the red-brick house, give-way dashes across the course, blue mini-roundabout sign left, Metzeler boards ahead | 2,600: railings on a low stone wall left, rubble retaining wall with people right, give-way dashes and triangle, oak before the red-brick house, boards ahead; a wide right mouth (A23 now 299 m) | Right in layout. The island kerb itself is not visible from 2,600: Chris checks size and kerb feel. A "Kirk Michael (A1)" fingerpost on the right is from the map; not in the frame (unchecked) |
| Ballacraine 12,215-12,240 | 245.9 s: low stone wall with crowd and white chairs left; hedge bank right; white buildings ahead | crowd behind a wire fence and blue boards left, hedge and gate right, white Ballacraine Hotel ahead, boards across the straight-on | Kind right; the left edge reads fence where the film has a low stone wall at this frame (ESTIMATED: may be 20-30 m placing) |
| Mountain 47,500 | 985.8 s: smooth even olive-tan slopes, no visible clumps; dark slate wall with turf top right; green verge strip, straw grass and wire fence left; sea at the left horizon | right wall mid-grey rubble with turf; dark clump cards scattered up the slope to the skyline; lime verge strip; sea at the horizon | Wall height and position right; wall tone lighter than the film's dark slate. The clumps beyond about 30 m are the largest error: the film shows none |
| Bungalow 49,500 | 1,025.5 s: smooth hillside left, crowd behind fence with vans right | crowd and vans right on a bank, tram line and footbridge left in the distance, clumps on the slopes | Right in kind; same dots |
| Windy Corner 52,120 | 1,076.6 s: marshal shelter and bend sign left, wire fence, open moor, hill ahead, sea left | windsock right, crowd and caravans left, large car park ahead right, moor clumps | Placing differs (the render bends right; the film runs straight): compare in the game. Moor colour section 3.1 |
| Grandstand 60,650 | 1,264.5 s (placing doubtful: the tower is far off in the frame) | brick tower with glazed box and logos left; on the right a large flat green mass beside the road | The green mass also appears at Braddan and Quarterbridge (near tree crowns seen from inside, ESTIMATED): check whether the game shows it |

### 3.1 The moor colour: material or renderer?

| Measure (vegetation pixels, lower 65 %) | Film 2023 | Render, default grade | Render, saturation 1.0 |
| --- | --- | --- | --- |
| Windy 52,120, whole frame: mean sRGB, saturation | 132, 128, 95; 0.28 | 161, 164, 87; 0.47 | 162, 164, 119; 0.27 |
| Windy, right half | 120, 119, 86; 0.29 | 162, 163, 83; 0.49 | 163, 163, 118; 0.28 |
| Hill ahead | 133, 125, 102; 0.24 | 179, 186, 118; 0.36 | 180, 184, 143; 0.23 |
| Luma spread (whole frame) | 0.099 | 0.203 | 0.219 |
| Bungalow 49,500: mean, saturation | 123, 119, 86; 0.30 | 169, 182, 98; 0.46 | not rendered |

Reading (COMPUTED, then ESTIMATED): the albedo is at the film's colour; the renderer's grade (x2 exposure, x1.5
saturation, blue x0.8) turns it yellow. That grade is a fit to the game on v16q's legacy materials, and the moor is
on the same legacy two-stage shader, so the game will probably show it **yellow and too bright as well**; if the game
instead shows it calm, the grade does not transfer to low-chroma straw tones and the renderer, not the material, needs
the fix. Either way, the luma spread is twice the film's at both grades: that part is the material (colour drifts) and
the clump cards. Also G slightly above R in every render, where the film has R above G.

## 4. Film coverage (CLAUDE.md)

| Side | Film | Film "open" | Map | Old log | Rule (rest) | Bare runs over 100 m |
| --- | --- | --- | --- | --- | --- | --- |
| Left | 82.3 % | 10.0 % | 3.3 % | 0.2 % | 4.2 % | 0 |
| Right | 82.9 % | 10.3 % | 2.9 % | 0.0 % | 3.9 % | 0 |

SEEN (build log); rule share COMPUTED as the remainder. Unchanged from v16v. Checked against the films
(`out/film_check/v16w`): 12,063 station-sides, edges agree 96.8 % (wrong 119, missing 80, far 83, extra 108); buildings
present 92.3 % of 764; 21 runs of 30 m or more not agreeing (v16v 22: only 23,910 R, Kirk Michael north terrace, moved
to agree). Longest: 16,030-16,160 L, 130 m, built fence where the survey class is "open"; frame s_16100 shows an open
verge and hawthorns, no fence visible (the survey note mentions a wire fence, truncated): low cost either way. Heights
(new): 94.7 % within class; weakest `hedge:note` 78.6 % (59 below), `bank:note` 87.1 %, `bank:mid` 88.0 % (84 above).

## 5. Reliability and CHANGES accuracy

- CHANGES says the worst Mountain view went 507 k to 521 k; `draw_budget.csv` gives 618,394 (45-50 km, at 48,750) and
  586,089 (50-55 km). Both are under the 750 k gate; the CHANGES figure is probably from an intermediate build.
- The build log's two-level line names kinds `['Hedges', 'MoorCover', 'Walls']`, but the `.scn` has no Hedges pairs
  (hedge near detail dropped). Harmless: the line lists kinds configured, not kinds used.
- `junctions.csv`: changes as in finding 6. Nothing unexpected.
- No generated file edited by hand seen.

## 6. Previous findings: state now

| Source | Finding | State |
| --- | --- | --- |
| v16v 1 / plan 1 | Nothing seen in the game; load and fps unmeasured since v12 | **Open** (six builds) |
| v16v 2 | Load time moved the wrong way | Held: -1.6 % triangles, +14 % textures |
| v16v 3 / plan 5 | Hedge near detail costs 1.6 M for nothing | **Fixed**: dropped; hedge form changed instead (shoulder, wandering crown, `hedge_mass`) |
| v16v 4 / plan 3 | Hedges at the top of their class | **Fixed**: class centres; 94.7 % within; height check in the film check |
| v16v 5 / plan 4 | Contact darkening lost on IBL materials | **Fixed**: skipped where `VERTEXCOLOR` is off (380 objects) |
| v16v 7 / plan 8 | Footbridge shape, chapel glazing, lettering | **Fixed in data** (trestles and stairs, Y-tracery and diamond leading, serif atlas); unseen in game |
| v16v 9 | Per-pixel cost | **Grew**: moor cards and fringe added before the fps figure |
| v16v 10 / plan 6 | Install false alarm | **Fixed** |
| v16v plan 7 | Wall tone, copings | **Fixed in data** (foot fade at 40 %, flat copings, lighter stone); Braddan wall in deep shade in the film too |
| v16v plan 9 | Edge regression check | **Fixed** (`regressions.csv`; 1 station-side) |
| v16v plan 10 | Braddan island | **Done** (Chris approved) |
| Evaluation item 2 | Moor ground v2 | Done: mosaic, luminance grain, colour at the film's pixels (see 3.1) |
| Evaluation item 4 | Moor plants v2 | Done; reads as dots beyond about 30 m |

## Chris's drive (20:00): additions to the handoff checklist

The handoff list stands. Three additions, all without a rebuild:

1. **Mountain fps in three steps** at Windy Corner and the Verandah: Full, then High (fringe and tufts off), then
   Medium (moor plants off). Write the fps beside each. This prices the new cards directly.
2. **Mountain still at 47,500 at Full**: are there dark dots up the slopes to the skyline? Is the moor yellow? These
   decide between "material" and "renderer" (3.1).
3. **Junction mouths at Quarterbridge, Braddan, Ballacraine**: a brightness or colour step where the mouth meets the
   course; tree crowns and the tower logos with clean cut-out edges (first IBL cut-outs seen).

Fallbacks: refuses to load: `performance.lod.object_lodding: false` (unchanged). Slow load: `scenery.moor_cover.v2.enabled:
false` first (the largest lever now), then `near_detail.tufts`.

## Delta to the north star

The most realistic rFactor 2 model of the TT Mountain Course possible, at pass/fail frame rate and load time. Ranked by
how far each holds the course back.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load unproven** | No measurement since v12 (8.4 M triangles, legacy shaders); now 14.8 M, IBL foliage, alpha moor cards; warm load estimated 16-21 s against 20 s | 2 |
| 2 | **Height profile 30 m late** | Crests and compressions arrive about 30 m after the real road, lap-wide (car run, 13 Dec); fix in v16x | `docs/car-run-20261213.md` |
| 3 | **The Mountain's look** | Moor colour likely too yellow in game; colour patches 2x the film's spread; dark clump cards on slopes the films show smooth; lime verge strip; walls lighter than the film's dark slate | 3, 3.1 |
| 4 | **Six builds unseen** | IBL scenery and cut-outs, `L2IBLSTANDARDBLEND` mouths, road maps, wear overlay, `ObjectLodding`, contact darkening, all landmarks | 1 |
| 5 | **Lowland vegetation form** | Hedges now shaped and clumped but unseen; shrub atlas still painted blobs; v16q complaint of low-poly bushes untested | evaluation 4 |
| 6 | **Light and sky** | Mist off by default; fog and haze variants untested; HDR profile not judged since "1997" (v16q) | handoff |
| 7 | **Ground on IBL** | Moor and fields on the legacy shader; `L2IBLTERRAIN` with vertex-colour blend untested (Material Editor test pending) | evaluation 5 |
| 8 | **Village and landmark detail** | Buildings present 92.3 %; windows flat; the "green mass" near crowns at the start, Braddan, Quarterbridge (render) unexplained; Windy Corner and Creg placing to check | 3, 4 |
| 9 | **Road surface consistency at junctions** | Mouths on a different shader from the course; no wet response; step at the join possible | finding 7 |
| 10 | **Measured bumps** | 21 measured bump stations from the car run unused (one pass) | car-run doc |
| 11 | **Pits, AI, package** | Pit waypoints in a race, `.aiw` path speeds, `.rfcmp` | windows-findings |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Who | Item | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris, 20:00 | **Drive and measure** | Warm and cold load; fps at the 2 km view, Glen Helen, Ballaugh, Ramsey and Windy Corner at Full / High / Medium; stills at 42.5-53.5 km; the checklist above | A "Run" section in `windows-findings.md` with the figures and the trace | S | none |
| 2 | Main session, v16x | **Height profile 30 m shift** (already in progress) | As `docs/car-run-20261213.md`; then re-run the car-run compare against the new build | RMS against the car profile falls; vertical-g list moves 30 m earlier | S | none |
| 3 | Main session, before or with v16x | **Moor clumps: no dots on far slopes** | Stop LOD1 clumps beyond about 60-80 m on open slopes (or make far cards the ground's own colour at foot 1.0 and half the height), keep LOD0 to 60 m; drop the 25-50 m band density to match the films (none visible past about 30 m at 47,500); re-export the MoorCover GMTs | Renders 47,500, 49,500, 52,120 at Full: luma spread within 0.03 of the film's; lap triangles down | S | lowers |
| 4 | Main session, after item 1 | **Moor colour from the game, not the film's pixels** | If the game shows the yellow: set the moor `tint_mul` so the rendered (graded) saturation lands at 0.28-0.31, about albedo saturation 0.20, R slightly above G; halve the drift contrast of the mosaic's 7-40 m colour layer. If the game shows it calm: refit the renderer's grade on Mountain captures instead | Game still against s_47500 and s_52120: saturation within 0.05, luma spread within 0.03 | S | none |
| 5 | Main session, after item 1 | **Act on the numbers** | Load over 20 s: moor v2 off or item 3 first, then tufts. Fps short on the Mountain: fringe to High-only density or 1 row; elsewhere foliage to legacy | Second timed load; fps table | S-M | lowers |
| 6 | Main session | **Mountain walls and verge** | `wall_moor` towards the film's dark slate (measure the 47,500 frame's wall in sun and shade); the lime verge strip at the road edge to the moor straw-green | Render 47,500 against 985.8 s | S | none |
| 7 | Main session, after item 1 | **IBL cut-outs and mouth shader** | If cut-outs show card edges: add the alpha-test path the stock IBL foliage uses, or move `bld_brand` and crowns back to legacy. If mouths step: move `road_mouth` to `L2IBLROAD` with the course's maps | Stills at Quarterbridge and the start | S | none |
| 8 | Main session | **Unexplained green mass in near crowns** | Find which kind draws the large flat green faces at 60,650 R, 2,600 and 1,905 L in the renders; check against the game first | Game still at the start line | S | none |
| 9 | Main session | **Bumps from the car run** | After a second pass, place the 21 measured bump stations | Car-run compare | M | none |
| 10 | Main session | `L2IBLTERRAIN` moor test | The Material Editor test from evaluation item 1(b), then ground v3 | Evaluation 5 | M-L | mid |

**Order.** 1 first: six builds wait on it, and every look decision on the Mountain needs one game still. 2 is in
progress and is the largest driving error. 3 is cheap, lowers triangles, and removes the most visible Mountain error
whatever the colour verdict. Do not add more alpha cards or foliage until item 1 gives the Mountain fps.
