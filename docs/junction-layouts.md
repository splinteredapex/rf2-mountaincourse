# Junction layouts

**Living.** How a real junction on the course is drawn from a plan instead of from the map's road lines (T-009,
17 Dec 2026). First junction: Ballacraine (`docs/junctions/ballacraine.md`). Next: Quarterbridge, Braddan and the
rest of T-033 to T-037.

Why: after driving 0.36.0, Chris (17 Dec 2026) said the junctions "feel like corners on a race track". At Ballacraine
the side roads "drop away dramatically" and the markings were wrong for a signalled crossroads. The cause of the drop:
the map side roads were ribbons laid on the ground model, and the ground model (a surface model opened over about
90 m) lies 2 to 3 m below the measured road beside the junction. The St John's arm fell 1.8 to 2.1 m within 50 m, and
Curragh Road 2.8 m within 20 m.

## Files and switch

| What | Where |
| --- | --- |
| Data, one entry per junction | `data/junction_layouts.yaml` (arms, corners, areas, edge lines, signals, bollards, markings; every value SEEN, MAP or ESTIMATED) |
| Generator | `pipeline/junction_layouts.py`; one call each from `build_track.py` (level the ground), `scenery.py` (draw, and replace the map's pieces) and `markings.py` (no rule give-way line at a mouth it owns) |
| Switch | `config/course.yaml` `scenery.junction_layouts.enabled` (on). `false` restores 0.36.0: the map's ribbons, the map's signal and bollard points and the rule give-way lines. `only: [Name]` limits it to some junctions |
| Build output | `build/<section>/junction_layouts.csv` (plan table) and `junction_<name>.png` (plan drawing) |
| Tests | `tests/test_junction_layouts.py` |

## What a layout does

- **One level pad.** The side arms (each a centre line, a width and a length), the kerb radius at each corner, and any
  extra tarmac (a forecourt, an untouched traffic triangle) are joined into one surface that stops at the course's
  edge. The course itself (line, heights, camber, paint) is never touched.
- **Heights.** The pad meets the course's edge at the edge's height. Each arm holds that level for `hold_m` (25 m),
  then follows the ground no steeper than `max_grade`, with a rounded change of grade. Within 10 m of the course's
  edge the pad blends from the edge height into the arms.
- **Ground.** Under the pad the ground model is held 0.25 m down (so coarse terrain triangles cannot poke through);
  it comes back up to the pad's level 3 m beyond its edge and returns to the ground model over 14 m. Only on the pad's
  own side of the course.
- **Kerbs and footways** along the pad's outline (not along the course, not against a building), a footway where the
  arm's data has one, else a grass strip.
- **Markings** on the side arms: the signal stop line on the approach half (diagram 1001), the centre line in warning
  modules for 30 m then lane modules; any edge lines in the data. No rule give-way line at the mouth.
- **Signals**: poles from the data, each with a head per approach it serves, facing that approach.
- It replaces, inside `own_radius_m`: the map's side-road ribbons that start there, the map's signal and bollard
  points, the rule gate piers and wall returns at the mouths, and the course's kerb across the mouth. Trees, walls and
  hedges are kept off the pad.

## Method for the next junction (Quarterbridge, Braddan, ...)

1. **Plan.** Take the junction's map plan (`work/refpack/plans/<name>.png`) and the OSM lines for each side road,
   corner kerbs, islands, signals and bollards (`work/refpack/osm/places.json`). Mark them MAP.
2. **Look.** Step through every film that passes it (2022 car film first: it shows the side roads best; then 2023,
   2016) and the photos in `work/refpack/photos/<name>`. Note per arm: width, footways, the kerb at each corner,
   islands, the level of the crossing, markings (stop or give-way lines, centre lines, boxes, arrows), each signal's
   pole and the way its heads face. Mark SEEN with film and second, or ESTIMATED with the rule.
3. **Write the entry** in `data/junction_layouts.yaml`: arms (width, run, `max_grade` lower where the films show a
   level road and the ground model falls), corners, areas, edge lines, signals, bollards, markings. Give every value
   its note. If the course's own paint at the junction is wrong, change the survey row, not the generator, with the
   reason in `docs/windows-findings.md`.
4. **Build a section** round it (`start_km`/`end_km` 0.7 km each side, `finish_m` set) and open
   `build/<section>/junction_<name>.png` and `junction_layouts.csv`: no arm should drop more than about 1 m in its
   first 60 m unless the films show it.
5. **Render beside the films** at three points on the approach (`tools/render_offline.py`, lens 26 mm for the 2022
   car film, its frames lie about 4 m behind the build's stations) and from above; look for drops, ground showing
   through, missing kerbs, gate piers in the mouth, heads facing the wrong way. Iterate on the data.
6. **Check** `tools/view_budget.py build/<section>` against the build without the layout, run the tests, and write
   `docs/junctions/<name>.md` (plan, table, what is SEEN and what is ESTIMATED, what is open).

## Limits (17 Dec 2026)

- The pad's height between arms is an inverse-distance blend: fine for a level crossing, not for a junction on a steep
  hill (Braddan's side road climbs): give such an arm a short `hold_m` and its measured grade.
- Islands with a kerb are not drawn yet (Ballacraine has none). An island would be an area subtracted from the pad
  with a kerb round it: the next junction that has one adds it.
- Signal heads are drawn with one aspect lit (race day: the course green, the closed side roads red; ESTIMATED).
