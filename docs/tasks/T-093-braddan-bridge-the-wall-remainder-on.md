---
id: T-093
title: Braddan Bridge - the wall remainder on the junction tarmac and the pier at 2,650 R
lane: road
sections: [1A]
priority: 2
status: checked
depends: []
owner:
branch: braddan-wall
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, driving 0.39.1: "Wall sticking out at jubilee oak". T-087 (in 0.40.0) cut the wall on the junction tarmac from
296 vertices (2,641-2,663 m) to 98 (2,654-2,657 m R, up to 1.2 m high: `walls_on_pad.py`), and a stone pier stands
alone at 2,650 R (`work/review_v0.40.0/reviewer/v_2650.png`). The wall is in the junction layout's `walls`, beside the
course. Trim it off the Braddan Road tarmac and put the pier on a wall end or take it away. Also there: 10 cm of
footway 0.34 m inside the edge at 2,644 R (`pad_on_road.py`, in 0.39.1 too).

## Start from

`data/junction_layouts.yaml` "Braddan Bridge (Jubilee Oak)"; `docs/junctions/` Braddan page; T-087's log; the 2022
car film and Chris's aerial of Braddan Bridge (observation only).

## Acceptance

- `tools/walls_on_pad.py`: nothing at 2,640-2,665; `tools/pad_on_road.py`: nothing at 2,644
- Render at 2,650 beside the film frame
- The road's line, heights and paint unchanged (AI lap time identical)
- Validated by: Chris's drive

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.0 (plan items 3)
- 2026-12-19: claimed by braddan-wall (Opus agent)
- 2026-12-19: merged. merged (braddan-wall 6a1bca3, 679 tests). The wall on tarmac was the bridge's LEFT parapet standing in a 7 m mouth the side-road rule opened for the map's TT Access Road, which passes UNDER the course (map layer 0 under the bridge's layer 1); both mouths dropped behind scenery.braddan_access_road_under (false = 0.40.1). Section 2.35-2.95 km - walls_on_pad 2 objects to 0, triangles 316,676 to 285,308, worst view 282,224 to 251,262; course vertices identical. pad_on_road now measures against the drawn road (the 2,644 R footway is on the junction's tarmac, not the carriageway); both tools print the side and read section builds. To prove on a lap
- 2026-12-19: checked. 0.40.2 lap (19 Dec 05:32) - no wall on tarmac between 2,300 and 3,000 m (0.40.1 had 98 vertices at 2,654-2,657); renders at 2,650 clean both sides. Found on the same lap - trees planted over the dropped road's line raised the leaf cost at 2,000 / 2,250 m from 10.25 / 9.96 to 11.30 / 12.12; fixed for 0.40.3 by scenery.dropped_road_keep_clear (section 10.13 / 9.93). To prove on the 0.40.3 lap, then Chris's drive.
