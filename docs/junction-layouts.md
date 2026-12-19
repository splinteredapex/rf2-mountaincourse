# Junction layouts

**Living.** How a real junction on the course is drawn from a plan instead of from the map's road lines (T-009,
17 Dec 2026). First junction: Ballacraine (`docs/junctions/ballacraine.md`); then Quarterbridge
(`docs/junctions/quarterbridge.md`, 18 Dec, islands and give-way paint added), Braddan Bridge and Kirk Braddan
(`docs/junctions/braddan.md`, 18 Dec, walls added), Signpost Corner (`docs/junctions/signpost.md`, 18 Dec, street
furniture, layout-owned mouths and no rule boundaries added), Parliament Square (`docs/junctions/parliament-square.md`,
18 Dec, a lamp standard on an island, chained bollard rows, a switch per layout), Cronk-ny-Mona (`docs/junctions/cronk-ny-mona.md`, 19 Dec, a widened mouth with a refuge island), Creg-ny-Baa Back Road (`docs/junctions/creg-ny-baa-back-road.md`, 19 Dec, a kerbless mouth with an apron, a low corner wall and a stop line).  Milntown estate drive (`docs/landmarks/milntown.md`, 19 Dec, a private drive's flush apron: no arms, `kerbs: none`).  Governor's Bridge roundabout (`docs/junctions/governors-roundabout.md`, 19 Dec, T-071: arms from a landmark ring (`ring`, `from_ring`), one-way arms (`oneway`), lane arrows and give-way lines on any arm (`marks`), broken `edge_lines`). The Bungalow (`docs/junctions/bungalow.md`, 19 Dec, T-110: a station forecourt, an acute merging arm round a kerbed island, hatching, a yellow box and tram rails on the pad). Next: T-037.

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
| Switch | `config/course.yaml` `scenery.junction_layouts.enabled` (on). `false` restores 0.36.0: the map's ribbons, the map's signal and bollard points and the rule give-way lines. `only: [Name]` limits it to some junctions. `furniture` (on, T-036): the layouts' lamps and bins. `scenery.junction_signs` (on, T-036): the junction signs placed by hand in `data/signs_manual.csv` (switch column `junction_signs`). `bollard_runs` (on, T-035): chained bollard rows. A layout's own `switch: <scenery key>` (T-035: `scenery.parliament_square_layout`): false = that layout not drawn |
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
- **Give way, crossings** (T-033): `give_way_m` on an arm draws the two broken give-way lines across its approach
  half (diagram 1003) and, with `triangle: true`, the triangle before them (1023); `crossings: [{s_m}]` draws a
  signalled crossing's two rows of studs (1055.1) and the stop line on each approach half. `centre_from_m` starts the
  centre line further out (beyond a splitter island).
- **Signals**: poles from the data, each with a head per approach it serves, facing that approach; a face with
  `outbound: true` faces traffic leaving the junction along the arm (a crossing's far-side signal).
- **Islands** (T-033), one `islands` list per layout, so Signpost, the Nook and Governor's Bridge can use the same:
  - `kind: mini`, a painted mini-roundabout disc (diagram 1003.4) at `station_m`/`offset_m` (metres left of the
    course's line) or `at: [lat, lon]`, `diameter_m`. `markings.py` paints the part on the course (clipped at the
    course's edge) and the layout the part beyond it on its pad. The disc replaces any `markings.mini_roundabouts`
    entry (`config/track.yaml`) inside the layout's `own_radius_m`, so each disc is drawn once and the switch's false
    restores the old entry. The raised dome and the circulating arrows are not drawn yet.
  - `kind: kerbed`, a raised island (`polygon: [[lat, lon], ...]` or `circle: {centre, radius_m}`): cut out of the
    pad, a kerb round it (`kerb_h_m`), its top `paving` or `grass`; `apron_m` adds a paved overrun ring round a
    raised centre (a roundabout's middle); `bollards: [{at, kind: keep_left | white}]`.
  - `race_day: removed`: an island lifted for racing (SEEN gone in a race-day film, there in an open-roads film). It
    is recorded and drawn on the plan, not built, and the pad runs over its place.
  - `drawn_by: road.islands`: an island the course itself passes round (the Jubilee Oak), whose edge pull has to
    happen before the road is built, in `build_track.py`, and which `landmarks.py` draws. The layout lists it so that
    its pad stays off it and the ground there is held at the pad's level, not sunk.
- **Walls** (T-033): `walls: [{line, height_m, width_m, look}]` along a side arm, drawn by the scenery's own wall
  builder (`scenery._wall`) on the ground model.
- **Furniture** (T-036): `furniture: [{at: arm | course, arm, s_m | station_m, side, out_m, kind}]`, kind `lamp`
  (`style` as `street_furniture.lamp_style`, its arm over the road), `grit_bin`, `litter_bin` (`look`), `bollard`,
  placed as the signal poles are, on the verge's ground or the footway, whichever is higher.
- **Square furniture** (T-035): furniture kind `lamp_standard` (a three-armed cast lamp, `look`); `at: point` with
  `point: [lat, lon]` places furniture or a signal pole off any arm (on an island); furniture inside a kerbed island
  stands on its top. `bollard_runs: [{line, spacing_m, look, chain, height_m, sag_m}]`: a row of cast bollards along a
  line, linked by sagging chains when `chain` is set.
- **Race-day kit** (T-035): `race_day: {switch, keep_barriers, covers}`: the race barrier runs of
  `data/raceday_survey.csv` kept across the layout's mouth (dressing.py cuts runs at mouths; `keep_barriers` stations
  and side), and padded covers round a point (`covers`, the race-day wall builder). Its own scenery switch.
- **The mouth** (T-036): `mouth_rows: layout` makes the course's mouth from the pad alone (the map piece's rule
  bellmouth, 21 m for a trunk road, is not also marked) and paves the course's verge only where the pad lies, so the
  grass comes up to the corners' kerbs. Default `map` (both, as before).
- **Boundaries** (T-036): `side_boundaries: none` drops the rule's wall, hedge or bank each side of the map line of an
  arm the layout replaces (scenery._side_roads); the layout's `walls` say what stands there. Default `rule`.
- **Ring pieces** (T-071, 19 Dec 2026): `owns_ring_lines: true` makes a layout with a landmark ring own the map lines
  that lie on the ring as well as on its pad (the ring is cut out of the pad), so the map's roundabout ways are not laid
  as ribbons under the landmark's ring. Default false (only lines on the pad, as before).
- **A private drive's apron** (Milntown, 19 Dec 2026): a layout with no arms, only `areas`, `kerbs: none` (no kerb
  anywhere) and `level: {sink_m: 0}` (the ground 3 cm under the pad, so no kerb skirt is needed to hide a step): a flush
  tarmac bellmouth from the course's edge to a gate, its verge paved with `mouth_rows: layout`. No paint.
- **An arm with no mouth on the course** (T-071 second part, Glencrutchery Road from the Governor's ring to the mini
  roundabout): `course_contact: false` leaves the arm's tarmac out of `contact_rows`, so the course's own paint, verge
  and the rule give-way line at the map's mouth stay as they were (where the course's paint is frozen). An arm that
  meets the course far from the centre needs `reach_m` long enough for the course to be cut out of its pad there.
- **Switched variants and quiet areas** (T-071 fourth part, 19 Dec 2026): `when_on: [{switch, set: {...}}]` on a
  layout, an arm or an island replaces those keys while the scenery switch is on (default on); off, the entry is as
  written, so false restores the build before it. An arm's `give_way: {rows, mark_m, gap_m}` overrides
  `markings.give_way` (rows 1 = one row of dashes, the triangle set back by one mark width). An area with
  `course_contact: false` adds tarmac (pad, kerb, footway, level) but the course's mouth rows, the rule give-way line
  and the map lines the layout owns are read from the pad as it would be without it (`contact_pad`); the course's verge
  is still paved where that tarmac meets the edge. Used at Governor's Bridge (`governors_entry_seen`,
  `governors_a18_mouth`). `road.islands` entries take `keep_looks: {enabled, looks}`: faces in those looks' materials
  survive the island's clearing of `clear_kinds` (the blue padded block against the pillar).
- **A road that rejoins** (T-037, the A18 beside the Nook lane): an arm with `rejoins: true` leaves the course and
  meets it again (its path's far end lies on the course). Both ends meet the course's edge at its height; between, its
  heights are `heights: map_line` (the road the course left: the height model plus that road's own logged heights,
  `build_track.map_line_heights`) or the smoothed ground model, corrected linearly so both ends meet. `reach_m` (default
  90) is how far the layout reaches from its centre (contact rows, plan); the far contact is an anchor for
  `own_radius_m` too. `centre_line: true` with `centre_from_m` / `centre_to_m` draws a main road's centre line along the
  arm. The plan writes `junction_<name>_<arm>_profile.csv` (s, position, height, source) for each rejoining arm.
- **Hatching, yellow box, skirt, tram rails** (T-110, the Bungalow, 19 Dec 2026): `hatches: [{polygon, angle_deg,
  stripe_m, line_m, outline_m}]` paints white diagonal hatching (TSRGD 1040): the outline and stripes at angle_deg to
  the course's direction, clipped to the pad. `boxes: [{polygon, border_m, line_m, cross_m}]` paints a yellow box
  (TSRGD 1043): the border and criss-cross lines at 45 degrees to the polygon's first side. `edge_skirt_m` (with
  `kerbs: none`) drops a vertical tarmac face that far from the pad's outer edge (not the course's edge, not the
  islands), so a pad held above the ground shows no gap at the grass. `tram_rails: {enabled, classes, gauge_m, rail_m,
  groove_m, field_joint_m, look}` draws the map's rails of those classes (`data/raw/iom_segments.parquet`) where they
  cross the pad: black grooves, a field joint and the rail heads (kind `Rail`), on the pad only.
- **A drawn bank under a pad** (T-110): where `corridor.ground_shapes` moves a vertex beyond the course's edge, the
  level of a layout with `over_ground_shapes: true` is laid over it again (`build_track.py`), so a bank profile cannot
  bury its pad. Opt-in per layout (only the Bungalow): every other layout keeps the profile's heights bit for bit.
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
- Mini-roundabout discs are flat paint: no raised dome, no circulating arrows (T-033 open).
- Signal heads are drawn with one aspect lit (race day: the course green, the closed side roads red; ESTIMATED).
