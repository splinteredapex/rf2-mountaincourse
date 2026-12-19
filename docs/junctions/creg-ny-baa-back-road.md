# Creg-ny-Baa: the Back Road (B12), junction plan (T-085)

**Record, 19 Dec 2026.** The Creg-ny-Baa Back Road (B12, to Hillberry and Onchan) meets the course on the left at the
Creg-ny-Baa, between the race box and the pub: map node 283518483 on our line at **map 55,430 = lap 55,425** (lap = map
- 5.3 m here). The course comes down off the Mountain from Kate's Cottage and turns hard right at the pub; the B12 leaves
straight on to the left. Layout `Creg-ny-Baa Back Road` in `data/junction_layouts.yaml`, behind the switch
`scenery.creg_back_road_layout` (false restores 0.39.1). Method: `docs/junction-layouts.md`. The pub's forecourt and
the buildings north of the B12, also T-085: `docs/landmarks/creg-ny-baa.md` "T-085". No course paint changed.

![Plan](creg-ny-baa-back-road-plan.png)

Plan drawing from the section build (north up, metres from the node; dark grey the course, light grey the B12, orange
the corner fillets). Lines from OpenStreetMap, (c) OpenStreetMap contributors, ODbL.

Sources: SEEN = 2022 car film (open roads, April 2022, slow) 3,001.5-3,006.5 s, frames labelled lap 55,340-55,450 in
`work/creg_ny_baa_t085/car22` (private); the 2023 onboard (race day) and the 2025 sidecar film for corroboration only.
MAP = OSM extract of 17 Dec 2026 (B12 way 25986947, stop node 10900107228, the concrete track 526171754, walls
908204539-908204543; Overture footprints `cab9be55` pub, `83273117` race box, `7b847b3f` stepped stand, `bc61bc9f` back
range). ESTIMATED = rule or judgement.

**The films' stations here (checked 19 Dec, by a landmark in two films).** The 2022 car film's frames sit 10-20 m beyond
their labels: the race box's parallax against the pub's gables and the stop line's place put its label 55,380 at about
map 55,399-55,405. The 2023 onboard's right-hand lamp column passes at its label "55,395" and at the 2022 film's 55,355,
so the 2023 labels are about 40 m later than the 2022 film's, 20-30 m late against the map. The survey's rows here
(placed from those labels) are therefore 20-40 m late; everything in this task is placed from the map's geometry, with
the films for what stands there.

## Why: what Chris saw and what was wrong

Chris, drive of 0.39.1 (18 Dec): "Reviews stone walls in front of Creg My Baa, the creg ny baa backroad junction and the
other building showing in the left hand side just before the creg"; he stopped at lap 55,570 (stills `c038_013`-`c038_020`).
Ranked (map stations):

1. **No junction to see.** The B12 was the map's ribbon with a 17 m rule bellmouth and rule boundary walls; the 2023
   low bank (55,397-55,433 L, 40 m late) ran along the course's edge across the apron. The film: a wide mouth, an
   open tarmac apron in front of a low curved rubble wall on the north corner, a solid stop line with STOP, the B12's
   centre line, the back of a round sign at the pub's restaurant wing.
2. **Dark walls across the pub's front** (part 1, `creg_pub_front`): OSM walls 908204540/541 on the planter line 12-17 m
   out. The film: timber planters with "The Creg" boards and black benches on open tarmac.
3. **The wrong buildings before the Creg** (part 3, `creg_race_box_stand`): a white rule house on the stepped stand's
   footprint, the race box as a pale cabin 7 m from the edge, a cream cottage on the race box's footprint, a red roof on
   the back range. This is the "other building on the left".

## The arm and the mouth (map stations)

| Item | Value | Source |
| --- | --- | --- |
| B12 line | OSM way 25986947 reversed, 247 m modelled | MAP |
| Width | 5.6 m | SEEN 2022 3,004.4 s two lanes with a centre line; MAP the north wall 3.9 m from the line; ESTIMATED |
| Level | 236.56 m at the course edge, 238.33 m at 60 m (1.77 m up); steepest 7.3 % | hold 20 m, then the ground no steeper than 8 % (ESTIMATED) |
| Corners | 6 m north (in/b12), 4 m south (b12/out, the pub's corner) | SEEN 2022 3,002.9-3,004.9 s; radii ESTIMATED |
| Kerbs | `kerb_m: 0` along the arm (no kerbs, no footways) | SEEN one tarmac from the apron to the B12 |
| Stop line | solid, across the approach half, 10.5 m along; the STOP word not drawn (layouts paint lines only) | MAP stop node at 10.9 m; SEEN 2022 3,004.4-3,004.9 s |
| Centre line | warning 30 m then lane to 200 m | SEEN 2022 3,004.4 s |
| Apron | tarmac pad about 185 m2 from the course's edge back to the corner wall, map 55,407-55,430 | SEEN 2022 3,002.9-3,004.4 s; extent ESTIMATED |
| Corner wall | low rubble, 0.95 m high, 0.5 m thick, 33 m, from 2 m behind the edge at map 55,406 (just past the track's gravel mouth) curving into the B12's north side, meeting mapped wall 908204543 | SEEN 2022 3,002.5-3,003.9 s; line and height ESTIMATED |
| Rule boundaries | none (`side_boundaries: none`) | SEEN the corner wall north, the pub south |
| Mouth | `mouth_rows: layout` (the 17 m rule bellmouth not also marked) | |

The pub's forecourt is not part of the pad: the pad takes the B12's held level away from the course's edge, and the
course falls 2.7 m along the pub's front, so a forecourt pad climbed above the road (render at map 55,445, 19 Dec). It is
the ground landmark "Creg-ny-Baa, forecourt" on the terrain instead (switch `creg_pub_front`).

The map's concrete track (OSM 526171754) meets the course at map 55,395-55,401 L and is kept: it is the gravel apron with
the yellow barrier and the bin in the film, before the corner wall.

## Around it (lap stations)

| Item | Where | Switch | Source |
| --- | --- | --- | --- |
| Open edge (no bank) over the track mouth and the apron | 55,379-55,428 L | `creg_back_road_layout` | SEEN 2022 3,002.5-3,004.9 s (`survey_edge_fixes`) |
| Open edge in front of the pub | 55,428-55,453 L | `creg_pub_front` | SEEN 2022 3,004.4-3,006.5 s |
| Walls 908204540/541 not drawn | the pub's front | `creg_pub_front` | `mapped_barriers_as` (entries now take a switch) |
| Forecourt tarmac (ground, `carpark`) | 55,429-55,461 L, 0-14 m from the edge | `creg_pub_front` | SEEN; `config/landmarks.yaml` |
| Race box, stepped stand, back range under slate | 55,403-55,445 L | `creg_race_box_stand` | SEEN; MAP footprints; `config/landmarks.yaml` |

## Checks (section build `cnb085`, 54.9-55.8 km, map stations; "before" = the same code with the three switches off,
whose `scenery.obj` and `track.obj` are byte-identical to the build with no T-085 data)

| Check | Before | After |
| --- | --- | --- |
| `tools/view_budget.py --step 25`, per 180-degree view, max | 168 objects, 160,861 triangles | 165 objects, 159,761 triangles |
| whole section | 230 objects, 223,736 triangles | 226 objects, 221,180 triangles |
| layout | none | pad 1,538 m2 (999 triangles), kerb 38 m, 75 paint pieces, wall 33 m |
| `tools/pad_on_road.py` | 0 | 0 |
| `tools/walls_on_pad.py` 55,300-55,550 | 0 | 0 |
| `tools/lone_piers.py` 55,300-55,550 | 0 | 0 |
| `tools/feet_on_pad.py` 55,300-55,550 | race-day yellow barriers -0.29 to +0.22 m against the ground | on the pad: -0.01 to +0.04 m (55,397-55,400), +0.03 to +0.23 m (55,427-55,437, the T-082 rule stands them on the higher of ground and pad) |

Sheets (2022 film | before | after, film label + 21 m = map station): `work/creg_ny_baa_t085/t085_back_road.jpg`,
`t085_pub_front.jpg`, `t085_building_left.jpg`, `t085_overhead.jpg` (private).

## Open

- The STOP word and the round sign at the restaurant wing are not drawn.
- The generator kerbs the pad's outline away from the arm: 38 m of 0.12 m kerb with a grass strip along the apron's back
  and the corners, where the film shows none. A per-layout "no outline kerb" option would remove it.
- The planters, "The Creg" boards and benches on the forecourt are not modelled.
- The survey's rows here are 20-40 m late (above); re-stationing them is its own task.
- The scaffold stand landmark (placed from the 2023 labels) still stands over the track's gravel mouth.
- Not yet in a lap build or driven.
