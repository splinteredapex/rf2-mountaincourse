# Crossfall and banking: data/crossfall.csv

What the road's tilt and crown are, per map station, where each figure comes from, and which channels passed
their tests. The table is rebuilt by `tools/crossfall_table.py` and read by `pipeline/road_crossfall.py` (switches
`road.crossfall_*` in `config/course.yaml`, parameters in `config/track.yaml` `camber.banking`).
First written 15 Dec 2026 from the 13 Dec car runs and the 2022 car film.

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

| Channel | Gate | Result 15 Dec |
| --- | --- | --- |
| Measured, both ways | use where abs(tilt) > 2 sigma, or the road is shown flat within 1 % (abs(tilt) + 2 sigma <= 1.0 %) | 10 bins (100 m) use |
| Measured, one way | use only where sigma <= 1.0 % and a departure abs(tilt) > 2 sigma, one sign, lasts 40 m or more | **0 m**: no one-way bin has sigma <= 1.0 (smallest 1.31 %) |
| Film | one constant tuned on map 0-6,000 m, tested once on 6,000-12,200 m; pass = r >= 0.6 and RMS <= 1.5 % after 50 m smoothing | **FAIL** (r -0.06, RMS 1.83 %): no film row anywhere |
| Rule for unmeasured bends | fit on the measured bends of one half, test on the other, both ways round; ships only if it beats crown-only on the held-out bends in both folds, 6 or more bends per half | **FAIL** (one fold of two): off |
| Reserved | Selborne Drive 1,560-1,805 m held for Chris; Quarterbridge 1,908-1,988 and Braddan Bridge 2,586-2,666 held (the car's path round the junction is not the course line) | held |

**Post-hoc hold (added after the first run, so marked as such):** a both-way bin within 100 m of where one
direction's coverage ends is held. The first run passed 2,700-2,790 m (+3.8 %) and 59,990 m (-2.0 %); both are where
the race pass starts or ends, and there the race reading ramps to +8.6 % and -6.2 % left-lane slope with a negative
crown (-2.2 %), which is the car joining or leaving the road, not the road. A hold can only keep the road as built.

## Results (15 Dec 2026, runs of 13 Dec)

**Measured rows in use (MEASURED, both ways, 100 m in all):**

| Map m | Place | tilt % | sigma % | Reading |
| --- | --- | --- | --- | --- |
| 940-970 | bottom of Bray Hill (right-hand sweep) | +1.98 | 0.8-1.0 | banked into the right-hander; race +1.2 to +1.8, reverse +2.3 to +2.8 |
| 1,810-1,820 | after Selborne, before Quarterbridge | +1.94 | 0.92 | one bin: likely noise |
| 2,490-2,550 | approach to Braddan Bridge (left) | -2.04 | 0.92-0.98 | banked into the left-hander; race -0.7 to -1.3, reverse -2.5 to -3.6 |

Weak result, stated plainly: with no true tilt at all, about 4.6 % of bins pass a 2-sigma gate by chance. 10 of
the 299 both-way bins outside the holds passed (3.3 %), so the count is no more than chance gives. The two runs of
3 and 6 bins agree in sign in both directions, which noise at 20 m smoothing rarely does over 60 m, so Bray Hill and
Braddan approach are probably real; the single bin at 1,815 m probably is not. Features shorter than 80 m are
attenuated by the measurement (40 m about 55 %, 20 m about 30 %; MEASURED with injected pulses), so these tilts are
lower bounds in magnitude.

**Measured against the guides' rows** (mean over the row +/- 40 m; sigma not reduced for averaging):

| Guide row | Guide (built) | Measured | Verdict |
| --- | --- | --- | --- |
| Selborne Drive 1,560-1,680 | +0.46 % | +1.49 +/- 0.92 (both); +3.6 to +3.9 over 1,670-1,780, crown about 0 | same direction, larger: **Chris decides** (rows held) |
| Quarterbridge exit 1,960-2,060 | -2.92 % | -0.39 +/- 0.92 (both) | 2.8 sigma apart, but partly inside the roundabout hold: the guide still acts |
| Greeba Castle (right) 9,380-9,460 | -2.66 % | +0.22 +/- 1.46 (reverse) | 2.0 sigma: consistent |
| Appledene 9,880-10,080 | -2.65 % | +0.28 +/- 1.44 (reverse) | just over 2 sigma: contradicts; one way only, so the guide still acts until a race pass |

Black Dub, Sarah's Cottage, Douglas Road Corner, Glen Tramman, Sky Hill, Whitegates, Keppel Gate: no measurement.

**Film (FAIL).** Mount constant tuned on 0-6,000 m: -0.86 % (227 smoothed points, r 0.61, RMS 2.18 %). Test half
6,000-12,200 m: r -0.06, RMS 1.83 % on 82 smoothed points (126 good or fair windows). With one shift of up to 20 m
per anchor gap (20 gaps, chosen to fit best): r 0.16, RMS 1.77 %. Chance (the measured series displaced 500-6,000 m
along the road, 45 offsets): median r 0.05, 95th percentile r 0.73; median RMS 1.92 %, 5th percentile 1.12 %. The
test score is what chance gives. Caution: chance itself reaches r 0.73 one time in 20 on so few independent points,
so even a pass on this half would have been weak evidence. The film rows stay out of the table (`out/crossfall/
film_roll.csv` is scratch). The test compares against reverse-only measurement (crown assumed) on the test half;
that adds about +/- 0.8 % of crown error to the reference, not enough to explain r near 0.

**Rule (FAIL).** 21 measured bends (radius under 400 m, 92 bins), split at the median station. Fold 1: gain 120 %.m,
held-out RMS 2.11 % against 2.41 % crown-only (beats). Fold 2: gain 340 %.m, 3.01 % against 2.87 % (loses). All
bends: gain 170 %.m; mean tilt into the bend +1.67 % (MEASURED, before the 70 % recovery loss, so about 2.4 %
ESTIMATED). The bends are banked into the turn on average, but the amount does not follow curvature well enough to
predict a held-out bend. `crossfall_rule` stays false. If it is ever tried, the fitted parameters are: smooth_m 20,
gain_pct_m 170, cap_pct 4.0, ignore_radius_over_m 400 (ESTIMATED; not shipped).

## Coverage of the 60,799 m lap (15 Dec)

| What acts | Metres |
| --- | --- |
| Measured both ways (use) | 100 |
| Measured one way (use) | 0 |
| Film | 0 |
| Guide rows (legacy block, ranges only, eases not counted) | 1,444 |
| Rule | 0 |
| Bare 2.5 % crown | 59,255 |
| Measured but held (both ways / one way) | 3,500 / 8,530 |

## Recommended switches

`crossfall_table: true`, `crossfall_measured: true` (100 m acts; Bray Hill and Braddan approach), `crossfall_film:
false` (no film rows exist; true changes nothing either), `crossfall_guide_rows: true` (none are `use`), `crossfall_rule:
false`. With these the road changes from 0.35.1 only at 940-970, 1,810-1,820 and 2,490-2,550 m (plus 30 m eases).

## What the generator does with the table (checked 15 Dec on a test build)

- Switches as shipped in `config/course.yaml`: `crossfall_table` true, `crossfall_measured` true, `crossfall_film`
  **false**, `crossfall_guide_rows` true, `crossfall_rule` false. The rule's fitted values are recorded in
  `config/track.yaml` `camber.banking.rule` and not used.
- The crown can only be lowered from 2.5 %: a row's crown above 2.5 % is clipped (Bray Hill's measured 2.8-3.0 %
  acts as 2.5 %). The crown of a `use` row has no gate of its own; it is noise-limited (about 0.9 % per bin).
- Result on the lap (MEASURED, profile and built test lap): 249 stations change, at most 12.7 cm at a road edge
  (Braddan approach), tilt changing at most 0.114 %/m; centre line, plan, width, paint gap, kerb joints and AI
  waypoint heights as before. Details and "what to feel": `docs/windows-findings.md`, "15 Dec night".

## What is ESTIMATED

- The absolute crown everywhere (2.5 % assumed: the mount is each run's mean attitude).
- The crown in both-way rows (relative to the stretch mean, assumed 2.5 %).
- The guide rows' magnitudes (the guides give no angle).
- Body roll in the measurement (2.56 +/- 2.70 %/g), which is +/- 0.5-1 % of tilt in a 0.2-0.4 g bend.
- The post-hoc pass-end hold width (100 m).

## How to add a run

1. Record the run (protocol in the measurement report: parked both headings at start and end, car-park circles,
   each stretch both ways mid-lane without touching the phone).
2. `python tools/car_run_crossfall.py work/car_runs/<run> [<run> ...] --out out/crossfall --widths <build>/centreline.csv --table data/crossfall_measured_<yyyymmdd>.csv`
3. `python tools/crossfall_table.py` merges every `data/crossfall_measured_*.csv` (inverse variance within a
   direction; a race and a reverse estimate average with equal weight, which cancels the crown assumption), applies
   the same gates, reruns the film and rule tests, and rewrites `data/crossfall.csv` and
   `out/crossfall/crossfall_table_report.json` (coverage in metres under `coverage`).
4. `python -m pytest -q tests/test_crossfall_table.py`. Do not move a gate to suit a result; a new hold is written
   here with its reason and marked post-hoc.

Sources: phone accelerometer and GNSS, Chris's car runs 13 Dec 2026 (private, `work/car_runs`; only station-keyed
tables are committed); 2022 car onboard film (`work/video_car2022`, reference only, frames never committed);
published guides via `data/pace_events.csv`, `data/road_events.csv`, `config/track.yaml`.
