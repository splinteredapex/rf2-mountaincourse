# Review of full-lap 0.27.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus; read-only; this file is its only repo output). Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.26.0.md`. **0.27.0 has not
been driven.** 0.28.0 is building in `build/lap`; what it already does (`docs/handoff.md`, 14 Dec evening) is not planned
again here.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.27.0.md`, `review-v0.26.0.md`;
- logs: `out/logs/build_v0.27.0.log`, `export_v0.27.0.log`, `film_check_v0.27.0.log`, and the 0.26.0 build log to compare;
- the film check `out/film_check/v0.27.0/` (`accuracy.csv`, `heights.csv`, `accuracy_buildings_missing.csv`,
  `regressions.csv`) against `v0.26.0/`, and `history.csv`;
- the backup `out/backup/build_lap_v0.27.0`: `buildings.csv`, `landmarks.csv`, `signs.csv`, `corner_boards.csv`,
  `corner_board_atlas.png`, `crowd_people.csv`, `crowd_film_cap.csv`, `dressing_items.csv`; the same `buildings.csv` of 0.26.0;
- config: `config/signs.yaml` (parish welcome, TT corner boards), `config/landmarks.yaml` (Crosby Co-op),
  `config/course.yaml` (Governor's overrides, far flanks), `config/crowds.yaml` (film rules), `config/dressing.yaml` (Nook);
- data: `data/roadside_survey.csv`, `data/raceday_survey.csv`, `data/sign_audit.csv`, `data/direction_sign_audit.csv`,
  `data/building_fronts.csv`, `data/viewing_spots.csv`.

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Renders (not for committing: several show partner boards):**
- The main session's `out/renders_0.27.0_corners/` (`x_2420`, `x_7500`, `x_12120`, `x_54580`, `x_59500`, `x_59860`,
  `x_60520`, `05_ballacraine`, `14_ramsey_hairpin`) and all 20 of `out/renders_0.27.0_places/`.
- Two of my own, of the backup, one at a time with `tools/render_offline.py`: 7,460 and 7,600 looking back
  (`--ahead -80`), in `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/r27/`.
- Side-by-side sheets (render over the 2023 and 2025 frames) in the same scratchpad, `comp/`.

**Sources credited:**
- **The 2023 onboard lap** (`work/video_2023/tt2023_raw.mp4`, Richard Quayle, chase camera). Frames cut with
  `tools/film_survey.py frame video_2023 <station> --grab` and ffmpeg, into the scratchpad only:
  70.3, 70.8, 163.8, 164.0, 164.4, 243.9, 244.4, 244.6, 245.0, 1126.5, 1127.3, 1127.8, 1128.7, 1228.6, 1229.0, 1229.8,
  1241.1, 1243.2, 1244.2, 1246.0, 1264.0, 1264.5, 1264.9 s; and for the 20 places 25.5, 38.7, 100.8, 140.2, 192.4,
  259.7, 280.5, 358.5, 399.5, 509.4, 585.9, 658.7, 742.3, 789.4, 833.6, 953.3, 994.5, 1028.2, 1171.3 s.
- **The 2025 onboard lap** (`work/video_harrison/harrison_raw.mp4`, Dean Harrison, handlebar camera; the project's
  race-day film): 27.9, 38.0, 84.7, 117.9, 161.5, 217.7, 236.2, 299.3, 332.3, 416.5, 478.3, 538.8, 606.7, 644.3,
  683.7, 785.9, 820.3, 846.8, 968.1 s.
- **The project's film surveys** (`data/roadside_survey.csv`, `data/raceday_survey.csv`), and Chris's Street View
  screenshots as quoted in `data/direction_sign_audit.csv` (reference only).
- **OpenStreetMap** (ODbL) and Overture through `buildings.csv` and `landmarks.csv`.

**Caveat (carried):** a render at a station shows a place about 40-50 m further on than the film frame at the same
station, so for the 20 places I cut each film frame at the render's station + 45 m. The films' station alignment is
itself off by up to 72 m (median, worst km). I compared like with like by eye.

## 1. Summary, most important first

1. **Most of the lap's crowd stands where both films show empty verges** (COMPUTED from `crowd_people.csv` against
   `data/raceday_survey.csv`).
   - Of 11,119 spectators, 6,918 are rule-made crowd (not film-seen).
   - **5,207 of those stand on a side and stretch where the 2023 film and the 2025 race-day film both logged "people
     none"** (high or medium confidence) and no film row logs anyone.
   - The worst km: 38 (591), 24 (575), 23 (343), 56 (304), 20 (278), 30 (267), 58 (260), 8 (210).
   - It is the published spots at full race-day density (`crowds.yaml` `film.spot_when_film_empty: 1.0`). The Mountain
     already cuts these to 0.2 (`mountain.film_empty_share`); the rest of the lap does not.
   - **SEEN in the place renders:**
     - Brandish 56,870-57,150: 252 people standing on open lawn both sides. The 2023 film (1171.3 s) and 2025 (968.1 s)
       show rough grass and nobody.
     - Greeba Castle 9,280-9,420: 108 people on an open lawn in front of a white house. Both films show dense
       rhododendron behind blue padding, and nobody.
     - Rhencullen 24,460-24,600 R: 145. Milntown 36,590-36,760 R: 53, over a hedge the film shows 3-4 m tall.
   - This is Chris's race-day choice ("race day crowds please", 12 Dec). But the 2025 film *is* race day, and it shows
     these verges empty. **A card for Chris** (section 6).
2. **The building drop to 91.9 % is the Grandstand run-in, 60,472-60,536 R** (SEEN: `accuracy_buildings_missing.csv`
   against 0.26.0; `buildings.csv` both builds; frames 1264.0 and 1264.5 s).
   - 0.27.0 replaced the mapped block a5072edd with a hand-made house (`data/building_fronts.csv`). The block was
     1,107 m², 22 m off the road; the house is 96 m² (12 x 8 m).
   - The big block had covered, by accident, two 2025 rows: "pink and dark red painted 2-storey building behind
     railings" (60,472-60,517) and "cream house with dark low roof" (60,489-60,536). Both are low confidence. They are
     now `missing`.
   - The 2023 frame at 60,500 (1264.0 s) does show buildings there: beyond the hedge and a car park full of cars, a dark
     two-storey gabled house and a long low brown-roofed building, about 30-50 m back. The build has only a 12 m² shed
     (60,523, 59 m) and a bungalow (60,540, 50 m) there.
   - Smaller points:
     - The new house is navy all over. The film shows a navy upper storey and gable over a white ground floor (the row
       says one colour, ESTIMATED).
     - Yellow mesh barriers run along the hedge in `x_60520`; the 2023 frame shows none there.
3. **Far-flank crown cards read as huge flat green curtains** (SEEN: `x_12120`, `05_ballacraine`, `07_ballaspur`,
   `13_ginger_hall`).
   - Faceted, tilted green planes with a jagged top stand 40-150 m off the road at:
     - Ballacraine (12,100-12,250 L and beyond the crossroads);
     - Ballaspur (12,540 R);
     - Ginger Hall (32,500, centre).
   - There the 2023 frames (244.4, 259.7, 658.7 s) show open sunlit fields and single trees against the sky.
   - These are the `near_flanks` cut-out cards (`config/course.yaml`). The far-slab zones (`far_tree_cards.zones`)
     cover only Braddan Bridge, Glen Helen and Governor's.
   - The offline renderer is not the game. But these are big opaque-looking faces, not a lighting artefact (ESTIMATED).
4. **Padded posts with no sign: 13 of the 20 film `sign_post` pads stand alone** (COMPUTED: `dressing_items.csv`
   against `signs.csv` and `corner_boards.csv`, nothing on that side within 15 m).
   - **At the Bungalow (49,561 L) the pad is a black slab about 3 m tall with a grey pole out of its top**, right at the
     road edge (SEEN `19_bungalow`). It reads as a monolith.
   - The others: 532 R, 1,192 L, 1,999 R, 3,322 R, 11,090 L, 11,685 L, 13,509 R, 14,102 L, 26,907 R, 29,019 R,
     34,938 L, 45,929 L.
   - The sign audit removed the signs these pads were wrapped round. The pads stayed.
5. **Tall edges that enclose the road are drawn lower and more open than the films show** (SEEN: place renders against
   the frames; built heights COMPUTED from `heights.csv`). The film check passes all of them (`agree`, `within`):
   - Handley's 19,100-19,150 R: the film (399.5 s; 2025 332.3 s) shows a mortared slate retaining wall about 3 m (the
     rider for scale; ESTIMATED), with a handrail, and the white cottage up on top of it. Built 2.0-2.2 m; the render
     shows the cottages on a lawn at road level with people in front.
   - May Hill 38,560-38,580 R: rubble wall with a timber fence on top, about 2.5 m in all (789.4 s); the render shows an
     open lawn, houses and people.
   - Milntown 36,630-36,680 R: built 1.7-2.4 m; the film (742.3 s) shows an ivy hedge bank 3-4 m under trees.
   - Crosby 7,560-7,580 R: a tall clipped hedge on a coped wall about 3 m (164.4 s); built 1.3-1.9 m.
   - Ballacrye 28,520-28,600 R: a hedge about 3 m (585.9 s); drawn as a low mossy bank.
   - The height classes are too wide to catch these: "high" accepts anything from about 1.5 m.
6. **Douglas suburbs are drawn with the wrong house types** (SEEN: `01_st_ninians`, `02_agos_leap` against 25.5 / 38.7 s
   and 27.9 / 38.0 s).
   - St Ninian's (600-800 R) is drawn as red-brick and grey semis, plus a stone house flying flags. The films show
     1960s-70s rendered detached houses (pink and cream, balconies) behind low white garden walls with planting.
   - Ago's Leap (1,350-1,550) is drawn as cream three-storey Georgian blocks on a lawn (L) and a rubble wall (R). The
     films show 1930s hipped-roof detached houses raised on a planted bank behind a low stone retaining wall (L), and a
     tall clipped hedge with a mock-Tudor house behind (R).
   - St Ninian's left is the playing field, with mature trees and a dark low railing in the film. The build has a blue
     guard rail and bare grass.
   - **0.28.0's "Bray Hill 1930s houses" may cover part of this**: check the 0.28.0 renders at 580 and 1,320 before
     planning more.
7. **The 0.27.0 signs are right, with one panel short** (SEEN: `x_2420` against 70.3 / 70.8 s; `x_12120` against
   244.4 s).
   - **Braddan:**
     - The green map sign (Peel A1 left, hospital A6 right, mini-roundabout) and "Welcome to Braddan" beneath stand
       where the film puts them (2,457 L). Both are readable in the render.
     - The welcome panel's emblem and Manx line are ESTIMATED, as `signs.yaml` says.
   - **Ballacraine:**
     - The three-panel stack (Peel / Castletown / Ramsey, Kirk Michael) stands on two posts at 12,136 L.
     - The 2023 frame shows a **brown strip and a blue panel beneath it**. The audit row knows this and drew none, since
       the text is unreadable. A plain blue panel of the right size would match the silhouette, with no text claimed.
8. **The Nook's black bales read as rocks** (SEEN: `x_59500` against 1228.6 / 1229.0 s).
   - Each "black bale" is an octagonal prism with a mottled grey stone-like texture. The yellow mesh barrier passes
     through it.
   - Wrapped bales are round, with a dull black plastic sheen. In the film the blocks sit in the junction mouth; here
     the bale is at the road edge.
   - The film check lists `RaceDay_block_white_wrap` and `RaceDay_block_chevron` as unclassified (2 objects).
   - The film also shows black-and-white painted kerbs all along the left at the Nook; the build has none (0.28.0
     paints Bray Hill only).
9. **The TT corner boards are the 2023 design and the films' 41; the famous ones are missing, and most sketches are
   ours** (SEEN: `corner_boards.csv`, atlas, build log).
   - 41 boards, all SEEN, 820 triangles. 5 use the official shop sketch; **36 use our centre line** (ESTIMATED).
   - The Quarterbridge sketch hooks back on itself like a hairpin and leaves the top 60 % of the panel empty orange.
   - **No board at Bray Hill, Glen Vine, Crosby, Kirk Michael, Sulby Bridge, the Bungalow, Windy Corner,
     Creg-ny-Baa, Hillberry or Cronk-ny-Mona.** The films did not show them, which
     does not prove they are absent: chase-camera framing and banking hide verges.
   - Not checked: the Learn 2017 and Higgins 2016 films in `work/` for these corners.
10. **Verges and grass read as mown lawn, and the Bungalow is lime-green** (SEEN).
    - Rhencullen R (509.4 s), Brandish (1171.3 s) and Cronk-y-Voddy R: films show long rough or dry khaki grass, gorse
      and scrub; the renders show smooth golf-green lawn with sparse tufts.
    - The Bungalow's infield (49,550 L) is bright lime-green; the film (1028.2 s) shows olive moor grass.
    - Greeba Castle and Ginger Hall:
      - Their padding is drawn as plain tall slabs.
      - At Ginger Hall (658.7 s) the film shows blue boards about 1.2 m along both sides, the left one on a white rail
        fence. The build has one tall slab on the right and a single lumpy blue bale on the left.
    - 0.28.0's olive moor (`moor_film`) touches the Mountain's moor only, not the lowland verges or the Bungalow's
      lawn (ESTIMATED from the CHANGES line).

**What is right:**
- **Governor's dip entry** (SEEN, `x_59860` against 1243.2 s): grass bank, dry-stone wall on top and blue boards at the
  hairpin end, as the film shows. The wall's tone is a little warm and pink against the film's grey (ESTIMATED).
- **Crosby Co-op:**
  - My render looking back from 7,600 shows the charcoal store, its pale roof, the car park and the totems.
  - From the saddle (7,460, 7,500) the hall and the tall stone wall hide most of it, and the 2023 frame (164.4 s) only
    glimpses it at the far left. That agrees (ESTIMATED).
  - The Costa and Co-op totems read clearly.
- **Kate's** (SEEN, `x_54580` against 1126.5-1127.8 s): the blue One way on its yellow board is there. Two points to
  check:
  - **Centre line:** the film shows a **double** white line; the render shows one solid band. The data has double
    lines at Kate's (`docs/road-paint.md`), so this may be the renderer merging the 175 mm gap. Check in the game.
  - **The cottage:** the uphill block (54,601 R, 45 m², 2 storeys) reads taller than the cottage it adjoins. The
    Protected Buildings Register entry quoted in `landmarks.csv` says a *single-storey* former cattle store.
- **The Verandah** (SEEN, `18_verandah` against 994.5 s): low wall right, bank and fence above, the drop and sea left.
  It is right in form; only the colour is wrong, which 0.28.0 fixes.

## 2. The 0.27.0 changes against the films

| Change | Verdict | Evidence |
| --- | --- | --- |
| Braddan map sign + "Welcome to Braddan" (2,456 L) | **Right** place, readable | `x_2420`; 70.3, 70.8 s |
| Parish welcome sign type | Works; emblem and Manx line ESTIMATED | `signs.yaml` |
| Ballacraine stack sign (12,140 L) | **Right**; brown strip and blue panel beneath not drawn | `x_12120`; 244.4 s |
| Crosby Co-op + Costa | **Right**: store, car park, totems; mostly hidden from the saddle, as in the film | r7460, r7600back; 164.0-164.4 s |
| Governor's dip-entry wall + blue boards | **Right** | `x_59860`; 1243.2 s |
| The Nook blocks, bales, chevron | Present; **bales read as rocks** and cut the barrier; unclassified in the check | 1.8 |
| Kate's One way + open grass | **Right**; double centre line and cottage height to check | `x_54580`; 1127.3 s |
| Grandstand house + marquees | House placed; **the oversized block's removal uncovered real buildings** (−0.2 % buildings); navy all over | 1.2 |
| TT corner boards (41, 2023 design) | Design and placement as the films; 36 sketches ours; famous corners absent | 1.9 |

**Marquees:** the paddock's 20 peaked marquees show only as a white zigzag over a plain grey wall about 1.5 m. The film
(1264.5 s) shows long low white tent walls behind a low pale wall, so more marquee and less wall (ESTIMATED).

## 3. The 20 places, most wrong first at each

Each row: render station / film frame (2023 s, 2025 s). Items are SEEN in the render-film pair unless marked.

| Place | Station | Most wrong, ranked | Frames |
| --- | --- | --- | --- |
| St Ninian's | 580 | 1. Right: brick semis, stone house with flags, against rendered 1960s-70s detached houses with low white walls; 2. left: blue rail, bare field, against dark railing and mature trees; 3. 145 rule-made people on 580-800 (COMPUTED) | 25.5 / 27.9 |
| Ago's Leap | 1,320 | 1. Left: Georgian three-storey blocks against 1930s detached houses on a planted bank behind a low retaining wall; 2. right: rubble wall against tall clipped hedge and mock-Tudor house | 38.7 / 38.0 |
| Snugborough | 3,710 | 1. The modern three-storey townhouses on the right (about 3,780-3,880 R) are missing; 2. the yellow-black sign and hatched centre at the junction | 100.8 / 84.7 |
| Ballagarey | 5,900 | 1. Left near is an open lawn with a bungalow and a notice board; the film shows a continuous tall hedge, then the junction; 2. too suburban and open overall (ESTIMATED: alignment ±40 m here) | 140.2 / 117.9 |
| Crosby | 7,500 | 1. Right hedge 1.3-1.9 m against about 3 m; 2. painted kerbs on the left (film) missing; Co-op right | 163.8-164.4 |
| Greeba Castle | 9,270 | 1. 108 people on an open lawn where both films show rhododendron and nobody; 2. white Georgian house where the castle stands in trees; 3. blue padding short and broken against continuous | 192.4 / 161.5 |
| Ballaspur | 12,540 | 1. A smooth grey slab about 1.5 m on the left (12,545-12,620) where the film shows a hedge bank with a short blue fence (object not identified); 2. far-flank curtain top right | 259.7 / 217.7 |
| Doran's Bend | 13,620 | 1. Black-and-white painted kerb on the right (film, strong) missing; otherwise close | 280.5 / 236.2 |
| Cronk-y-Voddy | 16,760 | 1. Right beyond 16,830: smooth lawn and white houses in view where the film shows hedge and trees; 2. hedges as opaque mossy domes (carried) | 358.5 / 299.3 |
| Handley's | 19,070 | 1. The roughly 3 m retaining wall with the cottage on top drawn as 2 m with a lawn; people in front of it | 399.5 / 332.3 |
| Rhencullen | 24,460 | 1. 145 rule people on the right where both films show nobody; 2. right verge mown lawn against long rough grass and scrub; 3. left timber paling fence (film) not seen | 509.4 / 416.5 |
| Ballacrye | 28,500 | 1. Left: the pebble-dash house gable at the road edge drawn set back behind a hedge bank; 2. right hedge about 3 m drawn low | 585.9 / 478.3 |
| Ginger Hall | 32,500 | 1. Padding: one tall plain slab right, a lumpy bale left, against continuous boards about 1.2 m on both sides; 2. far-flank curtain; 3. the pub reads as a gable, not the long front | 658.7 / 538.8 |
| Milntown | 36,590 | 1. Right hedge bank about 2 m with people visible over it, against 3-4 m and nobody; 2. left marshal tent (film) not seen in this view | 742.3 / 606.7 |
| May Hill | 38,510 | 1. Right: open lawn, houses and people where the film shows the rubble wall with a fence on top; 2. painted kerbs right missing | 789.4 / 644.3 |
| Waterworks | 39,960 | 1. The marshal hut, chevron board and red-white barriers ahead (film) not in view; 2. big trees over the left where the film shows scrub and sky | 833.6 / 683.7 |
| Mountain Box | 45,830 | 1. Moor colour (0.28.0); 2. the blue fence at 45,826 L is drawn about 40 m and tall against about 19 m in the film | 953.3 / 785.9 |
| The Verandah | 47,930 | Close; colour only (0.28.0); wall stone warmer than the film's slate | 994.5 / 820.3 |
| The Bungalow | 49,550 | 1. Black pad monolith 49,561 L; 2. lime-green infield; 3. race-day vans and crowd on the right where 2023 shows few (race-day choice) | 1028.2 / 846.8 |
| Brandish | 56,870 | 1. 252 rule people on lawn where both films show nobody; 2. lime lawn against dry khaki grass; 3. two brick huts and white pillars on the right (not in either frame; ESTIMATED) | 1171.3 / 968.1 |

**Across the 20:**
- The film check calls almost all of these `agree`. Of about 50 station-sides per place it finds only 0-7 `wrong`, `far`
  or `extra` (COMPUTED).
- It checks the edge's class and set-back, not its height within the class, the house type, the crowd, or the
  verge's surface. The places that look most wrong are the ones it cannot see.

## 4. Reliability

**Build:** clean.
- Survey alignment: worst km median 72 m (km 49), 0 failed (unchanged).
- Signs:
  - **3 placed in the road and moved clear (0.26.0: 2)**; 83 moved clear of the road.
  - 102 drawn, 83 faces, 41 corner boards, 1 parish welcome, 3 direction signs.
- The verge-overlap warning ("a bend is tighter than the corridor width") is still there, as in 0.26.0.

**Export:** 14,411 meshes (0.26.0: 14,465), 195 materials, no error or traceback lines, exit 0.

**Film check:**
- Edges 96.8 %. **Buildings 92.1 → 91.9 %** (1.2). Runs of 30 m or more: 20. **Unclassified 2** (the Nook blocks).
- `regressions.csv` is empty. Heights unchanged (all within 94.5 %).

**Film coverage (build log):**

| Side | Film | Map | Old log | Film-open | Rule | Bare runs over 100 m |
| --- | --- | --- | --- | --- | --- | --- |
| Left | 82.2 % | 3.3 % | 0.2 % | 10.4 % | 3.9 % | 0 |
| Right | 82.6 % | 2.9 % | 0 % | 10.6 % | 3.9 % | 0 |

**Crowd:** 11,119 spectators, sunk 0.86 %, head hidden 5.01 %, unsupported 26, film cap 0.89 x (all as 0.26.0).

**Tooling gaps (new or still open):**
1. The film check cannot see a wrong height within a class (5), a house type (6), or the verge surface (10).
2. No check ties a dressing pad to its sign (4).
3. No check counts rule crowd placed where both films log nobody (1).
4. New RaceDay materials are not classified until someone adds them (`RaceDay_block_*`).

## 5. Performance (COMPUTED from the logs; the game unmeasured)

| Measure | 0.26.0 | 0.27.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,242,935 tris / 883 objects | 1,244,909 / 881 | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.005 M / 1.115 M / 1.189 M | 1.007 M / 1.117 M / 1.191 M | — |
| Textures | 1,688.5 MB, 519 DDS | 1,687.2 MB, 523 DDS | 3 GB per view |
| Collision | 1.33 M tris | 1.33 M tris (1,329,668) | — |
| Corner boards | 89 | 41 (820 tris, one 2048 x 1024 atlas) | — |

- 0.27.0 costs the same as 0.26.0.
- Frame rate has not been measured since v12; the TestBed fps run is still waiting.
- The fps risk is unchanged in kind (ESTIMATED), ranked:
  1. moor and tuft alpha;
  2. hedges and crown cards (including the far-flank cards of 1.3);
  3. crowd cards.
- Cutting the rule crowd where the films show nobody (1.1) would also cut crowd cards.

## 6. Cards for Chris

1. **Crowds where both films show nobody** (1.1).
   - Recommended: apply the Mountain's `film_empty_share` (0.2) lap-wide where the 2025 race-day film logs "none" with
     medium or high confidence. That keeps a race-day sprinkle and removes about 4,000 people from verges the race-day
     film shows empty.
   - Alternative: keep full published density (as now).
2. **Corner boards at the famous corners** (1.9).
   - Recommended: re-check Bray Hill, Sulby Bridge, the Bungalow, Windy Corner, Creg-ny-Baa and Hillberry in the
     Learn 2017 and Higgins 2016 films, and add only what a frame shows.
   - Alternative: stay with the 41.

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60+ fps on the
Sim Centre's RTX 3080 rigs. Ranked by how far each holds the course back. Not listed: what 0.28.0 already does
(reverse sign check and the 54 filmed signs, start/finish crowd and wall, sight fallback, Braddan seated crowd, Windy
fence, Kirk Michael garden walls, Bray Hill houses, kerbs and railings, olive moor).

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No fps since v12; 15 M lap tris, 1.7 GB, moor, hedge and flank alpha | 5 |
| 2 | **Crowd truth off the Mountain** | 5,207 rule people where both films show nobody (Brandish, Greeba Castle, Rhencullen, Milntown) | 1.1 |
| 3 | **Enclosing edges too low or open** | Handley's wall and cottage, May Hill wall, Milntown, Crosby and Ballacrye hedges; height classes too wide to catch | 1.5 |
| 4 | **Hedge and wooded-edge form; far-flank curtains** | Opaque mossy domes (carried); flank cards as flat green planes at Ballacraine, Ballaspur, Ginger Hall | 1.3 |
| 5 | **Lowland ground cover** | Mown-lawn verges where the films show rough grass and scrub; lime Bungalow infield | 1.10 |
| 6 | **House types outside the villages already fixed** | Douglas suburbs (St Ninian's, Ago's Leap), Snugborough new-builds, Ballacrye gable, Grandstand run-in back buildings | 1.2, 1.6 |
| 7 | **Race-day dressing quality** | Black bales as rock prisms; padding as tall plain slabs (Ginger Hall, Greeba); orphan sign pads (Bungalow monolith) | 1.4, 1.8 |
| 8 | **Painted kerbs beyond Bray Hill** | Nook, Doran's, May Hill, Crosby (films) | 3 |
| 9 | **Iconic signage completeness** | Corner boards at the famous corners; Ballacraine lower panel | 1.7, 1.9 |
| 10 | **Check tooling** | No height-within-class, house-type, verge-surface, crowd-against-none or orphan-pad checks | 4 |
| 11 | **Shader state, road feel, light, AI, package** | Scenery IBL off since 0.19.2; Ballaugh −2.72 g; mist and dusk untested; `.aiw`; ModMgr | review-v0.26.0 |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris | **fps** | Carried: TestBed lap at Full and High on the installed build; captures at Ballacraine 12,150 (flank cards), Brandish 56,900 (crowd), the Mountain | fps by km in a findings section | S | none |
| 2 | Chris (card 1), then main session | **Crowd against "none"** | Lap-wide `film_empty_share` where the 2025 film logs none (med or high); add a build line counting rule people in both-films-none cells | About 1,000 such people or fewer; Brandish and Greeba renders show verges as the films | S | lowers |
| 3 | Main session | **Orphan pads** | Drop or shrink `film_padding` sign_post pads with no drawn sign within 15 m (13), or draw the sign where a frame reads it; fail the build on a pad taller than 1.8 m with nothing above it | `19_bungalow`: no black slab at 49,561 L | S | none |
| 4 | Main session | **Tall enclosing edges** | Data rows (with frames): Handley's 19,100-19,150 R retaining wall about 3 m, ground behind raised to the cottage; May Hill 38,560-38,600 R wall + timber fence about 2.5 m; Milntown 36,621-36,678 R hedge bank about 3.5 m; Crosby 7,560-7,600 R hedge about 3 m; Ballacrye right hedge about 3 m. Split the "high" classes (2-2.5 / 2.5-3.5 / over 3.5 m) in the survey merge | Renders against 399.5, 789.4, 742.3, 164.4, 585.9 s | S-M | low |
| 5 | Main session | **Far-flank curtains** | Add far-tree-card zones (or `clear_shells`) at Ballacraine 12,050-12,300, Ballaspur 12,450-12,650 and Ginger Hall 32,400-32,600; review every `near_flanks` card within 150 m of the road against the survey's open-field rows | `x_12120` and `13_ginger_hall`: no flat green planes; open field and single crowns | S | none or lowers |
| 6 | Main session | **Grandstand run-in back buildings** | Add the dark two-storey house and the long low brown-roofed building behind the car park (60,480-60,560 R, 30-50 m; frame 1264.0 s); paint the new house white below navy | Buildings back to 92.1 %; `x_60520` against 1264.5 s | S | none |
| 7 | Main session | **Race-day dressing look** | Black bales as round wrapped bales (dull black sheen), kept clear of the barrier line; padding at Ginger Hall and Greeba about 1.2 m and continuous along the film's runs; classify `RaceDay_block_*` in the film check | `x_59500` against 1229.0 s; `13_ginger_hall` against 658.7 s | S | none |
| 8 | Main session | **Lowland verge surface** | A rough-grass verge material and denser tufts where the survey says long grass, gorse or scrub (Rhencullen, Brandish, Cronk-y-Voddy); the Bungalow infield to the moor's olive | Place renders against the frames | M | tuft alpha: measure |
| 9 | Main session | **Painted kerbs** | Extend 0.28.0's Bray Hill kerb paint to the film-logged runs at the Nook (59,450-59,560 L), Doran's (13,650-13,750 R), May Hill and Crosby | Renders against 1228.6, 280.5, 789.4, 163.8 s | S | none |
| 10 | Main session, after the 0.28.0 renders | **Suburban house types** | If 0.28.0's Bray Hill houses stop short: St Ninian's and Ago's Leap rendered detached houses with low walls and planted banks; Snugborough's three-storey townhouses (about 3,780-3,880 R) | `01`, `02`, `03` place renders against 25.5, 38.7, 100.8 s | M | low |
| 11 | Chris (card 2), then main session | **Corner boards** | Re-check the famous corners in the 2017 and 2016 films; redraw the Quarterbridge sketch to fill the panel | Board list with frame times | S | none |
| 12 | Main session | **Ballacraine lower panel** | A plain blue panel and brown strip below the stack, sized from 244.4 s, no text | `x_12120` against 244.4 s | S | none |

**Order:**
- Item 1 decides every cost. Items 2 and 3 are small and remove the most obviously wrong things in view.
- Items 4-7 close the largest look gaps the film check cannot see; 8-12 follow.
- Before item 10, look at the 0.28.0 place renders. Before item 4, add the height split so the check guards it.
