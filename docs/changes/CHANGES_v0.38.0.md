# 0.38.0: more junctions, hedges, the Mountain's far views, worn paint

Built 18 Dec 2026 (05:14 to 06:26) from `staging-0.38` at `338a1ae`. **Not exported, not installed: 0.36.0 is still in ModDev.**
Nothing here has been seen in the game. Every item has a switch in `config/`; `false` restores 0.37.0.
It holds all of 0.37.0 (`CHANGES_v0.37.0.md`), which was not exported either.

**Correction, 18 Dec 10:30 (T-059):** the "over budget" figure below is a counting fault, not a real cost. SEEN by rendering
0.36.0 both ways against three stills of the 17 Dec drive: the game draws ground, road and verges only to 3,000 m from each
piece's centre (the exported mesh's own range), in every build. The build's count assumed the far clip. So the course ground
13-40 km away was never drawn, and 0.38.0's real extra cost is the far land drawn to 41 km (about +20 objects in a view).
The same finding explains the blue strips seen from the Mountain: the sea showing through the far land's hole under the
course ground beyond 3 km. The fix (a fill under the course ground) is T-059, for 0.39.0.

## Junctions
- **Signpost Corner** (T-036): the A39 arm, its island and bollard. **Parliament Square** (T-035): the arms, the lamp
  island, chained bollards and six signal poles; the race barriers stay (`scenery.parliament_square_race_barriers`).
  Switches: `scenery.parliament_square_layout`, `junction_layouts.furniture`, `bollard_runs`, `scenery.junction_signs`.
- **Follow-ups from the 0.37.0 review** (T-055): Braddan Road's wall joined from 2,591 m; side-road tarmac 12 % darker;
  the Kirk Braddan signs moved to 2,767 L and 2,769 R; the Kennaa wall from 11,205 m; two survey rows corrected.
- **Race boards at the mouths** (T-056, `race_day.mouth_fixes`): boards and barriers at Quarterbridge, Braddan Bridge,
  Ballacraine and Signpost moved to where the 2023 film times them, so they no longer hide the new arms. Race-barrier
  metres in those sections 430 to 386. `docs/junctions/race-barriers-t056.md`. ESTIMATED: the 9 m set-back at Ballacraine.

## Beside the road
- **Hedges, round 1** (T-014, `scenery.hedges_v2`): billowed faces with depth, clipped ends, a cooler leaf tint, a new
  face texture; the plant guard now only moves cards, never cuts solid meshes. `docs/hedges.md`. A modest step.
- **Trees, round 2** (T-057, `scenery.conifer_form`): fuller conifers in place of the slim dark ones; the woodland on the
  approach to Ballacraine.
- **Worn road paint** (T-041, `markings.worn`): 21 stretches from the films where lines are grey, broken or dull (Bray
  Hill, Ballaugh Bridge, Ramsey). The Mountain and Quarterbridge stay crisp. Reason: `docs/windows-findings.md`.

## The Mountain's far views (T-052)
- The far clip plane from 13 km to 40 km (`far_view`), so the south of the island and the sea's horizon are drawn.
- Masts, the mountain railway and the coasts as far marks (`far_marks.masts`, `mountain_railway`, `coasts`).
- Haze reckoned from the Mountain (`far_land.mountain_haze`); moor verges no longer orange; the sea a deeper blue.

## Frame rate (estimates from the build, not a run)
- Worst view (Full) **1,517,366 triangles, 1,042 objects** at 2,000 m: **over the budget** of 1,500,000 by 1.2 %
  (0.37.0: 1,315,154 / 874). High 1,456,628, Medium 1,427,784, Low 1,324,140: within.
- **Cause as first read (wrong, see the correction above):** the course's own ground has no draw distance, so with the far clip at 40 km it
  is drawn 13 to 40 km away too: +185,008 triangles and about +160 objects at Quarterbridge, +207,000 at Ramsey. T-052
  counted only the far land (+25,000). Everything else in the busiest view is unchanged from 0.37.0.
- **Fallback, no export needed:** `far_view.enabled: false` in `config/track.yaml`, then `windows/layout_only.py`:
  the 13 km clip and 0.37.0's count. **Fix (T-059):** beyond 13 km draw a coarse fill in place of the course ground.
- Cut-out leaf area in view (`tools/alpha_cost.py`, screens): 13,850 m **14.12** (0.37.0: 12.96; 0.36.0: 21.50);
  13,500 m 14.76 (15.87); 2,250 m 9.70 (10.72); 2,000 m 10.07 (9.65).
- Textures 2,072.5 MB, 643 files (2,064.5 MB).

## Checks
- Tests 499 passed at the build's commit. Pre-flight: 0 problems. AI lap 18:44.0 (unchanged).
- Film check: edges 97.3 %, buildings 88.4 %, runs of 30 m or more not agreeing 19, 0 unclassified. Like for like with
  0.35.1: 97.39 to 97.31 %, 6 fixed, 15 regressed. New since 0.37.0, all at places changed on purpose: 1,970 R, 1,980 L
  and R, 12,270 L and R, 12,310 L (race boards moved by the film's timing; the check still reads the survey's old
  stations), 2,630 R, 38,170-38,180 R (Parliament Square: the pub front stands back; the shopfronts follow in the next
  build), 58,890 L (the A39 mouth is open where a bank stood). The check needs to read `mouth_fixes` (T-004).
- Heights within the film's class: 96.1 % of 8,823.
- Film coverage: left 82.7 % film, 10.9 % open on film, 3.3 % map; right 82.9, 12.0, 2.8. No bare run over 100 m.
- Road clearance: 3 overlaps of 0.10 m, all yellow barriers (17,422 and 17,427 L, 28,991 L), as before.
- Plants through boards and barriers: 22 places, 26 m (0.37.0: 23 / 26 m). 12 solid plants set back, none cut.
- Vertex colour: 48 materials `AlbedoMultiply`, 27 without, as 0.37.0 (ESTIMATED until seen in the game).
- Release check: not for a public release (partner boards), as every build.

## Not in this build (merged after it started; in the next)
- Parliament Square's shopfronts (T-054), hedges round 2 with green lowland verges and Handley's left opened (T-058).

## To check in the game
1. **Vertex colour first** (as 0.37.0): the two-minute Material Editor test in `docs/pbr-materials.md`, on one plain
   and one blend material, before installing.
2. **Frame rate at 2.0-2.5 km, 13-14 km and Ramsey (38-40 km)**, with `far_view` on and then off.
3. The Mountain: the sea and the south of the island from Windy Corner and Creg-ny-Baa; any flicker on the far coast.
4. Signpost Corner and Parliament Square as junctions; the boards at Quarterbridge and Ballacraine against memory.
5. Hedges at Glen Vine and Crosby; conifers at Braddan and before Ballacraine.
6. Worn paint at Bray Hill, Ballaugh Bridge and Ramsey: worn, not dirty; the Mountain's lines still crisp.
