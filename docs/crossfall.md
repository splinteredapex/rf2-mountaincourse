# Crossfall and banking: data/crossfall.csv

What the road's tilt and crown are, per map station, where each figure comes from, and which channels passed
their tests. The table is rebuilt by `tools/crossfall_table.py` and read by `pipeline/road_crossfall.py` (switches
`road.crossfall_*` in `config/course.yaml`, parameters in `config/track.yaml` `camber.banking`).
First written 15 Dec 2026 from the 13 Dec car runs and the 2022 car film; review findings settled the same night
(post-hoc holds and terms below, each marked so).

**17 Dec: 25 bends are now banked**, from Chris's lap both ways on 16 Dec (`car-run-20261216.md`): one mean tilt per bend
(`data/crossfall_bends_20261216.csv`, source `measured_bend`, switch `road.crossfall_bends`). Gate: both ways, into the
bend by more than 3 sigma with no credit for body roll (tier A, 23 bends), or over a guide's adverse row (tier G, 2
places). Tier B (2 sigma, 33 bends) is `held`. The guides' adverse cambers are off too (`config/track.yaml` `camber.guide_rows`; Chris: measurement over
driver notes), except Selborne Drive. The per-10 m channel below is unchanged: none of its rows acts.

## Conventions

- **Stations** are map stations (`map_station_m`): distance along the current `data/course_centreline.csv`, the
  `s_map` frame of `pipeline/build_track.py`. MEASURED: the built 0.35.1 lap's `map_station_m` matches the current
  centreline to a median of 0.07 m (95th percentile 0.39 m). The car profile and the film windows use the same frame.
  The guides' rows (reference trace, `data/centreline_v1.csv`) are moved with `pipeline/restation.py`.
- **tilt_pct**, race direction: + = the LEFT side up, the road falls to the right. A right-hander banked into the
  bend has tilt > 0, a banked left-hander tilt < 0. **crown_pct**: the fall from the centre line to each edge.
  Height at offset o (left +) = z_centre - crown |o| + tilt o.
- A race-direction pass in the left lane sees vehicle-left-up = tilt - crown + mount; a reverse pass sees
  -tilt - crown + mount. Half the difference of the two is the tilt, free of the mount and the crown.

## The table

`map_station_m, tilt_pct, crown_pct, source, confidence, seen_or_estimated, status, note`

- `source`: `measured_both` (accelerometer, both directions), `measured_one` (one direction), `film`, `guide`.
- `status`: `use` rows act on the road; `held` rows are recorded and do not act.
- `crown_pct`: both-way rows carry the crown from the two lanes (the stretch's mean crown is assumed 2.5 %, so the
  absolute crown is ESTIMATED). One-way rows carry 2.5 %, the measurement's own assumption: that keeps the driven
  lane's measured slope (blank would let the consumer lower the crown under banking, which the run did not measure).
- Guide rows are written as `held`, one at each end of their range, tilt = 3 % (or the row's own) x tanh(curvature
  x 300 m) at mid-range. **They still act**, through the legacy camber block in `build_track.py`, exactly as in
  0.35.1. They are in the table so that the measurement and the guide sit side by side.

## Gates (fixed before any result was seen)

| Channel | Gate | Result 15 Dec, after the review |
| --- | --- | --- |
| Measured, both ways | use where abs(tilt) > 2 sigma, or the road is shown flat within 1 % (abs(tilt) + 2 sigma <= 1.0 %) | **0 m use** (first run: 100 m; see "Post-hoc holds" and "Results") |
| Measured, one way | use only where sigma <= 1.0 % and a departure abs(tilt) > 2 sigma, one sign, lasts 40 m or more | **0 m**: no one-way bin has sigma <= 1.0 |
| Film | one constant tuned on map 0-6,000 m, tested once on 6,000-12,200 m; pass = r >= 0.6 and RMS <= 1.5 % after 50 m smoothing | **FAIL** (r -0.18, RMS 2.34 %): no film row anywhere |
| Rule for unmeasured bends | fit on the measured bends of one half, test on the other, both ways round; ships only if it beats crown-only on the held-out bends in both folds, 6 or more bends per half | **FAIL**: only 7 measured bends left outside the holds (12 needed); off |
| Reserved | Selborne Drive 1,560-1,840 m held for Chris (1,805-1,840 added post-hoc); Quarterbridge 1,908-1,988 and Braddan Bridge 2,586-2,666 held (the car's path round the junction is not the course line) | held |

**Post-hoc holds and terms (added after results were seen, so marked as such in the code and in each row's note).**
A hold can only keep the road as built.

- **Pass end** (first run): a both-way bin within 100 m of where one direction's coverage ends is held. The first run
  passed 2,700-2,790 m (+3.8 %) and 59,990 m (-2.0 %); there the race reading ramps to +8.6 % and -6.2 % left-lane
  slope with a negative crown (-2.2 %): the car joining or leaving the road, not the road.
- **Stop** (review): the measurement flags every bin within 100 m of an on-course stop (speed under 2 m/s for 5 s or
  more); flagged bins are held. A pass that restarts inside the other passes' coverage is not a coverage end, so the
  pass-end hold missed Bray Hill bottom (below). 40 bins are flagged, at 240-440 and 840-1,040 m.
- **Selborne tail** (review): the Selborne hold runs to 1,840 m, where the plateau's race reading is back to its
  baseline (6.7 % at 1,745, 3.7 at 1,805, 2.7 at 1,815, 1.6 at 1,825, 0.8 at 1,835, 0.4 at 1,845 m; reverse flat at
  0.9-1.2 %).
- **Isolated** (review): a both-way departure (abs(tilt) > 2 sigma) needs a neighbouring 10 m bin that departs with
  the same sign; a single bin is held.
- **Lane** (review): a car within 1 m of the map line, or over it, straddles the crown, so its reading loses the
  -crown term the method assumes. Such bins are flagged `lane`: their sigma takes crown/2 (1.25 %) both ways, or the
  whole crown (2.5 %) one way, in quadrature, and their row carries crown 2.5 %, not the two-lane crown. 124 of the
  360 both-way bins and 229 of the 906 one-way bins are flagged (MEASURED offsets from the map line; a map line off
  the true road centre would flag bins wrongly, which only holds more).
- **Body roll sigma** (review): sigma_k is widened by the spread (SD) of all 8 body-roll estimators, 5.24 %/g, to
  5.89 %/g (was 2.70). k itself is unchanged (2.56 %/g).

## Results (15 Dec 2026, runs of 13 Dec, after the review)

**No measured row acts.** `data/crossfall.csv` has 820 rows, all held: 235 both-way and 561 one-way measured rows
(7.96 km at sigma <= 1.5 %, against 12.13 km before the lane and body-roll terms) and 24 guide rows. The three places
the first run banked are held, each for a reason now written in its row:

| Map m | Place | tilt % (MEASURED) | Why held now |
| --- | --- | --- | --- |
| 935-975 | bottom of Bray Hill (right-hand sweep) | +1.2 to +2.3, sigma 0.8-1.2 | **stop**: a race pass restarted just before these bins after a stop. At rest there the tilt reads -0.27 % against +1.09 moving; the race contribution jumps to +4.2 and +2.4 % in the two bins after the restart, while the car accelerates. The single reverse pass alone reads +2.3 to +2.7 % |
| 1,805-1,835 | after Selborne, a straight | +1.0 to +2.5 | **Selborne tail** (and 1,815 m would also be **isolated**) |
| 2,495 | approach to Braddan Bridge | -1.88, sigma 0.92 | **isolated**: 2,505-2,555 m are lane-flagged (the race car within 1 m of the map line), sigma 1.56-1.73 % against a tilt of -2.0 to -2.1 %, and drop out of the committed table (sigma > 1.5) |

Lane bias, for the next run: where the race car straddles the crown its reading lacks -crown, so the both-way tilt
reads crown/2 *higher* (more positive) than the truth. At the Braddan approach that would make the true tilt more
negative, about -3.3 % rather than -2.1 %: the lane term cannot explain the banking away; it only makes the reading
too uncertain to use. At Selborne it is the reverse car that sits within 1 m of the line (1,645-1,775 m), so
the +3.9 % there would read crown/2 low. A clean both-way pass, each car in its own lane, settles both.

**Body roll (review finding).** Every first-run use row needed k >= 0. Sweep, k fixed, sigma_k 2.70, both-way bins
over 300-2,700 m passing abs(tilt) > 2 sigma outside the original holds, lane term in (MEASURED, `out/crossfall/k_sweep.py`):

| k %/g | -7.3 | -3.0 | 0 | 2.56 (used) | 5.0 | 7.5 |
| --- | --- | --- | --- | --- | --- | --- |
| bins passing | 1 (1,815) | 1 | 3 | 5 | 6 | 6 |
| Bray 940-970 mean % | +1.37 | +1.64 | +1.82 | +1.98 | +2.13 | +2.28 |
| Braddan 2,490-2,550 mean % | -1.41 | -1.69 | -1.88 | -2.04 | -2.20 | -2.36 |

The estimators disagree: IV +1.18, -1.15 (10 s high-pass), +0.57 (3 s); two-direction sum +7.47 +/- 5.77;
off-course -7.26 (run 08:03), -7.72 (08:33); tight slow turns -6.95, -1.82; the on-course fit (the known trap, it
absorbs banking) -5.86. Physical body roll leans the car outward, which is k > 0 in this convention, and the
off-course and tight-turn fits are plain fits on public roads whose bends are themselves banked, so they can carry the
same trap as the on-course fit; that would explain their negative values, but it is not shown. Until k is pinned
(car-park circles on a flat, measured surface, in the new capture protocol) the banking at Bray Hill and Braddan must
not be called measured: a k error of about 11 %/g at 0.15 g gives the same 1.7 %. The "mean tilt into the bend" of
the first run (+1.67 %) is withdrawn for the same reason.

**Measured against the guides' rows** (mean over the row +/- 40 m; sigma not reduced for averaging):

| Guide row | Guide (built) | Measured | Verdict |
| --- | --- | --- | --- |
| Selborne Drive 1,560-1,680 | +0.46 % | no row within sigma 1.5 now (lane term); out/ reading +3.6 to +3.9 over 1,670-1,780, sigma 1.55 | same direction as the guide, larger: **Chris decides** (rows held). The bend is a very gentle left (curvature +0.0011 /m at 1,700 m), so a fall to the right is to the outside |
| Quarterbridge exit 1,960-2,060 | -2.92 % | -0.29 +/- 1.01 (both) | 2.6 sigma apart, but partly inside the roundabout hold: the guide still acts |
| Greeba Castle (right) 9,380-9,460 | -2.66 % | +0.52 +/- 1.44 (reverse, 4 bins) | 2.2 sigma: contradicts, **conditional on c** |
| Appledene 9,880-10,080 | -2.65 % | +0.30 +/- 1.44 (reverse, 12 bins) | 2.0 sigma: on the line, **conditional on c** |

**One-way readings are conditional on the mount constant c (review finding).** Run 08:03 has no two-way part, so its
c comes from the prior "mean tilt zero over 4.6 km" (sigma 0.6 %). Its reverse-only bends read about 2.4 % more "into
the bend" for race left-handers than for race right-handers (9 left 3.3 %, 11 right 0.8 %, MEASURED from the bins).
That fits a constant offset in c of about -1.2 %, twice its stated sigma, or a real left/right difference; the data
cannot tell which. With that offset, Appledene and Greeba would each move by about 1.2 % and the verdicts could flip.
Every one-way verdict is so marked in its row. Fix: link run 08:03's c to run 08:33 with a parked both-headings check
(in the new protocol), or fit c with separate left and right bend terms.

**Film (FAIL).** Mount constant tuned on 0-6,000 m: -0.98 % (108 smoothed points, r 0.62, RMS 1.94 %). Test half
6,000-12,200 m: r -0.18, RMS 2.34 % on 36 smoothed points (126 good or fair windows). With one shift of up to 20 m per
anchor gap, chosen to fit best: r 0.14, RMS 2.06 %. Chance (the measured series displaced 500-6,000 m, 45 offsets):
median r 0.07, 95th percentile r 0.69; median RMS 1.65 %. The test score is what chance gives. (First run, before the
lane and body-roll terms thinned the measured series: r -0.06, RMS 1.83 %; the verdict is the same.)

**Rule (FAIL).** Only 7 measured bends remain outside the holds (radius under 400 m), 12 needed for the two-fold test,
so the rule cannot be tested and stays off. First run (21 bends): one fold of two beat crown-only. The fitted values
stay in `config/track.yaml` `camber.banking.rule`, ESTIMATED, not shipped.

## Coverage of the 60,799 m lap (15 Dec, after the review)

| What acts | Metres |
| --- | --- |
| Measured both ways (use) | 0 (was 100) |
| Measured one way (use) | 0 |
| Film | 0 |
| Guide rows (legacy block, ranges only, eases not counted) | 1,444 |
| Rule | 0 |
| Bare 2.5 % crown | 59,355 |
| Measured but held (both ways / one way) | 2,350 / 5,610 |

## Recommended switches

`crossfall_table: true` (nothing acts from the table today, so the road is the guides' tilt and the crown, as 0.35.1;
the table and its consumer stay ready for the next runs), `crossfall_measured: true`, `crossfall_film: false`,
`crossfall_guide_rows: true` (none are `use`), `crossfall_rule: false`. Two fixes from the review act on their own
switches: `guide_tilt_rate_limit: true` and `pit_spots_on_plane: true` (below).

## What the generator does with the table (checked 15 Dec on a test build)

- Switches as shipped in `config/course.yaml`: `crossfall_table` true, `crossfall_measured` true, `crossfall_film`
  **false**, `crossfall_guide_rows` true, `crossfall_rule` false, `guide_tilt_rate_limit` true, `pit_spots_on_plane`
  true. The rule's fitted values are recorded in `config/track.yaml` `camber.banking.rule` and not used.
- The crown can only be lowered from 2.5 %: a row's crown above 2.5 % is clipped. The crown of a `use` row is the
  two-lane crown only where neither car is lane-flagged; otherwise 2.5 %.
- **Guide tilt rate limit** (`road.guide_tilt_rate_limit`, review): the guides' tilt follows its bend through
  tanh(curvature x 300 m), so where the bend changes hand under a row it flipped within a few metres. At the
  Quarterbridge exit (1,964-1,982 m) that was -2.94 % to +2.47 % in 4 m, 2.25 %/m, the lap's largest twist and the same
  in 0.35.1. The guide tilt is now rate-limited to 0.15 %/m (camber.banking.table.max_rate_pct_per_m) with
  `road_crossfall.limit_rate`, which only ever cuts a peak. Result (MEASURED, profile and built test lap): the lap's
  largest tilt rate is 0.15 %/m (was 2.25); the road moves only at the Quarterbridge exit (1,900-2,099 m, at most
  15.8 cm), Whitegates (38,800-38,999 m, 5.3 cm) and Keppel Gate (54,200-54,399 m, 0.5 cm); under 1 mm elsewhere.
- **Pit spots** (`road.pit_spots_on_plane`, review): pit, garage and aux spots and the pit-lane waypoints sit on the
  strip's surface at their own offset, with or without `crossfall_table`; false gives the 0.35.1 heights (PitPos
  97-98 mm, GarPos 285-286 mm above the strip).
- Result on the test build (worktree `build/lap`, not numbered, not exported; build_track, collision, horizon,
  sound, rf2_files and aiw re-run on 16 Dec): `build_info` crossfall 820 rows read, 0 used, 0 m from the table,
  minimum crown 2.5 %, largest tilt 3.0 % (a guide row), largest tilt rate 0.15 %/m. Against 0.35.1 every RaceSurface
  vertex of the 13 sections matches in plan; heights differ only at the three guide-row places above. Centre line,
  width and plan identical. Worst 180-degree view 1,249,963 triangles and 883 objects (4 triangles fewer than the first
  branch build). AI lap 18:55.6, as the first branch build (0.35.1: 18:55.2, the difference is the guides' tilt the
  0.35.1 `.aiw` ignored). Details: `docs/windows-findings.md`, "15-16 Dec night".

## What is ESTIMATED

- The absolute crown everywhere (2.5 % assumed: the mount is each run's mean attitude).
- The crown in both-way rows (relative to the stretch mean, assumed 2.5 %).
- The guide rows' magnitudes (the guides give no angle).
- Body roll in the measurement (2.56 +/- 5.89 %/g after the review; the estimators span -7.7 to +7.5 %/g), which is
  +/- 1.2-2.4 % of tilt in a 0.2-0.4 g bend; one direction only, or (a_race - a_reverse)/2 of it both ways.
- The post-hoc widths: pass end and stop 100 m, Selborne tail to 1,840 m, lane 1 m and crown/2.
- The lane flag uses offsets from the map line, which is not the true road centre everywhere.

## How to add a run

1. Record the run (protocol in the measurement report: parked both headings at start and end, car-park circles,
   each stretch both ways mid-lane without touching the phone).
2. `python tools/car_run_crossfall.py work/car_runs/<run> [<run> ...] --out out/crossfall --widths <build>/centreline.csv --table data/crossfall_measured_<yyyymmdd>.csv`
   The measured table's columns: `map_station_m, tilt_pct, sigma_pct, passes, directions, source, flags`; `flags` is
   empty, `stop`, `lane` or `stop;lane` (review, 15 Dec).
3. `python tools/crossfall_table.py` merges every `data/crossfall_measured_*.csv` (inverse variance within a
   direction; a race and a reverse estimate average with equal weight, which cancels the crown assumption), applies
   the same gates, reruns the film and rule tests, and rewrites `data/crossfall.csv` and
   `out/crossfall/crossfall_table_report.json` (coverage in metres under `coverage`).
4. `python -m pytest -q tests/test_crossfall_table.py tests/test_car_run_crossfall.py tests/test_crossfall.py`. Do not move a gate to suit a result; a new hold is written
   here with its reason and marked post-hoc.

Sources: phone accelerometer and GNSS, Chris's car runs 13 Dec 2026 (private, `work/car_runs`; only station-keyed
tables are committed); 2022 car onboard film (`work/video_car2022`, reference only, frames never committed);
published guides via `data/pace_events.csv`, `data/road_events.csv`, `config/track.yaml`.
