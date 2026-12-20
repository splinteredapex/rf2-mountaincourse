# 0.40.13: patch on 0.40.12 (far houses, film anchors slice 2, hedge bush shapes, the Bungalow's paint)

Built 19 Dec 2026 (18:56 to 19:56, checks and renders to 20:08) from `staging-0.40` at `6f48f56`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.12
(`docs/changes/CHANGES_v0.40.12.md`) plus the four changes below, each behind its own switches. The road's line,
heights, width, camber and surface are unchanged; the only new paint is the Bungalow's, with its reason in
`docs/windows-findings.md` (19 Dec, 18:24). It does **not** hold dressing slice 3 (with Milntown's fix) or the Bungalow
as a junction (merged 19:13 and 19:54): those are built as 0.40.14. **Glen Auldyn Road's mouth at Milntown is still
walled across in this build** (36,870-36,892 R).

## What changed since 0.40.12

- **Far houses** (T-064 follow-up; Chris: buildings "floating on water" from Kate's): 18 far ground pieces drawn out to
  3.2-4.45 km (`far_view.ground_reach.pieces` in `config/track.yaml`; **takes effect only in the exported game files**)
  and far house walls reach the drawn ground (`horizon.building_foot`). false on both = 0.40.12.
- **Film anchors, slice 2** (T-108): five more twice-read anchors (Glen Auldyn mouth, Jubilee Oak, a car-film point at
  29,568, Ballaugh's farm track, Hillberry Green), and the film rows' ends read again at 15 mouths and 6 clusters.
  `python tools/film_rekey.py undo` restores the rows.
- **Hedge bush shapes** (T-091 fifth part; Chris: "Go ahead with the hedge bush shapes"): the road face of an uncut
  hedge is a row of bushes 2-4 m wide, the joins drawn in 0.35-0.6 m at the top, each bush lit on one side.
  `scenery.hedges_r4.bush_shapes` (false = the face of 0.40.12).
- **The Bungalow's paint** (T-104): the double white over the tram crossing 49,610-49,671 (was 49,600-49,649), stop
  lines at 49,622 and 49,667, the edge lines as the films show them, and the rails as flush dark lines.
  `markings.bungalow_paint_t104`, `markings.tram_rail_grooves_t104` (false = 0.40.12).

## Checks against 0.40.12 (`tools/build_compare.py`; logs `out/logs/build_v0.40.13/`)

| | 0.40.12 | 0.40.13 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,030,799 / 734 | 1,032,005 / 733 |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Scenery objects | 12,691 | 12,691 |
| Hedge triangles, lap (near / far) | 476,372 / 128,188 | 582,168 / 128,188 (+22.2 % near) |
| Collision, triangles / objects / without outline | 221,096 / 620 / 0 | 218,028 / 620 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.66 / 9.70 / 14.50 / 13.03 / 17.38 | 10.65 / 9.70 / 14.50 / 13.03 / 17.33 |
| Edges standing on side-road tarmac, objects | 65 | 65 (0 new, 0 gone) |
| Piers / film piers / not joined to a wall | 284 / 24 / 1 (28,706 R) | 276 / 23 / 1 (30,477 R) |
| Gates | 55 | 54 |
| Speed-sign pairs not level | 0 | 0 |
| Film check, all 12,150 station-sides | 97.19 % | 97.24 % |
| Film check, height misses / runs of 30 m not agreeing | 24 / 22 | 21 / 20 |
| Pop-in, triangles switching in (p95) | 1,592 | 1,592 |

**The marked lines, each traced** (pier and gate lists of both laps compared, `tools/lone_piers.py --all`):

- **Piers 284 to 276, film piers 24 to 23, gates 55 to 54:** every pier and gate that moved or went lies in
  28,100-29,520 m, the stretch the two new anchors at 28,581 and 29,568 re-placed. Moved with their rows: the pair at
  28,137/28,141 L (now 28,124/28,130), the gate at 28,423 L (now 28,409). Gone: the gate and its piers at
  28,330-28,334 R, piers at 28,317 R, 28,578 L and 29,520 L, and the lone pair at 28,702/28,706 R (the fault of
  0.40.10, as meant). **Not yet checked against the films: the gate at 28,332 R and the three single piers** (T-108).
- **One station-side left "agree" like for like, six in all** (`out/film_check/v0.40.13/regressions.csv`): five are film
  rows that moved onto cells built as before (3,860 R, 4,250 L, 28,570 L, 29,450 L) or took their hedge with them
  (4,290 R). **One is a fault: the low rendered garden wall at 30,460 R is no longer built, and its pier pair at
  30,477 R now stands alone.** With the filling-station fence at 4,250 L it goes to T-108's next slice.
- **Collision triangles down 3,068:** the bush shapes draw every face point in, never out, so the hedge outlines are
  smaller (as their section proofs showed).

**Proofs asked of this lap:** near hedge triangles 582,168 against about 581,000 forecast, far 128,188; worst view
1,032,005 (forecast about 1,034,000); alpha unchanged; height misses down, not up; hedge rows of `walls_on_pad` the
same but one row two vertices smaller; no "named pieces not in this build" warning; 14 `signal_stop_line` items in
`road_paint_items.csv`. `feet_on_pad`: three barrier rows changed length with their film rows (29,010, 38,548-38,749,
and the avenue barriers now 59,845-59,999), none proud.

**Seen in renders** (`work/review_builds/v0.40.13/`, private):
- 33,300 and 59,480: the hedges' upper faces are rows of rounded bushes; the lower face shows upright dark joins that
  read as panels close up. To judge in the game: bushes, or blocks?
- 49,634: the double white runs over the crossing. The rails' dark lines do not show at this distance.
- 58,250: far houses stand on drawn ground; some far boxes are still plain grey.
- The Nook at 59,480 and 59,530 beside lap 0.40.11 (`work/review_builds/nook/cmp13_*.png`): nothing has moved but the
  hedges' faces, so the 17 m move of the Harrison rows changed nothing a driver sees there.
- 36,862: Milntown's mouth still walled, as expected.

## What to check in the game (when a later build is exported)

Hedges at 18,450 R, 33,300 R and 3,137 at speed: rows of bushes, or stone blocks, and are the joins too dark? The
Bungalow: the double white and both stop lines. From Cronk-ny-Mona (58,250): the ground under the far houses, and
whether a darker unhazed band shows.
