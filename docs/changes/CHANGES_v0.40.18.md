# 0.40.18: patch on 0.40.17 (photo textures round 2: the hedges, leaves, bark and painted kerbs; marshals' huts; the Conker Fields' neat bank; Bishopscourt's fence line)

Built 20 Dec 2026 (01:23 to 02:27, checks and renders to 02:39) from `staging-0.40` at `2c080ba`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.17
(`docs/changes/CHANGES_v0.40.17.md`) plus the changes below, each behind its own switches. The road's line, heights,
width, camber, surface and paint are unchanged. It does **not** hold the Mountain's moor from photographs, the
Mountain's marker posts, photo textures round 3 or the buildings' glass and doors (merged 01:49 to 02:38): those are
built as 0.40.19.

## What changed since 0.40.17

- **Photo textures, round 2** (T-113; `docs/photo-textures.md` "Round 2"; `config/materials.yaml`
  `texture_budget.items`): the hedge face, the hedge's top fringe and the leaf clusters from a CC0 photograph of a
  beech hedge, quilted to a seamless 4 m tile (`photo_hedge_face`, `photo_hedge_edge`, `photo_clusters`); smooth
  bark from a CC0 scan (`photo_bark`); a darker plain kerbstone (`photo_kerb_tone`); painted kerbs on their own
  painted-concrete materials (`scenery.raised_kerbs_t109.kerb_paint_t113`). `photo_crowns` stays off (no gain).
  false on each restores 0.40.17's drawing.
- **Marshals' huts** (T-105 slice 5; `race_day.slice5.marshal_huts`; `data/marshal_huts.csv`,
  `docs/race-dressing.md` "Slice 5"): 75 corners read in three films; five huts drawn that the films confirm and the
  model lacked: Gorse Lea 11,365 L (timber), the 11th Milestone 18,350 R, Barregarrow 20,340 R and Sky Hill 36,090 L
  (green steel stores), Ramsey Hairpin 39,336 R (timber, with a hatch). The mapped cottage at Sky Hill, which is
  the stores, is no longer drawn; the survey's hut row at 18,409 R stands down for the store at 18,350.
- **The Conker Fields' right bank, neat** (T-049 round 2; `scenery.conker_bank_neat_t049`): a stone face under ivy
  and a clipped top at 1.2 m, the fence posts clear above it, in place of dark upright cards and a ragged top.
- **Bishopscourt's edges, round 2** (`scenery.bishopscourt_edges_r2_t049`): the timber fence at 25,107-25,194 L as
  one line; the 0.9 m lawn wall carried on to the drive's piers.

## Checks against 0.40.17 (`tools/build_compare.py`; logs `out/logs/build_v0.40.18/`)

| | 0.40.17 | 0.40.18 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,036,021 / 734 | 1,035,883 / 736 |
| Textures | 654 DDS, 2,119.0 MB | 660 DDS, 2,125.7 MB |
| Scenery objects | 12,896 | 12,997 |
| Foliage inside race barriers (`tools/hedge_barrier_check.py`), vertices / clusters | 6 / 2 | 6 / 2 |
| Collision, triangles / objects / without outline | 220,545 / 622 / 0 | 220,563 / 622 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.65 / 9.70 / 14.72 / 13.21 / 17.58 | the same |
| Edges standing on side-road tarmac, objects | 62 | 62 (0 new, 0 gone) |
| Piers / film piers / not joined to a wall / gates | 275 / 23 / 0 / 54 | the same |
| Speed-sign pairs not level | 0 | 0 |
| Marker posts, left / right | 23 / 183 | the same |
| Fence doubles, left / right (m) | 178 / 114 | the same |
| Film check, all station-sides | 97.19 % | 97.19 % |
| Film check, left "agree" / fixed | 6 / 0 | 0 / 0 |
| Film check, height misses / runs of 30 m not agreeing | 21 / 23 | 21 / 23 |
| Pop-in, triangles switching in (p95) | 1,613 | 1,598 |

**No marked line.** Traced all the same:
- Textures +6.7 MB and six DDS: the two painted-kerb materials (`c_`, `s_` and `n_` maps for white and black). The
  hedge, leaf and bark photographs replace maps of the same size (+0 MB), as the session reported.
- Scenery objects +101, worst view +2 objects: the painted kerbs' own materials split the Markings chunks that hold a
  painted kerb (up to two more draw calls each), and the five huts.
- The release check says "not for a public release" (the private banner art), as on every lap.

**Seen in renders** (`work/review_builds/v0.40.18/`, private):
- 9,590 R, 18,342 L, 33,300: the hedges are photographed leaves. Clipped hedges (33,300 L) read as real. **Tall
  hedges read as an even wallpaper** (9,590 R), and at 33,300 R a lighter band shows where the top fringe hangs over
  the darker face. Round 3 (bush masses of light and shade, the fringe's foot shaded) is in 0.40.19.
- 35,752 and 35,960: the Conker Fields' right bank is neat: clipped hedge in two steps, ivy and a stone face at the
  field gate, fence posts clear on top. The K tree and the great trunks carry bark.
- 25,150: Bishopscourt's fence is one line, the house behind the trees. 25,350: the glen piers, as 0.40.17.
- 11,355: Gorse Lea's timber hut on the left behind a pole and a black bale. 20,315: Barregarrow's green store in
  the field on the right. 36,065: Sky Hill's green stores at the wall's end. 39,312: Ramsey Hairpin's timber hut
  behind the banner. **18,342: the 11th Milestone's store does not show** from the driver's eye (15 m back behind the
  wall); 0.40.19 opens that edge as the films show it (T-084 round 2).

## What to check in the game (when a later build is exported)

Hedges anywhere: do the leaves read as leaves at speed, or shimmer? Painted kerbs in Ramsey and at the Conker
Fields. The five huts. The Conker Fields' right bank from 35,720 to 36,000. `photo_hedge_face: false` restores the
drawn hedge face if the photograph reads worse in the game.
