---
id: T-090
title: Walls the films show at the pavement that the model draws 5-7 m back (shown when the stray piers went)
lane: edge
sections: [all]
priority: 2
status: in-progress
depends: []
owner: walls-at-pavement (Opus agent)
branch: walls-at-pavement
needs_chris:
validated_by: measurement
updated: 2026-12-19
---

## Objective

The film check of the 0.40.0 laps lost 'agree' at about 15 cells where the film row describes a wall at the pavement
or the road edge and the model's nearest wall is 5.6 to 9.9 m back. In 0.39.1 a stray gate pier standing 0.6 m off the
edge counted as that wall; T-083 took the piers away or moved them onto the real wall, so the gap now shows. The wall
itself was never right. Draw each wall where the film has it.

Cells (lap station, side; film note): 300 L (stone wall about 1 m); 5,810 R (garden walls with hedge atop); 6,400 R
(white painted low wall); 13,760 R (slate stone wall with timber gate); 15,460 R (pale mortared stone wall at the car
park entry); 17,750 L (dry stone wall about 1.2 m); 20,900 R (white-painted bridge parapet); 23,290 R (white rendered
wall with garden); 24,610 L (slate stone wall); 38,830-38,840 R (low rendered wall with railings). Building cells of
the same kind: 2,940 R, 6,570 L, 24,610 R, 24,880 R, 31,660 L, 38,220 L (a building at the pavement; the model's is
further back or missing).

## Start from

`out/film_check/v0.40.0/regressions.csv` in the staging worktree of the build (columns built_now, built_before, film
notes); `tools/film_check.py`; `config/course.yaml` `scenery.survey_edge_fixes`; T-070 (walls built lower than the
films) and T-008 (film walls the model lacks) are neighbours: check they do not already cover a cell.

## Acceptance

- Each cell above agrees in the film check, or its film row is shown to be wrong (frame beside render)
- No new wall on tarmac (`tools/walls_on_pad.py`), no lone pier (`tools/lone_piers.py`)

## Log

- 2026-12-19: opened by the coordinator from the film check of the 0.40.0 lap builds
- 2026-12-19: review-v0.40.0 plan 7 - take building fronts with the walls (6,570 L and 24,880 R want a building at the pavement where the model has a wall 6-8 m back); 16 of the 31 lost cells are this pattern
- 2026-12-19: claimed by walls-at-pavement (Opus agent)
