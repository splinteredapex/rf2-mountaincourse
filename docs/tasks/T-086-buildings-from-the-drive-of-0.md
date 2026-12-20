---
id: T-086
title: 'Buildings from the drive of 0.39.1: the Crosby pub, Ramsey school, the petrol station after Parliament Square, the house before Ramsey'
lane: objects
sections: [1B, 3B]
priority: 2
status: checked
depends: []
owner:
branch: buildings-r2
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Crosby pub needs building properly", "Ramsey school is underdeveloped", "Petrol station after parliament square needs improving", "Famous house missing on way too Ramsey" (which house: asked on a card). Also still open from 17 Dec: no branding at the Black Dub building in Glen Helen (T-045). Real names and signs may be reproduced (Chris, 13 Dec), source noted.

## Start from

- `docs/landmarks/`, `config/landmarks.yaml`, `pipeline/landmarks.py`; T-068 shows the method (the Swan, `model: blocks`)
- The Crosby (pub) at about 7.4 km; Ramsey Grammar School at Schoolhouse Corner, about 38.5 km; the filling station on Lezayre Road or Parliament Street side: find it in the films
- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each

## Acceptance

- [ ] Each building rendered beside its film frame
- [ ] Texture cost stated; one switch each
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-18: ready. Card, 18 Dec - Chris skipped the question of which house is the famous one missing before Ramsey. Ask again in plain words; do the other three buildings meanwhile.
- 2026-12-18: claimed by buildings-r2 (Opus agent)
- 2026-12-19: merged. merged (buildings-r2 0692526; for the final 0.40.0 lap). Crosby moved 24 m to the 2022 car film and rebuilt as blocks (crosby_pub_r2), Ramsey forecourt branded Manx Petroleum with broad red band, emblem, approach pole sign and SPAR fascia (ramsey_fuel_r2), Ramsey Grammar School old hall and long range as blocks (ramsey_school_r2); section triangles -2,468 at the Crosby and +1,376 at Ramsey, objects unchanged, panels 85,308 px in the existing bld_brand atlas; SPAR fascia unconfirmed in render, red tree still green, gate piers and showroom open; sheets in work/buildings_r2_t086. Still open - the famous house before Ramsey (which one - ask Chris in plain words)
- 2026-12-19: checked. 0.40.0 - renders at 7,640, 37,700 and 38,205 show the Crosby, the school and the filling station's band and pole sign; the forecourt is still grass and the SPAR fascia hangs clear (0.40.1)
- 2026-12-19: checked. 19 Dec about 10:00 - Chris - the famous house on the way to Ramsey is none of the named houses the map has within 30 m of the road between Ballaugh and Ramsey (Elmville, Ballacowell, Kella Mills, Brookdale, Brookville, Ballahowin, Riverside, The Rectory, The Elms, Briarfield, The Beeches, The Auburns). Still deferred - do not ask again until he names it
