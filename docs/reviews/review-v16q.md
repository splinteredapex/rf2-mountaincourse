# Independent review of build v16q

Written 11 Dec 2026, late evening, by a review session (Fable 5.2; read-only, this file is its only output).
Nothing was built, exported, rendered, run in the game, committed or pushed (Chris was driving on this PC).
Follows `review-v16p.md`.

v16q = v16p + road paint from the continuous paint survey of the 2023 film + a fix for the v16p flag crash.

Read: `CLAUDE.md`, `build/lap/CHANGES.md`, `docs/handoff.md`, `review-v16p.md`, `docs/paint-survey.md`,
`docs/reviews/road-paint-review.md`, `pipeline/markings.py`, `pipeline/restation.py`, the flag code in
`windows/export_gmt.py`, `data/road_paint_survey.csv` (1,377 rows), `data/road_markings.csv`,
`out/logs/build_v16q.log`, `out/logs/export_v16q.log`, `build/lap` (equal to `out/backup/build_lap_v16q` apart
from `CHANGES.md`), the installed folder and the three game traces of 11 Dec in `ModDev/UserData/Log`.

Words: **seen** = read in a file, a log, a trace or a film frame; **computed** = worked out here from the build's
files with throw-away scripts (not kept); **estimate** = my judgement. Stations are metres along the lap.

How the paint was checked (computed): all 289,586 paint triangles (`Markings_*` objects in `scenery_s01..13.obj`;
the paint is not in `track_s*.obj`, because `markings.collide` is false) were projected onto the centreline and
drawn on a grid of 0.5 m by 0.05 m. That grid was compared with every survey row over the whole lap, and with
2023 film frames at 21 places. Frame labels are the first-pass stations; a frame was matched to a survey row
through the row's `prelim_from_m`.

Sources credited: 2023 travelling-marshal onboard (frames in `work/`, never committed); map data OpenStreetMap
(ODbL) and Overture Maps.

## 1. Summary, most important first

1. **The flag fix, as exported, did not load** (seen). The first v16q launch (trace 21:01) stopped with the same
   "Error initializing scene file" as v16p. At 21:02, 48 extra frame files with four-digit names
   (`flag_anim0000..0011.dds`, and the same for `b`, `c`, `d`) appeared in the installed `MAPs` folder, and the
   21:03 launch loaded. Nothing in the repo makes those files. A clean install or a fresh PC will crash again.
   Section 4.
2. **v16q has been loaded and driven** (seen, trace 21:03). First load, building the collision cache: 96 s from
   scene start to 100 %, 131 s to the car on track. `.cbash` 74.5 MB. AI cars were moving. The handoff still says
   no game run since 10 Dec. A warm load has not been timed (pass mark: under 20 s). Section 5.
3. **The paint matches the survey over nearly all of the lap** (computed). Centre line type agrees on 99.4 % of
   the surveyed length; edge lines on 97 % per side; all 51 double-white rows have the right type and the solid
   line on the side the survey gives. Of 21 places compared with a frame, 13 match, 5 match in part and 3 are wrong.
   Section 2.
4. **The last 850 m is drawn about 40 m late, and Governor's dip has rule paint** (computed; bug). The generator
   moves survey stations with the old-trace-to-new-trace table. The survey is already in new stations. From the
   dip to the finish every row is shifted +45.5 m, and rows that start or end inside the dip are dropped. The dip
   gets warning dashes down a single lane the film shows with no centre line, and no left edge line. Section 3.1.
5. **About 4.0 km of the 9.9 km of surveyed painted kerb is not drawn** (computed; bug). Kerbs are still cut by
   the old mouth mask, which also marks parallel roads and footways. On the right, 3.4 of 5.2 km is missing. The
   build log reports 12.6 km because it counts before the mask. Section 3.2.
6. **Smaller mapping faults** (seen in code, computed in the build): zig-zag rows are not read, so Kirk Michael's
   two zebras get a hatched island from the old log; the SLOW on Glencrutchery Road and the STOP at Parliament
   Square are not drawn; both yellow boxes sit in the oncoming lane of the course, where the survey places them
   off it; the Signpost disc sits 13 m late on top of the hatching; 11 give-way lines are 15 to 51 m long.
   Section 3.3.
7. **Budget unchanged and inside** (seen): 1,205,801 triangles and 1,155 objects at 2.0 km. Export clean: 13,022
   meshes, 125 materials, no error line. Section 5.

## 2. Paint against the survey and the film

### 2.1 Whole lap against the survey (computed)

| Marking | Survey | Built | Agreement |
| --- | --- | --- | --- |
| Centre: lane dashes | 43.97 km | 45.3 km | Type agrees on 99.4 % of 60.3 km surveyed. Mismatches over 25 m: Governor's dip 289 m (3.1), two zig-zag stretches 71 m (3.3) |
| Centre: warning dashes | 9.27 km | 9.9 km | as above |
| Double solid | 2.57 km | 2.4 km | 20 rows, all built double |
| Solid left, broken right | 1.06 km | 0.95 km | 12 rows; 11 right, 1 lost in the post-dip shift (60,085 to 60,125) |
| Broken left, solid right | 1.01 km | 0.90 km | 13 rows, all right |
| Edge line, left | solid 31.95, broken 8.10, none 17.23 km | same on 31.41, 7.47, 16.57 km | 96.8 % (before the dip) |
| Edge line, right | solid 28.64, broken 10.48, none 15.39 km | same on 28.13, 9.95, 14.78 km | 97.0 % (before the dip) |
| Yellow lines, left | double 3.20 km, single 0.06 | double 3.08, single 0.06 | gaps only at public mouths (by design) |
| Yellow lines, right | double 2.68 km, single 0.10 | double 2.60, single 0.10 | school zig-zag (31 m) not drawn |
| Painted kerb, left | 4.68 km | 5.23 km, of which 1.1 km from the old film log | 0.55 km of the survey not drawn |
| Painted kerb, right | 5.21 km | 2.04 km | **3.43 km of the survey not drawn** |

The differences in the double-white lengths are the 3 to 6 m at each end of a row, where my window straddles
two types. They are not faults.

Placement (computed, estimate for the cause): before the dip, a marking is drawn 2 to 4 m before its survey
station. The generator matches survey stations to the map station of each mesh row; the roadside survey code
matches them to the built station, and the two differ by 1.8 to 4.2 m. This is small against the survey's own
+/- 10 to 20 m. After the dip the error is about 39 m (3.1).

### 2.2 Twenty-one places against the 2023 film

"Frame" is what the frame shows (seen). "Build" is the paint grid at the survey's station (computed).

| # | Place, station | Frame | Build | Verdict |
| --- | --- | --- | --- | --- |
| 1 | Bray Hill foot, 1,650 | L: bold white dashes for about 40 m. R: double yellow | R double yellow. L: no edge, and a double dashed line 51 m long along the kerb (1,653 to 1,703) | R match. **L wrong**: an over-long give-way where the frame has edge dashes |
| 2 | Quarterbridge approach, 1,940 | Two approach lanes, hatched splitter, give-way triangle, R double yellow with white dashes inside | Hatch 1,950 to 1,969, give-way across the left half at 1,971, R double yellow to 1,971 | Match |
| 3 | Quarterbridge, 1,990 | Give-way dashes and triangle on the left entry; white roundabout disc; bold dashes on the right | Give-way L 1,990 to 1,996 (survey 1,993); zebra 2,013 to 2,015 (survey 2,012 to 2,016); R broken edge. No disc | Match, **disc missing** (the survey's `other` row is not read) |
| 4 | Union Mills, 3,450 to 3,500 | Centre long dashes; R bold dashes; L no line | Centre warning dashes; R broken; L none | Match |
| 5 | Union Mills island, 3,506 to 3,597 | Solid-bordered island ahead | Hatched island 1.6 m wide, give-way R 3,558 to 3,564 (survey 3,561) | Match in kind; width estimated. The right-turn arrow is drawn in the oncoming lane pointing against the lap (3.3) |
| 6 | Crosby crossing, 7,520 | L: black and white kerb, wide white line; zig-zags on the centre and right edge | Zig-zags on both edges 7,544 to 7,560, single yellow L, give-ways. **No painted kerb. Lane dashes run through** where the frame has a centre zig-zag | Partly. Kerb and centre zig-zag missing |
| 7 | Ballacraine, 12,265 | Course turns right; long solid line at the right | No centre line 12,251 to 12,288; give-way and triangle across the right half at 12,290 | Matches the survey; the frame cannot confirm the give-way (estimate) |
| 8 | Laurel Bank to Glen Helen, 13,640 | Solid edge both sides; **black and white kerb on the right** | Solid edges both sides, no kerb | **Kerb missing** (survey row 13,587 to 14,172 R, med) |
| 9 | Cronk-y-Voddy, 17,480 | Two solid lines about 1.2 m apart with bars; solid edges | Hatched island 17,435 on, solid edges | Match. The survey's kerb R 17,416 to 17,618 is not visible in this frame (possible survey error; not drawn anyway) |
| 10 | Kirk Michael school, 22,885 | L: double yellow, black and white kerb. Centre zig-zag. R: yellow zig-zag with SCHOOL KEEP CLEAR | L double yellow; zebra 22,902 to 22,904 with edge zig-zags; **a hatched island on the centre 22,878 to 22,924**; no kerb; no yellow zig-zag or words | **Centre wrong**, kerb and school marking missing |
| 11 | Kirk Michael exit, 23,915 | L: solid edge and black and white kerb by the forecourt. R: none. A pale band across the road ahead | L solid, R none, lane dashes, buff band 23,942 to 23,967 | Match. The kerb here is not in the survey (survey miss) |
| 12 | Ballaugh Bridge, 27,495 | L: black and white kerb, white railings | Kerb L 27,478 to 27,502; give-way L 27,510 to 27,524; stop line R 27,512 to 27,518 (survey 27,514) | Match |
| 13 | Sulby crossroads, 30,920 | Thick stop lines across both side roads, STOP in each | Stop line L 30,934 to 30,940, R 30,938 to 30,946 | Match. STOP words not drawn (side-road mesh; known) |
| 14 | Ramsey, Lezayre Road, 37,290 | Short green patch at a mouth on the left; bold white dashes beside it; lane dashes | Green 1.5 m wide with a solid white line, 37,236 to 37,292; lane dashes | Match in kind. Three patches, 126 m, as the survey. The boundary looks broken in the frame, solid in the build (estimate) |
| 15 | Parliament Square, 38,185 | Lane line left of the bike; black and white kerb right; signals | Double yellows; arrow in the right lane pointing at the rider (38,210); **no STOP** | Partly. STOP lost (3.3); kerb R 38,138 to 38,158 not drawn |
| 16 | Waterworks, 39,830 | Two solid centre lines; black and white kerb left; solid edge right | Double solid 39,787 to 40,092; kerb L (old film log); solid R | Match |
| 17 | Bungalow, 49,570 to 49,600 | L: black and white kerb, solid edge; long centre dashes | Kerb L, warning dashes, double solid from 49,591, stop line across the left lane at 49,598 (survey 49,597) | Match. The yellow box is drawn across the right lane of the course; the survey says it is on the side entry (3.3) |
| 18 | Verandah, 52,600 | Pair: solid on the left, dashes on the right; solid edges | Solid left, broken right 52,465 to 52,622 | Match |
| 19 | Kate's Cottage, 54,280 | Two fresh solid lines; solid left edge | Double solid 54,250 to 54,552 | Match |
| 20 | Signpost, 58,895 | White disc with arrows; give-way on the left entry; **black and white kerb right** | Give-way L 58,904 to 58,908; disc at 58,917 to 58,921 on top of the hatching that starts at 58,911; no kerb | Partly. Disc 13 m late (old log, not the survey's 58,903); kerb missing |
| 21 | Governor's dip, 59,930 | Single narrow lane, **no centre line**, solid edge both sides | **Warning dashes on the centre**, R solid, **no left edge** | **Wrong** (3.1) |

Nothing was found off the road: no paint lies more than 8 m from the centreline (computed). Heights were not
checked here; the lift is one value, 8 mm (seen in the config).

Overlaps in one plane (computed; flicker in the game is an estimate): all paint sits at the same 8 mm. The white
edge line lies inside the green cycle lane and inside the buff band; give-way dashes lie over broken edge lines
that run across mouths; the Signpost disc lies over the hatching. Where two paint objects share a plane the game
may flicker between them. Worth a look at 23,942 and 37,240.

## 3. The survey-to-generator mapping (`pipeline/markings.py`)

### 3.1 Survey stations are moved with the wrong table (bug; seen in code, computed)

`Paint.rows()` passes every station through `to_new`, the table from the old trace (`data/centreline_v1.csv`,
60,753.6 m, no dip) to the present line (60,798.9 m). That is right for `road_markings.csv`, which is keyed to
the old trace. The paint survey is keyed to the present build: its give-way rows are snapped to
`build/lap/junctions.csv` (for example 60,351 R, First Avenue), and it runs to 60,780. `scenery.py` reads the
sister file `roadside_survey.csv` without `to_new`.

What `to_new` does to a survey station (computed by running `restation.py`):

| Survey station | Result |
| --- | --- |
| 0 to 59,860 | unchanged |
| 59,872 to 59,945 | no value: the row is dropped |
| 59,950 to 60,755 | +45.5 m |
| 60,756 on | no value: the row is dropped |

Effect in the build (computed):

- Rows dropped: centre "none" 59,891 to 60,085 (high), left edge "solid" 59,891 to 60,085 (high), the
  Governor's island kerb 59,840 to 59,886, and every row ending at 60,780. The dip falls back to the bend rule.
- Everything on Glencrutchery Road is late: zig-zags built at 60,518 (survey 60,479), signal stop line 60,527
  (60,488), bus bay 60,520 (60,481), yellow box 60,562 (60,523), right edge line 60,476 to 60,514 (60,432 to
  60,468). The stop line no longer lines up with the signal heads from `placements.csv` (estimate).
- The seen give-ways at 60,259 R and 60,351 R no longer fall within 25 m of their mouths, so those mouths are
  drawn by rule and a stray 7 m give-way can be drawn 45 m on.

This is the start and finish straight, the stretch every session begins and ends on.

Fix: do not restation rows with `_src == 1`. Match them to the built station (`sc.st`), as `scenery.py` does.

### 3.2 Painted kerbs are cut by the old mouth mask (bug; seen in code, computed)

The v16q change freed edge lines and yellows from `sc.mouth` (any mapped way within 9 m of the road edge, parallel
footways and roads too; `scenery.py` notes it "blocked 24 of 49 km on the right"). Kerb paint still uses it
(`free`, lines 524 to 530). Drawn: 5.23 km left, 2.04 km right (the black blocks total 536 m2, which is 7.2 km of
kerb). The log's `kerb_paint_m: 12557` counts the array before the mask.

Longest surveyed kerbs not drawn, right side: 13,587 to 14,171 (seen in the frame), 7,142 to 7,358, 9,876 to
10,081, 17,416 to 17,618, 8,622 to 8,787, 18,931 to 19,079, 9,249 to 9,389, 19,976 to 20,119, 18,341 to 18,480,
58,881 to 58,923 (Signpost, seen in the frame). Left side: 0 to 150 (pit side), 59,565 to 59,656, 7,511 to 7,558
(Crosby, seen in the frame), 59,450 to 59,496, 59,841 to 59,885, 27,569 to 27,608.

Also: the survey cannot remove an old-log kerb. 1.1 km left and 0.26 km right of drawn kerb comes from
`road_markings.csv` where the survey has no kerb row. One of those was checked and is right (39,830 L).

Fix: use the same test as edge lines (`~pub` where the survey saw the kerb), and report drawn metres.

### 3.3 Rows dropped or misread (seen in code; counts computed by running `survey_marking` over the file)

| Rows | What happens | Effect |
| --- | --- | --- |
| `centre` = `zigzag` (4), `edge` = `zigzag` (4), `yellow` = `zigzag` (1) | Value not in the tables, so the row is ignored and the old log or the rule shows through | Kirk Michael 22,878 to 22,923 and 23,386 to 23,445: a hatched island from `road_markings.csv` (22,850 to 23,050) is drawn through both zebras. The yellow school zig-zag is missing |
| `word` with an empty value (6) | `survey_marking` returns nothing for an empty value before the code that reads the word from the notes can run | SLOW in the oncoming lane at 60,196 (high) is not drawn. The road-paint review lists it as drawn |
| `word` STOP at 38,208 (high) | A point row is widened to one mesh step on map stations; here the rows fall at 38,207.98 and 38,209.01, so no row matches and the item vanishes | Parliament Square STOP not drawn. No other row is lost this way in v16q, but any point row can be |
| `box` = `yellow_box`, side `C` (2) | The code takes any side other than `L` as the right lane, and draws 10 m | Both boxes cover the oncoming lane of the course. The survey says "on the right-side entry, not across the course lane" (49,603) and "left of the course" (60,508) |
| `hatch` on side `L` or `R` (7: chevrons and ghost islands) | Only side `C` is read | Start-area chevrons 10 to 110 R, 2,680 to 2,750 L, 2,802 to 2,823 R, 38,938 to 38,957 R and others not drawn |
| `arrow` on side `R` (5), turn arrows (5) | Side `R` is taken as the oncoming lane and the arrow is turned round; every arrow is straight | 3,556: the right-turn arrow in the island is drawn in the oncoming lane, pointing back. All 21 deflection arrows point with the lap, right of the centre |
| `other` (38), `race` start line, pit-lane line, `bay` parking, `studs`, `surface` patch | Not read | Roundabout discs (1,992 and 58,903), cycle symbol, yellow race crosses. Mostly listed as open in the road-paint review |
| `crossing` zig-zags | Always 16 m on each edge, centred on the row; never on the centre line | The stop line ends up at the far end of the zig-zags; frames show centre zig-zags at Crosby and Kirk Michael |
| Low-confidence rows | Low arrows and low yellows are drawn; low signal lines and bays are not; low "none" is ignored | Inconsistent, small |

Side-road give-ways (computed from the grid): 133 double dashed lines found, median 8 m. Eleven are 15 to 51 m
long: 1,653 to 1,703 L (51 m), 39,425 to 39,462 L (38 m), 38,917 to 38,949 R (32 m), 32,520 to 32,545 R,
59,991 to 60,015 L, 12,248 to 12,272 L, 27,510 to 27,532 L, 59,846 to 59,867 L and three more. The cause is
`mouth_gw`, which marks every public road within 9 m of the edge, so a road running alongside counts as one long
mouth. The roadside survey already switched to `junctions()` for this reason.

Mini-roundabouts still come from the old roadside log (2,700 and 58,916). The survey has them at 1,992 and
58,903.

Not reported by the build: the share of paint by confidence. 39 of 116 warning-dash rows and 100 of 125
"no line" mouths are low.

## 4. The flag fix

| Time, 11 Dec | Trace | Result (seen) |
| --- | --- | --- |
| 20:06 | v16p | "CUBE error loading scene file ... Error initializing scene file" at 100 s |
| 21:01 | v16q as exported | the same error at 50 s |
| 21:02 | | 48 files `flag_anim0000..0011.dds`, `flag_animb0000..`, `c`, `d` written to the installed `MAPs` |
| 21:03 | v16q with those files | loads; AI on track |

What this shows (seen and estimate):

- The export did what the commit says: `flag_anim_p1..p3` point at `flag_animb00.dds`, `c00`, `d00` and play
  frames 0 to 11 (export log lines 87,860 to 87,866). That was not enough.
- The game builds a frame's file name from the texture's name plus a two-digit frame number: `flag_anim00` +
  `00` = `flag_anim0000.dds`. That is the name in the v16p error. So the v16p crash was probably never about the
  rotated sequence; it was the file naming (estimate).
- The four-digit files are not made by anything in the repo (seen: no such code in `windows/` or `pipeline/`;
  the last commit to `export_gmt.py` is 20:09; nothing in the findings). `build_mod.py` does not empty `MAPs`, so
  this PC keeps working. A clean ModDev, another PC, or a package built from `build/lap` will not.
- The 48 extra files are copies: about 34 MB (0.7 MB each). The two-digit files may now be unused (estimate).

Not checked: whether the flags move in the game, and whether the four phases are out of step.

Fix: name the base texture without digits (for example `flag_anima.dds`) and write the frames as
`flag_anima00..11.dds`, or keep the names and write the four-digit copies in the exporter. Record which works in
`docs/windows-findings.md`. Then try the single-set, rotated-sequence version again: it may load once the names
are right, and it saves 36 files.

## 5. Budgets, export health, the first run

| | v16p | v16q | Budget |
| --- | --- | --- | --- |
| Worst 180-degree view, triangles | 1,201,980 | 1,205,801 at 2.0 km | 1.5 M |
| Worst view, objects | 1,155 | 1,155 at 2.0 km | 1,200 |
| Lap triangles | 10,602,687 | 10,705,064 | |
| Meshes | 12,981 | 13,022 | |
| Paint triangles | 187,065 | 289,586 in 330 objects | |
| Textures | 273 MB | 274.8 MB (297 DDS) | 1 GB |
| Collision | 1,287,682 triangles | the same; `.cbash` 74.5 MB measured | |
| Installed | 3.2 GB | 3.3 GB; 13,022 GMTs; 390 files in `MAPs` | |

- Export (seen): pre-flight line first; no line with error, traceback or "NOT SET"; "GMT done: 13022 meshes, 125
  materials"; installed GMT count equal. The paint in the worst view is 7,409 triangles; the object count did not
  move, so the v16p worry about paint objects at 2 km did not come true.
- `road_paint.triangles` in the log is 289,442; the meshes hold 289,586 (the count is taken before the last
  items). Trivial.
- First run (seen, trace 21:03): scene load starts at 7.5 s; 100 % at 103.8 s; "Entering DYN" at 138.8 s. The
  collision cache and the shadow file were written during it (`.cbash` 21:04, `.rrshd` 21:05), so this is a cold
  figure. Still logged: "No pit box waypoints found", `STARTGLOW` not found.
- Film coverage (seen, build log): unchanged from v16p. Left: film 82.1 %, map 4.8 %, no bare run over 100 m.
  Right: film 82.9 %, map 3.6 %, one bare run (133 m at 43.2 km; fixed in v16r's code).
- Paint coverage (seen, build log): centre 98.1 % survey, 1.4 % old log, 0.5 % rule; edges 93 % survey, 1 % old
  log, 6 % rule or none.

## 6. Still open from review-v16p

v16q changed only paint and flags, so the rest stands as written there.

| review-v16p item | State in v16q |
| --- | --- |
| 1. Not driven | **Closed in part**: loaded and driven at 21:03. No findings section yet; warm load, frame rate and the check list not recorded |
| 2. Sod banks as mossy stone walls; stone as crazy paving | Open |
| 3. Mountain fence missing 43,180 to 43,500 R | Open in v16q; code fix committed for v16r |
| 4. Estimated cells inside "film 82 %"; 200 shifted survey rows | Coverage report open; rows repaired in v16r's code |
| 5. Frame check sheet in every build | Open (this review did it by hand for paint) |
| 6. Crowd in front of fences, inside banks, hidden at Glen Helen; split cards | Open |
| 7. Survey buildings, signs, lamps, poles unused | Open |
| 8. Headroom at 2 km | 45 objects spare, unchanged |
| 9. Rim gaps (39 probes), trunks at the road edge, water as dusty gravel | Open |
| 10. Gates 1.0 m out, counted twice; notes | Open |
| Painted kerb at Crosby 7,550 L, Ballaugh kerb | Ballaugh drawn; Crosby still missing (3.2) |

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the course possible, at
pass/fail frame rate and load time.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Load time and frame rate unproven** | One cold load: 131 s to the track. No warm load, no frame rate, nothing written down from the first drive since v12 | 5 |
| 2 | **The build does not reproduce** | The flags load only with 48 hand-made files in ModDev. A fresh install crashes at the scene | 4 |
| 3 | **Banks and walls look wrong** | Sod banks as upright mossy stone; walls as crazy paving. Tens of kilometres | review-v16p 3.2 |
| 4 | **Edges match the data, not the frame** | Villages and barrier stretches differ from the frame; estimated edges counted as film | review-v16p 3.3, 7 |
| 5 | **Road paint: the last faults** | Finish straight 40 m late and the dip by rule; 4 km of kerb missing; zig-zags, two words, boxes, discs; long give-ways; lane or warning dashes low on a third of warning rows | 2, 3 |
| 6 | **Buildings, signs, lamps, poles from the films** | Surveyed and unused | review-v16p 3.5 |
| 7 | **Crowd placement and cards** | In front of fences, inside banks, hidden behind banks | review-v16p 4 |
| 8 | **Road shape and AI pace** | Three slow stretches; Ballagarey; AI 10 % off | flow-check |
| 9 | **Leaving the road** | Rim gaps, verge steps, water, trunks | review-v16p 6 |
| 10 | **Pits, lights, notes** | "No pit box waypoints", `STARTGLOW`; handoff out of date; kerb figure in the notes overstated | 5 |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Make the flag fix part of the export | `windows/export_gmt.py`, `docs/windows-findings.md` | Write frames under the name the game asks for (base name + two digits). Test on a `MAPs` folder emptied of flag files. Then retry one frame set with a rotated sequence | Scene loads from a clean install; trace free of scene errors; flags move, neighbours out of step | S | lowers (fewer files) |
| 2 | Write up the 21:03 run and time a warm load | `docs/windows-findings.md`, `docs/handoff.md` | Record 96 s and 131 s cold, `.cbash` 74.5 MB. Time the second load. Frame rate at 2 km, Glen Helen, Ballaugh, Ramsey. Correct the handoff | A "Run" section with figures | S | none |
| 3 | Stop restationing the paint survey | `pipeline/markings.py` (`rows`) | Survey rows: no `to_new`; match on `sc.st`. Give point rows the nearest mesh row instead of a one-step window | Zig-zags at 60,470 to 60,488; no centre line and a solid left edge in the dip; STOP at 38,208 in `road_paint_items.csv` | S | none |
| 4 | Free the kerbs from the mouth mask | `pipeline/markings.py` | Same rule as edge lines where the survey saw the kerb; report drawn metres | Kerb drawn at 13,640 R, 7,520 L, 58,900 R; drawn length within 5 % of the survey | S | about +15,000 triangles lap-wide |
| 5 | Read the rows now dropped | `pipeline/markings.py` | `zigzag` on centre and edge (and stop the old-log hatch there); words with an empty value; yellow box by its notes or not at all when off the course; hatch on `L` and `R`; discs from the survey's `other` rows instead of the old log; arrow side and turn shape | Kirk Michael 22,880 against the frame; counts of rows read and dropped in the build log, by kind | M | none |
| 6 | Shorten the give-ways | `pipeline/markings.py`, `pipeline/scenery.py` | Take mouths from `junctions()` (station and `mouth_m`), not `mouth_gw` | No give-way longer than its `mouth_m` plus 2 m | S | none |
| 7 | Layer the paint | `pipeline/markings.py`, `config/track.yaml` | Coloured surfacing 2 mm below lines; one item wins where two overlap | No two paint objects in one plane (script); look at 23,942 and 37,240 in the game | S | none |
| 8 | Second film for the doubtful dashes | `data/road_paint_survey.csv` | Harrison 2025 pass over the low and med warning-dash rows and the low "no line" mouths; report paint by confidence in the build | Low share of warning rows under 10 % | M | none |
| 9 | Then review-v16p's plan | as there | Items 2 (banks), 4 and 5 (coverage honesty, frame sheet), 6 (crowd), 7 (survey buildings and furniture), 9 (collision) | as there | M | as there |

**Order.** 1 and 2 first: without 1 the next install breaks, and 2 is the first real load figure the project has.
Then 3 and 4 together: two small fixes that put right the stretch every lap starts and ends on and 4 km of kerb.
Then 5 to 7 in one pass through `markings.py`. Then back to banks and edges (review-v16p), which remain the
largest thing a regular will see as wrong.
**Not next:** more paint detail (cat's eyes, worn paint, side-road words) before 3 to 6 are in and a warm load
time exists.
