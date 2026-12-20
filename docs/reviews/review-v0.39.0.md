# Review of full-lap 0.39.0 (18 Dec 2026)

Written 18 Dec 2026 by a review session (Opus), read-only apart from this file. Nothing was built, exported or installed,
and rFactor 2 was not opened. The build judged is `out/backup/build_lap_v0.39.0` (built in `.claude/worktrees/staging-0.39`
from `9d16c3c`). It is compared with `out/backup/build_lap_v0.38.0`. Neither has been exported; the last build driven is
0.36.0. Work files, renders and film frames are in `work/review_v0.39.0/` (private, not committed).

**Words.** **SEEN** means read in a file, measured in the build with a tool, or looked at in a render or film frame (file
given). **ESTIMATED** means my judgement. Stations are lap stations; L and R are the driver's left and right.

**Sources.** Build files of both backups: `centreline.csv`, `ai_line.csv`, `dressing_items.csv`, `objects.csv`,
`carriageway_cleared.csv`, the `.scn`, `junction_the_nook_and_bemahague_road.png`. Logs: `out/logs/build_v0.39.0.log`,
`build_v0.38.0.log`, `film_check_v0.39.0.log`, `film_check_v0.38.0.log`, and the film-check folders
(`.claude/worktrees/staging-0.39/out/film_check/v0.39.0/`, `out/film_check/v0.38.0/`). The 0.36.0 drive capture
`out/capture/drive_20261217_1952_20261217_1952/fps_by_km.csv`. Code: `pipeline/junction_layouts.py`, `pipeline/collision.py`,
`pipeline/rf2_files.py` (`draw_budget`), `pipeline/dressing.py`, `windows/export_gmt.py`, `config/dressing.yaml`. Tools:
`tools/render_offline.py` (game draw rule, ground to 3 km; renders in `work/review_v0.39.0/r/` and the coordinator's
`lap_*.png`), `tools/alpha_cost.py`, `tools/film_survey.py frame` for the 2023 onboard (`video_2023`) and the 2022 road-car
film (`video_car2022`), frames in `work/review_v0.39.0/film/`; side-by-side sheets `work/review_v0.39.0/sheet_*.jpg`. The
films were only looked at. Map facts: OpenStreetMap contributors, ODbL. Renderer caveats as `docs/offline-render.md` (no IBL
probe, no game haze, saturation x1.5).

## 1. Verdict and top findings

**Verdict: fit to export and drive.** Nothing found would stop the track loading, the export running or the AI lapping.
The material JSONs are unchanged from 0.38.0, so the vertex-colour check before installing (0.37.0's B1, T-053) still
applies and is still the only gate. Tell Chris before he drives that **the Nook is now a real corner**: the AI brakes from
about 200 to 90 km/h there, where 0.36.0 (the build he drove and liked) ran it as a 175 km/h sweep.

1. **The Nook lane reads as the real place, and it changes how the lap drives more than CHANGES says** (section 2).
   SEEN against the 2023 onboard at 59,545-59,800 m: turn right off the wide road, the A18 and its closure on the left, a
   narrower lane with edge lines, trees overhead, a steady fall. Width 6.0 m and the smooth gradient (-3.3 to -6.1 %) are
   plausible. But the turn itself is short and sharp: the heading swings 41 degrees in 20 m (tightest 18.5 m radius on the
   centre line, about 3 degrees a metre at 59,556), and the bend starts and stops within about 5-14 m. The AI takes it at
   90 km/h (0.38.0: 174) and loses 3.4 s between 59,400 and 59,950 m: the whole of the lap's +3.8 s. The 2023 bike passes
   59,545-59,600 m at about 125-135 km/h by film timing (ESTIMATED; the film's stations here are suspect, T-066), which
   hints the model's corner is somewhat tighter than the real one. Not a blocker; Chris's drive decides.
2. **The Arai boards at 59,829-59,846 R were lost, not moved** (section 2.4). SEEN: the 0.38.0 board item at 59,844 R is
   gone from `dressing_items.csv`; the build log's `boards` fell 1,900 -> 1,884 m, the same 16 m. Nothing in the clearance
   files took it. The film shows blue Arai boards along the whole right of the approach (2023 at 59,830, `sheet_59820.jpg`).
   Even 0.38.0 drew only 17 m of them. A visible loss at the slowest corner of the lap, looks only.
3. **The far land is whole from the Mountain** (section 3). SEEN at 53,540 (triple) and 56,790 m, 0.38.0 beside 0.39.0
   (`sheet_53540.jpg`, `sheet_56790.jpg`): the bright cyan sheets in the land are gone and the land runs on unbroken. No
   seam is visible offline. The price is a lowered band beyond 3 km (median 26.6 m, 95 % 88.8 m below the old island) that
   pops in and out piece by piece as the car moves; only the game will show whether that reads.
4. **Leaf area at 2,250 m is the frame-rate risk to watch, not the Nook lane** (section 4). SEEN with `alpha_cost.py`:
   2,250 m rose 9.70 -> 11.88 screens, and the rise is in trees within 50 m of the road (crown cards at 25 m 1.60 -> 2.37,
   near clusters at 25-50 m 0.50 -> 0.96): the costliest band, at the place that already failed in 0.36.0 (95 fps 1 % low).
   The Nook lane is 17.12 screens, but that is below the A18's 18.53 that 0.36.0 drove at 116 fps (1 % low, 59.5-60.0 km).
5. **The woods reshuffle is now hiding fixes, not only moving cost** (sections 5 and 6). The two garden cypresses at Glen
   Vine 5,920 L that showed T-060's fault in 0.38.0 (`work/review_v0.38.0/r/v_5920.png`) are not there in 0.39.0: a broad
   tree stands in their place (`r/v39_5920_tri.png`). T-060's fix cannot be confirmed at its own test place. T-065 (stable
   woods) should come before more tree work.

Also SEEN: the tarmac grain is calmer and not overdone (section 6.4); the Ballacraine approach wall is back; Handley's left
is open; the atlas-trim warning is gone from the log.

## 2. The Nook to Governor's (T-037)

### 2.1 Is the lap identical outside the span? (SEEN, both `centreline.csv`, row by row)

| Column | Rows that differ | Largest |
| --- | --- | --- |
| x_east, y_north | 59,519-59,907 | 25.3 m at 59,631 |
| heading_deg | 59,518-59,908 | 33.3 degrees at 59,568 (the new turn) |
| z_up | **59,311-59,985** | 1.49 m at 59,742; outside 59,519-59,907 only six rows, each by 1 mm |
| height_asl_m | 59,560-59,824 | 1.5 m |
| width_m | 59,559-59,863 | 1.3 m |
| tilt, crown | 59,521-59,728 | 3.8 % tilt at 59,703 |

CHANGES' claim holds in substance. Six `z_up` rows (59,311, 59,317, 59,402, 59,432, 59,480, 59,985) differ by 1 mm,
which is rounding and harmless; "every other row identical" is not quite literal. The lap stays 60,792 rows; the true path
59,500-59,950 is 469.4 m against 458.0 m (+11.4 m including the hairpin's small change; the lane alone +7 m as stated).
Station spacing reaches 1.35 m a station at 59,830-59,850 (the ring), as in 0.38.0.

### 2.2 Against the films (SEEN, `sheet_nook_film2023.jpg`, `sheet_nook_film_b.jpg`, `sheet_lane.jpg`)

| Place | 2023 onboard (2022 car where noted) | 0.39.0 render | Verdict |
| --- | --- | --- | --- |
| 59,520-59,545 | right-hand turn, the closure across the A18 on the left, rhododendron bank right | `lap_59545.png`: closure blocks and black bales straight ahead, edge line curving right, tall bank right | **Reads as the place** |
| 2022 car 59,530 | the car runs on along the A18; the lane forks right behind a kerbed white-lined nose; post-and-rail fence left | A18 drawn as main road (plan PNG) | Right; the A18's fence is T-066 |
| 59,575-59,600 | narrow lane, edge lines both sides, blue keep-left sign left, dark timber fence right, **black-and-white kerb left** | `r/v39_59565.png`, `v39_59600.png`: lane and edge lines right; left a smooth green bank, right a flat orange-brown wall face | Width right; kerb, fence and sign missing (T-066) |
| 59,650-59,700 | tree tunnel, overgrown verges, road falling away | `v39_59700.png`: same, green bank left with a hard top edge | Reads right; the left bank is too clean |
| 59,800 | black-and-white kerbed island left, stone wall right, the wide road ahead | `lap_59800.png`: grass bank left with the TT board, hedge right | Island and wall missing (T-066) |
| 59,830 | Arai boards along the right, cones in the mouth | `v39_59820.png`: open grass right (0.38.0 had 17 m of boards) | **Regression** (2.4) |
| 59,885 | Arai air fence left, grass bank and stone wall right | `lap_59885.png`: partner boards left, bank and wall right | Right (the print is the partner board, as everywhere) |

The lane's width (6.0 m) looks right beside the 2023 frames at 59,575 and 59,600 (ESTIMATED; the edge lines in the film
sit about a car's width plus a metre apart). The film shows the road visibly falling away at 59,700; the model's lane falls
at 5.5-6.1 % there (SEEN), plausible.

### 2.3 What a driver will feel (SEEN in the build files, judgement ESTIMATED)

- **The turn at the Nook.** Heading at 1 m steps: 297.3 degrees at 59,541, 254.6 at 59,565, 251.9 at 59,570. The rate of
  turn climbs from 0.1 to 3.1 degrees a metre in 14 m and falls from 1.0 to 0.1 in about 4 m (59,566-59,570). There is a
  faint left wiggle of 0.8 degrees over 59,527-59,541 from the blend (harmless). A clothoid this short will feel like a
  flick rather than a bend that tightens. The AI's own line there has a radius of about 58 m at 90 km/h (1.1 g, my fit
  from `ai_line.csv`), using about 4 m of the 7.3 m.
- **Speed and lap time.** AI 199 km/h at 59,480 -> 90.5 at 59,555 -> 147 at 59,740 -> 70 at 59,820 (0.38.0: 174 through
  the Nook). Time 59,400-59,950: 17.68 -> 21.09 s; everywhere else identical to the hundredth. So the lap's +3.8 s is the
  Nook, not the 7 m.
- **Gradient and joins.** The lane falls steadily (-5.3 % at the Nook, -6.1 % at 59,640, -2.7 % at 59,820) with no vertical
  kink anywhere on it; the only grade changes over 1.2 % in 10 m are at the ring (59,820-59,830 sag, 794 m radius) and the
  crest into the dip (59,850-59,860), both as 0.38.0. The lane is smoother than the measured A18 it replaced (0.38.0 had a
  sag of 510 m radius at 59,800). ESTIMATED: plausible, and smoother than real; a recorded pass (B5) will add the bumps.
- **The Governor's hairpin.** AI line radius 10.2 -> 9.0 m, AI half-width at 59,850 5.18 -> 4.87 m, speed 34.8 -> 32.7 km/h
  (SEEN). The pillar island narrows the gap to 5.25 m (CHANGES). The island did not move because nothing tied it to the
  line; the line moved because the lane now arrives at a new angle. The films (2023 at 59,860) show a wide hairpin with
  the island well clear. **Recommendation: the island should follow the line** (or the line be held at the hairpin) so
  the gap stays at 0.38.0's 5.68 m; there is no measurement that says the real gap shrank. Not a blocker: at 33 km/h a
  car fits, but rigs race every kind of car and this is where they bunch.

### 2.4 The Arai boards at 59,820-59,846 R

SEEN: the survey row `59,829-59,867 R boards "blue boards, white lettering (Arai), outside of Governors Bridge"` (2023,
high confidence) is clipped 59,846-59,872 by `race_day.clip` in `config/dressing.yaml`, so only 59,829-59,846 could draw.
0.38.0 drew it (`dressing_items.csv` 59,844.0 R); 0.39.0 does not. `boards` fell by exactly 16 m. Not in
`carriageway_cleared.csv` or `barrier_cleared.csv`. The likely cause (ESTIMATED, not traced to a line): the dressing step
drops points that fall in a building footprint or that `far_setback` rejects, or the run fell under 3 m once the line moved
2 m towards the ring; the board stood on the new line's outside. **How much it matters:** looks only, 3-4 seconds at 40-70
km/h at the slowest corner of the lap, where the eye is on the right-hand edge. And 0.38.0 was already short: the 2023
frame at 59,830 shows the boards running the whole approach. T-066 should restore the row and extend it to what the film
shows, checking the 2023 film's 25-30 m station offset here first. The hedge on the right that 0.38.0 had at 59,820 is
also gone; the film check's 59,830 R row ("dense green bank with ivy ... blue Arai barrier") now reads `wall@4.9`.

### 2.5 The pad and the fix for the failed first start

- The Nook pad is 1,876 m2 in the log (`junction_layouts`: 1,867 + 8.5 m2). I did not trace the 8.5 m2 piece; at that size
  it is most likely the sliver between the lane's and the A18's edges at the split, kept because the crumb filter drops
  only pieces under 2 m2. Cheap to check by drawing the pad on the plan PNG (T-066 item).
- **`close_slivers` is sound.** It tries three closings and keeps the first that is not empty and keeps 98 % of the area,
  else the pad as it was; a closing never loses area, so the 98 % test only rejects failures. The worst case is a pad with
  its slivers, which draws. And an empty pad now stops the build by name (`a9f25a2`). Good.
- **Two other grow-and-shrink calls carry the same risk, unguarded:**
  - `pipeline/junction_layouts.py:286`, the corner fillets (`u2.buffer(r).buffer(-r)`). If the shrink fails the fillet is
    empty and the corner silently loses its rounding: looks only, visible as a sharp kerb corner.
  - `pipeline/collision.py:112`, every collision solid (`shape.buffer(close, mitre).buffer(-close, mitre)`). If the shrink
    returns empty, that object gets **no collision** and nothing says so: a car could pass through a wall or barrier.
    Same fix as `close_slivers` (check, fall back to the unclosed shape), plus a count in the log of drawn solids with no
    proxy. This is the one reliability item I would do before a Sim Centre release.

## 3. The far land (T-059)

- **Whole land from the Mountain (SEEN).** 53,540 m triple and 56,790 m, game draw rule, both builds side by side
  (`sheet_53540.jpg`, `sheet_56790.jpg`): 0.38.0 shows a bright cyan sheet in the land ahead-right at both; 0.39.0 shows
  land with fields and hedges. No step or seam is visible in either view at this size.
- **Near ground poking through: none seen** in the five views I rendered with ground cut at 3 km, nor in T-059's twelve.
  The design guarantees it (no fill node above the near ground: `fill_nodes_above_near_ground 0` in the log).
- **The 6 m margin is sound.** T-059's depth figure (about d^2 / (0.5 x 2^24): 1.1 m at 3 km, 3 m at 5 km) is the right
  order for a 24-bit buffer, and at the grazing angles where it matters the gap along the view ray is larger than 6 m, not
  smaller. The 334 shore nodes held at 0.3 m ASL are the only places under 6 m, and they are flat.
- **The step (ESTIMATED, the thing to watch in the game).** Each fill node sits 6 m under the *lowest* near ground within
  210 m, so on any slope the fill sinks by about slope x 210 m: median 26.6 m, 95 % 88.8 m, max 148.5 m (log). The near
  ground is drawn whole while its centre is within 3 km, in pieces up to about 2 km across, so as the car moves whole
  pieces switch off and the land behind them drops by tens of metres at once. From the Mountain that is a patch of hillside
  4-5 km away sinking and changing shade. In 0.36.0 the same pop showed sea, which was far worse, so this is a clear gain.
  If Chris sees it: a smaller `reach_m` or a low percentile instead of the minimum would cut the drop, at the cost of a
  thinner margin (test against the same poke-through set).
- **`draw_budget` against the exporter (SEEN).** `windows/export_gmt.py` gives every GMT whose `.scn` line has no `LODOut`
  the range 0-3,000 m (`lods.get(name, (0.0, 3000.0))`). In the 0.39.0 `.scn` the meshes without `LODOut` are Terrain,
  RaceSurface, SideRoads, Water, PitLane, VergeL/R and the collision kinds. `draw_budget` treats exactly these as ground
  (`kind == "ground"` covers RaceSurface, SideRoads, Water, PitLane and the verges in `objects.csv`; Terrain by name) and
  counts the whole piece while its centre is within 3,000 m. No object has more than one material (SEEN: 14,659 objects in
  the OBJs, none with two `usemtl`), so one object is one draw call. **So 1,013,313 triangles / 717 objects is a fair count
  of what the game is asked to draw.** Still pessimistic: a 180-degree half-plane against the rig's real view (about 142
  degrees across three screens) and a generous "in front" test for ground. Still optimistic: shadow passes (casters
  re-drawn into the shadow map, and the 372 shadow-hull objects not counted at all), and if the game draws the three
  screens as three views, up to three calls per object. Only the fps run settles the last two.

## 4. Frame rate and leaf area

| Station | 0.38.0 screens | 0.39.0 | Where (SEEN, `alpha_cost.py`, bands) | 0.36.0 fps there (1 % low, test PC) |
| --- | --- | --- | --- | --- |
| 2,250 | 9.70 | **11.88** | crowns <=25 m 1.60 -> 2.37; clusters 25-50 m 0.50 -> 0.96 | 2.0-2.5 km: 95 (**fails** 110) |
| 59,700 (lane) | 18.53 (A18) | 17.12 | crowns 11.7 (3.4 within 25 m), clusters 3.8 | 59.5-60.0 km: 116 |
| 13,850 | 14.12 | 13.33 | (CHANGES) | 13.5-14.0 km: 93 (fails) |

- **The Nook lane (ESTIMATED): low risk.** It is the leafiest view checked, but 0.36.0 drove the A18 there at 18.5
  screens and held 116 fps (1 % low) on the test PC. The lane is slightly less. Objects in view are few (45 near).
- **2,250 m (ESTIMATED): the real risk.** +2.2 screens, nearly all in trees within 50 m, at the place that already failed.
  At the 0.38.0 review's rate (about 0.2 ms a screen on the test PC at the worst place) that is about +0.4 ms; on the 3080
  rig at 5,760 x 1,080 more. Within the 60 fps pass mark on the rig very likely; the 110 fps test-PC mark less likely.
- **What to measure first on the next run:** 2.0-2.5 km and 13.5-14.0 km, Full detail, 1 % lows, then the same with
  `TreesNear` cut to 200 m, so the cost of the near trees is measured, not guessed. Then 59.5-60.0 km and Ramsey
  (37.5-40.5 km) as the far-land check. T-002.

## 5. Hedges round 2 (T-058) and small faults (T-007)

- **Handley's 18,470 (SEEN, `sheet_edges1.jpg`):** the left is open grass with a tree, the verge green; the right a 3 m
  hedge. Matches both films in layout. The 2023 film's right hedge is untidy hawthorn in blossom; the model's is a smooth
  dark mass (T-063). A grey block stands at the right road edge in the render; not checked.
- **Laurel Bank 13,720 (SEEN, `sheet_edges1.jpg`):** T-007 swapped the sheer shale face for a sod bank, but the bank now
  reads as a low, clean green hedge about 1 m high. Both films show a tall, steep earth-and-rock cutting (ESTIMATED 3-5 m)
  with grass and ferns. Closer than a shale wall, still not the place. To T-013 (banks and cuttings).
- **Ballacraine approach 12,195 (SEEN, `sheet_edges2.jpg`):** the rubble wall with its grass top is back on the left, as the
  2022 film shows. The film check's 12,210 L regression is cleared (SEEN in the regressions list). Closed.
- **Glen Vine 5,920:** the horizontal seam on the tall hedge (0.38.0 review) is not visible in `r/v39_5920_tri.png`. Garden
  shrubs elsewhere were not checked here; T-058 itself called them "small green cones".

## 6. Shopfronts, conifers, tarmac

### 6.1 Parliament Square 38,140 (T-054; SEEN, `sheet_38140.jpg`)

The model shows the LUXE and hutch shopfronts and the lamp island with blue bollards. **The Swan was not changed**: T-054's
own log says "Not changed: the Swan", and the render shows a grey-green house and white wall where the 2023 film has a
cream rendered pub with "THE SWAN" in black. The Town Hall's front is out of the straight-ahead view, so I could not judge
its gable. The course's black-and-white kerb at the Swan corner (film) is still plain kerb with double yellows (T-061).

### 6.2 Conifers (T-060)

SEEN: the atlas-trim warning is gone (0 lines in 0.39.0's log, 1 in 0.38.0's), and the slim cypress columns visible in
`crop_5920_cypress.png` have rounded edges. Not confirmed at the test place itself, because the cypresses there moved
(finding 5).

### 6.3 The woods move between builds (T-065)

Two SEEN cases now: Glen Vine's two cypresses (present in 0.38.0, gone in 0.39.0) and 2,250 m's near trees (+2.2 screens).
Every build reshuffles woods downstream of any change, which (a) shifts frame cost unpredictably, (b) moves trees the
film check and the renders were tuned against, and (c) means a "fix" can vanish or appear without anyone touching it.
Stable per-place random numbers are a prerequisite for trusting any tree or fps comparison between builds.

### 6.4 Tarmac grain (T-040; SEEN, `sheet_tarmac.jpg`, 47,000 m, lens 35 mm, both builds)

Near road (crop at 3-10 m): luminance spread 13.6 -> 9.9 (-27 %), 99th percentile 1.32 -> 1.18 of the mean. The white
flecks are fewer and the chips still read as stone. **Not too strong:** beside the 2023 frame at 47,000 the real road is
still darker and smoother than either build. The only risk is the game's mip filtering at HDR off, which offline cannot
show; Chris's eye on the Mountain decides.

## 7. Reliability

- Build log: one warning, as in every build since 0.37.0 (verge mesh overlaps itself at a tight bend). Pre-flight 0
  problems; tests 546 (CHANGES).
- `.scn`: 16,343 instances (0.38.0: 16,218). New: Shrubs +109 (T-058 garden shrubs), RoadAge +23, Terrain +2; FarHedges
  -10 (T-007 short lines dropped). Horizon tiles keep `LODOut` 41,168 m, `CollTarget=False`. Clip 40,000 m.
- **AIW:** 12,158 waypoints, lap 18:47.8. The AI line at the Nook keeps inside the half-width (offsets -2.35 to +1.70 on
  3.0-3.65 m); at the hairpin 4.14 m on 5.44 m, as 0.38.0. Nothing that would strand the AI. ESTIMATED: the sudden 200 -> 90
  km/h braking at the Nook is a new place for AI pile-ups in a pack; watch it in Chris's first race session.
- **Timing:** stations stay along the old line, so the lane's 7 m are spread over 290 stations (2.4 % longer spacing). The
  sector and finish gates are far from the span (SEEN: `xsector*` stations unchanged), so no split moves. Lap distance
  reported by the game will read 7 m short of the path driven: harmless.
- **Collision solids** could silently lose their collision if a shrink fails (section 2.5): the one new reliability
  finding.

## 8. Corrections to the coordinator

1. CHANGES "Beside the road": "the Town Hall and Swan fronts at 38,140 m" is wrong for the Swan; T-054 did not touch it.
2. CHANGES "To check in the game" 2: "the hairpin entry ... should feel as before" undersells both ends. The Nook becomes a
   90 km/h corner (0.36.0: 175) and the hairpin is 1 m tighter in the AI's line (10.2 -> 9.0 m). All of the lap's +3.8 s is
   in 59.4-59.95 km.
3. CHANGES "every other row of the lap is identical": six `z_up` rows outside the span differ by 1 mm. Harmless; reword or
   compare at 1 cm.
4. CHANGES and T-060: the 2,250 m rise is the woods reshuffling, as said, but it is in trees within 50 m of the road at the
   place that already fails, so it is the first thing for the fps run, not a side note.
5. T-007 "Laurel Bank's face as a sod bank": built, but it reads as a 1 m hedge, not the films' tall cutting.
6. T-060 "a true after-render at 5,920 m needs the 0.39.0 lap build": the lap build no longer has those cypresses there.

## 9. The 0.38.0 review's plan

| 0.38.0 plan item | Now |
| --- | --- |
| 1 Vertex colour test (B1) | **Open** (Chris) |
| 2 Export and drive with fps A/B | **Open**; 0.39.0 is now the build to export |
| 3 T-059 ground beyond 13 km | **Closed** by a better design (fill under the near ground; count fixed) |
| 4 Conifer card box | **Closed** in the log; not confirmed at its place (finding 5) |
| 5 Ballacraine approach wall | **Closed** (SEEN) |
| 6 Conifer fill at Glen Helen | Explained as woods reshuffle; T-065 open |
| 7 Ballacraine HONDA fence | Partly: a fence along the hotel, in partner print, not white HONDA |
| 8 Film check reads `mouth_fixes`; stale rows | Open (T-004) |
| 9 Black-and-white kerbs | Open (T-061) |
| 10 Signpost race blocks | Open (T-062) |
| 11 Hedges round 3 | Open (T-063) |
| 12-13 Sea, coast, moor colour | Open (T-064) |
| 14 Parliament Square fronts | Partly: shopfronts built; the Swan not |

## 10. The delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a steady 60 fps (120 the aim)
on the Sim Centre's RTX 3080 rigs at 5,760 x 1,080. Ranked by how far each holds the course back; Chris's order decides
ties (junctions, trackside foliage, distant Mountain views, then the rest).

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Nothing since 0.36.0 seen in the game** | Three builds of junctions, foliage, far views and vertex colour unexported; the look depends on vertex colour, unproven | 1, 9 |
| 2 | **Frame rate unmeasured at the failing places** | 2.0-2.5 km +22 % leaf area within 50 m; 13.5-14 km still at 13.3 screens; no run since 0.36.0 | 4 |
| 3 | **Woods not stable between builds** | Trees and their cost move with every change; fixes vanish (Glen Vine cypresses) | 6.3 |
| 4 | **Junctions: the Nook and Governor's finished** | Arai boards lost; planted island and black-and-white kerbs; fences; roundabout arms; hairpin gap narrowed; turn-in abrupt | 2 |
| 5 | **Junction details elsewhere** | The Swan's front; black-and-white kerbs at Signpost and Parliament Square; Signpost blocks; HONDA fence colour | 6.1, 9 |
| 6 | **Hedges and banks** | Hedge faces a plain dark mass, no blossom or growth through; Laurel Bank cutting too low | 5 |
| 7 | **Mountain far views** | The fill's sinking band at 3 km unproven in the game; sea and far coast too light; open moor colour | 3, 9 |
| 8 | **Silent failures in the pipeline** | Collision shrink unguarded; fillet shrink unguarded; film check reads stale race rows | 2.5, 9 |

### Plan

Size S is under half a day; M is one to two days. Each item is one task.

| # | Lane | Item | What to do | Done when | Size | Task | Owner needed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | platform | Vertex colour test | Material Editor in installed 0.36.0, one STANDARD and one BLEND material to `AlbedoMultiply` | No stall; colours show | S | T-053 | **Chris** |
| 2 | platform | Export and drive 0.39.0 with fps capture | Export, install; capture 2.0-2.5, 13.5-14.0, 37.5-40.5 and 59.5-60.0 km; then `TreesNear` at 200 m and again at 2.0-2.5 km | fps by place and the near-tree cost measured | S | T-002 | **Chris** |
| 3 | edge | Stable woods | Per-place random numbers for tree placement and thinning | A change before 13 km moves no tree after it; 2,250 and 13,850 m alpha the same across two builds | M | T-065 | no |
| 4 | road | Nook lane finish | Restore and extend the Arai boards 59,800-59,846 R to the film; the planted island and black-and-white kerbs; fences; the 8.5 m2 pad piece | Renders 59,600, 59,800, 59,830 beside the 2023 frames | M | T-066 | no |
| 5 | road | Governor's island follows the line | Move or re-place the pillar island with the lane's new entry, gap back to 5.68 m or more | Width at the island at least 0.38.0's; AI line radius back near 10 m | S | T-066 | no |
| 6 | road | Nook turn-in feel | After Chris's drive: if the turn feels like a flick, lengthen the blend before 59,545 and after 59,565 within the OSM lane | Chris's word; turn rate rising over 25 m or more | S | new | **Chris** (drive) |
| 7 | platform | Guard the collision closing | Check the result of the grow-and-shrink in `collision.py` and the fillets in `junction_layouts.py`; log drawn solids left with no proxy | Count printed in the log, zero lost | S | new | no |
| 8 | objects | The Swan's front | Cream render, black "THE SWAN" lettering, as 2023 775.7 s | Render 38,140 beside the frame | S | T-035 | no |
| 9 | road | Black-and-white kerbs | Signpost, Parliament Square's Swan corner, the Nook lane's left from 59,590 | Renders beside the 2023 frames | S | T-061 | no |
| 10 | edge | Laurel Bank cutting | Raise 13,700-13,760 L to a steep 3-4 m earth-and-rock face with grass and ferns | Render 13,720 beside 2022 838.5 s and 2023 283.1 s | S | T-013 | no |
| 11 | edge | Hedges round 3 | Light on top, thorn and trees breaking through, blossom; Handley's right as first test | Sheets at the T-014 places | M | T-063 | no |
| 12 | far | The fill's step, if seen | If Chris sees land sinking at 3 km: smaller `reach_m` or a low percentile; re-run the poke-through set | Chris's word; no poke-through | S | T-064 | **Chris** (look) |
| 13 | far | Sea, coast and moor colour | As the 0.38.0 plan 12-13 | Chris's word; renders 52,212, 54,200 | S | T-064 | **Chris** (look) |
| 14 | platform | Film check reads `mouth_fixes`; stale rows | As 0.38.0 plan 8; add the Nook rows once T-066 settles the 2023 offset | Like-for-like regressions back to the known ones | S | T-004 | no |

**Order:** 1 and 2 first; they need Chris and decide what matters next. Item 3 before any more tree or fps tuning, because
without it every comparison between builds is noisy. Items 4, 5 and 7 are the next road and platform jobs; 6 waits for the
drive. Items 8-11 are the next junction and foliage steps; 12-14 follow Chris's look from the Mountain.
