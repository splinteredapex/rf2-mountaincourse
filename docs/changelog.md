# Changelog: one row per build

Add a row when a build is backed up (`docs/build.md`). Newest first. "Driven" means Chris drove it in the game.
Detail per build: `docs/changes/CHANGES_vX.Y.Z.md` from 0.36.0; before that the CHANGES files are only on the gaming
PC in `out/logs/CHANGES_*.md` and inside each backup (`out/backup/build_lap_*/CHANGES.md`), not in git.
Rows up to 0.35.1 were compiled on 15 Dec 2026 from the handoff log (`docs/history/handoff-log-to-20261215.md`),
which has the figures in full.

Figures: worst 180-degree view at Track Detail Full (triangles / objects), texture total, film check
(edges % / buildings % / bare runs over 30 m).

| Build | Date | Exported | Driven | What it brought | Worst view | Textures | Film check | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.40.5 | 19 Dec | **not exported** | no | Patch on 0.40.4: Governor's roundabout as a layout, first part (ring pad, A18 entry, Governor's Road's divided entry; T-071); the hedges' road face shaded as leaf masses (T-091 part 2); Bray Hill's garden walls stop at the three side roads (T-099 part 2); the board at the Glen Auldyn Road corner (T-047). Checks: 5 objects off side-road tarmac, 0 new; two film rows in the opened mouths (560 R, 670 R) left agree; six hedge banks 0.04-0.25 m taller (height misses 14 to 20) | 1,025,877 / 726 | 2,090 MB | 97.2 / 88.3 / 21 | findings 19 Dec |
| 0.40.4 | 19 Dec | **not exported** | no | Patch on 0.40.3: the gateposts the films name are back (283 piers, 21 film piers); walls at the pavement where a mapped mouth cut them (T-090: four of seven cells proven on the lap); Glen Vine's terrace and Parliament Square's corner building at the pavement (T-100); the Gooseneck's inside as moor grass (T-064); Kate's cutting with outcrops and Laurel Bank's 4 m face (T-013); St Ninian's school (T-044); four false hedge mouths closed (T-099). First build read with `tools/build_compare.py` | 1,016,347 / 726 | 2,090 MB | 97.3 / 88.3 / 21 | findings 19 Dec |
| 0.40.3 | 19 Dec | **not exported** (0.40.4 replaces it) | no | Patch on 0.40.2: the dropped Braddan road's line kept clear of trees (leaf cost at 2.0-2.5 km back to 0.40.1's); Ramsey school's range, the Black Dub's sheeted building, the Crosby's corner (T-094); Braddan Bridge's white railing (T-097); Ballaugh's 30 pair joined, Glen Helen's 50, six singles shown single by the films (T-095); hedge off Governor's roundabout pad (T-098). Found in its checks: the final pier check took out 21 gateposts the films name | 1,018,963 / 726 | 2,090 MB | 97.2 / 88.3 / 21 | findings 19 Dec |
| 0.40.2 | 19 Dec | **not exported** (0.40.3 replaces it) | no | Patch on 0.40.1: Braddan Bridge without the two false mouths of a road that passes under it (T-093); hedge leaves kept off the edge line on narrow roads and the sod banks' level seam made ragged (T-091). Found in its checks: trees planted over the dropped road's line raise the leaf cost at 2.0-2.5 km by 10-22 % | 1,031,127 / 726 | 2,090 MB | 97.2 / 88.3 / 21 | findings 19 Dec |
| 0.40.1 | 19 Dec | **not exported** | no | Patch on 0.40.0 from its lap renders and review: the filling station after Parliament Square on a paved forecourt, its red band to the road, SPAR over a glazed shop front; the Crosby's red tree drawn red. Every check identical to 0.40.0 | 1,033,079 / 728 | 2,090 MB | 97.2 / 88.3 / 21 | findings 19 Dec (review-v0.40.0 covers the content) |
| 0.40.0 | 19 Dec | **not exported** | no | Chris's 33 points from the drive of 0.39.1: Signpost's give-way paint, Johnny Watterson's Lane and the Creg's Back Road as junctions, the Creg's open forecourt, race box and stand; hedges round 3 (bushes, soft collision), trees round 3 (open crowns, shade sheets), far hedges to 2 km, moor ground lit, Onchan's ground to 3.4 km; the Black Dub, the Crosby, the filling station, Ramsey school; stray piers and brown gates gone (336 lone piers to 2), the Mountain's marker posts on the right and one wire fence; sign pairs level; the Parliament Square lip gone | 1,033,079 / 728 | 2,090 MB | 97.2 / 88.3 / 21 | review-v0.40.0.md |
| 0.39.1 | 18 Dec | exported and installed 18 Dec, 20:36 | **18 Dec** (full lap; 33 points; fps lap 238 / 1 % low 144, 2.0-2.5 km 99) | Patch on 0.39.0 from its review: the turn onto the Nook lane a 46 m bend (was 18.7 m), Governor's hairpin back to the driven line (5.81 m at the pillar island), the A18 arm ends at the course. The road is identical to 0.38.0 outside 59,501-59,906 m | 1,010,862 / 715 | 2,073 MB | 97.2 / 88.4 / 20 | findings 18 Dec (review-v0.39.0 covers the content) |
| 0.39.0 | 18 Dec | **not exported** | no | The course on the Nook lane to Governor's with the A18 drawn beside it (the only road change; proved identical to 0.38.0 outside 59,519-59,907 m), the far land filled under the course (no more sea strips from the Mountain), hedges round 2 and green lowland verges, Parliament Square's shopfronts, small visible faults, cypress cards whole, tarmac grain. The worst view is now counted as the game draws it (ground to 3 km); by the old rule 1,535,213 / 1,052 | 1,013,313 / 717 | 2,073 MB | 97.3 / 88.4 / 20 | review-v0.39.0 |
| 0.38.0 | 18 Dec | **not exported** | no | Signpost Corner and Parliament Square as junctions, junction follow-ups, race boards moved off the mouths by the film's timing, hedges round 1, conifers and Ballacraine woodland, worn road paint, the Mountain's far views (40 km clip, masts, railway, coasts). The count below reads 1.2 % over the triangle budget, but that is a counting fault: the game draws ground only to 3 km (SEEN, T-059), so the real extra cost is about +20 far-land objects | 1,517,366 / 1,042 | 2,073 MB | 97.3 / 88.4 / 19 | review-v0.38.0 |
| 0.37.0 | 18 Dec | **not exported** | no | Junctions as junctions (Ballacraine, Quarterbridge, Braddan Bridge, Kirk Braddan), trees by film run with tree form v3, the Mountain's moor from measured colour and moor plants drawn to 400 m, six fixes from the 17 Dec drive, vertex colour written as a mode the game knows (ESTIMATED) | 1,315,154 / 874 | 2,064 MB | 97.3 / 88.4 / 20 | review-v0.37.0 |
| 0.36.0 | 17 Dec | yes, in ModDev | **yes, full lap 17 Dec** | The measured road (crests, 29 provisional short bumps, 25 banked bends), stone walls stone by stone, mossy rock banks, hedge depth, far hedge lines, fill-rate switch `card_hull`; race-day life off | 1,410,714 / 884 | 2,084 MB | 97.4 / 88.4 / 20 | review-v0.36.0 |
| 0.35.1 | 15 Dec | yes | **yes, full lap 15 Dec** | Patch: race barriers kept in front of backing edges, Laurel Bank 2023 anchor, bus bay | 1,274,643 / 911 | 2,205 MB | 97.4 / 88.6 / 20 | findings |
| 0.35.0 | 15 Dec | no | no | 2022 road-car film merged (paint, roadside rows, walls under growth, roadside objects); woods at every level | 1,289,761 / 912 | | | review-v0.35.0 |
| 0.34.1 | 15 Dec | no | no | Patch: hedgerow plant card UVs | | | 97.3 / 92.1 / 19 | findings |
| 0.34.0 | 15 Dec | no | no | review-v0.33.0 fixes | 1,285,286 / 907 | 2,211 MB | 97.3 / 92.1 / 19 | review-v0.34.0 |
| 0.33.0 | 15 Dec | no | no | review-v0.30.0 fixes, landmark passes C and D | | | | review-v0.33.0 |
| 0.32.0 | 15 Dec | no | no | Everything on: scenery IBL, 3D spectators and marshals, hedgerow plants, tree form v2, nine landmark remodels, release guard, fps kit | | | | review-v0.32.0 |
| 0.31.0 | 15 Dec | no | no | review-v0.29.0 fixes: Douglas house forms, sheets at film height, banner print | 1,244,558 / 893 | 1,711 MB | 96.8 / 92.1 / 20 | review-v0.31.0 |
| 0.30.0 | 14 Dec | no | no | review-v0.28.0 findings: speed signs, moor patches, pit exit, Braddan, Bray Hill | 1,244,715 / 891 | 1,710 MB | 96.8 / 92.1 / 20 | review-v0.30.0 |
| 0.29.0 | 14 Dec | yes | no | Filling stations and Spar, sign pads, the Nook, film edge heights, rule crowds 0.2 | 1,246,729 / 888 | 1,709 MB | 96.8 / 92.1 / 20 | review-v0.29.0 |
| 0.28.0 | 14 Dec | yes | no | Reverse sign check, start/finish crowd, Braddan, moor colour, offline renderer textures | 1,250,050 / 887 | 1,687 MB | 96.8 / 91.9 / 20 | review-v0.28.0 |
| 0.27.0 | 14 Dec | yes | no | Braddan and Ballacraine signs, Crosby shops, Governor's wall, corner boards films-only | 1,244,909 / 881 | 1,687 MB | 96.8 / 91.9 / 20 | review-v0.27.0 |
| 0.26.0 | 14 Dec | yes | no | Films-only sign audit, side-road stop lines, Kirk Michael, crowds by line of sight | 1,242,935 / 883 | 1,688 MB | 96.8 / 92.1 / 20 | review-v0.26.0 |
| 0.25.0 | 14 Dec | yes | no | Governor's roundabout and barriers, Nook blocks, far woodland, Kate's, Ginger Hall | 1,246,283 / 880 | 1,688 MB | 96.8 / 92.1 / 20 | review-v0.25.0 |
| 0.24.0 | 14 Dec | ? | no | Direction signs only where filmed, half-width give-ways, Manx flags, crowds follow the films | | | | review-v0.24.0 |
| 0.23.0 | 14 Dec | yes | no | Hedges by film class, Mountain Mile walls, poles from the films (`docs/changes/CHANGES_v0.23.0.md`) | 1,240,109 / 878 | 1,699 MB | 96.8 / 92.1 / 20 | review-v0.23.0 |
| 0.20.0 to 0.22.0 | 13-14 Dec | ? | no | AIW load stall fix, furniture audit, review fixes | | | | review-v0.20.0, -v0.21.0, -v0.22.0 |
| 0.19.2 | 13 Dec | yes | **yes, full lap 13 Dec** | Patch: scenery IBL off so the track loads | | | | `capture-review-0.19.2.md`, findings |
| 0.19.0, 0.19.1 | 13 Dec | yes | crashed on load | review-v0.18.0 fixes | 1,211,845 / 869 | 600 MB | 96.8 / 92.1 / 20 | findings |
| 0.18.0 | 13 Dec | yes | crashed on load | Village depth (windows, doors), far-hedge "green mass" fix, Windy and Creg order | 1,214,095 / 869 | 600 MB | 96.8 / 92.1 / 20 | review-v0.18.0 |
| 0.17.0 (was v16x) | 13 Dec | yes | no | Height profile lag fix and Chris's car heights, Gooseneck rebuilt | | | | |
| v16v, v16w | 13 Dec | yes | no | Photo-realism phase: two-level walls and hedges, near detail, tufts, road maps, IBL materials, landmarks | 1,218,225 / 870 | 588 MB | 96.8 / 92.3 / 21 | review-v16v, -v16w |
| v16s to v16u | 12 Dec | yes | no | Accuracy pass by sector, survey alignment, barriers and road age from the films, road shape eases, wear by road type | 1,207,784 / 1,163 | 485 MB | 96.6 / 89.5 / 22 | review-v16s to -v16u, road-shape-v16s, road-surface-v16s |
| v16r | 12 Dec | yes | no | Fixes from the v16q lap; look pass (leaf-scan foliage, photo stone) | | | | review-v16r |
| v16q | 11 Dec | yes | **yes, full lap 11 Dec** | Road paint from the continuous paint survey; v16p crash fixed | 1.21 M / 1,155 | | | review-v16q, run-v16q-captures |
| v16a to v16p | 10-11 Dec | some | v16h | First PBR road, 2025 dressing, start line moved, widths by film majority, kinks smoothed, film surveys begin | | | | review-v16a to -v16p |
| v15, v15.1 | 10 Dec | yes | yes | Layout files and road textures on v14 meshes; race start fixed (timing gates) | | | | review-v15 |
| v14 | 8 Dec | yes | yes (Runs 13, 14) | First build made on the gaming PC | | | | review-v14 |
| v13 | 8 Dec | no | no | Cloud handover baseline: collision meshes, hill fog | 1.08 M / 1,281 | 197 MB | | |
| v12 | 8 Dec | yes | yes (Run 12) | First full lap that loads and drives with AI; 234 fps median on the test PC | | 186 MB | | |
| v4 to v11 | to 8 Dec | yes | Runs 1 to 11 | Getting the lap into the game (`docs/windows-findings.md`) | | | | |

Reviews are in `docs/reviews/`. "findings" = a section in `docs/windows-findings.md`.
"?" and blank cells: not stated in the handoff log (look in the build's CHANGES or review).
