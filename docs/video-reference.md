# Onboard video as a roadside reference

An onboard lap is used to log what stands beside the road (walls, hedges, banks, buildings, furniture)
and what the rider says about each corner, keyed to station along the centreline. It is a reference
for observation only: nothing from the video is copied into the track.

## Inputs
- `work/video/part_00.mp4`, `part_01.mp4`, ...: the footage, 720p, in 10-minute parts. Not committed.
  It may cut between several laps and trackside cameras; that's expected.
- Optional: a transcript of the commentary (YouTube "Show transcript" paste, .srt or .vtt).

Making the parts from the original file (on the PC, ffmpeg):
```
ffmpeg -i original.mp4 -vf scale=-2:720 -c:v libx264 -crf 27 -preset veryfast -c:a aac -b:a 96k \
       -f segment -segment_time 600 -reset_timestamps 1 part_%02d.mp4
```

## Steps
```
python pipeline/video_reference.py frames work/video/part_*.mp4   # 1 frame per second per part
python pipeline/video_reference.py shots  work/video/part_*.mp4   # cuts + one overview sheet per part
python pipeline/video_reference.py anchors                        # template: config/video_anchors.yaml
#   from the shot sheets, list onboard runs (with landmark anchors) and trackside spots
python pipeline/video_reference.py sync                           # every frame in a run/spot gets a station
python pipeline/video_reference.py sheets --step 100              # per-km sheets, every pass side by side
python pipeline/video_reference.py transcript transcript.txt --part youtube
python pipeline/video_reference.py check                          # validates the reference
```
`sync` prints the average speed between anchors and flags anything implausible (a mistyped time).
Within a run a point-mass lap model shapes the time-to-distance curve between anchors, so stations
land within roughly 20 to 60 m with anchors every few km. A run with a single anchor is placed at
model race pace (low confidence). Frames outside every run and spot (titles, crowd, pits) are ignored.

## Outputs (committed)
- `data/roadside_reference.csv`: one row per feature run. Columns:
  `station_from_m, station_to_m, side (L/R/B, race direction), feature, offset_m (from road edge),
  height_m, continuity (continuous/intermittent/single), race_only (0/1), confidence (high/med/low),
  video_t_s, notes`. Feature names are a fixed list in `pipeline/video_reference.py` (`FEATURES`).
- `data/corner_notes.csv`: corner and section notes from the commentary, paraphrased, with station.
  The raw transcript stays in `work/` (it is the rider's words).

The build reads it through `features_at(station_m, side)`. The course is built in race trim, so
race-day items (bales, air fences, barriers, banners, marshal posts) are included by default;
`include_race_only=False` turns them off.

## The Subaru lap film (2011, Mark Higgins, 19:56.7)
- The lap runs in real time through part_00 (from about 3:20) to part_02 (about 3:00), cut between
  dash, roof, mirror, wheel and aerial cameras. A lap timer is burned in bottom right.
- `clock` reads that timer once a second (rapidocr, bundled model, no downloads) and gives each shot an
  offset (lap time - video time). Readings far from the part's offset are treated as misreads.
  `config/video_anchors.yaml` holds the per-part offsets and 9 landmark anchors in lap time.
- The timer stops at 19:37.47 at the flag, about 19 s short of the official time on the end card.
  The timer is consistent with the footage, so it is the time base.
- Placement accuracy: exact at anchors; between them the lap model's error is about ±5 % of the
  stretch time, so typically within 100 to 300 m mid-stretch. The roadside log is coarse to match.

## Measuring from the roof camera (`pipeline/video_measure.py`)
Camera height from the car (WRX STI saloon roof 1.470 m + mount = 1.53 ± 0.06 m) gives the scale;
the horizon row comes from road lines. Width = pixels x height / (row - horizon). Hand picks live
in `data/road_picks.yaml`; output `data/road_width.csv` carries a 1-sigma error per value.
Pilot result: lanes ±0.2 m, full road ±0.4 m. `video_measure.py auto` recognises roof-camera shots
(their fixed bonnet and wiper band) and measures tarmac edge to edge on three rows; 23 frames pass.
The roof camera only covers about 2.3-2.5, 4.6, 8.8-9.2 and 12.3-13.4 km, so that is where widths
exist. The low dash camera can't be used: its height is unknown and its horizon sits so close to the
measuring rows that a few pixels change the width by 10-30 %. The error is mostly systematic (camera height, lens),
so more picks narrow the random part only. The build (`build_track.py`) uses measured widths with
sd <= 0.5 m and eases back to `road.width_m` within 300 m of the last measurement.

## The in-car lap (extra feature)
part_02 5:32 to part_04 5:33 is the same lap (06/06/2011) filmed uncut from inside the car, no
timer. It is a `run` spanning parts (`from`/`to` in film time, `part_length_s` 600.023); its anchors
are the edited film's lap-clock anchors scaled to its length (1201 s vs 1177.5 s), checked by eye at
Ballaugh Bridge. Continuous coverage filled gaps where the edit cut to aerials (Mountain section).
part_04 from 5:40 starts Lap 2 (09/06/2011, 20:29) in further parts.

### Race-day kit density and offsets (2026-12-07)
Race-only rows were logged from the in-car lap every ~150 m (149 rows). Offsets and heights are by type,
because the dash camera can't measure them: barriers and bales 0.5 m from the edge (0.9-1.0 m high),
air fences 1.0 m (1.6 m), banners 0.3 m (1.0 m), spectator fences 2.0 m (1.2 m), marshal posts 3.0 m (2.2 m).
Placement is ±100-300 m between anchors; red-white padded poles are logged as single straw_bales.

### Whole film, parts 00-07 (final)
- part_00 3:20 - part_02 3:00: timed roof/dash lap (clock OCR, 9 anchors) -> placed.
- part_02 5:32 - part_04 5:33: uncut in-car lap (interior cam, no clock, 7 anchors) -> placed; source of the dense race-day log.
- part_04 5:40 - part_06 7:00: "Lap 2" (20:29), edited aerials, chase and bumper cam, no clock. Only 6 clearly recognised
  shots are pinned as spots (grandstand, Quarterbridge, Braddan, Parliament Square, Ramsey Hairpin, finish aerial).
- part_06 7:10 - 9:10: driver-facing in-car interview (no road). part_06 9:20 - part_07 end: "About the Car" (no road).

### Commentary -> road events (data/road_events.csv)
Source: Chris's speech-to-text transcript of the full film (kept private, not in the repo). Each remark was placed
via the lap and in-car-lap timings, then snapped to the named corner. 34 rows: bumps, compressions, crests,
jumps, walls, kerbs/pavements used, bus-stop runoff, high-grip surfacing, bales. All paraphrased.
severity 1-3; amp_m_guess / length_m_guess are starting values for the build, NOT measurements:
tune them on a test drive. Stations use the 60.75 km line, like the other files here.

## Second film: 2023 bike onboard (Hickman, BMW M1000RR, Superstock race 2, lap 3)
File from Chris (/mnt/project-files/31RZ5wU-Fg0.mp4, 17:05, 720p). One continuous flying lap, t 8 s (start line) to
1005 s (finish), low front camera that leans with the bike; 66-100 s is a rider-facing camera (no road, ~3.3-5.7 km).
`pipeline/hickman_place.py` places it: 8 landmark anchors (Start, Braddan, Ballacraine, Ballaugh Bridge, Parliament
Square, Ramsey Hairpin, Creg-ny-Baa, Finish) and a bike-tuned point-mass model; ±150-300 m between anchors.
Being ~1 m off the road and recent, it shows what the Subaru film can't: road markings and road-level furniture.
- data/road_markings.csv (31 rows): centre/edge-line rules by section, painted kerbs, double whites, hatching,
  yellow lines, junction give-ways, Mountain arrows and marker posts, cycle lane, patches. side C = centre.
- data/scenery_style.csv (14 sections): built form, house style, walls, trees, hedges per stretch.
Reference only: nothing from the footage is copied into the track.

## Third film: Davey Todd helmet-cam lap (Chris, /mnt/project-files/ciPgQ1096Tw.mp4)
19:19 file; one continuous lap from the start line (t 88) to the flag (t 1122), then into the paddock. Helmet camera:
the chin bar hides the top right, but the view is higher than Hickman's and there is no cut-away. Placed with
`python3 pipeline/hickman_place.py todd`: 10 anchors (adds Quarterbridge and Union Mills). It fills Hickman's
Braddan to Union Mills gap. Cross-check: Kirk Michael church sits at the same station (±100 m) in both bike films.
Union Mills rows from the Subaru film were ~200 m early and are shifted (+200 m) to match.

## Fourth film: raised trailing camera (Chris, /mnt/project-files/4kstEvBVCUo.mp4, also as _part_00/_part_01)
Camera on a pole behind the rider, ~21:30 lap, t 12 (start) to 1267 (finish); placed with `hickman_place.py trail`.
Widths/camber NOT extracted: the camera leans with the bike, the pole flexes, the lens is fisheye, and the camera
height is unknown; automatic edge finding kept ~1 % of frames and there is no overlap with the measured widths to
calibrate against. Used instead for boundary distance by section (scenery_style.csv edge_to_boundary_m, judged
against the lane width, ±0.5 m) and 9 roadside rows with offsets (low confidence).

## Hickman 2018 Senior final-lap commentary (Chris's .srt, ju_hxwAanX0)
Paraphrased into data/road_events.csv (18 new rows, 5 merged into existing ones; notes say "Hickman 2018") and
data/pace_notes.csv (40 corners, text prefixed "PH18:", source code PH18). Stations from pace_notes.csv.

### Road paint survey (2026-12-07, for the build's road paint)
data/road_markings.csv now has 98 rows; new column `basis` ("seen, size by rule" for all: nothing is measured from
frames). 62 rows come from a 250 m survey of the raised trailing film (clear view of the carriageway). Specific
rows override the two whole-lap rule rows. Not seen at 1 s sampling: speed roundels, SLOW, race-week-only paint.
Positions: ±150-300 m (film placement) plus ±125 m (sampling).

## Fifth film: road-car lap on open roads (gFDvRHlwDPA, 5 parts)

Continuous lap, 55 min, master t = part offsets 0/664/1328/1992/2652 s. The film carries on-screen captions
for 92 corner names and 36 of the 37 milestones (no 32nd); `work/car/captions.csv`, read by eye from
auto-detected caption frames. Captions lead the car by 3-20 s (median ~9 s), so placement
(`hickman_place.py car`) uses 13 anchors checked by eye at the corner itself; stations ±150-300 m.

Rules for this film: open roads, so traffic is ignored; partly dressed, so no barrier or race-day rows come
from it. The car leaves the course at Governor's Bridge (open-road roundabout; the dip is race-only), so
nothing after 59.87 km is used.

Outputs (all "seen, size by rule"; proposals awaiting Chris's OK before the build takes them):
- `data/corner_names_film.csv`: every captioned name with film station, nearest centreline bend and the
  pace-notes station. Disagreements over 500 m: Mountain Box (+2.2 km), Black Hut (+0.9), Hailwood Rise
  (-0.7), Keppel Gate (+0.6), Rhencullen (+0.6), Appledene (-0.56), Ballaspur (pace notes 36.4 km; film
  puts it just after Ballacraine). Barregarrow is captioned as Top (~20.3 km) and Bottom (~21.0 km).
- `data/roadside_reference.csv`: +33 rows (traffic signals, footbridges, zebras, bus shelters, open-road
  mini-roundabouts, windsock, roadside huts, pubs, white walls, railings) and 37 milestones placed at the
  published mileage (film agrees within ~200 m).
- `data/road_markings.csv`: +18 rows (double whites, black/white kerbs, zebra zig-zags, Ramsey cycle lane
  extent, Snugborough turn lane, junction hatching).
