# Cronk-ny-Mona: Johnny Watterson's Lane, junction plan (T-081)

**Record, 19 Dec 2026.** Johnny Watterson's Lane (A21, to Douglas) meets the course on the right at Cronk-ny-Mona, 530 m
before Signpost Corner: map node 283486483 on our line at **map 58,370 = lap 58,364** (lap = map - 5.8 m here). The course
comes south-east down Hillberry Road (A18) and bends gently left; the lane runs on straight to the right. Layout
`Cronk-ny-Mona` in `data/junction_layouts.yaml`, behind the switch `scenery.cronk_ny_mona_layout` (false restores 0.39.1).
Method: `docs/junction-layouts.md`. Reason for the paint change: `docs/windows-findings.md`, 19 Dec.

![Plan](cronk-ny-mona-plan.png)

Plan drawing from the section build (north up, metres from the node; dark grey the course, light grey the lane, orange
the corner fillets, green the refuge island). Lines from OpenStreetMap, (c) OpenStreetMap contributors, ODbL.

Sources: SEEN = 2022 car film (open roads, April 2022, slow) 3,148.7-3,164.0 s, frames at lap 58,300-58,470 in
`work/cronk_ny_mona_t081/car22` (private); the 2023 onboard (race day) for the right side past the lane, at its own
stations about 50 m late here (its "58,440" is the 2022 film's 58,390; the build's alignment check: "video_2023 junction
58442 R +71 m"). MAP = OSM extract of 17 Dec 2026 (ways 38753837, 1099478141, 183100047; footways 1196826156, 1196826158;
crossing 11104970429, `crossing:island=yes`; give-way node 11104970427; building 1476598459). ESTIMATED = rule or judgement.

## Why: what Chris saw and what was wrong

Chris, drive of 0.39.1 (18 Dec): "Review junction at the top of Johnny Watterson with TT course, just before signpost
corner"; he stopped at lap 58,428 (stills `c040_012`-`c040_019`). Ranked by how much each made it read as a race-track
corner and not this junction (lap stations):

1. **No junction to see.** The lane was the map's ribbon with a 21 m rule bellmouth: no kerbs, footways, give-way line,
   island or lamp; a hedge bank (the 2023 row 58,337-58,428 R, 50 m late) ran across its mouth. The film: a very wide
   splayed mouth with a broken give-way line, a refuge with a lit keep-left bollard, the stone shelter in the fork, a lamp.
2. **The course's paint belonged 50 m further back.** The 2023 rows drew the first hatched island over the right-turn lane
   (to 58,348), the second island 30 m late (58,427-58,457), and a give-way line on the right edge at 58,442 with a gap in
   the edge line 58,407-58,447, where there is no road. The film: the island ends at 58,270, a turn lane with arrows runs
   to the mouth, the second island lies at 58,395-58,440.
3. **The wrong houses close to the road.** A rule two-storey pebble-dash house 3.5 m from the edge at 58,429 R (his still)
   and another at 58,445 R; the film shows white bungalows behind a clipped hedge.
4. **The "lone pier".** A stone bus shelter alone in front of the hedge at 58,470 R: the road-car pass's row
   (`data/roadside_reference.csv`, switch `car2022_furniture`) took the 2023 film's station; the real shelter is the map's
   building on the lane's corner, which the build already draws.

## The arm and the mouth (map stations)

| Item | Value | Source |
| --- | --- | --- |
| Lane line | OSM ways reversed, 296 m modelled | MAP |
| Width | 7.3 m (trunk); the mouth widened to 10 m to 20 m out, back to 7.3 m at 30 m | MAP footways 20 m apart at the course and 14 m apart 26 m out; SEEN 2022 3,153.2-3,155.4 s; widths ESTIMATED |
| Level | 130.22 m at the course edge, 127.76 m at 60 m (2.5 m down, the lane falls away west) | hold 20 m, then the ground no steeper than 6 % (ESTIMATED; SEEN level mouth then falling) |
| Corners | 9 m both sides (fillets 14.7 m and 19.4 m along the course) | MAP footway corners; SEEN; radii ESTIMATED |
| Kerbs, footways | kerbs 60 m out, 1.8 m footways both sides | MAP sidewalks; SEEN the footway round the shelter's corner; widths ESTIMATED |
| Give-way line | 5.0 m along the lane (1.3 m beyond the course's edge), across the outgoing half; no triangle | SEEN 2022 3,155.4 s; MAP give-way node at 3.9 m |
| Refuge island | kerbed, paved, 0.12 m kerb, 1.4 x 3.5 m, 8.0-11.5 m along; a lit yellow keep-left bollard at its nose; kept on race day (off the course) | MAP crossing:island 9.7 m along; SEEN 2022 3,154.5-3,155.4 s; size ESTIMATED |
| Lamp column | north side, 16 m along | SEEN 2022 3,153.2-3,154.5 s; place ESTIMATED |
| Rule boundaries | none (`side_boundaries: none`): no wall returns at the corners | SEEN footways and grass at the mouth |
| Mouth | `mouth_rows: layout` (the rule bellmouth not also marked) | |

## Around it (lap stations; switch `scenery.cronk_ny_mona_layout` unless named)

| Item | Where | Source |
| --- | --- | --- |
| Grass verges round the mouth (no hedge bank) | 58,330-58,380 R | SEEN 2022 3,153.2-3,156.4 s (`survey_edge_fixes`) |
| Low dark stone wall behind the verge, under the conifer clump | 58,380-58,396 R | SEEN 2022 3,156.4-3,157.0 s; height ESTIMATED |
| Clipped hedge behind the footway, bungalows behind | 58,396-58,470 R | SEEN 2022 3,157.6-3,158.9 s, 2023 at its "58,470" |
| The 2023 row's late mouth not cut (no gap, no piers) | 58,442 R | `survey_opening_drops` (now takes a switch) |
| The misplaced shelter not drawn | 58,455-58,485 R | `log_skip_rows` (now take a switch) |
| White bungalows, grey roofs | 58,370-58,470 R | a forms_v031 range (`as_bungalow`) and types at 58,429 and 58,445 R |
| Course paint (rows `[Cronk-ny-Mona 0.40]`; the 2023 rows they replace `[before Cronk-ny-Mona 0.40]`) | 58,251-58,500 | SEEN 2022 3,148.7-3,164.0 s; switch `markings.cronk_ny_mona_040` |

## Checks (section build 57.70-59.10 km, map stations; "before" = the same code with nothing of this)

| Check | Before | After |
| --- | --- | --- |
| `tools/view_budget.py`, per 180-degree view, max | 293 objects, 330,388 triangles | 298 objects, 320,582 triangles |
| whole section | 497 objects, 473,443 triangles | 493 objects, 460,610 triangles |
| `tools/pad_on_road.py` (pad pieces proud inside the carriageway) | 0 | 0 |
| `tools/walls_on_pad.py` 58,250-58,550 | 1 house (3 pieces) on tarmac at 58,324-58,332 L | the same, not this layout's (below) |
| `tools/feet_on_pad.py` 58,300-58,500 | nothing on a pad here | keep-left bollard +0.05 m; lamp column: its arm over the pad, one foot cell -0.20 m |

The check tools read a lap's `track_s*.obj`/`scenery_s*.obj`: for a section, copy `track.obj` and `scenery.obj` under those
names into a scratch folder with `centreline.csv`. Renders beside the film frames: `work/cronk_ny_mona_t081`
(`before_*.png`, `final_*.png`; map 58,336, 58,358, 58,371, 58,434), private. In a section build the survey's paint and
edges sit 5.8 m early against the layout (lap stations read as map stations).

## Open

- Chris's drive (not yet in a lap build).
- The shelter is the map's building drawn as a flat-roofed stone outbuilding, about 3 m high and closed; the film's is a
  stone shelter with a dark hipped roof, open to the lane. The give-way sign on the north corner (SEEN, seen from behind)
  is not drawn: the layouts have no sign furniture and the hand sign rows face along the course.
- The cream two-storey house with a gable chimney behind the conifers (SEEN 3,155.9-3,156.4 s) is the rule's grey
  pebble-dash 58,413 R, which the house types do not reach; the conifer clump itself is not drawn as such.
- The left side is unchanged: the lay-by with its broken edge line 58,330-58,400 L, the drive with the ball-finial pier at
  about 58,415 L (car2022), and the 2023 rows there (two-storey houses at 58,377 and 58,393 L, the drive at 58,393 L), which
  run 50 m late like the right's. The cream conservatory house at 58,322 L stands partly on the map driveway's tarmac
  (walls_on_pad; before this work too).
- The 2023 rows from 58,250 to 58,520 as a whole: a re-anchor of the 2023 film here (`data/film_anchors.csv`) would place
  them all right; done here only for what this junction needed.
