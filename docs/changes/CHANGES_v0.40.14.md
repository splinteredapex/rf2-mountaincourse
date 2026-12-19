# 0.40.14: patch on 0.40.13 (race-week dressing slice 3 with Milntown's mouth, the Bungalow as a junction)

Built 19 Dec 2026 (20:09 to 21:09, checks and renders to 21:20) from `staging-0.40` at `6dffcd2`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.13
(`docs/changes/CHANGES_v0.40.13.md`) plus the two changes below, each behind its own switches. The road's line,
heights, width, camber and surface are unchanged: all 401 `RaceSurface` objects are vertex for vertex those of 0.40.13.
It does **not** hold Sulby's church and corner, the Bungalow's signals and moved objects, the verge foot strip,
Governor's fourth part or film anchors slice 3 (merged 20:20 to 21:15): those are built as 0.40.15.

## What changed since 0.40.13

- **Race-week dressing, slice 3** (T-105; Chris, 19 Dec: dressing "wherever we're confident"): four bridge and wall
  ends cut back where a mouth opens (`scenery.bridge_parapet_mouth_cut`: **Milntown 36,886-36,897 R**, Greeba 10,576 R,
  Quarterbridge 1,950-1,957 L, Union Mills 4,174-4,177 R); Governor's rubble pillar, printed block and stub; and under
  `race_day.slice3` in `config/dressing.yaml`: the sentry box at 59,806 L, bales at the Bungalow, Sulby's yard panels,
  St Ninian's air fence, Barregarrow's blocks, five mouth closures (185 R, 3,867 R, 6,445 L, 8,562 L, 37,151 L), seven
  object pads and five empty scaffold stands. false on each = 0.40.13.
- **The Bungalow as a junction** (T-110): the forecourt 49,548-49,650 R as tarmac with its edge line, yellow box and
  rails, the kerbed island 49,652-49,683 R, the hatched triangle, Sulby Glen Road 7.3 m wide with its give-way, and a
  strip on the left 49,644-49,720. All of it drivable and flush. `scenery.bungalow_layout_t110` (false = 0.40.13).

## Checks against 0.40.13 (`tools/build_compare.py`; logs `out/logs/build_v0.40.14/`)

| | 0.40.13 | 0.40.14 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,032,005 / 733 | 1,033,973 / 734 |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Scenery objects | 12,691 | 12,712 |
| Collision, triangles / objects / without outline | 218,028 / 620 / 0 | 219,500 / 623 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.65 / 9.70 / 14.50 / 13.03 / 17.33 | the same |
| Edges standing on side-road tarmac, objects | 65 | 64 (2 new, 3 gone) |
| Piers / film piers / not joined to a wall / gates | 276 / 23 / 1 / 54 | the same |
| Speed-sign pairs not level | 0 | 0 |
| Fence doubles, left / right (m) | 178 / 114 | 206 / 114 |
| Fence open gaps, left / right (m) | 98 / 126 | 98 / 142 |
| Film check, all station-sides | 97.24 % | 97.23 % |
| Film check, height misses / runs of 30 m not agreeing | 21 / 20 | 21 / 20 |
| Pop-in, triangles switching in (p95) | 1,592 | 1,592 |

**The six marked lines, each traced:**

- **Fence doubles left +28 m, and 49,690 L and 49,700 L left "agree": a fault of the Bungalow's left strip.** The films
  show a low grass and heather bank there. The strip's tarmac replaces the bank and a second fence stands 2.2 m from the
  edge in front of the one at 10.6 m (49,690-49,718 L). To be put right in the road lane: end the strip near 49,688 or
  keep the bank.
- **Fence open gap right +16 m** (49,558-49,574): the forecourt's entrance, as meant.
- **36,890 R left "agree": Milntown's mouth is open, as the photos show, but the yellow pedestrian barriers the film
  shows across it are not drawn.** Passed to dressing slice 4.
- **8,570 L left "agree":** the new mouth closure's barrier against a film row that reads "open". The closure is seen in
  the films; the check compares a different thing. No change.
- **New on the tarmac, `Buildings_199` at 49,618-49,620 R:** the railway's board, now standing on the new forecourt.
  Moved back to 16 m in 0.40.15 (T-103).
- **Gone from the tarmac:** the wall end at Quarterbridge (1,950 L) and Milntown's wall across the mouth
  (36,887-36,892 R), as meant.

`feet_on_pad`: the new rows are the five mouth closures and the Bungalow's pieces (air fence 0.14 m low, a wall block
0.72 m proud, bales); the Bungalow's are put right by T-103 in 0.40.15. Verge geometry differs from 0.40.13 only at the
Bungalow (chunks 199 and 200).

**Seen in renders** (`work/review_builds/v0.40.14/`, private):
- 36,862: Milntown's mouth is open; the wall ends at a pier and the T sign shows beyond.
- 49,600 to 49,680: the forecourt is tarmac with the yellow box; the island is kerbed black and white; the hatched
  triangle and Sulby Glen Road's mouth read as a junction. **Still wrong in this build:** blue blocks along the course's
  edge and across the box, and the tramway's fence across the forecourt (both moved in 0.40.15); two rows of fence on
  the left from 49,690.
- 59,854: the rubble pillar and stub at Governor's; the block's print is cut (redone in 0.40.15).
- **59,854, not new:** the blue air fence on the left before the black-and-white kerb has ragged holes showing hedge.
  The same view of laps 0.40.11 and 0.40.13 shows it too, larger since the bush shapes. ESTIMATED cause: the hedge's
  bushes stand proud of the fence's face. Passed to dressing slice 4.
- 1,950, 10,570, 4,170: the three other wall ends are cut back cleanly. 24,160: Rhencullen's empty stand on the left.
- 15,795: a small patch of rock shows at the foot of the bank on the right. Slice 3 reported 37 bank faces turning
  from turf to rock at 15,799 L; whether this is the same patch is not traced.

## What to check in the game (when a later build is exported)

Milntown's mouth at 36,890 R: open, as the photos. The Bungalow: forecourt, island and Sulby Glen Road as a junction,
and nothing that catches a car on the new tarmac. Governor's: the pillar on the left before the dip.
