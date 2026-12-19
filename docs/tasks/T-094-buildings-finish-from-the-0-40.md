---
id: T-094
title: Buildings finish from the 0.40.0 review - Ramsey school's range, the Black Dub's sheeted building, the Crosby corner, the pier at 38,859
lane: objects
sections: [1B,2A,3B]
priority: 2
status: in-progress
depends: []
owner: buildings-r3 (Opus agent)
branch: buildings-r3
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

What the review of 0.40.0 found left over on the buildings Chris named (T-086, T-045):
- **Ramsey Grammar School, 37,700:** the long range is a bright, even red-brick block, more prominent than the film's
  low brown-buff range; the corner has a white rubble wall where the film shows a dark pier and a hedge
  (`work/buildings_r2_t086/school/sheet_school_small.jpg`).
- **The Black Dub, 14,500 R:** the film's grey sheeted building with its own board is a dark stepped stand in the model.
- **The Crosby, 7,650 R:** a stone stub stands alone on the grass at the side road's corner (in 0.39.1 too); the grey
  palisade has 14 vertices on the side road's tarmac at 7,665 (`walls_on_pad.py`).
- **38,859 L:** a rubble pier taller than the grey rendered wall it ends (`work/review_v0.40.0/reviewer/v_38859.png`);
  19,995 L is the other pier `lone_piers.py` still lists.
- **A pale grey curved roof-like shape** behind the houses at about 38,200 R, not identified (`v_38150.png`).
- **"Famous house missing on way to Ramsey":** waits on Chris naming it.

## Start from

`config/landmarks.yaml` (the entries behind `ramsey_school_r2`, `black_dub_house`, `crosby_pub_r2`);
`docs/landmarks/`; the sheets in `work/buildings_r2_t086/` and `work/black_dub_t045/`; `docs/piers-and-gates.md`.

## Acceptance

- A sheet for each place: film frame beside render
- `tools/lone_piers.py` 0 not joined; `tools/walls_on_pad.py` nothing at 7,665
- Section triangles not up
- Validated by: Chris's drive

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.0 (plan items 10)
- 2026-12-19: claimed by buildings-r3 (Opus agent)
