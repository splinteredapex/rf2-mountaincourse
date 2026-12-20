# Film anchors applied (T-108, 19 Dec 2026)

The 51 anchors that two blind readings support (`docs/film-placement-audit.md`, `docs/film-anchor-second-reading.md`,
`data/film_anchor_second_reading.csv`) are in `data/film_anchors.csv`; the three survey files are merged from them and
every entry keyed to a survey row's station has moved with its row. Branch `film-anchors`. No lap build was run: the
proofs below are the audit's own measure, the section builds of seven stretches and the tests. SEEN = read in a film
frame or measured in a build; ESTIMATED = a rule or a judgement.

## Anchors

Conventions (`docs/film-anchor-second-reading.md`): the 2023 onboard's time is when the bike is level with the mapped
thing (no lead); the 2022 car film's time is when the thing leaves the frame. Every new row's evidence names both
readings (first: the audit, P-number and offset; second: the blind reading, its time, convention, confidence and how far
the two readings are apart).

**Applied (50, `source` checked unless said):**

- `video_2023` (26 + 7 at Glencrutchery Road): 68.48 = 2,401 (P020); 90.10 = 3,153; 97.67 = 3,619; 100.01 = 3,752;
  102.39 = 3,866; 113.81 = 4,296; 117.41 = 4,491; 124.09 = 4,918; 138.15 = 5,849; 222.29 = 10,742; 237.33 = 11,643;
  266.15 = 12,946; 324.00 = 15,365; 395.65 = 18,935; 590.35 = 28,828; 593.28 = 29,013; 602.49 = 29,568;
  707.99 = 34,914 (Garey Road); 724.44 = 35,669; 737.96 = 36,396; 791.89 = 38,636 (Seamount Road); 797.22 = 38,833
  (Lheaney Road); 960.01 = 46,170; 1171.11 = 56,886; 1197.67 = 58,365; 1201.46 = 58,555. Glencrutchery Road (the direct
  count, `docs/film-glencrutchery-count.md`): 1254.35 = 60,039, 1256.5 = 60,104, 1258.6 = 60,194, 1261.3 = 60,349,
  1262.2 = 60,404, 1263.1 = 60,462; 1265.3 = 60,600 as `candidate` (not used). 1252.7 = 60,009 and 1264.4 = 60,538 kept.
- `video_car2022` (22): 54.89 = 565; 80.38 = 891; 183.95 = 2,401; 267.15 = 3,866; 294.44 = 4,296; 305.84 = 4,491;
  353.05 = 5,463; 473.95 = 7,175; 720.47 = 11,643; 927.75 = 15,365; 983.28 = 16,282; 1161.57 = 19,805;
  1340.28 = 23,093; 1368.06 = 23,511; 1414.52 = 24,237; 1500.60 = 25,905; 1613.56 = 27,867; 1745.79 = 30,462;
  1819.09 = 31,828; 1830.32 = 32,039; 2081.39 = 36,890; 2265.22 = 39,422.
- `video_harrison` (2): 506.58 = 30,462; 1008.88 = 59,144.

**Retired (10; `source` retired, the old evidence kept after "Was:"):** 2023 100.70 (Ashlar Drive, replaced by
100.01), 792.20 (Beaumont Road, +94 m in both readings), 794.60 (replaced by 797.22), 1195.70 (wrong side road at
Cronk-ny-Mona, T-089), 1258.90 = 60,358 (Glencrutchery count: 1258.9 s is Second Avenue); car 1340.0 (replaced by
1340.28), 2083.0 (replaced by 2081.39), 1699.6 = 29,615 (as the brief says: the Quarry Bends houses read 57-72 m late
against it); car 308.0 = 4,491 and 1817.8 = 31,783 by the speed check below.

**Kept:** 2023 790.7 = 38,592 (Vernon Road; not retired, as the brief says). 2023 468.7 = 22,446: its replacement
(P084) is unsettled, so it stays (the 22,400 point stays +58 m late).

**Left out:**

- Car P065 863.13 = 14,212: with it the car runs 27 m/s then 7 m/s between 858.7 = 14,092 (stream bridge) and
  866.3 = 14,235, which agree with each other at 18.8 m/s without it.
- Everything marked one-timing, re-identified, unsettled or not confirmed, and 2023 P036, P048, P049 (the brief).
- Car P105 1700.12 = 29,568 is a two-reading point but not one of the 51: not applied. Quarry Bends stays +51 m
  (second reading) for the car film. Recommended with the 1699.6 retirement.

**Speed check (step 2), SEEN in the curves:** the film never runs backwards (the `Alignment` constructor would stop).
Two old car anchors made implausible pairs with new ones and were retired (the weaker of each pair): 308.0 = 4,491 and
the new 305.84 = 4,491 would have the car stand still for 2.2 s (308.0's station was taken from the 2023 frame, which
was about 34 m out there; without it the car holds 19 m/s); 1817.8 = 31,783 with the new 1819.09 = 31,828 gave 35 m/s
for 1.3 s (without it 17-19 m/s). What the check still flags is acceleration out of slow corners: 2023 565.2 to 590.35
s out of Ballaugh, 18-43 m/s along Glencrutchery Road, car 161.3 to 183.95 s out of Quarterbridge, Harrison at Ballaugh.
All plausible.

## The audit's measure, before and after (step 8a)

`python tools/film_anchor_offsets.py` (the 191 map points of `data/film_placement_audit.csv`, med and high, first
reading bias-corrected 2023 8 m and car 4 m; the second reading in each film's own convention). Points off by more
than 10 m / 20 m, before -> after:

| Film, reading | Points | Over 10 m | Over 20 m | Median | Worst after |
| --- | --- | --- | --- | --- | --- |
| 2023, first | 147 | 65 -> 40 | 38 -> 15 | -2 -> -1 | -167 @ 60,349 (the first reading's known miscount) |
| 2023, second | 60 | 44 -> 17 | 33 -> 10 | +2 -> +1 | -428 @ 5,463 (unsettled point, not applied) |
| Car, first | 139 | 46 -> 22 | 19 -> 8 | 0 -> 0 | -72 @ 6,310 |
| Car, second | 46 | 27 -> 7 | 15 -> 4 | -2 -> -1 | +51 @ 29,568 (P105 not applied) |
| Harrison, first | 8 | 2 -> 0 | 2 -> 0 | +6 -> 0 | +10 @ 37,576 |

By 5 km (2023 first reading, over 10 m before/after): 0-5 km 9/1, 5-10 5/3, 10-15 7/4, 15-20 3/2, 20-25 4/4, 25-30
4/3, 30-35 5/4, 35-40 11/6, 45-50 4/3, 50-55 3/3, 55-60 7/4, 60+ 3/3. Car: 0-5 13/6, 5-10 6/4, 10-15 3/2, 15-20 3/1,
20-25 5/2, 25-30 5/2, 30-35 3/0, 35-40 7/4, 45-50 1/1. What is still out (2023 first reading): Jubilee Oak 2,633 now
+17 m (it was -11: the curve is a straight line between 2,401 and 2,775); 5,463 -41; 22,400 +58 (468.7 kept);
34,137 +74 (Bernahara Road, P118: a tie-break point, not one of the 51); 38,737 +34; 60,349 -167 (miscount). Car:
Quarry Bends 29,568 +67/+51; 6,310 -72.

## Survey rows moved (step 2, after the merge)

`merge --dry-run` on the untouched files moved 4 roadside rows and 1 paint give-way before anything was changed: the
four 2023 rows at Ballacraine (245.7-246.9 s, 12,121-12,164 L) that T-007 moved by hand on 18 Dec without locking
them (now locked `hand`), and the 15,450 give-way, whose mouth is missing from the 0.40.7 junction list used here (in a
moved stretch anyway). After the anchors, merge, the locks below and the re-key, `merge --dry-run` moves 0 rows in all
three files.

Rows moved more than 10 m (either end):

| File | 2023 | Car 2022 | Harrison | By section (2023 / car) |
| --- | --- | --- | --- | --- |
| roadside | 1,256 | 598 | 157 | s1 486/195, s2 117/168, s3 470/214, s4 184/21; Harrison s3 74, s4 83 |
| race day | 536 | - | 94 | s1 182, s2 56, s3 195, s4 104; Harrison s3 32, s4 62 |
| road paint | 365 | 270 | - | s1 130/120, s2 48/72, s3 139/66, s4 50/12 |

Largest: Glencrutchery Road 2023 rows (1254-1259 s) about -140 m (roadside and race day), Garey Road paint up to
-107 m, May Hill / Seamount Road -101 m.

## Locked rows (step 3)

| File | Before | After | Added |
| --- | --- | --- | --- |
| `roadside_survey.csv` | 31 | 37 | 4 T-007 Ballacraine rows (hand-moved 18 Dec, never locked); 2023 fence 247.1 s L kept at 12,213 behind the car film's wall (T-007's test); Garey Road speed sign 705.7 s L kept at 34,933 with its pad |
| `road_paint_survey.csv` | 7 | 48 | 37 rows governed by a hold of 2 m or more (Snugborough 94-102.6 s; 52.3/54.8 s; 84.1 L; 268.2 C; 1227.5 R; Glencrutchery 1252-1257.8 s), kept where the hold put them: with the new anchors the hold would shift them twice; Strang Road give-way 112.0 s R at 4,182 (it would have moved to 4,214 and snapped to a service mouth); Lheaney Road stop line 795.1 s L at 38,833 (it would have lost its mouth); Jubilee Oak give-way and its centre row 76.0 s at 2,623 (they would have moved to 2,653, 32 m past the car film's line and 20 m past the mapped ring, where the 2023 curve is +17 m) |
| `raceday_survey.csv` | 12 | 17 | five film pads round sign posts kept on their drawn posts (sign audit rows are drawn at their map stations): 58.8 s R 1,999, 93.7 s R 3,320, 228.0 s L 11,086, 594.3 s R 29,015, 705.7 s L 34,933 |

Every row locked before is unchanged (35/7/12 compared field by field). `data/survey_additions.csv`,
`data/paint_survey_additions.csv` and `data/paint_survey_holds.csv` are byte-identical. Windy Corner (4) and
Creg-ny-Baa (7) race-day rows are unchanged. Each new lock carries `hand@<m>`, where the new film placement puts it, so
`merge` names it as "the film's placement under them has moved"; 18 locked roadside rows are now named that way (the
film moved under them), among them 2,548 +45, 2,578 +37 and 58,723 -28: look at them in the lap build.

## Road paint (step 4)

Reason for the paint moves: these anchors (written in `docs/windows-findings.md`, 19 Dec "film anchors"). Give-way and
stop lines whose mapped mouth changed (`snapped_to`), whole lap:

- **Glencrutchery Road 1259.0 s R give-way line: First Avenue (60,349) -> Second Avenue (60,194).** The anchors put the
  bike level with Second Avenue at 1258.6 s, so the line read at 1259.0 s now snaps there. First Avenue has no survey
  give-way line now; the 1261.8 s line snaps to the service mouth at 60,404 (was 60,462). The held line at 60,266 R
  (1256.9 s, locked) stands where no mouth is mapped on the right, as before.
- 2023 791.9 s L: Beaumont Road (38,737) -> Seamount Road (38,636), and Cronk-ny-Mona 1198.1 s R: none -> Johnny
  Watterson's Lane (58,365). The first is a `none` row (no line drawn); the second is one of the old 2023 rows that
  the Cronk-ny-Mona layout replaces (drawn only with `cronk_ny_mona_layout` off).
- Other `none` give-way rows that changed mouth (not drawn): 3,322, 4,986, 5,816, 10,812, 28,968, 29,013, 29,469,
  34,655 (lost its service mouth), 36,472, 36,930.

Junction layouts (the 12 in `data/junction_layouts.yaml`), give-way and stop lines within 40 m, before -> after: no
change at Quarterbridge, Kirk Braddan, Signpost, Creg-ny-Baa Back Road, Milntown, Parliament Square, the Nook or
Governor's Bridge; Ballacraine 12,289 -> 12,294 C; Braddan Bridge kept at 2,623 (locked, above); Cronk-ny-Mona gains the
old 2023 line at 58,365 R (off by default). The markings pipeline also drops any survey give-way across a layout's
mouth (`pipeline/markings.py`, T-009).

Frames looked at (stretches whose paint moved over 60 m; frames in `work/film_anchors_t108/frames/`, private):

- **May Hill, 2023 791.9 s (SEEN):** a side road on the left with yellow barriers and a white marking at its mouth,
  alongside the bike, 1.2 s after Vernon Road (790.7 s = 38,592, kept). At May Hill speeds that is Seamount Road
  (38,636), as the new anchor 791.89 = 38,636 says, not Beaumont Road (38,737).
- **Garey Road, 2023 708.3 s (SEEN):** country road, broken centre line, the left edge line broken ahead with a small
  sign on the left verge: a mouth on the left a short way ahead, consistent with Garey Road (L, 34,914; the anchor
  707.99 = 34,914 has two readings 1.4 m apart). Not decisive on its own.
- **Glencrutchery Road, 2023 1259.0 and 1261.8 s (SEEN):** chase-camera frames; no side-road mouth is visible at the
  bike in either (hedges and houses on the right, the paddock fence on the left at 1261.8 s). They do not settle which
  avenue each line belongs to; the anchors (direct count) do.

## Keyed entries (step 5)

Tool: `tools/film_rekey.py` (`data --dry-run`, `config --dry-run`, `prove`, `undo`). Ledger: `data/film_rekey_t108.csv`
(file, line, key, column, before, after, rule, film, note); config spec: `data/film_rekey_t108_config.csv`.

Rules: (1) an entry's end equal to a survey row's end before the change, same side (centre rows count for both), the
entry's own films first, moves as that row moved; a copy of one whole row wins. (2) An entry whose film and time put
its start within 60 m of the old alignment was placed by it and moves by new(old^-1(s)). Otherwise it is left and
listed. Runs that met end to start keep meeting; in the ground-strip file, which tiles each side, an end shared with a
run that does not move stays put, and where two films moved differently enough that runs would overlap, the runs at
the break keep their stations (26 rows). Rows set by hand against things the anchors do not move are left (`HAND`).

**Inventory, data files** (moved / of which over 10 m / left):

| File | Moved | Over 10 m | Left | Notes |
| --- | --- | --- | --- | --- |
| `kerb_form_survey.csv` | 43 | 26 | 6 | Kirk Michael kerbs (22,990-23,522 L) only partly re-keyed |
| `ground_strip_survey.csv` | 328 | 203 | 26 | each side still tiles (tests/test_t011_pavements.py) |
| `race_dressing_audit.csv` | 146 | 105 | 4 | |
| `wall_tops.csv` | 55 | 39 | 6 | |
| `flags.csv` | 14 | 5 | 0 | |
| `edge_heights_film.csv` | 10 | 7 | 5 | Handley's rows 2-6 left: hand-tuned against `wall_steps` 19,114-19,127 (move only +7 m) |
| `ivy_stone_base.csv` | 1 | 1 | 0 | |
| `building_fronts.csv` | 1 | 0 | 20 | rows with a map_id left; Snugborough adds (92-95) left (set in the mapped outline 309c8ca1); Glencrutchery north-side adds (37-39) left: on the new anchors they land on mapped houses and the section build stops ("no room to add") |
| `sign_audit.csv` | 0 | 0 | 185 | every row is drawn at its `map_station_m` (pipeline/signs.py); `station_m` is the film reading the checks use |
| `direction_sign_audit.csv` | 5 | 4 | 53 | rows with a map station left, as above |
| `sign_audit_reverse.csv` | 31 | 24 | 1 | keyed to survey rows; 34,933 L left with its locked sign row |
| `roadside_reference.csv` | 1 | 1 | 0 | only whole-row copies move |

Left whole, with the reason (`LEFT` in the tool): `tree_kinds.csv` (frame-label stations, a median 31 m off the
alignment), `corner_board_audit.csv` and `corner_boards.csv` (bike + read distance, or the rule), `paint_wear.csv`
(rule), `give_way_width.csv` (map mouths), `sign_audit_t075.csv`, `sign_audit_t095.csv` (map stations or hand-checked
frames), `race_dressing_mountain2025.csv`, `ground_strip_lap360_2025.csv`, `mountain_lap360_2025.csv` (their own
alignments), `map_sidewalk_tags.csv`, `mountain_white_walls.csv`, `moor_scars.csv`, `lowland_scars.csv`,
`yellow_line_audit.csv` (an audit of a build, not read by the pipeline).

**Config entries moved (79 numbers, 47 lines):** `config/dressing.yaml` poles.film_lines (lines 55, 59, 60, 67-70),
poles.crossings 10,720 -> 10,700, lamps.film_runs (115-123), race_day.audit.skip Mountain Box 46,215-46,285 ->
46,167-46,241, race_day.mouth_fixes keys (351-384, 417, 435, 446, 448; keys only, the hand targets kept),
survey_barriers.clip Nook 59,532-59,590 -> 59,501-59,559, setback_fixes Milntown 36,690-36,770 -> 36,655-36,739;
`config/track.yaml` markings.lanes Peel Road 2,420-2,566 -> 2,479-2,608 (road paint, keyed to the survey row it was
read from); `config/course.yaml` survey_edge_fixes Ballacrye 28,595-28,662 -> 28,637-28,706 and Brandish bank to
56,590, verge_strips and moor_cover at Brandish (by -4 to -15 m), survey_opening_drops Milntown gate 37,203 -> 37,188
and Cronk-ny-Mona 58,442 -> 58,387; `config/signs.yaml` mile 19 plate 30,575 -> 30,563; `config/crowds.yaml` seated
rows Ballaugh 28,118-28,140 -> 28,144-28,166 and tabards Quarterbridge 2,060 -> 2,092. `python tools/film_rekey.py
prove --base cc2393e`: every window and key selects the same survey rows as before (0 differ).

**Config entries left:** mountain_marker_posts 46,245-46,650 (its start is held clear of the Mountain Box lay-by at
46,230, T-084); the hand targets of mouth_fixes (Braddan 2,648/2,698 and others: map mouths); boards_by_film
extra_clear (dressing 521); survey_barriers.extra (747, a frame label); clip 684, marker_posts 216, flag_panels
(unknown film); `road.width_sections` (road lane); survey_edge_fixes 1433-1435 and 1534 (unknown film);
front_garden_walls 1602; wall_steps at Handley's 19,114-19,127; all of `config/landmarks.yaml` (map selectors);
junction_fixes (map mouths); track.yaml lanes 559 and 563 (no row end).

## Section proofs (step 8b)

Seven section builds before (worktree at `grip-and-events` 7dd0dd4) and after (this branch, merged with it), same
scratch config (`course.yaml` plus the seven sections; Braddan from 2.3 km, as a section from 2.2 km stops in the
centre-line geometry before any data is read, in both). Renders: `tools/render_offline.py --triple --res 1280x720
--height 0.9`, 0.40.7 textures. Sheets (2023 frame at the new placement, then before, then after) in
`work/film_anchors_t108/sheets/` (private); logs, checks and film check in `work/film_anchors_t108/{before,after}/`.

| Stretch | RaceSurface | walls_on_pad (objects) | feet_on_pad | pad_on_road | Film check edges (section) | Sheet, SEEN |
| --- | --- | --- | --- | --- | --- | --- |
| Garey Road 34.6-35.2 | identical | 2 -> 3 (hedge 35,178-35,182 R, at the section's end) | 1 -> 1 | 0 -> 0 | 89.3 -> 90.2 % | 34,880: the film shows white gate piers and a red pad on the left; after draws them, before had only hedge |
| Ballig 12.7-13.2 | identical | 4 -> 1 (bank, hedge and verge off the tarmac at 12,880-12,908 R) | same | 0 | 81.4 -> 81.4 % | 12,920 |
| Seamount Road / May Hill 38.4-38.9 | identical | 3 -> 5 (low white walls 38,846-38,848 R over the 3 m service mouth at 38,847; the car film has a wall there too) | same | 0 | 86.3 -> 88.0 % | 38,610: yellow barriers at the Seamount Road mouth ahead on the left, as the film shows; before had none |
| Braddan 2.3-2.9 | identical | 1 -> 1 | same | 0 | 85.1 -> 84.3 % (buildings 75 -> 67 %) | 2,590: the film shows two lanes and a turn arrow; after draws the Peel Road lane line and arrow here, before did not |
| Glencrutchery Road 59.95-60.6 | identical | 5 -> 5 | 3 -> 2 | 0 | 84.3 -> 85.4 % | 60,160: the film shows a hedge with gate piers on the left; after draws a hedge, before a tall grey wall |
| Ballaugh 27.3-28.0 | identical | 2 -> 2 | same | 0 | 83.8 -> 81.7 % (buildings 95 -> 97.5 %) | 27,840 |
| Cronk-ny-Mona 58.2-58.6 | identical | 2 -> 4 (bank, hedge, wall 58,546-58,587 L at the track mouth, 58,555; before the bank was there too) | same | 0 | 87.8 -> 80.5 % | 58,330: the right side is open verge with spectators in the film and in both renders |

What the film check numbers mean here: the check scores the build against the survey rows, which moved with the
anchors, so it measures how the moved rows sit against what the anchors do not move (map buildings, mouths, layouts).
Cronk-ny-Mona's drop is the 2023 right hedge row, now 58,290-58,372 R (was 58,337-58,428), scored "missing" where the
junction layout builds nothing; the frame at 1196.75 s shows open verge there. Before the Glencrutchery north-side
house adds were left in place, the Glencrutchery section stopped with "no room to add" (they had moved onto mapped
houses); the Garey Road speed-sign pad was dropped ("no sign drawn within 15 m") until it was locked with its sign.

## The way back (step 6)

No config switch restores the old placement: the anchors are data, not a feature. To go back:

    python tools/film_rekey.py undo                 # keyed data and config entries back to their old stations
    cp data/film_anchors_before_t108.csv data/film_anchors.csv
    git checkout cc2393e -- data/roadside_survey.csv data/raceday_survey.csv data/road_paint_survey.csv
    python tools/film_survey.py merge --dry-run     # must move 0 rows

The three survey files at `cc2393e` are the exact before state (stations and locks; the T-108 locks are the rows
whose `placed` was empty there). `git revert` of the T-108 commits does the same. Run `undo` while the ledger still
matches the files (`tests/test_film_anchors_t108.py` checks that). `data/film_anchors_before_t108.csv` stays in the
repo as the record of the anchors before this change.

## Weak spots

- Car P105 not applied: Quarry Bends +51 m (second reading) for the car film.
- Jubilee Oak worse for the 2023 film (+17 m): linear between 2,401 and 2,775; the give-way there is locked.
- Locked rows the film moved under (2,548 +45, 2,578 +37, 58,723 -28 and others): `merge` names them.
- Glencrutchery Road paint is still held at its 14 Dec placement by `data/paint_survey_holds.csv` (locked here);
  only the two unheld give-way lines moved. Releasing the holds there is Chris's decision (paint changes need his
  approval, as the holds say).
- Garey Road: the anchor (two readings) puts the 2023 film's 50 roundels at about 34,840, not the map's 34,938 where
  they are drawn; the sign, its pad and the audit row stay at 34,933-34,938 until Chris's Street View check.
- Glencrutchery north-side house adds: under the new anchors the houses seen at 1257-1259 s stand where the map has
  houses; the adds in the map's gap may be those houses seen again. To be checked against the films.
- The 15,450 give-way's mouth is missing from the 0.40.7 junction list used for the merge.
- Kirk Michael kerbs partly re-keyed; `tree_kinds.csv` left as it was.

## What the lap build must show

- Film check: overall agreement within about 0.5 point of 0.40.8 (97.15 %); per-section moves as in the table above
  (expect small drops at Ballaugh and Cronk-ny-Mona, gains at Garey Road, May Hill and Glencrutchery Road).
- Give-way lines on mapped mouths: Second Avenue (60,194 R) and the service mouth at 60,404 R gain the two unheld
  Glencrutchery lines; Strang Road (4,182), Lheaney Road (38,833) and the Jubilee Oak (2,623) unchanged; no survey line
  across a junction layout's mouth.
- RaceSurface and the AI line unchanged (`build_compare.py`: AI lap unchanged).
- Piers and gates: about the same count; the Garey Road gate piers (34,880 L) now drawn where the film shows them.
- `walls_on_pad`: new rows expected at 38,846-38,848 R (service mouth) and 58,546-58,587 L (the track at 58,555);
  fewer at Ballig 12,880-12,908 R.
- Sign pads: no new "no sign drawn within 15 m" pad.
- `merge --dry-run` 0 rows; `film_rekey.py prove --base cc2393e` 0 differ.

## Slice 2 (19 Dec, after lap 0.40.10; branch `film-anchors-2`)

SEEN = read in a full-size film frame (private, `work/film_anchors_2/`); ESTIMATED = a judged row end or a rule.

**Glen Auldyn Road's mouth (36,890 R), the 0.40.10 fault.** The thing across the mouth was **not a survey wall**: it
is the map bridge's right parapet (`Walls_147_bld_stone` / `bld_wall`, the river bridge at Milntown, map 36,876-36,892
plus `extra_m` 3 m; `pipeline/landmarks.py` `_map_bridges`) and the banner it carries (`_parapet_ads`, `RaceDay_148_ad_10`).
"The film decides" whether a side gets its parapet: in 0.40.9 the right side's cells near the bridge read hedge bank
(2023 rows then 25 m late), so the parapet was off; after the anchors the cells read the bridge's own low wall (2023)
and the car film's estate wall, so it came on, and a parapet ignores junction mouths. SEEN (2023 747.6-748.1 s, car
2080.6-2081.7 s, a blind reader): the right parapet is real and ends square at the mouth's near corner (2023 747.9 s,
about 36,887); the mouth runs to the far corner (2023 748.07 s, car 2081.7 s: 36,897-36,898), where the estate wall,
the "no through road" sign and the white board stand. Data fixed: a 2023 anchor at the mouth; the car film's estate
wall row and its board start at the far corner (2081.7 / 2081.9 s, were 2080.2 s, noted as they came into view); the
2023 hedge bank, bridge wall, barriers and opening read again at the corners. **Left for the objects lane:** the parapet
must stop at the mapped mouth. Proven in a section build with a scratch patch (`work/film_anchors_2/
landmarks_parapet_mouth_cut.patch`: `_mouth_pieces` splits a parapet's rows at `sc.junctions()` on its side, switch
`scenery.bridge_parapet_mouth_cut`, false = as 0.40.10): `walls_on_pad` 2 objects -> 0, `feet_on_pad` 1 -> 0, the
mouth open with the parapet ending at its near corner; not committed (another lane's generator).

**Anchors added (5, each read twice; the second reading blind):**

| Film | Time | Station | Map feature | First reading | Second reading | Placed before |
| --- | --- | --- | --- | --- | --- | --- |
| 2023 | 747.95 | 36,890 | Glen Auldyn Road mouth (R) | 747.88-747.90 (centre; far corner 748.05) | 748.00 (corners 747.92 / 748.07) | +5 m |
| 2023 | 76.10 | 2,633 | the Jubilee Oak's trunk (R) | 76.1 | 76.10 (low) | +21 m |
| car 2022 | 1700.12 | 29,568 | Quarry Bends cream houses (R) | audit P105, +72 m | 1700.12 (second reading of the audit) | +51 m |
| 2023 | 586.13 | 28,581 | the farm track leaving Ballaugh (L) | 586.15 (cluster read) | 586.12 | +16 m |
| Harrison | 1039.22 | 60,039 | Hillberry Green (R) | 1039.2-1039.3 (mouth read) | 1039.20 | +61 m |

Not applied: 2023 Bernahara Road (P118, 693.70 = 34,137): a fourth reading, blind, put the mouth at 696.20 s, 2.5 s
later than the tie-break; unsettled, the 34,140 L cluster stays. Johnny Watterson's Lane (1197.67 = 58,365) was
questioned by the cluster read and confirmed blind (1197.65 s). No anchor retired.

**Keyed entries:** the re-key ledger now has passes (`tools/film_rekey.py --pass N --before <anchors at the slice's
start>`; `undo` puts the passes back last first, tested on a copy: 1,090 cells back to their first `before`). Pass 2
(Glen Auldyn, Jubilee Oak, P105; anchors before: `data/film_anchors_before_t108b.csv`): 138 data entries, 7 config
numbers (`data/film_rekey_t108b_config.csv`). Pass 3 (Ballaugh, Hillberry Green; `data/film_anchors_before_t108c.csv`):
40 data entries, 9 config numbers (`data/film_rekey_t108c_config.csv`). Pass 4: one mouth_fixes key at 27,550 R the pass-3
spec missed (`data/film_rekey_t108d_config.csv`). Every `race_day.mouth_fixes` key still finds its row (34 of 34).

**Rows moved over 10 m (against 143bec4):** roadside 2023 66, car 60, Harrison 63; race day 2023 19, Harrison 52; paint
2023 18, car 29 (92 paint rows over 1 m: Braddan 2.4-2.8 km, Ballaugh 27-28.8 km, Milntown 36.4-37.6 km, car Quarry
Bends 29-30.4 km; edge and centre lines and `none` give-way rows; no drawn give-way line changed its mouth). Config
paint: `track.yaml` markings.lanes Peel Road 2,479-2,608 -> 2,474-2,593 (moves with the paint row it was read from).

**The junction-mouth check** (`tools/film_mouth_ends.py`, tested): edge and barrier rows that now end in or span a mapped
mouth and did not at `cc2393e`. 120 rows at first: 49 at public roads were read in the frames (26 right: the wall or
barrier does reach the corner or close the mouth; 16 with a wrong end, 15 read again and one, Quarterbridge 1,993 L,
left to its hand fix; 7 wrong mouth or cannot tell, three of them Harrison rows fixed by the Hillberry Green anchor),
Glen Auldyn's two as above. The 69 at service, track and unknown mouths were not read: the edge generator cuts every
survey edge at a mapped mouth; what can go wrong there is what reads the rows (parapets, gates, piers, banners).

**The 0.40.10 film-check clusters** (frames read per cluster): row now right and the build did not follow: 2,950 R (map
building drawn 5.7 m back where the film's gable is about 2 m), 10,700 (map cottage over the bungalow's hedge), 11,380-11,440
L and 12,610 L and 57,890 L (race barriers the build lost), 27,850 R (map building at the kerb, film a bank), 60,070-60,080
(a site hoarding drawn as wall and map building). Row wrong, read again: 4,240-4,262 L the filling station (6 rows),
29,460 L Quarry Bends house (3), 36,580 L the cottage (4), 58,280-58,390 Cronk-ny-Mona's right hedge bank (1), Hillberry
Green (4). Anchor: 28,580-28,610 L (Ballaugh, applied). Check misled: 3,040-3,160 R, 5,220 R, 10,810-10,820, 27,520-27,630,
29,510 and 29,620 L, 38,590-38,740 R (side-road mouths), 60,210 R. Unsettled: 34,140 L (Bernahara anchor).

**Section proofs** (before = 143bec4, after = this branch; film check of each against its own survey files):

| Section | RaceSurface | walls_on_pad | feet_on_pad | Film check edges | buildings |
| --- | --- | --- | --- | --- | --- |
| Braddan 2.3-2.9 | identical | 0 -> 0 | 2 -> 2 | 85.1 -> 85.1 % | 66.7 -> 66.7 % |
| Union Mills 4.0-4.6 | identical | 5 -> 5 | 6 -> 6 | 88.5 -> 86.9 % | 100 -> 100 % |
| Ballaugh-Quarry Bends 28.3-29.8 | identical | 1 -> 1 | 4 -> 5 (a furniture wall at 28,317 on a pad, -0.30 m) | 92.7 -> 93.0 % | 72.2 -> 88.9 % |
| Milntown 36.5-37.3 | identical | 2 -> 2 (the parapet; 0 with the objects-lane patch) | 1 -> 1 | 85.2 -> 86.4 % | 95 -> 100 % |
| Glencrutchery 59.95-60.6 | identical | 4 -> 4 | 2 -> 4 (yellow barriers across the avenues' mouths 60,202-60,356; ads on the 60,598 parapet) | 86.9 -> 87.6 % | 100 -> 96.8 % |

Union Mills falls because the forecourt is now read open where the build draws a fence across it (the edge lane's).
`merge --dry-run` against the 0.40.10 junction list: 0 rows in all three files.

## Slice 3 (19 Dec, after lap 0.40.13; branch `film-anchors-3`)

SEEN = read in a full-size frame (private, `work/film_anchors_3/frames/`; 360 lap views `v360` yaw 39 forward, 94
right-forward, -16 left-forward, -51 left); ESTIMATED = a judged end. Section builds only, no lap, no game run.

**Anchors added (2, 2023 onboard, each read twice):**

| Time | Station | Feature | Reading 1 | Reading 2 | Placed before |
| --- | --- | --- | --- | --- | --- |
| 619.17 | 30,462 | Ballacaley Road mouth (R) | gable of the end house abeam 619.10 s, barriers across the lane 619.20 s, far corner 619.24 s | The Rule Lane (L, map 30,468): X barrier 619.22-619.25 s, far-corner boards 619.30 s, centre 619.27 less 0.10 s | 30,467 (+5 m) |
| 1028.60 | 49,644 | the Bungalow's rails on the centre line | near rail under the rider 1028.60 s, under the camera 1028.65-1028.70 s | Sulby Glen Road's give-way line abeam 1029.95-1030.00 s, which the anchor puts at 49,697-49,699 (map 49,697) | 49,609 (-35 m) |

Ledger pass 5 (`--before data/film_anchors_before_t108e.csv`): 37 data entries (race-dressing audit 6, edge heights 1,
sign backs 2, the rest left with reasons), config 1 line (`dressing.yaml` poles.film_lines Quarry Bends approach
30,243-30,724 -> 30,239-30,722, `data/film_rekey_t108e_config.csv`).

**What stays where it was (locked `hand@`, note "T-108 slice 3: kept at its 0.40.13 stations"):**
- The Bungalow, 49,500-49,760: 16 roadside, 21 race-day and 18 paint rows of the 2023 film. T-103 (`race_day.
  bungalow_t103`), T-105 (`race_day.slice3`, the air-fence/blocks entry at dressing.yaml 442, the bales at 277 and 903),
  T-104 (the paint tagged `[Bungalow T-104]`, read on the 360 lap) and T-110 (the forecourt) were fitted to these rows
  as 0.40.13 placed them; the rows keep those stations, the audit rows matched with them too (`film_rekey.py` HAND,
  race_dressing_audit lines 389-391). Under the anchor the 2023 rows would stand 20-35 m later: the blue air fence
  49,631-49,681 R (now 49,596-49,661), the marshal at the crossing gate on the rails (49,644, now 49,609), the double
  white 49,635-49,672 (the 2025 films' 49,610-49,671 is drawn). **Left for the coordinator:** whether T-103/T-105's
  race-week items at the Bungalow move 20-35 m with the anchor (see the frames 1027.4-1028.8 s: the blue blocks stand
  in front of the station building, beyond the rails on the right).
- Every other 2023 paint row the two anchors moved (43: 1-9 m at 29.5-30.95 km and two surface marks at 48,896 and
  49,069), so the road paint and track.obj's paint are as the base; the five kerb runs copied from them (kerb_form lines
  93-97, HAND).

**Rows read again (data/roadside_survey.csv, in place):**

| Row (2023) | Before | After | SEEN |
| --- | --- | --- | --- |
| rendered garden wall R, 618.5 s | to 619.15 s (30,466, inside the mouth) | to 619.05 s (30,455) | the wall's last pier 619.0 s; the end house then stands at the pavement to its gable (619.10 s); 360 lap 1,993.5-1,994.5 s |
| opening R, 619.3 s, "drive, gap with yellow barriers" | drive at 30,475 (its pier pair was the lone pair at 30,477 R of 0.40.13) | junction_road at 619.17 s (30,462): it is Ballacaley Road's mouth | 2023 619.10-619.24 s; 360 lap 1,994.5 s (the lane, bollard, barriers at the gable); no piers there in any film |
| stone wall R, 619.3 s | from 30,475 | from 619.24 s (30,466), the lane's far corner | 2023 619.25 s |
| building front L, 585.6 s (flagged gable) | to 586.4 s (28,596, across the track's mouth) | to 585.85 s (28,568) | 2023 585.75-586.05 s; 360 lap 1,906.6-1,907.3 s: gable, then a low rendered wall with a hedge to the track |
| hedge R, 102.4 s (Cronk Genall) | from 3,866 (mid-mouth) | from 102.55 s (3,873), the far corner | 2023 102.25-102.55 s |
| field gate R, 581.6 s | kept a field gate (note only) | | the track at 28,314 R: timber gate between white rendered piers set ~5 m back (360 lap 1,895.2-1,895.8 s, car 1,636.8-1,637.6 s) |

**Lap 0.40.13's list, item by item:**
- 30,460 R (the fault): no wall was lost. 0.40.12's "wall at 30,460" was the rendered row running past the Ballacaley
  Road mouth to 30,475; the films show the garden wall ending before the mouth, the lane, then a rubble wall with a
  small iron gate (360 lap 1,996.0 s). The lone render pier pair at 30,473/30,477 R came from the misread "drive",
  now the mouth: the lap must show it gone. What is still wrong there is not a row: the map's houses stand 0.6-1.2 m
  from the edge at 30,440-30,450 R where the films show a low wall at the pavement and the houses about 1.5-2 m behind
  it (objects/edge lane).
- 28,330-28,334 R gate and piers, 28,317 R pier: the 360 lap and the car film show the track at map 28,314 R with a timber
  gate between white piers set back, then a short low stone wall with a white pier, hedge, and a galvanised field gate
  about 25 m on (360 lap 1,896.4 s, car 1,638.3 s). The section draws the 2023 timber gate at 28,319 R (section
  station); the galvanised gate is dropped by the 25 m gate de-duplication (`scenery._gateposts`, `gate_dedupe_m`), which
  keeps one of two different gates: brief for the edge lane.
- 28,124/28,130 L piers (were 28,137/28,141): a wide gravel yard 28,114-28,141 L with a single brick pier at its near
  side and a low stone wall at its far side (360 lap 1,885.9-1,886.6 s; car rows agree): moved rightly; the pair is the
  rule's.
- 28,409 L gate (was 28,423): a metal field gate at about 28,410-28,415 (360 lap 1,899.6 s): right.
- 28,578 L pier: the low rendered wall ends square at the track's mouth, no pier (360 lap 1,907.3 s): rightly gone.
- 29,520 L pier: the cream rendered walls with piers end before the lay-by (car rows after P105); at 29,505-29,520 the
  lay-by with bales and a sign, no pier (360 lap 1,947.3-1,947.9 s): rightly gone.
- 3,860 R: hedge start read again (above). 4,290 R: the hedge on its low wall ends at a pier at Maitland Terrace Lane's
  near corner, 113.65-113.7 s, as the row says; the station is the mouth (check noise). 4,250 L: the forecourt is
  open in all three films; the fence the check sees there (fence@2.1, in 0.40.12 too) is drawn by no film row: brief
  for the edge lane. 28,570 L: gable end read again (above). 29,450 L: the cream house stands at the pavement (360 lap
  1,945.3 s, a low rendered wall with a gate in front); the build draws it 3.9 m back (objects lane).

**Section proofs** (a = 895139d, b = this branch; film check of each against its own survey files):

| Section | track.obj | lone piers | gates | Film check edges | buildings |
| --- | --- | --- | --- | --- | --- |
| Union Mills 3.65-4.45 | vertex colours only (68 lines) | 0 -> 0 | 0 -> 0 | 90.1 -> 90.1 % | 100 -> 100 % |
| Ballaugh-Quarry Bends 27.85-29.70 | vertex colours only (156) | 0 -> 0 | 3 -> 3 (28,319 R timber, 28,409 L, 29,438 L) | 94.1 -> 94.4 % | 83.3 -> 83.3 % |
| Sulby 30.20-30.75 | colours, and the left verge's field, pavement and mouth meshes at 30.2-30.75 km (rows 1-5 m earlier); RaceSurface identical | 0 -> 0 | 0 -> 0 | 85.7 -> 85.7 % | 87.5 -> 100 % |
| Bungalow 49.30-50.05 | vertex colours only (84) | 0 -> 0 | 0 -> 0 | 86.2 -> 86.2 % | 33.3 -> 33.3 % |

The section builds show no lone pier at 30,47x R in either build: the lap must confirm the pair is gone.
`merge --dry-run` against the 0.40.13 junction list: 0 rows in all three files. The alignment check still flags
"junction 49625 R -72 m": that row is the station forecourt's access, locked with the Bungalow, not Sulby Glen Road.
