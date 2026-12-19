# 0.40.7: patch on 0.40.6 (yellow lines at the kerb, race-week dressing first slice, the forecourt fix)

Built 19 Dec 2026 (11:23 to 12:24, checks and renders to 12:33) from `staging-0.40` at `51b2244`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.6
(`docs/changes/CHANGES_v0.40.6.md`) plus the changes below, each behind its own switch. The road's line, heights, width,
camber and surface are unchanged; the road paint changed as written in `docs/windows-findings.md` ("10:20", T-101). It
does **not** hold the raised painted kerbs (T-109) or the cleared side-road mouths (T-106): both were merged after it
started and come in 0.40.8. The black-and-white kerbs here are still flat paint.

## What changed since 0.40.6

- **Yellow lines redrawn at the kerb** (T-101; Chris: "Also review our placement of yellow lines"): 0.12 m from the edge
  (was 0.25 m); carried round the kerb about 10 m into the side road at 37 public mouths (58 corners, 1,405 m); the white
  dashes logged inside yellow lines (20 runs, 2,386 m) drawn as the kerb's black-and-white blocks (1,651 m) instead of
  dashes on the tarmac; no kerb yellow at Union Mills bus stop. Four switches in `config/track.yaml` `markings`
  (`yellow_side_dashes_are_kerb`, `yellow_tight`, `yellow_junction_returns`, `union_mills_bus_stop_t101`; false = 0.40.6).
- **Race-week dressing, first slice** (T-105; Chris, 19 Dec: "let's add race-week dressing everywhere films confirm it
  exists"): the films' marshal posts (board, flag box, bench, nobody at them), huts, scaffold platforms and camera
  towers come back with life off; 31 pieces from the film audit nothing drew (13 bale groups, 6 flag panels, 5 huts,
  6 scaffold platforms and towers, 1 post board); better tyre stacks, bales, air fence, pole pads and scaffold; the
  Raven's blue padded corner at Ballaugh; the Bungalow's blue run ending at the first building; Governor's bale ring.
  Switches in `config/dressing.yaml` `race_day` (`fixed`, `audit`, `models`, `pieces`, `mouth_fixes.t105`; false = 0.40.6).
  People, vehicles, tents, toilets, flags and bunting: none (no such material among the 614 race-week objects).
- **Forecourts paved only where two films agree** (the fault found in 0.40.6):
  `scenery.pavements_film.forecourt_min_confidence: high` (low = 0.40.6). Pavement 26.3 to 25.4 km of side.

## Checks against 0.40.6 (`tools/build_compare.py`; logs `out/logs/build_v0.40.7/`)

| | 0.40.6 | 0.40.7 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,024,432 / 730 | 1,025,224 / 730 |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Scenery objects / race-week objects | 12,488 / 497 | 12,609 / 614 |
| Collision, triangles / objects / without outline | 216,678 / 595 / 0 | 218,581 / 613 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.26 / 9.92 / 14.50 / 12.97 / 17.52 | the same |
| Edges standing on side-road tarmac, objects | 99 | 101 (2 new, 0 gone) |
| Piers / film piers / not joined to a wall | 275 / 23 / 1 | 279 / 23 / 1 (19,995 L, T-094) |
| Film check, agreement | 96.95 % | 97.19 % (30 fixed, 1 left agree) |
| Film check, height misses / runs of 30 m not agreeing | 20 / 25 | 20 / 20 |
| Film coverage of the edge, left / right | 82.2 % / 78.4 % film, no bare run over 100 m | the same |

**The marked lines, each traced:**

- **Edges on tarmac 99 to 101:** the two wall objects at Glen Helen's car park (15,459 R) are back as in 0.40.5: that
  cell is a med forecourt row, no longer paved. Its mouth is in the triage's list (`docs/walls-on-pad-triage.md`).
- **One station-side left "agree": 49,630 R.** The Bungalow's blue run now ends at 49,625 (T-105, from 2023 1028.4 s),
  5 m short of this film row; the 2025 Mountain drive has barriers to 49,634. With the dressing session (slice 2).
- The forecourt fault is gone: 30 station-sides fixed, agreement back to 97.19 % (0.40.5: 97.23 %).

**Seen in renders** (`work/review_builds/v0.40.7/`, private): Kirk Michael 23,100, double yellows tight to both kerbs
and turned into the side road on the left; Ramsey 38,215, the same on both sides; the Gooseneck, the tyre row and the
scaffold tower with its board. Yellow returns: 58 drawn, none reported not drawn.

**Open:** bales chrome-bright and lying where the films have them matte and on end; Governor's ring as drums; the
Bungalow's run a tall tube; the Gooseneck's row is wrapped bales in the 2025 film, not tyres (all with slice 2).
`feet_on_pad` still reads Governor's island bales about 4 m over a pad (T-071). A yellow return crosses the ends of the
give-way dashes at Kirk Michael (T-101 follow-up).

## What to check in the game (when a later build is exported)

Yellow lines: colour, how tight to the kerb, the turns into side roads at Kirk Michael and Ramsey. Dressing: the
Gooseneck, the Raven's corner, the Bungalow, marshal posts and huts round the lap with nobody at them; say which pieces
look too crude to keep. fps at 2.0-2.5 km.
