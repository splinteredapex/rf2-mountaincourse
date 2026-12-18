# 0.39.0: the Nook lane, the far land made whole, hedges round 2, shopfronts, tarmac grain

Built 18 Dec 2026 (10:45 to 11:43) from `staging-0.39` at `9d16c3c`. **Not exported, not installed: 0.36.0 is still in ModDev.**
Nothing here has been seen in the game. Every item has a switch in `config/`; `false` restores 0.38.0.
It holds all of 0.37.0 and 0.38.0 (`CHANGES_v0.37.0.md`, `CHANGES_v0.38.0.md`), which were not exported either.

## The road: the Nook to Governor's Bridge (T-037; the only change to the road)
- **The course runs on the lane** (Old Bemahague Road) from 59,564 to 59,854 m, not on the A18 (Chris, 18 Dec, on a card:
  "move onto the lane"). Switch `scenery.nook_lane`; `false` = the 0.38.0 course. Reason: `docs/windows-findings.md`, 18 Dec.
- **Proved on this lap build against 0.38.0's `centreline.csv`:** the line moves only between 59,519 and 59,907 m (largest
  25.3 m at 59,631), heights only 59,560-59,824 m (largest 1.5 m), width only 59,559-59,863 m, camber only 59,521-59,728 m.
  Every other row of the lap is identical. Stations are kept, so no survey or data file moved; the real path is 7 m longer.
- **ESTIMATED on the lane:** width 6.0 m (from 2023 film frames); heights joined between the measured ends, 0 to 1.5 m under
  the A18; camber by rule. Chris's car laps drove the A18, so its measured heights stay with the A18. A recorded pass on
  the lane is wanted (`docs/real-world-data-plan.md` B5).
- **The A18 is drawn beside the lane as the main road:** 7.3 m, centre dashes, kerbs, a footway, eight lamp columns
  (`data/junction_layouts.yaml` "The Nook and Bemahague Road"). The race-day closure stands across its mouth (moved 27 m,
  ESTIMATED). A painted mini-roundabout disc at 60,005 m (MAP).
- **The Governor's hairpin:** the line moves up to 1.7 m as the lane arrives at a new angle. The pillar island now narrows
  the road to 5.25 m there (0.38.0: 5.68 m): the island did not move with the line. To check against the films (T-066).
- **Not built yet (T-066):** the kerbed planted island with its black-and-white kerb, the timber fence on the lane's
  right, the fence along the A18, the roundabout's other arms.

## The far views
- **The far land is whole under the course** (T-059, `far_view.ground_fill`): the game draws ground, road and verges only
  to 3,000 m from each piece's centre (SEEN in three stills of the 17 Dec drive), and beyond that the sea showed through a
  hole in the far land: the blue strips seen from the Mountain in every driven build. The hole is now filled inside the
  55 far-land tiles, below the near ground: 12,236 triangles, no new objects. `false` = the hole, as 0.38.0.
- **ESTIMATED:** the 6 m the fill lies below the ground (so that it never flickers through), and that the step in the
  land about 3 km away does not show under the game's haze.

## Beside the road
- **Hedges, round 2** (T-058, `scenery.hedges_r2`): grouped growth, taller tall hedges (3.0 m), garden shrubs, and green
  lowland verges below the moor line (the verge there now drives as grass: `docs/windows-findings.md`). Handley's left is
  open grass to 18,545 m. `docs/hedges.md`.
- **Parliament Square's shopfronts** (T-054): the shopfronts on the square at 38,140 m. (Corrected after the review: the Swan's own front was not changed; that is T-035.)
- **Small visible faults** (T-007): Laurel Bank's face as a sod bank; the boxes on the hillsides gone (far hedge lines
  under 40 m dropped); wall ends closed under hedges; the wall on the approach to Ballacraine; a fence along the hotel.
- **Conifers** (T-060): the flat-sided cypresses are whole (the card box was older than the drawing); the texture build
  now stops when a drawing leaves its box.

## The road surface
- **Tarmac grain** (T-040, `texture_budget.items.tarmac_grain_t040`): fewer white flecks and no 2 m repeat. At the strong
  end of "slightly"; `light_gain: 1.5` is halfway back. `on: false` = 0.36.0's grain. Reason: `docs/windows-findings.md`.

## Frame rate (estimates from the build, not a run)
- **The count is now what the game draws** (ground to 3 km; the old rule is printed alongside). Worst view, Full:
  **1,013,313 triangles, 717 objects** at 2,000 m (0.38.0 on the same count: 995,742 / 710; 0.37.0: 983,273 / 680).
  High 953,145 / 708, Medium 933,663 / 684, Low 830,335 / 624. Budget 1,500,000 / 1,200: within at every level.
  By the old rule 1,535,213 / 1,052 (0.38.0: 1,517,366 / 1,042).
- Cut-out leaf area in view (`tools/alpha_cost.py`, screens): 2,250 m **11.88** (0.38.0: 9.70); 2,000 m 9.70 (10.07);
  13,500 m 14.16 (14.76); 13,850 m 13.33 (14.12); the Nook lane at 59,700 m **17.14** (18.53 on the A18). The woods still
  reshuffle between builds (T-065), which is why 2,250 m rose; the lane under its trees is the leafiest view checked.
- 21,146 meshes, 16,847,057 triangles. Textures 2,072.5 MB, 643 files (unchanged).

## Checks
- Tests 546 passed at the build's commit. Pre-flight: 0 problems. AI lap 18:47.8 (0.38.0: 18:44.0; the lane).
- The first start of this build stopped at the junction step: a geometry clean-up returned nothing for the Nook's 285 m
  A18 pad, on the lap only. Fixed (`close_slivers` checks its result; an empty pad now stops the build with its name).
- Film check: edges 97.3 %, buildings 88.4 %, runs of 30 m or more not agreeing 20, 0 unclassified. Like for like with
  0.35.1: 97.38 to 97.28 %, 6 fixed, 18 regressed. New since 0.38.0: 59,540 and 59,550 L (the closure moved to the A18's
  mouth; the 2023 film's stations at the Nook look 25-30 m early, T-066) and 59,830 R (see "Known faults").
- Heights within the film's class: 95.8 % of 8,820.
- Film coverage: left 82.6 % film, 11.0 % open on film, 3.3 % map; right 83.0, 12.0, 2.8. No bare run over 100 m.
- Road clearance: 3 overlaps of 0.10 m, all yellow barriers (17,422 and 17,427 L, 28,991 L), as before.
- Plants through boards and barriers: 26 places, 33 m (0.38.0: 22 / 26 m; the plants moved, T-065).
- Vertex colour: 48 materials `AlbedoMultiply`, 42 without; all 90 material files identical to 0.38.0 (ESTIMATED until
  seen in the game).
- Release check: not for a public release (partner boards), as every build.

## Known faults
- **59,820-59,840 m right:** the Arai boards, blocks and hedge that 0.38.0 had on the right before the roundabout are
  missing or stand back (the film shows them: 2023 onboard at 59,820). T-066.
- The lane's width, heights and camber are estimates until a pass is recorded on it.

## To check in the game
1. **Vertex colour first** (as 0.37.0): the two-minute Material Editor test in `docs/pbr-materials.md`, on one plain
   and one blend material, before installing.
2. **The Nook:** the turn right onto the narrower lane with the A18 running on to the left; the lane's gradient; the
   hairpin entry at Governor's (it should feel as before; the road is 0.4 m narrower at the pillar island).
3. **From the Mountain** (Bungalow to Creg-ny-Baa): no pale blue strips in the land towards Onchan and Douglas; no
   flicker in valleys 2-5 km away or on the coasts; whether the land steps about 3 km away.
4. **Frame rate** at 2.0-2.5 km, 13-14 km, Ramsey (38-40 km) and on the Nook lane (59.6-59.8 km).
5. Tarmac: fewer white flecks, no pattern repeating; say if it went too far.
6. Hedges at Glen Vine, Crosby and Handley's; the green lowland verges; cypresses at Glen Vine (5,920 m left).
7. Parliament Square's fronts; Laurel Bank's face; the wall before Ballacraine.
8. As 0.38.0: Signpost Corner and Parliament Square as junctions, worn paint, the far coast.
