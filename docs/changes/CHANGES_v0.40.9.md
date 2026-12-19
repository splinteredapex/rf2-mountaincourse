# 0.40.9: patch on 0.40.8 (pavements from three witnesses, race-week dressing second slice, objects off side roads)

Built 19 Dec 2026 (13:43 to 14:41, checks and renders to 14:50) from `staging-0.40` at `5b8c462`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.8
(`docs/changes/CHANGES_v0.40.8.md`) plus the three changes below, each behind its own switches. The road's line,
heights, width, camber, surface and paint are unchanged. It does **not** hold the film-anchor correction (T-108, merged
14:39): that is built alone as 0.40.10.

## What changed since 0.40.8

- **Pavements from three witnesses** (T-011 part 3; Chris: pavements "rendering as flat green patches"; and, 19 Dec
  14:00, "Keep the narrow kerbed strip as a footway"): the two-film survey, the April 2025 360-degree lap and the map's
  own `sidewalk` tags vote on each stretch and side. Pavement drawn 25.4 km to **38.05 km of side** (left 16.9 km,
  right 21.1 km). Of that, the country's 1.0-1.3 m kerbed tarmac strip is 3.5 km left and 8.8 km right
  (`contested_strip`). No wall is pushed back: a new footway is narrowed to stand before the surveyed wall.
  Switches `scenery.pavements_film.witnesses`, `contested_strip`, `narrow_strips` (all false = 0.40.8).
- **Race-week dressing, second slice** (T-105): bales matte and on end; water-filled blocks at the Bungalow, Keppel
  and the Mountain Mile; METZELER lettering at the Raven; the Gooseneck's row as wrapped bales; rows from the 2025
  Mountain film; Crosby's barriers across the two mouths only. Race-week objects 614 to 661; by material none is a
  person, vehicle, tent, toilet, flag or bunting. Switches in `config/dressing.yaml` `race_day.models` and
  `mouth_fixes.t105_2` (false = 0.40.8); the bale wrap's matte finish in `config/materials.yaml` is not switchable.
- **Objects off side-road tarmac** (T-094): Ballaugh Bridge's left railing ends where Station Road opens and the right
  one turns into Glen Road; Kirk Michael's bridge parapet 21,939-21,945 R; the Parliament Square corner house squared
  only to 38,230 L; the start straight's tower moved to station 10 R (ESTIMATED to 20 m).
  Switch `scenery.objects_off_roads_t094` (false = 0.40.8).

## Checks against 0.40.8 (`tools/build_compare.py`; logs `out/logs/build_v0.40.9/`)

| | 0.40.8 | 0.40.9 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,026,309 / 731 | 1,028,613 / 730 |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Scenery objects / race-week objects | 12,630 / 614 | 12,690 / 661 |
| Collision, triangles / objects / without outline | 218,091 / 613 / 0 | 220,765 / 621 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.26 / 9.92 / 14.28 / 12.98 / 17.52 | 10.27 / 9.91 / 14.27 / 12.98 / 17.51 |
| Edges standing on side-road tarmac, objects | 76 | 69 (0 new, 7 rows gone) |
| Piers / film piers / not joined to a wall | 279 / 23 / 1 | 284 / 23 / 1 (19,995 L) |
| Speed-sign pairs not level (over 0.05 m) | 1 | 2 |
| Film check, agreement | 97.15 % | 97.16 % (2 fixed, 1 left agree) |
| Film check, height misses / runs of 30 m not agreeing | 21 / 20 | 21 / 20 |
| Pavement, km of side | 25.4 | 38.05 |
| Film coverage of the edge, left / right | 82.2 % / 78.4 % film, no bare run over 100 m | the same |

**The marked lines, each traced:**

- **Speed-sign pairs not level 1 to 2 (a fault, fixed for 0.40.10):** the 50 pair leaving Crosby (8,796 L / 8,799 R)
  stands 0.20 m out of level. Cause: the right sign now stands over a new footway (2.1 m headroom), so levelling the
  pair would lift the left plate 0.83 m over its verge height, past the rule's 0.8 m limit
  (`config/signs.yaml` `pair_level.max_raise_m`), and the rule fell back to "each on its own edge". The limit is raised
  to 1.0 m for 0.40.10, which also levels the Ballacraine pair (12,199 / 12,209, 0.22 m, the one left since T-075).
  Elsewhere the new footways raised eight sign pairs from 1.5 to 2.1 m together, as the rule intends; the pair at
  12,308 came down to 1.5 m where the films remove a footway.
- **One station-side left "agree": 27,510 L.** Ballaugh Bridge's left railing now ends at 27,505 (T-094); the film row
  in this cell reads white railings. The session placed the end from the 2023 frame at 564.65 s, good to 3-4 m. The
  rubble wall beyond is still on Station Road's tarmac (`Walls_111_stone_wall`, 27,507-27,508 L, edge lane).
- **Piers 279 to 284, all joined to a wall:** 21,938 R and 21,946 R are the shortened Kirk Michael parapet's ends
  (T-094); 16,340 R, 24,344 R and 37,474 R are wall ends where a new footway starts.

**Proofs asked of this lap:** `ground_strip_witnesses` is in `build_info.yaml`; no agreeing film row was lost because a
wall moved; no side-road row at 21,947-21,950 R, 38,229-38,238 L or the start tower's 60,782-60,789 R, and at Ballaugh
only the rubble wall above; none new.

**Seen in renders** (`work/review_builds/v0.40.9/`, private): 26,750 L, a narrow grey kerbed strip behind the painted
kerb where 0.40.8 had grass; the Bungalow, a run of blue blocks to the first building.

**Open:** **a blue board on end still stands on Governor's island** (`RaceDay_240_board_blue`; slice 2 removed it in
its section build but not on the lap; T-105). Footways narrowed to 0.85 m before a set-back wall where the films show
about 1.5 m (Kirk Michael 22,800-22,890 R); 1.6 km with no room before a hedge, not drawn.

## What to check in the game (when a later build is exported)

Pavements: the right side from Ballacraine to Barregarrow and the left from Ballaugh to Ramsey should show a narrow
grey kerbed strip; say where a footway is drawn that is not there in life. Dressing: bale look (matte, on end), the
Bungalow's blue run, which pieces are too crude to keep. Ballaugh Bridge's right railing turning into Glen Road.
