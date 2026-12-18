---
id: T-054
title: 'Parliament Square shopfronts: Town Hall, the Central, Kestrel, the hutch, the Trawlerman'
lane: objects
sections: [3B]
priority: 2
status: checked
depends: []
owner:
branch: shopfronts
needs_chris:
validated_by: Chris's drive through the square
updated: 2026-12-18
---

## Objective

The square's layout is right from 0.38.0 (T-035), but its buildings are flat white or pastel boxes. The films show real fronts: the Town Hall, the Central, Kestrel Insurance, the hutch and the Trawlerman, with shop windows, fascias and signs. Real names may be reproduced (Chris, 13 Dec).

## Start from

- `work/junction_briefs/parliament-square.md` and its frames (private); `docs/junctions/parliament-square.md`; `work/parliament_t035/final_films_barriers.jpg` (films beside the model)
- `data/building_fronts.csv`, `config/branding.yaml`, the brand atlas in `pipeline/textures.py`; `tools/sign_lettering_check.py`
- The 2022 car film's placing runs 15 to 25 m late in the square: place from the 2023 onboard and the map

## Acceptance

- [ ] Each named front beside its film frame: storeys, bays, window and door pattern, fascia colour and lettering
- [ ] Signs read correctly (`tools/sign_lettering_check.py`), source noted
- [ ] Triangles and objects within budget; one switch
- [ ] Validated by: Chris's drive through the square

## Log

- 2026-12-18: opened by the coordinator from what T-035 left for the objects lane
- 2026-12-18: claimed by shopfronts agent
- 2026-12-18: merged. Merged by the coordinator (18 Dec, after the 0.38.0 build had started: goes into the build after). Switch scenery.ps_shopfronts (false = the 0.38.0 square). Kestrel Insurance moved to its real place (R, 38,150-165) with red fascia, frame and door under a cool grey three-floor gable house; LUXE (navy fascia); the hutch (grey timber fascia); a low white shop and a pale yellow house at the exit; the Ramsey Trawlerman (cream, quoins, canted corner, Fish & Chips); the Town Hall entrance (round-headed window over doors, navy board); the Central's gable lettering. Section view: 179 -> 180 objects, 303,067 -> 301,733 triangles, 0 MB. sign_lettering_check: 50 of 54 panels, 0 differ. Wall colours depend on vertex colour; fascias, signs, doors and frames are in textures. Pictures: work/shopfronts_t054/render/final_*.jpg. ESTIMATED: house depths and pitches, the boutique's name, the Trawlerman's letter colour. Not changed: the Swan, the rest of Parliament Street, the corner houses. Some rule 'white' houses render green or olive offline (vertex tint: see T-016).
- 2026-12-18: merged. Review of 0.38.0, plan item 14: when built, check the Town Hall's clock gable and the Swan's cream front against 2023 775.7 s (38,140 m).
- 2026-12-18: checked. 18 Dec, coordinator. In builds 0.39.0 and 0.39.1 (not exported). Checks pass, see docs/changes/CHANGES_v0.39.0.md, CHANGES_v0.39.1.md and docs/reviews/review-v0.39.0.md. Not seen in the game.
