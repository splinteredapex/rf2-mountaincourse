# Flow check: the model's speed profile against the onboard films (11 Dec 2026, v16p)

Our AI speed profile (`build/lap/ai_line.csv`, v16p) against four onboard laps. Computed, not driven. Film times are
from hand-checked anchors (`work/<film>/anchors.csv`, about +-1 s each) and, for the Higgins car lap, one speed and
station per second (`work/video_higgins/stations.csv`, `docs/film-2016-higgins.md`). Seen = in the film data;
the reading of causes is estimated.

## 1. Against the record car (Mark Higgins, Subaru WRX STI, 2016, 17:35.66)

The like-for-like test: a car on the same timing line (his at -145.5 m, ours at -150 m).

| Section | Higgins | Our AI | Ours slower by |
| --- | --- | --- | --- |
| Start to Ballacraine | 202.1 s | 219.1 s | 8 % |
| Ballacraine to Ballaugh | 256.5 s | 278.8 s | 9 % |
| Ballaugh to Ramsey | 178.2 s | 194.5 s | 9 % |
| Ramsey to Bungalow | 214.5 s | 238.8 s | 11 % |
| Bungalow to Creg | 101.6 s | 112.8 s | 11 % |
| Creg to finish | 101.0 s | 113.3 s | 12 % |
| **Lap** | **1,054.0 s** | **1,157.3 s** | **10 %** |

- The speed trace has the same shape as his: correlation 0.969 over 1,055 one-second samples. Our AI runs about
  11 % slower throughout (median speed ratio 0.89), and the shortfall is even from section to section (8 to 12 %).
  That is the AI's pace, not the road: a road with the wrong shape would show up as uneven shortfalls.
- Places where ours is more than 25 mph slower than the record car (worst point; real vs ours, mph): St Ninian's to
  Bray Hill 781 (177/147), before Union Mills 3,863 (133/106), Glen Helen 15,313 (118/92), Handley's 19,187 (131/105),
  Barregarrow approach 19,631 (159/119), 21,290 (158/127), Rhencullen 24,543 (138/99), 26,369 (156/127), Quarry Bends
  28,559 (169/111), 29,573 (150/118), Kerrowmoar 33,048 (116/87), 36,451 (145/116), May Hill 40,772 (107/77), after the
  Gooseneck 41,970 (126/86), 43,342 (114/88), 47,066 (151/125), Verandah 47,990 (146/113), Bungalow 49,580 (91/64),
  Windy Corner 52,245 (111/80), Signpost 59,048 (109/81), Governor's 60,011 (79/46).
- Faster than the record car by more than 15 mph: only Ballagarey 5,851 (145/161). There he brakes and we do not.

## 2. Against three bike laps (share of the lap per section, so machine and pace cancel out)

Films: 2023 travelling marshal (Milky Quayle, Fireblade, about 21 min), 2025 Dean Harrison (Fireblade, race pace),
2011 Bruce Anstey (Supersport race, the "Learn the Course" footage). Plus = that stretch takes the model a bigger
share of the lap than it took the rider.

| Section | 2023 | 2025 | 2011 |
| --- | --- | --- | --- |
| Start to Ballacraine | -1 % | -1 % | -4 % |
| Ballacraine to Ballaugh | -3 % | 0 % | 0 % |
| Ballaugh to Ramsey | 0 % | +1 % | 0 % |
| Ramsey to Bungalow | +3 % | 0 % | +1 % |
| Bungalow to Creg | +5 % | +3 % | +3 % |
| Creg to finish | +1 % | -2 % | +3 % |

All six sections are within 5 % in all three films. A bike gains more on the fast stretches than a car does, which
explains most of the small differences.

Stretches that are off in every film (estimated causes):

| Stretch | 2023 | 2025 | 2011 | Higgins | Likely cause |
| --- | --- | --- | --- | --- | --- |
| Braddan Bridge to Union Mills | +6 % | +23 % | +21 % | 133 vs 106 mph at 3,863 | Bends at 3,870 (radius 111 m), 4,045 (78 m) and 4,145 (about 130 m) tighter than the real road, or the AI too careful there |
| Gooseneck to Guthrie's | +14 % | +17 % | +5 % | 126 vs 86 mph at 41,970 | Bend at 41,955, radius 68 to 86 m on a 6 % climb: probably too tight |
| Creg to Hillberry | +16 % | +7 % | +5 % | | Brandish and the drop to Hillberry |
| Union Mills to Ballagarey | +1 % | -11 % | | 145 vs 161 mph at 5,851 | The only place we are too fast: Ballagarey needs a brake |

## 3. What to do (for v16q onwards)

1. Check the centreline against the map and the film at the places in section 1 where ours is more than 25 mph slow,
   starting with Braddan to Union Mills, the bend after the Gooseneck, Quarry Bends, Rhencullen, Kerrowmoar and
   Barregarrow. Where the road is too tight, smooth the line within the road edges; do not move the road paint.
2. Ballagarey: an AI brake point, so the AI does not take it at 161 mph.
3. Overall AI pace (10 % slow against the record car) is an AI setting (speed and brake scales in
   `config/track.yaml`), to tune once the road shape is right.
4. Run this check after every build: the two tables above, and the list of places more than 25 mph off.

### Bend eases (v16r, 11 Dec)

Chris approved easing the flagged bends "within the road edges, without moving the road paint". Cause found per bend
from the map polyline (`data/course_centreline.csv`, OpenStreetMap) and the 2023 film frames
(`work/video_2023/survey/frames/s_NNNNN.jpg`). Numbers are computed on the lap line (closed spline, AI line and speed
profile as `pipeline/aiw.py`), not driven. Radius: centreline over a 30 m chord; AI speed in mph.

| Bend (lap m) | Cause | Change | Centre radius | AI line radius | Our AI | Record car |
| --- | --- | --- | --- | --- | --- | --- |
| 3,870 Braddan-Union Mills | map nodes zig-zag (83-270 m node to node, 21 deg turned in 40 m); film: gentle sweep | `smooth_kinks [3868, 22, 80]` | 110 -> 176 m | 205 -> 247 m | 106 -> 116 | 133 |
| 4,045 Union Mills (Railway Inn) | real bend (film: wall close on the right), nodes even | light ease `[4060, 15, 60]` | 76 -> 96 m | 115 -> 127 m | 82 -> 86 | 100 |
| 4,145 Union Mills bridge | real bend, node kinks | light ease `[4160, 15, 65]` | 109 -> 133 m | 154 -> 173 m | 91 -> 96 | 109 |
| 41,955 after the Gooseneck | nodes zig-zag (60-450 m); film: open sweep | `[41962, 20, 75]` | 69 -> 129 m | 149 -> 202 m | 86 -> 95 | 126 |
| 57,830 Hillberry | 3 m node kink at map 57,811 | `[57830, 15, 60]` | 107 -> 137 m | 178 -> 195 m | 109 -> 115 | 122 |
| 56,970 Brandish | not the map: easing makes it tighter. AI acceleration and grip (global AI settings) | none | 181 m | 256 m | 117 | 140 |
| 5,851 Ballagarey | AI too fast: no brake point | `ai.caution.corners.Ballagarey {brake_scale: 0.70, speed_scale: 0.94}` (`config/track.yaml`) | 219 m | 385 m | 161 -> 151 (apex 151 -> 142) | 145 (apex 140) |

- Line moved sideways at most 1.8 m (Union Mills), 2.2 m (Gooseneck, grass verges), 1.0 m (Hillberry): inside the
  road edges (half width 3.3-3.65 m). Estimated: the map is the only plan source; the films show the bends gentle but
  give no radius.
- The lap is 2.4 m shorter; stations after 3.9 km shift by 0.5-2.4 m (paint rows by station move with them, well
  inside the survey's own accuracy).
- `smooth_kinks` now also applies to point-to-point sections (`resample` in `pipeline/build_track.py`), so a test
  section shows the same line as the lap (checked on test sections 3.4-4.6, 41.5-42.4, 57.5-58.2 km).
- Still slow after these: the run from the Creg to Hillberry is mostly acceleration (record car 147 mph at 55,929, ours
  123; 171 at 57,644, ours 149) and Brandish's corner speed: both are the global AI pace (item 3: `accel_g`, `grip_g`,
  `speed_scale`), not the road.
