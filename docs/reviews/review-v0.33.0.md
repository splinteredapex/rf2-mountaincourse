# Review of full-lap 0.33.0 (15 Dec 2026)

Written 15 Dec 2026 by a review session (Opus). It was read-only: this file is its only repo output. Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.32.0.md`.

**0.33.0 was built but not exported** (CLAUDE.md, "Export and install only on Chris's word"). It is judged from the backup
`out/backup/build_lap_v0.33.0` (with the pre-flight's regenerated `c_ad_banner_print.dds`), the pipeline log, the film
check and offline renders. **It is the build most likely to be exported and driven tonight**, the first in the game since
0.29.0: it carries four builds' content (0.30.0-0.33.0) at once, all switches on. So this review weights first-load risk
and ends section 3 with what to look at first in the game.

Not planned again here, because `staging-0.34` already does it (now merged into `grip-and-events` at 478f189; commits
after the 0.33.0 build commit a464ea5): clipped hedges stay clipped, coping only where seen and `veg_hedge` on IBL
(91dc21d); tree crown fixes and the Crowds LOD in the view tools (36e08b0); people placement and near form, Creg cream,
Ginger Hall banner, Sulby boards, Braddan wall end (c4cf3ea); Mountain scars and toe (96b0164); landmark passes F and G
(a9463cc, a3eab7f); white walls v2 (016d8c2); start-line crowd, Nook and Governor's re-fit (3c1ae1d); the BC
multiple-of-4 and power-of-two fits (a240428, 8993432); and the fixes for 0.33.0's four film-check regressions (2bd28c7).

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/backup/build_lap_v0.33.0/CHANGES.md`, `review-v0.32.0.md`;
- `out/logs/build_v0.33.0.log` against `build_v0.32.0.log` (warnings, film cap, life stats, group triangle table, draw
  budget, texture total);
- the film check `out/film_check/v0.33.0/` (`accuracy.txt`, `accuracy.csv`, `accuracy_runs.csv`, `regressions.csv`,
  `height_misses.csv`, `heights.csv`, sheets 01-11) against `v0.32.0/`;
- the backup: `objects.csv`, `crowd_people.csv`, `crowd_film_cap.csv`, `landmarks.csv`, `centreline.csv`,
  `textures/materials.json`, `materials/*.json`, every DDS header, the `.scn`;
- `data/roadside_survey.csv` rows at every place judged below;
- `git log a464ea5..staging-0.34` (bodies of 91dc21d, c4cf3ea, 36e08b0, 2bd28c7), `pipeline/textures.py` (the BC fit).

**Words:**
- **SEEN**: read in a file, log, mesh, texture, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Renders (not for committing: some show partner boards):**
- **My own**, of the backup, with `tools/render_offline.py` (defaults: `--draw game`, Full detail, shadows medium), in
  `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/review033/`: stations 180, 620, 3,960, 4,350,
  7,660, 9,380 (and four `--only` kind splits), 13,800, 15,280 (and `--shadows off`), 19,100, 28,090, 32,040, 36,620,
  38,080, 39,180, 42,960, 46,550, 51,400,
  53,250, 54,570, 56,500, 57,760, 58,290; and the texture decodes `faces_032_vs_033.png`, `veg_hedge_atlas.png`,
  `hedge_edge.png`.
- **The film check's 31 renders and sheets 01-11** beside 0.32.0's.
- **The main session's** `out/renders_0.33.0_places/` 01-07 beside 0.32.0's (the rest and the corner set were still
  rendering when this was written).

**Sources credited:**
- **The 2023 onboard lap** (`work/video_2023/tt2023_raw.mp4`, Richard Quayle, chase camera). Frames cut into the
  scratchpad only, with ffmpeg: 166.0, 194.0, 399.6, 577.5, 579.0, 775.5, 806.0, 1125.3, 1131.5, 1165.5 and 1196.0 s;
  and the frames on the film check's sheets.
- **The 2025 onboard lap** (Dean Harrison): through `data/roadside_survey.csv`.
- **The project's surveys:** `data/roadside_survey.csv`, `data/raceday_survey.csv`.

**Caveats (carried):**
- **Offset:** a render at a station shows a place about 40-50 m further on than the film frame at the same station.
- **Colour:** the renderer grades saturation x1.5; colours are compared by hue and lightness only.
- **Light:** scenery is on IBL; the renderer has no IBL probe, no mipmaps, no anisotropic filtering, and gives legacy
  materials a Fresnel sheen (`docs/offline-render.md`). Brightness and the match of legacy against IBL materials are for
  Chris's lighting test, not for these renders.

## 1. Summary, most important first

1. **0.33.0 is fit to export tonight** (SEEN, COMPUTED; details in section 3).
   - Build clean (`git_dirty` false, commit a464ea5); one warning (start 30-69 L crowd, below).
   - Every texture any material names exists (0 missing of 218 materials, 686 DDS); every DDS is a power of two in each
     side and has mips; formats DXT1 179, DXT5 418, BC1-sRGB 6, BC3-sRGB 83: the same DX10 sRGB formats 0.29.0 loaded in
     the game (0.29.0 had 30 and 11). `c_ad_banner_print.dds` is 2048 x 512 in the backup, resampled (UVs unaffected).
   - Largest mesh 19,894 triangles (`Walls_181_wall_moor_2`); 17,830 instances in the `.scn` (0.29.0: 14,388); collision
     1.42 M triangles (expected cache about 86 MB).
   - **The risk is not in 0.33.0's own changes but in what it carries for the first time:** IBL on every scenery group,
     3.15 M triangles of 3D people and 1.08 M of 3D bikes, 153,000 hedgerow plants, 2.2 GB of textures. None of it has
     loaded in the game. `windows/ibl_switch.py --legacy all` is the fallback if the IBL scenery fails.
2. **Hedgerow plants on banks read as dark squares** (SEEN: `r_15280`, also with `--shadows off`; `r_56500` R;
   `r_36620` R; `r_9380` R; film check sheet_04 15,300 L, sheet_07 32,080 L and 32,520 L).
   - Square dark-green patches, about 0.5-1 m, sit on the lit bank face behind fern, ivy and bramble cards, in rows.
     Not shadows (they stay with shadows off). Not the atlas: `veg_hedge.dds` decodes clean (27 % opaque, no texels
     between 1 and 190 alpha, the cells cut out). ESTIMATED cause: the flat ivy and leafy face cards on the legacy shader
     (`veg_hedge` has no `pbr`, SEEN in `materials.json`), drawn much darker than the IBL bank face they lie on; the
     review-v0.32.0 "black rectangles" are the same thing.
   - **staging-0.34 puts `veg_hedge` on IBL (91dc21d)**, which should close it. In 0.33.0 in the game it is the first
     thing to look at on any bank (Glen Helen 15,100-15,400 L, Brandish 56,400-56,600 R).
3. **Bank face v2 is lighter and more yellow, and on the Glen Helen bank reads lime** (SEEN: `smc_bank_Alb` decoded,
   mean sRGB 84, 98, 57 in 0.32.0 to 91, 105, 61 in 0.33.0; COMPUTED: the share of yellow-green texels 33 % to 50 %;
   `r_15280` L, `r_13800`, sheet_04).
   - The dark teal blotches and the stone are gone (as intended), but under the Glen Helen canopy the bank now reads a
     flat, bright lime where the 2023 frame at 322 s shows a dark fern and ivy bank in shade.
   - ESTIMATED: partly the renderer (no probe, so no sky occlusion under trees). Check in the lighting test; if it reads
     lime in the game, bring `bank_face_v2`'s mean back to 0.32.0's and its hue toward the hedge face's (63, 75, 44).
4. **Mountain cut-bank faces read as smooth sand** (SEEN: `smc_moor_bank_Alb` decoded: an even grey-brown with fine pale
   speckle and large soft blotches, no mid-scale structure; `r_46550` L, `r_51400` L, `r_53250` L, `r_54570` L, sheet_09
   Guthrie's L; against the 2023 frame at 1125.3 s and the survey rows 46,564 L "steep grass/heather bank" and 54,456 L
   "earth and rock face, rust and dark soil, heather top").
   - The mean albedo is unchanged (93, 91, 77 against 94, 91, 77: SEEN), as CHANGES says, but the face lost the old map's
     grass strokes. From the saddle the banks read as smooth dunes with dark blotches, not tussocky grass and heather.
   - `moor_bank` is also drawn on 11 lowland banks (COMPUTED from `objects.csv`: 6,374, 6,779, 8,058, 8,737, 17,939,
     18,025, 21,404, 22,749, 24,166, 26,388, 28,764), where this face is the wrong material in kind.
   - staging-0.34 adds scars and a lighter toe (96b0164), not the face's structure. ESTIMATED fix: tussock-scale detail
     (0.2-0.5 m clumps, dark heather patches, pale dead grass) in the face map, and `moor_bank` only above about 150 m.
5. **Handley's: the rail is on the wall top where the film has it on a stepped path at road level** (SEEN: `r_19100`
   against the 2023 frame at 399.6 s; survey 19,102-19,155 R "tall mortared slate wall about 2 m, black pedestrian
   railing along top with spectators", Harrison 19,095-19,186 R "about 3 m").
   - The frame shows a footpath that climbs in steps along the foot of the tall slate wall, behind a low parapet, with
     the black rail on the parapet rising with the steps; the spectators stand at the top of the steps. The build draws
     one 3.2 m wall (`heights.csv`, within) with a brown-looking rail on its top edge and a garden above.
   - **19,090 R is still "extra wall"** in `accuracy.csv` (also in 0.32.0): review-v0.32.0 counted it fixed by e64bdc6
     (backfill); it is not, and nothing in staging-0.34 names it.
   - The left side at 19,017-19,129 L is "tall clipped hedge 2-2.5 m" (2023 row); the build draws a flowering hedge bank
     (the clipped-hedge fix in 91dc21d should cover it).
6. **Walls the film shows ivy-clad are drawn bare, with plant cards stuck on their face** (SEEN: `r_9380` R against the
   2023 frame at 194.0 s; survey 9,348-9,422 R "tall stone wall about 1.6 m, ivy, hedge on top", high).
   - At Greeba Castle the frame shows the wall entirely under ivy. The build draws a bare tan stone wall with rows of
     bright grass and fern cards on the vertical face, which read as stickers.
   - ESTIMATED: the ivy faces (5.4 km in 0.33.0) do not reach rows whose note says "ivy" on a `stone_wall` edge, and the
     near-tuft face plants are placed on wall faces as on banks. Fix: an "ivy" word on a wall row gives the ivy face;
     no face plants on mortared or dry-stone wall faces except the rare wall fern.
7. **Film check: flat, with four regressions (fixes in staging-0.34) and new height misses above** (SEEN).
   - Edges 96.8 %, buildings 92.1 %, runs of 30 m or more 19 (20), unclassified 0: unchanged.
   - Regressions: 200 R and 4,380 R hedge where the film shows a stone wall (the raised film hedges); 10,680 R hedge
     missing; 60,000 L hedge missing. All in 2bd28c7.
   - Height misses 8. Fixed since 0.32.0: 4,400 R, 38,580 R, 59,990 L. New: **3,990 L** hedge bank 3.66 m against 3.0,
     **36,660 R** hedge bank 4.13 m against 3.5 (both "above": the higher bank shells; `r_3960`, `r_36620` show them
     plausible), **7,500 L** Crosby wall 0.95 m against 1.7 (joins 7,510 L), **10,660 R** not built (the regression).
     Carried: **2,760 R** Braddan parapet 0.2 m against 0.8 (c4cf3ea), 3,850 L, 51,430 L.
8. **The race-day fixes work** (SEEN: build log, `crowd_film_cap.csv`, `crowd_people.csv`).
   - Film cap worst stretch 2.48 x (0.32.0: 24 x at 28,020 L, now 2 people for 1 head); 396 stretches at 1.06 x.
   - Sure-empty: 733 rule people dropped over 3,996 m. Brandish approach right 56,200-56,650 R: 48 people to 0 (both
     films: nobody).
   - Ballaugh 28,120-28,139 L: 6 people for the 5 seated on the bench (warning gone).
   - Spectators 7,313 (7,585); head hidden 4.16 %, cards under the road line 0.89 %.
   - **Pit apron 60,500-60,600 L: 33 people (0.32.0: 20)**, where the 2023 frame at 1265.6 s shows it empty; c4cf3ea
     closes the apron.
   - The one warning: "start 30-69 L crowd@wall: 100 heads in the film, 58 placed, none seen from the saddle". The row's
     note says "about 30 standing and seated right behind stone wall", so the 100 is the class figure, not the count
     (SEEN). 3c1ae1d raises the start crowd waist-up.
9. **The Brandish sward reads as long grass** (SEEN: `r_56500` against the 2023 frame at 1165.5 s). The bare humps of
   review-v0.31.0 are gone; both verges carry a continuous tall sward. It reads paler and more straw-coloured than the
   frame's lush June green, and on the right the hedgerow cards (finding 2) break it up. Alpha at 56,500: 2.37 to 2.78
   screens (+17 %; section 4).
10. **Landmarks of passes C-E read as the buildings** (SEEN: sheets, `r_7660`, `r_54570`, `r_42960`, `r_58290`,
    `r_620`).
    - **The Crosby** (7,660): the pub's white gabled front and the THE CROSBY post sign with its motorbike picture, as
      the frame at 166.0 s. Right.
    - **Kate's Cottage** (54,570): the white two-storey cottage, slate roof, two stacks, the gate, the dry-stone wall
      along the right and the wall up the slope on the left, as the frame at 1125.3 s. Right in form. The wall reads
      near-black (`smc_wall_moor_Alb` mean sRGB 78, 75, 69) where the frame shows mid grey-brown slate in shade
      (ESTIMATED: about 30-40 % too dark; carried, not new).
    - **Guthrie's** (42,960): the beehive cairn with the pillar and the seated platform replace 0.32.0's tall obelisk;
      the marshals beside it. The wrapped bale by the One way sign on the left is an eight-sided prism, grey (also at
      Ballaspur, `07_ballaspur`): it reads as a giant nut at 5 m.
    - **Union Mills** (sheet_02): the Railway Inn now cream with a hanging sign, as the 2023 row says.
    - **St Ninian's** (`r_620`): hipped orange-tile roofs on the left, the white rendered block on the right with low
      walls and hedges. The hedge on the low wall reads ragged, not clipped (91dc21d).
    - **Cronk-ny-Mona** (`r_58290`): the cream house with its conservatory at the road, as the frame at 1196.0 s.
11. **Carried look faults still open after staging-0.34** (SEEN):
    - **Laurel Bank rock cutting 13,760-13,804 L** draws as a flat, untextured olive-grey slab with a hole where a bush
      pokes through (`r_13800`; `Walls_055_rock`, 250 triangles). The 2023 row: "exposed earth and rock face with white
      painted rocks or bags at the foot". ESTIMATED: the face's UVs (projected from above, so constant on a vertical
      face) or a missing detail stage.
    - **Upper hedge-bank faces streak vertically** (`r_36620` R, `r_3960` L): the sloping top of tall hedge banks shows
      stretched texels in vertical strokes and a horizontal seam, like layered strata. ESTIMATED: the face's UVs on the
      inclined part.
    - **Far-field shells stand 20-60 m from the road as flat walls of spikes** (review-v0.32.0 finding 8, St Ninian's
      sawtooth; now identified). `r_9380` drawn with `--only FarHedges,FarWoods,TreesFar,Horizon` shows them: tall flat
      vertical sheets of foliage texture with a jagged, flame-like top, two-tone, beside the left wall at Greeba Castle,
      where the 2023 frame at 194.0 s shows a low wall, gorse bushes and an open field (`--only Shrubs`,
      `--only TreesNear,Hedges` and `--only Trees,...` do not draw them). The same silhouettes stand behind the left
      railing at St Ninian's (`01_st_ninians`; the frame at 25.43 s: mesh fence, stand, trees) and behind the Hairpin
      bungalows at 39,200 R (`r_39180`). ESTIMATED cause: the far hedge and tall shells start at 30 m and 84 m
      (`horizon: far_hedges_from_m 30.0, far_tall_shells_from_m 84.0` in the build log) and are drawn where the near
      kinds leave a gap, so a shell meant for 200 m+ is seen side-on at 30 m.

**What is right (beyond the above):**
- **Budgets hold:** worst view (Full) 1,287,052 triangles and 909 objects at 2,000 m (0.32.0: 1,296,002 / 911);
  textures 2,201 MB against 3 GB.
- **Film coverage unchanged:** film 82.0 % L / 82.8 % R, map 3.3 / 2.8 %, film-open 10.8 / 11.3 %, bare runs over 100 m 0.
- **Signs:** 161 drawn, back-to-back faults 0, signs in an edge face 0; 23 posts set out of a bank face onto the verge.
- **Release guard:** `tools/release_check.py` on the backup lists the 15 private materials (partner boards, banner print)
  and says NOT FOR A PUBLIC RELEASE.
- **Hedge face v2** (`smc_hedge_Alb`, the near-black rings gone: texels under 40 from 14.9 % to 5.9 %, COMPUTED) reads as
  leafy boughs on the tall hedge banks at 3,960 L and 36,620 R.
- **Sulby Bridge** (sheet_07): the two people on the right lawn of 0.32.0 are gone, as both films show it empty.

## 2. The review-v0.32.0 plan against 0.33.0 and staging-0.34

0.33.0 was cut before the review-v0.32.0 plan; staging-0.34 holds most of it. Verdicts on staging-0.34 are from its
commit bodies, not a build.

| Plan item (review-v0.32.0) | In 0.33.0 | In staging-0.34 |
| --- | --- | --- |
| 1. First load and fps | Not done (not exported) | Not done |
| 2. Clipped hedges stay clipped | No (Handley's L, St Ninian's R) | 91dc21d |
| 3. Edge coping only where seen | No (battlements at Hillberry 57,760 both sides) | 91dc21d, 016d8c2 (Crosby) |
| 4. Lighting checks (veg_hedge on IBL, black bales) | No (finding 2) | 91dc21d (veg_hedge); bales open |
| 5. Crown white squares | Still at Greeba (`r_9380` top right) | 36e08b0 |
| 6. Regressions 32,220 R, 32,490 R, 2,760 R | No (all three still in `accuracy.csv` / heights) | c4cf3ea |
| 7. Rendered walls white | No (Glen Vine 6,110 R still tan boards) | 016d8c2 |
| 8. People placement and form | Pit apron worse (33) | c4cf3ea |
| 9. Tools know the Crowds LOD | No | 36e08b0 (used here) |
| 10. Sulby Glen Hotel, Glen Helen Inn close | Not rendered here | a3eab7f (Sulby Bridge), not the two fronts |
| 11. IBL albedo BC1 sRGB | No | 36e08b0 (findings only) |
| review-v0.32.0 1.6: 19,090 R counted fixed | **Not fixed** (finding 5) | Not named |
| review-v0.32.0 8: St Ninian's sawtooth | Unchanged | Not named |

## 3. Reliability

**Build:** clean.
- `build_info`: commit a464ea5, `git_dirty` false; survey alignment worst km median 72 m, 0 failed.
- Warnings: the start crowd (section 1.8) and the carried verge-overlap note ("a bend is tighter than the corridor
  width"). `landmarks: not_found` still lists "Bridge: Mountain Road" eight times (carried; a dead entry or intended).
- The film-class build guard ran (unclassified materials 0).

**First load (the files, COMPUTED on the backup):**
- References: every texture named by `materials/*.json` (IBL) and `textures/materials.json` (legacy) exists.
- Maps: all 686 DDS power-of-two with mips; DX10 sRGB headers as in 0.29.0, which loaded. The largest maps: three at
  8,192 x 8,192 (`d_stone`, `n_stone`, `crowd` as in 0.29.0, plus `smc_stone_wall_Alb`, `smc_wall_moor_Alb`, both new since
  0.32.0 and never loaded).
- Meshes: largest 19,894 triangles; `export_gmt.py` stops with "GMT OVER LIMIT" if any mesh is over its limit.
- Lap: 21,542,517 triangles in 21,117 meshes (0.29.0: about 15 M in 14,572). ESTIMATED: about 2 h of Blender export;
  vertex memory 0.15-0.25 GB above 0.29.0, within the rigs' 10 GB.

**First run in the game: what to look at first** (in order; each has a switch):
1. **It loads, and exits cleanly** (`+trace=3`; the trace is written only on a clean exit). A crash after
   `ps30_IBLStandard`: `windows/ibl_switch.py --legacy all` and reload.
2. **Frame rate at the worst places**, before anything else is judged: the start (2.6 screens of alpha), Quarterbridge
   approach 2,000 (15.0), Black Dub 14,500 (11.9), Braddan 2,700 (10.8), 59,400 (10.2), and the busy crowds at
   Ballaugh 27,500, Creg 55,400, the Grandstand. `docs/fps-run.md`. If a place is under 60: `near_tufts` off, then
   `life3d` off, then TreesNear density.
3. **Bank faces with plants** (finding 2): Glen Helen 15,100-15,400 L, Brandish 56,400-56,600 R, Laurel Bank. Dark
   squares on the bank mean the legacy `veg_hedge` (fixed in staging-0.34).
4. **Bank colour under trees** (finding 3): Glen Helen, Ballaspur, Ramsey Hairpin. Lime or dark green?
5. **Mountain cut banks** (finding 4): Guthrie's 42,700-43,100 L, the Verandah 46,500-47,800, 51,000-51,800 L, Kate's
   54,400-54,600 L. Grass and heather, or sand?
6. **The 3D people** at Quarterbridge, Ballaugh Bridge and Creg: do they pop between body and card at about 60-80 m,
   and do the leaning ones' straight-out arms read (`r_620` L)?
7. **Black things on IBL:** wrapped bales (Guthrie's 42,960 L, Ballaspur), kerbs (Chris's "kerb black" check).
8. **Landmarks of passes C-E** at speed: Railway Inn, Crosby, Greeba Castle, Ballacraine, Parliament Square, Ramsey
   Hairpin, Guthrie's, Kate's, Hillberry, Cronk-ny-Mona.
9. **VRAM** at the start and on the Mountain (2.2 GB of textures, both legacy and IBL maps referenced).

## 4. Performance (COMPUTED from the logs and the backup; the game unmeasured)

| Measure | 0.32.0 | 0.33.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,296,002 tris / 911 objects | **1,287,052 / 909** | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.043 M / 1.156 M / 1.246 M | 1.037 M / 1.150 M / 1.238 M | — |
| Lap triangles | 21,756,207 (21,144 meshes) | 21,542,517 (21,117 meshes) | — |
| Textures | 2,186.4 MB, 680 DDS | **2,200.7 MB, 686 DDS** | 3 GB per view |
| Collision | 1,417,376 tris, 3,165 objects | 1,416,465 tris, 3,164 objects | — |
| Crowds / Parked | 3,246,312 / 1,335,639 | 3,149,914 / 1,330,331 | — |
| NearTufts | 1,308,926 | 1,307,012 (152,694 tufts) | — |
| MoorFringe / MoorCover | 81,410 / 650,008 | 123,846 / 670,272 (the sward) | — |

**Alpha (fill rate) per view**, `alpha_cost.py` from `staging-0.34` (it knows the Crowds LOD; run from the scratchpad
against both backups, the rig's three 1,920 x 1,080 screens), in screens of overdraw:

| Station | 0.32.0 | 0.33.0 | of which Trees + TreesNear (0.33.0) |
| --- | --- | --- | --- |
| 0 (start) | 2.48 | 2.63 | 2.63 |
| 2,000 Quarterbridge approach | 14.71 | 14.97 | 14.92 |
| 2,700 Braddan | — | 10.81 | 10.80 |
| 14,500 Black Dub | — | 11.91 | 11.26 |
| 28,000 Ballaugh | 8.87 | 7.66 | 5.48 |
| 56,500 Brandish | 2.37 | **2.78** | 0.06 (MoorFringe 0.62, Shrubs 1.20, NearTufts 0.54) |
| 59,400 | — | 10.18 | 8.54 |

- **0.33.0 changes the cost little:** the sward adds 0.4 screens at Brandish; elsewhere within 2 %.
- **The trees remain the fps risk:** 15 screens of cut-out overdraw at 2,000 m, 11-12 at Black Dub, Braddan and 59,400,
  all on the IBL foliage shader now. At 5,760 x 1,080 that is up to about 90 M alpha-tested fragments a frame before
  occlusion (ESTIMATED: where the frame time goes on an RTX 3080).
- **Frame rate has not been measured since v12.** Tonight's run is the first measure of IBL scenery, 3D people,
  hedgerow plants, tree form v2 and the sward together.

## 5. Cards for Chris

1. **Export 0.33.0 tonight, or wait for 0.34.0?** Options: **export 0.33.0 tonight as the pre-flight says (recommended:
   it is clean, and the first load and fps of four builds' content is worth more than staging-0.34's look fixes; the
   dark squares on banks are the one look fault 0.34.0 removes, and they do not affect loading or fps)**; wait for a
   0.34.0 build (about 2 h of pipeline plus checks before the export can start).

(The handoff's card on rule people where both films say nobody stands; the build has it on and it works: section 1.8.)

## 6. Places rendered for this review

- **180 start** (L): the people on the scaffold stand behind the wall read; the right-side 200 R hedge (regression) is
  behind the gate pier.
- **4,350 Union Mills:** the white rendered walls on the left read right; the 4,380 R hedge sits where the film has the
  rubble wall with the white rail (regression).
- **28,090 Ballaugh:** the seated group behind the low wall with gate piers, small at this distance.
- **32,040 Sulby Bridge approach:** three people stand on the right lawn at 32,040 R (the 2023 frame at 644 s, 40 m on,
  shows it empty).
- **53,250:** a tall dark dry-stone wall on the slope above the left bank (row 53,189-53,428 L "dry-stone wall 5-15 m
  back on the slope": right, if dark).
- **57,760 Hillberry:** stand, crowd and screen; the coping on both walls reads as battlements (91dc21d).
- **9,380 by kind** (`r_9380_shrubs`, `r_9380_treesnear`, `r_9380_trees`, `r_9380_far`): the spiky silhouettes are the
  far kinds (finding 1.11).
- **38,080 Parliament Square approach:** the EVF totem, The Central, Freemasons Hall read; a spectator stands on top of
  a white gate pier on the left (placement).

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60 fps on the
Sim Centre's RTX 3080 rigs (three 60 Hz projectors at 5,760 x 1,080). Ranked by how far each holds the course back.

Not listed, because staging-0.34 (merged into grip-and-events) already does them: clipped hedges, coping where seen,
`veg_hedge` on IBL, crown fixes, people placement and form, Creg cream, Ginger Hall and Sulby boards, Braddan wall end,
Mountain scars and toe, landmark passes F and G, white walls, start-line crowd, Nook and Governor's, and the four
regressions of 0.33.0.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate unproven; four builds' content never loaded** | No fps since v12; IBL on all scenery, 3D people, plants; trees carry 10-15 screens of alpha at the worst places | 3, 4 |
| 2 | **Faces of banks and cut banks** | Lowland bank face lighter and yellower (lime under trees); Mountain cut-bank face smooth sand, also on 11 lowland banks; dark plant squares (fixed in 0.34) | 1.2-1.4 |
| 3 | **Walls the film shows ivy-clad drawn bare, with plants stuck on** | Greeba Castle 9,348-9,422 R; face plants on wall faces lap-wide | 1.6 |
| 4 | **Handley's form** | Rail on a stepped path at road level drawn as a rail on the wall top; 19,090 R extra wall | 1.5 |
| 5 | **Light: IBL untested** | Bank colour under canopy, black bales and kerbs, legacy against IBL | 1.3, 3 |
| 6 | **Far-field shells close to the road** | Flat walls of flame-like spikes 20-60 m off the road where the films show fields, fences or gardens (St Ninian's L, Greeba Castle L, Hairpin R) | 1.11 |
| 7 | **Small objects crude close up** | Eight-sided wrapped bales; Laurel Bank rock cutting a flat slab | 1.10, 1.11 |
| 8 | **Hedge-bank face UVs** | Vertical streaks and strata on sloping tops of tall banks | 1.11 |
| 9 | **Wall colour on the Mountain** | `wall_moor` albedo about 30-40 % dark against the films | 1.10 |
| 10 | **Shader state, road feel, AI, package** | Carried: Ballaugh -2.72 g (27,497); mist and dusk untested; `.aiw`; ModMgr | review-v0.26.0 |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris + main session | **First load and fps** | Export 0.33.0 (card 1), run `docs/lighting-test.md` and `docs/fps-run.md` at Full and High at the places in section 3; switch off one at a time `near_tufts`, `life3d`, scenery IBL foliage, then TreesNear density where a km is under 60; note the items of "what to look at first" | Clean load and exit; fps by km in a findings section; VRAM noted; verdicts on items 3-7 of section 3 | S | none |
| 2 | Main session | **Bank face back to green** | If the game confirms lime: `bank_face_v2` mean to 0.32.0's (84, 98, 57) or darker, hue toward the hedge face; keep the blotch and stone removal | Glen Helen 15,300 L reads dark green as the frame at 322 s | S | none |
| 3 | Main session | **Cut-bank face with tussocks; Mountain only** | Give `smc_moor_bank_Alb` 0.2-0.5 m tussock clumps, dark heather patches and pale dead grass over the even ground, with a matching normal; draw `moor_bank` only on banks above about 150 m (the 11 lowland ones take the sod bank face) | `r_46550`, `r_51400`, `r_54570`, Guthrie's L read as grass and heather against 1125.3 s; no lowland bank with the moor face | S-M | none |
| 4 | Main session | **Ivy where the film says ivy; no plants on wall faces** | A `stone_wall` row whose note says "ivy" gets the ivy face over its height; near-tuft `face` plants off on wall faces (keep the rare wall fern); check every "ivy" row in the survey | `r_9380` R as the frame at 194.0 s; no grass cards on vertical wall faces | S | lowers |
| 5 | Main session | **Handley's as the film** | Model 19,100-19,160 R as the frame at 399.6 s: low parapet at the road with the black rail on it, a stepped footpath rising behind it along the tall slate wall, the spectators at the top; end the wall at 19,095 so 19,090 R is lawn | `r_19100` against 399.6 s; `accuracy.csv` 19,090 R agree | S-M | none |
| 6 | Main session | **Round bales round; rock cutting textured** | Round and wrapped bales with 16-24 sides and smooth normals, black wrap black (`bale_black_wrap` albedo and metal/rough); the Laurel Bank rock face with side-projected UVs and the rock detail map, white-painted rocks at its foot | `r_42960`, `07_ballaspur`, `r_13800` | S | none |
| 7 | Main session | **Bank-face UVs on slopes** | Project the hedge-bank face's UVs along the face's own slope (or triplanar) so the inclined top is not stretched; remove the seam | `r_36620` R, `r_3960` L: no vertical streaks or strata | S | none |
| 8 | Main session | **Far shells kept far** | Find which of FarHedges, FarWoods, TreesFar draws the shells at 9,380 L (render each alone); start them no nearer than the near kinds' reach (about 150 m), or drop a shell cell the films mark open within 100 m of the road | `01_st_ninians`, `r_9380`, `r_39180` without the spikes; worst view unchanged | S | lowers |
| 9 | Main session | **Mountain wall albedo** | Lift `smc_wall_moor_Alb` toward the films' grey-brown slate (mean sRGB about 105-115) after the lighting test | Kate's wall against 1125.3 s | S | none |
| 10 | Main session | **Pit apron and 32,040 R** | Confirm c4cf3ea empties the apron (0.33.0: 33 people); drop the three on the lawn at 32,040 R if no film row places them | `crowd_people.csv` 60,500-60,600 L = officials only | S | none |

**Order:**
- Item 1 decides every cost and is the first load of four builds' content; nothing above it matters more.
- Items 2 and 3 are the largest look questions of this build and need the game's verdict first.
- Items 4-7 are small, film-led and can go into 0.35.0 at once.
