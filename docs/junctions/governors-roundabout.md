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
- **The A18's exit lane and its kerbed splitter island** (photo 2012). In this build the A18 is one 7.3 m two-way arm
  that merges into the course, so there is no exit lane to split from.
- **Markings on the ring itself** (a lane line, arrows). None was resolved in the films.
- **Glencrutchery Road to the mini roundabout.** It stays the map's ribbon: second priority, not done.
- **Signs.** They belong to another task.

## What the lap must show

The ring is found from the lap's own course arrays: the centre is within 30 m of the course and more than 50 rows from
either end, which the lap meets at about 59,854. The lap must show:

- The two Governor's Road carriageways and the island leaving the ring's east side.
- No old ribbon or rule walls along Governor's Road.
- Four arrows on the A18 before the planted island.
- `walls_on_pad` and `pad_on_road` with no new rows between 59,800 and 59,900.
