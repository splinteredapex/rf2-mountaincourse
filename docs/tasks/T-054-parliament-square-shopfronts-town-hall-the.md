---
id: T-054
title: 'Parliament Square shopfronts: Town Hall, the Central, Kestrel, the hutch, the Trawlerman'
lane: objects
sections: [3B]
priority: 2
status: in-progress
depends: []
owner: shopfronts agent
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
