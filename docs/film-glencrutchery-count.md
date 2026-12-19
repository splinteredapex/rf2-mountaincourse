# Glencrutchery Road: direct count of the side roads (T-108, P185-P191)

19 Dec 2026, research session. Settles the conflict left open in `docs/film-anchor-second-reading.md`
("Glencrutchery Road", P186-P189, P191) and `docs/film-placement-audit.md`. Films are reference only: nothing
from them is copied. Scratch work in `work/glencrutchery_t108/` (private). Nothing else was edited.

## Method

- **2023 onboard** (`work/video_2023/tt2023_raw.mp4`, trailing camera, 2560 x 1440): every frame at 0.1 s from
  1249.0 to 1267.9 s, full size, cropped to each side; the 0.2 s sheets were read end to end, then every mouth again
  at 0.1 s. "Camera abeam" = the mouth's centre leaves the edge of the frame on its side.
- **360 lap, April 2025** (`work/video_lap360_2025/lap360_2025_raw.webm`): right-forward flat view (yaw 115, 110 deg)
  every 0.5 s from 3,758 to 3,808 s. The car runs at a steady 10-13 m/s, so its times are a ruler.
- **2022 car film** (`work/video_car2022/car2022_raw.mp4`): it does drive this road, after going round by Governor's
  Road and the Nook: it passes the white mini-roundabout disc at 3,266 s and the grandstand at about 3,308 s. Right
  half of the frame every 0.5 s from 3,265 to 3,300 s. A forward dashcam: its times are about 0.3 s before abeam.
- Map order and stations: `out/backup/build_lap_v0.40.6/junctions.csv` and `placements.csv` (OpenStreetMap).
  osmium is not installed, so the OSM extract was not read.
- Pins at both ends: the exit from the Dip onto Glencrutchery Road at the Victoria Road mouth (checked anchor
  1252.7 s = 60,009), the white mini-roundabout disc (60,000), the signal crossing (map 60,484, signal poles both
  sides), the L bus shelter (map bus stop 60,405 L), Dukes Avenue (checked anchor 1264.4 s = 60,538), and the
  grandstand.

## Right side, in order (every opening from the Dip exit to the signals)

All three films show the same openings in the same order, with the same buildings beside them: the white lodge
cottage, the bungalow with palm trees, the grey house with blue shutters, the pink care-home block and the green
industrial shed after the signals.

| # | Opening (what is seen) | Map | 2023 camera abeam (s) | 360 (s) | Car (s) | Confidence | |
| --- | --- | --- | --- | --- | --- | --- | --- |
| - | Recess in the hedge wall: a sign board and a cone, **no opening** | none | 1253.6 | 3,763.5-3,764.0 (blue sign, hedge) | - | high | SEEN |
| 1 | Gateway between stone pillars beside the white lodge, green two-line name board, yellow barrier | Hillberry Green 60,039 | 1254.5 | 3,766.2 | 3,270.5 | high | SEEN |
| - | Two drives in the wall (house drives) | none | 1254.9, 1255.6 | 3,769.5 | 3,271.5 | high | SEEN |
| 2 | Public road: give-way triangle and dashes, yellow barriers | Third Avenue 60,104 | 1256.6 | 3,772.3 | 3,273.8 | high | SEEN |
| 3 | Public road: give-way triangle, grass corner, cone, yellow barriers | Second Avenue 60,194 | 1258.7 | 3,779.8 | 3,279.3 | high | SEEN |
| - | House drives (white house with the arched door, gated drive, wide drive) | none | 1259.3, 1259.7, 1260.3 | 3,782.5-3,787.5 | 3,283-3,286 | high | SEEN |
| 4 | Public road: give-way triangle and dashes, yellow barriers | First Avenue 60,349 | 1261.4 | 3,791.8 | 3,290.0 | high | SEEN |
| - | Pedestrian gate, a drive | none | 1261.5, 1261.9 | - | - | med | SEEN |
| 5 | Access to the pink care-home block, yellow barriers | service 60,404 | 1262.3 | 3,795.2 | 3,293.0 | high | SEEN |
| 6 | Access with SLOW painted, barriers, the green shed beyond | service 60,462 | 1263.15 | 3,800.3 | 3,296.6 | high | SEEN |
| - | Signal crossing (poles on both sides) | crossing 60,484 | 1263.45 (L pole) | 3,802.2 | about 3,298.6 | high | SEEN |
| - | Wide tarmac mouth to parked cars and bungalows, opposite Dukes Avenue | not in junctions.csv | 1264.4 | - | - | med | SEEN (not mapped) |
| - | Bus shelter | bus stop 60,581 R | 1264.9 | - | - | high | SEEN |
| 7 | Greenfield Road: no-entry signs, mouth closed by Monster boards | 60,594 / 60,612 | 1265.35 | (car turns into the pit lane) | - | med | SEEN |

## Left side, in order

| Opening (what is seen) | Map | 2023 camera abeam (s) | Confidence | |
| --- | --- | --- | --- | --- |
| Victoria Road with marshals, at the mini-roundabout (the rider turns right) | 59,994 / 60,000 | 1252.0-1252.6 | high | SEEN |
| Gate in the wall; a drive; a gated drive | none | 1257.2, 1258.0, 1258.8 | med | SEEN |
| Field gate with a yellow sign into the park and campsite | service 60,251 L | 1259.4 | med | SEEN (match ESTIMATED) |
| Bus shelter | bus stop 60,405 L | 1262.0 | high | SEEN |
| Signal pole | crossing 60,484 | 1263.45 | high | SEEN |
| Dukes Avenue, hatched mouth, yellow barriers, marshals | 60,529 | 1264.3-1264.4 (checked anchor kept) | med | SEEN |

No cemetery or school gate lies on this stretch: they are beyond the line, towards St Ninian's, which the films
here do not reach.

## Verdict

**The second reading was right; the first reading and the checked anchor 1258.9 s = 60,358 are one junction early.**

- The specific miscount: the first reading took the **sign-and-cone recess in the hedge wall at 1253.6 s** as
  Hillberry Green. It is not an opening: the 360 lap shows a solid hedge with a sign post there. Every name after it
  then slipped back one: the lodge gateway became "Third Avenue", Third Avenue became "Second", and **Second Avenue
  (1258.7 s) became "First Avenue"**, which is where the checked anchor 1258.9 s = 60,358 came from. The real First
  Avenue (1261.4 s) was left over as "another give-way road at +70" in the audit note.
- Why the count is sure: (1) all three films show four public mouths (one gateway, three give-way roads) between the
  Dip and the two service accesses before the signals, the same as the map; (2) the 360 car at a steady speed passes
  them at 10.7, 12.0, 12.9, 16, 11.4, 11.6 m/s against the map spacings, where the first reading's assignment would
  need 32 m/s then 6 m/s; (3) the 2023 rider's speed comes out rising smoothly, about 30, 43, 57, 61, 68 m/s,
  where the first reading's would need 74 m/s from Second to "First" and then 27 m/s to the signals; (4) the car film
  agrees (about 16, 14, 18, 16 m/s; the first reading's would need 28 then 5 m/s).
- Remaining doubt: the signal crossing (60,484 at 1263.4 s) and Dukes Avenue (60,538 at 1264.4 s) imply only about
  50 m/s between them, a dip from about 70; one of those two map points is probably 10-15 m off. It does not touch
  the count.

## 2023 anchors (PROPOSED, not applied)

Rider level = camera abeam minus the camera's lag behind the rider (5 m, ESTIMATED) at the local speed.

| Check point | Station (map) | Film time, rider level (s) | Error | Note |
| --- | --- | --- | --- | --- |
| P186 Hillberry Green | 60,039 | 1254.35 | +-0.15 s, +-6 m | the lodge gateway |
| P187 Third Avenue | 60,104 | 1256.5 | +-0.1 s, +-6 m | |
| P188 Second Avenue | 60,194 | 1258.6 | +-0.1 s, +-6 m | |
| P189 First Avenue | 60,349 | 1261.3 | +-0.1 s, +-7 m | |
| (extra) service R, care home | 60,404 | 1262.2 | +-0.1 s, +-8 m | |
| (extra) service R, SLOW | 60,462 | 1263.1 | +-0.1 s, +-8 m | |
| P191 Greenfield Road | 60,600 (mid-way between the two map nodes) | 1265.3 | +-0.15 s, +-15 m | low-medium: the mouth is closed by boards, 80+ m/s |

- **Retire** the checked anchor `video_2023, 1258.90, 60358` (it is Second Avenue; the true station at 1258.9 s is
  about 60,210). The current alignment row 1258.91 s = 60,358 is about 150 m too far on; rows from 1255 to 1263 s
  are off by up to 150 m.
- Keep 1252.7 s = 60,009 (Dip exit) and 1264.4 s = 60,538 (Dukes Avenue, P190); both fit the count.
- These agree with the second reading (1254.51, 1256.38, 1258.52, 1261.32, 1265.43 s) within 0.2 s.
