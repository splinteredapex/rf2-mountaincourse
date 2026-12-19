---
id: T-080
title: The bump on the exit of Parliament Square
lane: road
sections: [3B]
priority: 1
status: checked
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Bump on exit of parliament square need removing". Find it in the built heights (about 38,150-38,400 m): a bump from his recorded car laps (then it is real, and he is asking for it out: say so on a card before removing it), or one made by the junction pad, a crossfall ramp or a join of two height sources (then it is ours: remove it). Reason for any change to the heights goes in `docs/windows-findings.md`.

## Start from

- `build/lap/centreline.csv` of 0.39.1 against 0.36.0's (he did not report it on 17 Dec, so compare: the road was proved unchanged outside the Nook, so look at the pad, kerbs and collision too)
- `docs/car-run-20261216.md`, `data/road_profile.csv` (private); `out/rf2_state_20261218_2056.csv` shows the car's own heights and speed there
- T-035 (the square's layout, merged in 0.38.0) and its pad at the course's edge

## Acceptance

- [ ] The bump located to the metre with its height and source
- [ ] Removed if it is ours; a card to Chris if it is measured
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-18: merged. Found and fixed by the coordinator, 18 Dec. MEASURED in the 0.39.1 lap (tools/pad_on_road.py) - object SideRoads_153_pavement, a footway corner of the Parliament Square layout (added in 0.38.0), stood up to 8.0 cm above the road at 38,180-38,181 m, 1.94-3.13 m left of the centre line, 1.71 m inside the edge. Not in 0.36.0; the road's own heights there are identical to 0.36.0 and hold no bump. Cause - a kerb line ending beside the course turned towards it and its 2 m footway ran on into the carriageway. Same fault, new since 0.36.0 - Braddan 2,645 R (9.4 cm, 0.59 m in; near the Jubilee Oak, see T-087), the Nook 59,566 L (10 cm) and 59,823 L (6.4 cm). Fix - junction_layouts.clear_of, switch scenery.junction_layouts.kerbs_clear_of_course. On the lap's course arrays - 7 footway points inside the course before (deepest 1.72 m), 0 after, all eight layouts. To check - tools/pad_on_road.py on the next lap build. Older and not fixed here (road_mouth pieces 2-4 cm proud, in 0.36.0 too) - 806-894 R, 1,692 L, 33,029 L, 55,428 L - noted on T-010.
- 2026-12-19: checked. 0.40.0 - pad_on_road 9 objects to 5, the 8 cm lip at 38,180 gone
