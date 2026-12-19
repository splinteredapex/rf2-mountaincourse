# Review of full-lap 0.35.0 (15 Dec 2026)

Written 15 Dec 2026 by a review session (Opus). It was read-only: this file is its only repo output. Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.34.0.md`.

**0.35.0 was built but not exported** (CLAUDE.md, "Export and install only on Chris's word"; tonight's export is 0.34.1
whatever this review says). It is judged from `out/backup/build_lap_v0.35.0` (`build/lap` now holds 0.34.1 again),
the pipeline log, the film check and a few targeted offline renders.

**Read:** `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.35.0.md`, `out/logs/build_v0.35.0.log`,
`review-v0.34.0.md`, `docs/film-2022-car.md` (sections 1-6), `docs/film-2022-car-findings-1.md` (item 6),
`out/film_check/v0.35.0/` against `v0.34.1/` (`accuracy.csv`, `regressions.csv`, `accuracy_buildings_missing.csv`,
`height_misses.csv`), the build's `build_info.yaml`, `buildings.csv`, `dressing_items.csv`, `crowd_film_cap.csv`,
`objects.csv`, `textures/`, `materials/`; `data/roadside_survey.csv`, `data/raceday_survey.csv`,
`data/road_paint_survey.csv` at b36f394 (0.34.1) and bd13a71 (0.35.0); `config/signs.yaml` (mile plates);
`pipeline/scenery.py` `_behind_barriers` (about line 7929) and the `car2022_wall_under_growth` block (about line 6824).

**Words:** **SEEN**: in a file, log, mesh, texture, render or film frame. **COMPUTED**: worked out here with throw-away
scripts or a repo tool run read-only. **ESTIMATED**: my judgement.

**Renders** (`tools/render_offline.py`, defaults, the build's own textures; `out/review_v0.35.0/r/`, not committed),
both 0.34.1 and 0.35.0: 2,160, 7,560, 8,400, 13,720, 14,060 (section 7). Renderer caveats as in
review-v0.33.0 (no IBL probe, saturation x1.5).

**Sources credited (frames cut with `tools/film_survey.py frame <film> <station> --grab out/review_v0.35.0/<film>`,
true stations through each film's checked alignment; never committed):**
- **2023 onboard** (`video_2023`, Richard Quayle, chase camera): 600, 2,140, 7,570, 7,590, 8,390-8,440, 9,080,
  9,990, 10,020, 13,700, 13,880-14,200, 18,870, 21,290, 21,600-21,690, 27,560, 32,230, 36,880-36,900, 49,550,
  54,280-54,590, 55,440, 58,250-58,270 (film times quoted in the text are the tool's).
- **2025 onboard** (`video_harrison`, Dean Harrison): the same stations where it covers them.
- **2022 road-car slow lap** (`video_car2022`, YouTube gFDvRHlwDPA, April 2022): the same stations.
- The project's surveys (`data/roadside_survey.csv`, `data/raceday_survey.csv`, `data/road_paint_survey.csv`).

## 1. Summary, most important first

1. **Reliability: clean; no load or budget risk added** (SEEN, COMPUTED; section 3). Commit bd13a71, `git_dirty`
   false; 699 DDS, all power-of-two with mips, 2,221 MiB; 386 DDS names in `textures/materials.json` and 92 PBR
   JSONs, 0 missing; largest mesh 18,976 triangles (unchanged); worst view Full 1,289,761 / 912 objects (budget
   1.5 M / 1,200); the hedgerow plant UV fix of 0.34.1 holds (224,816 `veg_hedge` UVs in `scenery_s05.obj`, 0 outside
   0-1). **Fit to export** as far as loading and budgets go, but see finding 2: 0.35.1 with the barrier fix is the
   better candidate for the next export.

2. **Race barriers lost at three race-day places, 12 of the 28 regressions, and the cause is wider than CHANGES says**
   (SEEN in the films, renders and code; mechanism partly ESTIMATED; section 2).
   - Laurel Bank exit 14,090-14,110 L: 2023 (294.4 s) shows the long "sure." board barrier and tyre barriers on the left,
     the 2022 car (858-860 s) a line of red-white water-filled blocks there. The 0.35.0 render at 14,060 shows grass,
     one white block and one black wrapped bale, no barrier line; 0.34.1 had little more (one block at 14,090). The
     backing edge here is `barrier_backing_from_film` (the 2022 "grass bank behind the blocks" row 14,068-14,148 L,
     setback 0), drawn at 0.2 m, where the barrier stands.
   - The Bungalow 49,560-49,570 R and the car-park blocks before Kate's 54,270-54,350 R: **not** `barrier_backing_from_film`
     (no med/high 2022 edge row overlaps those barrier rows). It is the older neighbour fallback in `_behind_barriers`,
     which now finds the 2022 film's fence rows within 80 m (49,420-49,580 R `fence_post_wire`, **low**, in fog;
     54,370-54,454 R `fence_timber`, med) and copies their 1 m setback, in front of barriers the 2023 rows put 3-5 m
     off. The film check then finds a fence at 1.0 m and no barrier (0.34.1: barrier@3.2, blocks@3.4). 2023 at 54,280
     (1119.1 s) shows the open moor verge with a wire fence well back (its row 54,122-54,265 says "wire fence 5+ m
     back"); the 2022 frames are in thick fog.
   - Fix (one rule, both paths): an edge put behind a race barrier is never nearer the road than that barrier's own
     setback plus 0.5 m; the neighbour search skips 2022 rows below med and rows marked fog.

3. **The film check's totals are not like for like; on the same truth the build is flat** (COMPUTED). On the 11,975
   station-sides scored by the same film in both builds, agreement is 97.35 % (0.34.1) and 97.27 % (0.35.0): **16
   fixed, 26 regressed**. The other two regressions (14,210 R, 32,240 L) are scored by the 2022 film now. The 97 new
   station-sides and 76 whose truth moved to the 2022 film agree at 148 of 171. The building figure (92.1 % to 88.5 %)
   is the ~300 buildings the 2022 film saw that June films could not, not a loss (section 2.3).

4. **Of the 28 regressions, 12 are real barrier losses (finding 2), 4 are walls in front of hedges or banks, 3 are the
   Laurel Bank film disagreement, and 9 are the check's truth being wrong** (SEEN; section 2):
   - **9 not build faults.** 9,990-10,030 L: the white wall is in the 2023 frame (206.6 s) and the 2022 frame
     (631.8 s); the scoring row is Harrison's "grass bank" (med, 9,977-10,033 L), which outranks the 2023 row (white
     wall, low, "may be temporary hoarding"), so the truth is wrong, as CHANGES says. The build is right: the 2022 row
     (white wall 9,953-10,030 L, med) drew it. 21,660-21,670 L (Cronk Urleigh): the white wall begins about 21,660-21,680 in both films (2022
     1256.9 s, 2023 452.7 s); a 10-20 m start disagreement, the build's wall is right to ESTIMATED +-10 m. 32,240 L:
     the 2022 film's red-white blocks are 2022 pre-TT kit, which the film's own rule 2 says never to use as race-day
     truth; the check scores them anyway. 14,210 R: a 2022 fence row against the 2023 stone wall (next item).
   - **3 from Laurel Bank timing** (13,960 L, 14,110 R, 14,130 R): **the 2023 alignment is still about 50 m late on the
     Laurel Bank approach after the 14,092 re-anchor.** The cream cottage is at 13,889-13,915 L in the 2022 film
     (848.8 s: its bins and yard abeam) and 13,865-13,891 L in the 2025 film, but 13,941-13,962 L in the 2023 rows (the
     2023 frame at "13,940", 288.5 s, still shows it 20-40 m ahead). The build's cottage is film-added from the 2023
     row alone (`buildings.csv` 13,951 L; no map footprint), so it now stands about 50 m late, and the 2022 and 2025
     sightings count it missing. Steady-speed timing between 2023 anchors across a hard braking zone puts the
     mid-points late; an anchor at the cottage fixes it.
   - **4 walls with the hedge or bank pushed back** (7,580 R, 8,430 R, 36,890 R, 58,260 L): built wall@0.6-0.7 with
     the hedge or bank now at 6 m (was 1-1.6 m). The renders at 8,400 R show no visible change (hedge face as before);
     ESTIMATED: mostly how the check reads a stone-faced bank (`car2022_wall_under_growth` face "s") rather than a
     look loss. 7,580 R is a building front from the 2022 film behind a 2023 lane-mouth barrier, at the end of the
     filmed hedge; marginal.

5. **The 2022 paint changes I checked hold in both films** (SEEN; section 4). Kate's 54,564-54,622 double solid (2023
   1126.7 s and 2022 2964.6 s both clearly double solid); Creg 55,421-55,470 centre dashes through the bend (2022
   3005.9 s; faint in 2023 1145.5 s and Harrison 944.8 s); Greeba 9,021-9,138 and 15-30 km lane dashes (2022 579.7 s and
   1237.9 s plainly short dash, long gap). Two I could not settle: Bray Hill 430-955 L "no edge dashes" (both films
   show double yellow, but on opposite sides of the road in the frames at 600 m: worth a second look), and the
   Handley's arrow merge (2023 394.8 s shows an arrow about 15-25 m beyond 18,870, consistent with 18,905 not 18,925;
   within the 2022 timing error, ESTIMATED). **One drawn wrong:** the Crosby BUS STOP bay (section 7.4): lettering laid
   across the lane instead of along it, lane-side line solid instead of broken.

6. **`car2022_wall_under_growth` does not make hedges read as stone walls where I looked** (SEEN in renders 2,160 R,
   8,400 R, 13,720 R against the films). At Laurel Bank (13,720 R, a named place of the rule) the clipped hedge renders
   as before, no stone at its foot, as in the 2023 frame (281.7 s). The stone face shows only where the edge is a
   bank; I did not find one rendered in this review. Risk ESTIMATED low; check one sod bank in game (section 5).

7. **Fill rate: leaf-card trim works, and the lap's worst cut-out place is Laurel Bank, not the Quarterbridge**
   (COMPUTED, `tools/alpha_cost.py`, same tool both builds). 2,000 m 16.97 to 14.36 screens (target <= 14.97 met);
   2,700 10.70 to 8.90; 14,500 11.99 to 10.04; 59,400 9.44 to 8.45; **13,800 22.86 to 18.81**. A scan of 23 more
   stations on 0.35.0 finds 15.35 at 15,300, 15.30 at 13,000, 14.55 at 13,600, 14.47 at 11,500: **the Glen Helen to
   Laurel Bank woods (11.5-15.5 km) hold five of the lap's six worst views**. The fps run should start there.

8. **Review-v0.34.0's fixes: 8 of 10 regressions fixed, two Nook bins still out** (COMPUTED; section 6). Fixed:
   Braddan 2,770-2,780 R (wall with the hedge behind), Kirk Michael 23,140 L, Sulby 32,240 R, the 37,690-37,700 R
   tarpaulin, Nook 59,260 R, 59,470 R, 59,780 L. Not fixed: 59,480 R (wall@1.0 where the 2023 row has "tall ivy and
   shrub covered bank") and 59,560-59,570 L (fence where the 2023 row has a grass and fern verge with the fence behind).
   The start crowd is down but not to the figure CHANGES gives: `crowd_film_cap.csv` 30-69 L has **59** people (cap 40
   heads) for a note of "about 30", not 41.

## 2. The 28 regressions, each against the films

"Same truth" means the same film scores the station-side in both builds (`accuracy.csv` `film` column).

### 2.1 Real build losses: race barriers (12)

| Station | Films (SEEN) | Built 0.34.1 → 0.35.0 | Cause | Fix |
| --- | --- | --- | --- | --- |
| 14,090-14,110 L | 2023 294.4 s: "sure." board barrier on the left; 2022 858-860 s: red-white blocks along the left from about 14,040 | blocks@0.6 / hedge, bank → bank@0.2 | `barrier_backing_from_film`: the 2022 row 14,068-14,148 L (sod bank, setback 0, high) drawn at the barrier's line; render `r_14060` shows no barrier line (neither build has the full line) | backing never nearer than the barrier's setback + 0.5 m; and draw the 2023 row's barrier line 14,081-14,144 L (tyre barriers, blocks) as a run, not single items |
| 49,560-49,570 R | 2023 1026.6 s: blue tyre barriers on a wide apron at the Bungalow; 2022 2738.5 s: fog | barrier@3.2 → fence@1.0 | neighbour fallback copies the 2022 `fence_post_wire` row 49,420-49,580 R (low, fog) at 1 m | the same setback floor; skip 2022 low / fog rows as neighbours |
| 54,270-54,350 R | 2023 1119.1-1120.6 s: red-white painted blocks at the spectator car park, open verge; 2022: fog | blocks@3.4 → fence@1.0 | neighbour fallback copies the 2022 `fence_timber` row 54,370-54,454 R (med) at 1 m | as above |

CHANGES names `barrier_backing_from_film` for all of these and for 7,580 R; it is right only for 14,090-14,110 L and
7,580 R.

### 2.2 Edges (4) and Laurel Bank timing (3)

| Station | Films (SEEN) | Built 0.34.1 → 0.35.0 | Verdict |
| --- | --- | --- | --- |
| 7,580 R | 2023 165.0 s and 2022 498.5 s: the white house gable, then a tall clipped hedge on a low white base | wall@2.2, hedge@2.7 → barrier@0, wall@6.6, building@7.6 | The 2022 building-front row (7,570-7,600) backs a 2023 lane-mouth barrier (7,582-7,601); 10 m at the hedge end. Marginal |
| 8,430 R | 2023 177.0 s: tall hedge and trees on a bank; 2022 544.5 s: grass verge and tree belt | wall@0.6, hedge@1.0, bank@1.0 → wall@0.6, bank@6.0 | Render 8,400 unchanged to the eye. ESTIMATED check reading |
| 36,890 R | 2023 747.6 s and 2022 2080.0 s: low mossy stone wall with hedge and trees behind | wall@0.7, bank/hedge@1.6 → wall@0.7, hedge/bank@6.1 | Wall right; the hedge should stay close behind it. Check in a render before fixing |
| 58,260 L | 2022 3148.7-3149.8 s: low slate wall at the corner house; 2023 1194.5 s: grass bank with gorse | wall@0.7, bank@1.0 → wall@0.7, bank@6.0 | as 36,890 R |
| 13,960 L | see finding 1.4: cottage at 13,889-13,915 (2022), 13,865-13,891 (2025), 13,941-13,962 (2023) | bank, hedge → none | 2023 timing; move the cottage and add an anchor |
| 14,110-14,130 R | 2023 294.4 s: clipped hedge with green railing; 2022 859.7 s: stone wall on the right beyond the bridge | wall@3.9 / wall, hedge → wall | 2023 rows moved by the re-anchor, build unchanged; the films disagree here by tens of metres |

### 2.3 Truth wrong (9) and the extra film

The 9 are in finding 1.4. Two check rules to change: the check must not score a 2022 row as truth for race kit
(`barrier`, `open` cells where race barriers stand: 32,240 L; Parliament Square 38,170-38,230, where the 2022 open
footway counts the race barriers "extra"), and a row a frame contradicts (Harrison's 9,990-10,030 L) should be
dropped or marked in the survey.

## 3. Reliability and the export verdict

**Verdict: 0.35.0 is fit to export as far as loading and budgets go** (SEEN, COMPUTED), **but the next export should
be 0.35.1 with the barrier fix**: the lost barriers are at three places a rider knows (Laurel Bank exit, the Bungalow,
the Kate's car park).
- Build: bd13a71, clean; version 0.35.0; survey alignment worst km median 72 m (2023), 61 m (2022), 66 m (2025), 0
  failed; one warning, the carried verge overlap; unclassified materials 0.
- Maps: 699 DDS, 2,221 MiB (0.34.1: 695, 2,211); all power-of-two with mips; 0 missing references.
- Meshes: largest 18,976 triangles (`Walls_185_wall_moor`); 20,841 objects in `objects.csv`.
- Collision 1,413,414 triangles in 3,153 objects (about 85 MB cache).
- Private: 15 materials from `private/`: not for a public release (`tools/release_check.py`).
- Load-time change: ESTIMATED nil (four more maps, +0.4 % triangles at the worst view).

## 4. The 2022 road-car content

- **Merge** (`docs/film-2022-car.md` §5): 3,092 roadside and 1,301 paint rows, ranked below the race films; the build's
  film coverage 82.6 % L / 83.1 % R film, 0 bare runs over 100 m (log). The ranking works as intended: the 2022 rows
  fill gaps rather than overriding June readings (section 2.1-2.2 are the exceptions, through the barrier paths).
- **Paint**: section 1.5. The rules in §6 are sound (newer film wins except where the slow car resolves what race
  speed blurs); rejected rows are well argued. Laurel Bank's right painted kerb 13,571-14,146 R (2023 row, med) is in
  the data and shows in render `r_13720` as alternating light and mid-grey blocks: the known "kerb black" item.
- **Mile plates** (`config/signs.yaml` `mile_boards_film`): 13 plates, the 3rd confirmed by the 2023 film, the others
  not contradicted; the 7th (low, one of three boards) and the 14th (low) are the weakest. Acceptable as marked.
- **Laurel Bank re-anchor**: the chevrons and the 50 roundel now stand where the 2022 frame (856.4 s) has them
  (render `r_14060`, 0.34.1 had them about 35 m later). Good. But the approach is still about 50 m late (finding 1.4).
- **Walls under growth**: finding 1.6.

## 5. First run in the game: what to look at first (in order)

(For 0.35.0 or 0.35.1 when exported; tonight's 0.34.1 list is in review-v0.34.0 section 4, with the change below.)
1. **Frame rate in the Glen Helen to Laurel Bank woods first** (11.5-15.5 km: 13,800 m 18.8 screens of cut-out
   overdraw, 15,300 15.4, 13,000 15.3), then 2,000 m (14.4), Braddan 2,700 (8.9). **This applies to tonight's 0.34.1
   too**: there 13,800 m is 22.9 screens, a third above the 2,000 m figure review-v0.34.0 put first.
2. **Laurel Bank exit 14,040-14,160 L**: is there a barrier line? (0.35.0: no; finding 2.)
3. **The Bungalow 49,550 R and the car park before Kate's 54,270-54,350 R**: fence at 1 m where blue tyre barriers and
   red-white blocks should stand.
4. **A sod bank with the 2022 stone face** (`car2022_wall_under_growth`): does it read as a wall where the June films
   show grass or hedge?
5. **Laurel Bank cottage** (about 13,950 L): it should be abeam about 50 m earlier.
6. Carried from review-v0.34.0: hedgerow plants (now one plant a card), bank colours, kerb black, 3D people, VRAM.

## 6. The review-v0.34.0 findings against 0.35.0

| review-v0.34.0 item | 0.35.0 | Evidence |
| --- | --- | --- |
| 2. Hedgerow plant UVs | Fixed in 0.34.1, kept | 0 of 224,816 UVs outside 0-1 (`scenery_s05.obj`) |
| 3. Nook hand fixes | 59,260 R, 59,470 R, 59,780 L fixed; **59,480 R and 59,560-59,570 L not** | `accuracy.csv` |
| 4. Braddan, KM 23,140 L, Sulby 32,240 R, 37,690 R | All fixed | `accuracy.csv`; tarpaulin `race_barrier_air` back |
| 5. Fill rate at 2,000 m | 16.97 → 14.36 (target met) | `alpha_cost` |
| 6. Crowd counts from notes | Start 101 → 59 (not 41 as CHANGES says) for "about 30" | `crowd_film_cap.csv` 30-69 L |
| 7. Bank face; cut-bank tussocks | Faces pass: lowland bank greener (`r_13720` L); Mountain cut banks not checked | render |
| 8. Far shells | Still seen: flat green hedge shells on the hillside ahead at 14,060 | `r_14060` |
| 9. Handley's; ivy walls | Stepped path and ivy walls added; not rendered here | CHANGES, log `wall_steps` |
| 10. Both bin rules | Not reported | CHANGES |
| Height misses | 10 rows (0.34.1: 11). Gone: 3,990 L, 7,500-7,510 L, 36,660 R, 59,470-59,480 R. New: 3,630 L, **19,110 R (Handley's slate retaining wall built 1.63 m against 3.2 m in the 2023 frame: the stepped-path change)**, 38,550-38,580 R (May Hill rubble wall 1.1 m against 1.8 m), 58,440 R (a 2022 row) | `height_misses.csv` both builds |

## 7. Other observations from the renders

1. **Laurel Bank approach 13,720** (`r_13720`): the left bank is now an even green (faces pass), less lime than 0.34.1;
   but the films show a steep moss- and ivy-covered rock bank under trees (2022 837.4 s; the 2022 row 13,935-14,039 L
   says so), not a smooth grass bank. ESTIMATED: a rock-bank face class is the gap.
2. **Braddan approach 2,160** (`r_2160`): stone walls both sides, as both films (2023 63.8 s, 2022 170.0 s); the right
   wall reads low against the film's 1.2-1.5 m slate wall.
3. **8,400** (`r_8400`): foxgloves gone from the right hedge foot in 0.35.0 (0.34.1 had them; the 2023 row at
   8,377-8,455 R lists none). Fine.
4. **Crosby bus stop 7,555-7,590 L (new paint P6)** (`r_7560` against 2023 164.7 s and 2022 497.3 s): the bay is
   there, but drawn wrong in two ways. In both films the lettering runs **along** the road (the letters lie sideways,
   "BUS" then "STOP" read from the kerb) and the bay's lane-side line is a **broken** yellow line about 2.5-3 m out;
   the build lays "BUS / STOP" across the lane, stacked to read from the saddle, and the lane-side line solid, nearer
   the centre line. SEEN. Small, but it is on the rider's line in a village; fix in `pipeline/markings.py` (bay
   lettering orientation and line style) rather than in the data.
5. **Crosby centre line** (`r_7560`, both builds): a jagged white line in the centre at about 7,580-7,600 (the arrows
   or a double-line start drawn on a kink). Carried; compare with 2023 165.0 s before the next paint pass. ESTIMATED.

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60 fps on the
Sim Centre's RTX 3080 rigs (three 60 Hz projectors at 5,760 x 1,080). Ranked by how far each holds the course back.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No in-game fps since v12; IBL, 3D people, plants; cut-out overdraw 18.8 screens at Laurel Bank, 14-15 across Glen Helen woods and the Quarterbridge | 1.7 |
| 2 | **Race-day barriers in the wrong place or missing** | Backing edges drawn in front of barriers (Laurel Bank exit, Bungalow, Kate's car park); Laurel Bank's barrier line never built as a run | 1.2 |
| 3 | **Film timing between anchors in braking zones** | 2023 about 50 m late on the Laurel Bank approach; film-added buildings follow it (cottage) | 1.4 |
| 4 | **Faces of banks** | Mossy rock banks drawn as smooth grass (Laurel Bank, Glen Helen); Mountain cut banks sand (carried) | 7.1 |
| 5 | **The film check measures itself** | Scores 2022 pre-TT kit and a contradicted Harrison row as truth; totals not like for like | 1.3, 2.3 |
| 6 | **Far shells close to the road** | Flat green shells on hillsides | 6 |
| 7 | **Nook leftovers; crowd counts** | 59,480 R, 59,560-59,570 L; start crowd 59 for about 30 | 1.8 |
| 8 | **Light: IBL untested** | Bank colour, black bales and kerbs, legacy against IBL | carried |
| 9 | **Small objects and faces** | Eight-sided bales, hedge face as a flat leaf wall, kerb black | carried |
| 10 | **Shader state, road feel, AI, package** | Ballaugh -2.72 g (27,497); mist and dusk untested; `.aiw`; ModMgr | carried |

### Plan

**Key:** Size S is under half a day, M one to two days. Risk is to frame rate or load time.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris + main session | **First load and fps (0.34.1 tonight)** | `docs/fps-run.md` at Full and High, **11.5-15.5 km first** (13,800 m), then 2,000 m; dial back TreesNear density, `tree_form_v2_fix`, `life3d`, `near_tufts` where under 60 | fps by km in a findings section; VRAM | S | none |
| 2 | Main session | **Barrier setback floor (0.35.1)** | In `_behind_barriers`, both the 2022 backing and the neighbour fallback: setback = max(own, barrier setback + 0.5 m); neighbours skip 2022 rows below med or with "fog" | 14,090-14,110 L, 49,560-49,570 R, 54,270-54,350 R agree; no other bin changes | S | none |
| 3 | Main session | **Laurel Bank barrier run** | Draw the 2023 row 14,081-14,144 L (tyre barriers and blocks) as a continuous run, as the sure boards from 14,163 | Render 14,060 shows the barrier line on the left exit | S | none |
| 4 | Main session | **2023 anchor at the Laurel Bank cottage** | Anchor the 2023 film where the cottage is abeam (about 288 s) at the 2022/2025 station (about 13,900); re-place 2023 rows 269-294 s; move the film-added cottage | Cottage present in all three films' building check; 13,960 L agrees | S | none |
| 5 | Main session | **Film check honesty** | Skip 2022 truth for race-kit classes and where race barriers stand; drop or flag survey rows a frame contradicts (9,990-10,030 L Harrison); report like-for-like agreement beside the totals | CHANGES shows both; the 9 truth errors gone | S | none |
| 6 | Main session | **Nook leftovers and start crowd** | 59,480 R bank not wall; 59,560-59,570 L fence back to the verge's rear; start crowd capped to the note's 30 (x1.3 at most) | Bins agree; 30-69 L at about 40 people | S | lowers |
| 7 | Main session | **Fill rate in the Glen Helen woods** | If item 1 shows a dip there: trim far crown cards or Trees density at 11.5-15.5 km first (Trees 13.6 of 18.8 screens at 13,800) | <= 15 screens at 13,800 | S | lowers |
| 8 | Main session | **Rock-bank face** | A mossy rock face for sod banks whose film note says rock, moss or ivy (13,935-14,280 L and similar) | Render 13,720 L against 2022 837.4 s | M | none |
| 8b | Main session | **Crosby bus bay; Handley's height** | Bay lettering along the road and a broken lane-side line (`markings.py`); Handley's 19,110 R retaining wall back to about 3 m beside the stepped path | `r_7560` against 2023 164.7 s; height miss 19,110 R gone | S | none |
| 9 | Main session | **Walls under growth, one sod bank in a render** | Render a bank cell the rule changed (from `car2022_wall_under_growth` cells) against the June frame; keep or limit to hedge banks | No stone wall look where June shows grass | S | none |

**Order:** item 1 decides every cost and runs on tonight's 0.34.1. Items 2-6 are small, film-led, and make 0.35.1 the
next export. Items 7-9 follow the game's fps and lighting verdicts.
