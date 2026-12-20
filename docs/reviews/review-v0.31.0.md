# Review of full-lap 0.31.0 (15 Dec 2026)

Written 15 Dec 2026 by a review session (Opus). It was read-only: this file is its only repo output. Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.30.0.md` and
`review-v0.29.0.md`.

**0.31.0 was built but not exported** (CLAUDE.md, "Export and install only on Chris's word"), so it has no game files and
has not been driven. It is judged from the backup `out/backup/build_lap_v0.31.0`, the pipeline log, the film check and
offline renders.

0.32.0 is building. Not planned again here:
- what 0.32.0 does (`docs/handoff.md`, "15 Dec, overnight"): scenery IBL and film haze, 3D spectators, marshals and
  tents (`life3d`), hedgerow plants, house extras and wall coping, tree form v2, the nine landmark remodels, the lush
  rough-verge tint, the Spar crowd rule, Sulby Bridge boards, Handley's edge, St Ninian's gabled bays, the release guard
  and the `moor_value` YAML fix;
- what agents are running for 0.33.0: the review-v0.30.0 fixes and landmark passes C and D.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.31.0.md`, `review-v0.30.0.md`, `review-v0.29.0.md`;
- logs: `out/logs/build_v0.31.0.log` and `film_check_v0.31.0.log`, against the 0.30.0 logs;
- the film check `out/film_check/v0.31.0/` against `v0.30.0/` (`regressions.csv`, `heights.csv`, `height_misses.csv`,
  `accuracy.txt`, `accuracy_runs.csv`);
- the backup, compared file by file with 0.30.0's: `house_types.csv`, `buildings.csv`, `crowd_people.csv`,
  `crowd_film_cap.csv`, `crowd_supports.csv`, `signs.csv`, `build_info.yaml`, `textures/`;
- code and config: `pipeline/crowds.py` (`_film_floor`), `pipeline/raceday.py` (`clear_cells`), `pipeline/landmarks.py`
  (`_film_clear`), `config/dressing.yaml` (`boards_by_film`, `banner_boards.print`), `config/crowds.yaml`
  (`weak_empty`, `top_up.floor`), `config/course.yaml` (Brandish rough verges, `film_edge_taper`);
- the commits 93aa8a0, 4d11e47 and 7f543bd;
- data: `data/raceday_survey.csv`, `data/roadside_survey.csv`, `data/sign_audit.csv` at the places below.

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Renders (not for committing: several show partner boards and the private banner print):**
- **15 of my own**, of the backup, one at a time with `tools/render_offline.py`, in
  `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/r31/`, at stations 220, 600, 670, 1,380, 1,700,
  2,600, 3,830, 4,110, 4,190, 19,040, 28,000, 32,470, 37,700, 56,460 and 59,400.
- **The main session's** `out/renders_0.31.0_places/` 01-11 (the rest and the corner set were still rendering), set
  beside `out/renders_0.30.0_places/` where useful (`01_st_ninians`, `10_handleys`, `11_rhencullen`, `13_ginger_hall`).

**Sources credited:**
- **The 2023 onboard lap** (`work/video_2023/tt2023_raw.mp4`, Richard Quayle, chase camera). Frames cut into the
  scratchpad only, with ffmpeg: 17.0, 25.43, 26.93, 38.9, 46.5, 100.67, 110.15, 111.5, 398.26, 399.41, 576.9, 657.5,
  763.6, 1165.46, 1225.8 and 1227.84 s.
- **The 2025 onboard lap** (`work/video_harrison/harrison_raw.mp4`, Dean Harrison, handlebar camera): 1014.4 s.
- **The project's surveys:** `data/raceday_survey.csv`, `data/roadside_survey.csv`, `data/sign_audit.csv`.

**Caveats (carried):**
- **Offset:** a render at a station shows a place about 40-50 m further on than the film frame at the same station.
- **Colour:** the offline renderer grades saturation x1.5. Colours are compared by hue and lightness only.
- **`moor_value`:** a YAML `on:` bug left it on in 0.30.0 and 0.31.0 against Chris's card (handoff); the Mountain banks
  here are not 0.29.0's brightness. 0.32.0 fixes it. Not judged.

## 1. Summary, most important first

1. **The review-v0.29.0 plan is delivered, and in most places it shows** (SEEN: renders against frames; COMPUTED: file
   diffs). The verdict per item is in section 2. The ones a rider will notice first:
   - **The Spar shows.** The blue sheet at 4,167-4,212 R now stands about 1.1 m; the ground-floor windows, the door and
     the red SPAR board read over it (`r_4190` against 111.5 s). The raised spectators on a deck above the sheet are the
     0.32.0 fix, not planned here.
   - **The Union Mills bridge is bare.** No boards on the right parapet at 4,100-4,166 (`r_4110` against 110.15 s); the
     red-and-white blocks on the left stay where both films put them.
   - **The Douglas semis are back** (44 houses retyped, all where the films show semis: St Ninian's 419-552 R, Bray Hill
     691-717 R). `r_670` shows hipped tile roofs and canted bays with aprons on the right, as at 26.93 s.
   - **The 59,450 R block is the right building.** The 2023 frame at 1225.8 s and the 2025 frame at 1014.4 s both show a
     long, flat-roofed, brick-clad building with tall glazed panels behind a hedge. Review-v0.29.0's "trees and a shed"
     read was 40 m later (1227.84 s) and was wrong; the build now follows the frames (`r_59400`).
   - **The Brandish sign** stands at 56,515 L on a yellow board and reads in `r_56460` as at 1165.46 s.
   - **Handley's wall-top people and the film floor:** 12,810 L, 19,120 R, 23,310 R and 31,710 R now place 2-4 seen people
     each where 0.30.0 placed none. Film stretches where a rider sees nobody fell from 17 to 10.
2. **The Brandish verges are still bare humps, not long grass** (SEEN: `r_56460` against 1165.46 s).
   - **The film:** both verges are continuous long, seeding grass about 1-1.5 m tall (ESTIMATED from the rider), a
     single tree on the left, open fields beyond.
   - **The render:** rounded grey-brown banks with a smooth, almost bare face; tufts of grass stand on them one by one,
     with dark shrub cards between. On the right a short dry-stone face shows. It reads as moorland scrub on earth
     mounds, not a hay-high grass verge.
   - The kind is right (rough, dry, uncut); the density and height are not. The rough tufts are spaced like the
     Mountain's (`m2: 2.5` per clump, `height_scale 0.55`), so the bank face shows between them.
   - **Cost:** the 2.8 side-km of survey rough verges added 30,576 alpha-tested triangles over the lap (MoorCover
     +21,912, MoorMid +6,512, MoorTall +2,152; COMPUTED from the object tables). Opaque walls fell by 10,044.
   - 0.32.0's lush tint changes the colour, not the density (handoff); this finding is about density and height.
3. **A floor top-up bug left 30 people for one head at Ballaugh 28,010-28,047 L** (COMPUTED: `crowd_film_cap.csv`,
   `crowd_people.csv`; code: `pipeline/crowds.py` `_film_floor`).
   - The 2023 row (28,022-28,033 L, 576.9 s) logs "1 standing in hedge gap". 0.31.0 places 30 people on a bank support
     behind the 3 m hedge bank, every one with its head 1-2 cm below the bank top (`head_clear_m` -0.01 to -0.02); one
     counts as seen. The log's "worst stretch 30.00 x" (0.30.0: 3.00 x) is this stretch.
   - **The cause:** `_film_floor` tries a person at each station until `want` are seen, but keeps every try that is
     placed and hidden. Here each try lands hidden by a centimetre, so it keeps all of them. 8,320 L (+2 hidden) is the
     same.
   - **The look:** in `r_28000` none of them shows from the road at 28,000. From further back or on a crest, a row of 30
     scalps along the hedge top may (ESTIMATED). It costs about 30 alpha cards for nothing.
   - The film frame at 576.9 s shows a tunnel of tall hedges and trees and nobody on the left.
4. **The film check's four new regressions are its own error; the fifth pair is the intended board drop** (SEEN:
   `regressions.csv`, `film_check_v0.31.0.log`).
   - 32,560-32,570 R (Ginger Hall) and 37,720-37,730 R (Ramsey, Lezayre Road) read "barrier missing / wrong": these are
     the new `af_banner_print` runs, which the check did not classify ("unclassified 1 (2 objects)"). 582d0be fixes the
     class. The boards are there: `r_37700` shows the print on the blue boards at 37,716-37,755 R, and `r_32470` at Ginger
     Hall.
   - 10,550-10,560 R (Peel Road bridge) is the parapet-board drop, checked in the frames (216.8 s, 182.9 s;
     `config/dressing.yaml`). The roadside row's note ("red and white race barriers around junction mouth") belongs to the
     blocks at 10,586-10,620 R, which stay.
   - **Edges 96.8 %, buildings 92.1 %, runs of 30 m or more 20**, all unchanged; heights within 97.4 % (0.30.0: 95.1 %).
5. **Handley's wall no longer stands on the lawn, but its near end is still a cut slab** (SEEN: `10_handleys` 0.31.0
   against 0.30.0, `r_19040`, against 398.26 and 399.41 s).
   - **Right:** the wall starts at 19,100 (`heights.csv`: no wall cells at 19,080-19,090); the white house's lawn runs to
     the pavement. Four people stand on the wall top at 19,121-19,129 R (`crowd_supports.csv`), as the film's "2-3 seated
     on raised wall top" (399.41 s).
   - **The end:** the 6 m taper takes a 3.2 m wall down to about 0.6 m (min share 0.2) over 6 m, a slope of about 23 degrees
     (COMPUTED). From the approach it reads as a narrow, near-vertical stone slab standing alone, with the grassed
     terrace behind it (`10_handleys`, centre right). The film's wall rises out of the bank at the house's garden corner.
   - **Missing:** the steel railing along the wall top (399.41 s: a black handrail and steps up to the people). The build
     draws the people with nothing in front of them.
   - 19,150 R is now 2.74 m against the frame's 3.0-3.6 m band (the taper's far ramp starting early, ESTIMATED).
6. **The seated spectators' chairs read as coloured boards across the lap, not only at Braddan** (SEEN: `r_600` left,
   `11_rhencullen` right, `10_handleys` right).
   - Review-v0.30.0 finding 1 found Braddan's white chairs drawn as tall white panels. The same camping-chair cell in its
     usual colours reads as a blue or red rectangle behind the sitter's head: St Ninian's 600 L (a seated person in front
     of a blue board above the railing), Rhencullen (`11_rhencullen`, a seated man in front of a blue panel at the verge),
     Handley's (a red armchair, which reads as a chair).
   - The agents fixing review-v0.30.0 should fix the cell, not the white recolour; 0.32.0's 3D spectators near the road
     may replace most of these cards (handoff), and further out the cards stay.
7. **The 1960s-70s houses read right in kind; the walls in front miss their hedges** (SEEN: `01_st_ninians` and `r_600`
   against 25.43 s; `r_1380` against 38.9 s).
   - **Right:** at 612-668 R the houses now have low-pitch roofs, wide picture windows and flat canopies over the doors,
     where 0.30.0 drew tall-roofed period boxes. They read as the film's postwar houses.
   - **Wrong in detail:** the film shows hipped roofs on these houses (25.43 s); the build draws gables to the road
     (ESTIMATED: the `modern` form has no hipped variant). The low white walls carry a clipped hedge along their tops in
     the film; the build draws grey walls with piers and nothing on them. 0.32.0's St Ninian's gabled bays are a
     different stretch (the 1930s semis).
   - 1,395 L: the film shows a large cream two-storey house with an arched porch behind a high clipped hedge and a stone
     wall (38.9 s). The `modern` form draws a black balcony band across the front (`r_1380`), which the film does not show.
8. **Brandish approach right: 45 rule spectators now stand where both films log nobody** (COMPUTED: `crowd_people.csv`,
   rule crowd 56,250-56,450 R, 0.30.0 0, 0.31.0 45).
   - Both films log nobody there at high confidence (Harrison 55,441-56,761 R; 2023 55,670-57,642 R), and the frames at
     1165.46 s (2023) and 962-964 s (2025, review-v0.29.0) show empty banks.
   - The cause is the new low sod bank (`course.yaml` Brandish approach right), which gives the 0.2 film-empty share
     room that the tall hedge bank did not. It is the rule working as set, in a place the films contradict.
   - Lap-wide, the weak-evidence share (Chris's card) put 938 more rule people out, most at km 24 (+217, Rhencullen) and
     km 23 (+109). Those rest on caveated race-day rows, as the card intended.

**What is right (beyond the above):**
- **Banner print** (SEEN: `r_37700`, `r_32470` against 657.5 and 763.6 s): white lettering under a winged roundel, repeated
  along the blue boards, as the film shows. It reads from the saddle. It comes from `private/brand_art/` (the DDS
  `c_ad_banner_print.dds` is in the backup's textures), so the 0.32.0 release guard must keep it out of any public zip.
- **Park Avenue 220 R** (`r_220`): a continuous clipped hedge about 2.4 m (0.30.0: no hedge at 220). The film's is about
  2 m (17.0 s); `heights.csv` 2.39 m, inside 0.6 m.
- **Snugborough 3,863-4,025 L** (`r_3830`): the 3 m hedge bank runs continuous to the kerb, as at 100.67-102.8 s.
- **Braddan 2,620 R** (`r_2600`): the rubble wall runs to the corner. See section 3 for a jagged top.
- **Quarterbridge approach** (`r_1700`): the walls are 1.2-1.5 m, not 0.30.0's 2.4-2.6 m.
- **Signs:** 161 drawn (one new: Brandish), back-to-back faults 0, signs in the road 0.

## 2. The review-v0.29.0 plan against 0.31.0

| Plan item (review-v0.29.0) | Verdict | Evidence |
| --- | --- | --- |
| 2. Bray Hill semis back, a 1960s-70s house | **Done**: 44 retyped, bays and hipped roofs at 691-717 R; 1960s form at 612-668 R and 1,395 L. Hipped roofs and wall-top hedges missing at St Ninian's; 1,395 L reads wrong | 1.1, 1.7 |
| 2. 710 R regression | **Cleared** (hedge planted every 2.5 m) | `regressions.csv` |
| 3. Sheets by height | **Done**: Spar sheet about 1.1 m, the shop shows; `sheet_by_row_m` 322 | 1.1 |
| 3. Boards by film | **Done**: 123 m of parapet boards dropped (Union Mills R, Peel Road, Sarah's, Douglas Road, Governor's); Sulby kept on frame evidence | 1.1, 1.4 |
| 4. Height test parse | **Done**: misses over 0.6 m: 9 (0.30.0's list: 75); within 97.4 % | 3 |
| 5. Real height misses | **Mostly**: 220 R, 1,720-1,840, 2,620 R, Snugborough fixed; still out: 4,170 R, 7,510 L, 10,680 R, 38,580 R, 51,430 L, 59,990 L | 3 |
| 6. Override ends: tapers, Handley's from 19,100 | **Done in data**; Handley's end still reads as a slab; Braddan's wall top jagged | 1.5, 3 |
| 7. Rough verges from the survey | **Done in extent** (+2.8 side-km); density and height short at Brandish | 1.2 |
| 8. Brandish sign | **Done**: 56,515 L on a yellow board; the plate under it not drawn | 1.1 |
| 8. 59,450 R re-read | **Done right**: a glazed brick block, as both frames show | 1.1, 2.1 |
| 8. Banner print | **Done** (Chris's card: reproduce, private art) | §1 |
| 8. Nook crowd off the hedge top | Not judged (no render at 59,470) | — |
| 9. Crowd evidence: weak-evidence share 0.5 | **Done**: 7,605 spectators (+922); film stretches hold 1.05 x | 1.8, 3 |
| Film floor (3+ head stretches) | **Works** at four stretches; **bug** at 28,020 L | 1.1, 1.3 |

### 2.1 The 59,450 R block, close up

SEEN: `r_59400` against 1225.8 s and 1014.4 s (2025).
- **Right:** a long brick block with a flat roof and a grey coping, set back behind the verge, trees beside it.
- **The glazing is too small.** The film shows four or five large panels, each about 3 m wide and from about 1 m above the
  ground to under the fascia (ESTIMATED from the frame). The build draws a row of narrow windows at mid height.
- **The cladding:** brick-red in the render; warm brown in 2023, red-brown in 2025 (the light differs). Fine.
- **In front:** the build draws a mossy rock-faced bank on the right; the film shows a clipped hedge behind a strip of long
  grass. On the left the film shows a gorse and bramble bank; the build's mossy rock face with shrubs reads harder.

## 3. Reliability

**Build:** clean.
- `build_info`: commit 91876d8, `git_dirty` false (the object-name failure of the first 0.31.0 run was fixed before this
  one; `af_banner_print` is the short name).
- Survey alignment: worst km median 72 m (km 49); 0 failed (unchanged).
- The verge-overlap warning ("a bend is tighter than the corridor width") is still there.
- **Not exported, by rule.** The first export of 0.30.0-0.31.0 content (in 0.32.0 or later) is its first load test.

**Film check:**
- Edges 96.8 %, buildings 92.1 %, runs of 30 m or more 20 (unchanged).
- Unclassified 1: `RaceDay_af_banner_print` (fixed in 582d0be). It caused the four banner regressions (1.4).
- **Heights:** within 97.4 % (95.1 %). The new test lists 9 misses over 0.6 m:
  - **Real** (from the notes and earlier frames): 4,170 R Union Mills low rubble wall 0.5 m, built 1.17 m (the Harrison row
    "trees and ivy bank" wins the cell); 7,510 L 1.7 m wall built 1.0 m (carried); 10,680 R clipped hedge 1.0 m built
    0.34 m; 38,580 R May Hill 1.8 m wall built 1.08 m (carried); 51,430 L heather bank 1.0 m built 0.17 m (carried);
    59,990 L ivy hedge 1.2 m built 2.01 m (carried).
  - **The test's own:** 3,850 L is the lane mouth at 3,854 L (an opening, not a short hedge); 2,010 R "low stone wall
    ~0.6 m with grass strip and hedge behind" measures the hedge behind (ESTIMATED); 4,400 R 2.5 against 1.89 m is a
    hedge on a stone base where the base may be the edge measured.
- All 31 places `ok`.

**Film coverage (build log):**

| Side | Film | Map | Old log | Film-open | Rule | Bare runs over 100 m |
| --- | --- | --- | --- | --- | --- | --- |
| Left | 82.0 % | 3.3 % | 0.2 % | 10.7 % | 3.8 % | 0 |
| Right | 82.8 % | 2.8 % | 0 % | 11.3 % | 3.1 % | 0 |

Unchanged from 0.30.0 within 0.1 point (the rule column is the remainder).

**Crowd:**

| Measure | 0.30.0 | 0.31.0 |
| --- | --- | --- |
| Spectators | 6,683 | **7,605** |
| Rule-made crowd (`crowd`, not film-seen) | 1,541 | 2,479 |
| Film-seen crowd | 4,420 | 4,411 |
| People a rider sees on the 397 film stretches, against 3,811 heads | 1.06 x | 1.05 x |
| Stretches under 0.9 x / nobody seen | 57 / 17 | **51 / 10** |
| Film cap worst stretch | 3.00 x | **30.00 x** (28,020 L, 1.3) |
| Sunk / head hidden | 1.11 % / 5.19 % | 1.14 % / 5.15 % |
| Unsupported | 23 | 18 |
| Supports: bank / staging / step (m) | 4,359 / 741 / 201 | 4,470 / 679 / 220 |

- Blind film stretches: 0. The busiest losses are within the heads: Black Dub 14,500 R 90 to 66 seen for 69.6 heads
  (1.29 x to 0.95 x), Hillberry 57,580 L 53 to 43 for 45.
- Still nobody seen on 10 stretches, all of 1.4 heads or fewer except 18,060 L ("about 10 in small groups seated on grass
  bank", counted as 1.4 heads; worth a recount).

**Houses: colour draws move when the type pass changes** (COMPUTED: `house_types.csv`, matched by station, side, set-back
and front). Seven film-typed houses that 0.31.0 did not mean to touch changed colour: 4,319 R "blue and grey painted
2-storey house with pink door" went from `pastel_blue` to `pebbledash_grey`; 591 R from `pastel_pink` to
`pebbledash_buff`; 1,399 R "half-timbered gable house, red tile roof" from `tile_red` to `tile_brown`; four more at
577-594 R. The walls and roofs come from a random stream that the retyped houses before them also draw on (ESTIMATED).
Where the film note names a colour, the colour should be read from the note, not drawn.

**Braddan's wall top is jagged** (SEEN: `r_2600`): the rubble wall at about 2,620-2,640 R has two triangular teeth in its
top, about 1 m deep. ESTIMATED: two short film-height runs tapering into each other, or the wall stepping at the trunk
mouths' new start (2,635 R). Not seen in 0.30.0's renders at this place.

**Tooling gaps (new):**
1. `_film_floor` keeps hidden tries (1.3). The film cap's worst ratio should fail the build over a threshold (say 5 x).
2. The film check had no class for a new race-day material; a new material name should fail the build's own check before
   the film check runs (the release guard in 0.32.0 is about privacy, not classes).
3. No check that a film-typed house keeps a colour its note names.

## 4. Performance (COMPUTED from the logs; the game unmeasured)

| Measure | 0.30.0 | 0.31.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,244,715 tris / 891 objects | **1,244,558 / 893** | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.007 M / 1.118 M / 1.190 M | 1.005 M / 1.117 M / 1.189 M | — |
| Lap triangles | 15,177,834 (14,575 meshes) | 15,189,765 (14,877 meshes) | — |
| Textures | 1,709.7 MB, 530 DDS | 1,710.7 MB, 531 DDS | 3 GB per view |
| Collision | 1,330,152 tris, 3,125 objects | 1,331,432 tris, 3,158 objects | — |
| MoorCover / MoorMid / MoorTall (alpha) | 655,176 / 289,472 / 37,232 | **677,088 / 295,984 / 39,384** | — |
| Crowds / Spectators | 128,084 / 75,038 | 134,400 / 74,080 | — |

- **Cost-neutral in the worst view; +11,931 triangles and +302 meshes over the lap.**
- **The alpha load rose by about 37,000 triangles** (rough verges +30,576, crowds +6,316) while opaque walls and trees fell.
  Alpha-tested cards cost fill rate on the three 1080p projectors, so this is the direction to watch. The rough verges sit
  in lowland views (Brandish, Cronk-y-Voddy, Rhencullen) that are not the worst view by triangles.
- **The mesh count grew 302** (more race-day runs, print runs, rough patches). rF2 draw calls follow objects, not meshes,
  and the worst view's objects rose by 2.
- **Frame rate has still not been measured since v12.** Ranked fps risk (ESTIMATED), unchanged: moor, tuft and verge alpha;
  hedges and crown cards; crowd cards. 0.32.0 adds IBL on every scenery group, 3D people, hedgerow plants and tree form v2
  on top: Chris's fps run on 0.32.0 is the first measure of all of it.

## 5. Cards for Chris

1. **Rule crowds where both films show nobody but a new bank makes room** (1.8). The 0.2 share now puts 45 people on the
   Brandish approach right bank, where the 2023 and 2025 rows both log nobody at high confidence. Options: **leave the
   0.2 share where both films are high-confidence "nobody" at 0 (recommended: the films are the primary source; about
   -600 people lap-wide, ESTIMATED)**; keep 0.2 everywhere as built.

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60 fps on the
Sim Centre's RTX 3080 rigs (three 60 Hz projectors at 5760 x 1080). Ranked by how far each holds the course back.

Not listed, because 0.32.0 or the 0.33.0 agents already do them: scenery lighting and haze, 3D people and tents, hedgerow
plants, house extras and coping, tree form, the landmark remodels (passes A-D), rough-verge tint, the Spar crowd,
Sulby boards, Handley's edge, St Ninian's gabled bays, the release guard, `moor_value`, and the review-v0.30.0 fixes
(chairs, start step, Bray Hill hut, pads, Braddan boards, moor near-road texture, sign checks, ivy faces).

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate unproven; content not loaded** | No fps since v12. 0.30.0-0.32.0 content has never loaded in the game; alpha load up about 37,000 tris in 0.31.0 and much more in 0.32.0 | 4 |
| 2 | **Lowland rough verges** | Brandish and the other survey stretches read as bare humps with sparse tufts, not continuous hay-high grass | 1.2 |
| 3 | **Edge faces** | Hedges and banks still read as moss on rock at many places (28,000, 59,400, 37,700 L, 220 R); the 0.32.0 hedgerow plants are the first step | renders |
| 4 | **Wall ends and tops** | Handley's end a near-vertical slab with no handrail; Braddan 2,620-2,640 R wall top toothed | 1.5, 3 |
| 5 | **Crowd placement bugs** | 30 hidden people at 28,020 L; rule people on a bank both films show empty (Brandish) | 1.3, 1.8 |
| 6 | **Douglas house detail** | 1960s houses gabled where the film shows hips; no clipped hedge on the low walls (St Ninian's); 1,395 L balcony band; 59,450 R glazing too small | 1.7, 2.1 |
| 7 | **Colour stability** | Film-typed houses change colour when an earlier house is retyped (4,319 R lost its blue) | 3 |
| 8 | **Height misses left** | 4,170 R, 7,510 L, 10,680 R, 38,580 R, 51,430 L, 59,990 L | 3 |
| 9 | **Check tooling** | Floor tries kept; new materials unclassified until the film check; no colour-from-note check | 3 |
| 10 | **Shader state, road feel, light, AI, package** | Carried: Ballaugh -2.72 g (27,497); mist and dusk untested; `.aiw`; ModMgr | review-v0.26.0 |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris + main session | **fps and first load** | When Chris is ready: export the newest good build (0.32.0 or later), run `docs/fps-run.md` at Full and High; captures at Bray Hill 700, Braddan 2,700, the start, Brandish 56,500, Windy and Ramsey | Clean load; fps by km in a findings section; alpha groups switched off one at a time where a km is under 60 | S | none |
| 2 | Main session | **Floor top-up keeps only seen tries** | In `_film_floor`, remove a placed person whose visibility test fails before the next try (or cap tries at `want` x 3). Make the build fail when the film cap's worst ratio is over 5 x | 28,020 L: at most 3 placed; worst ratio under 5 x | S | lowers |
| 3 | Main session | **Rough verge density** | On the survey rough-verge stretches off the Mountain, draw the long grass as a continuous sward of taller cards (about 1-1.5 m, ESTIMATED from 1165.46 s), dense enough to hide the bank face within 6 m of the road; drop the dark shrub cards there unless the row names gorse. Hold the alpha cost at or below 0.31.0's by thinning the Mountain-style clumps behind it | `r_56460` against 1165.46 s: no bank face showing within 6 m; MoorCover+MoorMid+MoorTall not above 0.31.0's | M | alpha: measure in item 1 |
| 4 | Main session | **Handley's end and rail** | Start the wall where the bank behind it reaches its top (a stepped or sloping coping following the ground, not a 6 m ramp on a 3.2 m wall); add the black steel handrail and steps along the top at 19,100-19,150 R (399.41 s) | `10_handleys` against 398.26 and 399.41 s: no free-standing slab; rail in front of the people | S | none |
| 5 | Main session | **Braddan wall top** | Find the teeth at about 2,620-2,640 R (taper overlap or the trunk-mouth start) and make neighbouring tapers merge, not cross | `r_2600`: a level coping | S | none |
| 6 | Main session | **Film-empty cells keep nobody** | Per card 1: where every covering row of both films is `none@` at high confidence, set the rule share to 0 | Brandish 56,250-56,450 R: 0 rule people; `crowd_film_cap.csv` unchanged | S | lowers |
| 7 | Main session | **Douglas house detail** | Give the `modern` form a hipped low-pitch roof variant and use it where the row or frame shows hips (612-668 R, 25.43 s); add the clipped hedge on the low walls where the row says so; drop the balcony band at 1,395 L (38.9 s: arched porch, no balcony); make the glazed block's panels about 3 m wide and floor-to-fascia (1225.8 s) with a hedge, not a rock bank, in front | `01_st_ninians`, `r_1380`, `r_59400` against the frames | S-M | none |
| 8 | Main session | **Colours from notes** | Where a film note names a wall or roof colour (blue, pink, red tile, white), take it from the note and seed each house's draw from its own station, so a retype elsewhere cannot move it; restore 4,319 R blue, 591 R pink, 1,399 R red tile | `house_types.csv` diff of an unrelated change: 0 colour changes | S | none |
| 9 | Main session | **Height misses** | 4,170 R: let the 2023 high row (0.5 m wall) win over the Harrison low row; 10,680 R 1.0 m hedge; 7,510 L, 38,580 R, 51,430 L, 59,990 L from their notes and frames; teach the test that a lane mouth is an opening (3,850 L) | Misses over 0.6 m: 3 or fewer | S | none |
| 10 | Main session | **Material class check in the build** | Fail the pipeline when a RaceDay, Walls or Furniture material has no film-check class | A new material stops the build, not the film check | S | none |

**Order:**
- Item 1 decides every cost, and is the first load of three builds' content.
- Items 2 and 6 are small and lower the cost; 2 is a bug.
- Item 3 is the largest look gap left from this build, and it is alpha: measure first.
- Items 4, 5 and 7-10 are small and local.
