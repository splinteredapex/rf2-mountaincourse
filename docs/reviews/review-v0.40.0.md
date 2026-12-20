# Review of full-lap 0.40.0 (19 Dec 2026)

Written 19 Dec 2026 by a review session (Opus), read-only apart from this file. Nothing was built, exported or installed,
and rFactor 2 was not opened. The build judged is `out/backup/build_lap_v0.40.0` (built in `.claude/worktrees/staging-0.40`
from `51176c5`), compared with 0.39.1, the build Chris drove on 18 Dec. 0.40.0 is not exported and has not been seen in
the game. My renders are in `work/review_v0.40.0/reviewer/v_<station>.png` (private, not committed).

**Words.** **SEEN** means read in a file, measured in the build with a tool, or looked at in a render or film frame (file
given). **ESTIMATED** means my judgement. Stations are lap stations; L and R are the driver's left and right.

**Sources.** Build files of the backup (`centreline.csv`, `scenery_s*.obj`). Logs: `out/logs/build_v0.40.0/final/`
(`build_track.log`, `rf2_files.log`, `textures.log`, `aiw.log`, every `chk_*.log`), `ref_*.log` (0.39.1) and
`out/logs/build_v0.39.1.log`. Film check `.claude/worktrees/staging-0.40/out/film_check/v0.40.0/` (`accuracy.txt`,
`like_for_like.txt`, `regressions.csv`, `accuracy_runs.csv`, `height_misses.csv`) and 0.39.1's in `out/film_check/v0.39.1/`.
Config switch comments in `config/course.yaml`, `config/track.yaml`, `config/materials.yaml`. Tests by name in `tests/`.
Renders: the coordinator's `work/review_v0.40.0/final/` and fourteen of mine (`tools/render_offline.py`, triple, 1280 x 720,
eye 0.9 m). Film-against-model sheets of the element sessions: `work/black_dub_t045/`, `work/buildings_r2_t086/{crosby,school}/`,
`work/creg_ny_baa_t085/t085_back_road.jpg`, `work/hedges_r3_t063/`. The films (2022 road-car film, 2023 onboard) were only
looked at, through those sheets. Map facts: OpenStreetMap contributors, ODbL. Renderer caveats as `docs/offline-render.md`
(no IBL probe, no game haze, saturation x1.5): offline renders flatter foliage and cannot show pop-in or flicker.

## 1. Verdict and top findings

**Verdict: fit to export and drive** once the fix-only 0.40.1 (filling station) is in. Nothing found would stop the track
loading, the export running or the AI lapping. The road is unchanged (AI lap 18:46.8 in both builds, SEEN `aiw.log`);
paint changed only at Signpost and Cronk-ny-Mona, with reasons written. Of Chris's 33 points, 14 are answered on the
evidence (four of them with loose ends), 3 were praise and are kept, 7 are partly answered, 1 is not (it waits on him),
7 can only be told in the game, and 1 I did not check (section 2).

1. **Hedges round 3 do not yet answer "too blocky" on the narrow roads** (section 3). SEEN in `v_33300.png` (Kerrowmoar R),
   `v_18500.png` (Handley's R) and `v_9590.png` (R): the bush masses read as large faceted lumps with straight ridges and
   flat facets, and at 9,590 R the face is still one smooth slab. `v_59580.png` (the Nook lane, L) shows a ruler-straight
   seam between the bank's face and the hedge above it, the very fault round 3 set out to cure. The hedge mesh has the same
   triangles as 0.39.1 (562,834 against 563,318, SEEN `rf2_files.log`): the masses are the old 2 m points pushed in and out,
   which cannot make a round bush. The game decides, but I expect Chris to say "better, still blocky".
2. **The hedge tops now lean over the edge line on eight narrow stretches, by up to 0.27 m** (section 3). MEASURED from the
   OBJs against `centreline.csv` (my script, half the drawn width): 9,594 R 0.21 m; 32,704-34,324 R 0.16-0.27 m, at 0.7-2.5 m
   up. Real hedges do this, so it is not wrong in itself, but it is the near ring and at 0.7 m it is mirror height. Leaf
   collision is drawn 0.3 m inside the leaves, so the car will not touch it. And Kerrowmoar's "very tall trimmed hedge,
   2.5-3 m" (film) now measures 1.3-1.4 m at 32,900-33,050 R (`height_misses.csv`, new since 0.39.1).
3. **Trees: the slats are fewer, not gone** (section 4). SEEN `v_2250.png`: on the right, behind the lamp at 2.2-2.3 km, a
   dark crown panel with straight vertical sides and a pale streaked card beside it; Glen Vine (`v_5800.png`) and Glen Helen
   (`v_15300.png`) read as crowns. 2.0-2.5 km is also the stretch below the frame-rate floor, so it is the place to look first.
4. **Frame rate at 2.0-2.5 km is likely about where it was (99 fps 1 % low, floor 110)** (section 5). SEEN: worst view
   1,033,079 triangles / 728 objects at 2,250 m (+2.2 %), most of it far hedges now drawn to 2 km (config's own estimate +14.5k
   at 2.0-2.2 km); leaf cover at 2,000 m up 9.37 -> 10.25 screens, at 2,250 m down 11.02 -> 9.96. ESTIMATED net: within
   +-2 fps of 0.39.1. It will still not pass on the test PC without a lever. On the rigs, 60 fps very likely holds.
5. **Several fixes are only part done, and the paperwork says more** (sections 2, 6). Braddan's wall still has 98 vertices on
   the junction's tarmac at 2,654-2,657 R, up to 1.2 m high (`chk_walls_on_pad.log`; 0.39.1: 296); a stone pier stands alone
   between blue sheets there (`v_2650.png`). 8 speed-limit signs are still single (`chk_sign_level.log`). CHANGES does not list
   the black-and-white kerbs at Signpost and Parliament Square (T-061 part, merged `d2053ad`, SEEN in `v_38150.png` and
   `r_58880.png`). The register still shows T-045, T-076 and T-038 as `ready` though all three are in this build.

## 2. Chris's 33 points, one by one

| # | His point | Verdict | Evidence |
| --- | --- | --- | --- |
| 1 | Wall sticking out at Jubilee Oak | **Partly** | Wall on tarmac 296 -> 98 vertices, still 2,654-2,657 R up to 1.2 m (`chk_walls_on_pad`); lone-looking stone pier at the mouth (`v_2650.png`); 10 cm footway 0.34 m inside the edge at 2,644 R (`pad_on_road`, as 0.39.1) |
| 2 | Shrubs popping in | Cannot tell without the game | Shrubs switch in at 450 m, moor kinds 320 m, tufts 160 m; 0.59 objects per 10 m (`chk_popin`) |
| 3 | 40 mph signs uneven at Union Mills | **Answered** | 4,496 pair level 0.00 m (`chk_sign_level`) |
| 4 | Far scenery after Ballagarey pops | Cannot tell; built | FarHedges drawn to 2,000 m +-15 % (`track.yaml`) |
| 5 | Crosby needs building properly | **Partly** | Pub moved and rebuilt, pole sign THE CROSBY (`work/buildings_r2_t086/crosby/sheet_crosby_small.jpg`); the red tree is green; grey palisade on side-road tarmac at 7,665; a stone block alone on the grass at about 7,650 R in the same sheet |
| 6 | Shade on trees flickering | Cannot tell | Cause ESTIMATED; sheets built (`tree_shade_sheets: 25103`) |
| 7, 8 | Road texture, aged paint good | **Kept** | Road unchanged; AI lap identical |
| 9 | Random brown gates | **Answered** | 54 gates, none brown, 52 where a film names one (`chk_lone_piers`) |
| 10 | Windy-road sign before Greeba | Not checked here | T-075 merged 18 Dec; I did not render it |
| 11 | Barriers sunk at Ballacraine | **Answered** (offline) | `barriers_on_pads`; barriers stand on the pad in `v_12250.png` |
| 12 | No branding at the Black Dub | **Answered**, partly | Board "theblackdub" on the white house (`work/black_dub_t045/t045_14500_14530.jpg`). The film's grey sheeted building on the right, with its own board, is a dark stepped stand in the model |
| 13 | Random stone columns | **Answered**, mostly | Lone piers 336 -> 2 (`chk_lone_piers`). 38,859 L: rubble pier taller than the grey rendered wall it ends (`v_38859.png`). See point 1 for 2,650 R |
| 14 | Isolated speed-limit signs | **Partly** | 8 singles left; 27,187 L and 27,237 R look like one pair split 50 m (ESTIMATED) |
| 15 | Unlevel 50s at Cronk-y-Voddy | **Answered** | 16,557 pair 0.00 m |
| 16 | Trees like interlocking slats | **Partly** | Finding 3 |
| 17 | Sea and horizon into Kirk Michael | **Kept** | Not touched |
| 18 | Hedges blocky, underdeveloped | **Partly** | Findings 1 and 2 |
| 19 | Hedge collisions too strong | Cannot tell; built | Leaves give, banks hard (T-079); outline 0.3 m in, 220,999 collision triangles |
| 20 | Famous house before Ramsey | **Not answered** | Waits on Chris naming it |
| 21 | Ramsey school underdeveloped | **Answered**, partly | Hall with arched windows matches the 2022 frames; the long range is a bright, even red-brick block more prominent than the film's low brown-buff range; the corner has a white rubble wall where the film shows a dark pier and hedge (`school/sheet_school_small.jpg`) |
| 22 | Bump leaving Parliament Square | **Answered** | Lip at 38,180 gone (`pad_on_road` 9 -> 5, none new) |
| 23 | Petrol station after Parliament Square | **Partly** | Canopy band and emblem right; forecourt grass, SPAR fascia hangs clear (known; 0.40.1) |
| 24 | Gooseneck see-through | Cannot tell | Moor on the lit shader, `smc_scrub/moor_*` maps present in the backup. Offline (`v_41000.png`) solid, but a flat lawn green on the inside |
| 25 | Mountain signs placed at random | Cannot tell | T-075; four black covered race-period signs in `v_41000.png` read as plain black boards (ESTIMATED: fine if that is what the film shows) |
| 26 | Regular white posts on the right | **Answered** | R 184 posts, median 40 m, 10-90 % 40-50 m (`chk_marker_posts`); none 46.7-49.4 km R, which `docs/mountain-edge.md` explains from the film |
| 27 | Doubled wire fence, gaps | **Answered** | Doubled R 4,526 -> 114 m; gaps only at the lay-bys, Black Hut, Bungalow (`chk_fence_runs`) |
| 28 | Shrubs off the Mountain | **Answered** | MoorCover 833,130 -> 8,622 triangles, MoorMid 359,692 -> 25,034 (`rf2_files.log` against 0.39.1) |
| 29 | Black Hut gate | **Answered** | Weathered grey on a grey post (T-083 sheets) |
| 30 | Houses floating on the sea from Kate's | Cannot tell | Needs the export (`ground_reach` writes LODOut 3,002-3,400 m for 95 pieces). Offline `v_53700.png`: no houses on the sea |
| 31 | Creg-ny-Baa walls, back road, building | **Answered**, partly | Forecourt walls gone, Back Road a junction, race box and stand (`t085_back_road.jpg`); film check now wrong at 55,400-55,420 L (survey rows late) |
| 32 | Johnny Watterson's junction | **Partly** | Layout built from the 2022 film and map (`r_58345.png`); the 2023 anchor is 50 m out (T-089); left side unchanged; 6 cells lost at 58,320-58,380 |
| 33 | Signpost give-way overlap | **Answered** | One row before the disc, no triangle (`chk_plan_signpost`); the oncoming line ESTIMATED by rule |

## 3. Hedges round 3 (T-063) on the narrow stretches

- **What changed (SEEN `docs/hedges.md`, `build_track.log`).** 70,142 m of hedge face as bush masses and hollows, foot hanging
  over the bank, breakers every 12-34 m (54,929 m). No new faces on the hedge body: Hedges triangles 562,834 (0.39.1 563,318).
- **The look offline (SEEN).** Kerrowmoar 33,300 R (`v_33300.png`): a row of big rounded-box masses with straight ridges
  and flat lit facets; dark grey triangular facets at the foot. Handley's 18,500 R (`v_18500.png`): the same, with pale grey
  triangles on the bank below the hang. 9,590 R (`v_9590.png`): a smooth unbroken green wall from the verge to 3 m, no hollows.
  19,995 R (`v_19995.png`): a long diagonal crease across the face. The Nook lane 59,580 L (`v_59580.png`): a level seam
  between bank face and hedge for the whole view. The films (sheets in `work/hedges_r3_t063/sheets/`) show loose,
  overhanging growth with a broken top and no line at the foot.
- **Over the edge line (MEASURED).** Eight objects reach over half the drawn width: 9,594 R 0.21 m, 32,704 R 0.24 m,
  32,825 R 0.24 m, 33,053 R 0.21 m, 33,708 R 0.22 m, 33,922 R 0.23 m, 34,106 R 0.27 m, 34,324 R 0.16 m; the lowest
  overhanging vertex 0.68 m up (34,106). Road 6.7-7.3 m wide. Visual only (collision 0.3 m inside the leaves).
- **Heights (SEEN `height_misses.csv`).** New since 0.39.1: 32,900, 32,910, 33,050 R want 2.75 m, built 1.30-1.44 m with
  the offset at -0.1 to -0.2 m, so the tool is reading the leaning top. Either the hedge is lower than the film or the
  check now measures the overhang. Worth one look before Chris drives Kerrowmoar, one of his four named hedge places.
- **ESTIMATED cause.** With one row of points every 2 m along and a fixed section across, pushing points in and out makes
  faceted lumps. A bush needs its own rounded shell (or leaf clusters on a hidden core), not a displaced slab. That costs
  triangles: `docs/hedges.md` puts a 1 m spacing at +7 % at Governor's. The budget has room (section 5).

## 4. Trees (T-074, T-038, T-065)

- **Crowns (SEEN).** Glen Vine 5,800 (`v_5800.png`): the copper beech and garden trees read as crowns, no slat steps.
  Glen Helen 15,300 (`v_15300.png`): dense mixed canopy, no obvious slats. 2,250 (`v_2250.png`): right side, a dark panel
  with straight vertical edges inside a crown and a streaked pale card next to it; left, square corners at the top of two
  crowns. Handley's 18,500 L (`v_18500.png`): a straight dark band across the left crown and tall grass cards with level tops.
- **Shade sheets (T-038).** Two flat sheets under each crown; TreeShadow 126,816 triangles (0.39.1 126,136), so no cost.
  Tested (`test_t038_tree_shade_sheet.py`: under the crown, false restores the blob). Whether it stops the flicker is only
  for the game. If it does not, ask Chris for shadows at Low once, as T-038 says.
- **Stable woods (T-065).** This build is the one-off reshuffle. Leaf cover moved +0.88 screens at 2,000 m and -1.06 at
  2,250 m (`chk_alpha.log`), which is the reshuffle, not new trees. From 0.40.1 on the woods should hold still: check
  `tools/plant_diff.py` 0.40.0 against 0.40.1 shows no tree moved.

## 5. Performance

| Measure | 0.39.1 | 0.40.0 | Budget | SEEN in |
| --- | --- | --- | --- | --- |
| Worst 180-degree view, Full | 1,010,862 tris, 715 obj (2,000 m) | 1,033,079, 728 (2,250 m) | 1.5 M, 1,200 | `rf2_files.log` |
| Worst view, High / Medium / Low | 950,392 / 930,910 / 827,582 | 980,395 / 945,241 / 841,913 | | same |
| Textures | 2,072.5 MB | 2,090.3 MB, 651 files | 3 GB | `textures.log` |
| Lap meshes / triangles | 21,125 / 16.85 M | 16,702 / 15.69 M | | the Mountain's moor plants gone |
| Collision | 1,443,694 in 3,187 objects | 1,454,047 in 3,346 | | |
| Leaf cover 2,000 / 2,250 / 13,500 / 13,850 / 59,700 | 9.37 / 11.02 / 14.44 / 13.59 / 17.04 | 10.25 / 9.96 / 14.46 / 12.97 / 17.37 | | `chk_alpha.log` |

- **All three budgets hold with room:** 69 % of triangles, 61 % of objects, 70 % of textures. Lap-wide the build is lighter
  (-1.16 M triangles, -4,423 meshes), nearly all of it the Mountain's shrubs (T-076), where frame rate was never short.
- **2.0-2.5 km (the one failing half-kilometre, 99 fps 1 % low).** +22k triangles and +13 objects in the worst view, mostly
  FarHedges to 2 km. The near leaf cover, which costs most, rose at 2,000 m and fell at 2,250 m. ESTIMATED: no clear change;
  it will still fail the 110 floor on the test PC. On a 3080 at 5,760 x 1,080 the 60 fps pass very likely holds (the test-PC
  lap average was 238); the rig itself is still unmeasured (T-026).
- **Levers, in the order I would pull them if it is slower or still short:** (1) `performance.draw_m.FarHedges` 2000 -> 1500
  (half the added cost, keeps most of T-078); (2) `TreesNear` draw distance 200 m at 2.0-2.5 km only is not a switch today:
  measure it once on the drive (`docs/fps-run.md`) as the 0.39.0 review asked; (3) `far_view.ground_reach.enabled: false`
  (Onchan only, small); (4) `scenery.hedges_r3.breakers` off would cut Shrubs cards lap-wide but buys little at 2 km.

## 6. Reliability

- **Logs.** One warning, as in every build since 0.37.0 (verge mesh overlaps itself at a tight bend). 26 sign posts set out
  of a bank or wall face, 21 with "no room: on the face" (`build_track.log` l. 44): known, cosmetic. Survey alignment: 0 km
  failed, worst km median 72 m (2023 film, km 49). Hoardings: no logo missing. AI lap 18:46.8, 12,158 waypoints.
- **Tests.** 673 passed, 2 skipped (CHANGES; not rerun by me). Every new switch has a test file by name:
  `test_hedges_r3`, `test_t074_crown_open`, `test_t038_tree_shade_sheet`, `test_t083_piers_gates`, `test_t084_mountain_edge`,
  `test_t081_cronk_ny_mona`, `test_t081_signpost_paint`, `test_t085_creg_ny_baa`, `test_t045_black_dub`, `test_t086_buildings`,
  `test_t079_soft_hedges`, `test_far_popin`, `test_t065_stable_woods`; T-080 inside `test_t067_shrink_guards.py`.
  Missing: a test that no hedge overhangs the course by more than a set amount (finding 2), and a lap-build check that
  feeds `walls_on_pad.py` into the build's pass/fail (it found Braddan's remainder but nothing stops the build).
- **Switches whose `false` does not quite restore what the comment says** (read, not rebuilt):
  - `scenery.hedges_r3.enabled: false` restores round 2's hedges, but `collision.hedge_leaf_inset_m: 0.3` and
    `hedge_leaf_tol_m` stay on, so the hedge collision is not 0.39.1's. The comment should say both must go to 0.
  - `pbr.scenery.moor_ground_legacy.enabled: true` (back to 0.39.1) needs `textures.py lap --only smc_` and the JSONs; the
    comment says so. Fine, but a coordinator flipping it in a hurry before an export would miss it.
  - `far_view.ground_reach` only takes effect after the Blender export (CHANGES says so; the comment should too).
  - `scenery.stable_woods.enabled: false` restores the shared random stream, not 0.39.1's woods: any upstream change since
    reshuffles them anyway. Say "the old method", not "as up to 0.39.1".
  - The others I read (`crown_open`, `tree_shade_sheet`, `piers_gates`, `mountain_marker_posts`, `mountain_one_fence`,
    `cronk_ny_mona_layout`, `creg_*`, `black_dub_house`, `crosby_pub_r2`, `ramsey_*_r2`, `kerbs_clear_of_course`) say what
    `false` restores and the code paths look single.
- **Paperwork.** CHANGES omits T-061's kerbs. The register lags: T-045 (Black Dub), T-076 (shrubs) and T-038 (shade sheets)
  are `ready`, though built here; they should be `checked`. T-086's "house before Ramsey" waits on Chris.

## 7. Film check (SEEN `accuracy.txt`, `like_for_like.txt`, `regressions.csv`)

Edges 97.22 % (0.39.1 97.24), 28 fixed, 31 regressed; buildings 88.3 % (88.4); runs of 30 m or more wrong: 21. Of the 31
regressions, 16 are the pattern CHANGES describes: `wall@0.6` before (the stray pier) and `wall@5.6-9.9` now, at 300 L,
2,940 R, 5,810 R, 6,400 R, 6,570 L, 13,760 R, 15,460 R, 17,750 L, 20,900 R, 23,290 R, 24,610 L, 24,880 R, 38,830-38,840 R and
others. I agree: the model did not get worse; the check is more honest, and T-090 is the right task. The rest: Creg
55,400-55,420 L (3), Cronk-ny-Mona 58,320-58,380 (6), the Nook 59,580-59,610 R (2: hedge and bank now read as wall and
fence; check against the 2023 frame when T-072 re-anchors), Braddan 2,640-2,650 R (2), and 7,530 R, 24,610 R, 31,660 L,
38,220 L (single building cells). Two village rows want "building at the pavement" where the model has a wall 6-8 m back
(6,570 L, 24,880 R): T-090 should take walls and building fronts together.

## 8. Other things seen in the renders

- **Kate's Cottage 53,700 (`v_53700.png`):** the cutting on the left is a sheer, smooth grey rock face about 3 m high with a
  hard top line. ESTIMATED from memory of the films that the real bank there is grass and heather over rock: to check
  against the 2023 onboard before T-013 (banks and cuttings) takes it.
- **The Gooseneck 41,000 (`v_41000.png`):** the inside is a broad pale tarmac apron and a vivid, even lawn green; the moor
  beyond is the same green. Reads as a park, not moor. T-064 (moor colour).
- **Parliament Square 38,150 (`v_38150.png`):** black-and-white kerb on the right, the Swan's white corner wall, LUXE and
  the hutch. A pale grey curved roof-like shape stands behind the houses on the right at about 38,200 R: not identified.
- **Signpost 58,880 (`r_58880.png`):** the splitter hatch and disc read right; the give-way blocks are faint at this
  distance. The three arrows round the disc are not drawn (CHANGES says so).

## 9. The 0.39.0 review's plan

| 0.39.0 plan item | Now |
| --- | --- |
| 1 Vertex colour test | **Closed** (T-053 validated 18 Dec) |
| 2 Export and drive with fps | **Done** for 0.39.1 (99 at 2.0-2.5 km); the `TreesNear` 200 m comparison was not run |
| 3 Stable woods | **Built** (T-065, one-off reshuffle here); to prove on the next build |
| 4 Nook lane finish | **Checked** (T-066); Nook 59,580-59,610 R film-check cells lost |
| 5 Governor's island | **Done** in 0.39.1 (5.81 m) |
| 6 Nook turn-in feel | Chris did not remark on it; still to ask |
| 7 Collision and fillet guards | **Done** (T-067) |
| 8 The Swan | Built (T-068); not visible from 38,150 |
| 9 Black-and-white kerbs | **Part built** (T-061); not in CHANGES |
| 10 Laurel Bank cutting | Open (T-013) |
| 11 Hedges round 3 | **Built**; finding 1 |
| 12-13 Fill step, sea and moor colour | Chris silent on the step; colour open (T-064) |
| 14 Film check reads stale rows | Open (T-069) |

## 10. The delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a steady 60 fps (120 the aim)
on the Sim Centre's RTX 3080 rigs at 5,760 x 1,080. Ranked by how far each holds the course back; Chris's order decides
ties (junctions, trackside foliage, distant Mountain views, then the rest), and the centre line outwards within each.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **0.40.0 unseen in the game** | 33 answers, the hedge, tree and shade changes, all offline only | 1, 2 |
| 2 | **Frame rate at 2.0-2.5 km** | 99 fps 1 % low against 110 on the test PC; this build ESTIMATED unchanged; no rig run yet | 5 |
| 3 | **Hedge form close up** (foliage, near ring) | Faceted masses, smooth slabs, level seams at the foot; Kerrowmoar's height; tops 0.2-0.3 m over the edge line | 3 |
| 4 | **Junctions finished** | Cronk-ny-Mona anchor and left side; Creg's late rows; Braddan wall remainder and lone pier; Signpost arrows | 2, 7 |
| 5 | **Tree crowns** | Slat panels remain (2,250 R); flicker unproven | 4 |
| 6 | **Village edges** | Walls and fronts drawn 5-10 m back where the films show them at the pavement (about 20 cells) | 7 |
| 7 | **Mountain views and moor colour** | Lawn-green moor at the Gooseneck; Kate's cutting a bare grey face; the far-ground fixes unproven until exported | 8 |
| 8 | **Landmark buildings, finish** | Filling station; school range; Crosby's red tree; the Black Dub's sheeted building; the famous house | 2 |
| 9 | **Checks and paperwork** | CHANGES and register lag; edges-on-tarmac not a pass/fail; overhang untested | 6 |

### Quick fixes fit for a fix-only rebuild tonight (0.40.1; config or data, a few lines, no risk to the road)

| # | Lane | Station | Change | Check |
| --- | --- | --- | --- | --- |
| Q1 | objects | 38,195-38,235 R | Filling station forecourt to tarmac, SPAR fascia onto the shop (already planned) | Render 38,205 beside 2023 778.3 s |
| Q2 | objects | about 7,640-7,660 R | The Crosby's red tree: a film-row note naming the copper beech on that side, so the rule draws it (`course.yaml` l. 2770 rule) | Render 7,650 beside `video_car2022_at_07650.jpg` |
| Q3 | platform | n/a | Switch comments: `hedges_r3` (also set `hedge_leaf_inset_m` and `hedge_leaf_tol_m` to 0 for 0.39.1), `stable_woods` ("old method"), `ground_reach` ("needs the export") | Comment only; tests pass |
| Q4 | platform | n/a | CHANGES 0.40.1 lists T-061's kerbs (Signpost, Parliament Square); register: T-045, T-076, T-038 to `checked` | Docs only |

Not quick, though small: the Braddan wall remainder (2,654-2,657 R) is in a junction layout's `walls`, next to the course;
do it as task item 3 with a lap check, not tonight. The 27,187 L / 27,237 R speed-sign pair needs a film look first.

### Plan

Size S is under half a day; M is one to two days. Each item is one task.

| # | Lane | Item | What to do | Evidence it must produce | Size | Task | Needs Chris |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | platform | Export and drive 0.40.1 with fps capture | Export, install; full lap; then 2.0-2.5 km with `TreesNear` at 200 m and `FarHedges` at 1500 | fps by 500 m; the near-tree and far-hedge costs measured; his verdict on the 8 "cannot tell" points | S | T-002 | **Chris** |
| 2 | edge | Hedges round 4: bushes with their own shells | Uncut hedges as rounded bush shells (or leaf clusters on a hidden core) at 1 m spacing on the road face; foot seam hidden under growth on every bank, the Nook lane first | Sheets 9,590, 18,500, 33,300, 59,580 beside the 2022 and 2023 frames; Hedges triangles in the worst view; Chris's drive | M | T-063 (new round) | after 1 |
| 3 | road | Braddan wall remainder and pier | Trim the layout's right wall 2,654-2,657 off the Braddan Road tarmac; the pier at 2,650 R onto a wall end or gone | `walls_on_pad.py` 0 at 2,640-2,665; render 2,650 | S | T-087 | no |
| 4 | edge | Hedge overhang over narrow roads | Cap the lean so leaves stay within 0.1 m of the edge line where the road is under 7.5 m; settle Kerrowmoar's 2.75 m height against the 2023 frames | Overhang test in `tests/`; `height_misses` 32,900-33,050 cleared or explained | S | T-063 | no |
| 5 | edge | Tree crowns at 2.0-2.5 km | Find the crown that draws a straight-edged panel at 2,200-2,300 R and the streaked card; fix the drawing or the trim | Render 2,250 before and after; leaf cover at 2,000 and 2,250 not up | S | T-074 | no |
| 6 | road | Cronk-ny-Mona: re-anchor the 2023 film | As T-089; then the left side (lay-by, drives, pier at 58,415 L) | Film check 58,250-58,520 back to agree; render 58,345 and 58,420 beside both films | M | T-089 | no |
| 7 | edge | Village walls at the pavement | As T-090, with building fronts (6,570 L, 24,880 R) | The ~20 regressed cells agree again; renders 6,400 and 24,610 | M | T-090 | no |
| 8 | far | Moor colour at the Gooseneck and the open Mountain | Lower the lawn green on the inside of the Gooseneck and the moor beyond; check the sea and far coast with it | Renders 41,000, 44,930, 53,700 beside 2023 frames; Chris's look | S | T-064 | **Chris** (look) |
| 9 | edge | Kate's Cottage cutting | Check 53,600-53,800 L against the 2023 onboard; grass and heather over the rock if the film shows it | Render 53,700 beside the frame | S | T-013 | no |
| 10 | objects | Buildings finish | Ramsey school's long range in brown-buff, lower in the view; the corner pier and hedge; the Black Dub's sheeted building with its board | Sheets beside 2022 2,135.9-2,141.7 s and 882 s | S | T-086 | no |
| 11 | objects | Speed-sign singles | Pair or confirm the 8 singles (27,187 L / 27,237 R first) against the films | `chk_sign_level` singles only where a film shows one sign | S | T-075 | no |
| 12 | platform | Edges on tarmac as a build check | Run `walls_on_pad.py` in the build and fail on any new object over 0.3 m inside the course | The build log lists the count; 0.40.0's list as the baseline | S | T-031 | no |
| 13 | platform | Film check: stale rows and the Nook | As T-069; add the Nook rows once T-072 re-anchors | Like-for-like regressions only the known ones | S | T-069 | no |

**Order:** Q1-Q4 tonight in 0.40.1. Then item 1, which decides everything else: if 2.0-2.5 km is still short, the far-hedge
and near-tree figures tell which lever to pull. Items 2, 4 and 5 are the foliage answers Chris will judge first; 3 and 6 are
the junction finish (priority 1) and can run beside them in other lanes. 7-13 follow.
