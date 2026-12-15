# Film reference: road-car slow lap, April 2022 (video_car2022)

Credit: "TT Mountain Course Guide / Slow Lap", YouTube gFDvRHlwDPA. Reference for observation only: nothing
from the film is copied; signs and boards are described, not reproduced. The film, its frames and sheets stay in
`work/video_car2022/` (never committed).

**Marking.** "seen" = visible in a frame at the film time given. "estimated" = worked out from what is seen
(a distance, a station, a time). Sides are as the driver sees them (L/R, race direction).

## 1. The film

- One file, `work/video_car2022/car2022_raw.mp4`: 1920 x 1080, 30 fps, 3,312.4 s. A road car, camera inside
  behind the windscreen (bonnet and wiper in the bottom of the frame), about 6 am on 16 April 2022.
- The same lap was used before as a 5-part copy ("Fifth film" in `docs/video-reference.md`); its
  `data/corner_names_film.csv` video_t_s is on this single file's time. The 13 old anchors in
  `pipeline/hickman_place.py car` (stations +-150-300 m) are superseded by the anchors below for frame work.
- On-screen captions (82 chapters in `car2022_raw.info.json`, plus corner and milestone captions burnt into the
  picture) lead or lag the car by seconds: never use a caption as a station.
- Speed: slow and uneven, about 8-25 m/s (30-90 km/h); stops at red lights at the bottom of Bray Hill (84-89 s),
  Glen Vine (418-423 s) and Ballacraine (about 753-757 s); crawls through the Quarterbridge and Parliament Square.
- Weather: grey and dry in the lowlands; mist from about 2,459 s (43.4 km, the Mountain Mile; corrected 15 Dec from
  2,530 s); thick hill fog 46.2-54.8 km (about 2,600-2,975 s: Black Hut, Bungalow, Windy Corner, Keppel Gate). In the fog the far
  roadside is not visible: survey only what is within about 30 m and mark it.
- Trees bare or just leafing (April): hedges and banks are easier to read than in the race films, tree crowns
  and cover look thinner than in June.
- **Coverage: 0 to 59,535 m (film 0-3,228.5 s).** The car leaves the course at the Nook: the course turns off right
  through a black-and-white kerbed mouth (car frame about 3,228.5 s, metal gate beside it) while the car carries
  straight on along the open road to the Glencrutchery Road roundabout. Everything after 3,228.5 s is off the race
  line and is not used: `FILM_END` in `tools/film_survey.py` drops those rows at ingest (15 Dec; it was 59,870 m,
  which put the open road's paint over the Nook-Governor's lane).

## 2. Rules for this film

1. **Open roads: traffic is ignored.** Cars, vans, cyclists, parked cars and people are not scenery.
2. **April 2022, pre-TT, partly dressed.** Some race kit is already out (red-white water-filled blocks, blue
   sheeting on fences and walls, white padded parapets on the Mountain, scaffold grandstand seats on the start
   straight, portable toilets and marshal cabins at Guthrie's and Keppel). Note it as "2022 pre-TT dressing" in the
   notes; **never write it as race-day rows** (`data/raceday*`): the race films decide race-day kit.
3. **Paint and roadside may differ from 2023 and 2025.** Newer films win on a conflict, unless this film is
   clearly better resolved there (slow speed, close and sharp) and the change is plausible (for example a hedge
   seen whole here and only as a blur at race speed). Say which film won in the row's notes.
4. Seen in 2022 but not later (or the other way round), noted so the survey does not chase them:
   - No footbridge at St Ninian's (404 m): race-only. **Corrected 15 Dec:** the Schoolhouse footbridge in Ramsey
     (map 37,576, car 2,127.0 s, now an anchor) and the May Hill footbridge were already up in April 2022.
   - Signpost Corner is a painted mini-roundabout on open roads (3,189.8 s).
   - Green cycle lane on Lezayre Road into Ramsey from about 2,103 s.
   - Orange milestone number plates on posts ("5" at 525 s, "17" at about 1,582 s): check the 2023/2025 films
     before modelling them.
5. The car sits left of centre in the left lane, not on the race line: the view is offset from the AI line by
   up to the lane width. Judge sides and distances from the kerb, not from the frame centre.

## 3. Anchors and alignment

`data/film_anchors.csv` (film `video_car2022`): **129 anchors in use, 0 to 59,535 m** (15 Dec 2026 merge; 116 before).
Each one was checked by eye at the place: car frames at 0.5-1 s steps round the moment the feature is abeam, set
beside the 2023 film's frame at the same true station and the map (`build/lap/junctions.csv`, `landmarks.csv`). Abeam
time judged to +-0.3-0.5 s, about +-5-10 m at the car's speed. The evidence column says what was seen.

15 Dec merge (all SEEN, checked against the map and the 2023 frame at the station):
- **Retired (6)**, `source=retired`, the reason first in the evidence: 1,997.3 s (34,907: placed about 200 m wrong
  by the old Lezayre gap), 2,099.3 s (36,990: the mouth is Faaie Wyllin, not Gardener's Lane), 2,863.5 s (52,228: the
  Windy Corner hatch end, not its start), and the three Governor's Bridge anchors 3,227.8 / 3,241.6 / 3,242.6 s (off
  the course after the Nook).
- **Added (19):** 375.4 s = 5,816 (R give-way mouth), 647.2 = 10,261, 731.8 = 11,860, 822.9 = 13,432, 858.7 = 14,092
  (stream bridge, green rail R), 1,055.5 = 17,757, 1,068.8 = 18,013, 1,091.5 = 18,451, 1,471.9 = 25,370, 1,491.1 =
  25,715 (16th Milestone side road, high), 1,789.3 = 31,301 and 1,808.5 = 31,646 (Sulby: the map check failed km 31
  without them), 1,984.4 = 34,914 (Garey Road), 2,020.9 = 35,669 (Lezayre Church Road, high), 2,083.0 = 36,962,
  2,087.5 = 36,990 (Gardener's Lane), 2,127.0 = 37,576 (Schoolhouse footbridge, high), 2,857.0 = 52,205 (Windy hatch
  start), 3,228.5 = 59,535 (the Nook, last on-course anchor, med).
- **2023 re-anchored at the stream bridge** (video_2023 294.0 s = 14,092): the green rail settles the 13-14 km
  disagreement: the car film was right to within 2 m and the 2023 film ran about 34 m late there. 2023 rows in
  269.2-297.1 s moved up to 34 m back; the chevron and speed terminal of the sign audit moved with them (14,072 /
  14,074 L). Not moved (within its stated +-30 m): the LAUREL BANK corner board, 13,716 L.
- **2023 anchored at the Laurel Bank cottage** (0.35.1, review-v0.35.0 plan 2; video_2023 288.75 s = 14,902 -
  1,000 = **13,902**): the white cottage is abeam at 288.7-288.9 s in 2023 and at 848.4 s = 13,902 in the car film
  (2025 film 13,865-13,891); the 2023 rows still had it at about 13,950, 50 m late. 69 roadside and 28 race-day 2023
  rows in 269.2-294.0 s moved by the new timing (285 s 13,823 -> 13,784; 292 s 14,040 -> 14,021). Paint and the sign
  audit were not moved (checked against the car film). SEEN: the cottage in both films; ESTIMATED: steady speed between.
- Checked and not anchored: Elm Bank (both films agree at about 5,380-5,392; the map's service road at 5,462 is not
  it), Snugborough (unclear), the rugby pitch (posts never abeam).

**Timing between anchors is a straight line (steady speed)**, `STEADY` in `tools/film_survey.py`; `baseline
video_car2022` now writes the knots straight from the anchors (`baseline_steady`: knots at every planned frame time
and every anchor, the label kept, the station interpolated): 6,098 knots. A frame-flow speed proxy and SIFT matching
against the 2023 frames were tried before and failed, so they are not used.

Alignment quality (ESTIMATED from the anchors themselves; `python tools/film_survey.py loo video_car2022`):
- Spacing: median 379 m, mean 465 m, longest 1,479 m (27,534-29,013); 13 gaps over 1 km (17 before).
- Leave-one-out (drop each anchor, predict it from its neighbours): median 19 m, 90th percentile 60 m, worst 173 m
  (26,485), then 138 m (56,301) and 104 m (29,013). Before: 23 / 80 / 182 m. Between anchors the error is smaller,
  **about 10-20 m in most places, up to 50-70 m in the middle of the longest gaps.**
- Map check (`check`, every film passes): car2022 junction rows median 6 m from their map mouth, 90th percentile
  24 m; buildings median 0 m; no failed km (9 single-row warnings).
- Implied speed between anchors 1.6-27.2 m/s (the stops are bracketed; 27 m/s once, the Mountain Mile).

## 4. Frames and sheets for the survey

- `python tools/film_survey.py place video_car2022` plans a frame every 10 m (`FILM_STEP`), 0-59,870 m inclusive;
  `frames` cuts them (960 x 540) to `work/video_car2022/survey/frames/s_NNNNN.jpg`; `sheets` makes
  `work/video_car2022/survey/sheets/` of 12 frames (120 m) in 4 columns (`FILM_SHEET`).
- `work/video_car2022/stretches.md`: the four Phase B stretches with their film-time ranges
  (0-15 km 15.0-908.8 s; 15-30 km 908.8-1,720.2 s; 30-45 km 1,720.2-2,524.9 s; 45-59.87 km 2,524.9-3,242.6 s).
- Survey rows go into `data/roadside_survey.csv` with film `video_car2022` as for the other films
  (`docs/film-survey.md`); after the first rows exist, `python tools/film_survey.py check` scores this film
  against the map like the others.
- Ranking: see section 5.

## 5. Merge into the data (15 Dec 2026)

- **Rows.** `ingest` then `merge` put the four stretch files in: **3,092 roadside rows** (edge 1,534, furniture 694,
  opening 362, building 313, side road 99, trees 90) and **1,301 paint rows**, film `video_car2022`. Rows after
  3,228.5 s are dropped (`FILM_END`). The other films' rows keep their committed stations: a plain `merge` at
  staging-0.35 would have moved about 13 roadside, 62-90 race-day and 64 paint rows of the other films (their stretch
  files in `work/` and the committed survey had drifted apart), so those were restored after the merge, and 7
  roadside and 7 race-day rows that ingest re-added from old stretch files were dropped again.
- **Coverage** (`python tools/film_survey.py coverage`, 10 m cells): car2022 has an edge row on 97.9 % of each
  side and names the edge (not unclear) on 96.2 % L / 96.0 % R. All films together: before 99.7 % L / 99.8 % R named,
  after 100.0 % / 100.0 %; no run over 100 m without a named edge, either side, before or after. Source of the edge
  the generator takes (best rank per cell): L 97.4 % 2023, 0.9 % harrison, 1.7 % car2022; R 98.9 / 0.3 / 0.8 %.
- **Ranking.** Below 2023 and harrison at the same confidence (`CAR2022_RANK` in `pipeline/scenery.py`: high 1.6,
  med 1.3, low 0.3): it beats only their low readings and fills cells they leave unclear or do not see. Used by
  scenery (edges, fronts, buildings), hedgerow, film_buildings, accuracy_check, film_check and far_view. Never a
  race-day source (raceday, dressing's barriers and petrol, sign_reverse, landmarks' banners, horizon woods, street
  furniture skip it: its race kit is 2022 pre-TT dressing). Switch: `scenery.film.car2022` (config/course.yaml,
  on; false = the data as 0.34.0).
- **Stone base under hedges** (`scenery.film.car2022_wall_under_growth`, on): where the car film sees a stone wall
  (high/med, 5 m of a cell or more) and the best row is a hedge, hedge bank or sod bank, the bank gets a stone face and
  an ivy stone base (`car2022_wall_base_h_m` 0.6 m, or the height in the note). In April the bare hedges show the
  stone that June's growth hides.

## 6. Paint changes applied

Behind `markings.paint_car2022` (config/track.yaml, on; false = the paint as 0.34.0). The car film's paint rows are
drawn **only** where listed here: each is a row of `data/paint_survey_additions.csv` (also in
`data/road_paint_survey.csv`) with film `video_car2022` and the tag `[car2022 paint]` in its notes, and the generator
draws it after the other films' rows, so it wins there. A tagged arrow, or a tagged line across the course, replaces
the other films' item of that kind within 20 m. The film's other 1,200-odd paint rows are kept for reference and never
drawn (rule 3: the newer films win). Every change was checked against the 2023 frame at the same true station
(`out/car2022_merge/paint/*.jpg`, not committed); both films' times are given (2022 / 2023). SEEN unless marked.

| # | Where (m) | Change | 2022 / 2023 frame (s) | Reason |
| --- | --- | --- | --- | --- |
| P1 | 35 runs, 15,084-29,968 (2,287 m), e.g. 21,258-21,332 | centre `lane_dashes` in place of 2023 `warning_dashes` (low or med) | 1,238.4 / 444.4 (samples also 972.3/345.6, 1,516.5/537.6, 1,605.4/572.6, 1,639.1/583.2) | The slow car resolves short dash, long gap at high confidence in every sample; the race film's fisheye stretches the near dash, and its far dashes read short too. Kept as warning where 2022 itself saw warning dashes (15,770-15,810, 18,838-18,985). |
| P1 | 9,021-9,138 (Greeba) | centre `lane_dashes` (2023 `warning_dashes`, low, "may be solid") | 578.0, 584.0 / 186.5, 187.6 | Sharp, slow frames show plain lane dashes through the left-hander. |
| P2 | 18,838-19,268 (Handley's) | warning dashes 18,838-18,985, deflection arrow 18,925, solid_L_broken_R 18,985-19,035, double solid 19,035-19,130, broken_L_solid_R 19,130-19,190, arrows 19,225 and 19,268 | 1,110.9-1,133.9 / 394.6-400.6 | Close and slow; 2023 has lane dashes into it (its frame at 18,860 shows long dashes) and a bare double line. The 2023 arrows at 18,905 and 18,945 are replaced by the one at 18,925. |
| P2 | 25,225-25,636 (Bishopscourt) | arrows 25,225 and 25,264, solid_L_broken_R 25,274-25,324, double solid 25,324-25,526, broken_L_solid_R 25,526-25,625, arrow 25,636 | 1,464.8-1,486.5 / 523.2-528.3 | 2023 had one arrow (25,257, replaced) and lane dashes from 25,542, where the 2023 frame at 25,550 shows a broken line beside a solid one. |
| P2 | 27,540-27,595 (The Raven) | broken_L_solid_R in place of 2023 double solid (med) | 1,591.2, 1,592.6 / 566.5, 567.2 | The rider's line is broken in both films' frames; med (curve and glare). |
| P3 | 17,409 L, 18,937 L, 23,103 L | give-way lines where 2023 logged none (low) | 1,038.0 / 367.7; 1,115.8 / 395.8; 1,339.8 / 483.3 | Plainly painted on the open road; in 2023 the mouths are behind barriers. |
| P3 | 29,013 L (Ballacrye Road) | stop line where 2023 logged none (low, twice) | 1,673.3 / 594.2 | Thick stop line with a STOP sign; barriered in 2023. |
| P3 | 20,325 R, 23,467 L, 23,518 L, 25,715 L | new give-way lines | 1,186.8 / 421.1; 1,364.1 / 490.1; 1,367.9 / 491.0; 1,492.3 / 531.1 | Seen across the mouths; the 2023 frames show barriers or marshals there and no row was logged. |
| P4 | 17,496 L (Cronk-y-Voddy) | SLOW in the race-direction lane | 1,042.0 / 369.2 | The 2023 frame shows the same SLOW; the survey logged an unclear arrow. |
| P4 | 17,425-17,759 | ghost-island hatch throughout (2023: double solid gap 17,547-17,637) | 1,039.5-1,050.5 / 368.7-373.0 | The islands run on with only a closed end between them. The ladder bars are drawn as the standard hatch (not modelled). |
| P4 | 23,225-23,290 (Kirk Michael) | pelican zig-zags with the signal crossing, and a centre `zigzag` row over the span so they run their seen length (2023: stop line and lane dashes only) | 1,345.8-1,348.5 / 486.0-486.9 | The 2023 frame at 23,225 shows the zig-zags too. |
| P5 | 22,920-23,170, 23,660-23,725, 24,260-24,475, 24,600-24,720 L | black-and-white painted kerb | 1,330-1,434 / 481.3-512.8 | Already painted in April 2022; the 2023 frames at 23,690, 24,300 and 24,650 show the blocks too. |
| P5 | 39,400-40,040 L (hairpin exit, Waterworks) | painted kerb, and a solid edge line 39,400-39,700 (2023: broken "thick dashes", med) | 2,263-2,290 / 817.9-831.4 | The 2023 frames at 39,800 and 39,950 show kerb blocks: its "thick dashes" in the shade were the kerb. |
| P6 | 430-955 L (Bray Hill) | no white edge dashes (2023: broken, med) | 46.0, 60.0 / 23.0, 25.9 | Double yellow only in both films' frames. The kerb pass rows (730-865) stand. |
| P6 | 870-955 L | buff high-friction surfacing (med) | 82.0 / 30.3 | Seen ending square at the signals; the 2023 frame does not resolve it (ESTIMATED still there). |
| P6 | 7,555-7,590 L (Crosby) | yellow BUS STOP bay | 496.8 / 164.7 | The 2023 frame shows the same bay and word. |
| P6 | 7,715 and 7,745 (Crosby) | two deflection arrows, replacing the 2023 "ahead" arrow at 7,727 | 506.6, 507.8 / 166.9 | Long arrows pointing left before the double line; the 2023 note doubted its own reading. |
| P6 | 12,213 (Ballacraine) | signal stop line across the race lane | 754.8 / 247.1 | Seen with the signal heads; nothing drawn there in 0.34.0. |
| P6 | 12,270 | stop line across the opposing lane, replacing the 2023 give-way line at 12,289 | 759.2 / 250.4 | A solid (angled) stop line, not a give-way; the angle is not modelled. |
| P6 | road_markings 8,150-8,300, 8,300-8,620, 10,400-10,600 | trail-film rows retired (`paint_car2022_retire`) | 525-544.5, 659.5-669 / 168.6-176.3, 215.9-219.7 | Both onboard films agree on the order of marks there; the trail rows were misplaced or doubled. |
| P7 | 55,421-55,470 (Creg-ny-Baa) | centre lane dashes through the bend (2023: none, med) | 2,992.3-3,005.5 / 1,145.1 | Full frames show the dashes curving in front of the pub; in the 2023 frame the rider covers the centre. |
| P7 | 54,564-54,622 (Keppel to Kate's) | double solid (2023: broken_L_solid_R, low) | 2,961.0 / 1,126.7 | Both lines solid in the car frames (fog, med) and in the 2023 frame at 54,590. |

**Rejected** (not drawn), with the reason:
- 23,093 R (findings "23,130 R", Mull View): the frame at 1,339.2 s shows the right side as a car-park forecourt; the
  line is not resolved. med.
- Creg-ny-Baa line across the oncoming lane at about 55,359 R: not resolved in the frames at 3,001-3,004.5 s; 2023
  logged none (low). med.
- Lezayre Road cycle lanes, about 37,035-37,610 ("no centre line", advisory lines, cycle symbols): the 2023 frames at
  37,200 and 37,450 (753.0, 757.4 s) show a centre line, so the newer film wins. The green patches the car film shows
  (2,104.6 s) are left to the existing `cycle_lane_green` rows.
- Sulby painted kerbs (plain in April 2022, 30,000-30,190 and 32,205-32,250): 2023 race look stays (rule).
- Bungalow stop line (about 30 m later in 2022): stays as 2023 (rule; steady-speed timing is weakest there).
- Right-edge solid lines 16,110-17,390 and 21,290-21,940, and the right-side painted kerbs not seen in 2022
  (15,084-20,305): race-day paint stays as 2023.
- Ballaugh second bar at about 27,530 L: may be the same splayed mouth's stop line; not resolved.
- Crosby double-line start (2023 about 40 m later than 2022, 7,760-7,842): within placement error; no change.

**Verified** (15 Dec, section builds Kirk Michael 22.7-24.1 km, Handley's 18.5-19.5, Waterworks 39.2-40.3, Keppel to
Creg 54.4-55.8, switches off then on; offline renders with the 0.34.0 textures, `out/car2022_merge/*_before_after.png`,
not committed): 84 tagged rows read, 3 trail-film rows retired, 2 replaced arrows at Handley's. Kirk Michael: the
crossing now has its zig-zags along about 25 m each side (4 m before), 3 more seen give-way lines, painted kerb
84 -> 358 m. Handley's: arrows 18,906 / 18,946 -> 18,926, 19,226, 19,268; broken_L_solid_R out of the S-bend.
Waterworks: painted kerb 583 -> 747 m. Creg: dashes continue round the bend. Film accuracy (`accuracy_check`, edges
agreeing, the truth now including the car film's rows where it ranks): Kirk Michael 89.1 -> 88.2 % (n 274 -> 280),
Handley's 96.5 -> 96.0 % (200 -> 202), Waterworks 95.0 -> 93.2 % (201 -> 222), Creg 95.0 -> 95.4 % (282 -> 282);
on the station-sides scored both times the agreement is unchanged or better (244/274, 193/200, 191 -> 192/201, 268 -> 269/282); the drop is the 29 new station-sides the car film adds as truth (19 agree).

## 7. Fixes after the 0.35.0 film check (0.35.1, 15 Dec 2026)

The 0.35.0 check had 28 regressions against 0.34.1 (review-v0.35.0). Lap rebuilt in a worktree with the fixes below
(`tools/accuracy_check.py`, the new truth rules): 97.12 % -> **97.37 %** of 12,149 station-sides (0.34.1 97.34 %);
like-for-like (same film, class and set-back in both builds) 97.19 -> 97.38 % against 0.35.0 and 97.35 -> 97.52 %
against 0.34.1. Of the 28: 22 agree now, 6 left (below). Against 0.35.0: 32 fixed, 1 regressed (13,750 R: the 2023
"gap into gravel car park", low, now falls on that bin after the re-timing; the harrison row there is a bank).

Switches (config/course.yaml scenery unless named; all on, false = as 0.35.0):
- `barrier_backing_floor` {floor_m 0.5}: an edge put behind a race barrier (from the 2022 film, the notes or a
  neighbour) stands at least the barrier's set-back + 0.5 m back, and a 2022-film edge that wins a cell where a
  race film saw a barrier is pushed back the same way; the neighbour search skips 2022 rows below med or noted fog.
  Fixes 49,560-49,570 R (the foggy 2022 wire fence copied its 1 m in front of the 3-5 m barrier, which far_setback
  then dropped), 54,270-54,350 R (the 2022 timber fence at 1 m), 14,110 L (the 2022 bank at 0 where the boards stand).
- `survey_slivers_join`: a run piece under 4 m (split off at a cell boundary by the 0.35 wall-under-growth or ivy
  flags) joins the longer neighbour with the same edge and set-back instead of being dropped; it had left holes
  beside junction mouths at 8,430 R, 36,890 R and 58,260 L.
- `survey_fence_behind_verge`: a "fence behind/beyond" note on a 2 m verge row puts the fence at 3-5 m (Nook
  59,550-59,570 L, 2023 1229.7-1231.0 s).
- `markings.bus_bay_v2` (config/track.yaml): the bus-stop bay's lane-side line broken and BUS / STOP along the road,
  as the 2022 (496.9 s) and 2023 (164.7 s) frames at Crosby and the 2023 frame at Union Mills (111.9 s) show.
- `crowds.yaml` film.cap.heads_fixes: the start wall 30-69 L held to the note's 30 heads (over_note), 59 -> 45 people.
- Checker: `accuracy_check.py` no longer scores the 2022 film's pre-TT barriers as truth, nor its rows where a race
  film saw barriers (`--car2022-race-kit` = as 0.35.0); `film_check.py` prints a like-for-like line beside the totals.

Data (SEEN unless marked): the Laurel Bank anchor (section 3); Appledene 9,983-10,048 L white wall to high, the
harrison "grass bank" there to low (both films show the wall: 2023 205.9-206.6 s, 2022 629.7-634.1 s); Laurel Bank
exit: the sure. boards from about 14,110 L (2023 294.3-294.9 s; the typed "none" was wrong), the blocks from 14,095,
14,096-14,135 R a stone wall under the hedge (2023 294.0-294.3 s, 2022 858-862 s); the cottage map footprint moved
1.5 m off the edge (`data/building_fronts.csv`; the lap had dropped it, so 13,900-13,910 L stood bare).

Left: 7,580 R (a hole at the end of the hedge before the lane-mouth barrier; cause not found), 14,100 L (straw bales,
not scored as a barrier), 14,210 R (2022 fence against the 2023 wall at a car-park mouth; tens of metres of
alignment), 21,660-21,670 L Cronk Urleigh (the wall's start; within +-10 m in both films), 32,240 L (the typed 2023
air fence starts at 32,252 at the mouth; truth now the 2022 hedge, built wall at 6.5 m). Not changed: Handley's
19,110 R (the bin holds the stepped path's 1.6 m parapet; the 3.2 m wall is behind it, 2023 399.3-400.6 s; ESTIMATED),
Nook 59,480 R (the house's own front wall, nook_refit_fixes, SEEN).
