---
id: T-042
title: Quick fixes from the 17 Dec drive
lane: objects
sections: [1B, 1C, 2A, 2C, 3B]
priority: 1
status: checked
depends: []
owner:
branch: quick-fixes
needs_chris:
validated_by: Chris's drive
updated: 2026-12-18
---

## Objective

Six small faults, each seen or confirmed. Small edits in other lanes' files are expected here: agree them with any session at work.

## Start from

- **Zebra beacons in Kirk Michael have cube tops** (SEEN, 22,944 m): make them globes. `pipeline/signs.py` `_belisha`
- **Bus stop lettering** (Crosby 7,555-7,590 m L and others) faces the footway: turn it to read from the driver's seat. `pipeline/markings.py`, `bus_stop_bay`
- **Glen Vine crossroads, about 5,990 m:** a signal head is missing. The still shows a head on the right and a bare padded pole on the left. `data/raceday_survey.csv` pads, `pipeline/street_furniture.py` `traffic_signals`
- **The house before milestone 7, about 11,200 m L:** a white block sticks out. The 2023 film at 11,215 m has a low white wall with piers and a grey house set back: no porch (SEEN)
- **Grass through the boards after Sarah's Cottage, 15,841 m L** (SEEN). Check every board and barrier for the same
- **"Kestrel Insuraurance"** on the Parliament Square shop, 38,174 m (SEEN): `config/branding.yaml` spells it right, so the sign is drawn wrongly. Check every other sign for the same fault

## Acceptance

- [ ] Each fixed, with a render of the place
- [ ] The grass and lettering checks run over the whole lap, with the count found
- [ ] A test for the beacon shape and the sign lettering
- [ ] Validated by: Chris's drive

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-18: claimed by quick fixes agent
- 2026-12-18: merged. Merged by the coordinator (18 Dec, 447 tests pass). Five fixed, each behind its own switch; the Kestrel spelling is not a model fault (the seam between two screens crosses the sign in the still; panel, atlas, DDS and UVs all read 'Kestrel Insurance'). Pictures: work/quick_fixes_t042/renders/. To check on the lap build: build/lap/barrier_cleared.csv (lap count; holes above boards?), porches_no_room count. Not cut by the guard: tree crowns and bark at about 11 places.
- 2026-12-18: checked. In lap build 0.37.0 (18 Dec, not exported): tests 457, pre-flight 0, film check 97.3 / 88.4 / 20, reviewed in docs/reviews/review-v0.37.0.md. Not validated: needs Chris's drive.
