# 0.40.17: patch on 0.40.16 (the hedge's lower face, the K tree and the Conker Fields, Bishopscourt, photo textures round 1, hedges behind the race barriers)

Built 20 Dec 2026 (00:05 to 01:09, checks and renders to 01:22) from `staging-0.40` at `2a6b782`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.16
(`docs/changes/CHANGES_v0.40.16.md`) plus the changes below, each behind its own switches. The road's line, heights,
width, camber and surface are unchanged; the edge dashes at the Conker Fields' left kerb came off the tarmac (the films
show them as paint on the kerbstone; reason in `docs/windows-findings.md`, "19 Dec, 22:44: the Conker Fields"). It does
**not** hold the marshals' huts, the neat Conker bank or photo textures round 2 (merged 00:43 to 01:16): those are
built as 0.40.18.

## What changed since 0.40.16

- **The hedge's lower face** (T-091 sixth part; `scenery.hedges_r4.lower_face`; `docs/hedges.md`): the face below the
  shoulder of a shaped hedge as one leafy surface in place of a row of flat upright panels; sprays in two parts with
  hanging tips. 56,818 m of hedge take it. false = 0.40.16.
- **The K tree and the Conker Fields** (T-111; `docs/landmarks/k-tree.md`): the K tree at 35,778 L with our own
  painted K and its race-week blue board (`scenery.k_tree_t111`); the avenue (35,700-35,799 L) and the great trunks
  (35,947-36,008 L) placed tree by tree (`conker_trees_t111`); raised black-and-white kerb 35,685-35,790 and
  35,862-35,920 L (`raised_kerbs_t109.row_switches.T111`, `markings.conker_kerb_t111`).
- **Bishopscourt** (T-112; `docs/landmarks/bishopscourt.md`): the pale castellated house, tower and stone chapel in
  the mapped footprint at 25,238-25,282 L (`bishopscourt_t112`), the lawn cleared and three specimen trees
  (`bishopscourt_grounds_t112`), the glen gate piers at 25,367 R (`bishopscourt_glen_gate_t112`).
- **Photo textures, round 1** (T-113; `docs/photo-textures.md`; `texture_budget.items.photo_*`): kerbstone, footway and
  woodland floor from CC0 scans; render walls without the black speckle; softer whitewash; stone walls keeping 30 %
  of the scan's own colour. Road surface and paint untouched.
- **Hedges behind the race barriers** (T-049; `scenery.hedges_behind_barriers`): hedge and shrub corners inside a
  barrier's footprint drawn in behind it. **The Conker Fields' edges** (`conker_edges_t049`: railings and timber
  post-and-rail on the left, a bank on the right) and **Bishopscourt's** (`bishopscourt_edges_t049`: open rails for the
  brown slab, the lawn wall lower, the glen wall on the piers' line). **`newer_film_keeps_look`** (lap-wide): a newer
  film's fence row keeps its own look where it used to fall through to a solid panel (4 cells on this lap).

## Checks against 0.40.16 (`tools/build_compare.py`; logs `out/logs/build_v0.40.17/`)

| | 0.40.16 | 0.40.17 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,034,353 / 734 | 1,036,021 / 734 |
| Textures | 651 DDS, 2,090.3 MB | 654 DDS, 2,119.0 MB |
| Scenery objects | 12,893 | 12,896 |
| Hedge faces, lap | 370,572 | 398,094 (+7.4 %) |
| Foliage inside race barriers (`tools/hedge_barrier_check.py`), vertices / clusters | 1,439 / 133 | 6 / 2 |
| Collision, triangles / objects / without outline | 219,741 / 623 / 0 | 220,545 / 622 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.65 / 9.70 / 14.72 / 13.21 / 17.58 | 10.65 / 9.70 / 14.72 / 13.21 / 17.58 |
| Edges standing on side-road tarmac, objects | 62 | 62 (0 new, 0 gone) |
| Piers / film piers / not joined to a wall / gates | 273 / 23 / 0 / 54 | 275 / 23 / 0 / 54 |
| Speed-sign pairs not level | 0 | 0 |
| Fence doubles, left / right (m) | 178 / 114 | the same |
| Film check, all station-sides | 97.24 % | 97.19 % |
| Film check, left "agree" / fixed | 0 / 3 | 6 / 0 |
| Film check, height misses / runs of 30 m not agreeing | 21 / 21 | 21 / 23 |
| Pop-in, triangles switching in (p95) | 1,599 | 1,613 |

**The three marked lines are one cause, traced:** six station-sides left "agree", all at Bishopscourt (25,200 L;
25,340 to 25,380 R). The 2023 rows there say "lawn with trees" and "pale gravel apron"; the model now draws the lawn's
low wall and the glen's wall on the piers' line, as the 2022 car film and the 360 lap show them. A reading of the
check against stale rows (T-069), not a fault. The two new runs of 30 m and the 0.05 % are those cells. Piers 273 to
275: the wall ends at the glen gate; none stands without a wall.

**Seen in renders** (`work/review_builds/v0.40.17/`, private):
- 33,300: the tall hedge's lower face on the right is one surface, no upright panels (the left hedge's lime blotches
  go with photo round 2 in 0.40.18).
- 9,338 and 39,845: the blue air fences are whole, the hedge behind and over them.
- 35,720 and 35,752: the K tree ahead with its white K and blue board, the avenue's trunks, black railings, the raised
  black-and-white kerb. **The right bank shows dark upright cards and a ragged top** (refined in 0.40.18).
- 25,190: Bishopscourt's castellated house with its rows of sashes across the lawn, over the wall; the brown slab is
  gone. 25,350: the cream glen piers in the wall's line on the right; a stone wall-end pier stands close beside them.
- 38,140: render walls smooth, the whitewashed wall softer (photo round 1).

## What to check in the game (when a later build is exported)

Bishopscourt from 25,150 to 25,400: does it read as the house? The K tree from 35,720. Hedges at Kerrowmoar
(32,600-33,400) and Handley's (18,300-18,600): the lower face. Kerbs, footways and render walls in Ramsey and Kirk
Michael (photo round 1). Air fences at Greeba Castle and before Ramsey Hairpin.
