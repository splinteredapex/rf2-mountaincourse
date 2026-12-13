# Review of full-lap v16v (13 Dec 2026)

Written 13 Dec 2026, early morning, by a review session (Opus; read-only; this file is its only output). Nothing was
built, exported, installed, run in the game, committed or pushed; ModDev was not opened. Follows `review-v16u.md`.

v16v is the stacked photo-realism build Chris approved on 13 Dec: ground merge and per-material draw distances,
the first two-level instances (`ObjectLodding`, 378 walls and hedges), near-detail walls and hedges, verge tufts,
contact darkening, the four extra road maps, 30 scenery materials on L2IBLSTANDARD, the landmark pass, and village
repair marks removed. It was built and installed overnight (export ended about 04:08, install 04:09) and **has not been
driven. v16r to v16v (five builds) are all unseen in the game; the last warm load and frame rate are from v12.**

Read: `CLAUDE.md`, `docs/handoff.md`, `build/lap/CHANGES.md`, `build_info.yaml`, `out/logs/build_v16v.log` against
`build_v16u.log`, `export_v16v.log` (tail, grep, per-file lines), `install_v16v.log`, `film_check_v16v.log`,
`out/film_check/history.csv`, `out/film_check/v16v|v16u/accuracy.csv`, `docs/reviews/rf2-capability-audit.md`,
`docs/reviews/review-v16u.md`, the v16v `.scn`, `objects.csv`, `road_age_items.csv`, the 45 material JSONs, the GMTs in
`out/SnaefellMountain/Assets/GMTs`, `config/track.yaml`, `config/course.yaml`, `config/materials.yaml`,
`windows/export_gmt.py`, `windows/build_mod.py`, `pipeline/materials_json.py` and parts of `pipeline/scenery.py`; the same
files in `out/backup/build_lap_v16u`.

Words: **seen** = read in a file, log, mesh, render or film frame; **computed** = worked out here with throw-away
scripts (in the session scratchpad, nothing saved in the repo); **estimate** = my judgement. Stations are metres along
the lap.

Sources credited: the 2023 onboard lap (`work/video_2023`, frames pulled with ffmpeg at 54.5, 55.8, 74, 358, 488.7,
651.8, 669.5, 956, 1030.5, 1076, 1144 and 1261 s; kept private in the session scratchpad, described here, never
copied) and the survey rows from it and from the Harrison 2025 onboard (`data/roadside_survey.csv`); OpenStreetMap
(ODbL) and Overture/Microsoft footprints via `build/lap/landmarks.csv`; Geograph and Wikimedia Commons photographs as
cited in `config/landmarks.yaml`; Poly Haven and ambientCG (CC0) textures. Renders: `tools/render_offline.py`
(Blender 4.2), 17 stills in `out/review_v16v/` (not to be committed: some hold hoarding logos).

Limits: offline renders have a fixed sun and sky, use LOD0 unless `--lod far`, and do not draw the road's details,
wet, groove or marble maps, the IBL lighting, fog, pop-in, frame rate or load time. The film camera rides above and
behind the rider (about 2 m up), so it sees over hedges a car driver cannot; the film alignment is good to about 20 m.

## 1. Summary, most important first

1. **The `ObjectLodding` pairs are consistent everywhere I could check, so a load refusal from range mismatch is
   unlikely** (seen, computed). All 378 pairs (196 Hedges, 182 Walls) have exactly two levels, LOD0 `LODOut` equal to
   LOD1 `LODIn` in the `.scn`, the same float32 values present in both GMT binaries, no `CollTarget=True` on any level,
   and every one of the 11,895 `MeshFile` lines has its GMT (none missing, none orphaned). No collidable object is
   two-level (walls and hedges collide through the separate `CollSolid` proxies). LOD1 spans keep v16u's far
   distance exactly (Hedges_001 1,050.9 m before and after). Residual risk: the keyword itself has no stock precedent
   ("stock use not measured", audit) — the ranges are disjoint, so the worst case if the game ignores it is both levels
   drawn in turn, not doubled.
2. **Load time is now the biggest unknown, and the build moved it the wrong way by about a quarter** (seen, computed).
   Lap triangles **12.16 M -> 15.05 M (+24 %; +79 % since the last load was timed at about 8.4 M)**; GMT folder
   **3.97 GB** (about 0.75 GB of it new in v16v, estimated from 266 bytes a triangle: walls and hedges LOD0 near
   detail about 0.47 GB, LOD1 copies 187 MB, tufts 83 MB). Collision unchanged (1.33 M triangles, about 81 MB of cache),
   files fewer (12,707 -> 11,895 GMTs). Scaling the 11-12 s warm load of v12-v16a by bytes (x1.4) or triangles (x1.8)
   gives **about 16-21 s against the 20 s pass mark** (estimate). The near detail is most of the growth.
3. **The near-detail hedges cost 1.6 M lap triangles and barely change what the eye sees** (seen in renders,
   computed on meshes). LOD0 hedges and walls hold 2.32 M triangles against 0.73 M for the plain LOD1 copies. At Cronk
   y Voddy 16,780 the v16v and v16u renders show the same flat-topped hedge slabs; on the meshes the LOD0 hedge is
   0.07-0.13 m taller at the median and no more ragged on top (Hedges_067, Hedges_132). The wall near detail does show
   (batter, foot darkening, a cap) at 32,300. So the pop at the switch is small (about 1 px at 200 m, estimate), but so is
   the gain for the load-time cost. Review-v16u rank 4 (hedge form) is **still open**.
4. **Hedges are drawn at or above the top of the survey's height class, lap-wide** (seen in code and data).
   `SURVEY_EDGE` draws "low" (under 0.8 m) hedges at 1.0 m, hedge banks at 1.2 m, sod banks at 0.9 m, and "mid"
   (0.8-1.5 m) hedges and hedge banks at 1.6 m. The survey logs about 19 km of row-length "low" and 45 km "mid" for these
   edges. At a 1.15 m driving eye this decides whether the fields show over the hedge (Cronk y Voddy left, 2023 358 s:
   the film notes "clipped hedge, mid"). The film check does not test heights, so this never shows in the 96.7 %.
5. **Contact darkening is lost on the race kit and fences moved to IBL in the same build** (seen). Agent B's object
   darkening wrote vertex colour into barrier_yellow (138,912 vertices), air fences, barrier_grey, bale wrap, awnings,
   the timber fence and doors, but Agent C's IBL JSONs for those materials have `VERTEXCOLOR: @Undef`. CHANGES ("None
   carries vertex colour") was true before the merge, not after. The ground side, walls and hedges stay on the legacy
   shader and do show it.
6. **Village repair marks are gone; edges and buildings held** (seen, computed). Repairs in Kirk Michael and Ramsey
   (22.8-24.1 and 37.5-38.7 km): 47 -> 0 (gullies and covers kept); lap 260 -> 24. Film check: edges 96.6 -> 96.7 %,
   buildings 89.5 %, runs over 30 m 22; **7 station-sides moved to agree and none away** (23,410 L, the new chapel among
   them). Kirk Michael at 23,380 now has the stone chapel at the left pavement with round-arched windows and a green door
   (2023 488.7 s), and no black crack seal.
7. **Landmarks: right in kind, a few shapes off** (seen). Grandstand tower (brick core, glazed lettered top, mast) and
   the Quarterbridge pub (buff end, OKELL'S, hipped slate) read right; the Braddan oak now stands in front of the red
   house as the film shows; the windsock at Windy Corner is there. Off: the Bungalow footbridge is a box truss on two
   vertical stair towers, where the 2023 film (1030.5 s) shows long stairs running down parallel to the road at both
   ends; the chapel's windows are blank dark fills (the film shows white glazing bars); the pub lettering is visibly
   pixelated up close; the pub's blue band also runs along the lettered end, where CHANGES says front only.
8. **Budgets at the worst view are healthy: 1,216,950 triangles, 853 objects (was 1,163), 516 MB of textures**
   (seen). The ground merge freed 310 objects. These are primary-view counts; the LOD0 walls and hedges also cast
   shadows within 500 m, which the budget does not count.
9. **Frame-rate risk is now per-pixel, not per-object** (estimate). The heaviest new pixel cost is the foliage moved to
   L2IBLSTANDARD with translucency (`veg_crowns`, `veg_clusters`, `tree_crown`; `far_canopy` is listed but writes no JSON in this build): trees fill much of the
   screen at Glen Helen, Ballaugh and Lezayre. Tufts are short alpha cards at Full detail only (`VisGroups=(33)`),
   so they can be tested by dropping the in-game detail to High, with no rebuild.
10. **The install log's "kept 15 material files edited in ModDev" is a false alarm** (seen, computed). The kept
    `road_asphalt.json` is byte-for-byte v16u's own build output; the install compares ModDev with the new build, so
    every material the build changed looks "edited". The new files were installed. If Chris follows the log's advice
    ("copy the settings into config"), he would put v16u's road settings back.

## 2. Load and run risk

### 2.1 Two-level instances (`ObjectLodding`)

| Check | Result | Evidence |
| --- | --- | --- |
| Pairs in the `.scn` | 378 (Hedges 196, Walls 182), all exactly 2 `MeshFile` lines | seen, script over the `.scn` |
| LOD0 Out == LOD1 In (`.scn` strings) | 378 of 378 | computed |
| Same values in the GMTs | float32 of LOD0 Out found in every LOD0 GMT; LOD1 In and Out in every LOD1 GMT | computed (byte search; the GMT header layout itself is not parsed) |
| `CollTarget=True` on a level | none; no Walls or Hedges object collides in `objects.csv` | seen |
| `MeshFile` without GMT, GMT without `MeshFile` | 0 and 0 (11,895 each) | computed |
| Duplicate instance names | none of 11,517 | computed |
| LOD1 smaller than LOD0 | all; worst ratio 0.94, total 0.73 M against 2.32 M | `objects.csv` |
| Switch distance from the centre (`switch_m` + radius) | 208-1,310 m, median 426 m; 76 instances with radius over 300 m | computed. The nearest part switches at about 200-250 m as designed |
| Far end of LOD1 | v16u's LODOut kept (e.g. 1,050.9, 934.5, 1,224 m) | seen, both `.scn` files |
| Fog variants | `rf2/variants/fog_exp.scn` differs from the layout's `.scn` by the fog line only; not installed | seen |

The lint in `export_gmt.check_lod_pairs` checks the `.scn` against itself, and the GMT ranges are written from the same
dictionary, so they agree by construction. That is enough for the documented failure (LOD1 GMT falling back to
0-3000). The byte search above is the independent check. What the lint cannot know is whether the game accepts
`ObjectLodding=True` on an instance without `VisGroups` (the 182 Walls): stock use was never measured.

**Fallbacks are not equal.** The handoff says "if the track fails to load, set `performance.lod.object_lodding:
false`". That keeps the near-detail LOD0 and draws it alone to the full range (`config/track.yaml` comment), so the load
cost stays and far walls carry the heavier mesh. For a **refusal to load**, that is the right first switch. For a
**slow load**, the switches are `scenery.near_detail.enabled: false` (or `performance.lod.enabled: false`, which also
drops the near detail) and `near_detail.tufts.enabled: false`. Each needs a rebuild and a full GMT re-export (this one
took about 35 min to build and 52 min to export, seen in the log times).

### 2.2 Triangles, files and load

| | v16u | v16v | Note |
| --- | --- | --- | --- |
| Lap triangles | 12,161,100 | 15,053,477 | Walls +1.22 M, Hedges +1.34 M, Tufts +0.35 M; Terrain +0.83 M = the merged verges (VergeL/R -0.83 M) |
| GMT files | 12,707 | 11,895 | 1,415 verge objects merged, 378 LOD1 added |
| GMT folder | not measured (about 3.2 GB, estimated) | 3.97 GB | Walls 573 MB, Hedges 458 MB (of which LOD1 187 MB), Tufts 83 MB |
| Collision | 1,335,714 triangles | 1,332,430 | cache about 81 MB either way |
| Textures | 484.7 MB, 381 DDS | 516.1 MB, 467 DDS | +86 DDS: the IBL maps |
| Worst view Full | 1,207,784 / 1,163 | 1,216,950 / 853 | LOD0 56,984 + LOD1 22,182 triangles of it |
| Worst view High | 1,158,428 / 1,158 | 1,161,686 / 846 | |

Load: the last clean numbers are **11-12 s warm, 52-112 s cold** (8 and 10 Dec, about 8.4 M triangles; `windows-findings.md`
"Load times so far"). v16v carries 1.8 times the triangles and about 1.4 times the GMT bytes of then (estimated), so a
warm load of **16-21 s** (estimate) and a cold load well over 100 s are possible. Pass mark: warm under 20 s.

### 2.3 Per-pixel cost

| Item | Cost (estimate) | How to test fast |
| --- | --- | --- |
| Foliage on L2IBLSTANDARD with translucency (3 materials) | **Highest**: largest screen area, alpha-tested, several samplers | `pbr.scenery.legacy: [veg_crowns, veg_clusters, tree_crown]`, `python pipeline/textures.py lap --only smc_`, `windows/build_mod.py --skip-gmt` (minutes, no GMT export) |
| Other 26 IBL materials (barriers, boards, metal, signs, windows, water) | Low: small on screen | same switch, by name |
| Tufts (43,933 two-card clumps, to about 100 m + chunk radius) | Low-mid: short cards at the camera's feet, side screens | in-game detail Full -> High hides them (`VisGroups=(33)`) |
| Road details, groove, wet, marble maps | Low: four more samplers on the road | drop from `pbr.road.maps`, then `--only smc_` + `--skip-gmt` |
| LOD0 walls and hedges as shadow casters | Mid: shadow passes not in the budget | `layout_only.py --step 1`/`4` still apply; else `lod.enabled: false` |

### 2.4 What to switch off first

If **the track will not load**: `performance.lod.object_lodding: false`, re-export (as the handoff says); if it
still fails, `performance.lod.enabled: false`.
If **warm load is over 20 s**: tufts off, then `near_detail.enabled: false` (about 1.9 M triangles and about 0.55 GB
together, estimated); rebuild and re-export.
If **fps is short at Full**: try High detail first (tufts and other Full-only items gone, no rebuild); then foliage
to legacy (no GMT export); then `layout_only.py --step 1..4`; last, near detail off.

## 3. Near field

| Place | Film (2023) | v16v render | v16u render | Verdict |
| --- | --- | --- | --- | --- |
| Cronk y Voddy 16,780 | 358 s: left a clipped hedge, "mid" in the survey, fields visible over it; right a tall hawthorn hedge with blossom, a bench in a gravel lay-by | Flat-topped hedge slabs both sides, left top above the eye; tufts in the left verge; verges darker at the hedge feet | Same slabs, lighter verges, no tufts | Hedge form unchanged (finding 3); left hedge drawn 1.6 m where the class says 0.8-1.5 m (finding 4). Tufts read right. Two pale rectangles on the road in the v16v still are not a road object or texture change (same `RaceSurface_068`, road textures identical by md5); likely the renderer's shadows: check in the game |
| Kirk Michael 23,380 | 488.7 s: dark rubble chapel at the left pavement, round-arched windows with white bars, green door; white houses behind picket and panel fences on the right | Chapel in place, arches and green door right, windows blank dark; right: brown panel fence with people, house set back | White house and tree on the left, black crack seal in the lane | Better. Accuracy still says 23,400 R "wrong" (a building at 1.0 m where the film has the fence at 2.5 m) |
| Wall at 32,300 L | 651.8 s: dry stone wall with a flat pale concrete cap, at the kerb, open field beyond | Battered wall, darker foot, a rounded cap in the stone texture, a grass strip with tufts in front | Plain block, no cap | Better relief. The note "concrete-capped" maps to `cap` (rounded mortar) in `_coping`; the film's flat slab is `flat` |
| Braddan 2,560 | 74 s: low warm-brown stone wall left under trees, the Jubilee Oak dead ahead before the red house | Left wall near-black with the crowd on it; oak in front of the house | Wall dark grey; no oak | Oak right. Wall too dark: wall vertex colour times foot darkening (0.65 up to 1.0 m) covers a 1 m wall almost wholly (estimate) |
| Kerrowmoar 32,960 | 669.5 s: grey-white chapel on the left, paved strip; right a very tall, loose hedge with trees | Chapel gable at the kerb; right a 2.5 m uniform slab | | Height right (film notes 2.5-3 m), form still a slab |

Pop at the switch (computed on two hedge pairs): median height LOD0 against LOD1 +0.07 to +0.13 m; vertex-colour
darkening is in both levels (minimum 0.45 walls, 0.49 hedges). Expected: barely visible at 200 m (estimate). Check in the
game at 200-400 m on a straight with hedges both sides (Cronk y Voddy, Sulby Straight).

## 4. Landmarks

| Landmark | State | Evidence |
| --- | --- | --- |
| Grandstand tower | Four-sided brick core, glazed top with lettered bands, mast with aerials; seen from 60,560 above the stand | render; photos per `config/landmarks.yaml` (Commons, Geograph). Proportions estimated |
| Quarterbridge pub | Buff east end, OKELL'S / FINE ALES, hipped slate, chimney; trees hide it from 1,880 | render 1,935 against 2023 55.8 s: kind and colour right; lettering pixelated at 20 m; blue band also on the lettered end |
| Braddan Jubilee Oak | Placed 6.8 m right of centre, 1.5 m off the edge (the road runs over the map's ring) | render 2,560 against 74 s: in the right place in the view. Island waits on Chris |
| Creg-ny-Baa | Two lettered gable wings, porch, chimney visible at 200 m | render 55,250 (distance only). Not compared close up |
| Bungalow footbridge | Built at 49,741 | render 49,700 against 1030.5 s: **shape wrong** (vertical stair towers, open truss; film: long stairs parallel to the road both ends, a solid deck fascia carrying a banner) |
| Bungalow tram poles and wire | Not rendered from the crossing | not checked; CHANGES asks for a flicker check in the game |
| Windsocks | 52,148 R seen at Windy Corner | render 52,080 |
| Kirk Michael chapel 23,397 L | At 2.1 m, squared to the road | render 23,380, film 488.7 s; accuracy 23,400-23,410 L agree |
| Kerrowmoar chapel | Building at 1.3-1.6 m (was 1.9) | accuracy 33,010-33,020 L |

## 5. Road

- **Village repair marks**: removed as approved (seen, `road_age_items.csv`): patches 101 -> 11, crack seals 91 -> 2,
  trenches 30 -> 4, cross trenches 20 -> 5, joint seals 18 -> 2; gullies 519, covers 311 and rubber 6 unchanged.
- **Road maps on** (seen, `road_asphalt.json` against v16u): `GROOVEMASK`, `BLENDWETMASK`, `MARBLEDUSTMASK`,
  `ROADDETAILSMAP`, `USEOVERLAYMASK` from `@Undef` to `@Null`; all five maps exist; UV_C is 0..1 across the road and
  1/512 along (seen in the OBJ and `textures/materials.json`), as the maps expect. Overlay mask R = 1, so the wear
  overlay is unchanged. Albedo, overlay, normal and AO maps are identical to v16u (md5).
- **Dry look unchanged?** Cannot be shown offline (the renderer does not draw these maps). The risky channel is
  details B ("wear"): 0.25-0.75 over the whole road, meaning unknown in the shader. Edge dust (R, 7 % of the width) and
  wheel tracks (G, 0.3) are intended. If the road tone shifts, CHANGES's order is right: drop `details` first.
- **Wear layer**: patched 12.8 -> 13.1 km after closing gaps under 100 m (seen).

## 6. Film coverage (CLAUDE.md)

| Side | Film | Film "open" | Map | Old log | Rule (rest) | Bare runs over 100 m |
| --- | --- | --- | --- | --- | --- | --- |
| Left | 82.3 % | 10.0 % | 3.3 % | 0.2 % | 4.2 % | 0 |
| Right | 82.9 % | 10.3 % | 2.9 % | 0.0 % | 3.9 % | 0 |

Seen (build log). Unchanged from v16u. Against the films: edges agree 96.7 % (Mountain 98.2 %), buildings present
89.5 %, 22 runs over 30 m not agreeing; 7 better, 0 worse than v16u (computed). The check scores class and set-back,
**not height** (finding 4).

## 7. Reliability

| Item | State | Evidence |
| --- | --- | --- |
| Lint for two-level pairs | Present; self-consistent by construction | 2.1 |
| CHANGES accuracy | One slip: "None carries vertex colour" on the IBL list (true before Agent B's merge, not after) | finding 5 |
| Install message | False "edited in ModDev" for 15 road files | finding 10; `build_mod.py` 147-156 compares ModDev with the new build, not with the last install |
| Handoff fallback | Names `object_lodding: false` for both "fails to load" and, implicitly, load time | 2.1 |
| Generated files edited by hand | none seen | |
| Crowd in front of the edge | unchanged (5 of 31,405) | log |

## 8. Previous findings: state now

| Source | Finding | State |
| --- | --- | --- |
| v16u 1 / plan 1 | Nothing seen in the game | **Open, worse** (five builds, and the riskiest one) |
| v16u 3 / plan 2 | Village RoadAge marks near black | **Fixed** (removed) |
| v16u plan 3 | CHANGES wording | Fixed for those items; one new slip |
| v16u plan 4 | Short plain gaps in wear zones | **Fixed** |
| v16u plan 5 | Kirk Michael details, Kerrowmoar chapel | **Mostly fixed**; 23,400 R still "wrong" |
| v16u plan 6 | Ramsey barriers 36,690-36,700 R, 37,710 R | **Fixed** (3.4 m, 5.2 m; agree) |
| v16u rank 4 / plan 7 | Hedge form on country roads | **Open**: near detail did not change the silhouette; heights by class too high |
| v16u plan 9 | Edge regression check in the build | Not in the build log; done by hand here (0 worse) |
| v16u rank 10 | No shadows from walls and hedges | Partly answered by contact darkening (ground and object feet) |

## Chris's drive checklist (in order; one switch per failure)

1. **Does it load?** If the game refuses the track or crashes on load: `performance.lod.object_lodding: false`, rebuild
   the layout, re-export GMTs. If it still fails: `performance.lod.enabled: false`.
2. **Warm load** (second load, scene phase in the trace): pass under 20 s. If over: `scenery.near_detail.tufts.enabled:
   false`, then `scenery.near_detail.enabled: false`; rebuild and re-export. Note the cold load and the `.cbash` size too.
3. **Frame rate at Full, Max shadows**: Glen Helen 15.3 km, Ballaugh 27.5 km, Lezayre (36 km), Ramsey 38 km, the 2 km
   worst view. Target: a consistent 60+ fps on the rigs, so more here. If short: (a) detail High (drops tufts) and
   note the gain; (b) foliage to legacy: `pbr.scenery.legacy: [veg_crowns, veg_clusters, tree_crown]`,
   `textures.py lap --only smc_`, `build_mod.py --skip-gmt`; (c) `layout_only.py --step 1..4`.
4. **Walls and hedges at 200-400 m**: no vanishing, doubling or flicker at the switch (Cronk y Voddy, Sulby Straight).
5. **Road, dry**: same grey as before, no blotches or dusty sheen; edges slightly grittier is intended. If wrong: drop
   `details` from `pbr.road.maps`, `--only smc_`, `--skip-gmt`. In rain: wetter edges. In a race: the groove builds.
6. **Colour test**: houses in several colours = `VERTEXCOLOR` works on IBL; only then `pbr.scenery.vcol_group: true`.
7. **Look**: barriers grey steel, windows reflect the sky, leaves glow against the sun; Bungalow wire and poles do not
   flicker; Creg-ny-Baa and tower lettering; Kirk Michael chapel; Braddan wall tone; Cronk y Voddy hedges against the
   film.

## Delta to the north star

The most realistic rFactor 2 model of the TT Mountain Course possible, at pass/fail frame rate and load time. Ranked by
how far each holds the course back.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | No warm load or fps since v12; lap now 15.05 M triangles and 3.97 GB of GMTs, foliage on a heavier shader. Warm load estimated 16-21 s against 20 s | 2 |
| 2 | **Nothing since v16q seen in the game** | `ObjectLodding`, IBL scenery, road maps, contact darkening, `VERTEXCOLOR` on IBL, wear overlay, far haze, road shapes, AI pace | 1 |
| 3 | **Roadside vegetation form and height** | Hedges still flat slabs; drawn at or above the top of their height class, so fields hidden where the films see over them; the near detail did not move this | 3, findings 3-4 |
| 4 | **Load cost against visible gain** | 1.6 M LOD0 triangles for a 0.1 m change in hedges; walls gain more (batter, cap, foot) | 2.2, 3 |
| 5 | **Material consistency after the IBL move** | Contact darkening dropped on barriers, air fences, fences, doors; `vcol_group` (ground, walls, hedges, roofs) still legacy; BC5 off | finding 5 |
| 6 | **Landmark shape detail** | Bungalow footbridge stairs; chapel and other window glazing blank; pub lettering resolution; Creg close-up unchecked | 4 |
| 7 | **Village fronts** | Kirk Michael 23,400 R; buildings present 89.5 % lap-wide (Ballacraine-Ballaugh 84.5 %) | 6, accuracy |
| 8 | **Road shape to feel** | Barregarrow crest, junction radii, Kerrowmoar kink, Braddan island (Chris) | handoff |
| 9 | **Wall tone and copings** | Low walls darkened to near black (Braddan); "concrete-capped" drawn rounded | 3 |
| 10 | **Light and depth** | Scene fog and haze variants untested; no wall and hedge shadows beyond contact darkening | audit |
| 11 | **Pits, AI, package** | Pit waypoints, AI pace reference, `.rfcmp` | review-v16q |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Who | Item | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris | **Drive v16v** with the checklist above | Load (warm and cold), fps at Full and High at the five places, then the look items | A "Run" section with figures; the trace | S | none |
| 2 | Main session, after 1 | **Act on the numbers** | If load is over 20 s or fps short: the switches in order (2.4). If both pass with room: keep everything | Second timed load | S-M | lowers |
| 3 | Main session, now | **Hedge heights to the survey class** | Move `SURVEY_EDGE` heights into `config/` and set them to the class centres (low about 0.6, mid about 1.2, high about 2.0-2.4 m by kind), keeping "very tall" notes at 2.5-3 m; add a height-class check to `tools/film_check.py` | Renders 16,780 and 32,990 against 358 s and 669.5 s; a height agreement % in the film check | S | none (fewer triangles) |
| 4 | Main session, now | **Restore vertex colour where the object darkening needs it** | Either `VERTEXCOLOR` on for the IBL race-kit materials (same unknown as `bld_render`), or skip object darkening for materials on IBL without it and save the triangles; correct the CHANGES line | Lap scan: no darkened vertices on a material with `VERTEXCOLOR @Undef` | S | none |
| 5 | Main session | **Hedge near detail that shows, or none** | Either a real silhouette (top varying 0.3-0.6 m over 3-8 m, gaps, emergent shrubs) or drop hedges from the near detail and keep it for walls (about -0.9 M triangles, estimated) | Render 16,780 v16u against v16w side by side; lap triangle total | M | lowers if dropped |
| 6 | Main session | **Install message** | Compare ModDev's materials with the previous install's copy (or the backup build), not with the new build | Re-install shows 0 "edited" | S | none |
| 7 | Main session | **Wall tone and copings** | Cap the object foot darkening at a share of the wall height (e.g. the lower 40 % for walls under 1.2 m); map "concrete-capped", "slab" to `flat` with a pale concrete colour | Renders 2,560 and 32,300 against 74 s and 651.8 s | S | none |
| 8 | Sector owner | **Landmark details** | Bungalow footbridge with stairs along the road at both ends and a deck fascia; glazing bars on chapel windows; pub lettering at a higher resolution; band on the front only | Render 49,700 against 1030.5 s; 23,380; 1,935 | S-M | none |
| 9 | Main session | Edge regression check in the build | Print the station-sides that left "agree" since the last build | Log line | S | none |
| 10 | Chris decides | Braddan island, junction radii, fresh tarmac lap-wide | As before | Drive | M | none |

**Order.** 1 and 2 first: five builds wait on them, and this one moved load time the wrong way. 3, 4, 6 and 7 are
cheap, safe and visible, and 3 also lowers triangles. 5 decides whether the hedge near detail earns its load cost. Do
not add more near-field geometry, cards or foliage before the load and fps figures are in.
