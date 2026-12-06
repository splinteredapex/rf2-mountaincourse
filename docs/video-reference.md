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

The build reads it through `features_at(station_m, side)`; race-only items (bales, air fences,
marshal posts, banners) are excluded unless asked for.
