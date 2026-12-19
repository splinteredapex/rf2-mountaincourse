# Film placement audit (T-108 step 1, 19 Dec 2026)

How far each film's time-to-station alignment is off round the lap, measured against things whose station comes
from the map, not from the films. Research only: no anchor, survey row or config was changed. Data:
`data/film_placement_audit.csv` (one row per film and check point). Private work (sheets, readings, scripts, a plot
of every offset): `work/film_placement_t108/` (never committed).

## Method

- **Check points (191):** every public-road mouth of the 0.40.5 build (`junctions.csv`, map mouths; arms within
  25 m merged), every map bridge, footbridge, island and memorial (`landmarks.csv`), ten map footprints hard on the
  road where nothing else stood (Black Dub, Quarry Bends, Mountain Box, George's Folly, Black Hut, Duke's, Windy
  Corner hut, Keppel shelter, Kate's Cottage, Crosby), and service or track mouths to fill gaps over 500 m.
- **Sheets:** for each film and point, 12 frames at the times the *current* alignment (`Alignment.time_at`) gives
  for map station + d, d = -70 ... +70 m (10 m apart near 0); 62 % crop towards the point's side. The tile where the
  thing is abeam gives the offset: **+ = the film's rows land late (too far along)**. Refined at 4-10 m steps where
  the bracket mattered, or with big steps where the thing was off the sheet.
- **Abeam:** 2023 (camera on a pole behind the rider, wide view): the moment the thing leaves the outer edge, plus
  about 0.6 x its sideways distance. 2022 car (windscreen, about 90 degrees): leaves the frame edge, plus its
  sideways distance (about 4 m left, 8 m right; 5 m for overhead). Harrison (sidecar fisheye behind a fairing that
  hides most of the roadside): only overhead bridges, parapets, buildings and wide mouths seen through the screen.
- **Reading error** per point: half the bracketing tile spacing + what "abeam" means for that thing + the lead's
  uncertainty. Median 7 m (2023), 6 m (car), 10 m (Harrison). An offset under its error is not reported as real.
- **Convention bias:** at the 180 readings within 1 s of an existing anchor the median offset is +8 m (2023) and
  +4 m (car): the readers judged the camera with a lead, the anchors were set on the bike, which runs 3-4 m ahead of
  the 2023 camera. Stretches and proposals below use offsets **corrected** by that (2023 - 8, car - 4, Harrison 0);
  the CSV holds the raw readings. SEEN: the frames. ESTIMATED: the leads and the bias.
- Readings by five readers (one per stretch, the two main films read side by side), all SEEN in the frames.

## Results per film (corrected offset, m; median and worst per 5 km)

| km | 2023 median | 2023 worst | car median | car worst | Harrison (read/points) |
| --- | --- | --- | --- | --- | --- |
| 0-5 | -4 | -68 @ 2,401 | 0 | +38 @ 383 (map doubt) | 2 read, -20 worst |
| 5-10 | -6 | -87 @ 5,463 | -2 | -72 @ 6,310 | 1, -8 |
| 10-15 | +4 | -75 @ 12,946 | +4 | +96 @ 12,985 (map doubt) | 1, -8 |
| 15-20 | +2 | +20 @ 16,282 | 0 | -22 @ 15,365 | none |
| 20-25 | +2 | +58 @ 22,400 | 0 | +46 @ 23,093 | 1, +8 |
| 25-30 | -4 | -63 @ 29,013 | +1 | +84 @ 27,867 | 2, -22 |
| 30-35 | -5 | +137 @ 34,137 | 0 | -64 @ 33,242 (low) | 3, +24 |
| 35-40 | +24 | +94 @ 38,737 | +6 | +42 @ 39,422 | 2, +10 |
| 40-45 | -6 | -30 @ 43,631 | +2 | -10 | none |
| 45-50 | -7 | +45 @ 46,170 | +1 | -31 @ 49,697 | 1, +15 |
| 50-55 | +9 | +40 @ 52,219 | +7 | +55 @ 52,421 (fog) | 2, +10 |
| 55-60 | +2 | +63 @ 58,263 | +5 | +16 @ 58,897 | 2, +30 @ 59,144 |
| 60-60.8 | +3 | -23 @ 60,349 | (off course) | | 1, -25 (low) |

Points read: 2023 180 of 191; car 167 of 180 (it leaves the course at 59,535); Harrison 18 of 73 tried (55 hidden by
the fairing or the bank angle). Where both main films read the same point (165), they differ by a median 10 m,
over 20 m at 49 points.

## Stretches over 10 m (corrected, med/high readings, offset above its error)

2023 onboard, worst first:

| stretch (m) | offset | points | likely cause |
| --- | --- | --- | --- |
| 4,296-5,970 Union Mills-Ballagarey | -11 to -87 (median -34) early | 6 | 1.5 km between anchors; the car film is early there too (P036-P039), so read both before applying |
| 34,137-36,396 Bernahara-Glen Tramman-Garey | +45 to +137 late | 4 | no checked anchor for 2 km; P118-P120 off the sheet, placed by objects seen in both films |
| 38,636-38,833 May Hill | +55 to +94 late | 3 | the anchor 794.6 s = 38,838 (checked, Lheaney Road) shows the phone-box crossroads at 38,737: about 100 m late; implied speed 100 m/s there |
| 3,153-3,866 Braddan-Union Mills | -23 to -64 early | 4 | anchor 100.7 s = 3,752 (junction, Ashlar Drive) sits on a drive about 40 m past the mouth |
| 28,828-29,568 Ballacrye-Quarry Bends | -30 to -63 early | 3 | gap between anchors; the car film disagrees the other way |
| 58,263-58,555 Cronk-ny-Mona | +37 to +63 late | 3 | T-089 confirmed: anchor 1195.7 s = 58,332 is on the wrong side road |
| 2,401-2,633 Braddan Bridge | -11 to -68 early | 2 | gap after Quarterbridge |
| 12,946 Ballig | -75 early | 1 | alignment compressed (100-150 m/s) between close anchors |
| 22,400 | +58 late | 1 | the anchor 468.7 s = 22,446 (lane with speed sign) looks like a different lane |
| 36,890-37,148 Glen Auldyn-Milntown | +25 to +33 late | 3 | known (T-069): confirmed |
| 46,170 Mountain Box | +45 | 1 | 1.3 km Mountain gap |
| 49,697-49,741 Bungalow | -15 to -31 early | 2 | the car film reads -31 too at the mouth: check the map mouth |
| 10,742-11,643, 8,433-8,938, 31,828-32,039, 56,295, 38,295, 14,551-15,365 and nine single points | 11-26 | | single gaps between anchors |

2022 car film, worst first:

| stretch (m) | offset | points | likely cause |
| --- | --- | --- | --- |
| 5,463-6,310 Glen Vine | -11 to -72 early | 4 | anchor 375.4 s = 5,816 and a stop at the lights (418-423 s) |
| 27,510-27,867 Ballaugh | +13 to +84 late | 2 | gap after the bridge anchor 1590.5 s |
| 29,568-30,462 Quarry Bends | +16 to +73 late | 2 | conflicts with the anchor 1699.6 s = 29,615 47 m away: one of them is wrong (not proposed) |
| 23,093-23,511 Kirk Michael | +12 to +46 late | 3 | anchor 1340.0 s = 23,138 |
| 36,890-36,984 Glen Auldyn | +15 to +41 late | 2 | anchor 2083.0 s = 36,962 is about 45 m late (T-069 said 25) |
| 11,193-11,643, 4,296-4,491, 3,619-4,064 | -34 to +38 | 2-4 each | gaps; 4,491: the anchor sits about 30 m past Trollaby Lane |
| 39,422, 25,905, 31,828-32,039, 14,212, 49,697, 38,295 | 24-42 | 1-2 each | single points between anchors (25,905 read in low sun) |

Harrison 2025: only two readings pass: the footbridge at 59,144 +30 (high; the 2023 film reads -15 there, so the
two films differ by 45 m) and Ballacaley crossroads 30,462 +24. Quarry Bends to Sulby disagree in sign (-22, +24, +2
over 1.4 km). The start (anchor known broken at 260-410 m): the grandstand comes at d = -130 to -100 and the
alignment implies 220 m/s at the St Ninian's footbridge, so the first 500 m are compressed, not measurable this way.

Not confirmed: Ballacraine "2023 40-50 m late" (both films +12/+14 raw at the white house, P059); the Nook "2023 23 m
early" (the lane mouth reads +4 raw, -4 corrected, at 59,548, so the current alignment is right there); Creg-ny-Baa
"2023 20-40 m late" (both films +11/+14 raw, low).

## Map stations in doubt (no anchor proposed)

- **Tramway 49,159 (the Bungalow crossing):** open moor in both films; the rails cross at about 49,610-49,645,
  about 110 m before the footbridge. The landmark (and anything placed from it) is about 470 m early.
- **Ballig Bridge 12,985:** the car film takes 7 s (about 130 m) from the Mill Road mouth to the bridge; the map has 39 m.
- **St Ninian's crossroads 383:** the map point is about 25 m before the crossroads centre both films show.
- **Service mouth 33,021 (P116):** both films agree about +57: probably mapped elsewhere. 33,242 (P117): two mouths 120 m apart.

## PROPOSED anchor rows (not applied)

Rule: med/high reading, corrected offset at least 15 m and over 1.5 x its error, map not in doubt, the film still
running forwards. Station = map station + the bias (2023 +8, car +4), so the bike convention of the existing anchors
holds. Format `film time s = station m (point)`; the reading behind each is in the CSV.

| film | km | PROPOSED anchors |
| --- | --- | --- |
| video_2023 | 0-10 | 68.66=2409 (P020); 90.21=3161 (P026); 97.72=3627 (P027); 100.11=3760 (P028); 102.55=3874 (P029); 113.96=4304 (P033); 117.50=4499 (P034); 124.20=4926 (P035); 131.99=5471 (P036); 138.28=5857 (P037); 177.10=8441 (P048); 184.36=8946 (P049) |
| video_2023 | 10-20 | 222.41=10750 (P055); 237.40=11651 (P057); 266.28=12954 (P060); 324.17=15373 (P067); 395.76=18943 (P075) |
| video_2023 | 20-30 | 469.08=22408 (P084); 590.46=28836 (P103); 593.38=29021 (P104); 602.61=29576 (P105) |
| video_2023 | 30-40 | 693.83=34145 (P118); 708.21=34922 (P120); 724.52=35677 (P122); 738.11=36404 (P123); 748.13=36898 (P125); 749.76=36992 (P126); 752.86=37156 (P127); 781.24=38303 (P133); 791.99=38644 (P139); 794.66=38745 (P140); 798.04=38841 (P141) |
| video_2023 | 40-60.8 | 960.12=46178 (P154); 1171.18=56894 (P172); 1195.74=58271 (P175); 1197.84=58373 (P176); 1201.58=58563 (P177); 1256.62=60202 (P188) |
| video_car2022 | 0-10 | 55.48=569 (P005); 81.36=895 (P009); 184.51=2405 (P020); 254.08=3623 (P027); 267.62=3870 (P029); 294.63=4300 (P033); 306.06=4495 (P034); 353.35=5467 (P036); 404.48=6314 (P039); 474.30=7179 (P042); 571.63=8942 (P049) |
| video_car2022 | 10-30 | 720.96=11647 (P057); 863.43=14216 (P065); 928.16=15369 (P067); 983.69=16286 (P069); 1161.85=19809 (P077); 1340.36=23097 (P086); 1368.50=23515 (P088); 1414.72=24241 (P092); 1501.24=25909 (P096); 1614.12=27871 (P101) |
| video_car2022 | 30-50 | 1746.04=30466 (P106); 1819.38=31832 (P110); 1830.91=32043 (P111); 2081.70=36894 (P125); 2181.96=38299 (P133); 2265.51=39426 (P143); 2744.53=49701 (P160) |
| video_harrison | | 506.57=30462 (P106); 1008.84=59144 (P179) |

Existing anchors these replace (within 1.5 s, offset 40 m or more against a checked anchor, 20 m against another),
to retire: video_2023 100.7 s = 3,752 (junction), 468.7 = 22,446, 790.7 = 38,592, 792.2 = 38,742 (junction),
794.6 = 38,838, 1195.7 = 58,332; video_car2022 1340.0 = 23,138, 2083.0 = 36,962.
Held back (a reading 15-40 m against a checked anchor within 1.5 s: a second look decides): 2023 at P066, P085,
P108, P111, P129, P130, P161, P174, P179, P191; car at P030, P126; car P105 (+73, would run the film backwards
against 1699.6 s = 29,615). Each rests on one reader: a second witness frame at each before applying is advised.

## Rows that would move more than 10 m if all the proposals were applied (unlocked rows; locked rows are named by `merge`)

| film | roadside_survey | raceday_survey | road_paint_survey | where (by 10 km: 0-10 / 10-20 / 20-30 / 30-40 / 40-50 / 50-60.8) |
| --- | --- | --- | --- | --- |
| video_2023 | 1,374 | 523 | 409 | roadside 379 / 247 / 223 / 451 / 6 / 68 |
| video_car2022 | 668 | (none) | 296 | roadside 225 / 87 / 185 / 156 / 15 / 0 |
| video_harrison | 154 | 86 | (none) | roadside 0 / 0 / 35 / 38 / 0 / 81 |

The paint moves need a reason in `docs/windows-findings.md` before they are applied (CLAUDE.md).

## What could not be checked

- Harrison: 55 of 73 points hidden by the fairing and the bank angle; not a usable placement check for most of the lap.
- The car film in fog 46.2-54.8 km: several Mountain points low confidence or unreadable; culverts at 42,390,
  42,964, 43,045, 43,590 (no parapets to see) unreadable in both films.
- The Mountain has gaps over 1 km with nothing mapped on the road (41,008-42,390, 43,631-45,597, 47,468-48,823,
  49,741-51,624, 52,421-53,615).
- Peel Road bridge 10,563 and Douglas Road bridge 21,943: no parapet pair visible.
- Open spaces (Parliament Square, Governor's Bridge hairpin, Glencrutchery Road avenues): abeam poorly defined, low.
