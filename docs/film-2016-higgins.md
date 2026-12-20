# Film log: Mark Higgins, Subaru WRX STI, 2016 car lap record

Source: "Mark Higgins Full Record Breaking POV TT Lap", Fifth Gear / North One for Subaru, YouTube
r2owD951bR0. 1080p, 25 fps, 20:24. Reference for observation only: nothing from the film is copied into
the track, and the footage stays in `work/video_higgins/` (not committed).

Logged 11 Dec 2026 against build v16c (`build/lap`, 60,795.9 m). Video times are seconds of the file.
**Seen** = read off the frames or the on-screen readouts. **Estimated** = judged or derived.

Files (all local, under `work/video_higgins/`):

| File | Holds |
| --- | --- |
| `stations.csv` | video_s, lap_s, mph, gear, station_m, how: one row per second, 16 s to 1,215 s |
| `speed_minima.csv` | every real speed minimum with its braking point, next to our AI's |
| `widths.csv` | 36 width estimates with sigma, the raw ratio width / camera height, and our model width |
| `ocr5.csv`, `seg5.csv` | 5 readings per second: timer, gear, pedal bars (rapidocr) and speed (own 7-segment reader) |
| `scripts/` | the scripts that made them |

## 1. What the film is (corrections to the brief)

- **Seen:** the film opens at 0:16 with the car pulling away just after Creg-ny-Baa (about 55.46 km), runs
  down to the start, and the timed lap follows. The lap timer appears at 147.2 s (0:00.08 read at
  147.28 s) and stops at 17:35.14 at 1,202.3 s. So the lap is **147.2 s to 1,202.3 s**, not 0:17 to 18:00,
  and Creg-ny-Baa to the start line is on film twice.
- **Seen:** the timer never jumps: lap_s = video_s - 147.18 for all 5,275 readings (5 per second). There are
  no cuts. The second row of `clock_samples.csv` (990 s = 840.02) is a misread; the timer shows 842.8 there.
- **Seen:** the camera is **not** rigid. The dashboard edge sits near row 545 of 1,080 early in the lap and
  near row 475 from about 505 s on, and it moves by a few pixels frame to frame. Anything that needs a fixed
  horizon row is not possible; the widths below use a method that does not need one.
- **Seen:** the speed readout freezes 23 times for 2.6 to 5.2 s (about once a minute), then jumps. It also
  reads high under wheelspin and low under braking, so it is a wheel-speed signal. Three freezes fall on
  anchors: Ramsey Hairpin (814.7 s, 5.2 s long), Signpost Corner (1,158.9 s) and Creg-ny-Baa (1,101.3 s).
- **Estimated:** the readout over-reads by 3.7 %. Integrated over the timed lap it gives 63,037 m and
  133.6 mph, against the official 128.73 mph. One scale factor (0.9643) is used for the whole lap.
- **Seen:** peak readings are 176 to 177 mph (8.56 km before Greeba Castle, 28.7 km after Ballacrye, 31.3 km
  Sulby Straight, 56.7 km before Brandish); 16 % of the lap is at 165 mph or more.

## 2. Station for every second

Method: speed read 5 times a second, frozen stretches bridged in a straight line, spikes removed with a
7-sample median, distance integrated, then scaled piece by piece so each anchor lands on its station.
Between anchors the station is good to about 30 m (see the cross-check at the end of this section).

Anchors (18 in the lap, 2 in the run-in). Stations are ours (`pace_notes.csv`, `junctions.csv`,
`landmarks.csv`); times are **seen**, sigma is my estimate of how well the place is pinned.

| video s | station m | sigma m | Place |
| --- | --- | --- | --- |
| 97.1 | 58,900 | 8 | Signpost Corner apex, run-in (readout frozen here) |
| 127.9 | 59,855 | 8 | Governor's Bridge hairpin apex, run-in |
| 180.5 | 1,948 | 10 | Quarterbridge apex, pub ahead |
| 196.8 | 2,626 | 15 | Braddan Bridge, left apex by the oak |
| 275.2 | 7,510 | 10 | Crosby crossroads passed |
| 349.9 | 12,257 | 8 | Ballacraine apex |
| 495.0 | 20,330 | 15 | Barregarrow crossroads passed, chapel just after on the left |
| 536.5 | 22,855 | 20 | Douglas Road Corner apex, Kirk Michael |
| 607.3 | 27,498 | 10 | Ballaugh Bridge crest |
| 661.6 | 30,938 | 12 | Sulby crossroads passed |
| 681.3 | 32,240 | 10 | Sulby Bridge apex |
| 784.1 | 38,150 | 8 | Parliament Square apex |
| 814.7 | 39,342 | 8 (+10 for the freeze) | Ramsey Hairpin apex |
| 855.1 | 40,950 | 10 | Gooseneck apex |
| 894.6 | 43,058 | 15 | Guthrie's, left apex (memorial passed at 893.0) |
| 1,002.0 | 49,702 | 10 | Bungalow, Sulby Glen road mouth (footbridge overhead at 1,003.0) |
| 1,020.8 | 50,809 | 12 | Brandywell road junction passed |
| 1,100.8 | 55,440 | 8 | Creg-ny-Baa apex |
| 1,158.7 | 58,900 | 8 (+10 for the freeze) | Signpost Corner apex |
| 1,182.9 | 59,855 | 8 | Governor's Bridge hairpin apex |

### Course length, piece by piece

"Film" is the integrated readout times the one lap-wide scale factor, so this checks proportions, not the
total. Quarterbridge to Governor's Bridge is 57,907 m in both by construction.

| Stretch | Ours m | Film m | Ours - film | Anchor sigma m |
| --- | --- | --- | --- | --- |
| Signpost to Governor's (run-in) | 955 | 969 | -14 (-1.5 %) | 11 |
| Governor's to Quarterbridge (run-in, across the start) | 2,889 | 2,865 | +24 (+0.8 %) | 13 |
| Quarterbridge to Braddan | 678 | 675 | +3 | 18 |
| Braddan to Crosby crossroads | 4,884 | 4,868 | +16 (+0.3 %) | 18 |
| Crosby to Ballacraine | 4,747 | 4,740 | +7 | 13 |
| Ballacraine to Barregarrow crossroads | 8,073 | 8,064 | +9 | 17 |
| Barregarrow to Douglas Road Corner | 2,525 | 2,497 | +28 (+1.1 %) | 25 |
| Douglas Road Corner to Ballaugh Bridge | 4,643 | 4,646 | -3 | 22 |
| Ballaugh Bridge to Sulby crossroads | 3,440 | 3,470 | -30 (-0.9 %) | 16 |
| Sulby crossroads to Sulby Bridge | 1,302 | 1,302 | 0 | 16 |
| Sulby Bridge to Parliament Square | 5,910 | 5,927 | -17 (-0.3 %) | 13 |
| Parliament Square to Ramsey Hairpin | 1,192 | 1,174 | +18 (+1.5 %) | 11, freeze |
| Ramsey Hairpin to Gooseneck | 1,608 | 1,631 | -23 (-1.4 %) | 13, freeze |
| Gooseneck to Guthrie's | 2,108 | 2,105 | +3 | 18 |
| Guthrie's to Bungalow | 6,644 | 6,620 | +24 (+0.4 %) | 18 |
| Bungalow to Brandywell | 1,107 | 1,100 | +7 | 16 |
| Brandywell to Creg-ny-Baa | 4,631 | 4,636 | -5 | 14 |
| Creg-ny-Baa to Signpost | 3,460 | 3,459 | +1 | 11 |
| Signpost to Governor's | 955 | 990 | -35 (-3.7 %) | 11, freeze |

Reading: every stretch agrees within 35 m, and the three worst sit next to a frozen readout. **The film
finds no stretch of our course that is too long or too short.** It cannot check the total: on the same
scale the film's timer-to-timer lap is 60,806 m against our 60,796 m, but the scale itself was fitted.

Cross-check that was not used for fitting: 23 unanchored corners have their real speed minimum within
30 m of our AI's minimum (Greeba Bridge, Black Dub, Glen Helen, Sarah's Cottage, 13th Milestone, Quarry
Bends, Glen Duff, May Hill, Whitegates, Waterworks, Black Hut, Windy Corner, Keppel Gate, Hillberry and
others), and four landmarks pass where our model has them: Guthrie's Memorial (893.0 s = 42,990 m, ours
43,001), the Bungalow footbridge (1,003.0 s = 49,747 m, ours 49,747), Kate's Cottage (about 1,086 s =
54,620 m, ours 54,620), Halfway House (285 s = 8.24 km, ours 8,270).

### The start line

- **Seen:** the timer starts (147.2 s) and stops (1,202.3 s) at the same place, the pit-lane entry, with
  the tower and stands still ahead. By integration that place is our station **60,600 (+-15 m)**, level
  with Greenfield Road.
- **Seen:** when the timer stops, the man with the chequered flag stands on the right beside the black
  two-storey box with the red light, about 40 to 60 m ahead of the car (estimated).
- **Estimated:** so the real line is at about our **60,650 (+-30 m)**, some 145 m before our station 0
  and about 50 m before the centre of our Grandstand building (60,702). Our Timekeepers' box is at 0.

## 3. Speed trace against our AI

Different vehicles, so only the shape is compared. `speed_minima.csv` has all 72 real minima.

What agrees (seen in the numbers):
- The big stops line up. Real brake-on against our AI's braking start: Quarterbridge 1,741 / 1,675,
  Ballacraine 12,018 / 11,975, Sulby Bridge 31,950 / 31,916, Parliament Square 37,988 / 37,971,
  Creg-ny-Baa 55,214 / 55,186, Signpost 58,713 / 58,701, Governor's 59,751 / 59,701. The AI brakes 10 to
  65 m earlier, in the same places.
- Minimum-speed positions agree within 30 m at 36 of the 72 real minima and within 50 m at 46.

Corners where our minimum is more than 50 m from the real one (position ours minus real):

| Corner | Real min: station, mph, video s | Our AI min: station, mph | Off m | Comment (estimated) |
| --- | --- | --- | --- | --- |
| Bray Hill | 1,011, 149, 164.3 | 875, 135 | -136 | real minimum is in the dip at the junction at the bottom; ours is at the kink above it |
| Greeba Castle | 9,376, 107, 302.1 | 9,305, 97 | -71 | |
| Sartfell | 17,581, 150, 451.5 | 17,490, 132 | -90 | |
| 11th Milestone | 18,291, 110, 462.7 | 18,190, 110 | -101 | same speed, 100 m early |
| Handley's | 19,053, 120, 475.5 | 19,125, 103 | +73 | |
| Barregarrow top | 20,357, 130, 495.5 | 20,308, 139 | -50 | borderline; ours also faster than the real car |
| Rhencullen | 24,388, 128, 561.3 | 24,525, 98 | +137 | real car is slowest at the second bend by the white houses, not the last one |
| Ginger Hall | 32,545, 95, 689.1 | 32,420, 80 | -124 | |
| Kerrowmoar | 33,148, 109, 701.1 | 33,030, 69 | -118 | see below |
| Milntown | 36,566, 138, 756.9 | 36,470, 109 | -95 | |
| Tower Bends | 40,309, 100, 840.7 | 40,163, 83 | -146 | |
| Mountain Box | 46,127, 112, 942.7 | 46,196, 92 | +69 | |
| kink before Windy Corner | 51,615, 128, 1,035.1 | 51,766, 114 | +150 | |
| Brandish | 57,011, 139, 1,126.7 | 56,961, 117 | -50 | borderline |
| Cronk-ny-Mona | 58,506, 138, 1,150.3 | 58,391, 118 | -115 | |

Most of these are multi-bend sections where a different bend is the slowest for each vehicle. The ones
worth a look at the centreline are Bray Hill, 11th Milestone, Rhencullen and the kink before Windy.

Places where our AI slows and the real car does not (seen):

| Station | Our AI mph | Real mph there | Where |
| --- | --- | --- | --- |
| 348 and 1,325 | 134 | 168 and 160 | Glencrutchery Road, Bray Hill approach, Ago's Leap |
| 7,900 | 126 | 174, lifts to 168 only at 8,145 | Crosby; our centreline is straight here |
| 19,595 | 122 | 157 | after Handley's |
| 20,905 | 93 | 137 | Barregarrow bottom |
| 25,765 | 137 | 171 | Bishopscourt |
| 28,525 | 109 | 163 to 169 | Ballacrye |
| 33,030 | 69 | 116, minimum 109 at 33,148 | Kerrowmoar |
| 41,960 | 88 | 125 | 26th Milestone |
| 47,986 | 113 | 145 | Verandah |

At slow corners the real car is 1.3 to 1.6 times our AI's speed (Quarterbridge 43 / 27, Ballacraine
68 / 42, Gooseneck 47 / 33), which is the vehicle. At the places above it is flat out where ours brakes,
which is not the vehicle: a production-based car on road tyres cannot take a 280 m radius at 165 mph, so
either the AI limit uses the centreline radius instead of the full-width line (Ballacrye, Verandah), or the
centreline has a kink that is not real (Kerrowmoar: 34 m radius near 33,028 where the real car never drops
below 109 mph; `pace_notes.csv` itself says "flat out" and "min radius 37 m", which cannot both be true).

Places where our AI is as fast as or faster than the record car (seen), so ours may be too open or too
smooth: Ballagarey (real 139 mph with a brake, ours 149), Barregarrow top (130 / 139), 11th Milestone
(110 / 110), Ballaugh Bridge (61 / 61), Governor's Bridge (18 / 20).

## 4. Road width

Calibration (estimated):
- Because the camera moves, each width comes from how fast the road's pixel width grows down the image
  between two rows 22 to 56 rows apart: width = camera height x (pixel width change / row change). This
  needs no horizon row and no focal length, only the camera height and a locally flat road.
- Camera height **1.10 m +-0.13 m (12 %)**. Basis: an in-car camera at head height in a WRX STI (roof
  1.475 m); cross-checked against the four 2011 roof-camera values within 250 m of a pick, which imply
  1.0 to 1.25 m (median about 1.13 m). The WRX track and body width could not be used: no part of the car
  outside the cabin is in view. Marshals and barriers were tried as a height scale and were too blurred.
- Random error per value: edge picks by eye on washed-out, blurred frames (+-10 px each, 5 to 10 %), plus
  crests and dips, which bend the road out of the flat plane the method assumes (10 to 20 %; a rise ahead
  reads narrow, a crest ahead reads wide). `sigma_m` in the csv holds these; the 12 % height error is on
  top and moves all values together. `width_over_camera_height` is kept so the set can be rescaled.

Results (estimated; all 36 rows in `widths.csv`):

| Stretch | Values at h = 1.10 m | Our model |
| --- | --- | --- |
| Glencrutchery Road 60.3 km, Bray Hill top 0.5 km | 8.4, 8.1 | 7.30 |
| Bray Hill lower 1.4 km, Quarterbridge Road 2.3 km | 6.3, 6.4 | 7.30, 8.00 |
| Glen Vine 6.6 km, Crosby 7.2 to 8.1 km | 7.4, about 8 (lane 4.1), 6.5 | 7.30 |
| before Highlander 8.9 km (widening on the left) | 9.6 +-1.8 | 7.89 |
| Ballig to Doran 13.05 km, 13.5 km | 4.9, 7.4 | 6.46, 7.38 |
| Cronk-y-Voddy to Handley's 16.4 to 19.8 km | 3.8 and 4.8 (rising to a crest, read low), 5.9, 7.7 | 7.30 |
| Kirk Michael to Ballaugh 22.3 to 27.9 km | 4.6 (shade), lane 3.5, 6.4, 7.0, 6.6 | 7.30 |
| Sulby Straight 31.4 km, Lezayre Road 37.1 to 38.0 km | 6.5, lane 3.1, 6.7 | 7.30 |
| Mountain, Gooseneck to Windy 41.5 to 52.9 km (8 values) | 8.0, 7.8, 6.8, 6.3, 5.3, 6.6, 6.4, 5.6; median 6.5 | 7.30 |
| Kate's to Brandish 54.9 to 56.5 km | 4.6 (dip ahead, read low), 5.3, 5.2 | 7.30 |

Summary: 31 full-road values, median 6.4 m, against 7.30 m in our model at the same places (ratio 0.88,
quartiles 0.75 to 0.98). With the 12 % height error this says our default is **probably 0.5 to 1 m too wide
on the open A3 and the Mountain**, not certainly. What does not depend on the camera height: the town
roads at the start (8.1 to 8.4) are about 30 % wider than the Mountain (median 6.5), and our model gives
both 7.30. Against the 2011 values: 13.05 km 4.9 (2011: 4.93 to 5.79), 13.5 km 7.4 (6.76 to 7.32), 2.3 km
6.4 (7.01 to 8.08), 4.56 km left lane 2.8 (3.16), 8.9 km 9.6 (6.76 to 8.05). No value here is good enough
to pass `build_track.py`'s sd <= 0.5 m test once the height error is included, so none should be fed to
the build as measured.

## 5. Track details from car eye height

All **seen** unless marked. Stations +-30 m.

Crests and sight lines (where the road disappears):
- 158.5 to 159.5 s, 0.55 to 0.63 km, Bray Hill top: the road drops out of sight; rooftops and the far
  hills fill the screen above the dash. The descent comes into view at 160.5 s, the junction at the bottom
  at 163.5 to 164.5 s (1.0 km, speed minimum 149 mph at 1,011 m).
- 167.5 to 169.5 s, 1.2 to 1.35 km: the road climbs to a skyline (Ago's Leap); nothing visible beyond.
- 283 to 285 s, 8.1 to 8.25 km: rise to a skyline by the red-brick Halfway House; the car lifts at 8,145 m.
- 441 to 444 s, 16.85 to 17.0 km, Cronk-y-Voddy: open straight climbing to a crest; road ends at the sky
  about 150 to 200 m ahead (estimated), by the crossroads sign.
- 495.5 to 499.5 s, 20.35 to 20.6 km, Barregarrow: from the chapel the road falls steeply between hedge
  banks with a left kink at 498.5 s; a tarmac opening on the left at 500.5 s (20.65 km); houses and a wall
  tight on the left and a rail with spectators on the right at the bottom, 503.5 s (20.87 km); it climbs
  again from 505.5 s.
- 556.5 to 563.1 s, 24.1 to 24.5 km, Rhencullen: crest into the first right-hander (crowd and scaffold on
  the left), a left by the white houses at 560.7 s, then the road rises to a crest and disappears to the
  right past a stone wall at 563.1 s (the jump).
- 605.8 to 607.4 s, Ballaugh Bridge: the hump hides everything beyond it until the crest at 607.3 s; white
  railings on the left, the Raven on the right after it.
- 867 to 869 s, 41.4 to 41.55 km, after the Gooseneck: road tops out against the sky.
- 955 to 957 s, 46.9 to 47.0 km: crest against the sky with a small hut on the skyline (left of centre).
- 1,009 to 1,015 s, 50.1 to 50.5 km, Hailwood's Rise: road tops out against the sky.
- 1,087.5 s, 54.7 km, leaving Kate's Cottage: the whole run down to Creg-ny-Baa is visible, about 750 m.
- 1,103 to 1,121 s, 55.5 to 56.6 km: long falling straight, visible to Brandish.

Paint and kerbs:
- Double white centre line: 8.1 km (283.5 s), 11.9 km (343.5 s), Keppel Gate to Kate's 54.2 to 54.7 km
  (1,079 to 1,087 s), 52.9 km after Windy (solid beside broken, 1,057.5 s).
- Black-and-white kerb: right at Bray Hill top (157.5 s), right at Crosby 7.2 km (271.5 s), right at
  13.5 km (373.5 s), left at Bishopscourt 25.7 km (581.5 s), right at 27.0 km (599.5 s), left at 31.8 km
  (673.5 s), left at 37.1 and 38.0 km (765.5, 779.5 s; yellow lines on the right at 38.0).
- Solid white edge lines on both sides from the 26th Milestone to Brandish (885 to 1,120 s) and on the
  left at 4.5 to 5.0 km and on Cronk-y-Voddy; broken edge markings across junction mouths at 16.4 and
  17.0 km on the right.
- Painted junction layouts: Windy Corner (hatching and lettering across the lay-by mouth, 1,045 s),
  Signpost Corner (lane arrows and lettering, 1,157 to 1,158.5 s), a turn arrow in the lane at 54.9 km
  before Creg-ny-Baa (1,091.5 s).
- Surface: patch strips along the road at 25.7 km (581.5 s) and a dark patch mid-road at 27.0 km
  (599.5 s). Low confidence: the tarmac is over-exposed for most of the lap.

Not readable from this film: cat's eyes, drain covers, camber and tilt (the camera moves and rolls with
the car, and from 860 s the windscreen is covered in insects).

## 6. What the film contradicts in our data

1. **Start line** (section 2): the timing line is about 145 m before our station 0. Seen: timer and flag.
2. **Kate's Cottage in `pace_notes.csv`** is at 54,262, 13 m from Keppel Gate (54,275). Seen at 1,078.7 s:
   the left with the red-and-white barrier and the car park is Keppel Gate, 54,250 m, 89 mph. Seen at
   1,085.5 to 1,086.5 s: the white cottage on the right of the next left is Kate's, 54,620 m, 124 mph. Our
   building is already at 54,620; only the pace note is wrong.
3. **AI limits at flat-out places** (section 3), with Kerrowmoar's 34 m kink the one that looks like a
   centreline fault.
4. **One width everywhere** (section 4).
5. Not contradicted (seen in the right place and on the right side): Quarterbridge pub, Halfway House,
   Ballacraine Hotel, Barregarrow Chapel, the Raven, Sulby Glen Hotel, Guthrie's Memorial, Mountain Box,
   Black Hut, Graham Memorial, Bungalow footbridge and station, Kate's Cottage, Creg-ny-Baa, pits and tower
   on the left at the start.

## 7. Top 10 for the model

1. Move the start/finish line, the timekeepers' box and anything keyed to station 0 back about 145 m (to
   present station 60,650 +-30), after confirming the line on the 2025 film.
2. Fix the Kate's Cottage pace note to about 54,620 and keep Keppel Gate at 54,250.
3. Check the centreline at Kerrowmoar (33,028, radius 34 m): the record car does 109 mph or more there.
4. Let the AI use the full-width line at fast bends: Ballacrye (109 against 165 mph), Crosby 7,900 (126
   against 174), Bishopscourt 25,765, 19,595, Barregarrow bottom, 26th Milestone, Verandah, and the start
   to Ago's Leap (134 against 160 to 168).
5. Look at where ours is as fast as the record car: Ballagarey, Barregarrow top, 11th Milestone, Ballaugh
   Bridge. The real car brakes for Ballagarey from 5,777 m down to 139 mph.
6. Check the bend positions that are 100 m or more off: Bray Hill bottom (1,011), 11th Milestone (18,291),
   Rhencullen (24,388), Ginger Hall, Kerrowmoar, Tower Bends (40,309), the kink before Windy (51,615),
   Cronk-ny-Mona (58,506).
7. Widths: stop using 7.30 m everywhere. Start and Bray Hill top about 8.1 to 8.4 m; open A3 and Mountain
   probably 6.3 to 6.8 m. Get one tape or map measurement on the Mountain to fix the scale before changing.
8. Make sure the sim hides the road at the crests listed in section 5: Bray Hill top, Ago's Leap, 8.2 km,
   Cronk-y-Voddy, Rhencullen exit, after the Gooseneck, 47.0 km, Hailwood's Rise; and that Creg-ny-Baa is
   visible from Kate's.
9. Road paint: add the double white lines, kerbs, edge lines and junction paint listed in section 5 where
   `road_markings.csv` does not have them.
10. Leave the course length alone: no stretch is out by more than 35 m.
