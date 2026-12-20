---
id: T-103
title: Sulby crossroads - St Stephen's church with its spire, the corner shop, two lone piers
lane: objects
sections: [3A]
priority: 2
status: checked
depends: []
owner:
branch: sulby-church
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-20
---

## Objective

Review of 0.40.4 (finding 8): Sulby crossroads has lost its church. St Stephen's, with its spire, is drawn as a plain
two-storey stone block (2022 car film 1,769.2 s), and two rubble piers stand alone on the right corner. Build the church
on its map outline with its spire and pointed windows; the pink-awning shop at the near right corner; check the two piers
against the films.

## Start from

`docs/reviews/review-v0.40.4.md` section 2; the landmark method in `docs/landmarks/` (St Ninian's, Ramsey school);
`config/landmarks.yaml`; `docs/piers-and-gates.md`. Films: 2022 car film about 1,766-1,772 s, the 2023 onboard, Harrison.

## Acceptance

- Render 30,915 beside 2022 1,769.2 s, before and after
- Triangles added stated; no new lone pier
- Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.4 (plan item 6)
- 2026-12-19: claimed by sulby-church (Opus agent)
- 2026-12-19: released: Merged 19 Dec 20:19 (e65817c, 972 tests) - the church is Sulby Methodist (the review's St Stephen's is the white chapel at 31,166) - blocks model with tower, 8-sided slate spire to about 17.5 m, lancets, traceried gable, porch (about 1,100 triangles; trees cleared 30,938-30,985 R so it shows); corner house as April 2025 (the pink-awning shop of 2022-23 not drawn); the two lone piers were a mapped wall and a rule return, both removed, low white wall drawn. Also the Bungalow - three signals (49,622 L, 49,655 L, 49,660 R), tramway fence, ballast and rails off the forecourt, railway board to 16 m, blocks and bales set back across the station front, race runs stand on a pad's own height lap-wide (race_runs_on_pads_t103). Switches in config/course.yaml scenery, false = 0.40.13. Lap 0.40.15 must show - spire above the trees from 30,860, no stubs at the corner, open crossing at the Bungalow, feet_on_pad lap-wide no worse. Left - notice board, corner piers and gate, hedge ends 3 m short of the white wall, spire a little stubby
- 2026-12-19: merged. Waits for lap 0.40.15
- 2026-12-19: checked. Lap 0.40.15 - the spire shows above the trees from 30,860, the church reads with tower, lancets and porch, the stubs are gone; the Bungalow's crossing and forecourt clear, three signals, blocks behind the apron; Braddan's bales on their pad (race_runs_on_pads). Film check loses 49,590-49,620 R where its rows expect the blocks at the road's edge (T-069). Not driven. Card waiting - the corner shop with the pink awning or the 2025 house
- 2026-12-20: checked. Chris, 20 Dec 06.00 (card) - Sulby's near right corner stays the 2025 house
