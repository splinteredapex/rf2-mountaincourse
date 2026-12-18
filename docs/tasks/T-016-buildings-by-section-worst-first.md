---
id: T-016
title: Buildings by section, worst first
lane: objects
sections: [all]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: reviewer against the film frames
updated: 2026-12-18
---

## Objective

125 of the 1,077 buildings the films saw are missing within 45 m, and others have the wrong front. Work by section, nearest the road first.

## Start from

- `accuracy_buildings_missing.csv` in the newest film check; `docs/sections.md`
- `data/building_fronts.csv`, `docs/model-makeovers.md`, `docs/landmarks/`

## Acceptance

- [ ] Each missing building is built or explained
- [ ] Buildings present at 95 % or more in the section taken
- [ ] Triangle and object budgets hold
- [ ] Validated by: reviewer against the film frames

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: ready. Seen beside the 2022 and 2023 films at Ballacraine while reviewing T-009: the former hotel renders lilac and is white in the films; the farm building on the left at 12,219 m is drawn two storeys high and is long and low in the films
- 2026-12-18: ready. SEEN 18 Dec (work/quarterbridge_t033/kb_new.jpg): Kirk Braddan church, a large stone church with a tower on the left at about 2,750 m in both films, is not in the model. A landmark at a junction: high on the list.
- 2026-12-18: ready. CORRECTION 18 Dec (review-v0.37.0 2.3): Kirk Braddan church is NOT missing. It is in landmarks.csv at 2,794 m, 42 m left, and shows in the lap render; the section render the coordinator looked at had no landmarks. Also from the review (5.3): house family tints (a strong teal, blue and olive fronts) will show in the game for the first time with vertex colour on; if Chris finds them strong, desaturate by about a third towards the films' pastels (pipeline/styles.py, data/building_fronts.csv). Wait for his look.
