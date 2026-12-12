# Road shape and driving line review, build v16s (12 Dec 2026)

Opus review, approved by Chris on 12 Dec. Read-only apart from this file. Build: `build/lap` v16s (lap 60,790.1 m,
heights from logged drives on 99.7 % of the lap, AI lap estimate 19:11.9).

**SEEN** means read off a film frame, a film's on-screen speed, or a measured source (logged drives, ICESat-2).
**ESTIMATED** means derived, judged, or from a guide. Stations are ours (lap metres), unless marked.

Sources: 2016 Mark Higgins car-record onboard (Fifth Gear / North One for Subaru, YouTube r2owD951bR0; speed per
second, `work/video_higgins/stations.csv`, `speed_minima.csv`, `docs/film-2016-higgins.md`); 2023 travelling-marshal
onboard (frames `work/video_2023/survey/frames`, widths `docs/film-2023-2017.md`); 2025 Dean Harrison race onboard
(`work/video_harrison/survey/frames`); open-roads film captions (`data/corner_names_film.csv`); 2008 circuit guide
(CG08) and Hickman 2018 commentary (PH18) through `data/pace_notes.csv` and `data/pace_events.csv`; Chris's logged drives
and the riders' shared GPX through `data/road_profile.csv`; NASA ICESat-2 (`build/lap/height_check_icesat2.csv`);
OpenStreetMap contributors (ODbL), the plan of the road. Film frames were looked at, never copied.

Method (all computed from build files, nothing driven): heights and grades from `build/lap/centreline.csv`; vertical
radius over a 30 m chord; centre radius as a circle through points 15, 30 and 50 m either side; AI line rebuilt from
`build/lap/ai_line.csv` (offsets on the centreline); "needed radius" = Higgins speed (readout x 0.9643, the film log's
lap-wide scale) squared over 1.3 g or 1.5 g, the slowest reading within 40 m. Higgins stations are good to about 30 m.
Three offline renders in `out/renders/road_shape/` (shape only; the renderer draws the road too bright and drew
terrain only).

---

## 1. Elevation and gradients

The profile comes from logged drives (3 to 4 passes on almost every metre), with film and guide events added on top
(`build/lap/road_events_built.csv`, 52 rows). ICESat-2 (16 footprints within 12 m of the road, SEEN): ours sits 2.4 m
above on median, spread 1.3 m (median absolute deviation). A constant offset does not matter to the driver; the spread
says the shape is sound. The film's horizon is no help on absolute grade (Higgins's camera moves; the bike cameras
lean), so the check is on **where crests, dips and climbs fall**, against what the films show.

### Places where the films and the build agree (SEEN in the film, height from the drives)

| Place | Film | Build |
| --- | --- | --- |
| Bray Hill top | Higgins 158.5-159.5 s (0.55-0.63 km): the road drops out of sight, rooftops fill the screen | Grade -1 % at 500 to -7 % at 700, -13.8 % at 900 (steepest 30 m on the lap's descents) |
| Bray Hill bottom | Higgins slowest at 1,011 m, "in the dip at the junction at the bottom" | Lowest point 1,025 m; compression at 950 m (vertical radius 410 m, +1.1 g at AI speed) |
| Ago's Leap | Higgins 167.5-169.5 s (1.2-1.35 km): climbs to a skyline | Crest at 1,331 m, +6 % before it |
| Quarterbridge | guides: downhill approach, heavy stop | -7 to -8 % from 1,700 to 1,950 m |
| Halfway House | Higgins 283-285 s: rise to a skyline, the car lifts at 8,145 m | Natural crest at 8,102 m (25 m above the dip before it) |
| Glen Helen to Creg Willey's | climb past Sarah's Cottage | +3 % to +11 % (steepest 12.5 % at 15,760 m) |
| Barregarrow descent | Higgins 495.5-503.5 s: falls steeply between hedge banks from the chapel | -7 to -9.8 % from 20,550 to 20,900 m |
| Rhencullen | Higgins 556.5-563.1 s: crest into the first right, a left by the white houses, then a crest that disappears right (the jump) | Crest 24,391 m; jumps at 24,525 and 24,725 m |
| Ballaugh Bridge | Higgins 605.8-607.4 s: the hump hides everything until the crest | 1.4 m rise over 30 m to 27,500 m; car speed ours 66-71 / real 61 mph |
| Gooseneck to Guthrie's | steep climb | 7.6 % average, 12.7 % at the Gooseneck |
| 46.9-47.0 km | Higgins 955-957 s: crest against the sky with a hut | Crest 47,326 m (ahead of the camera, as filmed) |
| Hailwood's Rise | Higgins 1,009-1,015 s (50.1-50.5 km): tops out against the sky | Highest point of the lap, 425.9 m at 50,675 m (real summit about 422 m, ESTIMATED from published figures) |
| Kate's to Creg | Higgins 1,087.5 s: whole run down visible, about 750 m | Crest 54,462 m, then -7 to -10 % |
| Creg to Brandish | long falling straight | -5 to -7 % steady to Brandish |
| Governor's Bridge | descent to the hairpin, the dip, climb to Glencrutchery Road | -5 to -7 % to 59,855; dip 59,900-60,000; +3 % to 60,050 |

### Places where they disagree

| # | Place | Film (SEEN) | Build | Reading (ESTIMATED) |
| --- | --- | --- | --- | --- |
| E1 | **Crosby jump, 7,900 m** | Higgins flat at 174 mph through 7,900 m; the car lifts only at 8,145 m, on the Halfway House skyline | A 0.6 m jump event centred at 7,900 m (`pace_events.csv` 7,700-8,100, "Crosby crest (past the pub)") on a +3 % climb; -1.23 g at AI speed, 4th sharpest on the lap. The natural crest is at 8,102 m | The event sits at the middle of its 7,700-8,100 range, about 200 m before the real crest. The jump the riders talk about is the one at 8,100. |
| E2 | **Barregarrow bottom, 20,900-21,100 m** | Higgins 503.5 s: the bottom at 20.87 km, then "it climbs again from 505.5 s" (about 20.95-21.0 km); 2023 frame s_20900: the road beyond the houses looks level to rising (low confidence) | The descent goes on: -5 % at 20,950, -1.4 % at 21,000, -3 to -4 % to 21,100; the first rise is at 21,200 (+1 %). The compression event was built at 0.27 m of 0.6 (peak 0.24 g) because the drives already show 0.33 m | The best-known compression on the course is gentler than it should be, and there is no climb out. One-pass-quality data here (3-4 passes, but GPS smooths a stream valley 50 m across). |
| E3 | Gooseneck to 41.6 km | Higgins 867-869 s: "road tops out against the sky" at 41.4-41.55 km | Steady +8 to +11 % climb, no change of grade | Probably a steep pitch easing (convex) we do not have. Low weight: one film, no height. |
| E4 | Cronk-y-Voddy | Higgins 441-444 s: climbing to a crest 150-200 m ahead of 16.85-17.0 km, by the crossroads sign (17,410) | Crest at 16,862 m, dip to 17,000, then a long climb to 17,571 | Inconclusive (crest could be ours at 16,862 seen early). Look in the drive. |

No disagreement found at the Verandah (ours a gentle -0.6 % fall along the hillside, consistent with the films, no
crest or dip shown), the Bungalow tram crossing (ours level, 409-410 m; no film shows a crest there; the tram rails are
a surface item, not a height) or Brandish (steady -6 % into the left).

## 2. Camber and crossfall

What we build (`pipeline/build_track.py` 813-833, `config/course.yaml road.crossfall`, `config/track.yaml camber`):
a 2.5 % crown everywhere (DMRB default), plus a 3 % tilt down to the outside of the bend at 12 stretches the guides call
adverse (2,031 m in all: Selborne Drive, Quarterbridge exit, Greeba Castle, Appledene, Black Dub (two rows),
Sarah's Cottage (2 %), Douglas Road Corner, Glen Tramman approach, Sky Hill, Whitegates, Keppel Gate). There is **no
positive camber (banking into a bend) anywhere**.

What the films show: **nothing usable**. The Higgins log says camber and tilt cannot be read (camera moves and rolls);
the 2023 and 2025 cameras lean with the bike. So every camber in the build is ESTIMATED from the guides, and the films
can neither confirm nor reject them.

Notes on the places named in the brief:

- **Glen Helen**: no guide calls it adverse; built as crown only. Chris's v16q note was the drop off the edge (fixed in
  v16r), not the camber.
- **Quarterbridge**: the exit "falls away after the apex" (CG08) is built (1,960-2,060 m).
- **Governor's Bridge**: no guide note; crown only. Nothing to change without a drive.
- **The Mountain**: only Keppel Gate is built adverse (54,220-54,300). No guide in `pace_notes.csv` names other
  Mountain adverse cambers, so none are proposed. If Chris or the Sim Centre riders know of others (Guthrie's, the
  33rd), they are a one-line row each in `data/pace_events.csv`.
- **Stella Maris (39,102)**: CG08 says "good camber" (banked). Not modelled: the build cannot bank a bend.
- The adverse tilt follows the bend (scaled by `tanh(k x 300 m)`), so on a near-straight stretch it fades out; that is
  intended.
- **Black Dub's** two adverse rows (14,140-14,424) follow the pace note at 14,224 (published mileage 8.8). The caption
  (14,640), the 2023 and 2025 films' "Black Dub" building (14,560) and the Higgins minimum (14,576) sit 300-400 m later.
  The left-right may be either; check in the drive before moving it.

## 3. Width

Built (`config/course.yaml road.width_sections`, Chris's 11 Dec "majority of films" decision, in since v16d):

| Stretch | Built median |
| --- | --- |
| Glencrutchery Road (60,300-450) | 8.5 m |
| Bray Hill to Quarterbridge | 7.3 m (Quarterbridge 10-13 m, Braddan 11.5 m by lane count) |
| Quarterbridge to Greeba | 7.3 m |
| Greeba to Kirk Michael (9,000-22,500) | 6.7 m |
| Kirk Michael to Ramsey and up to the Gooseneck | 7.3 m |
| **Mountain, 41,000-56,800** | **6.6 m** |
| Brandish to Governor's | 7.3 m |

**The open question from 11 Dec is already settled in v16s: the Mountain is built 6.6 m, not 7.3.** Evidence for Chris:

- 2023 film, 9 rows on the Mountain measured between the painted edge lines (SEEN lines, ESTIMATED scale, 6 % scale
  error plus 0.5 m reading error each): median 6.2 m; with the 0.2-0.3 m of tarmac outside each line (SEEN) about 6.7 m.
- 2016 film, 8 values Gooseneck to Windy: median 6.5 m (camera height 1.10 m +-12 %, so 5.7-7.3 m).
- Built 6.6 m sits inside both. Keep it. Moving it to 6.7 would be inside the error; not worth a rebuild.

Remaining differences larger than the error (2023 film unless marked; film width corrected by +0.5 m where read
between edge lines):

| Station | Film | Built | Comment |
| --- | --- | --- | --- |
| 170 and 60,526, Glencrutchery Road | 11.1, 11.7 kerb to kerb | 8.5 | The 2016 film reads 8.1-8.4; the 2023 rows may include the pit-exit merge. Leave until the pit layout is settled. |
| 38,033, Ramsey terraces | 5.9 kerb to kerb | 7.3 | 1.4 m too wide; walls and doors at the kerb, so it matters for the look of Ramsey |
| 38,476, climb out of Parliament Square | 8.3 | 7.3 | 1.0 m too narrow |
| 25,743, Bishopscourt | 6.3 | 7.3 | Higgins 6.4-7.0 on Kirk Michael to Ballaugh agrees it is narrower |
| 42,424, 26th Milestone to Guthrie's | 5.4 + 0.5 = 5.9 | 6.6 | 0.7 m too wide |
| 50,333-51,338, Brandywell to Windy | 7.0-7.5 + 0.5 | 6.6 | 0.9-1.4 m too narrow (lay-bys and hatched bays SEEN at Windy) |
| 54,853 and 56,651, below Kate's and above Brandish | 5.7-5.5 + 0.3-0.5 | 6.6 | 0.6-0.8 m too wide |
| 30,817, Sulby village | 8.2 | 7.3 | the 2016 film gives 6.5 on Sulby Straight: the village is wider than the straight |

All ESTIMATED (one film's scale). A single tape measurement (`docs/film-2023-2017.md` list, 4.5 km or the Mountain
Mile) would turn every film width into a measurement. Risk: a width change moves the road edges; check that the painted
edge lines move with the edge and the centre-line paint stays (the road-paint rule).

## 4. Corner geometry and the line

### 4.1 Where the record car is faster than our road allows

Test: at each of the 72 real speed minima and along the whole lap, the radius the 2016 car needed (at a generous 1.3
to 1.5 g) against our centre radius and our AI line's radius. A corner is suspect where **the record car could not
have gone round our centre line at the speed the film shows**, and where the centre radius over 30 m is much tighter
than over 100 m (a kink in a smooth bend). After the v16d kink smoothing and the v16r eases, these remain (SEEN speed,
ESTIMATED cause):

| Station | Place | Higgins (SEEN) | Centre radius 30 m / 60 m | Needed at 1.5 g | Our AI | Note |
| --- | --- | --- | --- | --- | --- | --- |
| **33,010-33,040** | **Kerrowmoar** | 115-116 mph, minimum 109 at 33,148 | **68 / 77 m** | 166 m | 86 mph | Already smoothed (`smooth_kinks [33029, 15, 70]`), still 36 deg in 80 m. Both guides: flat out. 2025 film s_33020 (Harrison, 3rd gear): the road ahead nearly straight in the tree tunnel, rider at the right edge. 2023 film s_32980: a gentle left with a chevron far ahead. Render `m_32980.png`: our road makes a visible left-right S with a junction at about 80 m. |
| **19,580-19,610** | after Handley's (McGuinness's) | 156-157 mph | **76 / 111 m** | 306 m | 117 mph | 18 deg in 80 m but concentrated (30 m radius 2.3x tighter than over 100 m). 2023 frame s_19540: a gentle open right. Render `m_19540.png`: our road wriggles left-right about 100 m ahead. |
| 20,900-20,925 | Barregarrow bottom | 137 mph | 85 / 107 m | 237 m | 122 mph | `smooth_kinks [20910]` applied; still a kink. Same place as E2. |
| 21,658-21,668 | 13th Milestone | 118 mph | 81 / 101 m | 176 m | 92 mph | |
| 40,210 | Tower Bends | 102-108 mph | 53 / 78 m | 130 m | 83 mph | 30 m radius 2.4x tighter than over 100 m |
| 43,046 | Guthrie's | 86 mph | 43 / 54 m | 93 m | 64 mph | sharpest curvature step on the lap at speed (0.63 deg/m over 5 m) |
| 43,322 and 43,614 | Mountain Mile approach | 112, 131 mph | 79 / 87, 82 / 105 m | 158, 217 m | 86 mph | |
| 51,767 | kink before Windy | 134 mph | 100 / 121 m | 228 m | 114 mph | smoothed in v16d; still tight |
| 54,632 | Keppel Gate / Kate's | 126 mph | 90 / 112 m | 200 m | 109 mph | |
| 28,500-28,560 | **Ballacrye** | 163-169 mph, flat | 305 m centre; line 409 m | 400 m | **108 mph** | A right bend of 20 deg over 160 m with a 0.6 m jump in it. At 166 mph even the line radius needs 1.37 g before the crest takes any weight off. Real riders flick right as they land. The AI's 58 mph shortfall is the largest on the lap. |

For every row the road is wide enough that a perfect line could open the radius (computed), so a human can still drive
them quickly; what the driver feels is a **twitch in a bend that should be one smooth arc**, and the AI brakes for it.

### 4.2 The slow corners: junction corners too sharp?

At the junction corners the map line meets at a sharp vertex, opened to a drivable line (`road.min_radius_m: 9`). The
built centre radii (20 m chord): Quarterbridge 11.5 m, Parliament Square 11.6, Ramsey Hairpin 10.1, Gooseneck 15.3,
Signpost 16.6, Ballacraine 18.3, Sulby Bridge 23.1, Braddan 25.1, Creg-ny-Baa 38.0, Governor's 9.1.

The record car's slowest speeds (SEEN, corrected) need line radii, at 1.3 g, of: Quarterbridge 27 m, Braddan 63,
Ballacraine 67, Sulby Bridge 52, Parliament Square 17, Ramsey Hairpin 15, Gooseneck 32, Creg 60, Signpost 47,
Governor's 5. The real-to-our-AI speed ratio at these slow corners is 1.5 to 1.65; at fast corners it is 1.1 to 1.3. If
the slow corners were the right shape, one vehicle difference would give one ratio. Two readings (ESTIMATED):

- The 90-degree junction corners (Quarterbridge, Braddan, Ballacraine, Sulby Bridge, Signpost, Creg) are probably
  **too sharp**, by up to about twice in radius. The hairpins (Ramsey, Governor's) and Parliament Square are about right.
  Chris (v16q): "Quarterbridge and Braddan junctions look wrong" (the lane count was fixed in v16r, not the radius).
- Part of the ratio is the AI line (4.3), and part may be the Higgins readout (wheel speed, AWD, reads high under
  power). The evidence is medium, not strong: no film gives a kerb radius.

### 4.3 The AI line

- The line is the least-squares minimum-curvature line within `edge_margin_m` 1.3 m of each edge (`pipeline/aiw.py`
  `racing_line`). It uses up to 4.4 m off centre and touches an edge limit on 14 % of the lap (build log).
- Its shape agrees with the record car: speed-trace correlation 0.969, 36 of 72 minima within 30 m (flow check, SEEN).
- **At the slow corners the AI line is tighter than the road's own centre line** (computed): Quarterbridge line 8.2 m
  against centre 11.5 m, Braddan 13.8 / 25.1, Ballacraine 12.7 / 18.3, Signpost 11.6 / 16.6, Creg 27.5 / 38.0. The AI's
  own corner limit agrees (24 mph at Quarterbridge implies about 9 m at its grip). A racing line should be wider than the
  centre line, never tighter. Likely cause (ESTIMATED): `lsq_linear(..., max_iter=60)` stops before the solution
  settles at sharp corners, or the second-difference objective on 5 m points trades the apex for the approach. This
  touches only the AI (not the road or what Chris drives).
- **Car against bike**: the bikes in the 2023 and 2025 films run within 0.5 m of the edge (2025 s_33020, right edge at
  Kerrowmoar) and peel late; a car needs 1.3 m to its centre. That difference is right and does not matter; the car AI
  should not copy the bike line. It matters only for the replay "feel" of the AI in narrow places (Ramsey terraces,
  Mountain 6.6 m), where the AI has 2.0 m either side of centre.
- AI pace: about 10 % under the record car overall (flow check). The Ballacrye, Rhencullen 24,525 (97 / 138 mph),
  Milntown 36,466 (109 / 145) and Verandah 47,980 (113 / 145) shortfalls are the crest model in a bend
  (`crest_unload_bend_max` 0.6, `crest_careful_at`), not the road: at Milntown the line is straight (radius 2,300 m) and
  the crest alone caps it.

## 5. Corner names and stations

Names approved 8 Dec (`docs/track-settings.md`) against the newer anchors (`data/film_anchors.csv`, 208 rows,
2023 and 2025 films, checked 12 Dec) and the Higgins minima:

- **Agree within 70 m** (SEEN in at least one anchor or minimum): Quarterbridge, Braddan, Ballagarey, Glen Helen
  (Hotel 15,475), Handley's (side road 19,174), Barregarrow top and bottom (parapets 20,884-20,893), Douglas Road
  Corner, Ballaugh Bridge, Sulby Bridge, Ginger Hall, Parliament Square, Ramsey Hairpin, Gooseneck (Rhowin Road
  41,013), Guthrie's (memorial 43,002), Bungalow (footbridge 49,747 just after), Windy Corner, Kate's Cottage, Creg-ny-Baa,
  Signpost, Governor's, Schoolhouse (footbridge 37,600).
- **The Highlander, 9,214 m**: the mapped and filmed Highlander building is at **8,753 m** (both films, checked 12 Dec);
  the caption came at 9,170. The name is 460 m after the pub. If the name means the pub, move it to about 8,750-8,800.
  Low risk (a name, a camera).
- **Black Dub, 14,224 m**: see section 2; the film and the record car's minimum point to 14,560-14,640.
- **Cronk-y-Voddy Straight, 17,243**: the crossroads is at 17,410 (both films); the name is the straight before it,
  so fine.
- `data/corner_names_film.csv` column `pace_notes_m` is stale (Ballacraine 28,544, Ballaspur 36,366, Mountain Box
  43,710: the pre-8 Dec values). Not used for geometry; misleading to a reader.
- **`data/pace_notes.csv` has two malformed rows**: Glen Duff (line 49, 21 fields) and Cruickshank's (line 56, 23
  fields): unquoted commas in `position_from` shift every later column. `csv.DictReader` reads the station right, so
  the build is not affected today, but anything that reads `kind`, `line`, `camber_surface` or `confidence` for these
  two gets the wrong field, and pandas refuses the file.

## 6. What the driver feels: steps, kinks and the vertical-g list

Build log (`out/logs/build_v16s.log`): ceiling 1.0 g away from events; the ten sharpest places are all intended events:
Ballaugh Bridge 27,498 (-1.48 g at 112 kph), Ballacrye 28,549 (+1.28), Rhencullen 24,750 (+1.26) and 24,502 (+1.17),
Wagon and Horses 8,646 (+1.25), Milntown Bridge 36,466 (-1.25), Quarterbridge approach 1,606 (-1.25), Kerrowmoar jump
33,394 (-1.24), **Crosby 7,897 (-1.23; misplaced, E1)**, Black Dub 14,298 (+1.21). These are at AI speed; a driver 10 %
quicker feels 20 % more.

- Largest grade change over 5 m (computed): Ballaugh Bridge 6.9 points (intended), Whitegates dip 38,849 5.7 points
  at 114 kph, Schoolhouse dip 37,651 3.3, McGuinness's 19,647 3.1, Handley's dip 19,107 2.9: all film or guide events,
  shaped by speed since Run 11. No unintended step in the drive profile was found.
- Largest curvature steps at speed (above 108 kph): Guthrie's 43,034, Ballaugh Bridge 27,509 (bridge approach, may be
  real), 43,341, Barregarrow 20,890, Whitegates 38,846, Tower Bends 40,206, Glen Duff 35,039, Greeba Castle 9,325,
  Ginger Hall 32,549, 38,579, Schoolhouse 37,641, Kerrowmoar 33,049. Five of these are in the 4.1 table.
- Chris's drives: Run 11 "flow very good", "bumps far too sharp" (fixed by speed-shaped events); v16q "road lightly
  bumpy from Glen Helen" (surface, not shape). No later note on jumps or kinks; the handoff still asks him to feel
  Kerrowmoar and the run to Windy.

---

## Proposed changes, ranked

| # | What | Why (evidence) | Risk to the flow Chris liked | Drive first? |
| --- | --- | --- | --- | --- |
| 1 | **Kerrowmoar, 33,000-33,060: a full ease** (as the v16r eases: `smooth_kinks`, within the road edges, paint by station) | Higgins 109-116 mph SEEN where our centre is 68-77 m (needs 166 m); both guides "flat out"; 2023 and 2025 frames show a near-straight tree tunnel; already on Chris's feel list; AI 86 mph | Low: a twitch removed in a fast stretch | Yes: Chris named it; ask him first, then drive |
| 2 | **Crosby jump: move from 7,900 to the crest at about 8,100** (`data/pace_events.csv` row 7,700-8,100 to 7,950-8,250) | Higgins lifts at 8,145 SEEN; our drive crest at 8,102; the jump now sits on a +3 % climb 200 m early (-1.23 g) | Low to medium: the jump the driver knows moves 200 m | Yes |
| 3 | **Second batch of bend eases**: after Handley's 19,594; Tower Bends 40,210; 13th Milestone 21,663; Barregarrow bottom 20,912; Guthrie's approach 43,046 and 43,322; kink before Windy 51,767; 54,632 | SEEN Higgins speeds the centre line cannot carry; 30 m radius 2 to 3 times tighter than the bend around it; 2023 frame at 19,540 a gentle open right | Medium: seven places, each a small change; done as v16r, one by one, with the map node check and the 2023 frame | Approval, then drive |
| 4 | **Barregarrow bottom: a real compression and climb-out** (let the compression event add its full 0.6 m and a short rise to about 21,000; `event_check_profile` off for this row) | Higgins: climbs again from 505.5 s SEEN; built 0.27 m of 0.6, no climb until 21,200 | Medium: famous feature; it gets harsher | Yes |
| 5 | **Ballacrye 28,500-28,560**: check the map line in the bend at the jump, ease if the nodes kink; then lift the AI's crest cap there | Higgins flat at 163-169 SEEN; ours 108 mph, the largest AI shortfall on the lap | Low for the driver (radius 305 m); big for the AI | Drive after |
| 6 | **AI line at slow corners** tighter than the road centre: check `racing_line` convergence (`max_iter` 60) and fix | Computed: Quarterbridge 8.2 m line vs 11.5 m centre; AI 1.5-1.65x under the record car at slow corners, 1.1-1.3x elsewhere | None to the road; AI pace and AI spacing at the start | No (offline check; one AI race to confirm) |
| 7 | **Junction corner radii** (Quarterbridge, Braddan, Ballacraine, Sulby Bridge, Signpost, Creg): a per-corner radius from the OSM kerb lines and the 2023 frames, in place of the 9 m vertex rule | Higgins speeds need 1.5-2.5 times our line radius; Chris: Quarterbridge and Braddan "look wrong" | **Medium to high**: the heavy-braking corners change feel; road paint at the corners must move with them | Approval per corner, then drive |
| 8 | Width, local: Ramsey terraces 38,000 to about 6.0 m; climb out of the square about 8.3 m; Bishopscourt about 6.5 m; Brandywell to Windy about 7.3 m | 2023 film (ESTIMATED scale), backed in two places by Higgins | Low to medium; check the edge lines move with the edges | Approval; a tape measurement first would be better |
| 9 | The Highlander name to about 8,750-8,800; check Black Dub (and its two adverse rows) in the drive | Both films place the Highlander building at 8,753 | None (names, cameras) | No / yes for Black Dub |
| 10 | Quote the two `pace_notes.csv` rows (Glen Duff, Cruickshank's); refresh `corner_names_film.csv pace_notes_m` | Malformed CSV | None | No |

Not proposed: any camber change (the films cannot show camber; every camber is from the guides, unchanged since Chris
drove them); the Mountain width (settled, 6.6 m); the course length.

## Must stay as is

- **The height profile from the logged drives** on Bray Hill, Quarterbridge, Ago's Leap, the Halfway House crest,
  Glen Helen to Creg Willey's, Rhencullen, Ballaugh Bridge, Gooseneck to Guthrie's, Hailwood's Rise, Kate's to
  Brandish and Governor's dip: each crest, dip and climb lands where the films show it (section 1 table).
- **The course length and the anchors**: all 19 stretches between Higgins anchors agree within 35 m.
- **The v16r eases** (Union Mills, after the Gooseneck, Hillberry) and the Ballagarey AI caution: the record car's
  numbers bear them out.
- **The Mountain at 6.6 m** and the 6.7 m A3 from Greeba to Kirk Michael: inside the error of two films.
- **The road paint and the road surface**: nothing here needs them moved; any ease or width change keeps the paint by
  station (rule).
- **The speed-shaped events** (Run 11 fix) and the 1.0 g ceiling away from events.
- **The car AI keeping 1.3 m from the edge**: right for a car; the bikes' edge-hugging line is not a target.
- The adverse cambers from the guides, until Chris feels them.

## Summary for Chris

The road's heights are in good shape: every crest, dip and climb the films show lands where our logged drives put it,
and the course length agrees with the record-car film within 35 m on every stretch. The Mountain is already 6.6 m wide
in v16s (since v16d), which matches both films, so the 6.7 vs 7.3 question is closed. Four things are wrong. First,
Kerrowmoar is still a tight kink: the record car goes through at 109-116 mph and both films show a near-straight tree
tunnel. Second, about seven fast bends (after Handley's, Tower Bends, 13th Milestone, Guthrie's, the kink before Windy
and others) are kinked tighter than the bend around them. Third, the Crosby jump sits 200 m before the real crest at the
Halfway House. Fourth, Barregarrow bottom has no climb-out and only half its compression. The junction corners
(Quarterbridge, Braddan, Ballacraine, Signpost, Creg) are probably too sharp, but the evidence is only medium. Separately,
the AI's own line is tighter than the road at slow corners, which is an AI bug, not road shape. Camber cannot be checked
from any film.
