---
id: T-089
title: Re-anchor the 2023 onboard over 58,250-58,520 (it runs about 50 m late at Cronk-ny-Mona)
lane: road
sections: [4D]
priority: 2
status: merged
depends: []
owner:
branch:
needs_chris:
validated_by: measurement
updated: 2026-12-19
---

## Objective

Every survey row of the 2023 onboard between lap 58,250 and 58,520 describes the place about 50 m before it (found in
T-081, 19 Dec: its frame at "58,440" is the 2022 car film's 58,390; the build's alignment check prints
`video_2023 junction 58442 R +71 m`). T-081 replaced the right side and the course's paint by hand. Re-anchor the film
there so the left side (the lay-by's edge line, the drive with the ball-finial pier at about 58,415 L, the 2023 edge
rows) moves to its place as well, and the hand fixes can be checked against it.

## Start from

`data/film_anchors.csv`, `data/film_alignment.csv`, `tools/film_survey.py`; `docs/junctions/cronk-ny-mona.md`;
`docs/windows-findings.md` (19 Dec, night). The 2022 car film is right here: use it as the reference.

## Acceptance

- The 2023 film's frames at 58,300, 58,390 and 58,440 show the same places as the 2022 car film's at those stations (within 10 m).
- The alignment check no longer reports the junction at 58,442 R as more than 15 m off.
- The rows tagged `[before Cronk-ny-Mona 0.40]` and the T-081 edge fixes are reviewed against the re-anchored rows.
- Road paint that moves is listed with its reason in `docs/windows-findings.md`.

## Log

- 2026-12-19: opened by the coordinator from the T-081 hand-back (Cronk-ny-Mona)
- 2026-12-19: review-v0.40.0 plan 6 - after the re-anchor, the left side at Cronk-ny-Mona (lay-by, drives, the pier at 58,415 L); the six film-check cells lost at 58,320-58,380 must agree again
- 2026-12-19: ready. review-v0.40.4 (finding 2, plan 3) - Cronk-ny-Mona's course paint does not show on the lap - renders at 58,280 and 58,330 have plain centre dashes where the 2022 car film at 3,150.4 s has the ahead-and-right arrow and the lane line; the arrows sit at 58,320 only. Plot Markings_234 and the arrows in plan against the 2022 frames at 3,148.7-3,164.0 s; move the rows if they are 30-40 m late; then the left side (lawn, lay-by, wall and hedge)
- 2026-12-19: ready. 19 Dec placement audit (docs/film-placement-audit.md) confirms it - the 2023 onboard is 37-63 m late at 58,263-58,555 (Johnny Watterson's Lane reads +65 m raw against +5 m in the car film); proposed anchors in the doc, to be second-read before applying (T-108)
- 2026-12-19: merged. done within T-108 (film-anchors, 1f58081) - 2023 anchor 1195.70 s = 58,332 retired, 1197.67 s = 58,365 (Johnny Watterson's Lane) and 1201.46 s = 58,555 added, the rows over 58,250-58,520 re-placed (the right hedge row 58,337-58,428 now 58,290-58,372) and the Cronk-ny-Mona opening drop re-keyed 58,442 to 58,387. To check on lap 0.40.10 - section film check fell 87.8 to 80.5 per cent there because that hedge row now lies inside the junction layout where the frame shows open verge
- 2026-12-19: merged. Lap 0.40.10 - Cronk-ny-Mona hatching and arrows ahead of the junction in the render at 58,380; cells 58,280 L, 58,330 R and 58,390 R do not agree and a 30 m fence double stands at 58,290-58,320 L - stays merged, to be checked in the next T-108 slice
