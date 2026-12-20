# 0.40.20: patch on 0.40.19 (banks round 2, the rendered walls' weathering and painted trims, the far hillsides, timber fences from photographs)

Built 20 Dec 2026 (04:11 to 05:19, checks and renders to 05:32) from `staging-0.40` at `7ce1706`. **Not exported,
not installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.19
(`docs/changes/CHANGES_v0.40.19.md`) plus the changes below, each behind its own switches. The road's line, heights,
width, camber, surface and paint are unchanged. It does **not** hold the objects follow-ups, hedges round 5, the
buildings by rule or the K tree's field (merged 04:26 to 05:30): those are built as 0.40.21.

## What changed since 0.40.19

- **Banks, round 2** (T-013; `scenery.banks_r2`; `docs/scenery.md` "Banks round 2"): a cut bank's ends run out over
  15 m in place of a square wedge (`end_taper`); the crest wanders and the face swells a little (`face_shape`);
  rock blocks stand out of a cutting's outcrop band (`outcrop_blocks`, 34 on the lap, 408 triangles); the sod bank
  under a shaped hedge is set back 0.36 m (`hedge_bank_clear`, 32.7 km of hedge); **lap-wide, a wire fence has a post
  at each end of its wires and no posts in pairs** (`fence_ends`).
- **Buildings from photographs, round 2** (T-115): rendered walls carry tone drift, repair patches and rain runs at
  wall scale in the game's own albedo (`photo_walls_weather`; the game drew only a 4 m grain on them before);
  painted trims with grime and grain (`photo_trims`). +0 MB.
- **The far hillsides** (T-064): the moor's overlay as brightness only beyond the near ground (`moor_far_luma`), the
  measured moor pattern eased in from 20 to 70 m (`moor_measured.near_reach`). The sea and the far coast untouched.
- **Timber from photographs, round 4** (T-116): close-board fences as weathered feather-edge boards from two CC0
  plank scans (`photo_fence_boards`); wire-fence posts in weathered grey (`photo_fence_posts`). +4.5 MB.

## Checks against 0.40.19 (`tools/build_compare.py`; logs `out/logs/build_v0.40.20/`)

| | 0.40.19 | 0.40.20 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,035,883 / 736 | 1,035,891 / 736 |
| Textures | 667 DDS, 2,160.2 MB | 670 DDS, 2,164.7 MB |
| Scenery objects | 12,993 | 12,996 |
| Foliage inside race barriers (`tools/hedge_barrier_check.py`), vertices / clusters | 6 / 2 | 6 / 2 |
| Collision, triangles / objects / without outline | 220,544 / 622 / 0 | 220,536 / 622 / 0 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.65 / 9.70 / 14.72 / 13.21 / 17.58 | the same |
| Edges standing on side-road tarmac, objects | 62 | 62 (0 new, 0 gone) |
| Marker posts, left / right | 78 / 766 | the same |
| Fence doubles, left / right (m) | 134 / 34 | the same |
| Fence open gaps, left / right (m) | 66 / 112 | **126** / 108 |
| Film check, all station-sides | 97.18 % | 97.18 % |
| Film check, left "agree" / fixed | 1 / 0 | 0 / 0 |
| Film check, height misses | 21 | **22** |
| Pop-in, triangles switching in (p95) | 1,613 | 1,613 |

**Two marked lines, both traced to banks round 2's run-outs** (`end_taper`, 52 strip ends on the lap):
- **Fence open gaps, left, 66 to 126 m.** A fence is not drawn on a run-out. New open gap at 50,808-50,854 L (46 m);
  47,046-47,086 L grew from 26 to 40 m; 48,830-48,834 L closed. At the Bungalow (49,680, left) the fence on the
  ground stops, about 15 m of the tapered bank is bare, and the fence starts again on the bank's top. The films show
  one fence. Passed to T-122 (edge lane): carry the fence across the run-out.
- **Height misses 21 to 22.** 54,640 R: the film's sod bank is about 1.0 m, built 0.09 m; two cells that already
  missed fell further (51,430 L 0.18 to 0.01 m, 52,440 L 0.38 to 0.07 m). The run-out lowers the bank inside the
  stretch the survey gives. Passed to T-122: the run-out to stand outside the surveyed end where there is room.

**Not marked:** textures +4.5 MB and three DDS (the close-board grain set and `c_fence` at 1024 px, as the session
reported); worst view +8 triangles; collision -8 triangles.

**Seen in renders** (`work/review_builds/v0.40.20/`, private):
- 49,680: the Bungalow's bank runs out smoothly; no square wedge. The fence gap above shows on the left.
- 54,200: the cut bank's crest wanders gently and the face is not a flat plane; the marker posts and the fence on
  the right as 0.40.19.
- **53,706 (Kate's): the outcrop blocks read as large angular grey-blue slabs at odd angles.** The 2022 car film
  (2,922 s) shows a dark heathery bank with a few small pale rounded rocks at its foot. Kept on for the drive
  (`scenery.banks_r2.outcrop_blocks.enabled: false` restores the flat band); a smaller, paler setting asked of T-122.
- 27,450 L (Ballaugh): the close-board fence is weathered boards, not an orange slab; still 1.8 m and browner than
  the films' silver-grey (T-122). The gables beside it carry soft weathering.
- 49,470: the wire fence's posts are single and grey-brown, not in pairs. (The cream house on the skyline is still
  there: its fix is in 0.40.21.)
- 52,212 and 44,800: the far hillsides are smooth straw and olive, no speckle.
- 38,140 and 23,300: the houses look as in 0.40.19: the lap's offline render does not show the walls' weathering,
  which is in the game's own albedo (`smc_bld_render_Alb`); the session's sheets (`work/bld_photo2/sheets2/`) do.

## What to check in the game (when a later build is exported)

Rendered house walls anywhere (Ballaugh, Kirk Michael, Ramsey): weathered, or stretched or flat? If wrong,
`photo_walls_weather: false` (textures and material files only, no long export). Wire-fence posts over the Mountain:
single, grey. The banks' ends at the Bungalow and the Verandah. Kate's rock blocks. The far hillsides from the
Mountain: no orange-and-blue speckle.
