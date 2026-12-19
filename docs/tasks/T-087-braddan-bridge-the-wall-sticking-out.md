---
id: T-087
title: 'Braddan Bridge: the wall sticking out at the Jubilee Oak'
lane: road
sections: [1A]
priority: 2
status: checked
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Wall sticking out at jubilee oak". T-034 drew Braddan Road's retaining wall and T-055 joined it from 2,591 m; a wall end or the join now stands out into view or into the road at the oak.

## Start from

- `data/junction_layouts.yaml` "Braddan Bridge (Jubilee Oak)" `walls`; `docs/junctions/braddan.md`
- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each (about 2.6 km)

## Acceptance

- [ ] The wall as the 2023 film shows it at the oak, render beside frame
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-18: ready. From T-080 - at 2,645 R a footway corner of the Braddan layout stood 9.4 cm above the road 0.59 m inside the edge (fixed with kerbs_clear_of_course). That may be part of what Chris saw as the wall sticking out; check the wall itself in his stills.
- 2026-12-18: merged. On grip-and-events (coordinator, 18 Dec). Cause MEASURED in 0.39.1 - Braddan Bridge's right parapet (Walls_011_bld_stone and its coping, from the map's bridge 2,638-2,702) ran from 2,641 to 2,663 R across the Braddan Road junction's tarmac, up to 2.8 m into the pad, 1.2 m high, two boards on it; the pad came with T-034 so 0.36.0 had the wall but no tarmac under it. Fix - config/landmarks.yaml style for the bridge, right run from 2,671 where the 2023 film has the parapet (74.6-75.2 s the mouth open, 79.2 s the parapet); switch scenery.braddan_bridge_right_run. New check tools/walls_on_pad.py (walls, hedges, buildings standing on tarmac) - 130 objects lap-wide in 0.39.1, list in work/walls_on_pad/v0.39.1.txt, passed to T-083. Not yet in a lap build; no render beside the frame yet.
- 2026-12-19: checked. 0.40.0 - wall vertices on tarmac at Braddan 296 (2,641-2,663) to 98 (2,654-2,657); the rest to judge in the drive
