---
id: T-126
title: QA - lap 0.40.20 beside the films at 60 stations, the worst places ranked
lane: coordination
sections: [all]
priority: 1
status: merged
depends: []
owner:
branch: qa-lap
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Read-only QA. The QA of the rule-drawn buildings (T-119) found 43 of 107 wrong; this one looks at the whole picture the
driver sees. At 60 stations spread evenly over the lap (about every 1 km), render lap 0.40.20 and set it beside the
2023 onboard and the 2022 car film at the same station. For each: what is wrong or missing, by ring from the centre
line outwards (edge, verge, wall or hedge, buildings, trees, far view), and how much it would break a regular's
immersion. Rank the worst places and the most repeated faults, so the day's sessions work on what shows most.

## Start from

- `out/backup/build_lap_v0.40.20`, `tools/render_offline.py <backup> <station> <png> --triple --res 1280x720 --height 0.9
  --textures <backup>/textures`, `tools/film_survey.py` (`Alignment('video_2023')`, `'video_car2022'`).
- `docs/reviews/qa-buildings-v0.40.19.md` for the form. Known already, not to be reported again: `docs/handoff.md`,
  the register's open tasks.

## Acceptance

- `docs/reviews/qa-lap-v0.40.20.md`: a table of the 60 stations, the 15 worst places with what the film shows (SEEN,
  film and second), the repeated faults counted, and numbered actions by lane. No film frame is committed.
- The reviewer writes only that file; sheets stay in `work/qa_lap/` (private).

## Log
- 2026-12-20: claimed by qa-lap (Opus agent)
- 2026-12-20: released: Handed back (qa-lap 66e6cdb, merged a8e912f) - docs/reviews/qa-lap-v0.40.20.md. 60 stations - score 0 at 1, 1 at 28, 2 at 29, 3 at 2 (16,800 Cronk-y-Voddy, 4,850 Ballahutchin). No road faults. Most repeated - edges too tall or too solid (11), bank ground wrong (10), faceted lumps (9), trees (7), buildings (7). Coordinator looked at the sheets of 16,800, 4,850 and 47,250 - the findings hold (at 16,800 the 2023 film does show tall growth on the right; the left hedge is too tall). Actions become T-127 on
- 2026-12-20: merged. Report only; its actions are tasks
