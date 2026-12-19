# Walls, hedges and buildings on side-road tarmac: triage of the 0.40.4 check (T-096)

19 Dec 2026, research session (read-only). Data: `data/walls_on_pad_triage.csv`, one line per place of each check row.
Private work (sheets, plans, scripts): `work/tarmac_triage_t096/`.

**What was checked.** `tools/walls_on_pad.py` on lap 0.40.4 printed 107 rows (`out/logs/build_v0.40.4/chk_walls_on_pad.log`).
Each row is every vertex of one material in one chunk (e.g. `Buildings_153_bld_render`) that stands at least 0.15 m
inside tarmac and 0.3 m above it. Several rows cover more than one place, so the flagged vertices were split into
places (3 m clusters): **107 rows = 157 place-lines = 76 distinct places** on the lap.

**Measured** (every place, from the 0.40.4 OBJs with the tool's own reader): station and side; the junction (map mouths
from `junctions.csv`, layout pads from `data/junction_layouts.yaml`); depth inside the tarmac outline; length on the
tarmac; share of the tarmac chord along the object's line; depth as a share of the side road's class width; height;
distance from the course edge. None of the 107 rows stands on the course's own surface (RaceSurface): all are on
side-road tarmac (road_mouth / road_side).
**Seen**: a top-down plan of every place (`plans/`, 92 plans) and, for the 20 worst places near the course, a render of
0.40.4 beside the 2022 car film and the 2023 onboard at the same station (`sheets/`). Film frames are for observation
only. **Not seen**: the 46 harmless places were judged from measurement and plan, not film.

## Counts

| Verdict | Check rows (worst place in the row) | Distinct places | Still there in 0.40.5 |
| --- | --- | --- | --- |
| blocks | 41 | 25 | 20 (Bray Hill's four mouths and 38,417 R gone; Governor's ring shortened, not cleared) |
| rightly there (the pad is wrong, the object is right) | 7 | 5 | 5 |
| clips | 59 | 46 | 46 |
| check artefact | 0 | 0 | |

No row is a phantom: every one is a real wall, hedge or building over real side-road tarmac. The check's artefacts are
in how it prints (below), not in what it finds. **0.40.5** (staging-0.40, commit a3431c1, 102 rows): five rows gone (T-099's
Bray Hill mouths and the brick wall at 38,417 R), the Governor's ring wall cut from 10 m to 4 m; **no new rows**, and nothing
new near 59,800-60,050 beyond the 0.27 m end of the shortened ring wall (one extra line in the CSV).

## Real faults, worst and nearest first (still in 0.40.5)

Confidence high/med = film and render agree with the plan; low = plan only. Edge = distance from the course's edge.

| # | Station | Place | Edge | On the tarmac | Kind of fix | Lane |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 21,949 R | Kirk Michael, Douglas Road bridge: parapet runs into a track's mouth | 0.2 m | 3 m, 1.2 m deep | survey row end | edge |
| 2 | 27,510 L | Ballaugh Bridge: left parapet across Station Road | 0.4 m | 7.6 m, 3.6 m deep | landmark parapet | objects |
| 3 | 27,513 R | Ballaugh Bridge: right parapet's sweep across Glen Road | 0.7 m | 6 m, 2.5 m deep | landmark parapet | objects |
| 4 | 13,437-13,458 L | lane beside the course: hedge and sod bank on the lane for 22 m | 0.9 m | 22 m, 1.5 m deep | banks stop at tarmac | edge |
| 5 | 38,236 L | Ramsey, Parliament Square exit: building closes the one-way alley | 1.8 m | 4.7 m, 1.5 m deep | building footprint | objects |
| 6 | 38,849 R | Ramsey side street (shallow mouth): garden walls straight across | 1.8 m | 6 m, 1.7 m deep | walls stop at mouths | edge |
| 7 | 12,239 R | Ballacraine, the cottage's drive: hedge and bank across | 2.1 m | 7.6 m, 1.6 m deep | survey row / hedge cut | edge |
| 8 | 4,227 R | Union Mills: house wall across one leg of a U-shaped drive (low) | 2.3 m | 2 m, 1.4 m deep | walls stop at mouths | edge |
| 9 | 59,852 L | Governor's ring: stone wall across the arm (0.40.5: 4.3 m, 2.35 m deep) | 3.3 m | 4.3 m | layout walls | road |
| 10 | 32,534 R | before Ginger Hall: white wall across one of two mapped arms (low) | 4.0 m | 6.8 m in 0.40.5 | wall stop or trim arm | edge |

Then: 32,722 R small 2.1 m building piece in a track mouth (1.5 m, low); 0 R the start-straight tower landmark across
the service road behind the right wall (6 m); 58,324 L Cronk-ny-Mona, the map house standing on its own drive (6.3 m);
1,193 R a service lane carried 1.2 m under a house front for 9 m (6.9 m, low); 407 R and 24,016 L single "brand" quads
standing in service mouths (7-9 m, low); 37,663 R Ramsey Grammar School, a building across a service arm (12 m, low);
400 R a building-material wall on the St Andrew's hall loop (13 m, low); 52,470 L Windy Corner, the mapped wall drawn
as wire fence crosses a moor track with no gate (14 m, low).

## Groups, one per element session

**A. Edge rows that run across a mouth** (edge lane; `scenery.py`, `course.yaml` scenery). 9 places: 21,949 R; 13,437 L;
12,239 R; 38,849 R; 4,227 R; 32,534 R; 407 R; 24,016 L; 52,470 L. Mechanisms: `survey_edge_fixes` for a single row's end
(21,949 R: the `bridge_parapet` row 21,905-21,950 R ends about 3 m late; 12,239 R); the rule that stopped Bray Hill's
walls (`garden_walls_stop_at_mouths`, front_garden_walls only) extended to survey wall rows (38,849 R, 4,227 R, 32,534 R);
T-098's hedge mouth cut extended to banks, grass-verge tops and hedges on banks (13,437 L, 12,239 R, and the 15,983 R clip);
a gap or gate where a `mapped_barriers_as` line crosses side-road tarmac (52,470 L).

**B. Mouths the films do not show** (edge lane; `scenery.junction_fixes`, drop or mouth_from_m/mouth_to_m). 4 places,
all "rightly there" for the object: 14,309 L map track through a bank (SEEN car2022 868.7 s, 2023 298.3 s: bank unbroken);
Sulby, two drives at 30,885 and 30,896 L under the roadside terrace (SEEN car2022 1766.3 s, 2023 625.3 s: terrace unbroken);
1,193 R service lane under a house front; 58,324 L the drive drawn through the Cronk-ny-Mona house (or move the house:
group C). Today the render shows a tarmac gap in the bank at 14,309 L that the films do not have.

**C. Buildings and parapets against mouths** (objects lane; `config/landmarks.yaml`, landmark and footprint modules).
8 places: Ballaugh's two parapets (27,510 L, 27,513 R; SEEN 2023 563.7 s and car2022 1586.6 s: the railings end where
the side roads open; which of parapet or Glen Road line is off on the right is not settled); Parliament Square exit
alley 38,236 L (SEEN car2022 2176.6 s and 2023 778.5 s: an open alley with no-entry signs, closed in the model); the
start tower at 0 R (its own notes put it 130-150 m after the line); Cronk-ny-Mona house 58,324 L; 37,663 R; 400 R; 32,722 R.

**D. Layout pads** (road lane, the junction's task). 3 places: Governor's ring wall 59,852 L (T-071); the Governor's rule
mouth "Glencrutchery Road" 59,994 L drawn through a hedge the film shows unbroken (SEEN 2023 1250.5 s; drop it or fold
it into the layout); Ballacraine's "Link in front of the former hotel" pad runs 1.8 m under the hotel's front for 10 m
(clip: hidden by the wall, SEEN car2022 757.1 s; trim the outline when the layout is next touched).

**Already fixed in 0.40.5**: Bray Hill 565 R, 672 R, 737 L, 803 R (T-099, `garden_walls_stop_at_mouths`); 38,417 R; the
10 m of Governor's ring wall across the east arm.

## Harmless (clips), 46 places

Most are a map building's corner inside a rule mouth's bellmouth (the splay is a class rule, estimated: 7 m for a
service drive, up to 21 m for a trunk road), or a wall or hedge along a lane whose class width (3.5-5 m) is wider than
the real lane. Typical depth 0.2-1.0 m. Deeper corners worth a look only if the bellmouth is ever narrowed: Ballacottier
Road 57,808 L (2.5 m), Balleira Road 23,518 L (2.2 m), Eyreton Road 7,497 R (1.5 m), the Parliament Square alleys
38,070 L/R (about 1 m into 3.5 m alleys). None needs a fix for the rider.

## The check's artefacts, and how the tool could stop printing them

1. **Station wrap.** Row 1 prints "stations 0-60789": its vertices straddle the start line (station 0 and the lap's end).
   The place is one building at 0 R. Fix: report the circular range (or the median station) for a cluster.
2. **One row per material.** One building prints up to five rows (bld_wall, bld_render, bld_window, bld_door,
   bld_pebbledash); a bank prints with its grass_verge. 107 rows are 76 places. Fix: group by object family
   (`Buildings_005`, `Walls_055`) and by place.
3. **One row over several places, with one side.** `Hedges_003_hedge` "563-737 R" is three junctions, one of them on the
   left (Hildesley Road 737 L); `Buildings_153_*` covers 38,070-38,254 on both sides; `Buildings_095_bld_window` prints R
   for a place that is L. The side is the mean over all vertices. Fix: cluster the flagged vertices (3 m, as here) and
   print one line per place with its own side, depth inside the outline and length.
4. **No depth or share.** "vertices on the tarmac" does not separate a 0.2 m corner from a wall across a road. Printing the
   depth inside the outline and the share of the width would let the T-096 build gate pass known clips (a baseline of
   the 46 clips and 5 rightly-there places from the CSV) and fail any new place over 0.3 m in.

## What could not be judged

- 27,513 R: whether the right parapet's sweep or the mapped Glen Road line is misplaced (both drawn; 2-3 m).
- 32,534 R: whether the right-hand mapped arm is a real road or the cottages' forecourt (car2022 1861.0 s shows one mouth).
- 4,227 R: no film frame was cut at 4,202 m; the wall is behind race sheeting in the render.
- 407 R, 24,016 L: what the single "bld_brand" quads are (a sign on a wall end?). 32,722 R: which object the 2.1 m piece is.
- 52,470 L: whether a gate is there. 1,193 R, 37,663 R, 400 R, 58,324 L: plan only, no film looked at.
- The 46 clips: measurement and plan only. Depths are to the merged tarmac outline (course surface plus side roads), so a
  vertex near a mouth measures to the nearest edge of either.

## What T-106 did, groups A and B (19 Dec 2026, branch `mouths-clear`)

Switch `scenery.mouths_clear_t106` (on; `false` restores 0.40.5 exactly, proved byte-identical on ten section builds).
Fixes are `scenery.junction_fixes` entries with that switch; new keys in `pipeline/scenery.py`: `clear_edges` (cut
surveyed walls, hedges, banks and fences where they cross that side road's tarmac; true or a list of materials),
`road_m` (draw only that many metres of a mapped way beyond the edge), `shift_m` / `turn_deg` (move a mis-mapped
mouth, fading over `blend_m`, default 20 m). Film times are SEEN; the class widths that set the cut are ESTIMATED.

| Place | Film (SEEN) | Done | Section rows before -> after |
| --- | --- | --- | --- |
| 13,437-13,458 L, lane | car2022 822.3-823.2 s, 2023 276.0-276.4 s: lane open | `clear_edges` at 13,432 L: bank cut 23.9 m | Laurel Bank section 5 -> 0 (with 14,309) |
| 14,309 L, track | car2022 868.5-870.3 s, 2023 298.2-299.0 s: unbroken edge, no opening | `drop` | as above |
| 12,239 R, Ballacraine | car2022 754.4-756.6 s: red gate and forecourt open | `clear_edges` at 12,247 R: hedge cut 4.1 m (hotel buildings stay, group D) | 4 -> 3 |
| 38,849 R, Ramsey | 2023 794.75-794.95 s: street leaves steeply behind the phone box | T-090 entry gets `shift_m -5, turn_deg 35` (fades over 20 m) | 6 -> 2 (two unrelated buildings) |
| 30,885 and 30,896 L, Sulby | car2022 1766.0-1767.8 s, 2023 625.3-625.7 s: terrace unbroken | `drop` both | Sulby section 9 -> 4 (with Ginger) |
| 32,534 R, Ginger Hall | car2022 1860.5-1862.3 s: lane and van forecourt open | `clear_edges` at 32,526 R: white wall cut 2.2 m | as above |
| 52,470 L, Windy Corner | 2023 1084.4-1085.1 s: two timber posts, open between | `clear_edges: [fence_wire]` at 52,421 L: 3.5 m | 3 -> 2 (moor bank row is a section-build artefact, there before) |
| 1,193 R, Bray Hill | 2023 35.5-35.6 s, car 105.5-106.0 s: a gateway, lane behind not seen | `road_m: 6` | 5 -> 3 (963 L and 407 R remain) |
| 58,324 L, Cronk-ny-Mona | car2022 3152.3-3152.7 s: a drive apron | `road_m: 5`; house untouched | 3 -> 0 |
| 21,949 R, Kirk Michael | parapet is the landmark bridge's (`landmarks.py`), not an edge | left: objects lane, shorten `config/landmarks.yaml` bridge 21,943 `runs` R to about 21,946 | 2 -> 2 |
| 4,227 R, Union Mills | car2022 289.7-290.8 s, 2023 112.3-112.7 s: edge hidden by blue sheeting and hoardings | left: not settled | 3 -> 3 |
| 407 R, 24,016 L | `bld_brand` quads are shop fascia panels on buildings | left: objects lane | 5 -> 5 at 24,016 |

feet_on_pad and pad_on_road were identical before and after in every section. To check on the lap: no walls_on_pad
row at the ten fixed places, no new row anywhere, and the film check losing agreeing rows only inside these openings.

## What T-094 did, group C and the objects lane's rows (19 Dec 2026, branch `objects-off-roads`)

Switch `scenery.objects_off_roads_t094` (on; `false` restores lap 0.40.8: proved byte-identical, `build_info.yaml`'s
`git_dirty` apart, on nine section builds). Every place was looked at in the films first (frames and sheets private,
`work/objects_off_roads_t094/`); film times are SEEN, ends and turns ESTIMATED (+-3 to 4 m, the films' alignment).
Verdicts: **(a)** the object is right, the side road's mapped line or width is wrong (another lane); **(b)** the
object ends, moves or shrinks (done here); **(c)** the check misreads.

| Place | Film (SEEN) | Verdict and fix |
| --- | --- | --- |
| 27,510 L Ballaugh, Station Road | 2023 563.5-565.0 s, car 1586.4-1588.5 s, Harrison 460.4-461.2 s: the left railing ends before Station Road, the rubble wall turns up it | (b) left run 27,476-27,517 -> 27,476-27,505, no turn (`config/landmarks.yaml`) |
| 27,513 R Ballaugh, Glen Road | as above: the right wall curves round into Glen Road and runs along it; its STOP line beyond | (b) right run ends 27,505 and turns 100 deg over 6 m, 1.9 m off Glen Road's tarmac. The mapped mouth may be 2-3 m early (a, edge lane) if Chris finds the corner early |
| 21,949 R Kirk Michael bridge | car 1271.5-1272.7 s, 2023 458.2-458.7 s: white parapet unbroken to about 21,939, then grass, blue sheeting over the track's mouth | (b) right run 21,935-21,951 -> 21,939-21,945. Also (a): the map's service way at 21,934 R sits under a wall the films show unbroken (edge lane) |
| 38,236 L Parliament Square exit | car 2177.0-2179.1 s, 2023 778.7-779.7 s: no-entry signs at the corner house, the one-way street open beyond | (b) T-100's `square` row for ea51f461 ran 38,226-38,238 across the street: now 38,226-38,230 (`data/building_fronts.csv`, a switched copy of the row) |
| 0 R start tower | Harrison 13.5-18.2 s: the big screen, then the dark Arai-fronted structure on the right; 2023 9.5-11.6 s: nothing in the service road's mouth | (b) the cabin from map 60,782 (on the service road) to 10, size and look as before |
| 58,324 L Cronk-ny-Mona | (T-106: car 3152.3-3152.7 s, a drive apron) | done by T-106 (`road_m: 5`): section t94cnm 0 rows before and after; nothing left |
| 37,663 R Ramsey, Lezayre Road | car 2133.3-2134.8 s: the white bungalow's drive, then an unbroken hedge (2022); 2023 761.4-762.1 s: low white garden walls and drives (2023); no second arm in either | (a) the building stands where the map has it, 12 m back; the map's service arm running SE through its corner is not in the films: edge lane (`junction_fixes` drop or `road_m`) |
| 400 R / 407 R St Ninian's | car 39.5-40.9 s: the EVF filling station beyond the crossroads, its price pole and kiosk on the forecourt | (c) the forecourt is mapped as a service loop; the kiosk's walls and the brand panel stand on it as in the film |
| 24,016 L | 2023 499.0-499.5 s (T-106 sheet): the filling station on the left, canopy, shop and forecourt | (c) the same: shop walls and fascia on the forecourt loop |
| 32,722 R before Kerrowmoar | car 1871.7-1874.1 s, 2023 662.5-663.5 s: the lane's kerbed mouth, a black-and-white sign at its far corner; no red box | (b), not this lane: the 2.2 m round object is a red phone box from the old roadside log (`data/roadside_reference.csv` 32,700-32,750 R "red box on the right", low), drawn by `scenery._log_items` in the mouth. Edge lane: drop the row, or keep log items' footprints off side roads |
| Group D (Ballacraine 12,275 L; Ramsey 38,702 R; Sulby 31,672-31,783 R, 32,418 R; Bray Hill 963 L) | plans only | (a)/clips as the triage: map buildings' corners in class-rule bellmouths, drawn by `scenery.py`; Ballacraine is the layout pad under the hotel front (road lane). No landmark entry draws them |
| 19,995 L lone pier | (review-v0.40.4) | the wall maker's (edge lane); no landmarks or config change in the objects lane removes it. Left listed |

**Proof.** RaceSurface identical vertex for vertex (positions and colours) on every section. `pad_on_road` and
`feet_on_pad` unchanged everywhere. On the lap's own geometry (0.40.7 centre line and side-road tarmac, the landmark
code's offsets; `work/objects_off_roads_t094/lapcheck.py`, `rectcheck.py`): side-road tarmac under the objects before ->
after: Ballaugh left 3.8 -> 0 m2, right 3.1 -> 0; Kirk Michael 1.7 -> 0 (1.8 m clear of the track); Parliament Square
12.6 -> 0 (2.0 m clear); start tower 2.3 -> 0 (1.3-4.3 m clear). Sections (walls_on_pad places, 3 m clusters):

| Section (map km) | walls_on_pad rows before -> after | Places (3 m clusters) before -> after | Worst-view triangles | Objects |
| --- | --- | --- | --- | --- |
| t94bal 27.20-27.85 | 3 -> 1 | 3 -> 1 (left: the survey's rubble wall at 27,510 L, edge lane) | -3,368 | 0 |
| t94km 21.70-22.25 | 2 -> 2 | 2 -> 1 (left: 21,939, a section-station artefact, clear on the lap) | -128 | 0 |
| t94ram 37.40-38.95 | 12 -> 12 | 15 -> 13 (the 38,237-38,238 L cluster gone) | -207 | 0 |
| t94bray 0.0-1.2 | 6 -> 6 | 4 -> 4 (the tower now at 10 R, no row) | +72 | 0 |
| t94end 60.30-60.79 | 2 -> 2 | 1 -> 1 | -72 | 0 |
| t94sul 31.45-32.85 | unchanged | 6 -> 6 | 0 | 0 |
| t94kmb 23.80-24.25 | unchanged | 3 -> 3 | 0 | 0 |
| t94cnm 58.05-58.60 | unchanged | 0 -> 0 | 0 | 0 |
| t94bc 12.00-12.45 | unchanged | 2 -> 2 | 0 | 0 |

**Sections run in map stations** (here 3.2-5.1 m on from the lap's; 8.8 m at the lap's end), and the bridge runs and
building rows are lap stations, so a section shows each change a few metres early: Kirk Michael's section keeps the
run's first metre on the service way's corner (as before the change); the lap does not. The lap build must show: no
row at 27,507-27,517 L/R, 21,947-21,950 R, 38,229-38,238 L or "0-60789 R"; no new row anywhere.

**For the check (platform lane, proposal only):** (1) report a junction mapped as a filling-station forecourt (the
service loops at 400 R and 24,016 L) apart, or skip `Walls`/`Buildings` standing on a forecourt loop whose mouth is a
petrol site of `scenery` (they are the kiosk and its fascia); (2) print the map station beside the lap station in a
section build, so a lap-station fix is not read 3-9 m early.

## What T-010 slice 2 did (19 Dec 2026, branch `mouths-2`)

Switch `scenery.mouths_t010_2` (on; `false` restores lap 0.40.10 exactly, proved byte-identical on eight section builds,
`git_dirty` apart). Film times are SEEN (film time from lap station by `tools/film_survey.Alignment`; the 360 lap by
`data/film_alignment_lap360_2025.csv`); ends, heights and turns ESTIMATED (+-3 to 5 m). New `junction_fixes` key:
`piers: false` (no rule gate pier at that mouth, `scenery._junction_ends`). Frames and sheets private: `work/mouths_2`.

| Place | Films (SEEN) | Done (config) | Proved |
| --- | --- | --- | --- |
| 13,432 L Laurel Bank lane | 360 lap 1068.3-1069.5 s, car 822.5-824.2 s, 2023 276.1-276.8 s: the lane opens at about 13,420-13,432, then a grass strip rising to a gorse and ivy bank between it and the course | T-106 entry replaced while on by one with `turn_deg: 14, blend_m: 50`; `survey_edge_fixes` sod_bank low 13,432-13,450, hedge_bank mid 13,450-13,475 L | section: film cells 13,440/13,450 L missing -> agree, opening 27 m -> about 7 m |
| 12,247 R Ballacraine | car 754.5-756.7 s, 360 lap 998.9-1001.7 s: a clipped hedge of about 1 m on a low wall to the yard's gate, then the cottage's hedge on its red kerbed bed | `survey_edge_fixes` hedge low 12,190-12,244 R (was the 2023 row's 2 m hedge bank) | section render; the 12,240 R cell (hedge 7.3 m back on the lap) lap-only |
| 27,507 L Ballaugh, Station Road | 2023 563.5-564.8 s, car 1586.4-1588.1 s, 360 lap 1844.0-1846.3 s: the rubble wall turns up Station Road | `clear_edges: [stone_wall]` at 27,510 L | section walls_on_pad 1 -> 0 |
| 21,934 R Kirk Michael | car 1270.4-1272.2 s, 2023 457.8-458.6 s, 360 lap 1513.9-1515.7 s: white wall unbroken from the drive (about 21,905, the survey's opening) to the bridge | `drop, keep_clear` | section walls_on_pad 2 -> 0 |
| 37,655 R Ramsey, Lezayre Road | car 2133.0-2135.0 s, 2023 761.3-762.2 s: one drive, then hedge and low walls | `drop` (37,647 kept) | section walls_on_pad 2 -> 0; film cells +1 |
| 32,722 R phone box | car 1871.1-1873.4 s, 2023 662.2-663.1 s, Harrison 541.8-542.5 s: no box | `log_skip_rows` phone_box 32,690-32,760 R (the data row kept) | section (the box gone; sections also drew it clamped at their end) |
| 19,995 L lone pier | car 1169.8-1170.6 s, 2023 415.3-415.6 s: the stone wall's own end is the lane's corner | `piers: false` at 19,991 L | section: both rule piers gone; "lone" only shows on the lap |
| 58,920 R Signpost fence | 2023 1208.7-1211.6 s, 360 lap 3628.4-3635.1 s: fence 5 m back round the corner, no road on the right | `survey_opening_drops` Harrison 58,921 R; `survey_edge_fixes` fence_timber mid 5 m 58,872-58,935 R | section cell 58,920 R wrong -> agree |
| 58,820-58,880 L Signpost | car 3184.5-3188.3 s, 360 lap 3625.9-3631.3 s: the tall hedge ends about 58,820, a 1 m grass bank, a stone piece at the corner | `survey_edge_fixes` sod_bank low 58,820-58,858, stone_wall low 58,858-58,880 L | section; 58,860/58,870 L now "wrong" against the 2023 June row (pink shrubs), two films against one |

Not done: the lay-by rule (34,410 R in T-007's note; the 2023 lay-by row is now at 34,342 R after the T-108 anchors, and the
2022 car film and 2023 onboard show the hedge unbroken at 34,370-34,425 R); Ballaugh's wall along Station Road is the
one already drawn, not re-shaped. Sections (map km) before -> after: walls_on_pad bc 3 -> 3 (Ballacraine hotel pad,
group D), km 2 -> 0, bal 1 -> 0, ram 2 -> 0, gin 4 -> 4, others 0; pad_on_road 0 everywhere; film check like-for-like
bc 92.55 -> 93.17 %, ram 80.39 -> 81.37 %, sp 85.61 -> 84.85 % (1 fixed, 2 as above), others unchanged.
The lap must show: no walls_on_pad row at 21,934-21,940 R, 27,507-27,510 L, 37,655-37,665 R; no lone pier at 19,995 L;
film cells 13,430-13,450 L, 12,240 R and 58,920 R agreeing; 58,860-58,870 L expected "left agree"; none new.
