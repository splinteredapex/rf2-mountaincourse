---
id: T-126
title: QA - lap 0.40.20 beside the films at 60 stations, the worst places ranked
lane: coordination
sections: [all]
priority: 1
status: in-progress
depends: []
owner: qa-lap (Opus agent)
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
