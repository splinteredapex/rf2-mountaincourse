---
id: T-098
title: Hedge ends standing on junction and drive mouth tarmac (9,380-9,548 R, 34,150-34,308 R, 59,851), and the missing stone-faced bank under the clipped hedge at 9,590 R
lane: edge
sections: [1C,3B,4D]
priority: 3
status: in-progress
depends: []
owner: hedge-ends (Opus agent)
branch: hedge-ends
needs_chris:
validated_by: measurement
updated: 2026-12-19
---

## Objective

Found by the T-091 session (19 Dec). (1) After round 4's `edge_keep`, the hedge objects `tools/walls_on_pad.py --kinds
Hedges` still lists sit on a junction or drive mouth's `road_mouth` tarmac, not over the course's edge line: Greeba
9,380-9,548 R (2 objects), Kerrowmoar 34,150-34,308 R (1), the Nook 59,851 (1). The hedge should stop at the mouth or
turn into it, as the film shows at each. (2) The survey row at 9,590 R says the clipped hedge stands on a stone-faced
bank; no bank is drawn under it (2022 car film 608.7 s, 2023 onboard 198.8 s).

## Start from

`docs/hedges.md` "Round 4, first part"; `work/hedges_r4_t091/` (sheets, private); `config/course.yaml`
`scenery.junction_fixes` (mouth_from_m / mouth_to_m entries); `data/roadside_survey.csv` at 9,590 R.

## Acceptance

- `tools/walls_on_pad.py --kinds Hedges` on the lap: none of the four objects; no new edge on tarmac
- A sheet at 9,590: film frame beside render, the bank under the hedge
- Validated by: measurement

## Log

- 2026-12-19: opened by the coordinator from the T-091 hand-back
- 2026-12-19: claimed by hedge-ends (Opus agent)
