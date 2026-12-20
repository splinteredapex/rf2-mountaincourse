# Governor's Bridge roundabout (T-071, 19 Dec 2026)

The roundabout's arms are now drawn as a layout. The ring and its raised island stay with the landmark
(`config/landmarks.yaml` "Governor's Bridge roundabout"). The layout's arms leave that ring at its outline and at its
level, so the roundabout no longer floats. **The course's own line, heights, width, camber, surface and paint are not
touched.**

- Data: `data/junction_layouts.yaml` "Governor's Bridge roundabout" (new entry), plus the `marks` on "The Nook and
  Bemahague Road" (the A18's lane arrows).
- Switch: `config/course.yaml` `scenery.governors_roundabout_layout` (on). `false` gives 0.40.4 (shown byte-identical on
  the section).
- Code: `pipeline/junction_layouts.py` (`ring`, `from_ring`, `oneway`, `marks`, broken `edge_lines`) and
  `pipeline/landmarks.py` (`roundabout_centre`, shared with the layout; the rim wall stops at the layout's tarmac when
  the switch is on).
- Tests: `tests/test_t071_governors_roundabout.py`.

Plan drawing (made from our own data by the build): `governors-roundabout-plan.png`.

## What is drawn, element by element

| Element | Source |
| --- | --- |
| Governor's Road (A2) exit carriageway, ring to 60 m out, one lane 3.6 m | MAP way 25987659 (oneway, lane_markings=no); width ESTIMATED |
| Governor's Road divided entry, one lane 4.0 m | MAP way 165339594 (oneway); width ESTIMATED |
| Kerbed splitter island between them (31 m2, 18 m long, grass top, 0.12 m kerb), keep-left bollard on its nose | MAP (the ground between the two ways, cut where it is under 0.9 m wide); top, kerb and bollard ESTIMATED (photo 2012: keep-left bollards on the splitter noses) |
| Give-way line (TSRGD 1003) across the whole entry at the ring's edge, triangle (1023) before it | ESTIMATED (standard for a roundabout entry; not resolved in any film) |
| Two-way Governor's Road beyond the meeting point to 300 m, centre line in 2/4 m lane modules | MAP 608989915 (lanes=2); the pattern is ESTIMATED |
| Kerbs, footways 1.8 m: north side of the exit, south side of the entry, both sides beyond | MAP sidewalk:left / sidewalk:both; width ESTIMATED |
| No rule walls along Governor's Road (`side_boundaries: none`): kerb, footway, grass | MAP landuse grass (911011266); ESTIMATED |
| A18 entry: a left-turn arrow on the far (east) lane and a right-turn arrow on the lane nearer the course, two pairs (tips at arm s 252 and 268 m), 6 m | SEEN 2023 onboard 1,240.0-1,240.5 s (frames at 59,840 and 59,855: two entry lanes, a broken lane line, a right-bending arrow on the near lane); the left-turn arrow comes from the brief (photo 2012, 1,240.5 s); places and size ESTIMATED |
| The landmark's low rim wall stops at Governor's Road's mouths | SEEN 2023 1,240.8 s: yellow barriers and people across the Governor's Road side (the landmark's race-day barrier, unchanged) |

## How it meets the ring and the course

- **Ring.** `ring: {landmark: ...}` reads the landmark's point, radius, clearance and `pad_m`. It moves the centre
  exactly as the landmark does (`landmarks.roundabout_centre`; 3.3 m off the map point here). It cuts the layout's pad at
  the same 40-sided outline and starts the `from_ring` arms at the ring's level: the course's edge height on the
  island's side, as the landmark's flat pad uses.
- **Ground.** Under the ring, and within 0.5 m of it, the layout leaves the ground as it was. The ring is the landmark's
  flat pad, and the course's verge there must not move.
- **Scenery.** `covers` (trees, hedges, rule walls) now includes the ring. Before, a hedge was cut only by the map's
  Governor's Road ribbon, and it reached onto the ring once that ribbon went. Heights for barriers (`stand`) and the
  layout-only mouth paving use the pad alone.

## Checks (section g071a, 59.2-60.3 km; switch on against switch off)

- Course untouched: all 10 RaceSurface objects in `track.obj` are identical, vertex for vertex. No course paint vertex
  on the carriageway was added or removed: `Markings_003` gains 546 vertices, all off the carriageway.
- The left verge at 59,846-59,850 moves. That is 14 field-verge and 5 paved verge vertices, 2.1-13.6 m beyond the
  edge. The ground is levelled towards the arms there: the paved strip rises by up to 6.5 cm, and the field verge
  under the ring's edge by up to 4.6 m, up to about the pad's level. Nothing moves at or inside the edge.
- `pad_on_road`: the same single 0.40.4 finding (59,566-59,570, the Nook). `walls_on_pad`: the same 4 objects as
  0.40.4. The rim wall drops from 141 to 34 vertices at the pad's edge, a finding that was already there.
- Cost: +3,679 scenery faces, -1 object (the map ribbon). Alpha cost at 59,700 is unchanged: 228,306 triangles against
  228,412.

## Not drawn, and why

- **The A18's give-way line at the ring.** In this build the A18 meets the course about 18 m before the ring's edge, so
  its line would lie on the course's tarmac. The same applies to the hatched nose between the lane and the A18 (SEEN
  2023 1,240.8 s). Both are for the coordinator to decide.
- **The A18's exit lane and its kerbed splitter island** (photo 2012; second part: not done). In this build the A18 is one 7.3 m two-way arm
  that merges into the course, so there is no exit lane to split from.
- **Markings on the ring itself** (a lane line, arrows). None was resolved in the films (second part: 2023 onboard
  1,240.5-1,242.0 s at 640 px shows no line on the ring that can be read; race week has black tyre stacks round the
  centre island, not drawn). The 2022 car film does not pass here (it does not go through the Nook); Harrison 2025 not
  checked.
- **Signs.** They belong to another task.


## Second part (junction-pads, 19 Dec 2026): Glencrutchery Road to the mini roundabout

The course comes up out of the Dip onto Glencrutchery Road at the mini roundabout (map 60,005, OSM node 283481655), so
the 95 m of Glencrutchery Road between the ring and that mini roundabout is a side road the course does not use. It was
the map's 7.3 m ribbon with a 13 m rule mouth at map 60,001 L. It is now an arm of this layout (`id: glen`):

| Element | Source |
| --- | --- |
| Glencrutchery Road (A2), ring to the mini roundabout, two-way 7.3 m, leaving the ring at its level (`from_ring`) and meeting the course's edge again at the mini roundabout (`rejoins`), heights the smoothed ground model tilted to meet both ends (80.55 m at the ring, 82.08 m at the course's edge, s 14-100) | MAP way 25987047 (trunk, lanes 2, sidewalk separate); width ESTIMATED (the course's trunk width) |
| Kerbs both sides; a 1.8 m footway on the south-east side, a grass verge on the north-west side (the bank down to the Dip) | MAP footway 1192686955 (south-east); widths and the verge ESTIMATED. SEEN 2023 onboard 1,242.0-1,242.5 s: the road leaving the ring to the right of the pillar, race barriers along its far side |
| Centre line, warning modules then lane modules, from 2.5 m past the ring's edge (s 16) to s 96 | ESTIMATED (SEEN 2023 1,242.5 s: a broken white line on the road beyond the pillar, not resolved further) |
| `course_contact: false`: the arm makes no mouth of its own on the course | so the course's paint, verge and the rule give-way line at the map mouth (60,001 L) stay exactly as 0.40.4 (frozen) |
| `reach_m` 40 -> 200: the course is cut out of the pad as far as the mini roundabout (the course runs about 150 m round the Dip from the ring) | needed: with 40 m the arm's end lay on the course, its kerbs up to 3 m inside the edge at 59,994-60,007 |
| `pipeline/junction_layouts.py`: `course_contact` (an arm's tarmac left out of `contact_rows`) | new, 19 Dec |

**The mini roundabout's markings** (Chris: "just painted white discs on the ground", they stay): the disc is the course's
own paint (`config/track.yaml` markings.mini_roundabouts, 60,005, 0.4 m left, 3 m; on the course's carriageway), so it is
not the layout's and is unchanged. The give-way at Glencrutchery Road's entry is the rule line markings.py paints on the
mouth's tarmac from 0.05 m beyond the edge (unchanged). Pedestrian refuges: none drawn.

**Paint on the course's own tarmac, not drawn (for the coordinator):** nothing new for this arm. Still open from the first
part: the A18's give-way dashes at the ring and the hatched nose between the lane and the A18 (SEEN 2023 1,240.5-1,241.5 s:
a wide white hatched nose and a left-turn arrow on the A18; frames `work/junction_pads/f23_gov_a.jpg`).

### Checks (section jp_g, map 59.2-60.3 km; against HEAD built the same way)

- Course untouched: all 10 RaceSurface objects in `track.obj` identical vertex for vertex and face for face. No paint
  vertex added or removed on the carriageway (`Markings_003/004` change only off it: the arm's centre line, and the rule
  give-way line at 60,001 L drawn at the pad's heights where the ribbon was); markings.py's edge, centre and give-way
  counts identical (9 side-road give-ways both).
- `governors_roundabout_layout: false`: all 30 CSV and OBJ files identical to HEAD with it false.
- `pad_on_road`: the same single finding as 0.40.4 (59,566-59,570, the Nook). `walls_on_pad`: 4 objects both; the Hedge
  over the old ribbon at 59,993-59,999 L is still there (81 -> 64 vertices, it stands across the arm's mouth corner: the
  course's edge hedge, not the layout's); the rim wall 34 -> 26 vertices; the building at 60,263 L (section end) is the
  same vertices in both builds. `feet_on_pad`: no change.
- Cost: `scenery.obj` 483,122 -> 481,624 triangles (-1,498: shrubs, hedges and trees off the new tarmac), 305 -> 308
  objects; `track.obj` +30; `lod1` -8. `alpha_cost.py 59700`: 54 objects both, 227,778 -> 224,638 triangles, alpha
  16.652 -> 16.642.
- Evidence (private): `work/junction_pads/sheet_governors_t071b.jpg` (2023 onboard 1,240.5, 1,241.8, 1,242.4 s beside
  HEAD and after at 59,830, 59,850, 59,862; the render's camera looks along the line, the film's along the bend),
  `f23_gov_a.jpg` (1,240.5-1,246.0 s).

### The left verge at 59,846-59,850 (first part's side effect)

Rendered from the course at 59,830 and 59,850 (sheet above): no step or raised grass shows from the rider's line there.
Not judged from a low side view; the lap should be looked at from 59,825-59,850.

### Left for the next part

1. The A18's exit lane and its kerbed splitter island with keep-left bollards (photo 2012): the A18 is one 7.3 m two-way
   arm that merges into the course; splitting it needs the Nook layout's A18 rebuilt near the ring.
2. Markings on the ring and its edge: not resolved at 640 px; a full-resolution 2023 grab at 1,241.0-1,242.0 s and
   Harrison 2025 are the next sources. The race-week tyre stacks round the centre are race-day life (off).
3. The black-and-white painted kerb of the pillar's island and the pillar's island shape (SEEN 2023 1,242.0-1,242.5 s)
   against the landmark's.
4. A render sheet with the camera turned to the film's heading (the renders here look along the line).

## Third part (governors-paint, 19 Dec 2026): the A18 give-way, the nose, the ring pieces

Chris's card answer "Draw both" (19 Dec). Films, times and sizes: `docs/windows-findings.md` (19 Dec, evening).

- **The nose** (switch `markings.governors_nose`): flush, solid, worn white paint from the planted island's keep-left
  bollard to the ring, 24 m long and 3.4 m wide at the ring, 35.2 m2. SEEN as paint, not a kerbed strip (the bike's
  shadow lies across it, 2023 1,239.1 s); no hatching readable, so solid. Outline ESTIMATED.
- **The A18's give-way** (switch `markings.governors_a18_give_way`): one broken line on the ring's edge across the A18's
  two entry lanes, six 0.9 m dashes. SEEN (2022 car 3,246-3,247 s; 2023 1,240.5-1,241.2 s); sizes ESTIMATED.
- **The ring's own markings:** none. The 2022 car film drives round it (3,247-3,251 s) and shows no paint on it.
- **The A18's exit lane and kerbed splitter:** not there. The films and the map show the A18 as two-way, with its only
  splitter the planted island (already drawn, T-066), whose tip carries the keep-left bollard. Nothing rebuilt.
- **The map's ring pieces** (data `owns_ring_lines: true`): the two unnamed trunk ways that leave the course at map
  59,849 and 59,858 L are the ring itself. They were laid as side-road ribbons 3-7 m below the ring's level pad (the
  ground falls to the Dip), with a rule stone wall along one. They now count as the layout's (`Junction.owns_line`
  tests the layout's keep area, ring included), so neither is laid. This was the cause of both check readings:
  `feet_on_pad` measured the pillar (Furniture, +5.0 to +5.3 m) and the island's bales (+3.0 to +5.2 m) against the
  buried ribbon, and `walls_on_pad` read the stone wall at 59,848-59,858 L against it. After: both rows gone, the yellow
  barrier's maximum +7.54 to +0.16 m, `pad_on_road` unchanged; the remaining wall comes no closer than 13.39 m to the
  ring's centre (pad 13.5 m). False = as 0.40.8.
- **Weak spots:** the course's widened hairpin covers the real lane, the nose's west half and the A18's mouth, so the
  A18 meets the ring about 8 m from where the films put it, and most of the give-way lies on the landmark's pad, not on
  an A18 carriageway; from the course it is hard to see. The A18's view (2022 car) is the weakest match.

## What the lap must show

The ring is found from the lap's own course arrays: the centre is within 30 m of the course and more than 50 rows from
either end, which the lap meets at about 59,854. The lap must show:

- The two Governor's Road carriageways and the island leaving the ring's east side.
- No old ribbon or rule walls along Governor's Road.
- Four arrows on the A18 before the planted island.
- `walls_on_pad` and `pad_on_road` with no new rows between 59,800 and 59,900.
- Glencrutchery Road from the ring to the mini roundabout as kerbed tarmac with a footway on its south-east side and a
  centre line; the course's edge line and the rule give-way line at the mini roundabout's mouth as in 0.40.4; no new
  `pad_on_road` or `walls_on_pad` row between 59,950 and 60,050.
- (Third part) the white nose left of the course's line at 59,820-59,845, flush, ending square at the ring; the A18's
  broken give-way on the ring's edge; no ribbon or rule wall under the ring at 59,845-59,860 L; `feet_on_pad` with no
  Furniture or bale row at 59,851-59,855 and `walls_on_pad` with no stone wall row at 59,848-59,858 L.
