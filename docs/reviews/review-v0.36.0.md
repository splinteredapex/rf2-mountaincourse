# Review of full-lap 0.36.0 (17 Dec 2026)

Written 17 Dec 2026 by a review session (Opus), read-only apart from this file. Nothing was built, exported or
installed; rFactor 2 was not opened. Judged from `build/lap` in `.claude/worktrees/staging-0.36` (commit fd36fbc,
`git_dirty: false`), against `out/backup/build_lap_v0.35.1`. Work files: `out/review_0.36.0/` (not committed).

**Words.** **SEEN**: read in a file, measured in the build's meshes or tables with a throw-away script, or looked at in a
render or film frame (station, side, file given). **ESTIMATED**: my judgement. Stations are map stations unless marked.

**Sources.** Build files (`centreline.csv`, `track_s*.obj`, `scenery_s*.obj`, `draw_budget.csv`, `build_info.yaml`,
`out/logs/build_v0.36.0.log`); `data/road_profile.csv` (private), `data/measured_bump_shapes.csv`,
`data/crossfall_bends_20261216.csv`, `data/wall_tops.csv`, `data/roadside_survey.csv`; `out/film_check/v0.36.0` against
`v0.35.1`. Renders: `tools/render_offline.py build/lap <station> --triple --height 0.9` at lap stations 2,230, 9,830,
13,720, 14,060, 15,250, 36,860, 40,330, 47,840, 54,590, 55,360. Film frames cut with `tools/film_survey.py frame`, looked
at only: 2023 onboard (`video_2023`, Richard Quayle) at 2,240, 9,850, 13,720, 14,060, 15,280, 36,870, 40,340, 47,850,
54,600, 55,380; 2022 road-car slow lap (`video_car2022`) at 9,850, 13,720, 15,280, 36,870, 54,600, 55,380.

> **Note by the building session, 17 Dec, after the review: finding 1 (and 2.3's "x1.26", plan item 2) does not stand.**
> The profile holds each bump's long part (6 m smoothing) and the build adds only the short part, so the two together are
> *meant* to exceed the short part, which is what the review measured against. Checked against the whole road taken from the
> jolts of both lanes, same 8-30 m band: built/measured **0.94** (slope, median of the 26 places with r over 0.8; quartiles
> 0.79-1.02; median r 0.96). 18,725 x1.02, 42,400 x1.07, 49,648 x1.14; the one clear excess is 36,400 x1.38. Do not
> take the profile's content out: the bumps would come out too small. Same recording and car model, so this clears the
> double count, not the uncertainty in size. The other findings stand.

## 1. Verdict and top findings

**Verdict: fit for Chris's test drive. Nothing found blocks export.** The measured road is clean (no step, spike or kink
anywhere; verges and kerbs follow every new height and tilt to the centimetre), the banking leans the right way in all
25 bends, and the triangle budget holds (1,410,714 of 1.5 M). The stone walls stand at their surveyed heights. Two
things should be put right soon, neither of them blocking: the short bumps are built larger than measured, and the film
check's "stone walls read low" is a fault in the check, not in the walls.

1. **The short bumps are built about a quarter larger than measured, up to 1.7 times larger at the Bungalow tram crossing**
   (SEEN, section 2.3). The fused height profile already carries part of each bump's 8-30 m shape, in phase with it, and
   the build adds the full measured shape on top. Built against measured, band 8-30 m, median x1.26 over the 29; 49,648
   x1.74, 18,725 x1.61, 42,400 x1.59, 36,400 x1.56, 38,695 x2.23. The "92-102 %" in the findings measured built minus
   profile, so it could not see this.
2. **"Stone walls read low" is a film-check artefact** (SEEN, section 4.3). Stone-wall cells reading below their class
   went from 5 (0.35.1) to 116, at about 0.45-0.65 m. Measured in the mesh, the same walls stand 0.9-1.6 m above the road,
   within 0.15 m of 0.35.1 (36,880 L: check 0.60 m, mesh top 1.14 m above the road; 54,500 R: 0.61 against 1.47; 41,250 L:
   0.54 against 1.30). The 17 Dec foot fix in `tools/film_check.py` did not reach them; its own example, 36,830 L, is
   still in the list. Handoff Next item 7 ("about 110 walls that read lower than the film") is therefore a false lead.
3. **Built banking averages about 65 % of the measured figure across each bend** (SEEN, section 2.2). The ramps sit
   inside the bend at 0.15 %/m, so short bends never reach the figure: Barregarrow Bottom 3.0 of 4.9 %, 43,596 m 4.0 of
   7.8 %, the first Verandah bend 3.0 of 5.6 %. The figures are already the low end (body roll taken as nothing). Each bend's
   mean tilt is below the measured value in all 25 bends.
4. **Visible faults at three of the places the change notes ask Chris to check** (SEEN in renders against the 2023 frames).
   Laurel Bank 13,720 L: a sheer brown, flat cutting face fills the left screen, where the film shows a green fern bank with
   pale stones. Laurel Bank exit, the hillside ahead from 14,060: four flat-topped green boxes, some on bare trunks, stand on the
   field, the "tents" that `horizon.hedge_lines` was meant to remove. Greeba 9,830-9,856 L: the stone wall starts as a
   square block taller than the hedge before it; the frame shows the wall low under the hedge.
5. **Performance: the triangle head-room is down to 6 %, and the new triangles buy fill rate, not looks** (SEEN in
   `draw_budget.csv`; frame time ESTIMATED, section 3). At 2,250 m card_hull adds 139k (Trees +66k, TreesNear +36k,
   TreesFar +37k) and the stone copings 40k. The 13-14 km dip is fill-bound; card_hull alone should take its worst 500 m
   from 83 to roughly 85-90 fps on the test PC, short of the 110 floor.

**The short bumps, verdict** (section 2.3): the *places* are probably real; the *sizes* are not settled, and the build
makes them larger still. Keeping them on and provisional for one test drive is reasonable at these sizes (up to 48 mm
built). What would settle it is listed in 2.3.

## 2. The road surface as built

### 2.1 Steps, kinks, slopes (SEEN, `out/review_0.36.0/road.py`, `edges.py`)

- **No steps or spikes.** Over the whole centre line (1 m stations) the largest departure from a 5 m running mean is at
  Ballaugh Bridge, 27,497-27,500 m (27 mm, the filmed jump, as in 0.35.1: 28 mm). Nothing else stands out. The start-line
  loop closes (0.01 mm before snap).
- **Steepest grade** 14.3 % at 40,951 m (Gooseneck climb; 0.35.1 13.1 % there, 13.6 % at Bray Hill). Lap-wide height change
  0.35 m RMS, largest 1.53 m at 47,970 m, as the findings say.
- **Verges, kerbs and pavements follow the road.** Of 136,926 verge vertices that share a road-edge vertex, none differs
  from it by more than 2 cm except the 0.12 m kerb faces, banked bends included (82 kerb faces inside the bends, all
  0.12 m). Paint follows: the markings sit on the road mesh in the bends rendered (Creg-ny-Baa 55,360, Verandah 47,840).
- **Stone-wall feet against the ground.** Wall faces more than 5 cm above all ground within 1 m: 198 of 14,414 cells in
  0.36.0 against 195 in 0.35.1. Most are Governor's Bridge (59,850-59,900, carried) and walls on banks. The re-shaped road
  left no wall hanging. Tower Bends 40,350-40,400 m rose from 3 to 11 such cells (up to 1.65 m); worth one look.
- **The two line changes** are smooth: below Kate's, smallest local radius 118 m, the same largest curvature step as
  0.35.1 (0.0042 /m); Ginger Hall 63 m local, smoother than before (0.0030 against 0.0039 /m).
- **Vertical g** (`build_info.yaml`, at the AI's speed): Ballaugh -2.66 g (filmed, carried), then **Ago's Leap 1,284 m
  -1.30 g at 232 km/h**, now the lap's second-sharpest place. It is measured crest plus the 1,285 bump (21 mm), and it lies
  in the first 2 km, which the 16 Dec lap did not cover (it ran from 2,006 m): only the slower 13 Dec runs stand behind it.

### 2.2 Banking (SEEN, centre-line `tilt_pct` against `crossfall_bends_20261216.csv`)

All 25 `use` bends tilt into the turn; peak equals the measured figure in 20 and falls short in five short bends (above; 59,679 m 3.8 of 4.0 %). The
crown fades to 0 as the tilt grows, so the whole road is one plane at the apex (9,080 m: tilt -3.0, crown 0). Rate 0.15 %/m
at most. The mean tilt over each bend's own measured span is 0.27-0.88 of the figure, median 0.64 (Brandish 4.2 of 5.2, Hillberry 3.4 of
5.7, Creg-ny-Baa 3.0 of 4.0). If the measured value is the bend's mean, as a per-bend reading from a car crossing it
would be (ESTIMATED), the build understates it twice over: ramps inside the bend, and roll not removed. Start the ramp
before the bend's measured start, so the measured span carries the figure.

### 2.3 The 29 short bumps (SEEN unless marked; `bumpcheck.py`, `dbl3.py`)

- **They are where the table says.** All 29 match the built road at lag 0 on map stations (r 0.63-0.99 after a 15 m high
  pass), on the centre line and on the road mesh alike.
- **They are built larger than measured.** Band-passed 8-30 m over each 30 m window, the fused `road_profile.csv` alone
  already holds in-phase content at 25 of 29 places (median x0.37 of the shape; 49,648 x0.82, 18,725 x0.69, 42,400 x0.67,
  36,400 x0.61). The build adds the shape on top, so the built bump is x1.26 the measurement at the median, peak to peak
  48 mm at the Bungalow tram crossing against 37 mm measured. Both come from the same accelerometer, so this is the same
  bump counted twice, in part (ESTIMATED: the fuse's 26 m cut is not sharp, and the shapes reach 30 m).
- **The case for them.** For: B4 was set beforehand and passed cleanly (same lane, two days, speeds 39 % apart, height
  ratio 1.01, height going as speed to the power 0.14). That is the strongest sign the sizes are road and not car. Both
  lanes agree at every built place. Against: B1 and B2 missed their marks, and both were then changed with the results in
  hand; B1 missed high (median 1.18), the same direction as the overlap above. Dropping waves under 9 m makes the two
  lanes' signals smoother, and smoother signals correlate more by chance in a 30 m window (ESTIMATED), so B2's 0.84 is weaker
  evidence than it looks. The 9 % chance pass rate means one or two of the 29 may be noise. Ago's Leap (1,285) rests on the
  13 Dec runs only.
- **Verdict:** the places are sound; the sizes are uncertain by perhaps a third either way (ESTIMATED) and the build adds
  a quarter on average. Provisional and on is fine for a drive; fix the overlap before judging the feel.
- **What would settle it:** (1) remove the profile's content below 30 m inside each bump window before adding the shape,
  so built = measured; (2) a second lap on another day, scored against B1-B4 exactly as now written, with the marks and
  method frozen in `docs/` before the data is read; (3) a forward check per bump: the self-calibrated car (1.6 Hz, 0.35,
  12.7 Hz, 2.75 m) run over the built road at a held-out pass's speed, against that pass's jolt; (4) Chris drives 18,725,
  42,065, 42,400 and 49,648 with `elevation.measured_bumps` on and off.

## 3. Performance (frame rate not measured; all frame times ESTIMATED)

**Where the worst view goes** (SEEN, `draw_budget.csv` 0-5 km band, 2,250 m, Full): Terrain 460k (33 %), Trees 226k,
Walls 156k, FarBuildings 99k, TreesNear 80k, RaceSurface 74k, TreesFar 70k, BldBack 64k. Against 0.35.1's worst (2,000 m):
Trees +66k, TreesNear +36k, TreesFar +37k (card_hull, as `performance.md` predicted: +138k), Walls +40k (stone copings),
race-day life about -10k. Objects 884, under 1,200. Low/Medium/High detail: 1.20/1.30/1.33 M.

**What could give some back** (ESTIMATED sizes):
- card_hull on TreesFar: far crowns cover few pixels, so cutting their corners saves little fill and costs about 37k
  triangles here. Limit card_hull to Trees and TreesNear: about -35k.
- Stone copings: LOD1 is about a fifth of LOD0 (Walls_039: 1,100 against 5,836). Switching to LOD1 nearer, say 60 m
  instead of the current reach, about -40 to -60k with no visible loss at speed.
- Terrain is a third of the view: thinning ground triangles beyond 300 m is the largest lever (100k or more), but needs
  its own look check on the Mountain skyline.

**The 13-14 km dip** is fill-bound (triangles there 0.96 M, far under budget). Using `performance.md`'s figures, card_hull
cuts 13,850 from 24.3 to 21.6 screens. At about 0.2 ms a screen that is about 0.5-0.6 ms off a 12.0 ms frame: the worst
500 m from 83 to about 87 fps, the 1 % low from 98 to about 102. **Expect it still short of 110.** `deep_crowns` at 45 m and
`near_clusters` together take a further 0.7-1.0 ms (doc), which is about what the floor needs. Measure before choosing.

## 4. Film check (`out/film_check/v0.36.0`)

### 4.1 The six regressions (SEEN, `regressions.csv`)
- 40,030 L, 47,910 L, 55,350 L: race barriers (blocks, a barrier) that stood with marshal posts went with race-day life,
  though CHANGES says the race barriers stay. Barrier totals are otherwise unchanged (blocks 1,334 to 1,346 m). Say in the
  notes that barriers drawn as part of a marshal post now go with it, or keep them.
- 6,430 L, 34,410 R, 35,670 R: hedge-on-wall cells lost the bank that stood for the hedge (6,430 L: 2023 "clipped rounded
  hedge on stone wall"; built `wall@2.2`, was `wall@2.8, bank@2.8`). Not lap-wide: 279 of 285 hedge-on-wall cells have a
  hedge in both builds; the other 6 lack it in both.

### 4.2 The 20 runs of 30 m or more
The same 20 runs as 0.35.1, start, end, side and verdict identical. None is new. The two largest: 16,030-16,160 L (a
fence where the film is open) and the two start-straight wall runs at 150-300 L (built 4.2-4.5 m back for a wall with
spectators on it).

### 4.3 Stone walls reading low
See finding 2. Heights in the mesh (SEEN, `wallh.py`, 10 m windows, top above the road at the centre line, 0.35.1 to
0.36.0): 8,380 L 1.36 to 1.29; 11,250 L 1.01 to 0.88; 15,430 R 1.27 to 1.20; 36,880 L 1.24 to 1.14; 40,310 R 1.38 to 1.58;
41,250 L 1.32 to 1.30; 54,450 R 1.35 to 1.40; 54,500 R 1.65 to 1.47. Small drops of 0.1 m where the 11 cm ridge went, as
designed. The check's 116 "below" cells are its measure: the face band misses the foot of a wall that leans 8 cm/m.
Fix the check (foot from the lowest stone-wall vertex within the cell) before raising any wall.

## 5. Renders (SEEN; renderer caveats as `docs/offline-render.md`: no IBL, no fog, saturation x1.5)

| Station | What the render shows | Film | Verdict |
| --- | --- | --- | --- |
| 9,830 L | Hedge, then the stone wall's square end standing taller than the hedge at about 9,856 | 2023 203.8 s: low hedge on a bank, wall low under it | **Fault**: wall end proud of the hedge |
| 13,720 L | A sheer, flat brown face 3 m or more, marbled texture (the bare cutting 13,721-13,745 keeps its shale) | 2023 283.1 s: steep green bank, ferns, pale stones; 2022 838.5 s green | **Fault**, worse than its neighbours: colour and shape |
| 14,060 ahead | Four flat-topped green boxes on trunks on the field above the exit; a cream block at 14,080 L | 2023 293.1 s: wooded hillside, natural hedges; no block | **Fault** (the "tents" persist). Block: a low-confidence Harrison row, 14,082-14,109 L |
| 15,250 L | Mossy rock face, green with grey rock: better than 0.35.1's brown. Flat, near vertical, lime in sun, no ferns | 2022 924.4 s: mossy, ferny, sloping, in shade | Improved; still smooth and too bright offline |
| 2,230 | Stone walls both sides, trees, lamps | 2023 66.4 s | Fine |
| 36,860 | Walls with piers at the junction, 30 signs | 2023 747.0 s | Fine |
| 40,330 R | Upright-slate wall, bare top | 2023 843.6 s: wall under hedge and grass (June); 2022 rows say slate | Films disagree; June growth is the race-time look |
| 47,840 R | Low wall with slab cap, bank above in ochre-sand texture | 2023 992.2 s: same wall, **green** grass bank above | Wall good; Mountain bank colour carried from 0.35 |
| 54,590 | Kate's: wall ends at the cottage, bend tightened, sign | 2023 1126.9 s; survey ends the wall at 54,605 | Fine |
| 55,360 | Creg-ny-Baa, banking smooth, paint on the surface | 2023 1143.0 s | Fine (race-day kit off by choice) |

## 6. Since 0.35.1

**Better:** a measured road (crests, dips, banking) in place of guesses, with no new faults; Ballacrye and Black Dub on
measurement; stone wall tops by kind, without the ridge; mossy faces at Glen Helen; race-day life off (fewer objects);
textures 2,205 to 2,084 MB; the 13-14 km fill load down about 11 % (doc measurement).
**Worse:** triangles in the worst view +136k (6 % head-room); bumps built larger than measured; three marshal-post
barriers gone; Ago's Leap -1.3 g on thin data. **Unchanged:** the 20 runs; 97.4 % edges; Laurel Bank cutting and hillside
boxes; Mountain bank colour; Governor's tree tunnel.

## 7. Delta to the north star

The north star: the most realistic rFactor 2 model of the TT Mountain Course possible, at a steady 60 fps (120 the aim) on
the Sim Centre's RTX 3080 rigs at 5,760 x 1,080. Ranked by how far each holds the course back; ties go to the road first.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate unproven since 0.35.1** | 0.36.0 not measured; 13-14 km short of the floor; 6 % triangle head-room | 3 |
| 2 | **Camber and crossfall** | 25 bends banked at about 65 % of a low-end figure; 33 held; the crown guessed everywhere else | 2.2; car-run doc |
| 3 | **Short bumps and surface feel** | Sizes provisional and built x1.26; waves under 9 m unknown; bumpy surface height a guess | 2.3 |
| 4 | **Road width** | ESTIMATED nearly everywhere; eight places known 0.6-1.4 m out | data plan |
| 5 | **Chris's list of wrong places** | Not given yet; it orders everything | handoff item 1 |
| 6 | **Bank and cutting faces** | Smooth slabs: 13,720 L brown, 15,250 L flat; Mountain banks sand-coloured | 5 |
| 7 | **Wall and hedge ends** | Square wall ends proud of hedges (9,856 L); 2.1 km of film walls missing | 5; stone-walls doc |
| 8 | **Far field** | Raised green boxes above Laurel Bank; half the far hedges still blocks (12,096 cells) | 5; log |
| 9 | **Checks that mislead** | Film check wall heights; barrier rows that fall with race-day life | 4 |
| 10 | **Thin road data** | Start to Quarterbridge and Ago's Leap on 13 Dec only; Governor's Dip none | 2.1 |

### Plan

Size S is under half a day, M one to two days. Risk is to frame rate.

| # | Who | Item | What to do | Done when | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris | **Drive 0.36.0** | Export, then the CHANGES list; fps at 2,250 and 13-14 km; bumps with the switch on and off at the four places | Findings section with stations | S | none |
| 2 | Session | **Bump overlap** | In the build, take the profile's content below 30 m out of each bump window before adding the shape | Built/measured 0.9-1.1 at all 29 (method of 2.3) | S | none |
| 3 | Session | **Film-check wall foot** | Foot from the lowest stone-wall vertex in the cell | "Below" stone walls back near 5; drop handoff item 7's 110 walls | S | none |
| 4 | Session | **Banking ramps** | Ramp to the figure before the measured span starts (or cap by the bend's mean) | Mean tilt over each span within 10 % of the figure | S | none |
| 5 | Chris | **Second lap, other day; start to Quarterbridge; parked and circles** | As `car-run-20261216.md` "What to record next"; freeze B1-B4 in a doc first | B1-B4 scored as written | M | none |
| 6 | Session | **13-14 km** | If item 1 confirms the dip: `deep_crowns` 45 m, then `near_clusters`; card_hull off TreesFar | 1 % low over 110 on the test PC | S | lowers |
| 7 | Session | **Laurel Bank faces and hillside** | 13,721-13,745 L: sloped, green, pale stones; find what draws the raised boxes on the field above 14,060 and replace with hedge lines or trees | Render 13,720 and 14,060 against the 2023 frames | M | none |
| 8 | Session | **Wall ends** | Where a wall run starts behind a hedge or bank, start it at or below the hedge's height and taper the end | 9,856 L reads as the film | S | none |
| 9 | Session | **Notes and barriers** | Say marshal-post barriers go with race-day life, or keep them (40,030 L, 47,910 L, 55,350 L) | CHANGES states it | S | none |

**Order:** 1 decides the frame-rate items; 2-4 are small and make the road the measurement before Chris judges the feel;
5 is the only real test of the bumps; 6-9 follow Chris's verdict and his list of wrong places.
