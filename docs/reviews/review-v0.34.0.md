# Review of full-lap 0.34.0 (15 Dec 2026)

Written 15 Dec 2026 by a review session (Opus). It was read-only: this file is its only repo output. Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.33.0.md`.

**0.34.0 was built but not exported** (CLAUDE.md, "Export and install only on Chris's word"). It is judged from
`build/lap` (byte-identical to `out/backup/build_lap_v0.34.0`: `diff -rq` empty), the pipeline log, the film check and
targeted offline renders. Chris plans to export it tonight if it is fit: section 3 gives the verdict and section 4 what
to look at first in the game.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.34.0.md`, `review-v0.33.0.md`;
- `out/logs/build_v0.34.0.log` against `build_v0.33.0.log` (warnings, crowd lines, group triangle table, draw budget);
- the film check `out/film_check/v0.34.0/` (`accuracy.txt`, `accuracy.csv`, `regressions.csv`, `accuracy_runs.csv`,
  `height_misses.csv`) against `v0.33.0/`;
- the build: `objects.csv`, `crowd_people.csv`, `crowd_film_cap.csv`, `dressing_items.csv`, `textures/`, `materials/`,
  the `.scn`, OBJ UVs; `data/roadside_survey.csv`, `data/raceday_survey.csv`, `data/edge_heights_film.csv`,
  `data/film_anchors.csv` and `config/` as they changed between a464ea5 and 5944a8d;
- `pipeline/scenery.py` (`write_obj`, `metre_uvs`), `pipeline/hedgerow.py`, `pipeline/hedgeart.py`,
  `pipeline/dressing.py` (survey barriers), `pipeline/landmarks.py` (bridges), `tools/accuracy_check.py`.

**Words:** **SEEN**: read in a file, log, mesh, texture, render or film frame. **COMPUTED**: worked out here with
throw-away scripts or a repo tool run read-only. **ESTIMATED**: my judgement.

Stations are metres along the lap. Renders are offline (`tools/render_offline.py`, defaults) into
`out/review_v0.34.0/r/` (not committed; some show partner boards): 620, 2,730, 9,380, 15,280 (and `--only NearTufts`
for 0.34.0 and the 0.33.0 backup), 19,100, 46,550, 54,570, 58,900. The renderer caveats of review-v0.33.0 stand (no IBL
probe, saturation x1.5, a render shows a place 40-50 m beyond the film frame at the same station).

**Sources credited:**
- **The 2023 onboard lap** (`work/video_2023`, Richard Quayle, chase camera). Frames cut with
  `tools/film_survey.py frame video_2023 <station> --grab out/review_v0.34.0/f23` (true stations through the checked
  alignment): 2,740, 2,770, 19,080, 23,110, 23,140, 32,210, 32,240, 37,660, 37,690, 58,860, 58,900, 59,230, 59,260,
  59,440, 59,470, 59,530, 59,560, 59,750, 59,780 (film times in the text).
- **The 2025 onboard lap** (Dean Harrison, `work/video_harrison`): frames at 2,740-59,750 the same way, and its survey rows.
- **The project's surveys:** `data/roadside_survey.csv`, `data/raceday_survey.csv`.

## 1. Summary, most important first

1. **Fit to export tonight** (SEEN, COMPUTED; section 3). Clean build at 5944a8d (`git_dirty` false), version 0.34.0,
   695 DDS all power-of-two with mips, 0 missing texture references across `materials.json` and 91 PBR JSONs, largest
   mesh 18,976 triangles, 17,790 `.scn` instances, worst view 1,285,286 triangles / 907 objects, textures 2,211 MB. Nothing
   in 0.34.0 adds a load risk that 0.33.0 did not carry. The fps risk rises in one place (finding 4).

2. **The dark squares behind bank plants are NOT fixed, and their real cause is found: every hedgerow plant card shows
   a 3 x 3 block of its atlas instead of one plant** (SEEN, COMPUTED).
   - SEEN: `r_15280` (Glen Helen left bank) still shows rows of dark square patches; drawn with `--only NearTufts`, each
     plant is a grid of three-by-three different plants (bushes over spiky plants over foxgloves): the rows of the
     4 x 4 `veg_hedge` atlas. The 0.33.0 backup drawn the same way shows the same grids, so putting `veg_hedge` on IBL
     (91dc21d) changed the shader, not the fault.
   - COMPUTED: in the OBJs all sampled `veg_hedge` UVs are in the thousands (e.g. `vt 9678.58 513.04`), a median face
     span of 0.71 UV (one atlas cell is 0.25), against 0 of 3,780-57,000 for `hedge_edge`, `veg_crowns`, `veg_shrubs`,
     `crowd`.
   - Cause (SEEN in code): `write_obj` in `pipeline/scenery.py` (about line 8567) keeps the generator's UVs only for a
     fixed list of atlas materials (`veg_crowns`, `veg_clusters`, `veg_shrubs`, `veg_moor`, `hedge_edge`, ...); `veg_hedge`
     (added with the hedgerow plants, 0746a78) is not in it, so `metre_uvs` re-projects every card at one UV per metre.
     The same bug hit the flags in 0.20.0 (the comment beside the list says so).
   - Effect: all 152,000-odd plants on hedges, banks and wall faces (`NearTufts`, 1.18 M triangles) draw the wrong art:
     the dark squares on banks, the "stickers" on walls (Greeba Castle, review-v0.33.0 finding 6) and the ragged look of
     clipped hedges partly come from this. **A one-word fix** (add `veg_hedge` to the list) and a build check (no
     cut-out atlas material may carry metre UVs). No cost change: same quads, same texture.

3. **The film check's headline gain is mostly the check's own rule change** (COMPUTED).
   - `tools/accuracy_check.py build/lap --end-inclusive` (the 0.33.0 rule) on 0.34.0 gives **96.9 %**, not 97.3 %; 0.33.0
     was 96.8 %. So the build's own gain is +0.1 point; the other 0.4 is the new end-exclusive bins.
   - With the same rule: **19 bins fixed** (200 R, 960 L, 2,840 L, 4,380 R, 7,530 L, 10,660-10,680 R, 27,510 L,
     32,220 R, 32,490 R, 52,310 L, 55,350 L, 59,420-59,450 R, 59,520 L, 59,560 R, 60,540 L) and **12 regressed**: exactly
     the 12 that CHANGES lists as "new to fix". The 7 others are the rule change, as CHANGES says.
   - Height misses rise from 8 to 11: 2,760 R is fixed (Braddan wall end); new are 2,010 R (stone wall 1.25 m where the
     note says 0.6), 10,680 R (clipped hedge built 0.23 m against 1.0), 52,440 L (moor bank 0.38 m against 1.0, ESTIMATED
     the toe band's removal) and 59,470-59,480 R (finding 5).

4. **The worst fill-rate place got worse: 2,000 m (Quarterbridge approach) 14.97 to 16.97 screens of cut-out overdraw**
   (COMPUTED, `tools/alpha_cost.py` on both builds): TreesNear 4.96 to 5.76, Trees 9.95 to 11.15 (95 to 97 tree objects).
   Elsewhere flat or lower (start 2.63 to 2.29, Braddan 10.81 to 10.70, Black Dub 11.91 to 11.99, 59,400 10.18 to 9.44).
   ESTIMATED cause: the crown floret and trunk-to-fork change (`tree_form_v2_fix`; `veg_crowns.dds` and `veg_clusters.dds`
   changed) or two more trees in view. It is the first place to watch in the fps run.

5. **The 12 real regressions come from three generator causes** (SEEN in frames and config; section 2):
   - **Hand fixes keyed to the old Nook alignment (6 bins, 59,260-59,780).** The Nook/Governor's re-fit (3c1ae1d) moved
     the 2023 rows 5-56 m through two new anchors (the estate road 59,422 to 59,477 R), and the frames agree with it (the
     2023 frame at 59,440, 1226.6 s: the clipped hedge ends at the drive, the pale house with its concrete panel fence
     just beyond). But the hand fixes written against the old stations did not move: `config/course.yaml`
     `survey_edge_fixes` 59,250-59,480 R hedge and `data/edge_heights_film.csv` 59,400-59,482 R clipped hedge now run
     over the re-placed estate-road mouths at 59,258-59,270 and 59,468-59,482.
   - **Landmark-pass edge overrides that replace rather than add, or claim a whole 10 m cell (3 places).** Braddan
     2,770-2,780 R, Kirk Michael 23,140 L, Sulby Bridge 32,240 R.
   - **A race-day barrier lost (37,690-37,700 R).** The blue tarpaulin along the garden hedge at the kerb is SEEN in the
     2023 frame at 762.95 s; 0.33.0 drew it (`race_barrier_air` at 37,706.7 R), 0.34.0 does not.

6. **Carried look faults of review-v0.33.0, still open** (SEEN in renders): lowland bank face lime under trees
   (`r_15280`; `smc_bank_Alb` unchanged); Mountain cut-bank face smooth sand (`r_46550`, `r_54570`; `smc_moor_bank_Alb`
   unchanged; scars on 594 m only); Handley's built as one tall wall with the rail on top (`r_19100`; 19,090 R still
   "extra wall"); far-field shells as flat flame-like walls close to the road (`r_9380` left, `r_15280` over the road
   ahead); Kate's wall near-black (`r_54570`); eight-sided bales; Laurel Bank rock slab.

7. **What 0.34.0 fixes** (SEEN, COMPUTED):
   - Stones-on-edge coping 8,303 m to 300 m (log `near_wall_coping_m`); the Greeba and Hillberry battlements are gone
     (`r_9380` right: a flat mossed top).
   - Braddan Bridge right past the railing: the 0.75 m coped rubble wall (`r_2730`, 2023 frame 81.0-81.7 s), height miss
     gone.
   - Start crowd warning gone (30-69 L: 101 of 101 seen); pit apron 60,500-60,600 L 33 to 17 people; 32,020-32,060 R
     lawn 3 to 1; film cap worst stretch 2.48 x to 2.12 x; head hidden 4.16 % to 2.9 %.
   - The four 0.33.0 regressions (200 R, 4,380 R, 10,680 R, 60,000 L) agree.
   - Signpost Corner shield blocks read as the film's row of printed panels (finding 9.3).

8. **The start crowd is about three times the film's** (SEEN): `crowd_film_cap.csv` 30-69 L: 100 film heads, 101
   people, but the only row there (36-66 L, 2023 high) says "about 30 standing and seated right behind stone wall". The
   cap uses the class figure (crowd = 100), not the note's count; waist-up (3c1ae1d) now makes all 101 visible.

## 2. The 12 regressions, each against the films

"Same rule" means `accuracy_check.py --end-inclusive`, so the bin rule cannot explain them.

| Station | Film (SEEN) | Built 0.33.0 → 0.34.0 | Cause in the generators | Fix |
| --- | --- | --- | --- | --- |
| 2,770-2,780 R | 2023 81.7 s: low coped rubble wall at the back of the pavement, dense hedge and trees on the bank behind it (row 2,762-2,856 R "tall green hedge ... a low stone wall in places") | hedge@3.7 → wall@2.1 only | `data/edge_heights_film.csv` row 2,750-2,788 R (`braddan_bridge_wall_end`, c4cf3ea) sets the edge's single kind to `stone_wall`; the survey's hedge behind it is dropped. The wall is right; the hedge is lost | Let the row keep a hedge behind (as `survey_edge_wall_behind`), or end the hedge row's replacement at the wall's back face |
| 23,140 L | 2023 484.2 s row: rubble wall ~1.2 m from 23,146 | barrier@0.2, wall@2.1 → barrier@0.2 | `survey_edge_fixes` 23,113-23,146 L pavement_only (`km_bank_edge`, pass G) claims the whole 23,140-23,150 cell (rows draw cells up to ceil(to_m / 10)), so the wall starts at 23,150, 4 m late | to_m 23,140, or let edge rows share a cell as `dressing.cell_share` does |
| 32,240 R | 2023 649.3 s (frame at 32,240): the kerbed grass wedge; the red sandstone parapet starts further on | open → fence, wall | Sulby Bridge style (`sulby_bridge_v2`, runs R 32,251-32,300) drawn with the bridges entry's `extra_m` (3 m default, `landmarks.py` line 884) and its rail into the 32,240 cell. ESTIMATED | `extra_m: 0` on that style, or clip to `runs` |
| 37,690-37,700 R | 2023 762.95 s: blue tarpaulin barrier at the kerb along the garden hedge, the bungalows and junction corner beyond | barrier@1.4, hedge@2.1 → hedge@2.1 | The race-day row 37,692-37,712 R "air_fence, blue, plain, at junction corner" (setback 0) drew `race_barrier_air` at 37,706.7 R in 0.33.0; 0.34.0's `dressing_items.csv` has none. The only barrier rules new in 0.34.0 are `survey_barriers.cell_share` and `far_setback` (c4cf3ea). ESTIMATED: one of them drops the run (the neighbouring 37,709-37,744 R row is 5+ back behind a nearer hedge) | Rebuild the dressing step with each switch off to find which; then exempt a setback-0 run |
| 59,260 R | 2023 1222.4-1222.7 s row: estate road mouth (re-placed 59,258-59,270); 2025: grass verge, houses behind | hedge@1.9 → hedge | `survey_edge_fixes` 59,250-59,480 R hedge (written to the old alignment) runs over the re-placed mouth | Move the fix to start after the mouth (59,270) |
| 59,470-59,480 R | 2023 1226.6 s (frame at 59,440): the clipped hedge ends at the drive; the pale house with its concrete panel fence beyond; 2025: "brick wall with fence panels" | hedge@2.1 / wall@1.0, hedge@2.1 → hedge@2.4 / wall@1.0 | The same fix and the frame-height row 59,400-59,482 R (clipped 1.3 m) cover the re-placed drive 59,468-59,482; the 2023 row there is now "unclear", so the 2025 row speaks. Also the two new height misses (59,470 R 0.43 m, 59,480 R not built) | End both at about 59,465; draw the panel fence 59,468-59,482 |
| 59,560-59,570 L | 2023 1229.7-1231.0 s row (re-placed 59,531-59,581 L): grass and fern verge, orange cone, timber fence behind (frame at 59,530: the closed old road's mouth and yellow barriers ahead-left) | bank@0.2 → barrier, fence | The re-fit moved the verge row 13 m on, so the bins that were bank are now verge; the race-day barriers still end where they did. Half the check's (the fence is in the note) | Re-place the Nook race-day barrier rows and the panel clip by the same shift |
| 59,780 L | 2023 1236.5 s: grass bank with rhododendron and ferns | wall@1.0, bank@1.0 → wall@1.0, bank@7.1 | The re-fit moved the sod-bank row ends 5 m (59,769 to 59,774); the near bank is lost from one cell. ESTIMATED. The frame at 59,750 (1235.8 s) also shows a timber post-and-rail fence with a gate and a stone pier on the left that no row lists | Check the cell; add the fence row if a second frame confirms it |

**What to change so this does not recur:** when a re-fit moves film rows, move the hand fixes in the same stretch
(`survey_edge_fixes`, `edge_heights_film.csv`, dressing `clip`s) by the same alignment, or key them to film time
rather than station; and a check that flags a hand fix crossing a film opening.

## 3. Reliability and the export verdict

**Verdict: 0.34.0 is fit to export tonight** (SEEN, COMPUTED).
- Build: commit 5944a8d, `git_dirty` false; survey alignment worst km median 72 m (2023) and 66 m (2025), 0 failed;
  one warning, the carried verge-overlap note; unclassified materials 0; Version 0.34.0 in `config/package.yaml`.
- Maps: 695 DDS (DXT5 422, DXT1 182, BC3-sRGB 85, BC1-sRGB 6), all power-of-two in both sides with mips; 0 missing
  references. Five 8,192 x 8,192 maps (`crowd`, `d_stone`, `n_stone` as in 0.29.0; `smc_stone_wall_Alb`,
  `smc_wall_moor_Alb` as in 0.33.0). New maps: `smc_earth_face_*`, `smc_moor_earth_*`, `b_/s_moor_earth`,
  `d_/n_earth_face`, `smc_veg_hedge_Alba` (the scars and the IBL hedgerow plants).
- Meshes: 20,917, largest 18,976 triangles (`Walls_185_wall_moor`); `export_gmt.py` stops on any over its limit.
- Lap triangles 22,172,098 (0.33.0: 21,542,517); the rise is the 3D people's form (Crowds 3.15 M to 4.17 M, +130 a
  person) less coping (Walls 2.95 M to 2.69 M) and plants (NearTufts 1.31 M to 1.18 M). ESTIMATED: the Blender export a
  few minutes longer than 0.33.0's; vertex memory about +0.05 GB.
- Collision 1,413,450 triangles in 3,155 objects (cache about 85 MB).
- Release: `private_sources.csv` lists the 15 private materials: **not for a public release**.

**The hedgerow plant UV bug (finding 1.2) does not block the export**: it costs nothing in frame rate or loading, and
it has been in every build since 0.32.0. But it is the most visible look fault and a one-word fix. **If a 0.34.1 patch
(that fix alone) can be built, film-checked and pre-flighted before Chris starts tonight, export 0.34.1 instead**;
otherwise export 0.34.0 and judge the plants knowing the cause.

## 4. First run in the game: what to look at first (in order)

1. **It loads and exits cleanly** (`+trace=3`). A crash after `ps30_IBLStandard`: `windows/ibl_switch.py --legacy all`.
2. **Frame rate at 2,000 m (Quarterbridge approach) first**: 17 screens of cut-out overdraw, the lap's worst and up 13 %
   on 0.33.0. Then Black Dub 14,500 (12.0), Braddan 2,700 (10.7), 59,400 (9.4), Ballaugh 28,000 (7.4) and the busy crowds
   (start, Ballaugh 27,500, Creg 55,400). If under 60: TreesNear density, then `tree_form_v2_fix`, then `life3d`, then
   `near_tufts`.
3. **Hedgerow plants up close** (Glen Helen 15,100-15,400 L, Brandish 56,400-56,600 R, St Ninian's 620 R, Greeba
   9,380 R): grids of different plants in one card and dark squares mean the UV bug (finding 1.2), not the lighting.
4. **The start crowd** at 30-69 L: about 100 people waist-up where the film shows about 30 (finding 1.8).
5. **Bank colour under trees and Mountain cut banks** (carried): lime at Glen Helen? sand at Guthrie's, the Verandah,
   Kate's?
6. **The 3D people** at Quarterbridge, Braddan, Ballaugh, Creg: the new faces and hands, the body-to-card switch, the
   straight-armed leaners on the St Ninian's railing (`r_620` L: arms out level over the rail, still odd).
7. **Landmarks of passes F and G at speed**: Ballaugh Bridge, Sulby Bridge (red sandstone parapet), May Hill, Kirk Michael
   bank, Bedstead estate, Bray Hill churches, Signpost shields, Creg cream.
8. **VRAM** at the start and on the Mountain (2.21 GB of textures).

## 5. The review-v0.33.0 findings against 0.34.0

| review-v0.33.0 finding | 0.34.0 | Evidence |
| --- | --- | --- |
| 2. Dark squares behind bank plants | **Not fixed**; cause found (UV bug, finding 1.2) | `r_15280`, `--only NearTufts` on both builds, OBJ UVs |
| 3. Bank face lime under trees | Not addressed (`smc_bank_Alb` unchanged) | `r_15280` L |
| 4. Mountain cut-bank face smooth sand; `moor_bank` on 11 lowland banks | Not addressed (`smc_moor_bank_Alb` unchanged); scars on 594 m and the toe band removed | `r_46550` L, `r_54570` L |
| 5. Handley's form; 19,090 R extra wall | Not addressed | `r_19100`; `accuracy.csv` 19,090 R extra |
| 6. Ivy walls bare with plants stuck on | Not addressed; the "stickers" are partly the UV bug | `r_9380` R |
| 7. Four regressions | Fixed | `accuracy.csv`, same rule |
| 8. Pit apron 33 people | 17 (13 crowd, 4 marshals) at 60,500-60,540 L; the films: "about 3" (2023, med) and "4-6 a frame" (2025, med). About 2 x, acceptable | `crowd_people.csv` |
| 8. Start warning | Gone; but about 3 x the note's count (finding 1.8) | log, `crowd_film_cap.csv` |
| 10. Kate's wall near-black; eight-sided bales | Not addressed | `r_54570` R |
| 11. Laurel Bank rock slab; hedge-bank UV strata; far-field shells | Not addressed; the far shells SEEN again | `r_9380` L, `r_15280` |
| review-v0.32.0: coping battlements | Fixed (8.3 km to 0.3 km) | log, `r_9380` |
| review-v0.32.0: Braddan 2,760 R height | Fixed | `height_misses.csv` |

## 6. Performance (COMPUTED from the logs and the build; the game unmeasured)

| Measure | 0.33.0 | 0.34.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,287,052 tris / 909 objects | **1,285,286 / 907** | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.037 / 1.150 / 1.238 M | 1.028 / 1.141 / 1.236 M | — |
| Lap triangles | 21,542,517 (21,117 meshes) | 22,172,098 (20,917) | — |
| Textures | 2,200.7 MB, 686 DDS | **2,211.2 MB, 695 DDS** | 3 GB |
| Crowds / Walls / NearTufts | 3.15 M / 2.95 M / 1.31 M | 4.17 M / 2.69 M / 1.18 M | — |
| Spectators | 7,313 | 7,353 | — |

**Alpha (screens of cut-out overdraw, the rig's three screens), `alpha_cost.py`, same tool on both builds:**

| Station | 0.33.0 | 0.34.0 | of which Trees + TreesNear (0.34.0) |
| --- | --- | --- | --- |
| 0 start | 2.63 | 2.29 | 2.28 |
| 2,000 Quarterbridge approach | 14.97 | **16.97** | 16.91 |
| 2,700 Braddan | 10.81 | 10.70 | 10.68 |
| 14,500 Black Dub | 11.91 | 11.99 | 11.35 |
| 28,000 Ballaugh | 7.66 | 7.35 | 5.25 |
| 56,500 Brandish | 2.78 | 2.92 | 0.06 |
| 59,400 | 10.18 | 9.44 | 8.14 |

**Film coverage** (log): film 82.0 % L / 82.7 % R, map 3.3 / 2.8 %, film-open 11.0 / 11.5 %, the rest rule; bare runs
over 100 m 0.

## 7. Other observations from the renders

1. **Braddan** (`r_2730`): the church, the scaffold staging with 3D people, the boards; on the right the railing, the
   new low wall and the trees (the hedge behind the wall missing: section 2).
2. **St Ninian's** (`r_620`): hipped houses, the white rendered block with its low white wall and gate piers, the
   clipped hedge on the wall reads ragged with dark patches (the UV bug).
3. **Signpost Corner** (`r_58900` against the 2023 frame at 1210.7 s): the row of yellow and dark printed panels with
   the hand-in-shield stands on the grass inside the corner, as filmed; the mini-roundabout disc is right (paint survey
   58,898). The film's panels form an even, continuous row against a tall dark hedge bank; the build's blocks show
   gaps and steps, the dark panels are brown (59, 47, 42 in `sp_shield_dark.png`) where the film's read dark grey-violet,
   and the bank behind reads as a flat brown top. ESTIMATED: small.
4. **Kate's** (`r_54570`): the cottage right; the left cut bank smooth sand with tussock cards; the right wall near-black.
5. **The Verandah** (`r_46550`): the fences and the moor read; the cut bank on the left smooth sand with dark blotches.

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60 fps on the
Sim Centre's RTX 3080 rigs (three 60 Hz projectors at 5,760 x 1,080). Ranked by how far each holds the course back.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate unproven; five builds' content never loaded** | No fps since v12; IBL on all scenery, 3D people, plants; 17 screens of cut-out overdraw at 2,000 m (+13 %), 10-12 at Braddan, Black Dub, 59,400 | 3, 6 |
| 2 | **Hedgerow plants show the wrong art lap-wide** | Every `veg_hedge` card carries metre UVs: 3 x 3 atlas blocks, dark squares on banks, stickers on walls | 1.2 |
| 3 | **Faces of banks and cut banks** | Lowland bank face lime under trees; Mountain cut-bank face smooth sand (also on 11 lowland banks) | 1.6 |
| 4 | **Hand fixes out of step with film re-fits** | Nook/Governor's 59,250-59,780: hedges over re-placed mouths, height rows misplaced; Braddan hedge lost; KM wall 4 m late; Sulby wedge wall; a filmed barrier lost at 37,690 R | 2 |
| 5 | **Far-field shells close to the road** | Flat flame-like walls 20-60 m off the road (Greeba L, Glen Helen ahead, St Ninian's, Hairpin) | 1.6 |
| 6 | **Crowd counts from class figures** | Start 30-69 L 101 people for "about 30"; other rows whose note gives a count | 1.8 |
| 7 | **Handley's form; ivy walls** | Rail on the wall top where the film has a stepped path; ivy-clad walls drawn bare | 1.6 |
| 8 | **Light: IBL untested** | Bank colour under canopy, black bales and kerbs, legacy against IBL | 4 |
| 9 | **Small objects and faces close up** | Eight-sided bales, Laurel Bank rock slab, hedge-bank UV strata, Kate's wall dark, leaning people's straight arms | 1.6, 7 |
| 10 | **Shader state, road feel, AI, package** | Carried: Ballaugh -2.72 g (27,497); mist and dusk untested; `.aiw`; ModMgr | review-v0.26.0 |

### Plan

**Key:** Size S is under half a day, M one to two days. Risk is the risk to frame rate or load time.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris + main session | **First load and fps** | Export 0.34.0 (or 0.34.1, item 2) tonight; `docs/lighting-test.md`, `docs/fps-run.md` at Full and High, 2,000 m first; switch off one at a time TreesNear density, `tree_form_v2_fix`, `life3d`, `near_tufts` where a km is under 60 | Clean load and exit; fps by km in a findings section; VRAM noted | S | none |
| 2 | Main session | **Hedgerow plant UVs (0.34.1 patch)** | Add `veg_hedge` to the atlas list in `write_obj` (`pipeline/scenery.py`); a build check that fails when any cut-out atlas material (`veg_*`, `hedge_edge`, `crowd`, flags) has OBJ UVs outside 0-1; also check the 254 sampled `veg_moor` UVs over 4 | `--only NearTufts` at 15,280 shows one plant a card; `r_15280`, `r_9380` without dark squares or stickers | S | none |
| 3 | Main session | **Nook hand fixes to the re-fit** | Move `survey_edge_fixes` 59,250-59,480 R to 59,270-59,465, `edge_heights_film.csv` 59,400-59,482 R to end at 59,465, the Nook race-day barrier rows and clip by the re-fit's shift; draw the panel fence 59,468-59,482 R; a check that flags hand fixes crossing a film opening | 59,260, 59,470-59,480 R, 59,560-59,570 L agree; height misses 59,470-59,480 gone | S | none |
| 4 | Main session | **The other four regressions** | Braddan wall row keeps the hedge behind it; KM pavement fix to 23,140; Sulby style `extra_m: 0`; find which of `cell_share` / `far_setback` drops the 37,692-37,712 R air fence and exempt setback-0 runs | 2,770-2,780 R, 23,140 L, 32,240 R, 37,690-37,700 R agree | S | none |
| 5 | Main session | **Fill rate at 2,000 m** | Compare 0.33.0 and 0.34.0 crowns at 2,000 m (`alpha_cost --kinds Trees,TreesNear --csv`); if `tree_form_v2_fix` adds the area, trim the floret cards or the crown card size there | 2,000 m back to 15 screens or under, no look loss | S | lowers |
| 6 | Main session | **Crowd counts from the note** | When a race-day row's note gives a count ("about 30", "3-5"), cap to it, not the class figure | Start 30-69 L about 30-40 people | S | lowers |
| 7 | Main session | **Bank face back to green; cut-bank tussocks, Mountain only** | As review-v0.33.0 items 2-3, after the lighting test | Glen Helen as the 2023 frame at 322 s; Guthrie's and Kate's banks read grass and heather | S-M | none |
| 8 | Main session | **Far shells kept far** | As review-v0.33.0 item 8 | `r_9380` L, `r_15280` without the spikes | S | lowers |
| 9 | Main session | **Handley's; ivy walls** | As review-v0.33.0 items 4-5 (after item 2: the stickers may go with the UV fix) | `r_19100` against 399.6 s; `r_9380` R against 194.0 s | S-M | none |
| 10 | Main session | **Measure the check honestly** | Report each build's film check under both bin rules until the end-exclusive rule has a baseline | CHANGES shows both | S | none |

**Order:** item 1 decides every cost and is the first load of five builds' content. Item 2 is the cheapest large look
gain on the lap and can ride on tonight's export as 0.34.1 if it is ready in time. Items 3-6 are small, film-led and
belong in 0.35.0. Items 7-9 need the game's lighting verdict first.
