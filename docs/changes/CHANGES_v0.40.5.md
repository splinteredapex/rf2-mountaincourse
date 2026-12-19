# 0.40.5: fix-only rebuild of 0.40.4 (Governor's roundabout's arms, the hedges' road face, Bray Hill's garden walls at the mouths, the Milntown board)

Built 19 Dec 2026 (08:12 to 09:11, checks to 09:21) from `staging-0.40` at `a3431c1`. **Not exported, not installed:**
ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.4 (`docs/changes/CHANGES_v0.40.4.md`;
0.40.0's notes hold Chris's 33 points) plus the changes below, each behind its own switch. The road, its paint and the
collision settings are unchanged. It does **not** hold Milntown's gate and apron, the pavements from the film or
Glencrutchery Road at Governor's: those were merged after it started and come in 0.40.6.

## What changed since 0.40.4

- **Governor's roundabout as a layout, first part** (T-071): the ring as its own pad at the landmark's centre, the
  A18's entry and Governor's Road's divided entry with its grass splitter, one-way arms, broken edge lines. Switch
  `scenery.governors_roundabout_layout` (false = 0.40.4). ESTIMATED: widths and the marks' patterns.
- **The hedges' road face** (T-091, second part): the face and road-side crown of a film-styled hedge are shaded as leaf
  masses (one normal per point, lit from above), the foot darker, the leaves drawn smaller; same triangles, no alpha,
  collision unchanged. Switch `scenery.hedges_r4.bush_form` (false = the face as 0.40.4).
- **Bray Hill's garden walls stop at the side roads** (T-099, second part): the front-garden walls and hedges at
  563-737 m ran across High View Road (565 R), Inner Circle (672 R) and Hildesley Road (737 L). They now end at each
  mouth. Switch `scenery.garden_walls_stop_at_mouths` (false = 0.40.4).
- **A board at the Glen Auldyn Road corner** (T-047, first part): "MILNTOWN / ESTATE AND GARDENS" with a
  no-through-road plate at 36,899-36,905 R, as the films show at that corner. Switch `scenery.milntown_entrance`
  (false = none). The estate's real gate is at 37,176 R and comes in 0.40.6.

## Checks against 0.40.4 (`tools/build_compare.py`; logs `out/logs/build_v0.40.5/`)

| | 0.40.4 | 0.40.5 |
| --- | --- | --- |
| Worst view (2,250 m), triangles / objects | 1,016,347 / 726 | 1,025,877 / 726 |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Collision, triangles / objects / without outline | 219,842 / 595 / 0 | 219,321 / 595 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.25 / 9.95 / 14.50 / 12.97 / 17.52 | the same |
| Edges standing on side-road tarmac, objects | 107 | 102 (0 new, 5 gone) |
| Piers / film piers / not joined to a wall | 283 / 21 / 1 | the same (19,995 L, T-094) |
| Film check, agreement | 97.25 % | 97.23 % |
| Film check, height misses | 14 | 20 |
| Film coverage of the edge, left / right | 82.2 % / 78.4 % film, no bare run over 100 m | the same |

**The three marked lines, each traced:**

- **Two film rows left "agree": 560 R and 670 R.** Both lie in the mouths of High View Road (565) and Inner Circle
  (672): the garden wall now stops there, as intended, and the film row (the wall beside the mouth, logged every 10 m)
  finds the next wall 6 m back. Accepted: the rows sit in an opening (noted on T-069).
- **Height misses 14 to 20.** All six new ones are hedge banks that were already 0.5-0.6 m over the film's stated height
  and rose by 0.04-0.25 m with the new road face (1,820 L, 2,920 L, 2,980 L, 3,900 L, 36,660 R, 59,990 R), crossing the
  0.6 m mark. Not wanted: the new face should not raise a top (T-091).
- **Agreement 97.25 to 97.23 %:** the two rows above.

**Gone from side-road tarmac** (all intended): Bray Hill's garden hedge and walls at 563-737 R and 735-737 L
(`Hedges_003`, three `Walls_003` objects) and a brick wall at 38,416 R.

**Open from the checks and renders** (`work/review_builds/v0.40.5/`, private):

- Governor's, 59,845: the ring's pillar (`Furniture_240`) reads 4.6 m above the pad under it in `feet_on_pad`; in the
  renders at 59,825 and 59,850 it stands on its island and nothing floats. To explain before export (T-071).
- Governor's, 59,842-59,853 L: a stone wall has 24 vertices on the ring's tarmac (as 0.40.4); the faceted planting lump
  on the island is unchanged (T-102).
- From 59,825 the sea shows as a blue band beyond the roundabout, where the films show trees and houses (T-064).
- 18,500 R: the hedge face is smoother, its skyline is still a straight line, and one flat grey-green panel shows low in
  the hedge (T-091).
- Worst view +9,530 triangles at 2,250 m (0.9 %), from Bray Hill's wall ends; inside the 1.5 M budget.

## What to check in the game (when a later build is exported)

Governor's roundabout from the Nook: the ring, the two entries, the splitter. Hedge faces in sunlight on the narrow
roads (9,590, 18,500, 33,300). Bray Hill's side roads open at 565, 672 and 737 m. The board at the Glen Auldyn Road
corner. fps at 2.0-2.5 km, with Shadows at the usual setting and on Low.
