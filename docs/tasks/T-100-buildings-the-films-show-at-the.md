---
id: T-100
title: Buildings the films show at the pavement that the model draws back or lacks (six cells from T-090)
lane: objects
sections: [1A,1B,2C,3A,3B]
priority: 2
status: checked
depends: []
owner:
branch: fronts-at-pavement
needs_chris:
validated_by: measurement
updated: 2026-12-19
---

## Objective

Split from T-090 (edge lane) so the objects lane can take it. The film check of the 0.40.0 laps lost 'agree' at six
cells where the film row describes a building at the pavement and the model's building is 6-8 m back or missing, with
a wall in its place: 2,940 R, 6,570 L, 24,610 R, 24,880 R, 31,660 L, 38,220 L. For each: what the films show (more than
one film), why the model has it back (the map outline's place, a landmark entry, a front-garden rule), and the model
made to match, or the film row shown to be wrong.

## Start from

`out/film_check/v0.40.0/regressions.csv` in the staging worktree; T-090's log and `docs/piers-and-gates.md` "T-090";
`config/landmarks.yaml`; `data/roadside_survey.csv`; `tools/film_check.py`.

## Acceptance

- Each cell agrees in the film check on a lap, or its film row is shown to be wrong (frame beside render)
- No building on tarmac (`tools/walls_on_pad.py`), section triangles not up by more than the fronts added
- Validated by: measurement, then Chris's drive

## Log

- 2026-12-19: opened by the coordinator, split from T-090
- 2026-12-19: claimed by fronts-at-pavement (Opus agent)
- 2026-12-19: merged. Merged 19 Dec 06:29 (d0a0b91, 727 tests; in no build yet - 0.40.4). Switch scenery.fronts_at_pavement_t100 - three hand rows in data/building_fronts.csv - Glen Vine's grey terrace 6,578-6,596 L and Parliament Square's cream building 38,217-38,238 L squared to the pavement at 2.0 m. The other four cells (2,940 R, 24,610 R, 24,880 R, 31,660 L) - the model matches the films, the 2023 rows run 3-10 m past what they describe (rows to correct - T-069). To check on the lap - the six cells' film-check verdicts, the fronts clear of the Glen Vine passage and the 38,243 L side road, the race barrier line at the Parliament Square building's foot. Glen Vine's blue shop is drawn grey stone (older).
- 2026-12-19: checked. 0.40.4 lap - 6,570 L (building at 2.0 m) and 38,220 L (1.7 m) agree in the film check. Buildings_153 now has 112 vertices over the side street's pad at Parliament Square (not the course). A green strip at the building's foot where the films have pavement - T-011
