---
id: T-101
title: Yellow lines - where they run, where they stop and how they sit at the kerb
lane: road
sections: [all]
priority: 1
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-19
---

## Objective

Chris, 19 Dec, about 08:15: "Also review our placement of yellow lines". The yellow lines are film-surveyed already
(`data/road_paint_survey.csv` kind `yellow`: 186 rows from the 2023 onboard and the 2022 car film), and 0.40.4 draws
6.1 km of them (left 3.66 km, right 3.08 km). MEASURED from the survey, the reasons to doubt it: (1) 14 km of each side
is `unclear` (the film could not tell) and is drawn as none; (2) the lines fall in four clusters only (0-5 km 3.1 km,
Kirk Michael 1.9 km, Sulby 0.5 km, Ramsey 1.15 km) with **none at all** at 5-20 km (Union Mills, Glen Vine, Crosby,
Ballacraine), 25-30 km (Ballaugh) or 55-60.8 km (Hillberry, Signpost, Governor's, Glencrutchery Road); (3) only two
films were read, and one is a wide-lens onboard at racing speed; (4) nothing checked how they sit: 0.25 m inside the
road edge by rule (`markings.py` `yellow_inset_m`), cut at every mapped mouth, with no end bars.

Review where they run and stop, single or double, per side, against more than one film, and how they are drawn at the
kerb, at mouths, bus stops and crossings. Then correct the survey and the drawing rule.

## Start from

`docs/paint-survey.md`, `docs/road-paint.md`; `data/road_paint_survey.csv`, `data/paint_survey_additions.csv`,
`data/paint_survey_holds.csv` (hand-set, must survive); `pipeline/markings.py` (the yellow rule from line 699);
`config/track.yaml` `markings`. Films: the 2022 car film (low camera, best for paint), Harrison 2025, the 2023 onboard.
A change to road paint needs its reason in `docs/windows-findings.md`: Chris's request of 19 Dec is the reason.

## Acceptance

- An audit file with every stretch checked: station from/to, side, what the survey says, what each film shows (time), verdict
- Every `unclear` stretch in a built-up place resolved from a second film, or marked "no film shows it"
- Sheets at 12 places (film frame beside render) covering each cluster and each empty stretch
- The drawing checked at the kerb, at junction mouths, bus stops and crossings, with the faults counted
- Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-19: opened by the coordinator from Chris's message of about 08:15
