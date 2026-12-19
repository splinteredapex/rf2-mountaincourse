# The Bungalow: station forecourt, Sulby Glen Road and the tram crossing, junction plan (T-110)

**Record, 19 Dec 2026.** The Bungalow, lap 49,550-49,720 (map = lap + about 6 m here). The course runs south-west over
the Snaefell Mountain Railway's level crossing (T-104: the course's own paint and grooves, 0.40.13). On the right lie
the tram station's forecourt and, beyond a kerbed grass island, Sulby Glen Road (A14) joining at an acute angle; on the
left a narrow tarmac strip beyond the edge line. Layout `The Bungalow` in `data/junction_layouts.yaml`, behind the
switch `config/course.yaml` `scenery.bungalow_layout_t110` (false = the Bungalow of 0.40.13: grass from the right edge
line, the map's 49,575 R service mouth and the 7 m rule ribbon for Sulby Glen Road). Method: `docs/junction-layouts.md`.
Reasons and the before/after numbers: `docs/windows-findings.md` "19 Dec, 19:03". No course paint, line, height,
width, camber, surface or grip changed.

![Plan](bungalow-plan.png)

Plan drawing from the section build (north up, metres from the layout's centre; dark grey the course, light grey the
pad, green the island). Lines from OpenStreetMap, (c) OpenStreetMap contributors, ODbL.

Sources: SEEN = 360 lap film 2025 3,142-3,152 s (yaw 84 = 45 degrees right of forward, -16 = 55 left), Mountain film
2025 312-320 s, 2022 car film 2,739-2,747 s, 2023 onboard 1,026.7-1,031 s; frames in `work/bungalow/` (private).
MAP = OSM extract of 17 Dec 2026 (the forecourt's parking polygon, the station lane, the grass island, Sulby Glen Road,
the rails). ESTIMATED = rule or judgement.

## What is drawn

| Part | Lap stations | SEEN | Drawn (ESTIMATED where not seen) |
| --- | --- | --- | --- |
| Forecourt apron | 49,548-49,600 R | wide tarmac apron beyond the solid edge line (360, 2022, 2023) | eased from 2.5 m at 49,548 to 10 m at 49,575, 10-11 m to 49,596; the map's service way taken into it |
| Station forecourt | 49,596-49,650 R | tarmac to the blue fencing in front of the station, its own white line | to 17-18 m out, to the station's palisade (29 m) at 49,634-49,648; own edge line 9.6-11.8 m out |
| Yellow box | 49,634-49,650 R | yellow criss-cross box over the rails | TSRGD 1043, 4.6-11.4 m out; "AHEAD ONLY" and the arrow not drawn |
| Tram rails | 49,630-49,650 R | the rails cross the forecourt | the map's light-rail lines on the pad: grooves, field joint, rail heads |
| Island | 49,652-49,683 R | grass, black-and-white painted kerb | kerbed 0.12 m (height ESTIMATED), the map's polygon |
| Lane round the island | 49,639-49,671 R | the lane runs on behind the island | 6.4 m (the map's service way, 3.2 m each side) |
| Hatched triangle | 49,662-49,690 R | white hatching, solid outline | TSRGD 1040, stripes 2 m apart at 45 degrees |
| Sulby Glen Road | 49,690-49,700 R | acute mouth, give-way pair, triangle, centre line | 7.3 m, give-way at 5.5 m, triangle; held level 35 m, then the ground at no more than 5 % |
| Left strip | 49,644-49,716 L | tarmac beyond the solid edge line, wide by the crossing, narrowing from about 49,700 to a 0.5 m margin by 49,719 (360 3,149-3,152.5 s; 2022 2,746 s); a grass bank about 1 m behind it from about 49,700; one wire fence 8-12 m back | 1.3-1.8 m beyond the course's edge to 49,696, then 1.7 m at 49,700, 1.25 m at 49,704, 0.75 m at 49,708, 0.3 m at 49,712, nothing by 49,716 (T-061, switch `scenery.bungalow_left_strip_t061`; ESTIMATED +-0.5 m, +-5 m along). No mouth on the course; the survey's bank drawn behind it (`edges_behind`); the ground held only under it and 1 m beyond |

**Drivable, not fenced.** Every part is tarmac flush with the course's edge (the pad meets the edge at its height; no
kerb, `kerbs: none`), because the films show it open and a car leaving the line there runs on tarmac. A 0.3 m skirt
(`edge_skirt_m`) closes the pad's outer edge where it sits over the held ground. The race-week blocks, bales and
fencing on the forecourt are the objects lane's (`config/dressing.yaml`, T-105).

**Ground.** `corridor.ground_shapes` 49,380-49,600 R (a 0.23 m bank with a 25 m fade) used to bury the forecourt pad;
`build_track.py` now lays the layout's level over the bank where the two meet, for layouts with
`over_ground_shapes: true` only (this one); every other layout is unchanged.

## T-061 (19 Dec, lap 0.40.14 fault): the left strip

Lap 0.40.14 had two wire fences at 49,690-49,718 L (2.2 and 10.6 m back) and no bank there: the strip's mouth rows kept
the survey's bank out and the old roadside log's fence filled the gap at 2.2 m. Now (switch
`scenery.bungalow_left_strip_t061`) the strip is shorter and narrower as the films show it, makes no mouth, and the
survey's bank stands behind it (`edges_behind`); one fence, the mapped one at about 11 m, then the bank's own from 49,716.
Reasons and numbers: `docs/windows-findings.md` 19 Dec 21:52.

## Checks (section build 48.9-50.2 km, 19 Dec)

- Switch off: `track.obj` and `scenery.obj` byte-identical with the base. Switch on: the six RaceSurface objects
  identical; only verge chunks re-heighted beyond the edges; no new paint on the course.
- `pad_on_road` 0. `walls_on_pad` 2: the railway board landmark at 49,625 R (objects lane, brief below).
- 180-degree view: 49,560 121 to 128 objects, 105 k to 109 k triangles; 49,650 100 to 106 objects, 101.5 k to 104.8 k.

## Open

- "AHEAD ONLY" lettering and its arrow on the forecourt: read (T-061, 360 3,145.0-3,145.5 s, yaw 84-92: AHEAD then ONLY
  and one straight-ahead arrow with its tip at the yellow box, in the lane between the course's edge line and the
  forecourt's own line, for traffic heading towards the box), not drawn: one film only, placement not within 2 m. A photo
  of the lane with the box's near edge would settle it (docs/windows-findings.md 19 Dec 21:52).
- Outlines of the forecourt and the strip are ESTIMATED from the map and the films' parallax; a car run or survey
  would fix them.
- Objects lane (T-105 briefs): signals at 49,622 L, 49,655 L and 49,660 R; the blocks, bales and blue fencing on the
  forecourt (their feet sit 0.07-0.14 m into the pad; a `bld_wall` part 0.7 m over it); the railway board at 49,625 R
  stands on the forecourt (the film has it on grass, further out); the `_tramway` ballast and rails under the pad; the
  sign at 49,680 and a furniture wall at 49,668 over the island.
- Edge lane: the 2022-survey wire fence 49,550-49,580 R conflicts with the film's apron (now cleared by the pad). The
  left fence at 2.2 m (lap 0.40.14: the old roadside log's, at the strip's edge) is gone with T-061.
