# Corner planting (T-102, 19 Dec 2026)

Review of 0.40.4, finding 3: two shapes that would embarrass the track. One was a faceted "gem" shrub on open lawn at
Cronk-ny-Mona (58,335 L). The other was one dark faceted mass on Governor's Bridge island (59,840). This page records
what drew them, what the films show, and what is drawn now.

- Switch: `config/course.yaml` `scenery.corner_planting_t102` (on). `false` gives exactly lap 0.40.10. Section builds
  with it off are byte-identical to HEAD; only `build_info.yaml`'s `git_dirty` differs.
- Code: `pipeline/corner_planting.py`. The other changes are one call each: `hedges_r2._dome` delegates to it (an
  edge-lane file, one guarded line), and `landmarks.py` dispatches the two new landmark types.
- Data: two entries at the end of `config/landmarks.yaml`, both placed by map point (EPSG:27700), not by station. A
  section runs on map stations 2-6 m off the lap's, so a key by station would hit in one build and miss in the other.
- Tests: `tests/test_t102_corner_planting.py`.

## What drew the lumps

| Place | Lap 0.40.9 object | Drawn by | Cause |
| --- | --- | --- | --- |
| Cronk-ny-Mona 58,342-58,345 L | `Shrubs_234_hedge`, two pieces of 42 vertices | `hedges_r2.garden_shrubs` -> `_dome` | The dome is six sides, two rings and a pointed apex. `("Shrubs", "hedge")` has no smooth class in `normals.py`, so it is lit facet by facet |
| Governor's hairpin nose, 59,835 R, 7.3 m | `Hedges_240_hedge` 3.5 x 3.3 x 3.0 m, with its `hedge_edge` and `NearTufts` fringe | the survey's right-hand hedge bank 59,669-59,864 R (2023) | A remnant 3.5 m long stands on its own on the hairpin's inside, 1.5 m behind the boards. The bank before it ends at 59,820 |
| Governor's, "blue board on end" (T-105) | `RaceDay_240_race_pad`, 0.4 m round, 1.25 m high, 5.4 m from the pillar | `dressing.film_padding` (2023 row "blue sheeted pad at wall end beside white pillar", 59,869 R) | Drawn as a pole sleeve standing alone on the lawn, because there is no wall end at that spot in the model. In a section, the pillar island's own clearing (`road.islands` `clear_kinds`, 2.5 m) takes it, so only the lap showed it |

The same primitive, lap-wide: **2,895 domes** (52,110 triangles, every `Shrubs_*_hedge` object in lap 0.40.9). All but
about 28 come from the garden-shrub rule. Those 28 are the Nook island's T-066 planting: 43 shrubs in the section, about
two thirds of them domes (ESTIMATED from its flower_share).
The ten nearest the road (lap stations, metres beyond the edge): 59,793 L 0.9; 59,801 L 0.9; 59,796 L 1.0;
59,812 L 1.2; 59,807 L 1.2; 54,632 R 1.2; 59,815 L 1.3; 59,794 L 1.3; 12,205 L 1.4; 59,802 L 1.5. Eight of them are the
Nook island's planting before Governor's.

## What the films show (SEEN)

- **Governor's nose**: 2023 onboard 1,240.0-1,242.4 s and Harrison 2025 1,028.3-1,029.9 s. The Arai boards run along
  the in-leg's kerb to the nose. On the nose stand the round whitewashed pillar on its black-and-white kerb, a low white
  wall stub and a big blue padded block with Arai print that wraps the wall end and faces the riders. Behind them are
  the marshals' paving and the trees. There is no hedge or shrub mass on the nose. The planted island before the
  roundabout (pink-flowering rhododendrons, 2023 1,238.8 s) is the Nook island on the other side (59,797-59,840 L),
  drawn by T-066.
- **Cronk-ny-Mona left**: 2023 onboard 1,196.4-1,197.4 s and 2022 car film 3,152.0-3,154.0 s. A rubble wall at the
  footway, with a row of tall clipped (cloud-pruned) conifers on the lawn just behind it and the house beyond. The 2022
  film shows the same wall with dark clipped conifers and hedge behind.

## What is drawn now

1. **Every clipped shrub** (`corner_planting.clipped_shrub`, replacing the dome lap-wide): eight sides, a foot, a full
   belly and a rounded shoulder closing on a low crown, with no apex. Every corner carries the generator's own
   ellipsoid normal, so the shrub is lit as one volume. The foot is shaded and the crown is lighter. It draws exactly
   the old dome's random numbers, so nothing else moves. 40 triangles against 18. Opaque, so there is no leaf cost.
2. **Governor's nose** (`corner_nose`):
   - A 3.5 m clear round the hedge remnant (Hedges, Shrubs, NearTufts). The bank before 59,822, where the boards begin,
     is untouched.
   - A blue padded block, 2.0 x 0.8 x 1.2 m in `board_blue`, on the out-leg's kerb 4.2 m past the pillar.
   - film_padding's `race_pad` within 4 m of the block is left out.

   ESTIMATED: the block's place and size. The film has it right against the pillar, but `road.islands` clears RaceDay
   within 2.5 m of the pillar (road lane), so it stands further off.

   **T-105 slice 3 (19 Dec), in `config/landmarks.yaml`, each with its own `enabled`:** SEEN 2023 onboard
   1,241.8-1,242.4 s and Harrison 2025 1,028.3 s.
   - `pillar.rubble`: the pillar is a round drum of whitewashed rubble (`landmarks._rubble_pillar`: 24 sides, lumps,
     batter, rolled arris, normals per corner, `wall_mtn_white`). It replaces 0.40.11's 16-sided `bld_render` drum,
     which was lit flat facet by facet and read as a square block. About 144 faces.
   - `pad3`: the block is now a 2.0 x 0.9 x 1.2 m padded block with rolled top edges (`_soft_block`, about 44
     triangles). It carries the white oval and ARAI in our own lettering (`_block_print`) on the face toward the
     riders. It stands west of the pillar with its face 3.0 m from the pillar's centre, 1.8 m clear of the drum. That is
     as near as the island's clearing allows: radius 1.5 + 1.0 margin = 2.5 m, and the print must stay outside it too.
     It replaces `pad`.
   - `stub`: a low rubble wall stub (1.0-0.85 m high) between the drum and the block, kind Walls.
   - **Moving the block against the pillar** needs one of two things from the road lane: cut `road.islands`
     Governor's `clear_margin_m` from 1.0 to 0.3 (the clearing then reaches 1.8 m, just past the drum), or a keep list
     for the block's materials (`board_blue` and the ink) like `island_bales`. Either change is the road lane's to make.
3. **Cronk-ny-Mona** (`clipped_row`, form `tall`): five clipped conifers 2.5-3.4 m high, 1.3-1.8 m behind the wall's
   back face at lap 58,341-58,361 L, in a sunlit yellow-green. Each has twelve sides and five rings (108 triangles).
   ESTIMATED: the count, places, sizes and shade.

## Cost

| Measure | Before | After |
| --- | --- | --- |
| Section cp_g (map 59.3-60.3 km), scenery | 247 objects, 469,778 triangles | 247, 474,274 (+4,496: 204 domes x 22) |
| Section cp_c (map 57.9-58.8 km), scenery | 215 objects, 233,863 triangles | 215, 235,679 (+1,816) |
| `alpha_cost.py` cp_g, map 59,706 (lap 59,700) | 46 objects, 213,508 triangles, alpha 16.517 | 46, 217,996, **16.517** |
| `alpha_cost.py` lap 0.40.9 s12-s13 at 59,700, with the clears applied offline | 55 objects, 164,626 triangles, alpha 17.493 | 55, 164,538, **17.493** |
| `alpha_cost.py` lap at 59,840, the same | alpha 16.728 | **16.619** |

Lap-wide the change is about +63,700 triangles (2,895 x 22) plus 540 for the row. The busiest forward view is lap
38,340, with 358 domes within the Shrubs draw distance (450 m): about +7,900 triangles, 0.5 % of the 1.5 M budget. At
59,700 it is about +2,600. RaceSurface and all course paint (`track.obj`) are byte-identical, switch on against off.

## Not done, and what only the lap can show

- In this section the hairpin's right side has no approach boards, no lone hedge piece and no free-standing pad. Only
  the lap shows the clear working. Offline, the lap 0.40.9 OBJ with the two clears applied loses the lump and the blue
  upright, and nothing else (`work/corner_planting/sheet_governors_t102.jpg`).
- The pad block's print and the wall stub: drawn in T-105 slice 3 (above). The gap at Cronk-ny-Mona's wall at
  58,320-58,340 L (edge lane) is not drawn.
- The garden shrubs are still one opaque mass each: rounder, but not leafy at the edge. A ragged outline would need
  cards (alpha), which this task did not add.

## Governor's, T-105 slice 4 (19 Dec 2026)

Switches: `config/landmarks.yaml` "Governor's Bridge hairpin nose (T-102)" `slice4`, the landmark "Governor's Bridge nose,
kept clear of trees (T-105 slice 4)", `corner_planting_t105_4.large_round`, and the closure's `on_pads_t105_4`; in
`config/dressing.yaml` `race_day.slice4` (`clips`, `sentry_box`, `barrier_keepout`). Each false = lap 0.40.15.
- **The block against the pillar.** `pad3` is centred 2.2 m from the pillar's centre toward compass 345, heading 105,
  the stub following it (SEEN 2023 onboard 1,241.8-1,242.8 s: drum, short white stub, then the blue ARAI block with
  the rubble wall rising behind; 2022 car film 3,245.5-3,246.5 s; offsets ESTIMATED).
- **The trunk in the block's footprint** (a canopy or survey tree of the edge lane, 1.2-1.5 m from the pillar) is
  cleared by a 3 m circle (`type: clear`, `circle`) round the nose: 108 bark faces within 0.94 m before, none after.
- **The gem-cut shrubs.** The Nook island's planting (`data/junction_layouts.yaml`, drawn by `clipped_shrub`) is drawn
  as loose mounds where r >= 0.7 m, 16 sides and six rings (176 triangles a shrub against 40), only within 70 m of the
  pillar (`within`): lap-wide it cost +28,700 triangles in the St Ninian's section alone. SEEN 2023 1,238.0-1,238.5 s:
  loose rhododendron and azalea mounds; the form is ESTIMATED.
- **The air fence along the island** (the 2025 row 59,797-59,895 L) is clipped: the 2023 onboard shows the island bare
  behind its kerb (1,237.0-1,242.8 s). That fence was the one lap 0.40.14 showed holed (the island's shrubs stood up to
  1.0 m inside it, measured on the g section build); see `docs/race-dressing.md` "Slice 4" for the keep-out that stops the fault elsewhere.
- **The closure** (board and cones at 59,836 L) stands on the A18's pad height.
- **The sentry box** at 59,806 L: `street_furniture.sentry_box_v2` (boarded sides with a window, low boarded front and
  ledge, felt roof with a fascia, about 330 triangles; SEEN 2023 1,237.0-1,237.5 s).
- **Not moved: the ring's north-east wall** (239,015-239,024 E, 477,935-477,943 N) is the edge lane's rubble wall. The
  2022 car film 3,252.5-3,253.5 s shows a paved footway about 1.5-2 m wide (ESTIMATED) between the ring's kerb and a
  continuous low rubble wall round the north-east. Brief for the edge lane in the slice 4 hand-over.
