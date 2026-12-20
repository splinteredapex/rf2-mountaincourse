# 0.40.15: patch on 0.40.14 (Sulby crossroads, the Bungalow's objects, verges first part, Governor's fourth part, film anchors slice 3)

Built 19 Dec 2026 (21:22 to 22:29, checks and renders to 22:40) from `staging-0.40` at `742552a`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.14
(`docs/changes/CHANGES_v0.40.14.md`) plus the five changes below, each behind its own switches. The road's line,
heights, width, camber, surface and paint are unchanged. It does **not** hold verges part 2, the Bungalow's left-strip
fix, Parliament Square's stop line or dressing slice 4 (merged 21:30 to 22:12): those are built as 0.40.16.

## What changed since 0.40.14

- **Sulby crossroads** (T-103; `docs/landmarks/sulby-crossroads.md`): the church is Sulby Methodist, with its tower,
  eight-sided slate spire, lancets and porch, the trees cleared so it shows (`sulby_methodist_t103`); the near right
  corner as the April 2025 house, plain grey (`sulby_corner_house_t103`); the pier stubs gone, a low white wall
  (`sulby_piers_t103`). false on each = 0.40.14.
- **The Bungalow's objects** (T-103): three signals (`bungalow_signals_t103`); the tramway's fence, ballast and rails
  off the forecourt, the railway board back to 16 m, the blue blocks set back along the station, the bales moved
  (`bungalow_pads_t103`). Lap-wide, race-day runs stand on a pad's height (`race_runs_on_pads_t103`).
- **Verges, first part** (T-012; `docs/verges.md`): grass and fern cards at the feet of hedges, banks and walls from a
  560-row film survey (`scenery.verge_foot`), fern banks at Glen Helen and the Nook lane (`fern_banks`, each with
  `enabled`), the long-grass sward's boards made ragged.
- **Governor's, fourth part** (T-071): the island keeps the block's print (`road.islands.keep_looks`), Governor's
  Road's entry as seen (`governors_entry_seen`), the A18's east side to the ring (`governors_a18_mouth`).
- **Film anchors, slice 3** (T-108): anchors at the Bungalow's rails and Ballacaley Road; row ends read again at
  Sulby, Ballaugh and Union Mills. `python tools/film_rekey.py undo` restores the rows.

## Checks against 0.40.14 (`tools/build_compare.py`; logs `out/logs/build_v0.40.15/`)

| | 0.40.14 | 0.40.15 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,033,973 / 734 | 1,034,353 / 734 |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Scenery objects | 12,712 | 12,886 |
| Verge and tuft cards near the road, triangles, lap | 415,446 | 505,793 |
| Collision, triangles / objects / without outline | 219,500 / 623 / 0 | 219,606 / 623 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.65 / 9.70 / 14.50 / 13.03 / 17.33 | 10.65 / 9.70 / 14.72 / 13.21 / 17.55 |
| Edges standing on side-road tarmac, objects | 64 | 62 (0 new, 2 gone) |
| Piers / film piers / not joined to a wall / gates | 276 / 23 / 1 / 54 | 273 / 23 / 0 / 54 |
| Speed-sign pairs not level | 0 | 0 |
| Fence doubles, left / right (m) | 206 / 114 | the same |
| Film check, all station-sides | 97.23 % | 97.22 % |
| Film check, height misses / runs of 30 m not agreeing | 21 / 20 | 21 / 21 |
| Pop-in, triangles switching in (p95) | 1,592 | 1,592 |

**The four marked lines, each traced:**

- **Piers 276 to 273:** the lone pair at 30,473 and 30,477 R is gone, as meant (no pier now stands without a wall), and
  one pier at 30,744 R went with the rows slice 3 re-placed at Sulby. **30,744 R is not yet checked against the films.**
- **Four station-sides left "agree", 49,590 to 49,620 R, and one more run of 30 m:** the film rows there say "blue tyre
  barriers near the Bungalow; wide tarmac apron in front". The blocks now stand back along the station across the
  apron, as the frames show, and the check looks for them at the road's edge. A reading of the check, not a fault.
- **Film check 97.23 to 97.22 %:** those four.

**Leaf overdraw rose 0.18 to 0.22 screens at 13,500, 13,850 and 59,700 m** (the verge cards; the Nook's fern bank was
forecast at +0.19). 59,700 m is now 17.55, the lap's highest. If the fps run is short at 13-14 km or the Nook,
`scenery.verge_foot` and the Nook's `fern_banks` entry are the first switches to try.

`verge_foot`: 87,638 cards, none on a guarded place, `python pipeline/verge_foot.py check build/lap` passes (nearest
card 0.097 m from the edge). `feet_on_pad`: Braddan's bales now sit on their pad (median -0.27 m to 0.00); the
Bungalow's bales stand 0.19 m proud and the railway board's row reads high (both re-placed by dressing slice 4 in
0.40.16); a new row, the air fence at 59,830 L, 0.12 m low.

**Seen in renders** (`work/review_builds/v0.40.15/`, private):
- 30,860 and 30,918: the spire stands above the trees on the approach; the church reads as a stone church with tower,
  lancets and porch; the corner's stubs are gone.
- 49,606 and 49,639: the crossing and forecourt are clear, the three signals stand, the blue blocks run along the
  station behind the apron, the yellow box is clear.
- 15,300: Glen Helen's bank is covered in fern and long grass. 18,500: growth at the hedge's foot on the right.
- 30,470: no lone pier pair; the garden wall ends at its last pier.
- **59,854: the holed air fence is still there** (left, about 59,860-59,875, before the black-and-white kerb): hedge
  shows through it. Dressing slice 4 removed a different fence (the island's, 59,796-59,824) and stands padding
  0.35 m further from hedges; whether that cures this one shows on 0.40.16.

## What to check in the game (when a later build is exported)

Sulby: the spire from the straight, the corner. The Bungalow: signals, the clear crossing, blocks behind the apron.
Glen Helen's fern bank (15,230-15,440 L): lush, or too much? Frame rate at 13-14 km and the Nook.
