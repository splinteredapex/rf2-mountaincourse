# 0.40.3: fix-only rebuild of 0.40.2 (buildings, Braddan Bridge's left side, the single speed signs)

Built 19 Dec 2026 (05:49 to 06:48) from `staging-0.40` at `ce7275a`. **Not exported, not installed:** ModDev still
holds 0.39.1. Nothing here has been seen in the game. It is 0.40.2 (`docs/changes/CHANGES_v0.40.2.md`; 0.40.0's notes
hold Chris's 33 points) plus the fixes below, each behind its own switch. The road, its paint and the collision
settings are unchanged.

## What changed since 0.40.2

- **Frame rate at Braddan, 2.0-2.5 km** (found in the checks of 0.40.2): with the access road's ribbon gone, the woods
  had been planted over its 840 m line, and the leaf cost in the lap's slowest stretch rose 10-22 %. The road is real,
  only lower than the course, so its line is now kept clear of planting, as while the ribbon was drawn. Switch
  `scenery.dropped_road_keep_clear` (false = trees on its line, as 0.40.2).
- **Ramsey Grammar School, 37,700** ("Ramsey school is underdeveloped"; T-094): the long range is one tall storey with
  a low set-back upper floor in mauve-brown brick, not a bright red block; the hall has its dark gate piers; the corner
  is a low stone wall and a hedge (the white rubble wall there came from a 2023 survey row about 40 m late). Switch
  `scenery.ramsey_school_r3` (false = 0.40.2).
- **The Black Dub, 14,500 R** ("Still no branding at Black Dub building"; T-094): the grey sheeted block with its
  "theblackdub" board stands on the map's outline; the tall dark stand is redrawn as the 2023 film's low timber terrace.
  Switch `scenery.black_dub_sheeted` (false = 0.40.2).
- **The Crosby, 7,650 R** ("Crosby pub needs building properly"; T-094): no rubble stubs at the side road's corners;
  the grey palisade starts at 7,676, off the side road's tarmac. Switch `scenery.crosby_corner_r3` (false = 0.40.2).
- **Braddan Bridge, left side** (T-097): past the Metzeler hoarding the left is a white steel railing with hooped tops
  on a low parapet (2,643-2,663 L), then the stone parapet. SEEN 2023 onboard 77.2-78.6 s. ESTIMATED: the ends (+-3 m)
  and every size. Switch `scenery.braddan_left_railing` (false = the 1 m stone parapet all the way, as 0.40.2).
- **Speed signs standing alone** ("Some isolated speed limit signs"; T-095): each of the eight was checked on both
  sides in two films. The Ballaugh 30 pair was split by 50 m: the right sign now stands opposite the left (27,190).
  The Glen Helen sign at 15,190 L reads 50, not 40. The other six stand alone in the films too (repeaters inside a
  zone, the school's part-time 20, two 30s in Ramsey); the check now lists them as "single (film)". Switch
  `sign_audit.overlay_t095` in `config/signs.yaml` (false = 0.40.2's signs).
- **Stray piers** ("Random stone wall columns at side road entrances"; T-094): the last two that stood alone (19,995 L,
  38,859 L) stood because their wall was cut back at a lane's mouth after the pier was placed. Now, after every wall is
  drawn, a pier with no wall within reach is taken out. A rule's pier also stands at most 0.3 m above the wall it ends
  (ESTIMATED; it lowers such piers lap-wide). Switches `scenery.piers_gates.final_check` and `pier_over_wall_m`
  (false / null = 0.40.2).
- **Behind the Swan, Parliament Square, 38,200 R** (T-094): the pale curved roof the review could not name was the
  map's open roof (a canopy) drawn as a solid cream range. SEEN 2023 onboard 777.5 s: a tree and garden there. Not
  drawn now. Switch `scenery.swan_canopy_omit` (false = 0.40.2).
- **Hedge on the roundabout's tarmac at Governor's Bridge, 59,845 L** (T-098): a mapped hedge crossed the roundabout's
  pad. A hedge's line is now cut where it crosses junction tarmac more than 4 m back from the course. SEEN 2023 onboard
  1240.5-1242.0 s: open tarmac to the boards and the low wall. Switch `scenery.hedges_r4.mouth_cut` (false = 0.40.2).
  The two other places the check listed (Greeba, Kerrowmoar) were faults of the section builds, not of the lap.

## Checks

All run on the lap; logs `out/logs/build_v0.40.3/`.

| Check | 0.40.2 | 0.40.3 |
| --- | --- | --- |
| Tests | 686 | 710 at the build's commit |
| Worst view, Full (2,250 m) | 1,031,127 triangles / 726 objects | 1,018,963 / 726 |
| Leaf cost (`alpha_cost.py`) at 2,000 / 2,250 m | 11.30 / 12.12 | **10.25 / 9.95** (0.40.1: 10.25 / 9.96) |
| Leaf cost at 13,500 / 13,850 / 59,700 m | 14.50 / 12.97 / 17.53 | 14.50 / 12.97 / 17.52 |
| Textures | 651 DDS, 2,090.3 MB | same |
| Collision solids | 220,569 triangles, 595 objects, 0 without outline | 220,528, 595, 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Edges on tarmac (`walls_on_pad.py`) | 116 objects | 113: the Crosby's palisade (7,665 R) and the hedge, bank and verge on Governor's roundabout pad (59,845 L) gone |
| Speed signs | 23 pairs, 8 single | 24 pairs level to 0.00 m (one 0.22 m as before), 0 single faults, 6 single that the films show single |
| Piers | 286, 2 alone, 21 a film names | **264: 22 taken out, of which 21 were piers a film names (wrong); 19,995 L still alone** |
| Kerbs and pads on the road, barrier feet, marker posts, fences, release | | same |
| Pop-in walk | 1,732 triangles p95 | same; nearest switch-in 150 m |
| Film check, like for like | 97.22 % | 97.20 %, fixed 0, lost 2 (37,650 and 37,660 R: see Known faults) |

Stats: `dropped_roads_kept_clear_m` 840.6; `hedges_r4_mouth_cut_lines` 1 (12.8 m, Governor's only);
`landmark_outlines_omitted` 1; `speed_signs_single` 6, `speed_signs_single_seen` 6.

SEEN in lap renders (`work/review_v0.40.0/p3/`, private): the white hooped railing on Braddan Bridge's left after the
hoarding (2,652); a 30 on a yellow board on each side at Ballaugh, level (27,150); the 50 at Glen Helen (15,150); Ramsey
school's long low range in mauve-brown brick behind the boards and the hall's gate piers (37,650, 37,700); the Black
Dub's grey sheeted building with its board and the timber terrace (14,470, 14,500); the Crosby's corner without the
stubs (7,640); Parliament Square without the curved grey roof (38,180); open tarmac at Governor's roundabout (59,835).
The pier at 19,980 L stands at the lane's corner beside its low wall.

## Known faults

- **Gateposts the films name are missing (fixed for 0.40.4).** The new final check on piers took out 22, where 2 were
  meant: 21 of them stand at a hedge or alone because a film shows them so. 0.40.4 spares any pier a film names
  (`scenery.piers_gates.final_check_spares_film`). The pier at 19,995 L is still alone; 0.40.4 logs what holds each
  pier up (`piers_final_check.csv`) to find out why.
- **Ramsey school's corner, 37,650-37,660 R:** the film check lost two cells: the 2023 row has a white rendered wall
  with railings there, which the new corner (a low stone wall and a hedge) replaced on the reading that the row is
  about 40 m late. To settle against the 2022 car film (T-069).
- As 0.40.2's list. Still open: hedges read as hard faceted masses close up (T-091 part 1, after Chris's drive); the
  panels in tree crowns at 2.2-2.3 km (T-092; test with Shadows on Low); Braddan Bridge's left at 2,663-2,702 is still
  the 1 m parapet where the film shows a lower wall; the speed repeaters are drawn at the full terminal size and three
  plates under signs are not drawn; the "famous house" before Ramsey waits on Chris naming it.

## To check in the game

As 0.40.2's list of thirteen, and:
14. Ramsey school (37.65-37.75 km), the Black Dub (14.5 km) and the Crosby (7.65 km): do they read as the places?
15. Braddan Bridge: the white railing on the left after the hoarding.
16. Ballaugh (27.19 km): a 30 on each side, level. Glen Helen (15.19 km): a 50.
