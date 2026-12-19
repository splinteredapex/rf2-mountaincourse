# Independent review of build v16f

Written 11 Dec 2026 by a review session (Fable 5.2; read-only, this file is its only output). Nothing was
built, run in the game, committed or pushed. `reference-files/` was not opened. Follows `review-v16e.md`.

**v16f has not been seen in the game.** Its install was still exporting at 09:11 (8,095 of 12,261 meshes, no
error line). No game run since 10 Dec 21:35: how v16f looks, starts, pits or runs is an **estimate**.

Read: `CLAUDE.md`; `build/lap` (`CHANGES.md`, gates, `.aiw`, `.scn`, `.gdb`, CSV logs, the start-area OBJs);
the build logs; the handoff, `docs/performance.md`, the findings (11 Dec); `git log 08d9ba9..b2c2927`; `pipeline/`,
`config/`. Reality: `docs/film-2025-harrison.md`, `film-2026-explained.md` (official onboards); no web page.

Words: **seen** = read in a file or log; **computed** = worked out here from the build's files (scripts not
kept); **estimate** = my judgement; **film** = as logged in `docs/film-*.md`. Start-area stations are from
station 0 (the timing line is at -150); a car is taken as 2.0 m wide and 4.6 m long.

## 1. Summary

1. **Pit entry is right on paper** (computed, 2.1). The AI pit path crosses both pit gates 2.00 m inside
   their inner ends (v16e: 1.0 m); nearest grid slot 5.73 m; racing lines 4.66 m or more. The wall, from
   -175, stops 0.15 m short of the gate's inner end: no way round `xpitin`.
2. **The pit exit has the gap the entry had** (computed). The wall ends at -10; `xpitout` is at +40: 50 m of
   lane open to the road, beside pit boxes 9 and 10. A driver who joins the road there never crosses
   `xpitout`. In v16e too; not caught by review-v16e.
3. **Garage spots are off the pit boxes and off the pit strip** (computed): 13.8 m from the centre line; the
   strip ends at 13.25 m. Spot 6 has a building 0.03 m from the car's side; spot 32 overlaps a stone wall
   by 0.3 m. With 32 cars, 32 of the 33 spots are used.
4. **The AIW's 3D distances are consistent** (computed, 2.2): chain 60,831.467 m = `lap_length`; scores within
   0.001 m; sector lengths within 0.03 m of the gates; reverb within 0.0005 by station.
5. **The crest cap in bends changes nothing where review-v16e asked for it** (computed, 2.2): 17,491, 20,306,
   21,256 and 36,467 keep the original v16e speeds (235, 241, 224, 209 km/h). Only Ballaugh Bridge slowed.
6. **The probe is well placed** (computed, 2.3): road centre at 25,800, 2.00 m up, open, no canopy for 150 m.
7. **Flag panels: 41, none in the pit, 33 on the outside of a bend** (computed, 2.4). Odd: Governor's Bridge
   in the mouth of the A2; Whitegates in a service-road mouth; two 284 m apart at the Creg. **Boards:** sides
   as the film, but Quarterbridge is 10 m long, Governor's left 8 m, the Creg's are at the road edge instead
   of up the bank, Braddan's is early, and Signpost has none.
8. **Budgets hold on paper; the rigs' 90 fps is more likely missed than met in Douglas** (estimate, 2.5):
   1,070,419 triangles, 1,143 objects (57 spare), 215 MB. Warm load should pass. Nothing measured since v12.

## 2. The five checks

### 2.1 Pit entry and exit

Seen: `track.yaml:133, 306`; `build_track.py:1163-1165`; `aiw.py:230-235, 354, 363`. Computed from
`track_gates.obj`, `centreline.csv`, the `.aiw` and the start-area OBJs.

| Check | v16e | v16f | Verdict |
| --- | --- | --- | --- |
| `xpitin`, `xpitout` stations | -180 and +50 | **-170 and +40**; inner end 6.35 m from the centre, 36.9 m long | as intended |
| AI pit path through each gate | 1.03 and 0.97 m in | **2.00 m in** at both; on the lane proper (8.35 m), not the diagonal | **closed** |
| Nearest grid slot to a pit gate | 5.19 m | 5.73 m (slot 3, station -173.5, left column) | right |
| Racing lines to a pit gate | 6.1, 4.6, 7.6 m | FASTEST 6.16, LEFT 4.66, RIGHT 7.66 (`xpitin`); 6.35, 4.85, 7.85 (`xpitout`); no crossing | right |
| AI escape corridor (`wp_dwidth`) | 7.25 m over the gate | 6.15 m from -215 to +85: 0.2 m short of the gates | **closed** |
| Pit wall against `xpitin` | began 20 m after it | drawn and collision wall -175 to -11, 5.9 to 6.2 m from the centre; 0.15 m slot to the gate | **closed** |
| Pit wall against `xpitout` | ended 60 m before it | **ends 50 m before it** | **open** |
| Pit path through `xfinish` | 25.9 m from its end | the same | right |

- **No spare at 2.00 m:** the lane's `wp_width` is 2.0 m, so its right edge is the gate's end. The wall keeps
  a car's centre at least 0.85 m inside `xpitin` (estimate). At `xpitout` nothing does.
- **The exit gap.** From -10 to +40 nothing but the pit surface lies between lane and road (computed).
  Estimate: a driver who turns right once the wall ends is on the course with no pit-out; Run 12 saw a
  "Speeding In Pitlane" stop-go on the open road. AI follow the path. **Fix:** `pit_wall.to_m: 45`.
- **Garage spots** (`aiw.py:354`: "inside the strip"). The strip is 9 m: gap 2.1, lane 4.0, boxes 2.9. The
  box centre is 11.8 m out and the spot 13.8 m, so the car reaches 14.8 m, 1.55 m onto the verge.
  `Buildings_243` and `CollSolid_243` stand at 14.83 m between -133 and -129 (spot 6); `Walls_001_stone_wall`
  at 14.47 to 15.3 m between 23 and 29 (spots 31, 32). Estimate: a car spawned against collision is thrown
  or damaged. **Fix:** widen the strip (`course.yaml:194 width_m` 9 to about 12.5), scenery 1 m clear of it.
- **`[AUX]` spots are now before `xpitin`**: stations -178 and -172 at 11.8 m (`aiw.py:363`), inside the
  plane's span. Harmless while `SafetyCarAvailable = 0` (estimate). Move them after it. A mapped bus-stop
  flag stands in the pit mouth (`signs.csv` 60,586 L; 10.5 m left, no collision).
- **Test:** one AI pit stop in a short race; then a practice session with 32 cars, leaving from the garage.

### 2.2 The AIW's 3D distances

Computed from the `.aiw` (12,158 lap waypoints, 45 pit, 86 grid and box stubs) and `track_gates.obj`.

| Check | Value | Verdict |
| --- | --- | --- |
| 3D length of the waypoint chain | 60,831.467 m; `lap_length=60831.467390` (2D 60,790.3) | exact |
| `wp_score` against running 3D distance | largest error 0.001 m; rising throughout; waypoint 0 = (2, lap - 0.05), as Loch Drummond (`aiw.py:441`) | right |
| `sector_1_length`, `sector_2_length` | 15,457.37 and 38,331.51; the chain crosses `xsector1`, `xsector2` at 15,457.40 and 38,331.53 | on the gates |
| Sector number in `wp_score` | changes at the first waypoint after each gate (3,090 and 7,663) and after the line | right |
| `xfinish` | on waypoint 0; crossed once by centre and racing line | right |
| `wp_reverb` against `sound_zones.csv` | by station: largest difference 0.0005 | **still matched** |
| Garage spots against pit boxes | 2.00 m sideways (spot 1), 6.3 m (spots 0, 2) | off the boxes; see 2.1 |
| `pathtime` | 1151.66 s on all four paths; the waypoint times sum to 1152.67, 1154.33, 1153.22 s | 1 s apart; still equal |
| `.gdb` `Length` | 60.792 KM (plan length) | cosmetic |

- **Crest cap in bends** (`track.yaml:64-66`, `aiw.py:120-122`). Against `out/backup/SnaefellMountain_Lap_
  v16e_orig.aiw` (cap 0.85 everywhere) only 49 waypoints differ by over 1 km/h, all 27,281 to 27,521 (up to
  4 km/h). Three of review-v16e's four crests have line radii of about 1,100 to 1,400 m (estimate, from
  0.32 to 0.40 g at 224 to 241 km/h), above the 800 m threshold; 36,467 is nearly straight. The comment at
  `:65` names them as covered. **Fix:** `crest_bend_radius_m: 1500`, or a list of stations for the 0.6 cap.

### 2.3 The probe at Bishopscourt

Seen: `.scn:37-60`, `rf2_files.py:438-450`, `track.yaml:335`. Computed from `centreline.csv`, `sound_zones.csv`.

- Position (-3732.17, 34.45, 7255.31) is the road centre at station 25,800.2 (road height 32.447), **2.00 m
  up**, in the axes the `.aiw` uses. The static reflection mapper has the same position.
- **Open ground:** class "open" from 25,700 to 25,875, canopy 0.0, side enclosure 0.05 to 0.06 (low hedges);
  a wall and trees from 25,900. Nearest dressed item: a telegraph pole 11 m on. No building, crowd, sign or
  junction within 60 m. 38 m above sea level, 34 m past the crest at 25,766.
- Estimate: a sound choice. Any one probe lights towns and glens as open country: check Glen Helen stills.

### 2.4 Flag panels and corner boards

Seen: `dressing_items.csv:2043-2083, 2109-2115`, `junctions.csv`, `dressing.py:517-563, 607-625`. Computed:
bend direction from `centreline.csv` over 80 m; board runs from the OBJ vertices. Film: `film-2025-harrison.md`
2b, 2c; `film-2026-explained.md:334`.

- **Count and spread:** 41 of 41; first 998 (Bray Hill), last 59,837; largest gap 3,100 m (43,055 to 46,155);
  none on the start straight; none in the pit rows. **Side:** 33 on the outside of a bend, 5 on straights,
  3 on the inside: Braddan Bridge 2,616 L, Snugborough 3,852 L, Black Dub 14,202 L (a slight bend).
  Drawn 1 m square, 2 to 3 m up; the film's is 1.0 by 1.3 m with its foot at 2.5 m.

| Panel | Where it stands | Verdict |
| --- | --- | --- |
| Governor's Bridge 59,837 L | 3 m inside the 21 m mouth of the trunk road (A2) at 59,844 L | **odd**: in a road mouth; move to the barrier line or the inside |
| Whitegates 38,846 R | 1 m inside the 7 m mouth of a service road at 38,848 R | **check**: a driveway mouth |
| Churchtown 35,501 L | 1.5 m before a track mouth at 35,504 L | tight; look |
| Creg-ny-Baa 55,444 L | outside, by the pub: between the back road (7.5 m) and a driveway (4.9 m), beside the TV tower, marshal post and enclosure; the film's panel is 284 m before it | one too many here (estimate); drop it |
| Mountain Box 46,155 R | film (low confidence): 46,170 **L**, on top of the bank | side differs |
| 290 m before the Creg, 55,160 R | as the film (medium confidence) | **agrees** |

- Mouths are nominal (`junctions.csv` station and width); the generator's own mask passed all four. Not used:
  the film's 43,690 L (low confidence, in the 3.1 km gap) and the pair on one post near Cruickshank's
  (`film-2026-explained.md:334`). None at Quarterbridge, Ballacraine, Ballaugh Bridge, Sulby Bridge,
  Parliament Square, the Hairpin, the Gooseneck or Signpost: the rule is even spacing, not marshal sectors.

| Boards | Built (computed) | Film | Verdict |
| --- | --- | --- | --- |
| Quarterbridge | red, R, 1,941 to 1,951: **10 m** | red, R and ahead, 0:46 to 0:49 | side right; short; nothing ahead |
| Braddan Bridge | blue, L, 2,607 to 2,643, inside of the left-hander | blue, L and ahead, 1:05 to 1:06 (left apex 1:04.0, the right 1:07.5) | side right; about 30 to 50 m early (estimate) |
| Ramsey Hairpin | red, R (outside), 74 triangles as v16e | round the outside | agrees |
| Gooseneck | black, 0.5 m high, R, 40,932 to 40,958 | low black blocks, 40,930 R | **agrees**; white tops not drawn |
| Creg-ny-Baa | black, R, 55,423 to 55,459, **0.3 to 0.5 m from the road edge**, 0.9 m high | banners on a fence up the inside bank | side right; should be set back and up |
| Governor's Bridge | blue, R 18 m, **L 8 m** | both sides, 17:05 to 17:13 | both sides; left still short |
| Signpost Corner | **none** (junction mouth; `CHANGES.md:13` says so) | low blocks R behind the kerb, 58,860 to 58,920 | missing |

- Boards have no collision (`objects.csv`): at the Creg a car on the kerb passes through them (estimate).
  Start: tower at station 0, 11.7 m right (150 m after the line; film 130 to 150): agrees. The Timekeepers'
  `measured` note still reads "just before the start line" (`landmarks.yaml:69`); only the comment changed.

### 2.5 Performance budget on the rigs

Seen: `build_v16f.log`, `draw_budget.csv`, the `.scn`, `docs/performance.md:12-16`, findings (11 Dec).

| Measure | v16f | Budget or mark | Verdict |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,070,419 triangles, 1,143 objects | 1.5 M, 1,200 | inside; 57 objects spare |
| Same view at Low, Medium, High | 1,013, 1,091, 1,138 objects | | detail buys 130 objects |
| Next worst | 890 at 41,000; 884 at 38,750; 809 at 59,000; 780 at 60,500 | | inside |
| Textures | 268 files, 215 MB | 256 MB | inside; one road shader would take it to about 250 |
| Shadow casters | 4,666 of 12,261 (3,944 solid, 538 texture, 184 shadow objects), to 500 m; 295 in the worst view | not in the budget | unmeasured |
| Warm scene load | 11 to 12 s **seen** on v13 to v16a (12,728 to 13,487 meshes); v16f has 12,261 | under 20 s | should pass (estimate) |
| Cold load | 52 to 112 s seen | no mark | once per install, on every rig |

- **Rigs (RTX 3080, 5800X3D: the owner's word, to confirm).** The only measurement is v12 with 9 AI: worst
  minute 159 fps, main thread 7.7 ms at the 99th percentile. Estimate: a 5800X3D is 25 to 40 % slower a
  thread, so 9.6 to 10.8 ms of the 11.1 ms that 90 fps allows, before v13 to v16's shadows, crowds and 56 %
  more triangles. More likely than not under 90 fps in the first 5 km at Full, and on a grid of 32 (780
  objects plus the cars; never measured). **The 1.7 factor** fits a GPU-bound frame (estimate); CPU-bound it
  is nearer 1.4 to 1.5, so 150 fps here is a safe mark. If the rigs' screens are 1080p the CPU decides alone.
- **Track detail will not rescue a rig:** Low still draws 1,013 objects. The findings' cut order is right.
- **Load on the rigs is unmeasured in the form they will run:** an `.rfcmp`, not ModDev's loose files; none
  exists. Estimate from the CPU alone: 15 to 17 s warm. Each rig needs one cold load after every install.

## 3. Review-v16e findings: closed, partly, open

| v16e finding | Status in v16f | Evidence |
| --- | --- | --- |
| Pit path 1.0 m inside each gate; 20 m open behind `xpitin`; escape corridor over the gate (plan 2) | **closed on paper** | 2.1 |
| Crest cap at four crests with side load (plan 4) | **open**: cap added, no effect there | 2.2 |
| Boards on the wrong side or short (plan 5) | **partly**: sides right at 6 corners; 2 short, Creg at the edge, Braddan early, Signpost none | 2.4 |
| Flag panels absent from the first 4.8 km; Creg panel | **closed**; four odd places | 2.4 |
| Second start structure; Timekeepers' box note | **closed** (size estimated); note **partly**: comment only | `landmarks.csv:73`; `landmarks.yaml:62, 69` |
| `lap_length` not 3D; garage on pit box | **closed**; garage spots now off the strip | 2.2, 2.1 |
| Four equal `pathtime`s | open | 2.2 |
| Probe beside the Grandstand | **closed** | 2.3 |
| sRGB road: effect, step at material joins; overlay undecided | open, unseen; switch documented | findings, "One road shader" |
| Nothing measured since v12; no timed sector seen | **open, and worse: six unseen builds** | handoff |
| Load-time pass mark | **closed**: agreed, tool written, 11 to 12 s seen on older builds | `performance.md:16` |
| Stale handoff section; `CHANGES.md` headed "installed" early | **closed**; the handoff's top still says v16e is installed | `handoff.md:5, 45`; `CHANGES.md:1` |
| Greeba bulge, widths and kinks as data, heather, PBR items, Real Road, `.rfcmp` | open | unchanged files |

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the course.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | Last measurement v12, 9 AI. Rigs' CPU leaves under 1.5 ms at the v12 worst case; grid of 32 never measured; no `.rfcmp`; rig screens and 3080 memory unconfirmed | 2.5 |
| 2 | **Start, timing and pits unproven** | No sector or lap time seen on the moved line. Pit exit open for 50 m; three garage spots against collision; no AI pit stop ever seen | 2.1 |
| 3 | **Look of the road and the light** | Green or pale road undiagnosed in the game; one PBR tarmac beside seven old-shader ones; new probe unseen; no wet road or Real Road | review-v16e 2.2 |
| 4 | **Road geometry confidence** | Widths by film majority; six kinks moved without imagery; 23 measured widths; Mountain profile unchecked | review-v16e |
| 5 | **AI pace and safety** | Four crests at 224 to 241 km/h on 26 to 34 % of the car's weight; whether the game follows the file's speeds is unknown | 2.2 |
| 6 | **Era dressing accuracy** | Signpost blocks missing; three board runs short or misplaced; panels by even spacing, two in road mouths; "MD's", Fan Park, blue pad missing | 2.4 |
| 7 | **Placement between anchors, buildings, vegetation, bumps** | Unchanged from review-v16a ranks 8 to 10 | review-v16a |
| 8 | **File hygiene, packaging, docs** | Equal path times; `.gdb` length in plan; Timekeepers' note; handoff names v16e; `[AUX]` before the gate; no `.rfcmp` | 2.1, 2.2 |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive v16f and measure | `TestBed.exe`, `docs/windows-findings.md` | Handoff test list, in order; add: fps on the grid with 31 AI; practice with 32 cars leaving the garage; one AI pit stop | A table in the findings; `point=` lines; pit-in and pit-out in the trace | S | none |
| 2 | Close the pit exit; garage and `[AUX]` spots on the strip | `track.yaml:306` (`to_m: 45`), `course.yaml:194` (`width_m`), `aiw.py:354, 363`, `scenery.py` | Wall to beyond `xpitout`; strip about 12.5 m with scenery 1 m clear; `[AUX]` after `xpitin`; move the bus-stop flag | No solid within 1 m of any spot's car; no path from lane to road before `xpitout` | S | none |
| 3 | A rig profile for 0 to 5 km, measured | `track.yaml` (`performance`), `rf2_files.py` | The findings' cut order, one step at a time; aim under 1,000 objects at 2,000 m and Low under 850; confirm the rigs' screens | fps from item 1 repeated; `draw_budget.csv` | M | lowers |
| 4 | Crest cap where it was meant | `track.yaml:66` or a station list, `aiw.py:120` | Radius 1,500 m, or name 17,491, 20,306, 21,256, 36,467; check Glencrutchery Road is unchanged | `ai_line.csv`: the four back near 213, 219, 201, 179 km/h; Ago's Leap, Crosby as now | S | none |
| 5 | Boards and panels by place | `dressing.yaml:89-126`, `dressing.py:517-563, 625` | Per corner `station_m`, `setback_m`; allow runs across closed side-road mouths (Signpost, Quarterbridge, Governor's left); Creg up the bank; panels: `seen` 46,170 L, drop the Creg L one, keep out of mouths, weight to marshal sectors | `dressing_items.csv`; run lengths printed per corner | S | none |
| 6 | One road shader | `materials.yaml` (`pbr.road.materials`) | After the sRGB A/B, as the findings describe; halve or share albedo first | No step at material joins; textures under 256 MB | M | small: measure |
| 7 | Package and time it | MAS2, ModMgr | Build the `.rfcmp`; load it outside ModDev, cold and warm | Warm scene load under 20 s from the package | M | none |
| 8 | Width, kinks, crest heights as data; file hygiene | as review-v16e plan 7 to 9 | Unchanged; add per-path `pathtime`, the Timekeepers' note, the handoff's build line | As review-v16e | M | none |

**Order.** 1 first: nothing else can be judged without it. 2 and 4 before a customer leaves the pits; 3 as
soon as item 1 gives a number; 5 on the next scenery build. **Not next:** a seventh unseen build. v16a to
v16f stack six sets of changes on an unproven start, road material and frame rate.
