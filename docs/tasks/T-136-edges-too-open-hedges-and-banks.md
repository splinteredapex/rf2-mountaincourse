---
id: T-136
title: Edges too open - hedges and banks the films show that the build leaves as lawn, parkland trees on moor-edge rows, edge kinds both ways (QA round 2)
lane: edge
sections: [all]
priority: 1
status: merged
depends: []
owner:
branch: edges-open
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

QA round 2's largest fault after the faceted lumps (T-133): the build is too open at 10 of 60 stations. Lawn or parkland
with planted trees stands where both films show a hedge, a hedge bank or scrub. Put the films' edge back, take field trees
and mown lawn off the open moor-edge rows, and settle the edge kinds the QA found wrong in both directions.

## Start from

- `docs/reviews/qa-lap-v0.40.21.md` (QA round 2, lap 0.40.21, eye 1.2 m; sheets `work/qa_lap2/sheets/`).
- Too open (films show a hedge, bank or scrub): 250, 7,121 R (tall hedge bank), 13,210 R (hedge bank and trees; **first find
  why rows such as 13,188-13,254 R `hedge_bank` are not drawn**), 14,240 R (clipped hedge about 1.5 m, drawn post-and-rail),
  31,510, 1,105, 3,210, 21,375.
- Parkland trees and mown lawn on moor-edge rows: 18,265 L (rough verge, scrub and gorse, open to the sea), 55,840,
  58,055 (rough banks and scrub both sides), the cypress cards at 40,680.
- Hedge drawn over another kind: 15,205 R (mossy stone wall about 0.8 m, 2022), 16,285 R (rough grass bank with gorse),
  17,160 R (low garden walls; right from 17,190), 35,642 R (untrimmed hedge about 2 m on a bank).
- Wall or fence drawn where the films show a hedge: 11,100 L, 14,240 R, 33,532 R (pale grey wall about 3 m; tall clipped
  hedge), 34,624 L, 6,071 R.
- Bank tops: continuous gorse belts at 41,617 and 55,010; no zigzag or patchy bank faces (46,794, 47,812, 51,925, 55,010).
- Check T-128 and T-131 (laps 0.40.22 and 0.40.23) did not open any of these: some of "too open" may be their doing.
- Lap 0.40.22 (`chk_fence_runs.log`): a new 50 m open fence gap at 51,434-51,484 L where a bank run-out now ends
  (T-124), and 4 m at 48,830-48,834 R. Close them.
- From T-133's sheets: 56,300 L is a stone-faced bank in the films, drawn as a sod-bank mound; 58,360 L is drawn as a
  clipped slab on a "clipped" note where the 2023 frame shows it untrimmed; 10,640 L is drawn as a tall dark hedge mass
  where 2023 (219.8 s) shows a line of trees over a verge and car 2022 (667.3 s) a timber gate and stone wall.
- `pipeline/edge_kinds.py`, `pipeline/edge_heights.py`, `docs/hedges.md`. Data rows append only.

## Acceptance

- Each place above: fixed from the films with the frame times noted, or explained (SEEN / ESTIMATED).
- The reason rows like 13,188-13,254 R are not drawn is found and fixed lap-wide, with the metres it restores.
- Sheets before and after beside both films at eye 1.2 m. Behind a switch, on. Full tests pass. Film check not lower.

## Log
- 2026-12-20: claimed by edges-open (Opus agent)
- 2026-12-20: released: Handed back at 74253af; sunk set-back edges found and the verge levelled (level_verge), 14 places from both films, two fence gaps closed
- 2026-12-20: merged. Merged as 74f8504; full suite 1,261 passed
