# 0.40.6: patch on 0.40.5 (Milntown's gate, the pavements from the films, Glencrutchery Road at Governor's)

Built 19 Dec 2026 (09:41 to 10:56, checks and renders to 11:10) from `staging-0.40` at `7ca2cff`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.5
(`docs/changes/CHANGES_v0.40.5.md`) plus the changes below, each behind its own switch. The road's line, heights, width,
camber and paint are unchanged. It does **not** hold the yellow lines redrawn at the kerb (T-101) or the race-week
dressing (T-105): both were merged after it started and come in 0.40.7.

## What changed since 0.40.5

- **Milntown's estate gate** (T-047, Chris's pin and photos of 19 Dec): the estate drive's mouth at 37,176 R as a flush
  tarmac apron with no kerb, the wall opened, gate piers and the "MILNTOWN / ESTATE & GARDENS" board. Switch
  `milntown_gate` in `data/junction_layouts.yaml` (false = the wall unbroken, as 0.40.5). SEEN: his photos, the map.
- **Pavements from the films** (T-011, both parts; Chris: "flat green patches between the kerbs and hedges"): the strip
  between the road's edge and the wall or hedge is drawn from `data/ground_strip_survey.csv` (1,046 rows, two films):
  a footway at the film's width, run up to the wall or hedge at its back. Pavement drawn 18.3 km to 26.3 km of side
  (left 13.8 km, right 12.5 km): the films add 11.1 km and take away 2.9 km the map rule had. Switch
  `scenery.pavements_film.enabled` (false = the map rule alone, as 0.40.5).
- **Glencrutchery Road at Governor's** (T-071, card "Draw both"): the A18's exit from the ring as its own arm, 7.3 m
  wide with a footway, running 200 m to rejoin the course. In the Governor's layout's arm `glen`.

## Checks against 0.40.5 (`tools/build_compare.py`; logs `out/logs/build_v0.40.6/`)

| | 0.40.5 | 0.40.6 |
| --- | --- | --- |
| Worst view, triangles / objects | 1,025,877 / 726 (2,250 m) | 1,024,432 / 730 (2,000 m) |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Collision, triangles / objects / without outline | 219,321 / 595 / 0 | 216,678 / 595 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.25 / 9.95 / 14.50 / 12.97 / 17.52 | 10.26 / 9.92 / 14.50 / 12.97 / 17.52 |
| Edges standing on side-road tarmac, objects | 102 | 99 (0 new, 3 gone) |
| Piers / film piers / not joined to a wall | 283 / 21 / 1 | 275 / 23 / 1 (19,995 L, T-094) |
| Film check, agreement | 97.23 % | 96.95 % |
| Film check, height misses | 20 | 20 |
| Film coverage of the edge, left / right | 82.2 % / 78.4 % film, no bare run over 100 m | the same |

**The four marked lines, each traced:**

- **37 station-sides left "agree" (3 fixed); agreement 97.23 to 96.95 %; runs of 30 m not agreeing 21 to 25.** One fault
  and four small ones:
  - **31 are a fault of this build, fixed for 0.40.7.** A `forecourt` row of the ground-strip survey was paved 4 m wide
    along its whole cell (20 to 90 m), and the wall or hedge moved back to 4.1 m. Most med and low forecourt rows are one
    frame's reading of a drive or side-road mouth about 10 m long (SEEN 2023 onboard 19.0 s at 260-300 R, 137.2 s at
    5,750-5,806 L, 417.5 s at 20,110-20,160 L; a true apron at 9,846-9,884 R, 203.8 s). Fix: forecourts are paved only
    where two films agree (`scenery.pavements_film.forecourt_min_confidence: high`: 7 rows, 370 m; `low` = as this
    build). Seven of the 31 lie in two such rows (9,200-9,265 L, the Raven's apron 27,480-27,570 R) and stay.
  - **Three race-week barriers went** where the pavement under them changed (31,650 L, 55,370 L, 57,780 L) and one
    came where the film has open verge (7,530 L, Crosby crossroads). Passed to the dressing session (T-105).
  - 25,410 R and 27,320 R are forecourt rows too (a builder's yard, a garage yard): back as 0.40.5 with the fix.
- **Piers 283 to 275.** Six stood at wall ends in the forecourt cells (260 R, 9,225 L, 9,260 L, 10,830 L, 15,455 R,
  16,355 R); three at Milntown (37,175, 37,195, 37,205 R) are replaced by the gate's own two film piers; one went at
  60,205 L where the film's footway now runs to the wall; one came at 17,190 L.

**Gone from side-road tarmac:** an industrial wall at 7,518 L and two wall objects at 15,459 R (Glen Helen's car park).

**Acceptance of the three changes** (renders in `work/review_builds/v0.40.6/`, private):

- Milntown, 37,176: the board, the green gate, the wall's return and the flush apron show on the right; no new row in
  `pad_on_road`, `walls_on_pad` or `feet_on_pad` at 37,150-37,200.
- Pavements: the school's footway at 31,105-31,178 R and the right side at 2,400-2,560 are paved to the hedge, no green
  strip. `pad_on_road` unchanged (4 objects).
- Governor's, 59,850: Glencrutchery Road leaves the ring on the left with its centre dashes. Still open there (T-071,
  all as 0.40.5): the pillar and the island's bales read about 4 m above the pad under them in `feet_on_pad` though the
  render shows the pillar on its island; a stone wall has 14 vertices on the ring's tarmac at 59,842-59,853 L; a tall
  blue board stands at the ring's edge.

## What to check in the game (when a later build is exported)

Milntown's gate on the run to Ramsey. Footways through Braddan, Union Mills, Kirk Michael, Sulby and Ramsey: paved to
the wall, no green strip, kerbs where the films have them. Glencrutchery Road at Governor's. fps at 2.0-2.5 km.
