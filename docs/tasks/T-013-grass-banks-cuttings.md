---
id: T-013
title: Grass banks and cuttings
lane: edge
sections: [all]
priority: 2
status: in-progress
depends: [T-007]
owner: banks-2 (Opus agent)
branch: banks-2
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-20
---

## Objective

22 km of banks stand 0.9 m from the road and read as smooth slabs. The ground comes from a 30 m grid that cannot hold a bank. Give them measured or film-read height and slope, and broken faces.

## Start from

- `docs/focus-areas.md` ring 3; `docs/scenery.md` "Edge faces v2"; plan part 2 item 2
- Bank heights per side from the 2022 car film into `data/edge_heights_film.csv` (24 rows today)
- Mountain banks draw ochre sand where the film is green, 47,840 R; 15,250 L is flat and lime (`docs/reviews/review-v0.36.0.md` 5)

## Acceptance

- [ ] Height and slope per run with source and error
- [ ] Renders at 10 places across the lap beside the film
- [ ] No gap between road, verge and bank in the collision mesh
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: no longer waits for the road width work (T-006, lowered)
- 2026-12-18: review-v0.39.0 plan 10. Laurel Bank 13,700-13,760 L now reads as a 1 m hedge (T-007 made it a sod bank). The films show a steep 3-4 m earth-and-rock face with grass and ferns (2022 car film 838.5 s, 2023 onboard 283.1 s). Render 13,720 beside them.
- 2026-12-19: review-v0.40.0 plan 9 - Kate's Cottage cutting 53,600-53,800 L is a sheer smooth grey rock face about 3 m high with a hard top line (v_53700.png); check against the 2023 onboard, grass and heather over the rock if the film shows it
- 2026-12-19: claimed by cuttings (Opus agent)
- 2026-12-19: ready. Two places merged 19 Dec 06:22 (46e59cb, 723 tests; in no build yet - 0.40.4). Switches scenery.cutting_outcrops (rock in outcrops over about 35 % of a rock_cutting run, heather between - applies to every Mountain rock cutting, proven at Kate's 53,640-53,790 L only) and scenery.laurel_bank_face (13,700-13,760 L a 4.0 m mossy rock face, was 1.8 m; one row in data/edge_heights_film.csv). Feet unchanged. Collision NOT checked (collision.py does not run on sections) - check on the lap at both places, and the step at 13,700 and 13,760. LEFT - Kate's outcrops are flat slabs with level tops (two-row face, lichen, heather over the top); Laurel lacks pale rock patches and ferns and should run on to 13,790; the rest of the task's 22 km of banks.
- 2026-12-19: ready. 0.40.4 lap - Laurel Bank reads 3.4 m of the 4.0 m wanted (was 1.8), collision closed; Kate's cutting is a heather slope but its outcrop renders as one flat grey slab at 53,720 - give outcrops a broken outline and face
- 2026-12-20: claimed by banks-2 (Opus agent)
