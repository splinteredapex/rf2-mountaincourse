# Review of full-lap 0.23.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus; read-only; this file is its only repo output). Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.22.0.md`.
**0.23.0 has not been driven.** It was installed in ModDev at 07:35 on 14 Dec. 0.24.0 is building for Chris's 20:00
drive. Everything here comes from the backup, the logs, the film check, the 20 corner renders and film frames.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/backup/build_lap_v0.23.0/CHANGES.md`, `out/logs/CHANGES_v0.24.0.md` (so
  that nothing 0.24.0 already fixes is planned again);
- the commits `a23aad3` (Manx by class), `9629db3` (Mountain Mile walls, texture trims), `d25d204` (pole audit),
  `d028560` (white fill), `b990435` (W06 pad, regressions, tabards), and `docs/pole-audit.md`;
- `docs/reviews/review-v0.22.0.md` and the last sections of `docs/windows-findings.md`;
- the logs `out/logs/build_v0.23.0.log`, `export_v0.23.0.log` (743 k lines) and `install_v0.23.0.log`;
- the film check `out/film_check/v0.23.0/` (accuracy, heights, runs, regressions, 11 sheets), compared with `v0.20.0`,
  `v0.21.0` and `v0.22.0`, and `history.csv`;
- the backup: `build_info` (in the log), `manx_forms.csv`, `dressing_items.csv`, `buildings.csv`, `junctions.csv`,
  `objects.csv`, and the scenery OBJs at 42.9-43.7 km;
- `data/mountain_white_walls.csv`, `data/raceday_survey.csv` and `data/roadside_survey.csv` at the Mountain Mile,
  `config/materials.yaml` (`white_paint`), `pipeline/scenery.py` (`_manx_form_of`) and `tools/film_check.py`
  (`heights`).

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Sources credited:**
- The 2023 onboard lap (`work/video_2023`). Frames were cut at true stations with
  `tools/film_survey.py frame video_2023 <station> --grab` into the session scratchpad, looked at, and never copied:
  - 3,300; 6,050 (141.95 s); 6,110 (142.93 s); 6,200 (144.38 s); 9,000; 18,600; 19,500;
  - 24,420 (507.66 s); 24,560 (510.67 s); 24,700 (513.92 s); 24,900 (517.49 s); 26,100; 26,900; 29,500; 36,500;
  - 42,955 (902.60 s); 42,975; 43,578 (918.42 s); 43,600 (918.88 s); 43,625 (919.39 s); 43,638 (919.65 s);
    43,650 (919.88 s); 58,300.
- The survey rows from it and from the Harrison 2025 onboard (`data/raceday_survey.csv`, `data/roadside_survey.csv`).
- OpenStreetMap (ODbL) through `buildings.csv` and `junctions.csv`; Poly Haven and ambientCG (CC0) as in
  `assets/cc0/CREDITS.md`.
- Renders: the film check's 31 renders for 0.22.0 and 0.23.0, and the 20 corner renders in
  `out/renders_0.23.0_corners/`. Some show partner hoardings, so they are not for committing.

## 1. Summary, most important first

1. **The Manx banks by film class work: tall-hedge height agreement is back** (SEEN `history.csv`, `heights.csv`;
   COMPUTED).

   | Height class (film check) | 0.20.0 | 0.21.0 | 0.23.0 |
   | --- | --- | --- | --- |
   | hedge, high | 99.7 % | 89.9 % | **99.4 %** |
   | hedge, mid | 98.6 % | 97.0 % | 98.4 % |
   | hedge, stated height | 78.1 % | 70.2 % | 78.2 % |
   | wall, mid | 95.5 % | 93.1 % | 93.6 % |
   | all | 94.5 % | 90.8 % | **94.2 %** |

   - From 0.21.0 to 0.23.0, 245 high hedge-bank cells turned from "below" to "within", and 14 turned the other way.
   - **The 0.3 points still short of 0.20.0 are mostly the check, not the build.** All 15 Mountain white-wall cells
     (10 at 43 km, 5 at 45 km) read 0.1-0.3 m tall in `heights.csv`. The wall meshes stand 0.78-0.93 m above the road
     at every one of those stations (COMPUTED from `Walls_*_wall_mtn_white` in `scenery_s09/s10.obj`). So `heights()`
     mismeasures the walls with coping stones: the foot and top percentiles fall on the dense band and stone vertices.
     Counted right, all would be about 94.4 % (COMPUTED).
   - **Real leftovers:**
     - 59,420-59,470 R: tall ivy bank, built at 1.06-1.17 m (0.20.0 had 1.67-2.52 m);
     - 56,420 R: tall overgrown bank, built at 1.36 m;
     - 42,940-42,950 L: steep 1.5-2 m grass bank, built at 0.17-0.37 m since the W02 wall went in (0.21.0).
   - **One misclassification class** (SEEN `manx_forms.csv`, `pipeline/scenery.py` `_manx_form_of`). The gorse words
     win over "clipped" even when the note puts the gorse *behind* the hedge:
     - 16,770-16,869 L, "clipped hedge with gorse behind", is drawn `tall_gorse`, the gappy form;
     - 17,270-17,399 R, "clipped hawthorn hedge … gorse behind", likewise.

     Film-check render 16,800 L shows a lumpy, yellow-flecked bank. The 2023 frame (358.4 s) shows a neat, low,
     clipped green hedge. About 230 m are clearly wrong. A few more sod-bank runs read "gorse in the field" or "gorse
     behind" (16,910-17,159 R, 57,350-57,539 L), up to about 0.6 km in all (ESTIMATED).
2. **The Mountain Mile walls are now right, and so is the W06 pad. Two rows were left behind** (SEEN in frames
   918.42-919.88 s, the film check and the meshes).
   - **Right:**
     - The film check agrees at every cell from 43,570 to 43,630 on both sides (0.22.0 had 6 cells wrong).
     - The rock netting on the left and the posts and wire on the right between the culverts match the 43,600 frame.
     - The W06 pad's mesh is in the 43,580-43,590 R bin, 0.1-0.5 m off the edge. The 43,578 frame shows the black
       pad at the wall's near end.
     - The phantom white air fence on the right is gone.
   - **Left behind:**
     - **The blue sheeted block** (`raceday_survey.csv` 43,625-43,630 L, old timing) now stands in front of the first
       5-10 m of W07, which starts at 43,620. The 43,600 frame shows it at the end of the netting, *before* the wall
       (about 43,612-43,618).
     - **The 43,640-43,650 R "regression" is a stale survey row, not a missing wall.** `roadside_survey.csv` still has
       the parapet at 43,591-43,667 R. The 919.65 s frame shows W08 ending beside the camera at about 43,638, and the
       919.88 s frame shows only posts and wire. The build is right; trim the row.
3. **New: the same misread survives at Guthrie's approach. A white air fence is drawn over the W02 wall** (SEEN: data,
   mesh and the 2023 frame).
   - The 2025 row `raceday_survey.csv` 42,948-42,977 L reads "air_fence, white with yellow-and-black band". That is
     the W02 culvert wall misread, the same mistake 0.23.0 clipped at 43,545-43,630 R and 43,010-43,035 R.
   - The 2023 frame at 42,955 (902.6 s) shows W01 and W02 bare: whitewashed castellated coping and the band, no
     barrier.
   - The build draws race-day air fence at 42,940-42,979 L, 0.1-0.9 m off the edge and up to 1.19 m high, in front of
     W02 (0.6-1.1 m) (COMPUTED from the `RaceDay_*` meshes).
   - Corner render `16_guthries` shows a grey, smeared block on the left verge. It is ESTIMATED to be this fence.
   - 0.24.0 does not clip it (its `config/dressing.yaml` has no row for 42.9 km).
4. **The poles from the films are a clear gain, but the ends of each line came from a 100 m strip and some are off by
   up to 250 m** (SEEN frames; COMPUTED from `dressing_items.csv`).
   - **Missing lines:** none found. All 9 frames cut where the audit says there are none (3,300, 9,000, 18,600,
     19,500, 26,100, 26,900, 29,500, 36,500, 58,300) show no pole line, only a padded sign post at 3,300 R, which is
     built. The film check's bare runs and buildings are unchanged.
   - **Rhencullen** (line 24,400-25,050 R): the frames at 24,420 and 24,560 show a clear sky on the right with no pole
     or wire. The first pole is in the 24,700 frame. The build has five poles at 24,403-24,603 R, and film-check render
     24,500 shows one with its wires. So about five false poles sit at the line's early end.
   - **Glen Vine** (line 5,560-7,060 R): the 6,050 frame shows the lamp-carrying pole on the **left**, blue pad at its
     foot. That pad's pole is built at 6,093 L. The 6,200 frame shows the next lamp pole on the right, and the 6,110
     frame shows the wires crossing. The build keeps the whole line and its lanterns on the right (6,063 R, 6,119 R).
     ESTIMATED: two or three poles and one lantern are on the wrong side.
   - **Count:** 241 `film_pole` plus 20 `power_pole` in `dressing_items.csv` (261 against the 258 claimed;
     ESTIMATED: the pads' poles are counted differently). Pole heads (bracket or cross-arm) are still unverified, as
     the audit itself says.
5. **Frame rate is still unmeasured, fourteen builds on. 0.23.0 adds no load: the worst view is flat and textures are
   down 9.7 %** (SEEN logs).
   - **Worst view, Full detail:** 1,240,109 triangles and 878 objects (0.22.0: 1,242,507 and 876). That is 83 % and
     73 % of budget.
   - **Textures:** 1,699.2 MB in 519 DDS files (0.22.0: 1,882 MB), 57 % of the 3 GB view budget.
   - **Lap:** 15.35 M triangles, 14,544 meshes; collision 1.33 M triangles.
   - The **texture trims** are spec maps (hedge 4096 → 1024; bark and trunk 2048 → 512) and the white wall's colour
     and spec maps (8192 → 4096 and 1024). In the renders the white walls read the same at Guthrie's
     (`16_guthries`, film check 43,010), and hedge and bark look unchanged in every render. ESTIMATED: invisible on the
     rigs. Spec at 512-1,024 px is below what a 1440p screen resolves on a trunk or hedge more than 2 m away. The
     game's specular response is not proven offline.
6. **The white fill at 0.10 cannot be judged offline** (SEEN renders; COMPUTED).
   - At 22,860, 27,510, 12,240, 6,110 and 38,140, the mean of the bright pixels moves by -2 to +2 levels between 0.22.0
     (fill 0.18) and 0.23.0 (0.10). The offline renderer does not model the GMT `Emit_Color`.
   - The only test is in the game. 0.22.0, the 0.18 comparison, is no longer installed, so tonight's 0.24.0 drive (fill
     0.10) can only say whether shaded whites now look grey.
7. **The three regressions are fixed, and the film check moves the right way** (SEEN `accuracy.csv`).

   | Place | 0.22.0 | 0.23.0 |
   | --- | --- | --- |
   | 10,900-10,910 L, pub wall | missing | wall@2.0, agree |
   | 32,470-32,510 L, Ginger Hall | kerb railings fence@0.4 in front of the hedge | hedge only, agree |
   | 38,240-38,270 R, Parliament Square boards | wrong (building@1.8) | barrier@0.2, agree |

   - Edges 96.7 → 96.8 %; wrong cells 126 → 118; runs of 30 m or more 21 → 20; buildings 92.1 % (flat since 0.18.0);
     unclassified materials 186 → 0.
8. **Marshal tabards are in the data but cannot be told apart in the renders** (SEEN `config/crowds.yaml`, renders
   02 and 05; ESTIMATED).
   - Tabards are drawn only at Quarterbridge (1,850-2,060; SEEN film 57.1 s) and Ballacraine (12,200-12,340;
     ESTIMATED).
   - At corner-render resolution, one orange top shows in the Quarterbridge group. Elsewhere the marshals wear orange
     overalls (`16_guthries`), which matches what the films show at most posts.
   - Judge them in the game.
9. **Reliability is good** (SEEN).
   - **Build:** one pass. `git_commit 669e3a0`, `git_dirty False`.
   - **Export:** 14,570 meshes, 192 materials and 123 animated stages, all given their frame count, exit 0.
   - **Install:** it reports "0 given their frame count". That is correct: the patch is idempotent and the export had
     already set them (`windows/gmt_anim_fix.py`).
   - **Edge coverage:** film 82.2 % L and 82.7 % R, film-open 10.4 % and 10.6 %, map 3.3 % and 2.9 %, old log 0.2 % L,
     rule 0; bare runs over 100 m: 0. As in 0.22.0.
   - **Known and unchanged:** the verge fold warning, and Ballaugh at -2.72 g and 111 km/h (27,497).

## 2. Against the films, by what 0.23.0 targets

### 2.1 Manx banks by film class (good; two small leftovers)

- **Forms** (SEEN `manx_forms.csv`, 1,040 runs):

  | Form | Length |
  | --- | --- |
  | solid | 37.4 km |
  | default (ESTIMATED, the films say nothing on what grows) | 12.9 km |
  | gorse | 9.0 km |
  | tall_gorse | 2.6 km |

  Build log: `manx_form_solid_m 38029`, `bank_face_clumps 91699`, `manx_gap_m 306`.
- **Look** (SEEN corner render `08_barregarrow`, film-check renders 15,120 and 21,010):
  - the left bank at Barregarrow is a continuous, solid hedge bank again, no longer the gappy form 0.21.0 put there;
  - flat, edge-on leaf cards still jut from the right bank in `07_sarahs_cottage`. That is carried from review-v0.22.0
    2.2 (hedge and bank dressing, not the Manx form).
- **The note parser:**
  - "gorse behind", "gorse in the field" and "bracken beyond" make the bank itself gappy and gorse-topped;
  - 228 m are clearly wrong (16,770-16,869 L and 17,270-17,399 R, both "clipped … gorse behind");
  - see the summary for the rest.
- **The height check:** see summary 1. The Mountain white walls mismeasure, and three real low runs remain.

### 2.2 Mountain Mile (right; one row to move, one to trim)

| Item | 0.23.0 | Film (2023 unless stated) | Verdict |
| --- | --- | --- | --- |
| W05 L 43,577-43,593, W06 R 43,582-43,593 | white walls, coping, band | both culvert walls from 918.42 s | right |
| W07 L 43,620-43,640, W08 R 43,618-43,638 | white walls | alongside at 919.39 s; W08 ends beside the camera at 919.65 s | right |
| Between (L) | rock netting, 1.3 m | mesh over broken rock (918.88 s) | right |
| Between (R) | posts and wire, 2 m off | posts and wire on the falling slope | right |
| W06 pad | in the 43,580-43,590 R bin | black pad at W06's near end (918.42 s) | right |
| Blue sheeted block | 43,620-43,630 L, in front of W07 | end of the netting, before W07 (918.88 s) | **5-10 m late** |
| White air fence R | gone | none | right (fixed) |
| Film check 43,640-43,650 R | "missing wall" | posts and wire only (919.88 s) | **stale survey row** |

### 2.3 Guthrie's approach (new finding)

- W01 (42,943-42,962 R) and W02 (42,944-42,958 L) are built right (SEEN meshes: 0.84-0.86 m above the road).
- A 2025 race-day row puts an air fence over W02 (see summary 3). It is the same misread class as the three clips
  0.23.0 added. A fourth clip, `{from_m: 42940, to_m: 42980, side: L, kinds: [air]}`, removes it. The bale at
  42,966-42,969 (SEEN 2023 903.0 s) stays.

### 2.4 Telegraph poles (good; line ends need a finer pass)

- **The method is sound.** It reads every 100 m (2023) and 200 m (2025) and keeps the survey's single poles. "No pole
  here" is now SEEN, not a rule.
- **Weakness:** a line's start and end are only as good as the 100 m strip, and the poles are spaced evenly from the
  first station. Rhencullen starts about 250 m early (summary 4). The other 13 lines' ends were not checked here.
- **Glen Vine:** the line changes sides (see summary 4).
- **Not checked here:** wire sag, pole heads, stay wires, and the eight road crossings.

### 2.5 Texture trims, white fill, regressions, tabards

See summary items 5-8.

### 2.6 Carried, seen again in these renders (not new)

- **Crosby, 8,020 L** (film-check sheet 3): a white, rendered pier block on the verge. The film shows an open verge
  with cars in the field beyond. ESTIMATED: it is a junction pier at the OSM track mouth at 8,001 L
  (`junctions.csv`), which the film does not show. It is not in 0.24.0.
- **Glen Vine, 6,110 R:** a flat, tan-brown box hedge where the film (142.93 s) shows a tall laurel hedge. The same in
  0.22.0, with the same mean colour (112, 96, 58).
- **Quarterbridge crowd:** one seated figure stands in a solid blue square (corner render 02). ESTIMATED: a chair
  drawn as a flat card. Check it after 0.24.0's crowd rework.
- **Start line, 110 m:** the build has tall trees close on both sides and a kinked white centre line. The film shows
  the open grandstand side and straight lane lines. ESTIMATED: partly the film check's camera. Do not change the paint
  without a closer look.

## 3. Reliability

- **Build:** one pass from a clean tree (`669e3a0`). The surface check ran. Survey alignment: 81 km checked, worst km
  median 72 m (km 49), 0 failed.
- **Export:** 14,570 meshes, exit 0. Only the three known stock-token notes.
- **Film check:** ran clean; 0 unclassified materials.
- **Tooling gaps found:**
  1. `film_check.heights()` misreads the Mountain white walls (summary 1);
  2. the film check reads `roadside_survey.csv` rows that the curated walls file has since corrected (43,591-43,667
     R);
  3. as in review-v0.22.0, there is still no crowd check in the film check.

## 4. Performance (COMPUTED from the backup; the game unmeasured)

| Measure | 0.22.0 | 0.23.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,242,507 tris / 876 objects | 1,240,109 / 878 | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.01 M / 1.12 M / 1.19 M | 1.01 M / 1.12 M / 1.19 M | — |
| Lap meshes / triangles | 14,676 / 15.34 M | 14,544 / 15.35 M | — |
| Textures | 1,882 MB, 519 DDS | 1,699 MB, 519 DDS | 3 GB per view |
| Poles / wire spans | 591 / about 470 | 261 / 192 | — |
| Collision | 1.34 M tris | 1.33 M tris | — |

**fps risk** is unchanged from review-v0.22.0, ranked (ESTIMATED):
1. alpha overdraw from the moor cards and tufts, hedge clumps and crown cards;
2. crowd cards (0.24.0 cuts about a third of the lowland people);
3. dapple casters (0.24.0 drops them at Low).

0.23.0 itself is neutral to slightly positive.

## 5. review-v0.22.0 plan: what moved

| # | Item | State |
| --- | --- | --- |
| 1 | fps and load | **Open**: tonight's drive |
| 2 | Crowd supports by the film | In 0.24.0 |
| 3 | Bungalow finish | In 0.24.0 |
| 4 | Scenery IBL bisect | **Open** |
| 5 | Dapple off at Low | In 0.24.0 |
| 6 | Moor hue, second pass | **Open** (needs captures) |
| 7 | Crowd check in the film check | **Open** |
| 8 | Near leftovers (crown planes, limb cards, edge-on clumps) | **Open** (seen again, `07_sarahs_cottage`) |
| 9 | Far hedges and woods | Being worked (far-woodland slabs) |
| 10 | Governor's island and corner boards | Partly: the Governors line (card) is in 0.24.0; the island and boards are open |
| 11 | WP10 left-overs and the Crosby white boxes | **Open** (a white pier at 8,020 L too) |
| 12 | Road feel | Waits on the drive |

## 6. What to watch for in tonight's drive (0.24.0, or 0.23.0 if 0.24.0 does not pass)

1. **fps by km**: at Full, then High, and once with shadows at Low. Floor: about 100-110 fps on the test PC for 60
   on the 3080s. Note cold and warm load times.
2. **Shaded white fronts at fill 0.10**: Kirk Michael (22.8-23.9 km) and Ballacraine. Grey or right? Take a capture
   of each.
3. **Guthrie's approach left (42.94-42.98 km)**: a white or grey air fence in front of the white wall means summary 3
   is confirmed.
4. **Mountain Mile (43.57-43.64 km)**: two pairs of white culvert walls, netting left, wire right, the blue block
   before the second left wall (not on it).
5. **Poles**: Rhencullen (24.4-24.7 km R: none until about 24.7 km) and Glen Vine (6.0-6.2 km: the lamp pole on the
   left first).
6. **Cronk-y-Voddy 16.8 km L and 17.3 km R**: a neat clipped hedge, or a gappy gorse bank?

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a pass/fail 60+ fps on the
Sim Centre's RTX 3080 rigs. Ranked by how far each holds the course back. The last column says what 0.24.0 (building
now) does about it, so the plan below does not repeat it.

| Rank | Area | Missing or wrong | Evidence | 0.24.0 |
| --- | --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No fps since v12; 15.35 M lap tris, 1.7 GB, alpha moor, hedges and crowns | 5, 4 | fewer people; dapple off at Low |
| 2 | **Shader state** | Scenery IBL off since 0.19.2; whites lean on an emissive fill nobody has seen in the game | 6; review-v0.21.0 | no |
| 3 | **Far land** | Faceted slabs and prisms at 200-600 m (Governors, Braddan, Glen Helen; `08_barregarrow` right) | renders | being worked (0.25.0) |
| 4 | **The Mountain's look** | Moor tan, not olive; scattered dark shrub dots; misread race-day rows (Guthrie's air fence; Mountain Mile blue block) | 1.2, 1.3; review-v0.22.0 1.6 | Bungalow and gorse only |
| 5 | **Hedge and bank form, close** | Edge-on clump cards; "gorse behind" made gappy; 3 low tall-bank runs; box-like clipped hedges (Glen Vine 6,110 R) | 1.1, 2.1, 2.6 | no |
| 6 | **Film-checked dressing ends** | Pole lines start and end to ±250 m; Glen Vine side change; pole heads unverified | 1.4, 2.4 | no |
| 7 | **Local film disagreements** | 20 runs of 30 m or more; buildings flat at 92.1 % since 0.18.0 (60 missing); Crosby white pier; start-line trees | film check | signs, give-ways, Joey Dunlop, Windy and Creg (yes) |
| 8 | **Check tooling** | Height check misreads coping walls; stale survey rows; no crowd check | 3 | no |
| 9 | **Road feel unverified** | Ballaugh -2.72 g; car-run bumps unused | 1.9 | no |
| 10 | **Light and sky** | Mist, fog and dusk untested with the fill and dapple | — | no |
| 11 | **Pits, AI, package** | `.aiw` speeds, `.rfcmp`, ModMgr install | findings | no |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.
- **Not repeated here** (0.24.0 does them): the direction-sign audit, give-way half width, the Manx flags, the Joey
  Dunlop Foundation, the wall band, the Governors line, the Kirk Michael split, the film-driven crowds, the Bungalow,
  dapple off at Low, the Windy phantoms, the Windy hut, the Gooseneck gorse and the Creg box. Also not repeated: the
  far-woodland slabs (being worked).

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris, tonight | **fps, load and whites** | TestBed lap at Full and High, and one with shadows at Low; cold and warm load; captures of shaded white fronts at Kirk Michael and Ballacraine | A findings section with fps by km, load times, and a verdict on fill 0.10 | S | none |
| 2 | Main session | **Mountain race-day misreads** | (a) Clip the 2025 air-fence row at 42,940-42,980 L (`dressing.race_day` clips; W02 misread; 2023 902.6 s bare). (b) Re-station the blue sheeted block to 43,612-43,618 L (918.9-919.2 s). (c) Trim `roadside_survey.csv` 43,591-43,667 R to 43,591-43,638. (d) Sweep every 2025 "white … yellow-and-black band" row against `mountain_white_walls.csv` | No race-day mesh in front of any W01-W12 wall (a script over the `RaceDay_*` meshes); the film check shows no 43,640-43,650 R regression; corner render `16_guthries` has no grey block on the left | S | none |
| 3 | Main session | **Height check: walls with coping** | In `film_check.heights()`, take a wall's top as its highest course (98th percentile, or the coping's own top) and its foot from the road-side face; add a unit test on W03 | Mountain white walls read 0.8-0.95 m; height:all about 94.4 % on 0.23.0 with no build change | S | none |
| 4 | Main session | **Pole line ends and sides** | For each of the 14 lines and 8 crossings, cut 2023 frames every 20 m for 300 m around each end; move `from_m` and `to_m` to the first and last seen pole. Glen Vine: split into L (to about 6,100) and R (from about 6,150), with the lanterns on the side the film shows. Look at pole heads at full resolution, one per line | Rhencullen: no pole before about 24,680 R (frames 24,420 and 24,560); Glen Vine render at 6,050 shows the lamp pole on the left; `docs/pole-audit.md` updated | S-M | none |
| 5 | Main session | **Manx form: gorse placement** | In `_manx_form_of`, ignore gorse, scrub or bracken words that follow "behind", "beyond", "in the field" or "above"; "clipped" or "trimmed" then wins; re-log `manx_forms.csv` | 16,770-16,869 L and 17,270-17,399 R are `solid`; render 16,800 L shows a clipped hedge, as the 2023 frame at 358.4 s does | S | none |
| 6 | Main session | **Three low tall-bank runs** | 59,420-59,470 R and 56,420 R: lift to the film's high class (1.6-2.5 m); 42,940-42,950 L: draw the 1.5-2 m grass bank behind W02 | `heights.csv`: these 9 cells "within" | S | none |
| 7 | Main session, after item 1 | **Scenery IBL bisect** | Carried (review-v0.20.0 item 4). If IBL lands, set `white_paint.fill` to 0 | Loads without `onFatalError 11`; shaded Kirk Michael front at 0.8-1.1 of the sunlit road | M | low |
| 8 | Main session, after the captures | **Moor hue, second pass** | Carried (review-v0.22.0 item 6). Measure the in-game moor at 47,750 and 49,490 against the film; move `moor_olive` toward G ≥ R; thin the dark shrub dots on the open moor (`16_guthries`) | In-game capture: R/G of the near bank within 5 % of the film's | S | none |
| 9 | Main session | **Crowd check in the film check** | Carried (review-v0.22.0 item 7). Per side per 50 m, people against the film's class and place | Flags any run over 2 × the cap on 0.24.0; a column in `history.csv` | S | none |
| 10 | Main session | **Near leftovers** | Carried. No crown or limb card larger than 2 m within 15 m; bank-face clumps turned at least 30° off edge-on; the Glen Vine 6,110 R box hedge given a hedge body, not a block | Renders 15,120, `07_sarahs_cottage` and 6,110 with no flat planes or boxes in the near third | S | none |
| 11 | Main session | **Crosby whites** | Carried. Drop the junction pier at the 8,001 L track mouth where the film shows an open verge; texture or drop the two white boxes at about 7,640 L | Film-check render 8,020 and render 7,600 with no white blocks | S | none |
| 12 | Main session, card to Chris | **Governor's island and corner boards** | Carried (review-v0.20.0 item 8) | As there | S | none |
| 13 | Main session, after the drive | **Road feel** | Carried, if Chris flags Ballaugh or the Ginger Hall bumps | Chris's notes | S-M | none |

**Order.**
- Item 1 decides every cost, and for the whites it is the only possible test.
- Item 2 is cheap. It removes the one place where 0.23.0's own fix left a new error on screen: a barrier drawn over
  the famous white walls.
- Items 3 and 4 make the checks and the poles trustworthy.
- Items 5 and 6 finish the Manx pass.
- Item 7 is still the largest look lever, after the fps table exists.
- Add no new alpha or crowd content until that table exists.
