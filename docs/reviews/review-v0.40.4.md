# Review of full-lap 0.40.4 (19 Dec 2026)

Written 19 Dec 2026 by a review session (Opus), read-only apart from this file. Nothing was built, exported or installed,
and rFactor 2 was not opened. The build judged is `out/backup/build_lap_v0.40.4` (built in `.claude/worktrees/staging-0.40`
from `57af91c`), the fourth fix-only patch on 0.40.0. It is not exported and nothing since 0.39.1 has been seen in the
game. 0.40.5 (building as I write) adds Governor's roundabout arms (T-071 part 1) and the hedge face shading (T-091 part 2):
**neither is in 0.40.4** (`git merge-base`: `0e3c705` and `6c503f8` are not ancestors of `57af91c`), so this review does
not judge them.

**Words.** **SEEN** means read in a file, measured in the build with a tool, or looked at in a render or film frame (file
given). **ESTIMATED** means my judgement. Stations are lap stations; L and R are the driver's left and right.

**Sources.** Build files of the backup (`centreline.csv`, `objects.csv`, `junctions.csv`, `road_paint_items.csv`,
`draw_budget.csv`, `scenery_s06.obj`, `scenery_s12.obj`). Logs `out/logs/build_v0.40.4/chk_*.log` and
`tools/build_compare.py` against 0.40.3. Film check `.claude/worktrees/staging-0.40/out/film_check/v0.40.4/`
(`accuracy_runs.csv`, `height_misses` in `chk_film_check.log`). `tools/alpha_cost.py` at 2,100, 2,400, 34,750 and
35,750 m (my runs). Renders: 24 of mine, `work/review_v0.40.4/v_<station>.png` (`tools/render_offline.py`, triple,
1280 x 720, eye 0.9 m), and three of the coordinator's 0.40.4 renders (`work/review_v0.40.0/p4/r_2250.png`,
`r_41000.png`, `r_53720.png`). Film frames cut at the same stations through the checked alignment
(`tools/film_survey.py frame ... --grab`): `work/review_v0.40.4/f_video_car2022/` (2022 road-car film, April, open
roads, slow, the better anchored film) and `f_video_2023/` (2023 onboard, June, race). All private, never committed.
Map facts: OpenStreetMap contributors, ODbL. **Renderer caveats** (`docs/offline-render.md`): no IBL probe, no haze or
fog, saturation x1.5, harder shading, and it casts tree-card and shade-sheet shadows the game may draw differently.
Haze, colour grade, pop-in and flicker can only be judged in the game. The eye at 0.9 m is lower than a car driver's
(about 1.1 m): banks and parapets look taller in these renders than from the rig.

## 1. Verdict and top findings

**Verdict: a sound build to export when Chris says, but 0.40.5 is the one to export** (it adds the hedge face shading and
Governor's arms, which are foliage and junction work he will look for). Nothing found would stop the track loading, the
export running or the AI lapping (AI lap 1,126.8 s in 0.40.0 to 0.40.4; collision 219,842 triangles, 0 objects without
an outline). The four patches did what their notes say, with the checks to prove it. What holds the course back is no
longer the 33 points: it is the **near ring's ground and growth** (pavements, verge strips, bank faces, hedge form) and
**junctions that do not show their paint and furniture** from the approach.

1. **Pavements are drawn as grass where the films show a footway, at Quarterbridge and on the Braddan straight.** SEEN
   `v_1930.png` (R: a green strip with plant sprites between the double yellows and the wall) beside 2023 54.2 s (a grey
   footway 1.5-2 m to the wall), and `r_2250.png` (R: grass verge to the wall) beside 2023 66.7 s (a wide grey footway).
   This is T-011's fault (Chris, 08:05) confirmed at two of the first places a customer drives. Both are in the slowest
   half-kilometre or next to it, and a footway costs nothing in leaves.
2. **Cronk-ny-Mona's course paint is not visible in the lap.** SEEN `v_58280.png` and `v_58330.png`: plain centre dashes,
   no right-turn lane line, no arrows, no second island, while the 2022 car film at 3,150.4 s (58,280) shows the
   ahead-and-right arrow and the lane line in the foreground. `road_paint_items.csv` places both arrows at 58,320 only.
   Either the paint sits about 30-40 m late against the 2022 film's own alignment or it is not drawn on the lap; my
   attempt to read lateral offsets from `Markings_234_line_white` was inconclusive (ESTIMATED). 0.40.0 said "the proof is
   the plan of the next lap build"; I find no such plan in the logs. Chris named this junction (point 32).
3. **A faceted low-poly "gem" shrub stands on open lawn at Cronk-ny-Mona (58,335 L) and a dark faceted boulder-like mass
   fills Governor's roundabout island (59,840).** SEEN `v_58330.png`, `v_59825.png`; the 2023 frame at 1,238.8 s shows
   the island as a bed of pink-flowered shrubs with a yellow keep-left bollard. These two are what a regular will laugh
   at first. 0.40.5's T-071 redraws the island's kerbs, not, as far as its log says, the planting.
4. **Hedges still read as large faceted clipped masses at the places Chris named and at junctions.** SEEN 33,300 R
   (`v_33300.png`: straight-ridged boxes, dark triangles at the foot, no verge in front) beside the 2022 film at
   1,904.1 s (an ivy-clad tree wall behind a 2-3 m grass verge) and 2023 675.5 s (a stone-faced bank with long grass and
   gorse falling over it); 18,500 R; 12,235 R at Ballacraine (a 4 m smooth slab); 58,870 L at Signpost (a 3-4 m hedge
   bank overhanging where the 2022 film at 3,187.7 s shows a low grass bank with a rubble wall). The leaf texture's scale
   is large and evenly lit (9,594 R against 2022 609.0 s). 0.40.5's shading (finer leaves, darker foot) is the right first
   step; the forms are unchanged.
5. **Bank faces are flat textured planes, not growth.** SEEN Glen Helen 15,300 L (`v_15300.png`: a steep mossy-rock
   texture with a ruled top) beside 2023 321.9 s (deep fern and bracken over the whole bank); the Nook lane 59,610 L
   (`v_59610.png`: a lawn with flat dark cut-out clumps) beside 2023 1,231.8 s (fern to the kerb). This is the game-video
   lesson 3 ("the foot is never seen") and T-012's strip, at its strongest.
6. **The slats are still there, and not only at 2,250.** SEEN `r_2250.png` (0.40.4): the straight-edged dark panel in the
   right crowns; `v_18500.png` (Handley's, L): a crown of pale layered cards with a dark rectangle and a level brown
   stick through it, and roadside grass cards with level tops. T-092 traced 2,250's panel to shade-sheet shadows; the
   game test with Shadows Low is the cheapest answer and doubles as the frame-rate test (finding 9).
7. **The far view shows the sea where the 2023 film shows land, and too much of it.** SEEN `v_53780.png` and `r_53720.png`
   (Kate's): a broad cyan sea band across the centre and right horizon; 2023 1,108.4 s shows hazy blue hills and fields
   there and no sea. `v_54900.png`: a wide bright sea band above the land; 2023 1,133.4 s shows a thin pale line. Also at
   the Creg (`v_55390.png`). Offline has no haze, so the band's brightness is not proof, but its height above the land
   is geometry: the far land in that direction is too low or missing (and Chris's point 30, "houses floating on water
   from Kate's", is the same fault seen from the other side).
8. **Sulby crossroads has lost its church.** SEEN `v_30915.png`: a plain two-storey stone block with rows of small windows
   on the far right corner; 2022 film 1,769.2 s: St Stephen's church with its tall spire and pointed windows faces the
   course across the crossroads, the shop on the near right has a pink awning. A landmark every regular knows. Two rubble
   piers stand alone on the grass at the near right corner in the same render.
9. **2.0-2.5 km is not limited by leaf overdraw alone.** MEASURED: leaf cover there is 7.8-10.3 screens (2,000 10.25,
   2,100 8.59, 2,250 9.95, 2,400 7.81), lower than 13,500 m (14.50) and 59,700 m (17.52), which ran at 112 and over 110 on
   the 0.39.1 drive, and the 34.5-36 km stretches at 111 fps carry 4.6-7.4. What 2.0-2.5 km has most of is objects and
   shadow casters: 819 objects drawn and 105 casting shadows at 2,250 against 608 and 62 at 13,720 (render logs), and the
   lap's worst view (1,016,347 triangles: Terrain 168k, Trees 149k, Walls 142k, Douglas's FarBuildings 99k, TreesFar 70k).
   ESTIMATED: draw calls and the shadow pass, not fill. Measure Shadows Low there first.
10. **The edges-on-tarmac list (107 objects) is a baseline nobody has triaged.** SEEN `chk_walls_on_pad.log`: it holds
    large faults beside harmless ones: a building on Ballacraine's junction tarmac (`Buildings_049`, 618 vertices,
    12,275 L, up to 9.2 m), one on Sulby's service-way tarmac (`Buildings_123`, 30,882-30,897 L, up to 9.9 m), Ballaugh
    Bridge's railing over the Glen Road mouth (`Walls_111_bld_wall`, 3,718 vertices, 27,507-27,515 R), Bray Hill's
    hedge (563-737 R), and `Buildings_001_bld_wall` "0-60,789 R" (an object spanning the lap: a station-mapping artefact).
    `build_compare.py` marks only new rows, so the old ones never get looked at.

## 2. Junctions (priority 1)

Each film frame is at the render's station through the checked alignment. "Reads as a junction" is my judgement from the
approach (ESTIMATED).

| Junction | Render | Film | What a regular notices first | Reads as a junction? |
| --- | --- | --- | --- | --- |
| **Quarterbridge**, 1,930 | `v_1930` | 2022 154.2 s, 2023 54.2 s | Good: the hatched approach, disc, boards on the wall, the pub. Wrong: the right footway is a green strip with sprites to the wall (finding 1); the film's continuous red-and-white water barriers round the far side are a mix of boards and a short red pad | **Yes**, the best on the lap |
| **Braddan Bridge**, 2,630 | `v_2630` | 2023 76.4 s | Clean since 0.40.2-0.40.3: no wall in the mouth, the Joey Dunlop Foundation on the right. A pale rough stone slab of a kerb island in the right foreground; give-way paint at Braddan Road not readable from here | **Yes** |
| **Ballacraine**, 12,235 and 12,265 | `v_12235`, `v_12265` | 2022 756.5, 758.4 s | The former hotel, the lights and the stop line are right. The ring of yellow crowd barriers across the A1 and A3 mouths (race-day, T-056) where the open-road film has a wide forecourt with potted shrubs. The 4 m smooth hedge slab on the right. `Buildings_049` stands on the junction's tarmac (finding 10) | **Yes**, a race-day junction |
| **Ballaugh Bridge**, 27,480-27,505 | `v_27480`, `v_27505` | 2022 1,586.4, 1,588.1 s; 2023 563.5 s | The Raven, the terrace, the white railings on white parapets. MEASURED parapet 0.6 m, railing top 1.46-1.51 m (`Walls_109/111`), as the films; it looks taller only from the 0.9 m eye. The film's blue padded barrier across the Raven's corner is a row of yellow crowd barriers. Film check run 27,530-27,560 L ("wide tarmac junction and island") reads barrier, fence and wall | **Yes**; the Glen Road mouth is half closed by railing (`Walls_111` on its tarmac) |
| **Sulby crossroads**, 30,890-30,915 | `v_30890`, `v_30915` | 2022 1,767.9, 1,769.2 s | The church is missing (finding 8). The hotel and its benches are there; the near left building is white render where the film has dark stone. Two lone rubble piers on the right corner's grass | **Partly**: arms and give-way lines yes, the place no |
| **Parliament Square**, 38,125 | `v_38125` | 2022 2,168.7 s | Good: the Swan, Kestrel Insurance, LUXE, the hutch, black-and-white kerbs, lights, the monument with railings. The car film shows the approach's The Central and a white van; nothing wrong I could see beyond the Swan's 1.5 m blank render wall | **Yes** |
| **The Bungalow**, 49,650 | `v_49650` | 2022 2,743.5 s (fog), 2023 1,029.5 s | The footbridge and Monster board are right. The film's approach is a wide double-white-lined carriageway with level-crossing signals on both sides; the model shows a narrow road with a dashed centre line, and no signal posts I can see at 50 m. Three big blue bales on the right where the film check (run 49,640-49,670 R) and both films show an open verge and the car park. Paint here needs a written reason (`windows-findings.md`): the two films are one | **No** from 50 m; it reads as open road with a bridge |
| **Creg-ny-Baa**, 55,390 | `v_55390` | 2022 3,003.4 s, 2023 1,143.4 s | The pub and its lettering are right; the Back Road mouth on the left is open. The stand is a solid dark stepped block where the 2023 film has open steel tiers; a grey windowless slab hangs at the top left of the view (unidentified); the sea band beyond (finding 7). The film's black-and-white kerb on the right of the bend is not there yet at 55,390 | **Yes** |
| **Cronk-ny-Mona**, 58,280-58,330 | `v_58280`, `v_58330` | 2022 3,150.4, 3,153.2 s | No lane line or arrows (finding 2). The 2022 film's left side is a rubble wall and hedge with a lay-by and footway; the model is an open lawn to the houses with a faceted gem shrub (finding 3). The bus shelter on the lane's corner is a grey wall block | **No**: it reads as a bend with houses |
| **Signpost**, 58,870 | `v_58870` | 2022 3,187.7 s, 2023 1,208.7 s | The splitter hatch, the give-way row, the disc and the black-and-white kerbs read right (T-081 holds up). The left is a 3-4 m overhanging hedge bank where the 2022 film shows a low grass bank, a rubble wall end and a red-and-white post; the keep-left bollard on the splitter island (yellow, lit) is a plain grey post | **Yes**, the left wrong |
| **Governor's roundabout** (as in 0.40.4), 59,825 | `v_59825` | 2023 1,238.8 s | The island is one dark faceted mass (finding 3); a sea band shows through the gap ahead at road level, where the film has trees and haze. Boards and the A18's line are there. The arms and lane arrows arrive in 0.40.5 (T-071), not here | **Partly** |

**The pattern.** Junctions worked on since 0.39 (Quarterbridge, Braddan, Parliament Square, Signpost, the Creg) read as
junctions. The ones that fail fail on **paint you cannot see from the approach** (Cronk-ny-Mona, the Bungalow) and on
**what stands at the corners** (Sulby's church, Cronk-ny-Mona's lawn and shrub, Governor's island), not on mouth
geometry. Race furniture (yellow crowd barriers, bales) stands at four mouths where the open-road film has none; that is
T-056's choice from the 2023 race film and is consistent, but it competes with race-day life being off: worth one card.

## 3. Foliage at the roadside (priority 2)

| Place | Render / film | Cause (form, shading, texture scale, colour, density, the foot) | Lever |
| --- | --- | --- | --- |
| 9,594 R, Greeba | `v_9594`; 2022 609.0 s | Form fine (a clipped hedge, as the film). **Texture scale** about twice the film's leaf size, **shading** even, no dark foot, no sprigs above the top line | T-091 part 2 (0.40.5) is exactly this; judge it on 0.40.5 |
| 33,300 R, Kerrowmoar | `v_33300`; 2022 1,904.1 s, 2023 675.5 s | **Form**: rounded boxes with straight ridges; **the foot**: dark triangles, no verge in front, no stone face; the films show a stone-faced bank with growth over it (2023) or a tall ivy wall behind a wide verge (2022) | Hedge shells (T-091 round 4, item 4 of the plan); the stone face of the bank first |
| 18,500 L and R, Handley's | `v_18500`; 2023 388.0 s | L: **density** (open grass with tall cards whose tops are level and whose edges show as rectangles) where the film has a dense hawthorn hedge in blossom; a crown of stacked pale cards with a dark panel (slats). R: faceted masses with flat grey triangles at the foot | Grass cards: alpha-cut tops; crown: T-092; the left hedge is a data question (the film shows one: check the survey row) |
| 12,235 R, Ballacraine | `v_12235`; 2022 756.5 s | **Form and height**: a 4 m smooth slab with blocky lumps on top; the film's right corner is a low clipped hedge on a red-capped wall before the cottage | Survey row or junction layout edge |
| 2,250 L and R, Braddan straight | `r_2250`; 2023 66.7 s | **Density** at eye level: the model shows big grey trunks with fields and a farmhouse visible through the wood on both sides; the film is a solid wall of sunlit leaves down to the wall top. **Colour**: the film's crowns are bright yellow-green in sun; the model's mid-green with dark panels | An understorey band (shrub layer) along the woods' road face would hide the trunks and the fields; it costs overdraw in the slowest stretch, so only with the fps answer (section 5) |
| 15,300 L, Glen Helen | `v_15300`; 2023 321.9 s | **The foot and density**: a sheer textured face where the film has fern and bracken 0.5-1 m deep | T-012 (verge strip) and T-013 (banks): fern cards on bank faces |
| 59,610 L, the Nook lane | `v_59610`; 2023 1,231.8 s | **Density**: a lawn bank with a few flat dark clumps (0.40.2's `bank_seam` growth) where the film has fern to the kerb | As above; `hedges_r4.bank_seam` is not the answer here |
| 58,870 L, Signpost | `v_58870`; 2022 3,187.7 s | **Form and height**: a 3-4 m hedge bank overhangs; the film shows about 1 m of grass bank | Survey row check |

**What the game-video note predicts, and what I see.** Its lesson 2 (fine leaf skin, dark foot) is in 0.40.5 for hedges.
Lesson 3 (the strip that hides every foot) is the biggest single gap in these 24 renders: every rural frame of both films
has long grass, ferns or umbellifers at the foot; the model has a flat lawn verge and a hard line at nearly every one.
Lesson 4 (crowns, not trunks) is the 2,250 finding. Lesson 1 (dark interiors, muted greens) cannot be judged offline
(saturation x1.5), but every model hedge is evenly lit where the films' are dark inside and bright only at the tips.

**Cost.** Hedges draw no alpha (`chk_alpha.log`: `Hedges ... 0.000 alpha` at all five places), so hedge form costs
triangles only; a 1 m road face is about +7 % hedge triangles (`docs/hedges.md`). A verge strip and fern cards are alpha:
on a section build, measure `alpha_cost.py` at 2,000-2,500 and 13,500-13,850 before and after, and keep NearTufts-style
two-level LOD (160 m switch-in) so the cost stays within 150 m.

## 4. Mountain views (priority 3)

| Place | Render / film | Seen |
| --- | --- | --- |
| Gooseneck, 41,000 | `r_41000`; 2022 2,354.7 s, 2023 863.2 s | The inside is now straw moor (T-064 worked). The apron on the left is a broad pale tarmac area where the 2022 film shows a narrow lay-by and a gorse bank; the right is bare grass where the film has gorse clumps (the shrubs went with T-076 lap-wide on the Mountain: the Gooseneck is below the moor line and had gorse) |
| Mountain Mile, 45,000 | `v_45000`; 2022 2,524.9 s, 2023 940.5 s | Layout right (fence, wall line on the left, posts on the right). The moor is uniform straw-orange; April 2022 agrees, June 2023 is olive-green with gorse and the right falls into a deep valley with far ridges, which the model shows only as a rising slope. The left cut bank's texture is a pastel camouflage of large blotches. The 2022 film shows marker posts about every 20-25 m on the right here (ESTIMATED from the frame); the model's median is 40 m (`chk_marker_posts`) |
| 50,300 | `v_50300`; 2023 1,042.3 s | Close to the film in layout; the moor uniform; the film's bright green verge strip with yellow flowers is a pale green |
| Kate's, 53,720-53,780 | `r_53720`, `v_53780`; 2023 1,107.2, 1,108.4 s | The cutting is now a heather slope (T-013 worked), but the outcrop is a terracotta-red block at the foot and the dry-stone wall on the ridge is near black where the film's is pale grey loose stone. The sea where the film shows land (finding 7). Kate's two roadside trees on the right are in the survey (54,625 R "two pollarded small trees"), not checked here |
| Approach to the Creg, 54,900 | `v_54900`; 2022 2,979.7 s, 2023 1,133.4 s | The road runs between two continuous banks with ruled tops; the 2023 frame shows the right side open to the patchwork fields with a low verge. The survey rows disagree (2023 "sod_bank mid" against Harrison "open grass verge, field beyond", 54,833-54,959 R), so this is a data call. The sea band is far too wide |
| The Creg, 55,390 | `v_55390` | Sea as above |

**No haze in any offline render.** The films' far ridges are paler and bluer with distance and the horizon is soft; the
renders' are sharp to the edge. Only the game can say whether its fog gives the layers; ask Chris to look from the
Mountain Mile and Kate's on the drive. The far land's **height and extent** east of Kate's and the Creg can be checked now:
it is geometry, not light.

## 5. Performance and what to measure first

| Measure | 0.39.1 (driven) | 0.40.0 | 0.40.4 | Budget | SEEN in |
| --- | --- | --- | --- | --- | --- |
| Worst 180-degree view, Full | 1,010,862 tris, 715 obj | 1,033,079, 728 | **1,016,347, 726** (2,250 m) | 1.5 M, 1,200 | `build_compare` |
| Textures | 2,072.5 MB | 2,090.3 MB | 2,090.3 MB, 651 DDS | 3 GB | same |
| Leaf cover 2,000 / 2,250 / 13,500 / 13,850 / 59,700 | 9.37 / 11.02 / 14.44 / 13.59 / 17.04 | 10.25 / 9.96 / 14.46 / 12.97 / 17.37 | 10.25 / 9.95 / 14.50 / 12.97 / 17.52 | | `chk_alpha.log` |
| Leaf cover 2,100 / 2,400 / 34,750 / 35,750 | | | 8.59 / 7.81 / 7.40 / 4.57 | | my runs |
| Objects drawn / shadow casters (offline, game rules) | | | 2,250: 819 / 105; 2,630: 867 / 103; 59,610: 812 / 119; 13,720: 608 / 62; 33,300: 604 / 61 | | render logs |

- **All three budgets hold with room:** 68 % of triangles, 61 % of objects, 70 % of textures. 0.40.4 is 16,732 triangles
  lighter than 0.40.0 in the worst view.
- **2.0-2.5 km (99 fps 1 % low in 0.39.1 against 110).** Leaf cover there has not risen since 0.39.1 and is not the lap's
  highest; places with more leaf cover ran faster. ESTIMATED: the cost is the number of objects (Douglas's far buildings,
  the woods, walls) and the shadow pass (the most casters on the lap with the Nook). The T-092 shade-sheet shadows are
  part of both. Expect no change from 0.40.0-0.40.4 (within +-2 fps); on the rigs, 60 fps very likely holds (lap
  average 238 on the test PC); the rig is still unmeasured (T-026).
- **What I would measure first on the next drive, in this order:** (1) the full lap with fps capture, as always;
  (2) 2.0-2.5 km twice, Shadows at his setting and at Low: one run answers both the slats (T-092) and whether the shadow
  pass is the limit; (3) the same stretch with `TreesNear` at 200 m and `FarHedges` at 1,500 m (the 0.40.0 levers, still
  unmeasured); (4) if (2) shows shadows are not it, `FarBuildings` (Douglas) drawn to 2 km there. Write the bins into
  T-002 before anything else changes.

## 6. Reliability

- **Checks pass that hide things.** `chk_walls_on_pad` lists 107 objects and exits 1 every build; `build_compare.py` marks
  only the new ones, so a baseline of real faults is carried forever (finding 10). Ballacraine's and Sulby's buildings on
  junction tarmac up to 9-10 m high are the same class of fault Chris drove into at Braddan. `Buildings_001_bld_wall`
  reported over "0-60,789 R" shows the station mapping fails for objects near the start-finish line.
- **The pier at 19,995 L** is `Walls_079_bld_stone`, 36 triangles, 0.6 m from the edge, in the same object group as a
  bank, a verge, a 202 m stone wall and a wire fence (`objects.csv` l. 8,137-8,141): so it is drawn by the wall maker
  for that run (an end block or cap of `_wall`), not by a landmark. That narrows T-094's search to `pipeline/scenery.py`
  `_wall` and whatever emits `bld_stone` in a Walls group.
- **Film check height misses (14)** worth a look beyond the known ones: **3,860 R hedge built -0.01 m** (want 2.2 m, at
  the Cronk Genall mouth 3,866 R: no hedge at all, or one sunk), 18,390 R Handley's hedge 1.6 m against 3.0 m in the
  frame, 38,580 R May Hill wall 0.83 m against 1.8 m, 180-190 L the start's wall 0.3 m against 1.0 m.
- **Gate kinds.** 38,497 R is a "red arched park gate" in the 2023 row and is drawn as a grey five-bar field gate
  (`chk_lone_piers`): Mooragh Park's entrance in Ramsey, which regulars know (ESTIMATED).
- **Lessons the patches learned, which I endorse:** a section build is not proof for wall cells, pier totals or leaf
  cost (0.40.2, 0.40.3, 0.40.4 each found one); compare totals, not only counts of faults. The new `build_compare.py`
  is the right tool; it should also list the top-20 old edges-on-tarmac rows each build until they are triaged.
- **Tests.** 736 at the build's commit (CHANGES; not rerun by me). T-096 (overhang test, edges-on-tarmac as a build
  check) is merged, not yet checked in a build.

## 7. What would embarrass the track in front of someone who knows the island

1. The faceted gem shrub at Cronk-ny-Mona (58,335 L) and the boulder on Governor's island (59,840): both are primitives.
2. Sulby's church drawn as a plain stone block (30,935 R).
3. The sea across the horizon from Kate's where the hills should be (53,700-53,800), and a wide sea band from the Creg.
4. Grass where everyone has walked on the footway: Quarterbridge's right, the Braddan straight, Parliament Square's
   corner building (0.40.4's own note).
5. Glen Helen's left bank as a painted wall (15,300 L).
6. The Bungalow without its double white lines and crossing signals: the TT's most photographed junction on the Mountain.

## 8. What became of the 0.40.0 review

| 0.40.0 finding | Now (0.40.4) |
| --- | --- |
| 1 Hedges faceted, not round | **Open.** Shading fix in 0.40.5 (T-091 part 2); form unchanged (33,300, 18,500, 12,235, 58,870 R/L here) |
| 2 Hedge tops 0.16-0.27 m over the edge line | **Fixed** in 0.40.2 (`hedges_r4.edge_keep`; 0 objects over 0.10 m); Kerrowmoar's height explained (foot rule) |
| 3 Slats fewer, not gone | **Cause found** (shade-sheet shadows, T-092), not fixed; also at 18,500 L |
| 4 2.0-2.5 km about where it was | **Unchanged** (leaf 10.25 / 9.95; worst view -16.7k); see section 5 for a different cause |
| 5 Fixes part done, paperwork | **Fixed**: Braddan wall (0.40.2), lone pier (one left, 19,995 L), single signs (0.40.3), kerbs in 0.40.1's notes, register |

| 0.40.0 plan item | Now |
| --- | --- |
| Q1 filling station, Q2 red tree, Q3 switch comments, Q4 paperwork | **Done** in 0.40.1 |
| 1 Export and drive with fps | **Not done** (Chris away; no export today) |
| 2 Hedges round 4, bush shells | **Part**: shading merged for 0.40.5; shells not started |
| 3 Braddan wall and pier | **Done** 0.40.2-0.40.3 (`braddan_access_road_under`, railing) |
| 4 Hedge overhang, Kerrowmoar height | **Done** 0.40.2; the test is in T-096 (merged) |
| 5 Crowns at 2.0-2.5 km | **Blocked** on the Shadows Low test (T-092) |
| 6 Cronk-ny-Mona re-anchor and left side | **Open** (T-089); and finding 2 |
| 7 Village walls at the pavement | **Part**: 4 of 7 cells agree; 13,760 R, 17,750 L, 24,610 L still 6-7 m back (T-090) |
| 8 Gooseneck moor colour | **Done** 0.40.4 (`rough_grazing`); Chris to look |
| 9 Kate's cutting | **Done** 0.40.4; the outcrop reads as a red slab, the ridge wall too dark |
| 10 Buildings finish | **Done** 0.40.3 (school, Black Dub, Crosby, the Swan's roof) and St Ninian's in 0.40.4 (brick mauve) |
| 11 Speed-sign singles | **Done** 0.40.3 |
| 12 Edges on tarmac as a build check | **Part**: `build_compare` marks new rows; the baseline is untriaged (finding 10) |
| 13 Film check stale rows, the Nook | **Open** (T-069, T-072) |

## 9. The delta to the north star

The north star: the most realistic rFactor 2 model of the TT Mountain Course possible, at a steady 60 fps (120 the aim)
on the Sim Centre's RTX 3080 rigs at 5,760 x 1,080. Ranked by how far each holds the course back; Chris's order decides
ties (junctions, trackside foliage, distant Mountain views, then the rest) and the centre line outwards within each.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Nothing since 0.39.1 seen in the game** | Five builds of answers, the hedge and tree changes and every colour judgement are offline only; fps unmeasured since 0.39.1 | 1, 5 |
| 2 | **Ring 2, the ground at the edge** (pavements, verge strip, bank faces) | Footways drawn as grass; a flat lawn verge and a hard line at nearly every foot; banks as textured planes | Findings 1, 5; section 3 |
| 3 | **Junctions that show themselves from the approach** | Cronk-ny-Mona's paint, the Bungalow's lines and signals, Sulby's church, corner planting as primitives, race barriers at mouths the open-road film leaves open | Section 2 |
| 4 | **Hedge form close up** | Faceted clipped masses on the narrow roads, wrong heights at Ballacraine and Signpost | Finding 4 |
| 5 | **Frame rate at 2.0-2.5 km** | 99 against 110 on the test PC; the cause is likely objects and shadows, not leaves; rig unmeasured | Section 5 |
| 6 | **Tree crowns and woods at eye level** | Slats (2,250, 18,500); trunks with fields seen through the woods | Finding 6; section 3 |
| 7 | **Far land and sea from the Mountain** | Sea where the land should be east of Kate's and at the Creg; no haze offline; moor one colour | Finding 7; section 4 |
| 8 | **Checks** | 107 old edges-on-tarmac rows untriaged; buildings on junction tarmac; a lap-spanning object | Finding 10; section 6 |
| 9 | **Landmarks and details** | Mooragh Park gate, Creg stand as a block, Kate's ridge wall colour, St Ninian's brick, the 19,995 L pier | Sections 2, 4, 6 |

### Plan

Size S is under half a day; M one to two days. Each item is one task (new where no task is named).

| # | Lane | Place or scope | What to do | Evidence it must produce | Size | Task | Needs Chris |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | platform | Export 0.40.5 (not 0.40.4) and drive with fps | On his word: export, install; full lap with capture; 2.0-2.5 km at his Shadows and at Low; then `TreesNear` 200 m and `FarHedges` 1,500 m; ask him to look at the Mountain's haze and the hedges' new face | fps by 500 m; the shadow and near-tree costs; his verdict on slats, hedges, the 21 "to check" items | S | T-002, T-092 | **Chris** |
| 2 | edge | Pavements from the films, lap-wide, Quarterbridge and the Braddan straight first | As T-011: footway where the film shows one (1,880-1,990 R, 2,000-2,500 R, Parliament Square's corner), at the film's width | Renders 1,930, 2,250, 38,200 beside 2023 54.2, 66.7, 778.6 s; leaf cost at 2,000/2,250 unchanged | M | T-011 | no |
| 3 | road | Cronk-ny-Mona's paint on the lap | Plot `Markings_234` and the arrows in plan against the 2022 frames at 3,148.7-3,164.0 s; if the paint is 30-40 m late against the 2022 alignment, move the rows; if not drawn, find why; then the left side (lawn, gem shrub, lay-by, wall and hedge) | A plan of the lap's paint at 58,250-58,500; renders 58,280 and 58,330 beside 2022 3,150.4 and 3,153.2 s showing the arrow and lane line | S | T-081 / T-089 | no |
| 4 | edge | The verge strip that hides every foot, rural lap | Long grass, fern and umbellifer cards in a continuous 0.5-1.5 m strip at hedge, bank and wall feet; fern cover on the bank faces at Glen Helen, the Nook lane, Laurel Bank; two-level LOD within 160 m | Renders 15,300, 59,610, 33,300, 18,500 beside the 2023 frames; `alpha_cost.py` at the five places, rise stated and within the drive's measured headroom | M | T-012 | after 1 for the cost |
| 5 | objects | Corner planting primitives | Find the objects that draw the gem shrub (58,335 L) and Governor's island mass (59,840); replace with the films' planting (pink-flowered shrubs and the lit keep-left bollard at Governor's; lawn and hedge at Cronk-ny-Mona); audit the lap for the same primitive | Renders 58,330 and 59,825 beside 2022 3,153.2 s and 2023 1,238.8 s; a count of that primitive lap-wide before and after | S | new (with T-071) | no |
| 6 | objects | Sulby crossroads | St Stephen's church on its map outline with its spire and pointed windows; the pink-awning shop at the near right corner; the two lone rubble piers checked against the film | Render 30,915 beside 2022 1,769.2 s | S | T-016 | no |
| 7 | far | Far land east and south of Kate's and the Creg | Check the far terrain and coast heights in the view from 53,700, 54,900, 55,390 against the 2023 frames; raise or extend the far land so the hills, not the sea, fill the horizon where the film shows them; narrow the sea band | Renders 53,780, 54,900, 55,390 beside 2023 1,108.4, 1,133.4, 1,143.4 s; Chris's point 30 in the game | M | T-064 / T-078 | Chris to look |
| 8 | road | The Bungalow's paint and crossing | Double white centre lines and edge lines on the approach from the 2022 and 2023 films (reason written in `windows-findings.md`); check the level-crossing signals are drawn and seen; the blue bales at 49,640-49,670 R against the film check | Render 49,650 beside 2022 2,743.5 s and 2023 1,029.5 s; paint plan | S | new | no |
| 9 | platform | Triage the 107 edges-on-tarmac rows | Mark each row real or accepted in a committed list; fix Ballacraine's and Sulby's buildings on tarmac and Ballaugh's railing over the Glen Road mouth; fix the lap-spanning station of `Buildings_001`; make `build_compare` fail on any untriaged row | The list; `walls_on_pad` real rows 0 at 12,275, 30,890, 27,510 | S | T-096 | no |
| 10 | edge | Hedge shells on the narrow roads | After Chris has seen 0.40.5's face: rounded bush shells or leaf clusters on a hidden core at 1 m on the road face; a stone face on Kerrowmoar's bank where the 2023 film shows one; Ballacraine's 12,235 R and Signpost's 58,870 L heights against the 2022 frames | Sheets at 9,590, 12,235, 18,500, 33,300, 58,870; hedge triangles in the worst view +7 % at most | M | T-091 | after 1 |
| 11 | edge | Woods at eye level, 2.0-2.5 km and Handley's | Only if item 1 shows headroom: an understorey band on the woods' road face so trunks and fields do not show through; Handley's left crown and level-topped grass cards | Render 2,250 and 18,500 beside 2023 66.7 and 388.0 s; leaf cost at 2,000/2,250 | M | T-092 / T-015 | after 1 |
| 12 | far | Mountain detail | Gorse clumps back below the moor line (the Gooseneck, the Creg approach) as cheap far-LOD shapes; Kate's ridge wall pale grey; the outcrop's colour; marker-post spacing at 45,000 R against the 2022 film | Renders 41,000, 45,000, 53,780 beside the frames | S | T-064, T-084 | no |
| 13 | platform | Film check, small faults | 3,860 R hedge built at 0 m; 18,390 R and 38,580 R heights; the 19,995 L block in `_wall`; 38,497 R Mooragh Park's gate | `height_misses` 14 -> 10; `chk_lone_piers` 0 alone | S | T-069, T-094 | no |
| 14 | edge | Race furniture at open-road mouths | One card: keep T-056's yellow crowd barriers and bales at Ballacraine, Ballaugh, Sulby and the Bungalow (race-day look) or draw the open-road mouths (race-day life is off) | Chris's answer in `decisions.md` | S | T-056 | **Chris** (card) |

**Order.** Item 1 decides the cost questions (4, 10, 11) and must be on 0.40.5. Items 2, 3, 5, 6 and 8 are junction and
near-ring work that costs no leaves and can run now in separate lanes (edge, road, objects, road): together they answer
most of what would embarrass the track. 7 and 9 next; 12-14 as room allows.
