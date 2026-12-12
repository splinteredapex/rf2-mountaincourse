# Review of full-lap v16s (12 Dec 2026)

Written 12 Dec 2026 by a review session (read-only; this file is its only output). Nothing was built, exported,
run in the game, committed or pushed. Follows `review-v16r.md`.

v16s = v16r + the accuracy pass (four sectors, survey re-aligned to the films) + the afternoon items: the Mountain
closed to spectators, far view, smooth normals and open moor, signs out of the road, landmark details, marshals in
openings, and the Bungalow crowd back (`64e1006`, 13:56, built into the 14:08 data and installed 15:10).
**v16s is installed in ModDev and has not been driven. Neither has v16r.** Every statement about the game is an
estimate until Chris drives it.

Read: `CLAUDE.md`, `build/lap/CHANGES.md`, `git log 509205b..HEAD`, `review-v16r.md`, `out/logs/build_v16s.log`,
`export_v16s.log`, `out/film_check/history.csv`, `out/film_check/v16r|v16s/accuracy*.csv`, film-check sheets 01, 04,
06 and 09 (12 of the 31 places), `config/crowds.yaml`, `config/landmarks.yaml`, `docs/far-view.md`,
`tools/accuracy_check.py`, `pipeline/rf2_files.py` (draw budget), `pipeline/survey_alignment.py`,
`pipeline/scenery.py` (pavement fronts), `build/lap/draw_budget.csv`, `crowd_spots.csv`.

Words: **seen** = read in a file, log, mesh, render or film frame; **computed** = worked out here with throw-away
scripts outside the repo; **estimate** = my judgement. Stations are metres along the lap.

Sources credited: 2023 onboard lap and the Harrison 2025 onboard (frames private, in `out/film_check`, described
here, never copied); OpenStreetMap (ODbL), Overture Maps, Sentinel-2 (far-land colours); Poly Haven and ambientCG
(CC0) textures. Renders: `tools/render_offline.py` (Blender 4.2) under `out/renders/review_v16s/` (not committed:
some views hold partner boards).

Limits: offline renders have their own sun and sky; no frame rate, load time, haze, fog, shadow or pop-in can be
judged here.

## 1. Summary, most important first

1. **The Mountain did not get worse: the checker cannot read the new moor banks** (seen, computed). v16s draws the
   Mountain's banks with a new material, `moor_bank` (14 Walls groups in `scenery_s10..13`, v16r had none).
   `tools/accuracy_check.py` `built_class` knows only `bank`, `grass_verge` and `turf_bank`, so it counts every
   `moor_bank` as a **wall**. Of the 357 Mountain station-sides that went from agree to not, 326 are "film bank,
   built wall", and 319 of those name `wall` as the nearest built thing. Re-run here with `moor_bank` added (one
   word, a copy outside the repo): **Mountain 97.6 % agree** (22 wrong, 41 missing, 11 far, 30 extra), not 90.0 %;
   runs of 30 m on the Mountain 35 -> 10. The lap figure becomes about **96.2 %** (computed from the two runs), not
   93.4 %. Fix the checker, not the build.
2. **Nothing of v16r or v16s has been seen in the game.** Two builds of unseen change: the colour convention
   (review-v16r 1-2), smooth normals on every mesh (1,388 meshes that had none), far-land textures +192 MB, 37,500
   moor clumps, leaf-scan foliage. Textures 275.8 -> **474.4 MB**, lap triangles 10.86 -> **12.24 M**, meshes
   12,947 -> 13,280. No warm load or frame rate since v12. The drive is now the only way forward on the look.
3. **Houses that the film puts at the pavement stand 5 to 9 m back** (computed). Building-front agreement fell
   79.0 -> **62.0 %** (192 station-sides). Part of the fall is honest (v16r passed walls as "building"), but the
   rows show Kirk Michael (23,080 to 23,630 R and L: "terrace at the pavement", built 6 to 9 m back or missing),
   Ballaugh, Sulby, Crosby. The "fronts to the pavement" rule moved **one** building on the whole lap (log:
   `23742 L 4.4->2.3 m`). Kirk Michael's street, the village everyone remembers, reads too open.
4. **Race barriers fixed** (computed): barrier class 53.2 -> **90.2 %** agree (541 station-sides); start straight
   boards both sides (60,610 to 60,798), Glen Helen blue barrier, the full Ballacraine board run, Ballagarey
   blocks. But the Glen Helen blue barrier stands **at the white line** (0.1 to 0.2 m) where the film has it 3 to 5
   m back behind a verge, and it renders as a flat saturated blue wall (seen, render 14,700).
5. **Things on the road the films do not show** (seen in the film-check sheets and renders): long black tyre-mark
   pairs at Bray Hill, Laurel Bank, Glen Helen, Guthrie's and the Bungalow; a black crack-seal line down the lane at
   Glen Helen 2 and Ballaugh Bridge; dark rectangular patches mid-lane (Verandah, Glen Helen). The films' frames at
   those places show plain grey tarmac. None of these come from a film (computed, `road_age_items.csv`): 82 rubber
   runs placed by the AI speed model, 354 crack seals, 184 patches, 77 trenches and every cover and gully by rule.
   They are old (road age, 8 Dec), not v16s, but they now stand out against everything else that improved, and they
   break the project's own rule that what the rider sees comes from the films. Judge in the game before changing
   anything (road rule in CLAUDE.md).
6. **The Bungalow's left side is crowded where the film is empty** (seen, sheet 09). Both sides were reopened
   (`side: B`); at 49,490 the film shows open moor, the railway sign and lights on the left, people and vans only
   on the right. `crowd_spots.csv` notes "L: people seen on 0 %" for the Bungalow spot, yet the build draws parked
   cars and a row of people on the left. Keep the right only, or the left where the film's rows show people
   (Hailwood's Rise L 72 %).
7. **Budgets inside, by a hair** (seen): worst 180-degree view 1,207,409 triangles and 1,152 objects at 2,000 m
   (1.5 M, 1,200). 48 objects of headroom. The far view is counted (Horizon, FarLand, FarWoods, FarHedges,
   FarBuildings, Mist columns in `draw_budget.csv`). Textures 474 MB of the 1 GB. Export clean.
8. **Moor colour reads straw, the June films read green** (seen, sheet 09: Verandah and Guthrie's; estimate on
   the game). The open-moor pass made the Mountain much more like the place in form (no fences on open moor, cut
   banks), but the slopes render beige where the 2023 film shows green grass with brown only on the heather.

Improved and confirmed: lap edges 86.0 -> 93.4 % (96.2 % with the checker fixed); bare runs over 30 m 226 -> 54
(about 29 with the checker fixed); buildings present 86.2 -> 88.7 %; Glen Helen banks no longer a slab (render);
signs in the road 68 -> 0 (log); trunks no longer orange (render); survey aligned per film with a stop rule.

## 2. The Mountain drop (history.csv 92.0 -> 90.0 %)

| | v16r | v16s as published | v16s, checker reads `moor_bank` as bank |
| --- | --- | --- | --- |
| Mountain agree | 92.0 % | 90.0 % | **97.6 %** |
| wrong / missing / far / extra | | 359 / 41 / 11 / 31 | 22 / 41 / 11 / 30 |
| Runs of 30 m not agreeing (Mountain) | | 35 | 10 |

Computed: per station-side diff of `out/film_check/v16r/accuracy.csv` and `v16s/accuracy.csv` from 38,900 m: 357
lost, 267 gained. Lost by film class and verdict: bank->wrong 326, open->extra 16, the rest under 5 each. Worst
500 m blocks: 46,000 L (40), 54,500 L (39), 55,000 R (36), 51,500 L (33), 55,000 L (33). The two longest runs in
`accuracy_runs.csv` (54,690 to 55,320 R, 630 m; 45,940 to 46,400 L, 460 m) are both "film bank, built wall@1.3".

Cause (seen): `built_class()` in `tools/accuracy_check.py`:
`if mat in ("bank", "grass_verge", "turf_bank"): return "bank"`, then falls through to `return "wall"`.
The re-run used the same checker with `"moor_bank"` added, `--from 38500`, 20 s.

What remains on the Mountain (computed, fixed checker): 22 wrong, 41 missing (mostly barriers and fences at
corners), 30 extra. Real but small. The class is right; whether the moor banks look right is for the drive
(section 4).

## 3. Accuracy against the films

`out/film_check/v16s/accuracy.csv` (the checker as committed). By film class:

| Film class | Station-sides | v16r agree | v16s agree | Note |
| --- | --- | --- | --- | --- |
| Hedge | 4,612 | 88.7 % | **98.2 %** | |
| Bank | 2,286 | 95.4 % | 83.9 % | checker artefact (section 2); about 98 % read right |
| Wall | 1,979 | 77.9 % | **95.9 %** | |
| Open | 1,686 | 86.5 % | **93.2 %** | |
| Fence | 737 | 85.7 % | **97.6 %** | |
| Barrier | 541 | 53.2 % | **90.2 %** | review-v16r rank 3 closed in the data |
| Building front | 192 | 79.0 % | **62.0 %** | worse: section 3.1 |
| Rock | 30 | 100 % | 100 % | |

By confidence: high 86.2 -> 95.8 %, medium 85.6 -> 88.2 %, low 82.3 -> 94.4 %.

Film coverage (build log, seen): left film 82.3 %, film-open 10.0 %, map 3.3 %, old log 0.2 %, rule about 4 %;
right film 82.9 %, film-open 10.3 %, map 2.9 %, old log 0 %. **No bare run over 100 m** on either side.
Still: "film" counts low-confidence rows as seen (review-v16p item 4, open).

### 3.1 Building fronts (computed)

73 film building-front station-sides do not agree. The pattern:

| Where | Film (survey notes) | Built nearest |
| --- | --- | --- |
| Kirk Michael 23,080 to 23,630 (R and L) | "white terrace cottages at the pavement", "cream terrace at the pavement", "grey-blue painted house at the pavement", "Tack Box shop" | building at 5.7 to 8.7 m, or nothing within reach; the front walls that v16r had at 2.1 m (and the checker passed) are gone |
| Crosby 6,310 to 6,640 L | "cottage front at the pavement", "blue shop front and house at the pavement" | building at 5 to 7 m |
| Ballaugh to Sulby 26,700 to 33,220 | "white house at pavement" (several) | bank and hedge at 1 to 4 m, no building |
| Kirk Michael Courthouse 23,000 R | "grey stone building with lancet windows and battlements" | fence at 2.1 m in the checker, but the render shows the Courthouse at the kerb: a checker miss |
| Parliament Square 38,200 to 38,240 | shops and pub at the pavement | building at 7 to 11.5 m |

The rule in `pipeline/scenery.py` (`fronts to the pavement`) is cautious by design: it moves a group only if it is
the front of its group, the film row covers half its length, two thirds of the cells read `building_front`, and
there is room. It moved one group. Either the footprints are right and the road corridor (pavement and verge) is
too wide in the villages, or the map footprints sit back and the rule is too strict. One look at Kirk Michael from
the map settles which (estimate: both, by village). The sheet at Kirk Michael 22,860 (seen) shows the right
furniture (red and white blocks left, stone wall right) but the village buildings read far off.

### 3.2 Twelve places on the sheets (seen; film | v16s; scores left to Chris in `rate.csv`)

| Place | Agrees | Differs |
| --- | --- | --- |
| Start line, 110 | stone wall left, house right | hatched road markings of the film not drawn; trees dominate both sides where the film is open |
| Bray Hill, 830 | houses, yellow barriers | houses at the pavement and tall on both sides where the film has a stone wall with hedge left and houses set back behind low walls right (the opposite fault to Kirk Michael); two tyre marks and a seal line in the lane |
| Quarterbridge, 1,970 | roundabout, red blocks, the stone pier right | the pub fills the left foreground where the frame shows trees; may be view angle (estimate) |
| Laurel Bank, 13,840 | woods both sides | film: mossy stone wall hard at the edge right, nobody; build: wall set back with spectators on the verge in front |
| Glen Helen 1, 15,120 | vegetated bank left, low wall right, trees | |
| Glen Helen 2, 15,300 | bank left, boards right | crack-seal line down the lane |
| Kirk Michael, 22,860 | blocks left, stone wall right | buildings too far back (3.1) |
| Rhencullen, 24,500 | | film: low timber lattice fence and paddock left; build: a tall brown wall with a pavement. A blank black square board stands on the right: the `flag_panel` at 24,490 R, "estimated (positions not published)" in `dressing_items.csv` (capture-review item 14, still open; 41 such panels on the lap) |
| Ballaugh Bridge, 27,510 | parapets, terrace, crowd | the white terrace on the left is pale green; the Raven reads as a flat cream box with its name, not the gabled white pub; STOP marking and yellow barriers of the film not seen; seal line |
| Guthrie's, 43,010 | moor, road shape | film: white barrier on a steep bank right with a keep-left sign; build: the memorial obelisk and a grey wall on the right (check the memorial's side and set-back); tyre marks |
| Verandah, 47,750 | open moor left with fence, cut bank right | film: a low turf-topped retaining wall with a fence above; build: a tall, regular dressed stone wall; slopes straw where the film is green; a dark patch mid-lane |
| Bungalow, 49,490 | crowd, vans and tape on the right | the left is crowded where the film is empty (section 1, item 6); tyre marks |

## 4. Before and after renders (seen)

`out/renders/review_v16s/` (same camera, v16r and v16s backups):

- **Glen Helen 14,700.** v16r: both sides a smooth green slab 1.8 m high at the white line, a wall in effect.
  v16s: left a rough vegetated bank with grass, fern and shrubs (as the film); right a solid blue block barrier
  hard at the line, saturated, with the bank behind. Trunks brown (v16r orange). A clear gain on the left; the
  blue barrier wants its 3 to 5 m verge and a less saturated colour.
- **Mountain Box 46,150.** v16r: a green slab bank at the left edge, spectators along both sides behind a wire
  fence and yellow mesh (the film's crowd survey reads 0 % people here). v16s: empty as the closed Mountain should
  be; the left bank is a low rounded moor bank with tussocks, the right open moor behind a post-and-wire fence, a
  marshal hut ahead. This is the Mountain looking like the Mountain for the first time in these renders. Still
  there: a **blank black square board on a post** on the left (the same object as in v16r; by station it is the
  `flag_panel` at 46,170 L, "film, low confidence", review-v16f; estimate: an unlit signal panel whose face is
  black offline; check it lit in the game), and the right-hand
  ground beyond the verge renders flat grey, close to the tarmac (moor texture or a lay-by; check in the game).
- **Kirk Michael 22,985 (v16s only).** The Old Courthouse is now there on the right at the kerb: rubble stone with
  two tall pointed blind windows (v16r: a plain box). Battlements not in this view. Left: a low stone wall with a
  hedge and two-storey houses set back behind gardens; white terraces further on the right; crowd at the corner.
  The checker still reads 23,000 R as "missing" (the film row's building is not found within its reach): a
  checker limit, not the build. The road is the weak part: a black overbanding strip runs diagonally across the
  lane, two dark patches and a cover, and a black seal line curves across the near lane (all rule items).
- **Start straight 60,650 (v16s only).** Boards both sides along the whole frontage, the tower, the terraces with
  people, the pit gantries: the review-v16r rank 3 fault is gone. On the right, two plain dark boxes with no
  detail stand behind the boards (estimate: the big screen and a hut; they read as blank blocks). Partner boards
  are visible here: this render must stay out of the repo.

## 5. Performance, export and load

| | v16r | v16s | Budget |
| --- | --- | --- | --- |
| Worst view, triangles (Full) | 1,214,112 at 2.0 km | 1,207,409 at 2.0 km | 1.5 M |
| Worst view, objects | 1,154 | 1,152 | 1,200 |
| Next worst 5 km blocks | 989,405 (38.75 km); 987,144 (41.0 km) | 1,034,031 / 921 (38.75 km); 1,019,013 / 931 (40.25 km) | |
| Lap triangles | 10,862,473 | 12,238,664 | |
| Meshes | 12,947 | 13,280 | |
| Textures | 275.8 MB | **474.4 MB**, 368 DDS (far land 189 MB) | 1 GB |
| Collision | 1,323,121 triangles | 1,330,550 triangles, about 80 MB `.cbash` | |

- Export (seen): "GMT done: 13280 meshes, 171 materials"; no error, traceback or "NOT SET". Every mesh now has
  normals (CHANGES: 1,388 v16r meshes had none: rails, wires, bridges, half the furniture). In the game these may
  look different (lit instead of flat); check on the drive.
- The draw budget counts the far view (every `objects.csv` row; kinds Horizon, FarBuildings, FarWoods, FarHedges,
  Mist, Sea, MoorCover in `draw_budget.csv`). The Ramsey and Gooseneck blocks rose by 44,626 triangles / 26 objects
  and 31,869 / 17 (computed from the two `draw_budget.csv`); these are now the second and third worst views.
- **Load time is the new risk** (estimate): +198 MB of DDS and +1.4 M triangles on a build whose last cold load
  (v16q) was 96 s to 100 % and 131 s to the track. `docs/far-view.md` gives the lever: `px_near: 1024` cuts the
  far land 192 -> 80 MB. Decide on that after one warm-load figure.
- 37,500 moor clumps and leaf-scan foliage are cut-out cards: fill rate on three screens is unmeasured.

## 6. Reliability

| Item | State | Evidence |
| --- | --- | --- |
| Signs in the carriageway (review-v16r 6) | **Closed** | Log: `signs_placed_in_the_road: 68` found, moved; `docs/signs.md` lists the six moved over 1 m |
| Finish gantry legs in the road | Not re-measured | |
| Shrubs on the carriageway | Cut at build | `carriageway_cleared.csv`: 15,510 shrub faces removed, 75 furniture, 21 race-day; the cut works, but 15,510 says the shrub scatter still aims at the road |
| Survey alignment stop rule | Works, one gap | km 49 median 72 m (Bungalow junction 49,625 R -72 m) is a warning only because the km has fewer than 3 rows (`MIN_ROWS`). Fine as a rule; that one row wants a look |
| Checker class table | **New fault** | `moor_bank` unknown to `accuracy_check.py` (section 2). Any new edge material must be added there, or the checker should fail on an unknown `Walls` material rather than call it a wall |
| Crowd in front of the edge | Better | crowd 3 of 31,727, marshals 1 of 402, stands 4 of 999 (log) |
| Mountain closed zone | Works | 2,987 people, 777 vehicles, 643 bike groups skipped (log); spots in the zone at 0 except Gooseneck (edge), Bungalow 588, Hailwood's Rise 454, Windy Corner 151, Keppel Gate 128 (beyond 54,300) |
| Windy Corner keep | Check | the keep is the left side, 52,050 to 52,400; `crowd_spots.csv` says "L: people seen on 0 %" for the 2023 film there. Chris's call stands; check the films agree |
| Bend tighter than the corridor | Open | warning unchanged; `corridor_squeezed_m` 2,277 -> 2,518 |
| Vertical g | Unchanged | -1.48 g at 27,498 (Ballaugh Bridge) |

## 7. Review-v16r findings: state now

| v16r | Finding | State | Evidence |
| --- | --- | --- | --- |
| 1 | Offline renderer shows two-stage surfaces at 42 % | **Fixed** | `render_offline_blender.py` line 84 loads `sBase1` as Non-Color; renders now show white render and olive banks |
| 2 | Colour convention unproven in the game | **Open** | not driven |
| 3 | Glen Helen banks a slab; banks 1.6 m thick boxes lap-wide | **Fixed at Glen Helen** (render), **partly lap-wide** (CHANGES: rounded banks, slumps, growth; not re-measured here) | section 4 |
| 4 | Start straight without hoardings | **Fixed, small gaps** | 60,610 to 60,780 L and 60,640 to 60,780 R agree; 60,570 to 60,600 L and 60,790 both sides still missing |
| 5 | Barriers 48 % agree | **Fixed** | 90.2 % |
| 6 | Courthouse, Ginger Hall, Quarterbridge, Bray Hill block | **Partly** | Courthouse fixed (render 22,985: pointed blind windows); Quarterbridge pub rebuilt from photographs (config); Bray Hill is St Ninian's (Chris); Ginger Hall not checked here |
| 7 | Budgets | **Inside**, same margin | section 5 |
| 8 | 7 signs and a beacon in the road | **Fixed** | 68 found and moved |
| plan 9 | Fences on open moor | **Fixed** | Mountain extra 83 -> 31, missing 114 -> 41 (same checker, v16r and v16s CSVs) |
| plan 11 | Accuracy and budget in every build | **Done** | `out/film_check/history.csv`, sheets, `draw_budget.csv` |
| 3.4 | Trunks orange | **Fixed** (render) | |
| 3.4 | Rule road patches as painted boxes | **Open** | dark rectangles mid-lane at Verandah and Glen Helen (sheets, render) |
| 3.4 | No shadows, hills one colour | **Partly**: far land coloured and hazed (offline only); shadows open | |
| | Blank black boards | **Open** | Rhencullen 24,500 R (sheet 06) |
| review-v16q | Warm load, fps, Ramsey to the finish in the game | **Open** | |

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the TT Mountain Course
possible, at pass/fail frame rate and load time.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | No warm load or fps since v12; v16s adds +198 MB textures, +1.4 M triangles, smooth normals everywhere, 37,500 moor cards; 48 objects of headroom at 2 km | 5 |
| 2 | **Look not seen in the game** | Colour convention (v16r 2), normals on 1,388 meshes, far-land haze vs the game's own, moor colour: all offline only | 1, 4, 5 |
| 3 | **Village fronts** | Houses 5 to 9 m back where the film has them at the pavement (Kirk Michael, Crosby, Ballaugh, Parliament Square); too close at Bray Hill; building-front 62 % | 3.1, 3.2 |
| 4 | **The road surface tells the wrong story** | Tyre-mark pairs, a crack-seal line and dark patches in the lane where the films show clean tarmac; the road renders paler than the films (renderer or game: unknown) | 1, 3.2 |
| 5 | **Landmarks still shapes in places** | The Raven a flat box, Ballaugh terrace green, Guthrie's memorial side, 41 flag panels with blank black faces, plain dark boxes on the start straight | 3.2, 7 |
| 6 | **Mountain detail** | Moor straw where June is green; Verandah wall too tall and regular; Bungalow left side crowded; 41 missing barriers and fences at corners | 1, 2, 3.2 |
| 7 | **Race furniture placement** | Class right (90 %), set-back not checked: Glen Helen blue barrier at the line instead of 3 to 5 m back; 30 m of start boards missing | 1, 4 |
| 8 | **Light and depth** | No shadows from walls, hedges, buildings, crowd; scene fog untested | 7, far-view.md |
| 9 | **The checker** | Unknown materials fall to "wall"; set-back of barriers and building fronts scored loosely | 2, 6 |
| 10 | **Pits, AI, package** | Pit waypoints, AI pace, `.rfcmp` | review-v16q |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Who | Item | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris | **Drive v16s** | Warm load time; fps at 2 km, Glen Helen, Lezayre, Ramsey, the Mountain at Windy Corner; Ballacraine white or grey; banks olive; moor colour; tyre marks and seal lines at Bray Hill and Glen Helen; Bungalow left; on to the finish | A "Run" section with figures and captures | S | none |
| 2 | Main session, now | Checker reads `moor_bank` | Add it to `built_class` in `tools/accuracy_check.py`; make an unknown `Walls` material an error, not "wall"; re-run v16s into `history.csv` | Mountain about 97.6 %, lap about 96.2 % | S | none |
| 3 | After 1 | Load lever | If warm load over 20 s or VRAM tight: `horizon.far_land.px_near: 1024` (192 -> 80 MB) | Warm load figure before and after | S | lowers |
| 4 | Sector owner | Village fronts | Per village (Kirk Michael first, then Crosby, Ballaugh, Sulby, Parliament Square, Bray Hill the other way): measure the gap between road edge and footprint against the film; correct the corridor (pavement and verge widths) where the map is right, or relax the pavement rule where it is the footprint | Building-front over 85 %; sheet at Kirk Michael 23,300 | M | none |
| 5 | Chris decides, then main session | Road marks | Look at tyre marks, seal lines and rule patches in the game. If they read as in the renders: tone them down or keep them to braking zones the films show (the road rule: a reason in the findings first) | Captures at Bray Hill, Glen Helen, Guthrie's | S | none |
| 6 | Main session | Bungalow left, Windy Corner | Keep the Bungalow right side (and the left only where the film rows show people); check the Windy Corner left against the 2023 and 2025 films | Sheet at 49,490 | S | lowers |
| 7 | Mountain owner | Moor colour and Verandah | Moor grass greener (sample the 2023 film: `far-view.md` table gives 125,119,96 at the Verandah verge and 139,125,80 at Windy Corner; the slopes above read greener); Verandah right a low turf-topped wall, not dressed stone | Sheet 09 | S | none |
| 8 | Sector owners | Landmarks from the sheets | The Raven gables and white render; Ballaugh terrace white; Guthrie's white barrier right; flag panels lit or given a face, or removed where no film shows one | Sheets 06, 09 | M | none |
| 9 | Main session | Barrier set-back | Use the survey set-back for race barriers (Glen Helen 14,662 to 14,725 R at 3 to 5 m); the checker scores set-back within 1 m | Render 14,700 | S | none |
| 10 | Later | Shadows | Shadow casters for walls, hedges, buildings near the road at Medium; measure objects at 2 km first | Captures | M | objects |

**Order.** 1 and 2 now and in parallel. 3, 5 and 7 hang on what the drive shows. 4 is the largest gain the
data can still give without the game. Do not add more foliage, cards or far-view detail until 1 gives a frame
rate and a load time.
