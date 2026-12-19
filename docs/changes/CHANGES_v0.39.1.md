# 0.39.1: the Nook's turn as a bend, the hairpin as it was driven (patch on 0.39.0)

Built 18 Dec 2026 (12:19 to 13:18) from `staging-0.39` at `3e68b63`. **Exported and installed in ModDev on 18 Dec 2026 (18:22 to 20:36), on Chris's word, over 0.36.0:** 21,151 mesh files,
90 material files (48 with `AlbedoMultiply`), no size-limit or pre-flight failure (`out/logs/export_v0.39.1.log`).
Nothing here has been seen in the game yet. A fix-only rebuild of 0.39.0: everything in `CHANGES_v0.39.0.md` stands except
what is listed here. Found by the review of 0.39.0 (`docs/reviews/review-v0.39.0.md`); reason for the line change:
`docs/windows-findings.md`, "18 Dec, the Nook: a gentler turn onto the lane".

## What changed (config and data only)
- **The turn onto the lane at the Nook is a bend, not a flick.** 0.39.0 turned 45 degrees within 20 m (tightest radius
  18.7 m; the A18 has 122 m there) because it followed the map's join to the middle of the A18. The course now leaves the
  A18's line 17 m earlier (59,546.66) and meets the lane at its third mapped node: **46 m radius**. The AI's slowest speed
  there is 116 km/h (0.39.0: 90; 0.38.0 on the A18: 172). The 2023 film times the bike at about 125 km/h (ESTIMATED).
  ESTIMATED: the mouth's flare (the inside edge up to 3.7 m beyond the lane as mapped, over about 70 m).
- **Governor's hairpin back to the driven line** (`rejoin_before_m: 32`): within 0.45 m sideways of 0.38.0's from 59,845 m
  on; the road is 5.81 m wide at the pillar island (0.38.0: 5.68 m; 0.39.0: 5.25 m). AI at the hairpin 33.3 km/h (34.8).
- **The A18 arm** starts where the roads now part and ends at the course: the patch of tarmac it left inside the hairpin
  beside the pillar island is gone (`run_m: 288`). One pad of 1,942 m2.

## Proved on this lap build against 0.38.0's `centreline.csv`
- Line: moves only 59,501-59,906 m (largest 25.9 m at 59,628). Heights only 59,539-59,817 m (largest 1.54 m). Width only
  59,542-59,862 m. Camber only 59,521-59,728 m. Every other row of the lap is the same.

## Checks
- Tests 547 passed at the build's commit (one new: the entry no tighter than 40 m, the hairpin within 1 m of the line
  without the reroute, the pillar island no nearer than 4.3 m, nothing else on the lap moved). Pre-flight: 0 problems.
- AI lap 18:46.8 (0.39.0: 18:47.8; 0.38.0: 18:44.0).
- Worst view (Full, as the game draws it): 1,010,862 triangles, 715 objects at 2,000 m. Within budget at every level.
- Film check: edges 97.2 %, buildings 88.4 %, runs of 30 m or more not agreeing 20, 0 unclassified. Against 0.39.0:
  1 fixed, 2 regressed (59,560 L and 59,820 L, both on the changed stretch; T-066).
- Leaf area (screens): 2,000 m 9.37; 2,250 m 11.02; 13,500 m 14.44; 13,850 m 13.59; 59,700 m 17.04. They moved again with
  a change 57 km away: the woods reshuffle (T-065).
- Road clearance: the same 3 yellow barriers. Plants through boards: 29 places, 33 m. Textures 2,072.5 MB, 643 files.
- Offline renders at 59,515, 59,535, 59,555 and 59,850 m (`work/review_v0.39.0/v0391/`, private): the A18 runs on behind
  the closure, the lane bears right as a bend, the hairpin is clear round the pillar.
- Release check: not for a public release (partner boards), as every build.

## Known faults (as 0.39.0)
- The Arai boards and hedge on the right before the roundabout (59,820-59,846 m) are missing (T-066).
- The lane's width, heights, camber and the mouth's flare are estimates: no car pass can be recorded there, the lane is
  closed to the public (Chris, 18 Dec).
- The Swan's own front is not done (T-068). The cypress fix cannot be confirmed at Glen Vine until the woods hold still.

## To check in the game
As `CHANGES_v0.39.0.md`, with item 2 now: **the Nook should be a fast right-hand bend onto the narrower lane**, the A18
running on to the left behind the barriers; the hairpin at Governor's as it felt in 0.36.0.
