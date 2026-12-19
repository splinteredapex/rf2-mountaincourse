# Frame rate: budgets and the knobs

The Sim Centre runs triple-screen rigs, so the budget is for a view 180 degrees wide: everything in
draw range that is not behind the car.

| Per view | Budget | How it is counted |
| --- | --- | --- |
| Triangles | 1,500,000 | Objects whose nearest part is in draw range and not behind the car |
| Objects (one draw call each, more with shadows) | 1,200 | The same |
| Texture memory | 3 GB (Chris, 13 Dec 2026; was 1 GB, before that 256 MB) | All textures of the lap; they are shared, so this does not change round the lap |

**The TT rig (Sim Centre owner via Chris, 11 Dec 2026):** RTX 3080 10 GB (Chris, 11 Dec: assume 10 GB), Ryzen 7 5800X3D, three
1080p projectors at 120 Hz, 5760 x 1080 in all (confirmed by Chris, 15 Dec 2026). **Target (Chris, 15 Dec 2026): a
steady 60 fps is pass/fail (16.7 ms; divides 120 Hz evenly), 120 fps (8.3 ms) is the aim** wherever switches reach it
without losing looks. Against the test PC
(RX 7900 XTX, 9800X3D, three 2560 x 1440 screens, 7680 x 1440), estimated, not measured:
- GPU about even: the rig draws 56 % of the test PC's pixels on a card about 60 % as fast.
- CPU the tight part: the 5800X3D is about 20-30 % slower a thread, and rF2's draw calls and physics run on few
  threads, so the object count is the budget that decides it.
- **Pass mark on the test PC: about 160 fps** at its own screens and the same settings (120 x 1.3), worst point
  included (Douglas, 2 km).
- Projectors: lower contrast and different gamma from monitors, so the final look of the road and light is checked on
  the rig itself.

**Texture budget 3 GB (Chris, 13 Dec 2026; was 1 GB from 11 Dec, set by load time, which is no longer critical)**: Chris (11 Dec) says plan for the 10 GB 3080.
Estimated split of 10 GB at 7680 x 1440: render targets, HDR and shadow maps about 1.5 GB,
32 cars with liveries 2-3 GB, driver and UI about 1 GB, so the track could take more; 1 GB is set by load time, not
memory: every texture is read and uploaded at load, so keep the load prompt. Spend it where the
eye is: the road (albedo, all tarmacs on PBR), verges, walls and buildings by the road. Check the load time after each
big texture increase. **Load time (Chris, 13 Dec 2026): not critical.** The owner loads the track on the rig before customers arrive, so even 5 minutes is acceptable. Never trade looks or frame rate for load time; take only cheap wins (e.g. the AIW stall). Measure warm and cold every run (`windows/load_time.py`, the "scene" column; 11-12 s in v12, 113 s cold in 0.19.2) and treat a rise as a regression to explain. (The earlier 20 s pass mark, 11 Dec, is withdrawn.) v16g: textures 404 MB of the 1 GB budget (macro maps 2048; review-v16g: 164 MB of that shows no visible gain, so
1024 again if the load time is tight).

The triangle and object figures are guide values, not measurements; the pass mark is the TT rig's 120 fps above. The
gaming PC run replaces them with real ones: `performance.budget` in `config/track.yaml`.

`python pipeline/rf2_files.py lap` prints the worst point of the lap at each detail setting and writes
`build/lap/draw_budget.csv`: the worst point of each 5 km, by kind of object.

## Measuring fps (test bed, from 13 Dec 2026)

The game does not report fps, so `TestBed.exe` (`windows/testbed.py`) runs **Intel PresentMon 2.6.1** (official
signed release, approved by Chris 13 Dec; git-ignored at `work/tools/presentmon/PresentMon-2.6.1-x64.exe`, the path
is `PRESENTMON` in `windows/fps.py`) beside the screen capture and lap logger, with
`--process_name "rFactor2 Mod Mode.exe" --date_time --no_console_stats --session_name TestBedFps`. It runs without
elevation (it warns that it cannot name other accounts' processes; the game runs under Chris's). It keeps recording
through Steam's restart of the game and is stopped with Ctrl+Break once the game has been gone 60 s. If PresentMon
is missing or fails, the drive goes on without fps.

After the drive each frame is placed on the lap: PresentMon's `TimeInDateTime` (local wall clock, ns) against
`out/rf2_state_<time>.csv` (`windows/rf2_state.py`, twice a second: `time` in ms from 13 Dec, `et`, `phase`,
`realtime`, `lapdist`; older whole-second logs are refined from `et` to about 0.1 s). Frame time is
`MsBetweenPresents`. Only frames with the player in the car count (`realtime` true and a lap distance): menus,
garage and monitor are left out. Output in the run's capture folder:

| File | Holds |
| --- | --- |
| `presentmon.csv` | PresentMon's raw rows (one per frame) |
| `fps_by_km.csv` | per 500 m of built station (the logger's lap distance starts at the timing line 150 m before station 0; `windows/stations.py` converts it; from 13 Dec 2026, `basis` = `built station`): `from_m`, `to_m`, `frames`, `seconds`, `avg_fps` (frames / seconds), `low1_fps` (1000 / 99th-percentile frame time), `low01_fps` (99.9th), `worst_ms` |
| `fps_summary.txt` | what the test bed prints at the end: whole lap (average, 1 % and 0.1 % low), Quarterbridge, Glen Helen, Kirk Michael, Ramsey, the Verandah, Windy Corner, Creg-ny-Baa (ranges from `data/pace_notes.csv`, `PLACES` in `fps.py`), the three worst 10 km stretches, and the verdict |

The film-against-game sheets (`windows/lap_sheets.py`) add "fps here" for each sheet's 500 m. Rerun after the
fact: `python windows/fps.py --capture out/capture/<run>` (`--state out/rf2_state_<time>.csv` to choose the log).

**The fps run for Chris:** `docs/fps-run.md` (one lap at Full, one at High, through `TestBed.exe`), then
`python tools/fps_report.py Full=<capture> High=<capture>`: fps by km, 1 % lows, the named places, and an ESTIMATED
3080 range per km. The PresentMon reader (`windows/fps.py`) takes the 2.x columns (`CPUStartDateTime`, `FrameTime`)
as well as the v1 ones (`TimeInDateTime`, `MsBetweenPresents`), from 14 Dec 2026.

**Pass mark:** a steady 60 fps on the Sim Centre rigs (RTX 3080, projectors at 120 Hz) reads as **100-110 fps on the
test PC** (review-v16w), on the 1 % lows at the worst places: PASS at 110 or more, MARGINAL 100-110, SHORT under 100.
**Aim:** 120 fps on the rig, about 200-220 fps on the test PC (same factor; the older 160 fps mark above used a
smaller one). The summary judges the worst 500 m and the whole lap.

## What keeps the numbers down

- **Draw distance per kind** (`performance.draw_m`): paint 350 m, leaf clusters 350 m, furniture 400 m,
  shrubs 450 m, barriers and bales 700 m, hedges 900 m, walls 1,000 m, buildings 2,000 m, tree crowns
  2,200 m. Each object's `LODOut` is this distance plus its own size, so nothing vanishes while part
  of it is still in range.
- **Trees have two levels**: crossed crown cards out to 2,200 m, leaf clusters only within 350 m.
- **Batches, not single items**: every kind is merged into one object per 100 m of road and material
  (a tree is not an object; the trees of one stretch are). That is what keeps the object count in the
  hundreds with 40,000 trees and 6,500 buildings. The game culls each batch against the view, sides
  included.
- **Detail setting** (`performance.detail`): leaf clusters appear at Full; shrubs and tram rails at
  High; street furniture and water at Medium. Nothing the car can hit depends on the setting.
  *Unconfirmed in the game:* the `VisGroups` numbers used for this.
- **Textures**: DXT1 or DXT5 with mipmaps, one grain per surface kind shared round the whole lap.
- **Shadows** to 500 m (`MaxShadowRange`), mirrors to 500 m, fog out at 5 km.

## Fill-rate switches (0.36)

Cut-out (alpha-tested) foliage is shaded over its whole quad, so quad pixels are the GPU cost at the worst
foliage views. `tools/alpha_cost.py` sums them over three 1920 x 1080 screens ("screens"; no occlusion, so an upper
bound). 0.36 adds `--bands` (by eye distance and material), `--sections` and `--draw-m` (try a draw distance).

**The six worst views** (lap scan of 0.35.1, 250 m steps then 50 m; default kinds, TreesFar in brackets):

| Place | Lap station | Screens |
|---|---|---|
| Governor's Bridge (the tree tunnel) | 59,850 | 27.4 (28.6) |
| Laurel Bank | 13,850 (13,800: 18.6) | 23.6 (24.9) |
| Ballig Bridge | 12,900 | 21.6 |
| Kerrowmoar / Ginger Hall | 32,850 | 19.3 |
| Ramsey Hairpin approach | 39,600 | 18.1 |
| Glen Helen | 15,400 | 17.8 |

Governor's Bridge, not Laurel Bank, is the lap's worst view (review-v0.35.0 scanned 23 stations). Its crowns give
17.4 screens, 6.7 of them from trees within 5 m of the road, and its leaf clusters 9.4. At 13,800 the crowns give 13.4,
8.6 of them from trees 30-80 m off the road edge (the woods behind the roadside trees).

**The switches** (`config/course.yaml`, `scenery.fill_rate`, and `horizon.hedge_lines`):

| Switch | What it does | Default | Why |
|---|---|---|---|
| `card_hull` (corners 2) | cuts each trimmed crown and cluster card's 2 largest clear corners (`data/atlas_trim.json` "cuts", off the drawing's convex hull + 2 % margin); the same texels show | **ON** | visually lossless: render 13,800 hillside mean RGB 69.6/95.3/39.8 vs 69.5/95.3/39.7, sky share 0.1917 both; about 2 % of pixels shift slightly (normals across the six-sided card) |
| `deep_crowns` + `deep_clusters` (from 30 m) | a tree more than 30 m beyond the road edge (not a film roadside or overhanging tree) gets 2 crown cards at right angles (not 3) and 2 leaf clusters; TreesFar 2 cards | OFF | lossy: woods a little thinner and darker (sky share 0.1939, G -2.6 at 13,800) |
| `near_clusters` (roadside 8, near 6) | roadside and overhanging trees keep 8 of their 12 leaf clusters, trees beside the road 6 of 9 | OFF | lossy: the tree tunnel thins (Governor's) |
| `hedge_lines` | low far-hedge cells within 700 m drawn as thin joined hedge walls with a ragged crown, not 7.5 m blocks with leaning flanks | **ON** | fixes review-v0.35.0 rank 6 (green "tents" on the fields above the Laurel Bank exit; SEEN 2022 road car 856.97 s: thin hedge lines) |

The same random numbers are drawn with every switch, so nothing else moves when one is turned.

**Measured** (section builds of the 0.36 code with `section_trees_reach_m` 79, map stations; default-kind screens,
then crown and leaf-cluster triangles in view and objects; "deep" is deep_crowns + deep_clusters at 30 m). Section
views run 1-2 screens below the lap's at the same place (fewer far kinds): read the savings, not the totals.

| View | off (= 0.35.1) | card_hull | + deep 45 m | + deep 30 m | + near_clusters | + deep 30 + near |
|---|---|---|---|---|---|---|
| Laurel Bank 13,800 | 19.18 · 410k · 88 | 17.16 · 514k · 93 | 14.76 · 475k · 89 | 13.73 · 461k · 89 | 16.62 · 503k · 93 | 13.19 · 450k · 87 |
| Laurel Bank 13,850 | 24.34 · 422k · 90 | 21.55 · 514k · 94 | 18.87 · 477k · 91 | 17.16 · 477k · 91 | 20.96 · 504k · 94 | 16.55 · 464k · 89 |
| Ballig 12,900 | 21.66 · 458k · 90 | 19.56 · 567k · 95 | 18.59 · 532k · 90 | 17.56 · 519k · 90 | 18.42 · 558k · 95 | 16.41 · 511k · 90 |
| Glen Helen 15,400 | 17.75 · 253k · 78 | 15.67 · 304k · 81 | 14.37 · 297k · 79 | 13.52 · 288k · 79 | 14.94 · 309k · 81 | 12.70 · 277k · 77 |
| Governor's 59,850 | 27.31 · 323k · 109 | 24.49 · 424k · 112 | | 23.16 · 387k · 112 | 22.21 · 409k · 112 | 20.89 · 371k · 110 |
| Kerrowmoar 32,850 | 18.51 · 309k · 78 | 16.44 · 404k · 81 | | 14.94 · 365k · 81 | 15.27 · 392k · 81 | 13.77 · 353k · 79 |
| Hairpin 39,600 | 15.67 · 223k · 78 | 14.01 · 298k · 82 | | 12.27 · 267k · 79 | 13.57 · 284k · 81 | 11.82 · 254k · 78 |
| Braddan 2,000 (triangle budget view) | 13.33 · 383k · 131 | 11.84 · 518k · 133 | | | | 9.89 · 444k · 131 |

- **card_hull alone saves 9-12 %** of the cut-out pixels everywhere (1.5-2.8 screens at the six worst views) for
  +75-135k triangles and +2-5 objects per view. Whole-view triangle budget at Braddan 2,000 (the lap's busiest):
  section view 900,791 -> 1,038,683 (+138k), objects 703 -> 705; on the lap (1,274,643 in 0.35.1) about **1.41 M**,
  inside the 1.5 M budget but close: watch it.
- **Target "13,800 at 15 screens or less, unchanged from the saddle"**: card_hull alone reaches 17.2, not 15. Only
  the lossy deep switch gets there (45 m: 14.8; 30 m: 13.7). The 45 m version thins only the woods well behind the
  roadside trees; it is the one to try first if the fps run asks for it.
- **TreesNear draw distance** (350 -> 200 m via `--draw-m`) saves only about 0.25 screens at 13,800: the clusters are
  culled per 100 m object, and the near ones carry the cost. Not worth a switch.
- **hedge_lines**, whole lap horizon: 872 -> 871 objects, 552,216 -> 576,804 triangles (+24,588, lap-wide, a few
  thousand in any one view); the cut-out crown strip is thinner than the old flanks. No fps cost expected.

**Frame time, and the 120 Hz aim** (ESTIMATED). The projector rig runs 5760 x 1080, the same pixel count as the three
screens alpha_cost counts, so one screen is about 2.1 M quad pixels per frame. Taking about 10 G alpha-tested,
textured foliage pixels a second for an RTX 3080 in rF2's shader (an estimate, not measured), **one screen is about
0.2 ms**: 120 fps leaves 8.3 ms a frame, 60 fps 16.7 ms. So, per worst view:

| View | card_hull (ON) | + deep 45 m | + deep 30 m + near_clusters |
|---|---|---|---|
| Governor's 59,850 | -2.8 screens, ~0.6 ms | | -6.4, ~1.3 ms |
| Laurel Bank 13,850 | -2.8, ~0.6 ms | -5.5, ~1.1 ms | -7.8, ~1.6 ms |
| Ballig 12,900 | -2.1, ~0.4 ms | -3.1, ~0.6 ms | -5.3, ~1.0 ms |
| Kerrowmoar 32,850 | -2.1, ~0.4 ms | | -4.7, ~0.9 ms |
| Hairpin 39,600 | -1.7, ~0.3 ms | | -3.9, ~0.8 ms |
| Glen Helen 15,400 | -2.1, ~0.4 ms | -3.4, ~0.7 ms | -5.1, ~1.0 ms |

The 60 fps pass mark is untouched by any of this (the lossless default only helps). For the **120 fps aim** the
deep switch (45 m first, then 30 m) and near_clusters (Governor's tree tunnel) are the candidates: together they take
the worst views' cut-out cost down by a further 0.7-1.0 ms on the rig beyond card_hull (0.9-1.6 ms in all against 0.35.1),
about 10-20 % of a 120 fps frame. They stay OFF
(they change the look); turn them on for an fps A/B if the 120 fps run falls short at these places.

**How to turn one on for the fps run**: set its `enabled` in `config/course.yaml`, then rebuild the lap
(`pipeline/build_track.py` for the fill_rate switches; `pipeline/horizon.py` too for hedge_lines). Sheets
(not committed): `out/fill036/sheet_13800_glen.png`, `sheet_13850_glen.png`, `sheet_12900_ballig.png`,
`sheet_15400_glen.png`, `sheet_59850_gov.png`, `sheet_32850_kerrowmoar.png`, `sheet_39600_hairpin.png`,
`sheet_hedges_14060.png`, `sheet_hedges_9380.png` (film | off | switches).

**Seen at Governor's** (2023 film 59,850 vs render): the film shows open sky over the approach, with tall trees on
the outside only; the model is a closed tree tunnel. If the film is right across more frames, the trees there, not a
switch, are the fix (the worst view would drop by several screens and look closer to the real thing). To check in
the film survey.

**Laurel Bank barrier run** (review-v0.35.0 plan item 3): already done in 0.35.1. The render at 14,060 draws the
row along the left from about 14,100 as one continuous run (straw bales 14,101-14,110 L, boards from 14,110,
`raceday_survey`), and the v0.35.1 film check agrees from 14,110 to 14,180 L (barrier 0.9, blocks 1.0); only the
14,100 L cell reads "wrong" (bank 1.4 m). No change made.

## Photo-realism phase, engine side (13 Dec 2026; `docs/reviews/rf2-capability-audit.md`, items 2a, 2b, 4, 5, 6)

Every piece has its own switch; set it off and rebuild (or re-run the step named) to get v16u's output back.

| Item | Switch | What it does | Off = |
| --- | --- | --- | --- |
| 2a-1 ground merge | `corridor.ground_merge.enabled` (course.yaml) | The drawn verge of each chunk with a collision verge goes into its 1 km `Terrain_<piece>[_<mat>]` object, one material per object as before; split at `max_tris`. About 250 fewer objects in the worst view | One object per chunk, side and material (rebuild) |
| 2a-2 detail draw distance | `performance.draw_m_material` (track.yaml) | Bark 600 m, doors 500 m, windows 1 km, the rest of the kind as `draw_m` | Delete the key (rf2_files only) |
| 2b two-level instances | `performance.lod.enabled` / `object_lodding` (track.yaml) | Walls and Hedges: LOD0 to `switch_m`, LOD1 to `draw_m` (`ObjectLodding=True`) | LOD1 not built / not written (see below) |
| 4 contact darkening, ground | `scenery.contact_ao.enabled` (course.yaml) | Ground vertex colour darkened near the feet in `build/<section>/contact_feet.npz` | No darkening (rebuild) |
| 3 near detail | `scenery.near_detail.enabled` (+ `hedges`, `walls`, `tufts`) (course.yaml) | Field hedges and rural stone walls: rich LOD0 (section rows, ragged rounded hedge tops; battered walls with copings from the film notes), today's plain shape as LOD1. Needs `performance.lod` on | Plain shape in LOD0 only, as before (rebuild) |
| 3b near detail v2 (15 Dec) | `scenery.near_detail.walls.detail_v2` (+ `edge_coping`, `moss`, `village`, `pier_caps`), `scenery.house_types.extras` (+ one key a part) (course.yaml) | On-edge stone copings, mossy feet, LOD0 for rendered/white/brick walls, pier caps; porches, lintels, aerials, dishes, plates, planters, bins, cars on drives (docs/scenery.md). Douglas worst view +20k triangles, +6 objects | As 0.32, byte for byte (rebuild) |
| 3d stone wall tops (16 Dec) | `scenery.stone_walls.enabled` (course.yaml) | Coping stones one by one on bare stone walls (`docs/stone-walls.md`). Lap walls: LOD0 +0.24 M triangles (+10 %), LOD1 -0.08 M, +62 objects; worst view 1.27 M, 886 objects. fps not measured. Lever: `performance.lod.kinds` Walls `switch_m` | As 0.35.1 (rebuild) |
| 3c woods at every detail level (15 Dec) | `horizon.shells_beyond_cards.cards_every_level` (course.yaml) | `TreesFar` crown cards drawn at every Track Detail (`VisGroups=(32)`, was High+) while the far shells nearer than their reach are cut, so Medium and Low keep the woods 80-150 m off the road (230 m in the far_tree_cards zones). Lap worst view (0.33.0 objects): Low and Medium +34,824 triangles, +25 objects; Medium stays below High (High and Full unchanged). TreesFar alpha 0.4-3.3 screens at the woodland stations (Braddan 3.3, Glen Helen 2.4, Governor's 2.2) | TreesFar at track.yaml's level (High) (rf2_files only) |
| 5 road maps | `pbr.road.maps` (materials.yaml) | groove, wet, details, marble switched on; wheel tracks 0.3 | Drop a map from the list (`build_mod.py --skip-gmt`) |
| 6 fog and haze variants | `scene_fog.variants`, `sky_variants` (track.yaml) | `build/lap/rf2/variants/`: A/B layout files for `windows/layout_only.py` | Default `.scn`/`.gdb` are v16u's |

The draw budget keeps counting merged verges as verges (4 km, as before), from the `# ground_merge` line in the OBJ.
In the game ground instances carry no `LODOut` in the `.scn`; the GMT's own range (0-3,000 m, the exporter's default)
applies, merged or not: SEEN 18 Dec 2026 (T-059, docs/far-view.md "The course's ground beyond 3 km": three 0.36.0 stills
from the Mountain show the sea sheet where ground more than 3 km away should be). From T-059 `draw_budget` counts ground,
road and verges as the game draws them: whole while their centre is within 3,000 m (`rf2_files.py` `GMT_DEFAULT_M`) and
in front. The old rule (Terrain to the far clip, road and verges to 4 km), which overstated ground in every build up to
0.38.0, stays in `draw_budget.csv` as the `old_rule_*` columns and lines, and the build log prints both worst views.
Recomputed with the game's rule: 0.37.0 Full 983,273 triangles / 680 objects, 0.38.0 995,742 / 710 (both at 2,000 m;
the old rule printed 1,315,154 / 874 and 1,517,366 / 1,042).

### Fog and haze A/B (item 6)

`rf2_files.py` writes `build/lap/rf2/variants/`: `fog_exp.scn` (EXP 0.00014, colour 196, 213, 237, the game's
lighting), `fog_exp_half.scn` (0.00007) and `haze_v032.gdb` (HazeBaseScale 1.2, as 0.32.0; the default is 0.8 from 14 Dec, `lighting_film.haze_base`).
Each differs from the default file in that line only. The default `.scn` and `.gdb` stay as v16u's. In the game:
`python windows/layout_only.py --variant fog_exp` (add `--variant haze_v032` for both), back with `--step 0`. If the
fog shows, lower `horizon.far_land.haze_strength`, or the far land is hazed twice.

### Rig settings for the Sim Centre (the track cannot set these; estimated, to confirm on the rig)

Target (Chris, 15 Dec 2026): a steady 60 fps pass/fail, 120 fps aim, on an RTX 3080 driving three projectors at
120 Hz, 5760 x 1080 (16.7 ms / 8.3 ms a frame). Player-side: HDR profile
as the game's default (`player.JSON` "Enable Legacy HDR Profiles": false), Track Detail Full (High if short),
`Auto Detail Framerate` 60 as a safety net, Shadows Medium (casters are grouped so Medium sheds the small ones),
MSAA 2x before 4x at 7680 x 1440 (alpha-tested foliage is the pixel cost).

### Contact darkening (item 4): the file the scenery build writes

`build/<section>/contact_feet.npz`, written at the end of `Scenery.build` (deleted by `build_track` before the scenery
build, so only this build's feet count): `p` (n, 2) foot points every 0.5 m in **world easting/northing** (as the
generators use, before the origin is taken off), `kind` (n,) str (`wall`, `hedge`, `bank`, `building`, `barrier`;
anything else counts as wall), `h` (n,) height. The track's ground is now written **after** the scenery build;
`build_track.load_contact` darkens vertex colour of `Verge*`, `Terrain*` and `SideRoads*` only (never the road, pit
lane or collision verges): `1 - s * exp(-d / falloff)`, the darkest group wins, `s, falloff` from
`scenery.contact_ao.ground` or the audit's values. The log prints feet, vertices darkened and the mean factor within
1 m of a foot (audit: 0.6-0.75 wanted). Pilot test with every wall and hedge vertex as a foot: 0.81.

Object side (`Scenery._contact_objects`): materials the game draws without vertex colour (on an IBL shader with
`VERTEXCOLOR` off: `textures.vertex_colour_ignored()`, from `config/materials.yaml` `pbr.scenery`, the same code that
writes the JSONs) are left alone, so no darkening is written that the game would drop (review-v16v 5: race barriers, air
fences, the timber fence, doors). Switch: `contact_ao.objects.skip_without_vertex_colour`.

What the scenery build writes (Agent B, 13 Dec, `Scenery._contact_feet`): both foot lines (w/2 out from the logged centre
line) of every wall, bank, hedge on the ground and race barrier in `edge_log` (wire fences, tape and open panels left out;
a hedge on its bank counts through the bank), the toe of each Mountain cut slope (not its crest), and every building
footprint. Ground strengths in `scenery.contact_ao.ground`: walls 0.50/1.0 m, hedges and banks 0.55/1.2 m, buildings
0.45/0.9 m, barriers 0.25/0.5 m: pilot mean within 1 m **0.697** (was 0.735 at 0.45/0.9 m).

Object side (`Scenery._contact_objects`, `vcol.contact_factor` / `vcol.split_faces`): the vertex colour of Walls,
Hedges, RaceDay, Buildings and BldBack darkens toward the ground (height above the terrain under each vertex): foot
factor below 0.1 m, smoothstep back to 1 at the fade height; `scenery.contact_ao.objects.kinds` {Kind: [foot, fade m,
[rings]]}: Walls 0.65/1.0 m, Hedges 0.6/1.0 m, RaceDay 0.75/0.8 m, Buildings and BldBack 0.75/1.2 m. Rings are rows of
vertices cut into LOD0 faces at those heights so the fade sits low (Walls 0.4 m, Buildings 0.5 m, never past 19,000 triangles in an object; guard-rail `metal` left out; LOD1 is
darkened on its own vertices). Printed boards, windows, wire and cards are left alone. `bld_render` is on L2IBLSTANDARD
and may not read vertex colour (unconfirmed): check the house feet in the game. `contact_ao.enabled: false` (or
`objects.enabled: false`) gives the previous output.

### Two-level instances (item 2b): how a generator uses them

`Layer.mesh(kind, material, e, n, lod=0)` in `pipeline/scenery.py`:

| `lod` | Goes to | Drawn | With LOD off for the kind |
| --- | --- | --- | --- |
| `0` (default) | LOD0, `scenery_sNN.obj`, object `<Kind>_<chunk>_<mat>` | car to `switch_m` (+ radius, from the object's centre) | car to `draw_m`, as today |
| `1` | LOD1, `lod1_sNN.obj`, object `<Kind>_<chunk>_<mat>_LOD1` | `switch_m` to `draw_m` | thrown away |
| `"both"` | the same faces in both levels (only `.face()`; other reads see LOD0) | car to `draw_m` | LOD0 only |

- Only kinds in `performance.lod.kinds` (Walls 250 m, Hedges 200 m; MoorCover 60 m in v16w only) get levels; Trees,
  Buildings, BldBack use 2a-2. MoorCover (Mountain look v2, `scenery._moor_cover_v2`) marks every LOD0 face near detail
  (`mesh.mark_near`), so `_lod_fill` copies none of it into LOD1: LOD1 is one single-sided card a plant, facing the
  oncoming rider. From v16x MoorCover has one level again: it is cut into 60 m cells (`scenery.chunk_grid`) and drawn
  to `draw_m` 40 + the cell radius, about 80 m (review-v16w 2: whole-chunk objects ~160 m in radius carried cards to
  375 m). After the 0.19.2 lap (pop-in) the plants go by size into MoorCover / MoorMid / MoorTall (80 / 140 / 240 m, cells
  40 / 80 / 120 m, `performance.draw_jitter` +-30 % an object): docs/scenery.md "Pop-in fix". The game reads draw and LOD ranges from the `.scn`, and `export_gmt.py` writes the same ranges into the GMTs
  (`lod_ranges`): change them with a full export. `windows/layout_only.py` now refuses a layout whose two-level
  instances' ranges differ from the installed `.scn` (`--force` to override).
- LOD1 is keyed like its LOD0 partner (same chunk, same `#k` split), so both are measured from one point. Emit a
  segment's LOD0 faces before its LOD1 faces, so they land in the same split.
- Collision hulls (`collision.py`), crowds, film checks and every tool that reads `scenery_*.obj` see LOD0 only.
  Keep LOD1 inside LOD0's footprint: the car hits LOD0's hull.
- LOD1 must have fewer triangles than LOD0, and a LOD1 without LOD0 faces is dropped at write time.
- A collidable instance never gets levels: rf2_files writes it single-level and counts it in the `LOD:` line.
- `.scn` (rf2_files): `ObjectLodding=True`, then two `MeshFile` lines with `LODIn=(0.0) LODOut=(sw)` and
  `LODIn=(sw) LODOut=(out)`, the same `sw` string on both; `VisGroups` and shadows as the kind has them today.
- GMTs (`windows/export_gmt.py`): each GMT's `LOD_In`/`LOD_Out` from its own `MeshFile` line (`lod_ranges`); the export
  stops if any pair has LOD0 Out != LOD1 In (the game refuses the track then: Studio 397, "Export an Object LOD").
- Lint (`rf2_files.lint_lod`, fails the build): ranges match as strings, no level collides, every MeshFile has an OBJ
  object, LOD1 lighter than LOD0, two levels at most, no LOD1 without LOD0.
- Budget: an instance with levels counts one object, LOD0's triangles within the switch and LOD1's beyond. The log
  prints `LOD: n instances with 2 levels; worst view LOD0 x tris, LOD1 y tris`.
- Offline render: `tools/render_offline.py` now draws each instance's level from the `.scn` by default (`--draw game`,
  docs/offline-render.md); with the old `--draw reach`, `--lod far` draws LOD1 where the game would.
- `object_lodding: false` with LOD1 files built: rf2_files writes LOD0 alone with its full range; re-export the GMTs
  (`build_mod.py` without `--skip-gmt`) because each GMT carries its range. `enabled: false` stops LOD1 being built.

### Near detail (item 3): what LOD0 adds

`Scenery._wall` draws a field hedge (the `hedge_shaggy` shape) or a rural stone wall (the `wall_ridge` shape) twice when
`scenery.near_detail.enabled` and its kind is in `performance.lod.kinds`: the plain shape as before into LOD1
(`lay.mesh(..., lod=1)`), and a richer one into LOD0 (`_near_hedge`, `_near_wall`), its faces marked `Mesh.near_f`.
`Scenery._lod_fill` then copies every other LOD0 face of the object into its LOD1, so nothing a generator without a
near shape drew goes missing at the switch; a LOD1 no lighter than its LOD0 is dropped. `Layer.reserve` starts a new
object split before a run's LOD0 is added, so both levels of a run share one split (a run over about 600 m is resampled
more coarsely, to 3 m at most, to stay under 16,000 triangles).
- Only runs within `near_detail.reach_m` (8 m) of the road edge: a field wall or hedge further back is never seen near
  (first lap test with every run and 1.0/1.5 m steps: +4.7 M triangles lap-wide; now +2.9 M).
- Hedges: resampled every 1.5 m; on the face that looks at the road five rows (foot, low bulge to 0.4 m, full bulge at
  half height, shoulder, top edge), a rounded crown, a top ragged at 1.5-4 m (0.04 m clipped, 0.16 m ragged, 0.11 m
  otherwise), a lean wandering by 0.08 m. Never further toward the road than the plain hedge's bulge (the hedges'
  collision hulls are built from LOD0). About 20 triangles a metre against 4-5.
- Walls: resampled every 2 m; faces battered 8 % inward, rows at 0.4 m (the contact ring) and mid-height with stones
  2 cm in and out (inward only); the coping from the film note of the stretch (grass/fern/ivy on top: sod in
  `grass_verge`; railings, hedge or slab on top: flat slab; coping, rounded, mortar: rounded cap; rubble, rough, dry
  stone: stones on edge), else by `coping_share` (cap 0.4, rough 0.35, sod 0.25, ESTIMATED). Cap and slab stand 4 cm
  proud of the face. About 17 triangles a metre against 5.

- **Hedges off from 13 Dec** (`near_detail.hedges.enabled: false`; review-v16v 3): the LOD0 hedge cost about 1.6 M lap
  triangles and the renders at Cronk y Voddy did not change (v16u against v16v; again 13 Dec, section build with and
  without). Hedges are one level again; their form comes from `scenery.hedge_form` (shoulder and crown, +2 quads a 2 m
  segment). Walls keep their LOD0.
- Lap (worktree build, 13 Dec): 31.7 km of wall and 62.8 km of hedge with LOD0 (1,132 runs beyond reach), 378
  two-level instances, lint clean, no object over 20,000. Full-detail worst view (2,000 m) **1,213,920 triangles, 853
  objects** (after item 2: 1,151,792 / 853); LOD0 57 k, LOD1 22 k there. Lap-wide drawn triangles +2.9 M (Walls +0.86 M,
  Hedges +0.97 M, LOD1 copies +0.73 M, Tufts +0.35 M): GMT size and load time to measure (`windows/load_time.py`).
- Tufts (`scenery.near_detail.tufts`, `Scenery._tufts`): two-card clumps of the shrub atlas's long grass, 0.15-0.35 m,
  kind `Tufts` (Full detail only, `draw_m` 100 m, no shadow), 0.8 a metre a side on average in the 0.3-1.5 m band past
  the road edge (in groups, a quarter of the stations bare), and at the road-facing foot of stone walls every 1.5 m
  (half of them). None on pavement, mouths, side roads, the pit strip, or above `moor_bank_above_m` (MoorCover). Pilot:
  2,394 tufts, 19 k triangles over 5 km. Alpha cards at the camera's feet are the pixel cost at 7680 x 1440: keep them
  short and sparse; `tufts.enabled: false` or `detail` to drop them.

## Load time, 13 Dec (and the scenery IBL load crash)

Windows session, 13 Dec night, from the traces in `ModDev/UserData/Log`, `ModDev/UserData/rFMini.dmp` (0.19.1, 20:01),
the files in ModDev, and Loch Drummond's loose `Assets/Materials` and `Assets/MAPs` (read, not copied). Seen = read
in those files; estimated = inferred. No game run.

### A. Why the scenery IBL materials crash the game

1. **What the dump shows (seen).** The faulting instruction at `rFactor2 Mod Mode.exe+0x7003cb` is
   `mov dword ptr [0], 5` (bytes `c7 04 25 00 00 00 00 05 00 00 00`, in the dump's memory): the game stops itself on
   purpose after logging `ELSLog Err: Failed` (twice in both traces). The render thread's stack holds, newest first,
   `smc_water_alb`, `smc_water_Alb`, then `Terrain_002_water.gmt`, `MESHFILE=Terrain_002_water.gmt`, the Materials
   path and `lawn.jso`. Terrain_002_water is the first mesh in the `.scn` that carries a scenery IBL material (mesh
   226 of 12,552; checked by reading every GMT's material names in `.scn` order). So the game failed while loading
   **the albedo texture of the first scenery IBL material**, before the AO/spec, metal/rough or normal maps (none of
   those names is on the stack). The `ps30_IBLStandard` / `ps30_IBLStandardBlend` lines were only the shader set-up
   just before; the shader is not the fault.
2. **The one thing every scenery albedo has and nothing that loads has (seen).** All 30 opaque scenery `_Alb` maps
   were BC1_UNORM_SRGB under a DX10 header (DXGI 72). The road's albedos, which load since v16a, are BC3_UNORM_SRGB
   (DXGI 78). Loch Drummond's 363 maps use BC7 sRGB/linear (99/98), BC5, and plain DXT1/DXT3/DXT5 FourCC; **none
   uses DXGI 72**, and no file of ours in DXGI 72 has ever loaded. 0.18.0's first scenery material (road_mouth /
   road_side, BLEND) also had a DXGI 72 albedo; its mesh (VergeR_001_road_mouth) is triangulated and has the road's
   vertex layout, so packed quads and vertex format are ruled out there. Everything else checked matches stock or a
   working file: JSON keys and `cbParameters` (as stock TREESB/ARMCOA), slot names, StageType, TexChannel, MipLevels
   (-1, as stock), flags, every named texture present in MAPs with a full, well-formed mip chain, names short.
   **Most likely cause: the game's DDS loader does not take DXGI 72 (BC1 sRGB) and fails fatally** (estimated, but the
   dump points at exactly that file).
3. **Fixed in the generator** (`pipeline/textures.py` `put`, `config/materials.yaml` `pbr.scenery.albedo_format`):
   - `albedo_format: bc3_srgb` (default): opaque `_Alb` maps are written as the road's format, BC3 sRGB with alpha 1.
     Cost +12 MB of textures (30 maps, 12.2 MB -> about 24 MB). `dxt1` = plain DXT1 FourCC (as stock
     Barriers_Concwall_Alba, an IBL albedo); `bc1_srgb` = as 0.19.1.
   - BLEND files no longer carry a `normalAltMap` slot on TexChannel 0 while `NORMALALTMAP` is `@Undef` (stock's one
     BLEND with it off, VEH_TRAILER_MOSPORT, has no such slot; GRVL_A names it only with `@Null`). Lower suspicion.
   - **Bisect switch** `pbr.scenery.only: [...]`: when non-empty, only the named materials (of those otherwise on) go on
     IBL. `textures.py lap --only smc_` now also removes the JSONs of materials taken off IBL (it left them before).
   - `pbr.scenery.enabled` stays **false**: the cause is likely, not proven in the game.
   - **14 Dec night: back on, every group** (Chris), plus the stock slot layout (BLEND files padded to stock's 9 entries)
     and a by-group fallback on the installed track (`windows/ibl_switch.py`): `docs/lighting-test.md`.
   - Not changed, but untested anywhere: `VERTEXCOLOR @Null` on bld_render (stock never sets it). Test it on its own.
4. **What Chris tests, in order** (each: `enabled: true`, set `only`, `python pipeline/textures.py lap --only smc_`,
   `python windows/build_mod.py --skip-gmt --moddev`, load, note load or crash; no GMT re-export needed):
   1. `only: [water]`: the exact material that crashed 0.19.1. Loads = the albedo format was the cause.
   2. `only: [water, air_fence, barrier_yellow, metal]`: plain bump materials (barrier_yellow is the first in the
      `.scn` with collision).
   3. `only: [veg_crowns, veg_clusters, tree_crown]`: cut-outs, translucency (their albedos were already DXGI 78).
   4. `only: [bld_window, bld_door, bld_brand]`: atlases.
   5. `only: [bld_render]`: the VERTEXCOLOR one.
   6. `legacy: []` and `only: [road_side, road_mouth]`: the BLEND shader.
   7. `only: []` (all). If step 1 still crashes: `albedo_format: dxt1` and step 1 again; then send the new `rFMini.dmp`
      and trace.

### B. Where the load time goes (seen in the traces)

| Load | "Loading Scene File" to AIDatabase::Init (GMTs, textures) | collision cache step | stall before DynMan::Init | scene to DynMan |
| --- | --- | --- | --- | --- |
| 0.19.2 cold (13 Dec 20:08) | 45.0 s | 8.9 s (`.cbash` 78 MB written at +61.7 s) | 55.7 s | 110.1 s |
| v16q cold (11 Dec 21:03) | 31.0 s | 8.1 s | 53.0 s | 92.8 s |
| v16q warm (11 Dec 21:30) | 7.7 s | 0.6 s | 54.1 s | 63.0 s |
| v15 era, before the v15 `.aiw` (10 Dec 20:17) | 7.3 s | 0.5 s | 0.0 s | 8.3 s |
| Loch Drummond warm | 2.3 s | 0.1 s | 2.0 s | 4.4 s |

- **The stall (about 55 s, cold and warm alike) is the largest single cost.** It began with the v15 `.aiw` (10 Dec
  21:03; the findings already noted "a 60.7 s stall then AIW DEV- reseting Waypoints for grid and pit"), and it ends
  each time with the game writing `SnaefellMountain_Lap.rrshd` (13 Dec: file time +117.45 s, the reset line +117.62 s)
  and logging `AIW DEV- reseting Waypoints for grid and pit because they are found to be different than set
  locations`. Estimated: the game re-derives its waypoint data (and the Real Road file built from it) every load
  because our grid and pit waypoints do not sit where the `[GRID]`/`[PITS]` spots say; `No pit box waypoints found!`
  is logged too. The fix is in the standing list (windows-findings "For the Python pipeline" items 3 and 5:
  `autogengridf=(-1.0, ...)`, grid and pit-box waypoints matching the spots).
- **Scene load, cold, 45 s** for 12,578 GMTs = **3.95 GB** (not 600 MB: that is MAPs, 665 MB, 586 files) and 487 DDS.
  Warm it was a quarter of cold in v16q (7.7 / 31 s), so about 11 s warm is expected now (estimated). The cold extra
  (about 34 s) is first reads of 3.95 GB in 13,000 files: per-file opening and antivirus scanning on first read
  (estimated), not GPU work. v16q to 0.19.2 the scene rose 31 -> 45 s cold as the GMT bytes grew (MoorCover, Tufts,
  Walls LOD1, TreesNear).
- **Collision cache** 8.9 s, cold only (78 MB `.cbash`, built once per install).
- GMT bytes by family (seen): Walls 502 MB, Trees 420, Terrain 372, Shrubs 342, TreesNear 292, MoorCover 234,
  TreeShadow 190 (invisible shadow hulls), RaceSurface 167, Hedges 159; the four collision-only families (CollSolid,
  CollVergeL/R, CollGround) 2,210 files, 259 MB. The add-on writes about 114 B per triangle corner whatever the mesh
  holds (11 Dec finding), so bytes follow corners.

### C. Cuts, ranked by seconds saved (estimates)

| # | Cut | Saves | Where | Safe? |
| --- | --- | --- | --- | --- |
| 1 | Stop the AIW reset: pit-box branch IDs from 106 again (done for 0.20.0, D below) | about 53 s, every load | `pipeline/aiw.py`, `ai.pit_box_branch_ids` | default on; Chris checks the race start (D) |
| 2 | Antivirus exclusion for the rF2 folder on the test PC and rigs | most of the 34 s cold extra (estimated) | Windows settings, Chris / Sim Centre | yes, no track change |
| 3 | Pack the GMTs and MAPs into MAS files (one big file per kind, as stock ships) | part of the cold extra; few file opens | ModMgr / MAS2 (GUI only) | yes; needs Chris at MAS2 |
| 4 | Fewer GMT bytes: drop TreeShadow hulls beyond 30 m (`scenery.tree_shadow_m`), merge per chunk the many small families (RaceDay 612 files, Roofs 611, BldBack 462, Buildings 484, Furniture 386: 2,555 files, 233 MB) | 2-6 s cold, about 1 s warm | `pipeline/scenery.py` grouping | needs a look check and a re-export; not done here |
| 5 | Fewer collision triangles | up to 9 s, cold only | `collision` in `config/track.yaml` | changes what the car touches: not done |

Apart from 1 (D below), nothing in C was switched in the generator: 4 and 5 change
what is seen or touched; 2 and 3 are not generator changes. The measure for each: `windows/load_time.py`, warm and cold.

### D. The 55 s stall: cause and fix (0.20.0)

- **Cause (seen in the traces and the files).** The stall arrived with commit 00afb0d (10 Dec 20:37, "AIW as stock:
  grid branches ..."). Every Snaefell load before it (8 Dec, 10 Dec 20:06-20:17) stalls 0.0 s and logs neither
  warning. Every load after it (10 Dec 21:03 onward, 0.19.2 included) logs `No pit box waypoints found!`, stalls
  53-61 s, then logs the `AIW DEV- reseting Waypoints for grid and pit` line. That commit added the 32 grid branches
  (IDs 2-33) and moved the pit-box branches from **106-116 to 2 + cars = 34-44**. Stock LochDrummond_Long has grid
  branches 2-103 and boxes from **106** (`startinggrid=104`), and in it each grid and box waypoint sits 0.075 / 0.100 m
  above its `[GRID]` / `PitPos` spot, as ours does; heights, pointers and bitfields match stock. So the game reads our
  boxes 34-44 as grid spots 32-42, which `[GRID]` lacks ("different than set locations"), and finds no pit box. It
  then rebuilds the grid and pit waypoints. The 55 s is that rebuild plus the work that follows it, ending with the
  `.rrshd` write (estimated: the game does not log what it spends the time on).
- **Fix** (`pipeline/aiw.py`, switch `ai.pit_box_branch_ids` in `config/track.yaml`): `stock` (default) numbers the
  boxes from 106 again, keeping the grid branches; `after_grid` = 34-44 as 0.19.2. Nothing else in the file changes.
  Default on because both earlier states are seen: v14 (boxes 106 with no grid branches) loaded with no stall and no
  warning; 0.19.2 (boxes 34) stalled every time.
- **Test, in order** (game closed; `python pipeline/aiw.py lap --variants` first):
  1. `python windows/layout_only.py --aiw`: the new default `.aiw`. Load, time it with `windows/load_time.py`. The
     trace should have no `No pit box waypoints found!` and no `reseting Waypoints` line; DynMan::Init should come
     about 1 s after LoadingStatus 0.787. Then a race start with AI (`windows/race_test.py`: LOCALISED, STARTED), the
     grid in order behind the line, and one AI pit stop if possible.
  2. Only if 1 still stalls: `python windows/layout_only.py --aiw-variant no_grid_branches_v14` (the v14 layout with
     boxes at 106) to see whether the grid branches are a second cause.
  3. Back to 0.19.2's file if anything at the start breaks: `--aiw-variant box_ids_after_grid_v15`.
- **Risk.** The grid and racing line are unchanged, and the grid branches stay (they fixed the lap distance in Run
  14). The pit boxes only change their ID. AI pit stops have never worked on 0.19.2 (no box was found), so the new
  IDs can only bring them in. The remaining unknown: whether a branch ID gap (34-105 unused) matters. Stock has one
  too (104-105).

## Not done

- Lower-detail copies of buildings and walls for the distance (they are already a few faces each).
- Game instancing of one tree mesh many times: batching draws fewer objects than 40,000 instances would.

## v12 (8 Dec 2026)

New kinds and their draw distances (`performance.draw_m`): Signs 300 m, FarHedges 800 m (High and
Full), FarBuildings 2,500 m (Medium up), FarWoods 3,000 m, Horizon 14 km, Sea always; Poles, Wires,
TreesNear, TreesFar, BldBack, SideRoads from the dressing and junction work. The far distance is
0.51 M triangles in 842 objects for the whole island, 10 km tiles for the ground and 1 km tiles for
the houses, so only a few are in view.

Predicted worst view at Full: 685,000 triangles and 1,075 objects at 2.0 km (Quarterbridge);
Gooseneck 576,000 / 804; Ramsey 532,000 / 783. The object count is the tight budget (1,200). First
things to hide if the frame rate is short: Wires, TreesNear, FarHedges, FarBuildings.

Collision: 2.04 M triangles collide (v11: 3.29 M); predicted `.cbash` 123 MB by proportion to v11's
199 MB. `config/track.yaml`, `collision`.

## v13: separate collision meshes (branch `claude/v13-collision-mist`, not yet in a build)

What the car touches is no longer what is drawn, except the road itself.

| What | Drawn | Collision (never drawn, `Render=False`) |
| --- | --- | --- |
| Road | `RaceSurface_*` | the same mesh: the driving surface is untouched |
| Verges | `VergeL/R_*` | `CollVergeL/R_*` from `build_track.py`: every row kept at the road edge (no crack), rows further out only where the ground departs from a straight line by `verge_tol_m` (2 cm, to 2 m out) or `verge_far_tol_m` (10 cm); same materials at the same places, so grip matches what is seen |
| Walls, hedges, buildings, barriers, poles | as before | `CollSolid_*` from `pipeline/collision.py`: the outline of each chunk's solids, pulled up from base to top; a lid on anything lower than 1.6 m |
| Bridges, and anything over the road (158 objects: lamp arms, footbridges) | as before | themselves, as in v12 |
| Pit lane chunks | as before | themselves |

Knobs: `collision` in `config/track.yaml`; `mesh: false` gives v12 behaviour back.
Build order: `build_track.py`, `collision.py`, `horizon.py`, `rf2_files.py`.

Not proven in the game: that `Render=False` objects with `CollTarget=True HATTarget=True` are driven
on (the timing gates use `Render=False` and work); that the cache size follows the triangle count.

A stock track's 8 MB is for about 5 km of road. v12's predicted 123 MB over 60.7 km is already about
2 MB per km, so the floor for this lap is tens of MB while the road keeps its 1 m rows (486,000
triangles, about 29 MB by the same proportion). The next lever, if load time still fails, is a
collision road within 2 to 3 mm of the drawn one; not done, because it touches the driving surface.

## v13 crowds (8 Dec 2026)

`pipeline/crowds.py` (`docs/crowds.md`): 38,300 people, 4,200 parked cars, vans and bikes, 840 campsite
items, 560 sheep, all on one cut-out atlas, so each 100 m chunk is one object per kind (Crowds High,
Parked Medium, Livestock High). Measured on the full lap build: worst view at Full 693,000 triangles /
1,081 objects at 2.0 km (v12: 685,000 / 1,075). First things to hide if the frame rate is short:
`density_scale` in `config/crowds.yaml`, or raise Crowds to `full` in `performance.detail`.
