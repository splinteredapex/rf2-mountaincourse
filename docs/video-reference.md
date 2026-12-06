# Onboard video as a roadside reference

An onboard lap is used to log what stands beside the road (walls, hedges, banks, buildings, furniture)
and what the rider says about each corner, keyed to station along the centreline. It is a reference
for observation only: nothing from the video is copied into the track.

## Inputs
- `work/video/source.mp4`: the lap video (720p is plenty). Not committed.
- `work/video/transcript.txt`: YouTube's "Show transcript" text pasted as is, or an .srt/.vtt file.

## Steps
```
python pipeline/video_reference.py frames work/video/source.mp4      # 1 frame per second
python pipeline/video_reference.py anchors                           # template: config/video_anchors.yaml
#   fill in t (seconds) for landmarks seen in the frames; start and finish matter most
python pipeline/video_reference.py sync                              # every frame gets a station
python pipeline/video_reference.py sheets --step 100                 # contact sheets, 1 km each
python pipeline/video_reference.py transcript work/video/transcript.txt   # commentary -> stations
python pipeline/video_reference.py check                             # validates the reference
```
`sync` prints the average speed between anchors and flags anything implausible (a mistyped time).
Between anchors a point-mass lap model shapes the time-to-distance curve, so stations land within
roughly 20 to 60 m with anchors every few km. Add anchors where a sheet looks out of step.

## Outputs (committed)
- `data/roadside_reference.csv`: one row per feature run. Columns:
  `station_from_m, station_to_m, side (L/R/B, race direction), feature, offset_m (from road edge),
  height_m, continuity (continuous/intermittent/single), race_only (0/1), confidence (high/med/low),
  video_t_s, notes`. Feature names are a fixed list in `pipeline/video_reference.py` (`FEATURES`).
- `data/corner_notes.csv`: corner and section notes from the commentary, paraphrased, with station.
  The raw transcript stays in `work/` (it is the rider's words).

The build reads it through `features_at(station_m, side)`; race-only items (bales, air fences,
marshal posts, banners) are excluded unless asked for.
