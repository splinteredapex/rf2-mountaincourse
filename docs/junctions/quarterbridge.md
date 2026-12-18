# Quarterbridge: junction plan (T-033)

**Record, 18 Dec 2026.** Two mini-roundabouts 45 m apart where the course turns right from Quarterbridge Road (A2)
onto Peel Road (A1) west. At the first (map node on our line at 1,947.7 m) Peel Road (A1) leaves south over the
Quarter Bridge towards Douglas; at the second (1,993.0 m) New Castletown Road (A5) leaves south-west. The Quarterbridge
pub stands between the two side roads. Each mini-roundabout is its own layout in `data/junction_layouts.yaml`
(`Quarterbridge (Peel Road)`, `Quarterbridge (New Castletown Road)`), behind the switch `scenery.junction_layouts`
(false restores 0.36.0). Method: `docs/junction-layouts.md`. The pub: `docs/landmarks/quarterbridge.md`
(`pipeline/quarterbridge.py` draws only the pub and is not changed).

![Plan, Peel Road](quarterbridge-peel-road-plan.png)
![Plan, New Castletown Road](quarterbridge-new-castletown-road-plan.png)

Plan drawings from the section build (north up, metres from each mini-roundabout's map node; dark grey the course,
light grey the pad, orange the corner fillets, white the painted disc, pale blue the refuge island lifted for
racing, red the signal poles). Lines from OpenStreetMap, (c) OpenStreetMap contributors, ODbL.

Sources: SEEN = 2022 car film (open roads) 149-162 s, 2023 onboard (race day) 51-60 s, Chris's two aerial screenshots
of 13 Dec (looked at against the mapped pub and our stations, +-3 m; never traced or committed). MAP = OpenStreetMap
extract of 17 Dec 2026. ESTIMATED = rule or judgement.

## What was wrong in 0.36.0

Chris, 17 Dec: "Quarterbridge roundabouts not aligned properly". In the section build of 0.36.0's code:

- The side roads were map ribbons with bellmouths on the ground model, with no kerbs, footways or markings of their
  own; New Castletown Road's mouth read as an empty corner.
- The second disc was painted at 1,989 m, 3.5 m left, 3.0 m across. The aerial puts it at about 1,993.5 m, 4.3 m
  left, about 4 m across; the 2023 onboard has it beside the rider at 58.57 s (1,995 m); the map node is at 1,993.0 m.
- The first disc (1,950 m on the line, 3.5 m) was already right (map node 1,947.7 m, aerial, 2022 153-155 s).
- The course's line: an overlay of the build on the map registers to about 1 m; the line runs about 2 m smoother than
  the mapped line between 1,955 and 2,000 m. No line error to correct.

## Arms

Levels are metres above the section's datum (`build/qbbr/junction_layouts.csv`).

| Arm | Width | Modelled | Level at the course edge | At 60 m | Steepest | Give way | Footways | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Peel Road (A1, south over the Quarter Bridge) | 7.0 m ESTIMATED (two lanes SEEN 2022 155.6 s) | 144 m | 18.29 | 17.50 (0.79 m down) | 2.9 % (ESTIMATED: held level 25 m, the river flat; SEEN 2022 153-156 s one level sheet) | two broken lines 9 m out and a triangle (aerial 13 Dec, +-1 m; triangle by rule) | both sides 2.0 m (MAP shared ways; widths ESTIMATED) | line MAP ways 1163678480, 28708923 |
| New Castletown Road (A5) | 8.0 m ESTIMATED (aerial: two entry lanes, one exit) | 154 m | 17.00 | 16.07 (0.93 m down) | 3.0 % (ESTIMATED; SEEN 2022 159-162 s and 2023 58-59 s the mouth level with the course) | two broken lines 10 m out (aerial 13 Dec) | 2.0 m pub side, 2.5 m far side (MAP; widths ESTIMATED) | line MAP way 82694283 |
| Quarterbridge Road (the course in) and Peel Road west (the course out) | the course | | | | | course paint unchanged (below) | the course's own | the course |

## Islands, corners, furniture, markings

| Item | Value | Source |
| --- | --- | --- |
| First disc | 1,950 m on the line, 3.5 m across | SEEN aerial 13 Dec, 2022 153.3-154.7 s, 2023 55.0 s; MAP node 1,947.7 m; size ESTIMATED |
| Second disc | 1,993.5 m, 4.0 m left, 3.8 m across | SEEN aerial 13 Dec (4.3 m left, 4 m across against its 5 m scale bar), 2023 58.06-58.57 s; MAP node 1,993.0 m |
| Raised domes, circulating arrows round the discs | not drawn | SEEN 2022 153-155 s (a raised white centre, three arrows): open |
| Refuge island on the course at 1,964 m | recorded, not drawn (lifted for racing) | MAP crossing island; SEEN 2022 157.5-160.2 s (kerbed, white and yellow keep-left bollards); SEEN 2023 56.8-58.1 s, gone on race day |
| Corner Quarterbridge Road / Peel Road south | 10 m | SEEN aerial, a wide sweeping kerb on the cafe's side; radius ESTIMATED |
| Corner Peel Road south / the course out | 5 m | MAP footways round the pub's yard; radius ESTIMATED |
| Corner New Castletown Road / Peel Road west | 9 m | SEEN aerial, a long sweeping kerb; radius ESTIMATED |
| Corner the course in / New Castletown Road (the pub's side) | 6 m | MAP footways round the pub's wing; radius ESTIMATED |
| Pelican crossing on New Castletown Road | studs and both stop lines at 51.5 m; signals at 54.4 m (nearside, facing traffic in) and 43.6 m (facing traffic out), red | MAP nodes 9895780118, 10819879773, 10819879774; heads and red aspect ESTIMATED (road closed) |
| Centre lines on both arms | warning modules 30 m, then lane modules | TSRGD 1004/1008 by rule (ESTIMATED) |
| What stands on each corner | the pub between the arms (unchanged), the cafe side kerb and footway, grass and trees beyond the far footways | MAP and SEEN films; buildings and trees not changed by this task |

## Paint on the course changed here

- The second disc moved from 1,989 m, 3.5 m left, 3.0 m to 1,993.5 m, 4.0 m left, 3.8 m.
- Nothing else: the hatched area, the course give-way lines and triangles between the discs (1,962-1,982 m) stay as
  the 13 Dec paint pass drew them from the aerial.

Reasons in `docs/windows-findings.md`, 18 Dec, Quarterbridge.

## Budget

Section build 1.25-3.45 km, per 180-degree view every 50 m (`tools/view_budget.py`): before, max 471 objects and
752,699 triangles; after, max 474 objects and 756,745 triangles (+4 objects, about +4,000 triangles). The lap's worst
view (2,250 m, 1,410,714 triangles) can see Quarterbridge: it stays under 1.5 M.

## Acceptance (T-033)

| Item | State | Evidence |
| --- | --- | --- |
| Both minis on their map points, entries line up with the arms | met, within the sources' +-3 m | first disc 2.3 m past its node (aerial and films agree); second 0.5 m past its node and 4 m left, as the aerial shows; each arm's line is the mapped road's and meets its disc (plan drawings above; overhead render beside the map, `work/quarterbridge_t033/render/ov_q1_qb.png`, not committed) |
| Reads as the real junction at walking pace | mostly | kerbs, footways, level arms, give-way lines and triangle, the crossing and its signals; open: the discs' domes and arrows, the side roads' own signs, the refuge island's ghost on race day |
| Side by side with films from three points | done | `work/quarterbridge_t033/qb_new.jpg` (2022, 2023, render at 1,916, 1,931, 1,961, 1,981, 1,991 m; not committed) |
| Within budget, one switch | met | +4 objects, about +4,000 triangles; `scenery.junction_layouts` |
| Chris's drive | open | |

## Open

- Chris's drive.
- The circulating arrows and the raised white centres of the discs; the side arms' give-way and mini-roundabout signs
  (signs lane).
- The race-day barriers across the side-road mouths stand as in 0.36.0 (barriers stay, Chris 15 Dec); from the
  approach they hide much of the opened-up mouths, as at Ballacraine.
