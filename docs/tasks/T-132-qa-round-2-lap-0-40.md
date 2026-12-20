---
id: T-132
title: QA round 2 - lap 0.40.21 beside the films at 60 other stations, eye height 1.2 m
lane: coordination
sections: [all]
priority: 1
status: merged
depends: []
owner:
branch: qa-lap-2
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

The first QA of the lap (T-126, 60 stations about 1 km apart) directed the morning's work. This round takes the 60
stations half way between the first round's, on lap 0.40.21, rendered at eye heights 1.2 m and 0.9 m (T-128 found that
0.9 m makes 1 m edges look taller than the films, which are shot from 1.3 m or more). Read-only. It also says which of
the first round's repeated faults still show, and it does not report again what T-124, T-127 to T-131 already cover.

## Start from

- `docs/reviews/qa-lap-v0.40.20.md` (form, stations, findings), `out/backup/build_lap_v0.40.21`, both films.

## Acceptance

- `docs/reviews/qa-lap-v0.40.21.md`: the table of 60 stations, the 15 worst places with SEEN evidence, repeated faults
  counted, numbered actions by lane, and what is clearly good. Sheets in `work/qa_lap2/` (private).

## Log
- 2026-12-20: claimed by qa-lap-2 (Opus agent)
- 2026-12-20: released: Handed back at 3f595d8; review docs/reviews/qa-lap-v0.40.21.md; 60 stations, score 0 1 / 1 26 / 2 33 / 3 none
- 2026-12-20: merged. Docs only; merged by the coordinator
