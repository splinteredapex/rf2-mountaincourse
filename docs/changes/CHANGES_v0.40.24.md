# 0.40.24: patch on 0.40.23 (hedge tops rounded, the second QA round's objects)

Built 20 Dec 2026 (10:18 to 11:25, checks and renders to 11:38) from `staging-0.40` at `dbbd73d`. **Not exported,
not installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.23
(`docs/changes/CHANGES_v0.40.23.md`) plus the changes below, each behind its own switches. The road's line, heights,
width, camber, surface and paint are unchanged. It does not hold the too-open edges and level verges (T-136), the far
colours and far walls (T-138), the kerb corrections (T-143) or the hedge bodies (T-140): those are 0.40.25.

## What changed since 0.40.23

- **Hedge forms** (T-133; `scenery.hedge_forms_t133`: `round_crowns`, `billow`, `crown_sprays`, `fringe_trim`,
  `wooded_banks`, `relief`): the pale pyramids are off the uncut hedges' tops, crowns are rounded and billowed, the
  bank at 29,975-30,115 R is wooded. The hedge bodies below the crown still show large flat planes (T-140).
- **Objects from the second QA round** (T-137): `scenery.paint_t137` (pastel house fronts the films do not show go to
  white, cream or the rule's render: **30 painted buildings kept lap-wide**, 17 to plain, 26 back to the rule, from 49
  painted before; grey tile roofs a warm grey); `scenery.qa_buildings_t137` (Barregarrow chapel as a landmark, the
  Crosby house taupe, the Swan's panel); `scenery.gates_t137` (the gate at 4,849-4,856 L); `race_day.t137` (Ballaugh
  Bridge's blue sheeting from 27,482 R, Ginger Hall's blue then red-and-white run, the Ballacrye scaffold tower
  28,518-28,530 R, Barregarrow's yellow barriers 20,345 R, the Mountain Box air barrier 45,807-45,826 L and upright
  bales at 46,160, the Ballaspur run at 12,588).

## Checks against 0.40.23 (`tools/build_compare.py`; logs `out/logs/build_v0.40.24/`)

| | 0.40.23 | 0.40.24 |
| --- | --- | --- |
| Worst view, triangles / objects (2,000 m) | 1,036,983 / 737 | 1,037,687 / 736 |
| Textures | 683 DDS, 2,232.8 MB | 683 DDS, 2,232.8 MB |
| Scenery objects | 14,389 | 14,390 |
| Collision, triangles / objects / without outline | 220,370 / 622 / 0 | 220,312 / 622 / 0 |
| Gates | 54 | 55 |
| Fence doubles, left / right (m) | 134 / 34 | 134 / 34 |
| Fence open gaps, left / right (m) | 100 / 112 | 100 / 112 |
| Film check, agreement | 97.13 % | 97.14 % |
| Film check, height misses | 21 | **14** |
| Pop-in, triangles switching in (p95) | 1,598 | 1,733 |
| Leaf overdraw at 59,700 (screens) | 17.58 | 17.66 |

**No marked line.** Leaf overdraw at 59,700 is up 0.08 screens (the crown sprays, as T-133 forecast); the other four
stations moved by 0.01 or less.

**Seen in renders** (`work/review_builds/v0.40.24/`, private; contact sheets `sheet_A.jpg` to `sheet_E.jpg`):
- Hedge tops are rounded with no pale pyramids (33,300 R, 10,640 L, 30,040). The faces below still show big flat,
  differently lit planes: 33,300 L, 32,950 both sides, 19,010 L, 28,512 L, and the bank at 59,700 L (T-140).
- Objects: Ballaugh's blue sheeting and red board (27,475 R); the scaffold tower at 28,512 R; Ginger Hall's blue and
  red-and-white run (32,540); the chapel at Barregarrow with its lancet windows (20,325 L); the Crosby house taupe
  (7,155 R); the gate at 4,835 L; the Swan's lettering (38,140). Fronts at Kirk Michael (23,400) and Union Mills (4,330)
  are white and cream with one blue house and one green terrace kept.
- Still wrong, for the objects lane (T-141): the Halfway House stand at 8,130 L is a bare scaffold with a black board;
  the Mountain Box's upright bales at 46,130 R read as black drums; the roofs at 37,170 L are a pinkish grey rather
  than a warm grey; the shaded gable at 38,705 R is greenish.

## What to check in the game (when a later build is exported)

Hedge tops against the sky at Sulby, Greeba and the Quarry Bends approach; the dressing at Ballaugh Bridge, Ballacrye,
Ginger Hall and the Mountain Box; the house fronts in Kirk Michael, Union Mills and Parliament Square.
