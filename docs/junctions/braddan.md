# Braddan Bridge (the Jubilee Oak) and Kirk Braddan: junction plans (T-034)

**Record, 18 Dec 2026.** Two junctions 145 m apart. At **Braddan Bridge** the course comes up Peel Road from the
south-east, passes south of the Jubilee Oak's island (the oak planted 1887) and leaves west over Braddan Bridge;
Braddan Road leaves north from the ring round the oak. At **Kirk Braddan** Saddle Road leaves south-west at a painted
mini-roundabout (map node on our line at 2,776.9 m), by the old church. Layouts `Braddan Bridge (Jubilee Oak)` and
`Kirk Braddan (Saddle Road)` in `data/junction_layouts.yaml`, behind `scenery.junction_layouts` (false restores
0.36.0). Method: `docs/junction-layouts.md`.

![Plan, Braddan Bridge](braddan-bridge-plan.png)
![Plan, Kirk Braddan](kirk-braddan-plan.png)

Plan drawings from the section build (north up, metres from each junction's map node; dark grey the course, light
grey the pad, green the standing islands, pale blue the island lifted for racing, white the disc, brown the wall).
Lines from OpenStreetMap, (c) OpenStreetMap contributors, ODbL.

Sources: SEEN = 2022 car film (open roads) 194-212 s, 2023 onboard (race day) 73-83 s. MAP = OpenStreetMap extract of
17 Dec 2026. ESTIMATED = rule or judgement.

## What was wrong in 0.36.0

- **The wall** (Chris: "Wall at Jubilee Oak roundabout is incorrect"): the survey's stone wall on the right (rows
  2,580-2,614 m from 2022, 2,594-2,635 m from 2023) was drawn along the course's edge across the mouth of Braddan Road
  and round towards the island, closing the road. The films show the tall rubble retaining wall on the right up to the
  junction, then the road opening wide to the right and the wall turning up Braddan Road behind its east footway
  (2023 74.6-75.5 s, with spectators on a timber scaffold on it; 2022 196.0-197.9 s).
- **No Braddan Road at the ring**: the map's road was a ribbon that did not reach the ring; the junction's east side
  (MAP east footway up to 6.5 m beyond our edge at 2,620 m) was grass.
- **Kirk Braddan** (Chris: "Braddan mini roundabout not properly aligned with junction"): the disc was painted at
  2,813 m, 36 m past the junction, and the course's give-way line at 2,786 m, 9 m past the node, both from the 2023
  onboard's rows, which are placed about 16 m late here.
- **The course's line**: an overlay on the map registers to about 1 m at both junctions. No line error to correct.

## Arms

| Arm | Width | Modelled | Level at the course edge | At 60 m | Steepest | Give way | Footways | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Braddan Road (north from the ring) | 7.6 m ESTIMATED (two lanes and a splitter SEEN 2022 197.1 s) | 119 m | 19.78 | 21.59 (1.81 m up) | 4.5 % (allowed 9 %: SEEN 2022 197.1-197.9 s the road climbs steeply away) | 3 m out at the ring (ESTIMATED), centre line from 13 m | 1.8 m both sides (MAP west, SEEN 2023 74.8 s east; widths ESTIMATED) | line MAP way 165129764 |
| Saddle Road (south-west) | 7.0 m ESTIMATED (two lanes SEEN 2022 210.6 s) | 145 m | 20.66 | 22.10 (1.44 m up) | 4.0 % | 9 m out with a triangle (ESTIMATED, rule) | 1.8 m south-east side (MAP); none by the memorial (SEEN 2022 211.0 s) | line MAP ways 1178649166, 60473160 |

## Islands, areas, walls, markings

| Item | Value | Source |
| --- | --- | --- |
| Jubilee Oak island | unchanged: `road.islands` and `landmarks.py` draw it (3.5 m, kerb, grass, the padded oak); the layout keeps its pad off it and the ground at its level | MAP tree node; SEEN 2023 75.6 s |
| Ring north of the oak | paved, part of the pad | MAP ring centre line 6.1-6.9 m from the oak; SEEN 2022 198.5-199.2 s |
| East side of the mouth | paved out to the east footway's kerb line | MAP footway 1167978478; SEEN 2022 196.0-197.9 s, 2023 74.8-75.5 s; kerb line ESTIMATED |
| Braddan Road splitter island | kerbed, paved top, 0.12 m kerb, about 1.8 by 7.5 m; yellow keep-left bollard at its south nose, white bollard behind | MAP crossing island 10862521392; SEEN 2022 196.0-197.9 s; sizes ESTIMATED; race day not resolved in the 2023 onboard (kept: it is off the course) |
| Braddan Road east retaining wall | stone (rubble), 2.2 m high, 0.6 m thick, 2.25 m behind the kerb, from 2,597 m round the corner and 70 m up Braddan Road (113 m) | SEEN 2023 74.6-75.5 s, 2022 196.0-197.9 s; height from the 2023 survey row (about 2 m); line from the MAP footway (ESTIMATED) |
| Kirk Braddan disc | 2,776.5 m on the line, 3.0 m | MAP node 2,776.9 m; SEEN 2022 211.1-211.9 s; size ESTIMATED |
| Kirk Braddan approach island (2,745-2,770 m) | recorded, not drawn (lifted for racing) | SEEN 2022 208.9-211.1 s (kerbed, keep-left bollards); SEEN 2023 81.2-81.6 s gone |
| Kirk Braddan corners | 8 m both | MAP footway; SEEN 2022 210.6-211.8 s; radii ESTIMATED |

## Paint on the course changed here

- Kirk Braddan disc 2,813 m to 2,776.5 m; course give-way line 2,786 m to 2,770 m and its triangles 2,792 m to 2,766 m
  (the 2022 car film's rows and the map node; held in `data/paint_survey_holds.csv`).
- Braddan Bridge: none.

Reasons in `docs/windows-findings.md`, 18 Dec, Braddan Bridge and Kirk Braddan.

## Budget

Section build 1.25-3.45 km with all four layouts (Quarterbridge's two and these two), per 180-degree view every 50 m:
before max 471 objects and 752,699 triangles; after max 477 objects and 757,481 triangles.

## Acceptance (T-034)

| Item | State | Evidence |
| --- | --- | --- |
| The roundabout sits on its map point and lines up with the arms | met | Braddan Road's line is the map's and meets the ring; the ring and the oak's island are the map's; Kirk Braddan's disc on its node (0.4 m); overheads beside the map (`work/quarterbridge_t033/render/ov_b1_br.png`, `ov_b1_sr.png`, not committed) |
| The wall's place, height and kind match the films | met, height and line ESTIMATED | the wall stops closing the mouth and turns up Braddan Road behind the east footway, rubble stone, 2.2 m; `work/quarterbridge_t033/br_wall.jpg`, `br_new.jpg` (not committed) |
| Reads as the real junction at walking pace | mostly | Braddan Road open, climbing, kerbed, with its island and bollards; open items below |
| Side by side with films from three points | done | `work/quarterbridge_t033/br_new.jpg` (2,576, 2,596, 2,611, 2,621 m), `kb_new.jpg` (2,746, 2,761 m) |
| Within budget, one switch | met | above; `scenery.junction_layouts` |
| Chris's drive | open | |

## Open

- Chris's drive.
- Kirk Braddan's signs (give way and mini-roundabout, 2,785 m L and 2,790 m R from the 2023 onboard at 81.45 s) are
  likely about 16 m late, as that film's paint was: they now stand past the give-way line (signs lane).
- A white railing on the course's left at about 2,625-2,635 m, opposite the oak, folds into a V across a mapped mouth
  (in 0.36.0 too; edge lane).
- The side roads' first 45 m use the junction-surface asphalt, which renders lighter than the course offline; the
  films show one sheet (check in the game).
- The disc's raised dome and arrows, the white ring painted round the oak's island (SEEN 2022 198.5 s), the bank and
  scaffold above the Braddan Road wall (race-day life, off).
