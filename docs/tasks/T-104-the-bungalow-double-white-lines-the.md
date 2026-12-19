---
id: T-104
title: The Bungalow - double white lines, the level crossing's signals, the bales at 49,640-49,670 R
lane: road
sections: [4B]
priority: 2
status: in-progress
depends: []
owner: bungalow (Opus agent)
branch: bungalow
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-19
---

## Objective

Review of 0.40.4 (plan item 8): at the Bungalow the films show double white centre lines and edge lines on the approach
(2022 car film 2,743.5 s, 2023 onboard 1,029.5 s) that the model lacks or draws differently; check that the tram
crossing's signals are drawn and seen; check the blue bales at 49,640-49,670 R against the film check. A change to the
course's paint needs its reason in `docs/windows-findings.md`: the film evidence is the reason, written before the change.

## Start from

`docs/reviews/review-v0.40.4.md` section 2; `docs/road-paint.md`, `docs/paint-survey.md`; `data/road_paint_survey.csv`
(locked rows: additions go in `data/paint_survey_additions.csv`); `pipeline/markings.py`. Runs after or with T-101 (yellow lines):
the same files.

## Acceptance

- A plan of the lap's paint at 49,500-49,800 against the two films
- Render 49,650 beside 2022 2,743.5 s and 2023 1,029.5 s
- The reason for each paint change in `docs/windows-findings.md`
- Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.4 (plan item 8)
- 2026-12-19: ready. 19 Dec map audit - the raw OSM extract has the tramway's level-crossing nodes at 49,641-49,646 (two on the course's line) and cattle grids at 49,645 and 49,648 (15 m off) and 52,223; none is read by the build
- 2026-12-19: claimed by bungalow (Opus agent)
