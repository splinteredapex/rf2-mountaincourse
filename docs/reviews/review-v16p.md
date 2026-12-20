# Independent review of build v16p

Written 11 Dec 2026, about 20:15, by a review session (Fable 5.2; read-only, this file is its only output apart
from stills in `out/renders`, which are not committed because they show partner boards). Nothing was built,
exported, run in the game, committed or pushed. Follows `review-v16o.md`.

**v16p is installed in ModDev and has not been driven.** The newest trace in `ModDev/UserData/Log` is dated
10 Dec 21:41 (seen). Every in-game claim below is an **estimate**.

Which copy: the OBJs were parsed from `build/lap` at 19:44 and the CSVs read then; at 19:46 the files used were
compared byte for byte with `out/backup/build_lap_v16p` and were equal (a v16q build was about to overwrite
`build/lap`). Everything after that was read from the backup. The parsed totals equal the v16p build log.

Read: `CLAUDE.md`, `build/lap/CHANGES.md` (v16p), `docs/handoff.md` (top), `review-v16o.md`, `docs/flow-check.md`,
`docs/reviews/road-paint-review.md`, `out/logs/build_v16p.log`, `out/logs/export_v16p.log`, all 30 OBJs,
`objects.csv`, `draw_budget.csv`, `edge_coverage.csv`, `crowd_spots.csv`, `placements.csv`, `dressing_items.csv`,
`centreline.csv`, `data/roadside_survey.csv`, `config/course.yaml` (fences), the installed `.tdf`, and the code for
survey edges, gateposts and survey furniture in `pipeline/scenery.py`.

Words: **seen** = read in a file, a log, a film frame or an offline still; **computed** = worked out here from the
build's files with throw-away scripts (not kept); **estimate** = my judgement. Stations are metres from station 0.

Sources credited: 2023 travelling-marshal onboard and 2025 Harrison onboard (frames in `work/`, never committed);
map data OpenStreetMap (ODbL), Overture Maps, ESA WorldCover (OBJ headers); spectators MakeHuman CC0.

**The offline stills are not the game.** `tools/render_offline.py` uses the build's meshes and textures with its own
light. Shapes, positions, texture scale and what stands where are reliable; colour and brightness are not.

## 1. Summary, most important first

1. **Still not driven.** Fourteenth or later build unseen in the game. Load time has never been timed at 3.2 GB and
   12,981 files. This stays the largest gap.
2. **The export is clean** (computed and seen). 12,981 objects, 10,602,687 triangles, 124 materials: all equal to
   the build log, `objects.csv` and the installed GMT count. No fault found in any OBJ. Section 2.
3. **The Mountain Mile set-back fence is back and matches the films where it is drawn** (seen at 44,000 and 46,700).
   It is still missing for about 320 m at 43,180 to 43,500 R, where the 2023 frame shows posts 3 to 4 m out. The
   bare run is a rule's doing, not the film's. Section 3.1.
4. **Sod banks are drawn as upright mossy stone walls** (seen in five stills). On the Mountain, at Glen Helen and
   at Greeba the films show sloping grass and heather banks. This is the biggest single thing a regular would see
   as wrong in v16p, and the film-coverage figure counts it as "film". Section 3.2.
5. **"Film 82 %" overstates closeness.** In six of nine places compared with a frame, the edge kind, height or
   set-back differs from the frame on at least one side (5,950, 7,550, 10,860, 22,900, 59,900, 4,090). Section 3.3.
6. **The crowd is placed by rule and it shows** (seen): lines of people in front of the fence on both sides at
   47.1 km, on the verge at 43.2 km, and standing inside the bank face at 10.9 km. The crossed cards read as a
   person with two different halves from close in. Section 4.
7. **Budget: inside, with 45 objects spare at 2.0 km** (seen). The lap grew 658,903 triangles since v16o; 628,614
   of them are near-tree limbs and cluster cards, which the v16p notes do not mention. v16q's paint adds yellow
   lines on Bray Hill, in the worst view. Section 5.
8. **Collision work is in the files** (computed): four responses, a 4 m rim 145.6 m from the centreline, a skirt,
   water as a surface. About 39 of 2,432 sample points have no rim near them. Seven trunks or posts stand 0.2 to 0.8 m
   inside the road edge by the centreline width. Section 6.
9. **200 survey rows have shifted columns** (seen): 2023 film, 29.4 to 34.9 km. Their confidence is blank or holds
   the set-back. Section 7.

## 2. Reliability

### 2.1 OBJ checks (computed, all 30 files)

| Check | Result |
| --- | --- |
| Objects, triangles | 12,981 and 10,602,687: equal to the build log |
| v and vt counts equal in each object | all |
| Face index out of the object's range | 0 |
| v index differs from vt index on a corner | 0 |
| Empty objects, duplicate names, faces under 3 corners | 0, 0, 0 |
| Names and triangle counts against `objects.csv` | 12,981 names equal; 0 triangle differences |
| Objects with more than one material | 3 (StartLight, PITLIGHTIN, PITLIGHTOUT, as before) |
| Largest object | `Walls_221_stone_wall`, 16,354 triangles; most vertices 35,302 |

### 2.2 Export log (seen: `out/logs/export_v16p.log`, 665,590 lines)

- Line 1 is the pre-flight line. No line matches error, traceback or warning. No `ANIM NOT SET`.
- Four `ANIM flag_anim_p0..p3` lines, 12 frames each at 12 fps: the four wave phases are set.
- The mesh count per file equals the `o` lines of each of the 30 OBJs (computed). Total 12,981 meshes, 124
  materials, 7 PBR material files.
- Installed (seen): 12,981 GMTs dated 18:59 to 19:41 on 11 Dec, 297 DDS, folder 3.2 GB.
- No `.cbash` for the course exists under `ModDev/Locations/SnaefellMountain` (seen). The first load will build
  the collision cache, so the first load time is a cold figure. Predicted cache 78 MB (build log; estimate).

### 2.3 Notes against the build (seen)

- Gateposts: the log says 396, `CHANGES.md` says 388. The code adds 2 to the count inside a loop that already runs
  once per post (`scenery.py`, `_gateposts`), so a drive counts 4 for 2 pillars. Real figures (computed from the
  code and the log): 50 field gates with 100 posts, 74 drives with 148 pillars.
- `CHANGES.md` does not list the near-tree change (commit `0623fe3`), which is 95 % of the build's growth.
- Rim distance: the notes say 150 m and 140 m, the handoff 142 m; the mesh is 145.6 m from the centreline.
- Still open from review-v16o 2.3: `uv_mismatch` and imported triangle totals are not logged per file; no
  findings section since v16b.

## 3. Roadside against the films

Nine places were rendered from the v16p files and set beside the 2023 frame at the same station (`s_NNNNN.jpg`).
Placement of survey rows is about +/- 10 to 20 m, so a mismatch over a short length may be an offset, not a miss.

### 3.1 Mountain Mile fence, right side (v16p change)

| Station | Film (seen) | Build (seen in the still; set-back computed from `fence_wire` vertices) | Verdict |
| --- | --- | --- | --- |
| 43,240 | Posts and wire 3 to 4 m out on a grass verge, marker post | No fence near the road; a far fence 40 m out; people on the verge | **Missing** |
| 44,000 | Posts about 1.1 m high, 3 to 4 m out, slope falling away beyond | Fence 4.0 m out, posts 1.2 m | Match |
| 46,700 | Posts 1.5 to 2 m from the edge line | Fence 2.0 m out | Match |
| 47,100 | Fence 3 to 4 m out, grass verge | Fence 4.0 m out | Match |

Where it is drawn (computed, 50 m bins, right side): 4.0 m out for 43,500 to 44,650, then 6 m to 44,800; nothing
44,850 to 45,750 (both films say open moor: right); 4.0 m for 45,800 to 47,300, with 2.0 m at 46,700 to 46,900.

The gap at 43,180 to 43,500 has two causes (seen in code and data):
- 43,175 to 43,332: the 2023 row gives set-back "2". The rule `fences_removed_within_m: 2.5` drops it. The frame at
  43,240 shows the fence nearer 3 to 4 m. The 2025 row for 43,251 to 43,439 says "fence on grass bank, 3-5".
- 43,332 to 43,500: the build's fence stands 7 to 15 m out, where both films say 3 to 5 m.

This is the one bare run over 100 m (133 m). It is bare by rule against a frame, so it is a known miss.

Fence look (seen): the build's posts are new, evenly spaced and tan, with six level strands. The films show grey,
weathered, uneven posts with sheep netting. Small; a texture and a little random lean would close it.

Left side (not a v16p target, seen): the film at 47,100 L has white-painted kerb blocks and a pale gravel verge
(the survey row says so: "gravel verge with white-painted kerb blocks (new edging)"). The build has plain grass.

### 3.2 Sod banks drawn as stone (seen at 15,330, 43,240, 44,000, 46,700, 10,860 R)

The `bank` material shows polygonal stones 0.4 to 0.8 m across with moss, on an upright face 1.5 to 2 m high at
the road edge. The films show a sloping bank of grass, heather and bracken with a gravel or soil foot, 30 to 60
degrees from the vertical, with the fence set back on top. The handoff already notes "sod banks read as mossy
stone". It matters more than that line suggests: banks are the edge for most of the left side from 42.7 to
47.0 km and for long runs elsewhere, so the Mountain's left side reads as a continuous retaining wall.

Stone walls have the same fault in a milder form (seen at 5,950, 22,900, 59,900): the pattern is crazy paving,
not coursed Manx slate, and its scale changes from wall to wall. At 59,900 L single stones are near a metre wide.

### 3.3 Other places compared

| Station | Film (2023 frame, seen) | Build (still, seen) | Verdict |
| --- | --- | --- | --- |
| 4,090 Union Mills | L: red and white barrier at the edge under dense trees. R: pavement, hedge, a steel gate with a post, timber pole | L: pavement, plain dark wall with a crowd behind, a lamp column, stone pier, boards. R: pavement, boards, hedge | Tree tunnel right; left edge differs; no gate where the film has one |
| 5,950 | L: red and white barrier along the edge for about 100 m, white bungalows 3 to 5 m behind. R: pavement, slate wall about 1 m with a hedge on top | L: pavement and a 2.2 m hedge 2.3 m out (computed); one short barrier piece 3.2 m out. R: two separate stone blocks, lawn, tall hedge | **Differs both sides.** The v16o gap is closed with an estimated hedge the frame does not show |
| 7,550 Crosby | L: black and white kerb, pavement, green with railings and people, houses beyond. R: white pier wall, yellow barriers across a mouth | L: green, terrace beyond, a telegraph pole leaning about 20 degrees. R: pavement, hedge, houses | Layout right; no painted kerb; the pole is wrong |
| 10,860 | L: stone wall about 0.8 m, lawn, white building about 40 m back. R: trees and hedge at the edge. Nobody | L: white building at the roadside behind a wall, bunting. Dense crowd both sides | **Differs**; may be offset by tens of metres |
| 22,900 Kirk Michael | L: hedge, red pavement. R: beacon, pavement, barriers, a battlemented stone building, pine | L: pavement, stone wall, a post-and-wire fence in front of houses. R: 1.5 m stone wall on a grass verge, no pavement | **Differs both sides** |
| 27,480 Ballaugh | L: white railings, black and white kerb, white pub. R: banner, trees, grass | Stone parapets with piers and boards both sides | Bridge present; railings and kerb missing |
| 59,900 Governor's | L: open mouth and pavement with marshals, banner against dense trees. R: grass bank, dry stone wall on top | L: stone wall 2.1 m high, 0.2 to 0.5 m from the edge (computed). R: boards on a low wall, people behind | **Differs.** The v16o gap is closed with a wall the 2023 frame does not show (the 2025 row for a wall here is low confidence) |

Read together: the build has the right kind of country (tree tunnel, village, moor) at every place, and the right
edge in the plain cases (Mountain fence). In villages and at the race-barrier stretches it does not yet match the
frame. The two bare runs closed at 5.9 and 59.9 km were closed with estimated edges that disagree with the frame.

### 3.4 Gateposts and gates (v16p change; seen in code, computed)

- 50 five-bar gates and 74 pairs of drive pillars, only where an edge is drawn both sides of the opening.
- Every gate and pillar pair stands 1.0 m from the road edge, whatever the set-back of the wall or hedge it
  belongs to. Where the edge is 0.15 m or 3 to 5 m out, the pillars stand off its line (estimate; not confirmed
  in a still: the piers seen at 4,090 and 27,480 are in line).
- The survey has 185 drives and 111 field gates. 74 and 50 were built: 40 % and 45 %.
- Stone or white render is chosen by a counter, not from the film. Marked estimated in the code: right.

### 3.5 Bus shelters, post boxes, phone boxes (v16p change)

- Built (log): 9 shelters, 10 post boxes, 3 phone boxes from the survey, plus the old log's 3, 1 and 1.
- The survey has 16 shelter rows, 15 post boxes, 4 phone boxes. Low-confidence rows and repeats within 60 m are
  skipped by design.
- None was caught in a still (my 10,860 view should have shown the shelter at 10,905 R and did not show one
  clearly; the crowd there hides the verge). Not verified by eye: check Union Mills 4,191 L, Crosby 7,522 R and
  Kirk Michael 23,439 L in the game.
- The survey holds far more that is not used at all (seen in code): 760 building rows (only petrol stations are
  read), 600 tree rows, 199 side-road rows, 357 road signs, 162 telegraph poles, 120 street lamps, 95 marshal
  posts, 15 footbridges. Buildings, signs, lamps and poles are still placed from the map and by rule.

## 4. Crowd and immersion (seen in stills; placement by rule, estimated in the data)

- **47,100 (George's Folly spot, 119 people):** both sides lined with people standing between the road and the
  fence, 2 to 4 m from the edge, for about 150 m. The 2023 frame shows an empty moor. Open Mountain verges in
  front of the fence are not where spectators stand.
- **43,240 (Guthrie's, 301 people):** people on the right verge 2 to 5 m from the road, beside a sign's back.
- **10,860:** people on the right stand inside the bank face, one seated half-way up it. People on the left stand
  on the verge 1 m from the road in front of a wall.
- **Crossed cards:** from close in and head on, a person shows as two halves of different clothes (front card and
  side card). Seen at 10,860, 43,240 and 47,100. This was rank 7 in review-v16o and is unchanged.
- **Glen Helen (15,330):** the crowd is hidden behind the bank (known; fix in v16q).
- **Lamp column on a pavement at 4,090** where the film has a timber pole on the other side; **a pole leaning
  about 20 degrees at 7,550**.
- MakeHuman logo on tees: unchanged (fix in v16q per the notes).

## 5. Performance (seen in the build log and `draw_budget.csv`; nothing measured in the game)

| | v16o | v16p | Budget |
| --- | --- | --- | --- |
| Worst 180-degree view, triangles | 1,143,404 | 1,201,980 at 2.0 km | 1.5 M |
| Worst view, objects | 1,140 | 1,155 at 2.0 km | 1,200 |
| Next worst zone | | 978,654 and 914 at 41.0 km | |
| Lap triangles | 9,943,784 | 10,602,687 | |
| Meshes | 12,506 | 12,981 | |
| Collision triangles, objects | 1,217,273 in 2,633 | 1,287,682 in 2,968 | |
| Predicted `.cbash` | 74 MB | 78 MB | |
| Textures | 273 MB | 273 MB | 1 GB |
| Installed | 3.0 GB | 3.2 GB | |

- **Objects: 45 spare at 2.0 km**, down from 60. At Low detail the same place still has 1,012, so the detail
  setting does not buy much. v16q draws double yellows on Bray Hill (490 to 1,950) and more edge lines; each new
  paint material in a chunk is one more object in this view (estimate: 5 to 15). v16q's log must be read before
  export.
- **Where the growth came from** (computed from the two logs): Trees +382,234 and TreesNear +246,380 (limbs and
  11 cluster cards within 20 m, commit `0623fe3`); CollSolid +52,915; Walls +14,618; Furniture +8,352; Parked
  -41,560. Trees are now 2.81 M of the lap's 10.6 M triangles.
- In the worst view the largest classes are Terrain 300,699, Trees 201,612, FarBuildings 103,908, BldBack 84,794.
  Terrain is a quarter of the view and the cheapest to cut.
- Load time: unknown. Size has risen in each of the last four builds. Review-v16o plan item 8 (trim) was not done.

## 6. Collision (computed from `scenery_coll.obj` and `objects.csv`; behaviour in the game is an estimate)

| Part | In the files |
| --- | --- |
| Solids by response | wall 226 objects, 137,449 triangles; barrier 202, 50,568; air fence 36, 2,174 |
| Tree trunks | 147 objects, 24,204 triangles (2,017 posts; v16o 845) |
| Ground beyond the verge | 198 objects, 129,290 triangles |
| Skirt at the verge's outer edge | 1 object, 1,084 triangles, where the step is over 0.5 m |
| Rim | 4 objects, 29,972 triangles; a wall 4.0 m high, 145.6 m from the centreline (median) |
| Water | 80 drawn `Water_*` objects are drivable ground on the `water` surface |
| Pass-through | `fence_wire` only |

- **Rim gaps.** Probing 145.5 m out on each side every 50 m: 100 of 2,432 points have no rim within 30 m. For 61
  of them another part of the course is nearer than 140 m, which is the build's reason for leaving it out. The
  other 39 have neither (L 20, R 19; for example R 21,150 to 21,250 and 47,500 to 47,600). The log's "off the
  band" covers them. Whether a car can leave the world there depends on whether ground exists beyond; not checked.
- **Verge step.** The log reports 332 of 8,726 points where the collision ground steps more than 1 m at the
  verge's outer edge, up to 6.24 m. The skirt covers steps over 0.5 m. Drive 13 to 15.7 km to confirm.
- **Water** (seen in the installed `.tdf`): a copy of the stock gravel surface with grip 0.3, resistance 90,000,
  sink 0.15, gravel sound and a dust cloud. So a river stops a car like a deep gravel trap and throws dust, with
  no splash. Marked estimated in the notes: right. The resistance may stop a car very hard; try it at low speed.
- **Trunks on the road edge.** Seven trunk or post positions have vertices 0.2 to 0.8 m inside the road's half
  width from `centreline.csv`: 15,560 L, 25,500 R, 28,380 R, 29,720 R, 33,860 R, 39,440 L and 39,480 R (collision
  posts at 25,500, 33,860, 39,440, 39,480). The drawn edge may differ from the centreline width by that much, and
  39.4 km is the hairpin, so this is a list to look at, not a proven fault.
- Trees off mouth tarmac: 34 removed (log). Not checked further.

## 7. Film coverage (CLAUDE.md rule)

Build's report (seen, `build_v16p.log` and `edge_coverage.csv`):

| Share of each side | Left | Right | v16o L / R |
| --- | --- | --- | --- |
| Edge from the film survey | 82.1 % | 82.9 % | 79.7 / 78.7 |
| Edge from the map | 4.8 % | 3.6 % | 4.8 / 3.6 |
| Old roadside log | 0.4 % | 0.1 % | 0.7 / 0.2 |
| Film says open | 7.6 % | 8.0 % | 7.8 / 8.3 |
| Not stated (mouths, pit, openings, short gaps) | 5.1 % | 5.4 % | 6.9 / 9.1 |
| Bare runs over 100 m | 0 | 1 (133 m, 43,180 to 43,313) | 3 / 6 |

What the figure does and does not mean:

- "Film" includes 180 cells behind race barriers, of which 136 are copied from a neighbour (log:
  `survey_edge_behind_barrier`). Those are estimates and should be reported apart from seen cells. Two of them
  (5.9 km L, 59.9 km L) disagree with the frame (section 3.3).
- A film cell records the kind of edge, a height class and a set-back class. It does not make the build look like
  the frame: banks as stone, wall pattern, pavement, kerb paint and what stands behind are outside the figure.
- Landmark residual 28 m down to 3 m (build notes; not re-measured here).
- **Bad rows** (seen): 200 rows of the 2023 film between 29.4 and 34.9 km have shifted columns: the confidence
  sits at the start of the notes ("med|..."), the confidence column is blank or holds the set-back, and height
  and set-back are blank. 21 are edge rows (792 m). They cannot rank as med or high, so the second film or a
  default wins there. One agent's batch; re-split the notes field and re-merge.
- Still not reported (review-v16j onwards): coverage by film and by confidence, where the two films disagree, and
  the estimated share inside "film".

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the course possible, at
pass/fail frame rate and load time.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Unproven in the game** | Nothing seen since v12. Load never timed at 3.2 GB, 12,981 files, 1.29 M collision triangles. Frame rate, road shader, timing, pits, film edges, flags, collision rim, water: none seen | 1, 2.2, 5 |
| 2 | **Banks and walls look wrong** | Sod banks are upright mossy stone; stone walls are crazy paving at changing scale. Tens of kilometres of edge, worst on the Mountain | 3.2 |
| 3 | **Edges match the data, not the frame** | Villages and barrier stretches differ from the frame at six of nine places; estimated edges behind barriers contradict the film at 5.9 and 59.9 km; Mountain fence missing 43,180 to 43,500 R; kerb blocks at 47.1 km L; 200 bad survey rows | 3.1, 3.3, 7 |
| 4 | **Buildings, signs, lamps, poles from the films** | 760 building rows, 357 signs, 120 lamps, 162 poles, 15 footbridges surveyed and unused; a lamp where the film has a pole; landmark buildings (Kirk Michael, Ballaugh) generic | 3.3, 3.5 |
| 5 | **Crowd placement and cards** | People in front of Mountain fences and inside banks; hidden at bank spots; split-figure crossed cards; density by rule where the film shows nobody | 4 |
| 6 | **Road paint** | v16p still has the rule paint: half the edge lines missing, too many warning dashes, no yellows, kerbs or zebras | road-paint-review (fixed in v16q, unseen) |
| 7 | **Road shape and AI pace** | Three stretches slow in every film (Braddan to Union Mills, after the Gooseneck, Creg to Hillberry); Ballagarey 16 mph too fast; AI 10 % off the record car | flow-check |
| 8 | **Load time, size and headroom** | +0.2 GB and +659,000 triangles this build, mostly unannounced tree limbs; 45 objects spare at 2 km with v16q paint to come; no trim done | 5 |
| 9 | **Leaving the road** | 39 probe points with no rim; verge steps to 6 m under a skirt; water is a dusty gravel trap; seven trunks at the road edge | 6 |
| 10 | **Gates and furniture** | 40 to 45 % of film openings get a gate; all 1.0 m out; stone or render by counter; shelters unverified by eye; fence posts too new and even | 3.1, 3.4, 3.5 |
| 11 | **Release hygiene and notes** | Partner boards in the build copy; MakeHuman mark; gatepost count wrong; tree change missing from the notes; no findings section since v16b | 2.3 |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive v16p and write it down | `TestBed.exe`, `docs/windows-findings.md` | Cold and warm load; `.cbash` size; fps at 2 km, Glen Helen, Ballaugh, Ramsey. Then: Mountain fence at 44.0 and 46.7 km; banks at 43 to 47 km; a river at Glen Helen at low speed; drive off at 21.2 km R and 47.5 km R (rim gaps); shelters at 4,191 L, 7,522 R, 23,439 L; trunks at 25,500 R and 39,440 L | A "Run" section with figures and stills | S | none |
| 2 | Make banks look like banks | `pipeline/scenery.py` (bank profile), textures | A sloped face (about 45 degrees, wider foot where the verge allows) with a grass and heather texture and a gravel foot strip; keep the fence on top. A coursed slate texture for stone walls at one scale | Stills at 43,240, 44,000 and 15,330 beside the frames; triangles level | M | level |
| 3 | Close the Mountain fence gap | `config/course.yaml`, `data/roadside_survey.csv` | Set the 43,175 to 43,332 row's set-back to 3-5 from the frame (or lower `fences_removed_within_m` to 1.5); pull the 43,332 to 43,500 fence in to 4 m | `edge_coverage.csv`: no bare run over 100 m; still at 43,240 | S | none |
| 4 | Report estimated cells apart, and fix the bad rows | `pipeline/scenery.py` (coverage), `data/roadside_survey.csv` | Print seen, neighbour-estimated and note-estimated shares, by film and confidence. Re-split the 200 shifted rows. Where a barrier row hides the edge, prefer the other film's row over a neighbour | Log line with the three shares; 0 rows with a confidence outside low, med, high | S | none |
| 5 | A frame check in every build | `tools/render_offline.py`, new sheet tool | Twenty fixed stations, still beside frame, one sheet per build; the review scores each side as match or differ. Start with the nine here | A sheet in `out/sheets` per build; the score in the build notes | S | none |
| 6 | Crowd where people stand | `pipeline/crowds.py`, `data/viewing_spots.csv` | No people between the road and a fence on the Mountain; on top of banks, never in the face; behind walls and barriers in villages; drop the side card inside 15 m head-on or blend it. Read numbers at three spots from a race-day film | Stills at 47,100, 10,860 and 15,330 | M | level or lower |
| 7 | Use the survey's buildings and furniture | `pipeline/scenery.py`, `pipeline/dressing.py`, `pipeline/signs.py` | Poles and lamps from the film rows (kind and side) before the rule; building kind and set-back from the film onto the mapped footprint; landmark fronts at Kirk Michael and Ballaugh; white railings and kerb at Ballaugh Bridge | Counts of film-placed against rule-placed in the log; stills at 22,900 and 27,480 | M | objects in villages: measure |
| 8 | Hold the budget before v16q exports | `config/course.yaml`, `pipeline/scenery.py` | Read v16q's draw-budget line first. Merge paint materials per chunk at 2 km if objects pass 1,180. Coarsen terrain in the 2 km view. Decide whether near-tree limbs earn 628,000 triangles after item 1 | Objects under 1,180 and triangles under 1.25 M at 2.0 km | S | lowers |
| 9 | Finish the collision edge cases | `pipeline/collision.py` | Rim wherever the ground band ends, with no "off the band" holes; move or drop trunk posts within 0.5 m of the drawn edge; water: lower resistance, a spray reaction instead of dust | 0 probe points without a rim or another part of the course; 0 posts inside the edge | S | none |
| 10 | Carried over | flow-check 1 to 3, review-v16o 3, 4, 5, 9 | Road shape at the three slow stretches; Ballagarey brake point; clean and dress the crowd sheet; the Grandstand; release guards; correct the notes | as written there | M | none |

**Order.** 1 first: it is the only item that closes rank 1, and it sizes items 8 and 9. Then 2 and 3 together:
they are the cheapest large gain in what a regular sees, and they touch no budget. Then 4 and 5, so "film
coverage" starts to mean "looks like the frame" and every later build is checked the same way. Then 6 and 7.
**Not next:** more objects in Douglas, or more tree detail, before a load time and a frame rate exist.
