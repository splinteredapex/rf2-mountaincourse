# 0.40.16: patch on 0.40.15 (verges second part, the Bungalow's left strip and Parliament Square's stop line, race-week dressing slice 4)

Built 19 Dec 2026 (22:45 to 23:52, checks and renders to 00:04) from `staging-0.40` at `2302608`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.15
(`docs/changes/CHANGES_v0.40.15.md`) plus the three changes below, each behind its own switches. The road's line,
heights, width, camber and surface are unchanged; one stop line is added to the paint (reason in
`docs/windows-findings.md`, "19 Dec, 21:52"). It does **not** hold the hedge's lower face, the K tree, Bishopscourt,
the photo textures or the hedges drawn in behind barriers (merged 23:05 to 00:10): those are built as 0.40.17.

## What changed since 0.40.15

- **Verges, second part** (T-012; `docs/verges.md`): a skirt of long grass on the lower face of a hedge or hedge bank
  that stands at the kerb (`scenery.verge_foot.skirt`; 1,567 cards), and the long-grass verges as a continuous band
  (`scenery.verge_foot.band`, `cards` on, `ground` off; 24,557 cards). false on each = 0.40.15.
- **Road lane** (T-061): the Bungalow's tarmac strip on the left narrows to nothing by 49,716 with the survey's bank
  behind it and one fence (`scenery.bungalow_left_strip_t061`); Parliament Square's signal stop line across our lane
  at 38,140 (`markings.parliament_stop_line_t061`; SEEN in three films, width ESTIMATED).
- **Race-week dressing, slice 4** (T-105; `docs/race-dressing.md`; `race_day.slice4` switches): Governor's blue block
  against the pillar, the Nook island's air fence removed (the 2023 film shows none), a sentry box, the mouth closure
  on its pad; bales banded with flat ends lap-wide; the Bungalow's blocks at 49,604-49,639 and its bales re-read; St
  Ninian's air fence as a 0.7 m cushion; Milntown's yellow barriers across Glen Auldyn Road's mouth at 36,890 R;
  shrubs kept out of barrier footprints and padding 0.35 m further from a hedge.

## Checks against 0.40.15 (`tools/build_compare.py`; logs `out/logs/build_v0.40.16/`)

| | 0.40.15 | 0.40.16 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,034,353 / 734 | the same |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Scenery objects | 12,886 | 12,893 |
| Verge-foot cards, lap | 87,638 | 113,762 |
| Collision, triangles / objects / without outline | 219,606 / 623 / 0 | 219,741 / 623 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.65 / 9.70 / 14.72 / 13.21 / 17.55 | 10.65 / 9.70 / 14.72 / 13.21 / 17.58 |
| Edges standing on side-road tarmac, objects | 62 | 62 (0 new, 0 gone) |
| Piers / film piers / not joined to a wall / gates | 273 / 23 / 0 / 54 | the same |
| Speed-sign pairs not level | 0 | 0 |
| Fence doubles, left / right (m) | 206 / 114 | 178 / 114 |
| Film check, all station-sides | 97.22 % | 97.24 % |
| Film check, left "agree" / fixed | 4 / 0 | 0 / 3 |
| Film check, height misses / runs of 30 m not agreeing | 21 / 21 | 21 / 21 |
| Pop-in, triangles switching in (p95) | 1,592 | 1,599 |

**No marked line.** The three station-sides fixed are the ones forecast: 36,890 R (Milntown's barriers) and 49,690 and
49,700 L (the Bungalow's strip, one fence). Fence doubles on the left are back to 178 m.

`verge_foot`: 113,762 cards, none on a guarded place, `python pipeline/verge_foot.py check build/lap` passes (nearest
card 0.097 m from the edge). The band and skirt add leaf overdraw where they stand (section builds: +0.28 screens at
18,500, +0.12 at 33,300); the five lap check stations do not see them. `feet_on_pad`: 102 rows; the Bungalow's bales
+0.15 m (were +0.19), its blocks' row reads -0.03 m.

**Seen in renders** (`work/review_builds/v0.40.16/`, private):
- **59,854: the holed air fence is gone.** The printed boards and the black-and-white kerb stand clear of the hedge;
  the blue block stands against the pillar's stub. (0.40.15's fault.)
- 36,880: yellow barriers across Glen Auldyn Road's mouth, the Milntown board behind.
- 400: St Ninian's cushion low and blue along the kerb on the right; the stands' scaffolds empty.
- 49,680: the left strip runs out against a bank with one fence behind; the bank's start is a blocky end and its
  face reads as blotches (a texture matter, T-113).
- 18,500: the verge is a continuous band of long grass on both sides, growth at the hedge's foot.
- 38,135: the stop line is thin under the left signal, as the films have it worn.

## What to check in the game (when a later build is exported)

Milntown's mouth and barriers. The Bungalow's left side at 49,680-49,720. Governor's: the block at the pillar, no
fence through the hedge. Verges at 18,300-18,700 and 33,200-33,900: natural, or too much? Frame rate there and at the
bale-heavy corners.
