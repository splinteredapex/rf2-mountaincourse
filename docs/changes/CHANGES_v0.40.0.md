# 0.40.0: Chris's drive of 0.39.1 answered: junction paint, hedges, trees, far views, buildings, piers and gates

Built 19 Dec 2026 (02:11 to 03:05) from `staging-0.40` at `51176c5`. **Not exported, not installed:** ModDev still
holds 0.39.1. Nothing here has been seen in the game. Every change is on by default behind its own switch; the switch
and what `false` restores are named with each item. Source of the list: Chris's 33 points after driving 0.39.1 on
18 Dec (`docs/windows-findings.md`, "18 Dec, evening"). Two laps of the same version were built first as trials
(23:43-00:40 and 01:11-02:06) while the last element sessions finished; their checks found the faults listed below,
which were fixed before this build. Logs: `out/logs/build_v0.40.0/` (`final/` is this build).

## What changed, by Chris's points

### Junctions and road paint (reasons in `docs/windows-findings.md`, 18 Dec night and 19 Dec night)
- **Signpost Corner** ("lots of overlap at the moment, give way line is too late"): one row of give-way blocks about 3 m
  before the disc, no triangle, a splitter hatch on the approach and a square-ended hatch after it, a give-way line for
  the oncoming entry (ESTIMATED by rule). SEEN 2022 car film 3,187-3,189 s and 2023 onboard 1,210 s. Switch
  `markings.signpost_040` (false = the paint of 0.39.1).
- **Johnny Watterson's Lane at Cronk-ny-Mona** ("Review junction at the top of Johnny Watterson"): a wide kerbed mouth
  with footways, a give-way line, a refuge with a lit keep-left bollard and a lamp; grass, a low wall and a clipped hedge
  on the right where a hedge bank ran across the mouth; white bungalows where two-storey houses stood; the misplaced
  stone shelter (the "lone pier") gone. The course's paint there now comes from the 2022 car film, because the 2023
  onboard runs about 50 m late between 58,250 and 58,520 m (T-089 opened to re-anchor it): a right-turn lane with
  arrows, the second hatched island at 58,395-58,440. Switches `scenery.cronk_ny_mona_layout` and
  `markings.cronk_ny_mona_040`. `docs/junctions/cronk-ny-mona.md`.
- **Creg-ny-Baa** ("stone walls in front of Creg ny Baa, the back-road junction and the other building on the left",
  T-085): the dark rubble walls on the pub's forecourt are gone and the forecourt is open tarmac; the Back Road (B12)
  is a junction with an open apron, a low curved rubble wall on its north corner, a stop line and its own centre line;
  the race box (brown, wide upper windows, green fascia) and the stepped stand stand on their mapped footprints where
  a white rule house and a pale cabin stood. No course paint changed. Switches `scenery.creg_pub_front`,
  `creg_back_road_layout`, `creg_race_box_stand`. `docs/junctions/creg-ny-baa-back-road.md`.
- **Parliament Square's exit bump** (T-080): the 8 cm lip of footway inside the carriageway at 38,180 m is gone
  (`tools/pad_on_road.py`: 9 objects on 0.39.1, 5 here, none of them new; the lip at the Creg's Back Road, 55,428 m, went with the new junction).
- **Black-and-white kerbs** (T-061, part; left out of the first issue of these notes, review-v0.40.0): raised
  black-and-white kerbs at Signpost Corner on the right (58,855-58,928 m) and at Parliament Square (38,088-38,205 m R,
  38,103-38,135 m L), SEEN in the 2023 and 2025 onboards; painted kerbs sit on the pavement's own kerb and stop at
  junction mouths. Switch `scenery.junction_bw_kerbs`.
- **Braddan Bridge** ("Wall sticking out at jubilee oak", T-087) and **Ballacraine's sunk barriers** (T-082): as merged
  on 18 Dec.

### Hedges and trees
- **Hedges round 3** ("too blocky and underdeveloped"): the road face of every uncut hedge is a row of bushes with
  hollows between them, the foot hangs over its bank instead of meeting it on a ruled line, thorn and bramble stand out
  of the top every 12-34 m. 70,142 m of hedge face. Switch `scenery.hedges_r3` (false = 0.39.1's hedges). `docs/hedges.md`.
- **Hedge collision** ("too strong", T-079): leaves give; banks and walls stay hard. New here: the leaves' collision
  outline is drawn in 0.3 m and simplified to 0.4 m (`collision.hedge_leaf_inset_m`, `hedge_leaf_tol_m`), so the
  leaning bushes neither bring the collision nearer the road nor add collision triangles.
- **Trees round 3** ("interlocking slats"): open crowns (leaf drawings with gaps, no texels on cut lines), cards lit
  as a rounded crown, one hue per crown. Switch `scenery.crown_open`. `docs/trees.md`.
- **Tree shade** ("still flickering", T-038): a tree's shadow caster is two flat sheets under its crown, so a crown no
  longer shades its own leaf cards. ESTIMATED that this is the flicker he sees. Switch `scenery.tree_shade_sheet`.
- **Stable woods** (T-065): trees are placed with per-place random numbers, so a change 50 km away no longer
  reshuffles a wood. This build is the one-off reshuffle.

### Far views
- **Gooseneck** ("see through / late to draw", T-077): the moor ground is back on the lit shader with its vertex
  colour (`pbr.scenery.moor_ground_legacy.enabled: false`).
- **Far scenery after Ballagarey pops in** (T-078): far hedges draw to 2 km (`performance.draw_m.FarHedges`, was 800 m).
- **Buildings floating on the sea from Kate's Cottage** (T-078): the ground under Onchan's far houses is drawn to
  3.4 km (`far_view.ground_reach`; needs the export to take effect).
- **Shrubs popping in, and shrubs over the Mountain** (T-076): as merged on 18 Dec.

### Buildings and roadside objects
- **The Black Dub** ("Still no branding"): the white two-storey house facing the approach with its black
  "theblackdub" board, porch and white stacks, the long low white building, an open forecourt. Switch
  `scenery.black_dub_house`. `docs/landmarks/black-dub.md`.
- **The Crosby** ("needs building properly"): moved 24 m to where the 2022 car film has it, rebuilt with its porch,
  bay, white and brick stacks; the pole sign reads THE CROSBY; the garden open from the corner. Switch
  `scenery.crosby_pub_r2`.
- **The filling station after Parliament Square**: Manx Petroleum's broad red band, emblem and pole sign, a white shop
  with a SPAR fascia (the fascia is not confirmed in a render). Switch `scenery.ramsey_fuel_r2`.
- **Ramsey Grammar School** ("underdeveloped"): the dark-brick hall with arched windows and the long two-storey range
  with its window band. Switch `scenery.ramsey_school_r2`.
- **Stray gate piers, brown gates, the Black Hut gate** (T-083): a pier stands only at the end of a wall, in that
  wall's stone or white; a gate is drawn only where a film note names one, galvanised unless the note says timber
  (pale weathered grey) or white; the Black Hut gate (47,468 L) is weathered grey on a grey post. Switch
  `scenery.piers_gates`. `docs/piers-and-gates.md`.
- **The Mountain's edge** ("more regularly spaced white posts", "two layers of wired fencing", T-084): marker posts on
  the right only, about 50 m apart on the Mountain Mile and 40 m from the Bungalow to Keppel Gate, as counted in 12 runs
  of the 2023 onboard; the left row and the log's extra posts are gone. One wire fence where the film and the map drew
  the same one (0.39.1 had 4.5 km of doubled fence on the right); the fence the film shows at 44.6-45.8 km R is drawn;
  breaks only at lay-bys, the Mountain Box, the Black Hut and the Bungalow. Switches `scenery.mountain_marker_posts`
  and `scenery.mountain_one_fence`. `docs/mountain-edge.md`.
- **Road signs** (T-075): pairs level, Highway Code variants, the Mountain's race-period signs covered: as merged on
  18 Dec.

### Platform
- **Stills with HDR left on** (T-088): `capture_lap.ps1 -Hdr` tone-maps the capture; the test bed's `--keep-hdr` uses
  it. The default still switches HDR off until the live test (`python windows/hdr_capture_test.py`) has run on awake
  screens.

## Found on the trial lap and fixed before this build
- The scene-file step stopped on every build after the far-views merge (a local named like a function in
  `rf2_files.py`); fixed, with a test.
- Hedges round 3 took the collision mesh from 217,153 to 276,670 triangles; with the coarser leaf outline it is 220,999.
- The Nook's east fence (T-066) crossed the mouth of the side lane; it now starts past it.

## Checks
All run on this build; 0.39.1's figures are from the same tools on its backup.

| Check | 0.39.1 | 0.40.0 |
| --- | --- | --- |
| Tests (`pytest -q tests`) | 631 passed | **673 passed, 2 skipped** |
| Worst 180-degree view, full detail | 1,010,862 triangles, 715 objects at 2,000 m | 1,033,079 triangles, 728 objects at 2,250 m (budget 1.5 M, 1,200) |
| Textures | 2,072.5 MB | 2,090.3 MB in 651 files (budget 3 GB) |
| Collision solids | 217,153 triangles | 220,999 triangles in 595 objects, none without an outline |
| AI lap | 18:46.8 | 18:46.8 |
| Landmarks placed | 169 | 177 (not found: the 8 "Bridge: Mountain Road" rows, as before) |
| Footway or verge standing proud of the carriageway (`pad_on_road.py`) | 9 objects | 5, all in 0.39.1 too (Parliament Square 38,180, the Creg 55,428, the Nook 59,566 and 59,823 gone) |
| Edges standing on tarmac (`walls_on_pad.py`) | 129 objects | 126 (new: 8 hedge tops leaning over the edge line, two short wall ends; see Known faults) |
| Feet on a junction pad (`feet_on_pad.py`) | 102 objects | 90 |
| Speed-limit pairs level (`sign_level_check.py`) | not level at Union Mills and Cronk-y-Voddy (Chris's drive) | 23 pairs, 22 level to 0.00 m, one 0.22 m (a steep verge, listed) |
| Gate piers not joined to a wall (`lone_piers.py`) | 336 of 639 | **2 of 286** (19,995 L and 38,859 L) |
| Gates | 74, 24 of them dark brown | 54, none brown; 52 where a film names a gate |
| Mountain marker posts (`marker_posts.py`) | both sides, irregular (Chris's drive) | R 184 at a median 40 m (10-90 %: 40-50 m), L 23 |
| Mountain wire fence drawn twice (`fence_runs.py`) | R 4,526 m, L 424 m | R 114 m, L 148 m (all but 80 m of it 4 m or more apart: two real fences) |
| Open gaps in the Mountain fence | not measured | R 7 (136 m), L 4 (108 m) |
| Pop-in walk, 0-61 km (`popin_check.py`) | not kept | Shrubs switch in at 450 m, moor cover 320 m, near tufts 160 m; 0.59 objects switch in per 10 m |
| Alpha cover at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m | 9.37 / 11.02 / 14.44 / 13.59 / 17.04 | 10.25 / 9.96 / 14.46 / 12.97 / 17.37 |
| Film check, edges agreeing with the films | 97.24 % | 97.22 % (28 cells fixed, 31 lost; runs of 30 m or more not agreeing: 21) |
| Film check, buildings | 88.4 % | 88.3 % |
| Signpost Corner plan (`out/logs/build_v0.40.0/final`) | overlap | one give-way row before the disc, no triangle |
| Release check | not for a public release | not for a public release (15 partner boards from `private/`), as every build |

**Film coverage** (share of each side of the lap by where its edge comes from): left 82.2 % film, 11.5 % open on
film, 3.3 % map; right 78.4 % film, 17.1 % open on film, 2.8 % map. No bare run over 100 m. (0.39.1: left 82.6, 11.0,
3.3; right 83.0, 12.0, 2.8.) The right side's 4.5 points moved from "film" to "open on film" with the Mountain's one
fence (T-084): where the film and the map drew the same wire fence, the mapped one is kept and the film's row no longer
draws a second. The fence is still there: 13,340 m on the right with 136 m of open gaps.

Ten evidence renders (Crosby, Black Dub, the school, the filling station, the Mountain posts, the Black Hut, the Creg
twice, Cronk-ny-Mona, Signpost): `work/review_v0.40.0/final/` (private).

## Known faults
- **The film check lost 31 cells and gained 28.** About 20 of the lost cells are places where a stray pier 0.6 m from the
  kerb had counted as the film's wall; with the pier gone the model's real wall is seen to stand 5.6-9.9 m back
  (300 L, 5,810 R, 6,400 R, 6,570 L, 13,760 R, 15,460 R, 17,750 L, 20,900 R, 23,290 R, 24,610 both sides, 24,880 R,
  38,830-38,840 R and others). The model did not get worse there; the check got more honest. T-090.
- **The Creg's stand, 55,400-55,420 L:** the survey row says "low bank with spectator stand behind"; the model now has
  the stand's retaining wall. The survey rows run 20-40 m late there (`docs/landmarks/creg-ny-baa.md`).
- **Cronk-ny-Mona 58,320-58,380 and the Nook 59,580-59,610:** the survey rows there come from the 2023 onboard, which
  runs about 50 m late (T-089) and 23 m early (T-072); the layouts follow the 2022 car film.
- **Hedge tops lean over the edge line** in 8 objects on narrow stretches (9,572-9,610 m and 32,681-34,324 m), 1.8-2.8 m
  up. Visual only: the collision outline is 0.3 m inside the leaves. To judge in the game.
- **Two short wall ends on side-road tarmac:** the Crosby's palisade at 7,665 m, a rendered wall at 38,851 m.
- **The filling station's forecourt is grass**, as it was in 0.39.1; its SPAR fascia hangs clear of the shop in the
  render. Fix-only rebuild 0.40.1.
- **The Crosby's red tree is green.** Not done.
- **Triangles at 2.0-2.5 km are up 2 %** (the one stretch short of the frame-rate mark in 0.39.1: 99 fps 1 % low against
  110). Levers if it is slower: `performance.draw_m.FarHedges` 2000 to 1500, `far_view.ground_reach.enabled: false`.
- **ESTIMATED, not proven:** that the tree-shade sheets cure the flicker (T-038); the oncoming give-way line at
  Signpost; the Creg's STOP word, planters and outline kerb (not drawn); the Black Hut fence breaks.
- The live HDR capture test (T-088) has not run: it needs the screens awake and HDR on.

## To check in the game
1. Signpost Corner: one give-way row before the disc, no triangle; the right-turn lane and wide mouth at Cronk-ny-Mona.
2. Hedges at Handley's (18.4-18.6 km), the 2nd Milestone (3.1-3.2 km), Ballig (13.3 km) and Kerrowmoar (32.6-34.2 km):
   bushes, not slabs; nothing that feels closer to the car than before; a brush with a hedge should give.
3. Trees at Glen Helen and Glen Vine: crowns, not slats; no flicker of shade on the crowns (if they still flicker, set
   Shadows to Low once and say whether it stops).
4. The Gooseneck's inside; the view from Kate's Cottage (no houses on the sea); far hedges after Ballagarey.
5. The Black Dub, the Crosby, the filling station after Parliament Square, the school after Schoolhouse Corner.
6. Farm and drive mouths: no lone columns; gates grey, none dark brown; the Black Hut gate.
7. Frame rate at 2.0-2.5 km (the slowest stretch in 0.39.1; this build adds about 2 % triangles there).
