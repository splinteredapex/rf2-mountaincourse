# 2022 road-car film, stretch 4 (45,000 to 59,870 m): findings

Film `video_car2022` (slow road-car lap, April 2022), film time 2,524.9 to 3,242.6 s. Surveyed 15 Dec 2026 by
sub-agent 4 from the 10 m true-station frames (`work/video_car2022/survey/frames`, contact sheets of 20 or 30
frames) plus full frames and 1 s grabs where a call mattered. Everything below is **SEEN** in this film unless
marked ESTIMATED; "2023" means the 2023 onboard (`video_2023`) rows in `data/`.

Rows (not committed; the main session ingests them):

- Paint: `work/paint_out/video_car2022__45000_59870.csv`, **129 rows** (centre 44, edge 45, yellow 4, arrow 18,
  give_way 6, race 6, other 3, crossing 1, hatch 1, surface 1). Centre, both edges and both yellow kinds cover every
  metre 45,000-59,870 (checked: no gaps).
- Roadside: `work/survey_out/video_car2022__45000_59870.csv`, **281 rows** (edge 96, furniture 110, opening 32,
  building 27, trees 10, side_road 6). Edge rows cover every metre on both sides. 20 rows are marked
  "2022 pre-TT dressing" (padding, water blocks, bales, sheeting, a scaffold camera tower); no race-day rows.
- t is interpolated from the car2022 anchors in `data/film_anchors.csv` as they stand (frames are named by that
  alignment), so the rows move with any anchor fix in `merge`.

## Conditions and limits

- **Fog**: mist from ~2,530 s, thick hill fog ~2,600-2,975 s (46.2-54.8 km), visibility 30-60 m, lifting from
  ~54,750 m (clear by 55,000). In fog only the near roadside (banks, fences, verges within ~5 m) is read; edge rows
  there say "fog: far roadside beyond ~40 m not visible" (8.3 km left, 8.5 km right). Nothing is written `none`
  where fog hides it; dash/gap ratios (lane vs warning dashes) could not be resolved in thick fog, so those rows are
  `low` and defer to 2023.
- **The car leaves the course at the Nook (~59,530 m, ~3,228 s)**, not at Governor's Bridge. See finding 1. All
  rows 59,520-59,870 are `unclear` with that note.
- April 2022: bare trees, gorse in flower, no race-week paint (the yellow X marks at the Creg, 2023 55,033-55,280,
  are absent, as expected for race-week marks).

## Ranked findings

### CONTRADICTS (which film is right, frame times)

1. **The car is off the course from the Nook to the end of the film (59,530-59,870 m).** At the Nook the course
   turns off right through a black-and-white kerbed mouth (car2022 frame 59,540, ~3,228.5 s, metal gate beside it);
   the car carries on along the wide main road: pavement and post-and-rail fence left, grass verges, centre lane
   dashes with deflection arrows, no edge lines, plain kerbs, to the Glencrutchery roundabout (roundabout sign left
   ~59,820, ~3,240.5 s). The 2023 onboard at the same stations shows the narrow tree-lined course lane with edge
   lines and no centre line (2023 1,234.4 s, frame s_59760 = 59,689 m), and at 1,237.5 s (s_59840 = 59,809 m) the
   painted kerb and blue air fence into Governor's with the roundabout and main road visible to the LEFT behind the
   hedge. **2023 is right for the course; car2022 frames after ~3,228.5 s must not be merged as course rows.** The
   existing anchor 3,241.6 s = 59,847 ("Governor's Bridge: the road into the dip opening on the left") is on the
   wrong road (see anchors). 2023 rows `centre none 59516-59842`, the edge lines and the painted kerbs there stand.
2. **Creg-ny-Baa centre line (55,400-55,460 m): dashes continue through the bend.** Full frames 55,400 and 55,430
   (~3,004-3,005.5 s) show the lane dashes curving round the corner in front of the pub; 2023 has
   `centre none 55421-55470` (2023 ~1,140 s). High confidence here. April 2022 is a clear, slow, front-facing
   view; the 2023 bike leans hard across the line at speed, so the line is easily lost under the bike. Recommend:
   lane_dashes through the bend (a paint change, reason: seen in full frames).
3. **Windy Corner hatch timing: anchor 2,863.5 s = 52,228 is the hatch END, ~100 m early.** 1 s grabs
   2,850-2,864 s: hatch first abeam at ~2,857.0 s, its end beside the car at ~2,864 s; windsock right abeam at
   ~2,851 s. 2023 hatch rows 52,205-52,339 and windsock ~52,135 (2023 s_52100). In car2022 frames the hatch reads
   52,090-52,235. Fix the anchor (below); then the hatch and 2023 agree, and rows 51,631-53,621 shift +50 to
   +110 m in `merge`.
4. **Keppel Gate to Kate's (54,564-54,622 m): both lines solid.** 2023 has a low-confidence
   `broken_L_solid_R` there; car2022 shows double_solid continuous 54,295-54,785 (~2,948-2,974 s). Med. Recommend
   double_solid through, if no other film shows the break.
5. **52,600-52,885 m: the rider-side line is solid throughout** (far line solid 52,610-52,700, then broken).
   2023 alternates double_solid / broken_L_solid_R there (low/med). Low here (fog); flag for the next look, no change
   yet.
6. **Bungalow stop line ~30 m later than 2023** (car2022 frame 49,638, ~2,742.9 s; 2023 49,606). Not proposed as
   a fix: the car slows for the crossing, so steady-speed interpolation between 48,858 and 49,747 is weakest here,
   and the 2022 sign "NEW LEVEL CROSSING CONTROL AHEAD" says the crossing layout was being changed in 2022. 2023
   (later) stands.
7. **Signpost to Bedstead hatches sit ~40 m later in car2022** (ghost island 59,045-59,125 vs 2023 59,008-59,069).
   Both films anchor the footbridge at 59,153, so this is a real reading difference; low impact, keep 2023.
8. **Painted kerb at Cronk-ny-Mona right (58,407-58,676, 2023 high)**: car2022 shows a dashed/broken white edge
   on the right 58,400-58,550 (driveways), then a faded solid edge; no clear black-and-white blocks in April 2022.
   Probably repainted for the races; keep 2023 (race-week look), noted only.

### NEW (not in data/)

1. **Creg-ny-Baa, opposing-lane line** ~55,360 (frame 55,340, ~3,001.0 s): single white line across the oncoming
   lane only, at the junction. Med.
2. **Creg-ny-Baa branding, as seen** (allowed by the branding rule): cream-rendered pub, slate roofs, gable boards
   "CREG-NY-BAA / THE RESTAURANT" and "CREG-NY-BAA / THE DINING ROOM" with a brewery roundel, single-storey
   verandah front, a row of red/white "The Creg" planter boards along the frontage; grandstand left behind the bank:
   brown brick block with a green-railed roof balcony and terrace seating; two tall single-arm lamps right at
   ~55,320/55,340; white marshal sentry box right ~55,295.
3. **Large low brown-brick modern building right, 59,360-59,430 m** behind black railings (frames 59,370-59,420,
   ~3,218-3,221 s). 2023 has it at low confidence (59,403-59,449, "large brown-clad building"); the 0.34.0 build
   has four two-storey houses there (`buildings.csv` 59,354-59,389, map footprints styled as houses). High.
4. **40 mph signs both sides ~57,495** (roundel on yellow boards) at the start of the Hillberry limit; **30 mph
   both sides ~58,718** approaching Signpost; green direction sign left ~58,680 (Onchan left / Douglas). Check
   against the speed-limit sign data.
5. **Bungalow sign stack left ~49,525**: tram crossing triangle, "STOP when lights show", red "NEW LEVEL
   CROSSING CONTROL AHEAD" plate; signal heads both sides at ~49,650 with St Andrew's crosses; signal post left
   ~49,488.
6. **Cronk-ny-Mona lane arrows** (full frames 58,280/58,320): fork arrow ahead+right ~58,285, ahead arrow left lane
   and a turn arrow right lane ~58,320, chevron islands 58,190-58,270 and 58,400-58,435; bus shelter right ~58,350
   (dark hipped roof, yellow bin), lamp and give-way sign beside it; big black VMS board on two legs right
   ~58,155.
7. **Small stone sentry-box structures on the bank top, left**, ~52,665, ~53,055, ~53,430 (Windy to Keppel), and a
   small dark timber shelter left ~50,585 (Brandywell). The build has dark box shelters near 52,718 and 53,050
   (`dressing_items.csv`), so the 53,055 one is in; 52,665 and 53,430 may be the same objects at alignment offsets.
8. **Deflection arrows**: more than 2023 lists: ~52,350, ~52,400, ~53,025, ~53,195, ~53,240, ~54,035, ~54,950
   (med/low), besides the confirmed ones.
9. **Mountain Box / Windy windsocks** (orange, on poles, right ~45,998 and ~52,010); stone/spoil heaps on hard
   standing right 46,180-46,230; doubled left edge line 46,270-46,390; tiered stone/gabion retaining wall left
   45,500-45,545.
10. **Signs bagged over in April 2022** (white bags): ~54,990 both, ~55,578 both, ~55,640 L, ~55,820 both,
   ~56,285 L, ~56,550 L, ~57,530 L: new signs not yet in force, so their faces are unknown; probably speed or
   warning signs now. Worth one look in a recent film.
11. **Pre-TT dressing (2022)**, recorded but not for the model: white padded barriers 45,575-45,600 and
   45,905-45,930, blue sheeted blocks 45,795, a scaffold camera tower on the left bank ~46,560, bale/tyre stacks,
   red/white water blocks 54,300-54,360 R and 57,840-57,900 L, blue sheeting at Bedstead 59,100-59,180.

### CONFIRMS low/medium-confidence rows

- Old offset dash traces 45,500-45,530 (2023 45,473-45,511, low).
- Warning dashes into the left-hander at 48,775 (2023 48,773) and 56,160-56,250 (2023 56,117-56,218, med).
- Double-white sequences 53,265-53,450 solid_L_broken_R, 53,450-53,625 double_solid, 53,625-53,830
  broken_L_solid_R, 54,110-54,185 solid_L_broken_R, 54,295-54,785 double_solid.
- Deflection arrows 52,965, 53,895 (2023 53,870 low), 54,900.
- Painted kerbs 47,070-47,195 L, 49,520-49,640 L (runs ~30 m beyond 2023's end), 50,725-50,905 L, Creg right
  55,390-55,500 (2023 55,410-55,470), Hillberry 57,735-57,870 R and 57,870-57,990 R (2023 57,873-58,011 med).
- Creg broken edges L 55,345-55,400 and R 55,300-55,370; Brandywell Road give-way bars right ~50,800; Ballacottier
  Road double give-way lines ~57,810; Signpost course give-way line ~58,890 and mini-roundabout disc; ghost
  island after Signpost.
- Low mortared stone walls both sides at Hillberry 57,630-57,760; Kate's Cottage (white render, two storeys) right
  ~54,592; Keppel stone shelter left 53,605; Duke's shelter left 51,610; Bedstead green lattice footbridge with the
  side road right; large brown building right at the Nook approach (above).

### 0.34.0 build (read-only, data files only; no renders made)

- Landmark/dressing positions agree with the film for George's Folly (47,070 L), Black Hut (47,468 R), Duke's
  (51,624 L), Windy hut (52,219 L), Kate's (54,614 R), Creg pub (55,443 L).
- `dressing_items.csv` note labels are wrong in two places (positions fine): 54,307.6 R "Windy Corner: stone
  shelter" is the Keppel Gate hut; 52,304.7 L "Brandywell: blue air fence" is at Windy. Fix the notes in the source
  data (dressing rows) for clarity.
- Bedstead footbridge landmark at 59,121 (map); both films and both anchors put it at 59,145-59,153: ~30 m early.
- Cronk-ny-Mona cream house with conservatory at 58,322 L; car2022 sees it ~58,250-58,280 (low: between anchors
  57,820 and 58,332).
- 59,354-59,389 R: four houses where the films show one large brown-brick building (NEW 3).

## Proposed anchors (do not edit here; for the main session)

| Film time (s) | Station (m) | Action | Evidence |
|---|---|---|---|
| 2,857.0 | 52,205 | **replace** 2,863.5 = 52,228 | Windy Corner: start of the solid-bordered hatch abeam (1 s grabs 2,850-2,864 s); 2023 hatch rows start 52,205; windsock abeam 2,851 s fits 2023 windsock ~52,135. Speeds either side become 21.7 / 22.8 m/s (now 18.1 / 25.0). Med-high. |
| 3,228.5 | ~59,535 | **add as the end of the on-course span** | The Nook: the course mouth (b/w kerb, gate) abeam right as the car carries straight on. ESTIMATED to ~1 s. |
| 3,241.6 | 59,847 | **retire (or mark off-course)** | The car is on the main road, not the course; the "dip opening on the left" is the roundabout approach. Rows with t > 3,228.5 s should be dropped from merge, or the film's coverage ended there. |
| 3,242.6 | 59,870 | **retire** | Estimated extrapolation of the above. |

## Proposed generator/data changes (ranked by realism)

1. **Stop car2022 at the Nook** in the alignment/merge (ends at ~3,228.5 s) so its 340 m of main-road frames never
   overwrite the Nook-Governor's lane. Highest: otherwise a merge would add centre dashes and drop edge lines on the
   course lane.
2. **Creg-ny-Baa centre dashes through the bend** (`data/paint_survey_additions.csv` row overriding 2023
   `none 55421-55470`; reason: car2022 full frames 55,400/55,430). The most-watched corner on the course.
3. **Windy anchor fix** (2,857.0 = 52,205) before ingest, so this stretch's 51.6-53.6 km rows land right.
4. **Brown-brick building right 59,360-59,430** in place of the four styled houses (building data override; size:
   ~60-70 m long, one tall storey, flat roof, dark window bands, black railings in front; ESTIMATED size).
5. **Creg branding**: pub gable boards, planter boards, grandstand balcony, as described above (from these frames).
6. **Keppel Gate to Kate's double_solid through 54,564-54,622** (low-cost paint fix; med).
7. **Bedstead footbridge landmark +30 m** (59,121 to ~59,150), matching both films.
8. Optional furniture: Cronk-ny-Mona bus shelter and VMS board, Signpost 30 mph and direction signs, 40 mph at
   57,495, the Bungalow crossing sign stack, windsocks at Mountain Box and Windy.
9. Dressing note fixes in the data (Keppel Gate hut, Windy air fence labels).
