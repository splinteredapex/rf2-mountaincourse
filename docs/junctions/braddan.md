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
- A white railing on the course's left at about 2,625-2,635 m, opposite the oak, folds into a V across a mapped mouth
  (in 0.36.0 too; edge lane).
- The disc's raised dome and arrows, the white ring painted round the oak's island (SEEN 2022 198.5 s), the bank and
  scaffold above the Braddan Road wall (race-day life, off).

## Follow-ups from the 0.37.0 review (T-055, 18 Dec 2026)

| Fault (review-v0.37.0) | Change | Evidence |
| --- | --- | --- |
| Braddan Road wall: a sheared wedge, a gap and a second block at 2,590-2,600 R | The layout's wall starts at 2,591 (two points along the course, 2.3 m behind the edge as the rest of it); the survey rows along the course end at 2,599 at set-back 2 (the footway), the 2023 ivy bank row at 2,578 | SEEN 2022 car film 196.0-197.9 s, 2023 onboard 75.0 s: one unbroken wall behind the footway, turning up Braddan Road. Section render `work/junction_followups_t055/r_a1_2590.png` beside `frames/video_car2022_196.0.jpg` |
| Kirk Braddan signs past the give-way line (2,783 L, 2,789 R built) | `data/sign_audit.csv`: 2,785 -> 2,767 L, 2,790 -> 2,769 R (map stations; built about 2,765 and 2,768) | SEEN 2022 car film 209.3 s: the give-way and mini-roundabout signs stand on the approach island before the line; the 2023 onboard's placing runs about 16 m late here |
| Side roads' first 45 m lighter than the course | `road_mouth` and `road_side` 12 % darker (config/materials.yaml, old values in the comment) | Offline the course measures 0.83 of the mouth's brightness, of which about 0.9 is the renderer drawing the course's vertex colour, which the game does not: ESTIMATED in the game, the mouth up to about 5 % darker than the course |
| Survey 2,620 R stale | the 2022 and 2023 wall rows now 2,578-2,599 R, set back 2, locked (`hand@`) | as the first row |

The two Kirk Braddan give-way paint rows (2,766 and 2,770 m, moved there by hand in T-034 from the 2023 placing at
2,782-2,784) were not locked: a `merge` would have moved them back. Locked (`hand@`) with `film_survey.py lock`; a
`merge --dry-run` now moves 0 rows in all three files.


## The wall on the tarmac and the pale "pier" at Braddan Bridge (T-093, 19 Dec 2026)

Chris, drive of 0.39.1: "Wall sticking out at jubilee oak". T-087 moved the bridge's right parapet off Braddan Road's
tarmac; review-v0.40.0 (finding 5) still measured 98 wall vertices on tarmac at 2,654-2,657 and a stone pier standing
alone between blue sheets at about 2,650 R.

**Cause (MEASURED, 0.40.0 lap and section build bw093).** Both came from one map road, not from the Braddan layout:

- The wall on the tarmac is the bridge's **left** parapet (`Walls_011_bld_stone`, `_bld_wall`; `walls_on_pad.py` now
  prints the side), standing on a 7 m mouth (`SideRoads_*_road_mouth`) that the side-road rule opened at 2,656 L for the
  map's "TT Access Road" (OSM ways 26475284 / 1175418335). A second mouth opened at 2,662 R.
- That road passes **under** the course: MAP, the course's way at Braddan Bridge is bridge=yes, layer 1; the access road
  is layer 0 with a 3.35 m height limit. ESTIMATED: it is the old Douglas-Peel railway line. The rule took it for a level
  crossing and drew 766 m of road ribbon at ground level from the course, with rule boundaries (stone walls, a hedge)
  along both sides.
- The "pier" is the end of that rule wall beside the right-hand ribbon (pale `stone_wall` / `wall_industrial`, about 8 m,
  1.3 m high), showing between the blue air fence pieces. It is not a bridge pier (`lone_piers.py`: 0 lone piers).

**What the films show (SEEN).** 2023 onboard 77.3-78.7 s: on the left an unbroken white railing on the low parapet over
the gully, no opening; 77.2-79.2 s on the right the Metzeler hoarding runs on to the grey rubble parapet. 2022 car film
199.6-202.0 s: red-white water barriers along the right to the parapet's end pier; no road at the course's level on
either side. (The 2022 end pier is real and stays: it is the bridge's own, at 2,671 R.)

**Change.** `scenery.braddan_access_road_under` (on): two `junction_fixes` entries drop the access road's mouths (lap
2,656 L, 2,662 R; a section build meets them at 2,655 and 2,660). false = the two mouths and the ribbon as 0.40.1.

| Check, section bw093 (2.35-2.95 km), 2,630-2,670 | Off (= 0.40.1) | On |
| --- | --- | --- |
| `walls_on_pad.py` | 2 objects: `Walls_001_bld_stone` 56 and `_bld_wall` 42 vertices, 2,653-2,656 L, up to 1.15 m | none |
| `pad_on_road.py` (drawn road, T-093) | none | none |
| `pad_on_road.py --centreline-width` (the old reading) | `SideRoads_002_pavement` 2 vertices, 10 cm, 2,643 R, 0.31 m inside | the same |
| `lone_piers.py` | 0 lone piers | 0 |
| Section triangles / objects (objects.csv) | 316,676 / 233 | 285,308 / 229 |
| Worst 180-degree view, full detail (draw_budget.csv) | 282,224 tris, 160 objects (2,600) | 251,262, 158 (2,600) |

The course is unchanged: centre line, paint (`road_paint_items.csv`) and every RaceSurface and collision vertex are
identical; only the verge pieces in the two former mouths change (kerb, pavement and grass run on in place of mouth
tarmac), and the ground's vertex colours where the rule walls stood (their contact darkening goes with them). Off gives a build identical to the baseline (track.obj and objects.csv byte for byte).

**The footway lip at 2,644 R is not on the carriageway.** The Braddan layout's footway corner stands 10 cm proud at 4.56 m
right of the centre, but the drawn road there ends at about 4.15 m (its edge pulled in round the oak's island), so the
corner lies about 0.4 m outside the drawn road, on the junction's own tarmac. `pad_on_road.py` measured against the
centre line's `width_m`; it now measures against the drawn RaceSurface (0.10 m in from its edge). On the 0.40.0 lap that
drops only this item (5 objects to 4); the old reading stays as `--centreline-width`.

**Side effects to know.** The access road's ribbon and its rule boundaries (ESTIMATED, by rule, not from a film) go
with the mouths: walls 10-20 m left of the course along 2,350-2,630, down in the valley. The films there show a dark
rubble wall about 0.8-1.1 m at the verge's edge (2023 rows 2,329-2,525 L, 2022 rows 2,375-2,529 L, setback 1), with the
ground falling away behind; neither build draws that wall at 2,470 L (render `on_2470.png` / `off_2470.png`). That is
a separate gap (edge lane), not made by this change.

Evidence (private, `work/braddan_wall_t093/`): `sheet_2650_before_after.jpg` (2023 frame 78.0 s, 2022 frame 201.2 s,
renders off and on at 2,650), `sheet_pier_before_after.jpg`, `sheet_leftwall_before_after.jpg`,
`sheet_2470_before_after.jpg`.

Open: the white railing on the left parapet (SEEN 2023 77.3-78.7 s) is not visible in the renders at 2,650 (a stone
parapet with a grey coping is drawn); Chris's drive.

## The approach wall at 2,329-2,529 L and the white railing on the bridge's left (T-097, 19 Dec 2026)

**1. The wall at 2,329-2,529 L is built; the gap was the section build's pit strip (MEASURED).** A section build puts a
pit strip on the left (`pit.side` defaults to left) and `Scenery.in_pit_strip` keeps every wall off it. T-093's section
bw093 (2.35-2.95 km, pit at 40-260 m) had its pit along 2,390-2,610 L: the T-093 render at 2,470 shows the pale pit
strip where the wall should be, and its render log lists `PitLane` objects from 2 m. The lap has no pit there:

- 0.39.1 lap film check (`out/film_check/v0.39.1/heights.csv`): wall 0.78-0.85 m at every 10 m of 2,320-2,520 L,
  all `within`, except 2,390 L (0.24 m, a lap station near the 2,370 gateway; the section reads 0.83 m there).
- 0.40.1 lap render at 2,470 (`lap0401_2470.png`): the ivy-topped rubble wall is there.
- Section ba097 (2.0-3.0 km, pit moved to 2,860-2,980 R), film check `--heights-only`, built height / offset, L:
  2,330 0.81 / 1.0; 2,350 0.78 / 1.0; 2,370 0.79 / 1.0; 2,390 0.83 / 2.1; 2,410 0.81; 2,430 0.81; 2,450 0.80;
  2,470 0.79; 2,490 0.82; 2,510 0.81; 2,530 0.76 (all 2.1 m). Film: 0.8-1.1 m (SEEN 2023 68.4-72.5 s, 2022 183.8-192.9 s).

No change to the model. For section checks here, put the pit off the stretch:
`pit: {side: right, start_m: 860, length_m: 120, width_m: 5.0, taper_m: 30}` on a 2.0-3.0 km section.

**2. The white railing on the left of the bridge (scenery.braddan_left_railing, on).** Cause: the map bridge's
default 1 m stone parapet (with piers and boards) ran the whole left side, 2,638-2,702, and nothing drew the railing
there (`near_objs`: no railing geometry in 2,630-2,710 L). SEEN 2023 onboard 76.4 s: the Metzeler hoarding on the left
over the gully; 77.2 s: it ends and an unbroken white railing starts, panels of upright bars with hooped tops on a low
parapet; 78.0 s: it runs to a low dark rubble wall; 78.6 s: that wall (survey rows 2,643-2,663 L railings,
2,663-2,702 L low stone wall). Change: a style in `config/landmarks.yaml` listed before T-087's, whose left run is
two pieces (new in `pipeline/landmarks.py`: `bridge_run_pieces`, a run may be a list of `{from_m, to_m, ...}` with
its own style keys): 2,643-2,663 a low stone parapet with the white hooped railing on it, no piers or boards;
2,663-2,702 the stone parapet as before. The right run is T-087's. ESTIMATED: the ends (+-3 m), parapet 0.35 x 0.4 m,
railing 0.8 m, bars 0.13 m, hoops 0.45 m, posts 2.5 m. false = as 0.40.2.

| Section ba097 (2.0-3.0 km) | Off (= 0.40.2) | On |
| --- | --- | --- |
| Worst 180-degree view, full detail (2,250) | 351,312 tris, 186 objects | 353,518 (+2,206, +0.6 %), 186 |
| Section triangles / objects (objects.csv) | 440,238 / 341 | 442,444 / 341 |
| `walls_on_pad.py` | 1: `Walls_003_stone_wall_2`, 2,592-2,608 R | the same (not this change) |
| `pad_on_road.py`, `lone_piers.py` | none; 0 lone piers | the same |

Off is identical to the build before the change (scenery.obj and track.obj byte for byte, also against the old
`landmarks.py`). Only `Walls_003_bld_stone` and `_bld_wall` change.

Evidence (private, `work/braddan_approach_t097/`): `sheet_t097.jpg` (2023 frames 69.9, 71.3, 78.0 s beside the
renders at 2,400, 2,470 and 2,652 off and on, and the 0.40.1 lap at 2,470), `on_2640.png`, `base_2640.png`.

Open: the low wall after the railing (2,663-2,702 L) is still the 1 m default parapet; the film has it lower. The
wall on the tarmac at 2,592-2,608 R in the 2.0-3.0 km section (1,010 vertices, up to 2.3 m) is not from this change
and was not seen by T-093's section; to check on the next lap with `walls_on_pad.py`. Chris's drive.
