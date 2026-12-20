# 0.40.22: patch on 0.40.21 (bank run-outs, photo textures round 5, the Mountain's verges, edge heights, the lap QA's objects)

Built 20 Dec 2026 (07:22 to 08:29, checks and renders to 08:45) from `staging-0.40` at `e88aa9c`. **Not exported,
not installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.21
(`docs/changes/CHANGES_v0.40.21.md`) plus the changes below, each behind its own switches. The road's line, heights,
width, camber, surface and paint are unchanged. It does **not** hold the Mountain's tufts and long-grass band (T-130,
T-134), edge kinds round 2 (T-131) or the kerb paint Chris asked for on 20 Dec (T-135): those follow as 0.40.23 and later.

## What changed since 0.40.21

- **Bank run-outs on the Mountain** (T-124; `scenery.banks_r3`): the fence carried across a bank's run-out (3,951 m),
  run-outs kept inside the surveyed bank (133 m), Kate's rocks small and round. Kate's grey band is still wrong
  (`cuttings.outcrops`).
- **Photo textures, round 5** (T-125): hedgerow and gorse shrub maps from photographs (no new megabytes); the audit puts
  70 % of the off-road screen on photographs.
- **The Mountain's verges** (T-127; `scenery.mountain_verges`): the verge's ground straw-olive from the edge to the fence,
  42,700-55,950 (vertex colour: shows only after an export).
- **Edge heights** (T-128; `scenery.edge_heights_t128`): hedges the films do not show tall brought down (contested 5,629 m,
  clipped 483 m, tree-word rows 2,745 m), and seven places corrected from both films: Ballahutchin 4,850 (a low rubble
  wall left, a wire fence and open field right), Cronk-y-Voddy 16,800, Cronk Urleigh 21,740, Handley's 19,010, Glen
  Tramman 34,115, Milntown 37,171, 40,390.
- **The lap QA's objects** (T-129): Glen Vine's cottages, the green store at 7,636 L, Sulby's bungalow
  (`scenery.qa_buildings_t129`); Gorse Lea's air fence a plain red cushion ending at 11,539, Kate's cabin dropped
  (`race_day.t129`); Milntown's bench and bin. The cushion's printed lettering is off (Chris, 20 Dec: plain red for now).

## Checks against 0.40.21 (`tools/build_compare.py`; logs `out/logs/build_v0.40.22/`)

| | 0.40.21 | 0.40.22 |
| --- | --- | --- |
| Worst view, triangles / objects (2,000 m) | 1,036,303 / 737 | 1,036,301 / 737 |
| Textures | 679 DDS, 2,216.7 MB | 679 DDS, 2,216.7 MB |
| Scenery objects | 13,060 | 13,058 |
| Collision, triangles / objects / without outline | 220,470 / 622 / 0 | 220,394 / 622 / 0 |
| Fence doubles, left / right (m) | 134 / 34 | 134 / 34 |
| Fence open gaps, left / right (m) | 126 / 108 | **100** / 112 |
| Film check, agreement | 97.18 % | 97.13 % |
| Film check, height misses | 22 | 21 |
| Pop-in, triangles switching in (p95) | 1,613 | 1,594 |
| Leaf overdraw at 59,700 (screens) | 17.58 | 17.58 |
| Hedge over 2 m (`tools/edge_height_audit.py`) | 33.3 km | **27.7 km** |

**Four marked lines, all traced; none is a new fault in the model.**
- **Film check: 8 station-sides left "agree", agreement 97.18 to 97.13 %, runs of 30 m 23 to 24.** All eight are T-128's
  corrections from both films against older single-film rows: 4,840-4,890 R (row "hedge and trees"; both films show a wire
  fence and open field, 2023 122.4-123.4 s, car 2022 322.4-325.4 s), 21,700 R (row "dense ivy hedge"; a whitewashed
  wall, 2023 453.1-453.4 s), 34,110 L (row "tall green bank hedge"; the culvert parapet, car 2022 1,946.1-1,947.2 s).
  The rows are stale, not the model: they go to T-069.
- **Fence open gaps, right: 108 to 112 m.** A new 4 m gap at 48,830-48,834 R. On the left the total fell 126 to 100 m
  (47,046-47,086 now 10 m; 50,808-50,854 closed) but **a new 50 m gap stands at 51,434-51,484 L**, where a run-out now
  ends inside the surveyed bank: a follow-up for the edge lane.

**Seen in renders** (`work/review_builds/v0.40.22/`, private; contact sheets `sheet_A.jpg` to `sheet_D.jpg`):
- 4,850: opened up as both films show it: the low rubble wall with fields behind on the left, a wire fence and field on
  the right. The gate's opening on the left has no gate yet (T-137).
- 16,800: the clipped hedge about 1 m on the left, the bank under trees on the right. 21,740: the white wall at 1.4 m.
- 47,250, 45,320, 50,620: the Mountain's verge is straw-olive but still mown-smooth with a few tufts (T-130 and T-134
  are in 0.40.23). 49,660: the fence runs through to the Bungalow. 53,700: no grey slabs at Kate's; the bank's brown
  patches still read as blotches.
- 11,500: Gorse Lea's cushion plain red, rounded. 6,612: Glen Vine's white terrace. 7,636: the store. 32,080: Sulby's
  bungalow. 37,171: Milntown's sign, wall and gate; **the bungalows opposite carry pale green roofs** (T-137).
- 46,170: the Mountain Box's bales still read as one black ball (T-137). 33,300: the faceted lumps on the right (T-133).
- **A broken white edge line runs beside a raised kerb at 16,800 R, 6,612 R, 7,636 R, 33,300 L and 37,171 L**: the
  fault Chris named on 20 Dec (T-135).

## What to check in the game (when a later build is exported)

The lowered hedges: do the lanes still feel enclosed where they should (Ballahutchin is meant to be open)? Kate's
bank. Gorse Lea's cushion. The Mountain's verge colour against the moor beyond the fence.
