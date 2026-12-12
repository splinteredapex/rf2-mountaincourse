# Review of full-lap v16r (12 Dec 2026)

Written 12 Dec 2026 by a review session (Fable 5.2; read-only, this file is its only output). Nothing was built,
exported, rendered, run in the game, committed or pushed. Follows `review-v16q.md` and `run-v16q-captures.md`.

v16r = v16q + four overnight streams: A road and edges, B race furniture and crowd, C look, D iconic places.
**v16r is installed in ModDev and has not been driven.** Every statement about how it looks in the game is an
estimate until Chris drives it.

Read: `CLAUDE.md`, `build/lap/CHANGES.md`, `git log 18311ae..c8afc22`, `docs/windows-findings.md` ("v16q full lap"),
`run-v16q-captures.md`, `review-v16q.md`, `docs/performance.md`, `docs/pbr-materials.md`, `docs/handoff.md`,
`docs/reviews/accuracy-s1.md`, `out/logs/v16r_data.log`, `v16r_export.log`, `v16r_install.log`, `build/lap`
(OBJ meshes, CSVs, textures), `config/materials.yaml`, `config/landmarks.yaml`, `data/roadside_survey.csv`,
`data/road_paint_survey.csv`, `tools/render_offline_blender.py`, the ten `out/renders/demo/*_compare.jpg`, four
`out/renders/landmark_*_film_vs_render.jpg`, and 2023 film frames f_0307 to f_0310.

Words: **seen** = read in a file, a log, a mesh, a texture or a film frame; **computed** = worked out here from the
build's files with throw-away scripts (kept outside the repo, not committed); **estimate** = my judgement.
Stations are metres along the lap.

How the meshes were checked (computed): all 10.4 M vertices of `scenery_s01..13.obj` were placed by station,
distance from the real road edge (taken from the `RaceSurface` mesh, not from `centreline.csv`) and height above
the road. Texture brightness is the mean of each DDS, v16q (`out/backup/build_lap_v16q`) against v16r.

Sources credited: 2023 onboard lap and the Harrison 2025 onboard (frames in `work/`, never committed); map data
OpenStreetMap (ODbL) and Overture Maps; photo textures Poly Haven and ambientCG (CC0).

Limits: offline Blender renders have their own sun and sky, and a colour fault of their own (section 2). No frame
rate, load time, bump or pop-in can be judged here. Ramsey to the finish has still never been captured in the game.

## 1. Summary, most important first

1. **The offline renderer now shows every wall, bank and house about half as bright as the build's own textures
   say** (seen in code, computed). It was written for v16q's detail maps (mean 192). v16r's are mean 127. The
   renderer decodes the detail map as a colour image, so 127 becomes 0.21, times 2 = 0.42, not 1.0. A white
   house (texture 201, 198, 193) renders at about 137. "Ballacraine came out grey stone" and much of "Glen Helen
   banks are dark" come from this, not from the data. The four sector agents score from these renders. Section 2.
2. **Whether the game agrees with the textures or with the renderer is not known** (estimate). v16r divides a
   times-two out of every two-stage surface on the evidence of v16q's captures (lime banks). If the game
   multiplies after decoding, as Blender does, the whole lap is as dark as the demo renders. One look at
   Ballacraine in the game settles it. This is the first thing to check on the drive. Section 2.
3. **Glen Helen's banks are a real shape fault as well** (computed). At 14,700 m both sides are a prism 1.6 m
   thick and 1.75 to 2.0 m high whose face starts 0.2 m from the road edge and leans back only 0.6 m: a wall at 73
   degrees. Left, the film shows a steep vegetated bank at the white line (right class, wrong texture and face).
   Right, the film shows a blue barrier on a wide verge and then a low wall: the build has the bank at the edge
   and no barrier. Lap-wide, bank is drawn on 58 km of side at a median 1.6 m thick. Section 3.1.
4. **The start and finish straight has no hoardings** (seen, computed). The survey holds five high or medium rows of
   boards on both sides from 60,554 m to 70 m. The build draws none of them: one yellow barrier at 219 m is the only
   race barrier between 60,500 m and 300 m. Section 3.2.
5. **Race barriers are the worst-matched edge class: 48 % agree** over 5.65 km of side (computed, checker as
   committed, which under-scores). Hedges 90.5 %, banks 85.5 %, walls 79.3 %. Section 4.
6. **Landmarks gained shape but three read as blank blocks** (seen in renders and config): the Old Courthouse at
   Kirk Michael (8 m plain stone box; film: battlements and three pointed windows), the stone wing at Ginger Hall
   with the white hotel still not reading, and a 60 m tan building at Quarterbridge. Section 3.3.
7. **Budgets inside, by the same narrow margin** (seen): 1,214,112 triangles and 1,154 objects at 2.0 km (budget
   1.5 M and 1,200). Textures 275.8 MB. Export clean. **No warm load time and no frame rate exist for any build
   since v12.** The leaf-scan foliage is new and unmeasured. Section 5.
8. **Reliability: three of last review's faults are closed** (seen): the flag frames are written by the export,
   the install starts from an emptied folder, the paint survey is no longer restationed. New (computed): 7 road
   signs and one beacon stand inside the carriageway (drawn, not solid). Section 6.

Improved and confirmed from the meshes and renders: crowd behind edges (4 of 32,018 in front), Quarterbridge and
Braddan road width and lanes, Kirk Braddan church, the Grandstand and tower, lamp heads, stone as coursed stone,
hedges lower with ragged tops, leaf-scan crowns, no wall, hedge or barrier on the road anywhere.

## 2. Colour: the renders, the textures and the game

### 2.1 What changed in the textures (computed)

| Texture | v16q mean | v16r mean | Shown colour = base x detail x 2 (v16r) |
| --- | --- | --- | --- |
| `d_render`, `d_stone`, `d_sod`, `d_brick`, `d_tarmac` (detail) | 184 to 192 | 127 | |
| `b_bld_render` (rendered houses) | 255, 255, 255 | 201, 198, 193 | about 200 (v16q: clipped white) |
| `b_wall_house` | 239, 232, 220 | 179, 174, 165 | about 178 |
| `b_bld_stone` | 212, 204, 198 | 158, 153, 148 | about 157 |
| `b_stone_wall` | 134, 125, 113 | 114, 107, 97 | about 113 (v16q showed about 198) |
| `b_bank` | 98, 114, 68 | 83, 96, 56 | about 83, 96, 56 (v16q showed about 145, 169, 100: lime) |
| `b_bld_brick` | 199, 109, 87 | 137, 90, 75 | about 136 |
| `b_road_asphalt` x `d_tarmac` | 121 x 187 | 183 x 127 | unchanged product (kept, as the rule on the road asks) |

So the data is as CHANGES says: every two-stage surface now aims at its own colour, not one and a half times it.
On top of that, vertex colour tints down: banks mean 0.88 (lowest 0.58; 0.76 at Glen Helen), stone walls 0.89.
A Glen Helen bank aims at about (63, 73, 43): dark olive (computed; estimate that the game shows it so).

### 2.2 The offline renderer (seen in `tools/render_offline_blender.py`, lines 73 to 87)

The renderer multiplies base, detail and 2, with both images loaded as colour (sRGB decoded). With a detail of 192
that gives 0.53 x 2 = 1.05: neutral, so v16q renders were right by accident of the old convention. With 127 it gives
0.21 x 2 = 0.42. Every v16r two-stage surface therefore renders at 42 % of its linear value (white 200 shows as
about 137; the bank shows near black). The road is unaffected in proportion only because its base was raised.

- The stream D render of Ballacraine made before the stream C merge shows it white
  (`out/renders/landmark_ballacraine_film_vs_render.jpg`). The landmark's data is white render
  (`config/landmarks.yaml`, `wall: render_white`; seen). The grey in `05_ballacraine_compare.jpg` is the renderer.
- `accuracy-s1.md` already notes "the offline renderer shades white render grey" and scores colour from the data.

Fix (one line, estimate): load `sBase1` as non-colour data (or divide by its own linear mean), so mid-grey is
neutral. Then re-render the ten demo places before anyone judges the look pass from them.

### 2.3 What the game will do (estimate)

`docs/pbr-materials.md` marks the doubling "estimated, strong". The evidence for it: v16q banks (base 98, 114, 68)
looked lime in Chris's captures, which fits base x 0.75 x 2 without decoding. I agree it is the likelier reading.
It is not proven. Two outcomes on the drive:

- Ballacraine and the Bray Hill houses near white, banks dark olive: the textures are right, the renderer is wrong.
- Houses mid-grey and banks near black, as the demo renders: the game decodes first. Then set `detail_mean` to
  about 0.73 (sRGB 187) and rebuild textures only. No mesh changes.

`bld_render` is also the one IBL test material (vertex colour). CHANGES check 1 covers it. It shares its albedo
level (201), so the same look answers both questions.

## 3. Regressions and what else changed for the worse

### 3.1 Glen Helen and the banks (seen in the film, computed from the meshes)

Film (2023, f_0307 to f_0310; survey rows 14,639 to 14,879):

| Side | Film | Build at 14,660 to 14,740 |
| --- | --- | --- |
| Left | No survey row before 14,759. Frames: steep bank at the white line, 2.5 to 3 m, covered in grass, fern and ivy, trees above (seen) | `Walls_059_bank`: face from 0.2 m outside the edge, top 1.75 to 2.0 m at 0.8 to 1.2 m, back foot at 1.8 m. Class right, face too sheer and too regular |
| Right, 14,662 to 14,725 | Blue race barrier along a hedge bank, set back 3 to 5 m, verge in front (high) | Bank 1.6 m high from the edge; **no barrier object on the right at all** |
| Right, 14,725 to 14,745 | Dry stone wall with sod top, low, 1 m back (high) | Stone wall 0.9 m: agrees |

v16q had a low stone-patterned wall here, which was wrong in class but did not block the view. v16r is closer to
the survey on the left and reads worse because of the shape and the colour. The verge fix (2 m level shoulder) put
the ground right; the bank is then built on top of it as a thin slab.

Lap-wide (computed, every 10 m station and side with the material within 6 m of the edge):

| Edge | Length of side | Foot from the road edge, median | Under 0.3 m | Top, median | Over 1.5 m | Thickness, median |
| --- | --- | --- | --- | --- | --- | --- |
| Bank (also under hedges) | 58.2 km | 1.00 m | 21 % | 1.07 m | 12 % | 1.60 m |
| Stone wall | 18.4 km | 1.09 m | 10 % | 1.32 m | 18 % | 0.50 m |
| Hedge | 47.8 km | 1.26 m | 1 % | 2.32 m | 86 % | 1.59 m |

A sod bank 1.6 m thick is a hedge-shaped box with turf on it. About 7 km of side has one over 1.5 m high, where it
reads as a wall. A real Manx sod hedge of that height is 2 to 3 m wide at the foot with a battered, uneven face
(estimate; the film frames above show it).

### 3.2 Start and finish straight (seen in the survey, computed from the meshes)

| Survey row | Side | Film | Confidence | Built |
| --- | --- | --- | --- | --- |
| 60,554 to 60,798 | L | Hoardings along the grandstand frontage | high (2023) | None. The white band on the grandstand's own base is the only board |
| 60,639 to 60,798 | R | Hoardings along the dark stone wall; screen behind at 60,790 | high (2023) | None. Stone wall and hedge only; one screen object at 60,706 to 60,714 |
| -59 to 36 | L | Pit wall and advert boards | med (Harrison) | None |
| 5 to 52 | R | Advert boards along the kerb | med (Harrison) | None |
| 36 to 70 | L | Advert boards | med (Harrison) | None |

Cause (estimate): the pit strip blocks survey edges (`survey_blocked_km`, `pit` 0.1 km left and 0.3 km right in the
build log), and the old log's race rows that drew v16q's boards are no longer used. The sector 1 branch already has
"far side of the pit strip gets its edge and boards" (commit `a9548e3`); check it covers both sides and the first
70 m. This is where every session starts and ends.

At Bray Hill (420 m) the boards also went. That one is right: the survey shows yellow crowd barriers there (376 to
444 m, both sides), and the build draws the left one (389 to 424 m).

### 3.3 Landmarks against the film

| Place | Film (seen) | v16r (seen in render and config) | Verdict |
| --- | --- | --- | --- |
| Grandstand, 60,696 | Brick tower with three glazed floors and a mast, open terraces, boards along the pit wall | Tower, terraces, flags as the film; pit-side boards missing (3.2); a dark stone wall 1.2 m high runs along the left from 60,522 to 60,789 | Much better; boards missing |
| Ballacraine Hotel, 12,281 | White, two tall storeys, cornice, three bays; boards and blue sheeting round its foot | Form right (two storeys, cornice, bays). Colour white in the data, grey in the render (section 2). Red-and-white blocks on the inside (12,262 to 12,268 R), yellow barriers in front (12,250 to 12,292 L), boards on 21 m of the film's 52 m (12,288 to 12,309 L; survey 12,279 to 12,331, high) | Form good; colour to be seen in the game; boards short |
| Old Courthouse, Kirk Michael, 22,985 | Grey rubble stone, battlements, three tall pointed blind windows on the road wall | A plain stone box 23 m by 8 m high, no opening on any face (config: "battlements and pointed windows are not modelled") | Reads as a placeholder at the kerb. Worse than v16q's white house to the eye, nearer in fact |
| The Mitre, 23,015 | Long white two-storey pub behind a tarmac forecourt | Placed 27.5 m back with forecourt and post sign (seen in config). Hidden behind the Courthouse in the demo view | Not judged |
| Ginger Hall, 32,505 | Tall white hotel on the outside, blue boards, yellow barriers, marquee | A dark stone wing with no windows fills the view; the white hotel does not read in the render; yellow barriers and crowd right | Still not Ginger Hall. `accuracy` agents report the survey is 45 to 85 m off here |
| Quarterbridge, 1,899 to 1,960 L | Pub on the outside with red boards in front | `Buildings_007`: one building 60 m long, 9.5 m high, vertex colour tan (0.86, 0.81, 0.70), few windows on the road face | The "blank tan block" |
| Kirk Braddan, 2,794 | Square stone tower, steep roof, lancets | Present and recognisable | Good |
| Parliament Square, 38,150 | Open tarmac, petrol canopy, hall, shopfronts | Lawn gone, canopy present, crowd behind barriers. A blank black square board still stands on the right (capture review item 14) | Better |
| Bray Hill, 379 to 421 L | Not checked against a frame here | A concrete and cladding block 40 m long with no windows on the road face, as in v16q | Open (estimate: immersion fault on the first corner of the lap) |

### 3.4 Other things seen in the demo renders (estimate unless marked)

- **Tree trunks orange and pink** at Glen Helen (both builds). The darker foliage makes them stand out more.
- **Rule road patches** (for example 22,961 m, basis "rule" in `road_age_items.csv`, seen): a dark rectangle half a
  lane wide with a black sealed border. Materials unchanged from v16q. With 258 of them placed by rule, check on
  the drive that they do not read as painted boxes.
- **Hedge at Ginger Hall left** renders as a low flat mat of leaves. Hedge faces carry no vertex-colour variation
  at all (1.00 on all 47.8 km, computed), where banks and walls do.
- Still open from the capture review and not touched by v16r: no shadows from walls, hedges, crowd or buildings;
  hills one flat colour; blank black boards; pale cubes on the pavement.

## 4. Accuracy against the film survey

`python tools/accuracy_check.py build/lap` as committed at `c8afc22` (computed here, output kept outside the repo).
This copy takes the last survey row for each cell and under-scores. The corrected checker in the sector 1 branch
gives 91.5 % for sector 1 where this one gives 77.2 %, and the agents report about 93 % for the lap. Use the table
for where the faults are, not for the headline.

| Sector | Station-sides | Agree | Wrong | Missing | Far | Extra | Film buildings present |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Grandstand to Ballacraine | 2,457 | 77.2 % | 425 | 54 | 19 | 61 | 78.9 % of 242 |
| Ballacraine to Ballaugh | 3,037 | 86.3 % | 284 | 40 | 32 | 59 | **63.8 % of 232** |
| Ballaugh to Ramsey | 2,199 | 84.4 % | 249 | 42 | 5 | 46 | 83.6 % of 189 |
| The Mountain | 4,454 | 83.2 % | 359 | 146 | 30 | 215 | 78.4 % of 97 |
| Lap, v16r | 12,147 | **83.0 %** | 1,317 | 282 | 86 | 381 | **75.4 %** of 760 |
| Lap, v16q (same checker) | 12,147 | 81.1 % | | | | | 75.1 % |

Runs of 30 m or more not agreeing: 201 (v16q: 229).

By what the film saw (computed):

| Film class | Length of side | Agree |
| --- | --- | --- |
| Hedge | 47.3 km | 90.5 % |
| Rock cutting | 0.8 km | 93.7 % |
| Bank | 18.9 km | 85.5 % |
| Open | 19.5 km | 80.5 % |
| Wall | 20.3 km | 79.3 % |
| Fence | 6.7 km | 75.4 % |
| Building front | 2.3 km | 64.6 % |
| **Race barrier** | 5.65 km | **48.1 %** |

By survey confidence: high 89.1 %, medium 83.8 %, low 65.9 % (1,988 station-sides). Part of the low score is the
survey being unsure, not the build being wrong.

Longest disagreeing runs: seven of the twelve longest are on the Mountain (47,430 to 47,760 L bank drawn as fence,
330 m; 45,210 to 45,450 L and 43,430 to 43,650 R edge drawn on open moor; 49,010 to 49,390 R bank missing;
42,480 to 42,690 L). Then the grandstand hoardings (3.2) and 5,900 to 6,060 L (red-and-white blocks and blue
boards at Ballagarey drawn as bank and hedge). The commonest faults by length: a fence or wall where the film shows
open ground (2.2 km), a wall where the film shows hedge (1.4 km), hedge missing (0.7 km).

**Film coverage** (seen, build log): left film 83.1 %, film-open 8.3 %, map 3.3 %, old log 0.3 %; right film 83.4 %,
film-open 8.6 %, map 2.9 %, old log 0.1 %. No bare run over 100 m on either side (v16q: one, 133 m at 43.2 km).
"Film" still counts low-confidence and note-derived rows as seen (review-v16p item 4, open).

## 5. Performance and export

| | v16q | v16r | Budget |
| --- | --- | --- | --- |
| Worst 180-degree view at Full, triangles | 1,205,801 | 1,214,112 at 2.0 km | 1.5 M |
| Worst view, objects | 1,155 | 1,154 at 2.0 km | 1,200 |
| Same, `tools/view_budget.py` (counts by object centre; lower by design) | | 951,102 and 922 at 2.0 km; medians 428,312 and 439 | |
| Next worst 5 km blocks | | 989,405 and 895 (38.75 km, Ramsey); 987,144 and 914 (41.0 km) | |
| Lap triangles | 10,705,064 | 10,862,473 | |
| Meshes | 13,022 | 12,947 | |
| Textures | 274.8 MB, 297 DDS | 275.8 MB, 300 DDS | 1 GB |
| Collision | 1,287,682 triangles, `.cbash` 74.5 MB measured | 1,323,121 triangles, about 80 MB expected | |

- Export (seen): "GMT done: 12947 meshes, 111 materials"; no line with error, traceback or "NOT SET". The install
  log's "kept 7 material file(s) edited in ModDev" is a backup of the old road files, which differ only because the
  generator changed; the installed `road_asphalt.json` and `bld_render.json` equal the build's (computed).
- Object headroom at 2.0 km is 46. Terrain is 300,681 of the 1.21 M triangles there, the largest single kind.
- **Not measured, and now the largest unknown:** the leaf-scan foliage keeps the card count (crowns 1.73 M, near
  clusters 1.08 M, shrubs 0.77 M triangles lap-wide) but changes what is drawn on each card. Cut-out leaves with
  more open texels cost fill on three screens at Glen Helen and Lezayre (estimate). CHANGES check 7 asks for it.
- **No warm load and no frame rate figure since v12.** The only load figure is v16q's cold one: 96 s to 100 %,
  131 s to the track. Pass marks: warm scene load under 20 s, about 160 fps on the test PC.

## 6. Reliability

| Item | State in v16r | Evidence |
| --- | --- | --- |
| Flag frames needed 48 hand-made files (review-v16q rank 2) | **Closed** | Export log: "frames also as flag_anim0000..11 (the game's naming)"; the files are in the installed `MAPs`; the install removes the old folder first (`windows/build_mod.py`) |
| Paint survey restationed, finish 40 m late (review-v16q 3.1) | **Closed** | `markings.py` skips `to_new` for survey rows; zig-zag built at 60,479, stop line 60,488, SLOW at 60,196, STOP at 38,208, discs at 1,947, 1,993, 2,813 and 58,905 (`road_paint_items.csv`) |
| Give-ways on the course | **Closed** | 121 drawn, 0 on the carriageway; 13 seen with no mouth built are logged, not painted (build log) |
| Painted kerb cut by the mouth mask (review-v16q 3.2) | **Not re-measured** | The log still prints `kerb_paint_m: 12399`, the figure taken before the mask. Drawn metres are still not reported |
| Invisible wall at Ramsey | **Closed in the meshes** | Collision solids have the carriageway cut out; no wall, hedge, bank, barrier, building, pole, crowd or parked object has a vertex more than 0.3 m inside the road edge below 4.5 m (computed, hairpin and dip excluded where the nearest-point test is unsound) |
| Signs in the road (new finding) | **Open** | Drawn inside the carriageway at car height: a beacon or give-way post 1.0 m left of the centre at 23,552 m (Kirk Michael zebra); direction and stop signs at 20,314 to 20,345 m (Barregarrow crossroads) up to 3 m inside; single signs at 2,616, 38,301, 42,394 and 49,685 m, 0.3 to 0.6 m inside. `Signs_*` are `CollTarget=False`, so they are driven through, but they stand in the lane. Not compared with v16q |
| Finish gantry | Minor | `Furniture_243` at 60,544 m: legs 0.2 m inside the road edge both sides |
| Low foliage over the road | Minor | Tree and leaf-cluster vertices under 2.2 m more than 0.5 m inside the edge at 149 stations (not solid; reads as branches through the screen) |
| "A bend is tighter than the corridor width; the verge mesh overlaps itself" | Open, unchanged | Build log warning; 2,277 m of corridor squeezed |
| Crowd | Better | 32,018 people, 4 in front of the edge, 2 unprotected within 4 m (build log) |
| Vertical g | Unchanged | Worst after the limit: -1.48 g at 27,498 m (Ballaugh Bridge), as designed |
| "No pit box waypoints", `STARTGLOW` | Not checked | No new trace: the build has not been run |

## 7. Still open from earlier reviews

| Item | State |
| --- | --- |
| Not driven: warm load, frame rate, the check list (review-v16q rank 1) | Open, and now two builds of unseen change on top |
| Ramsey to the finish never captured in the game | Open; the wall that stopped the lap is fixed in the meshes |
| Estimated cells counted inside "film 83 %" (review-v16p 4) | Open |
| Frame check sheet in every build (review-v16p 5) | Being done by hand by the four sector agents; not yet part of the build |
| Survey buildings, signs, lamps, poles (review-v16p 7) | Part: film buildings restyle mapped ones in the sector branches; furniture from the survey is 22 items |
| Rim gaps, trunks at the road edge, water as gravel (review-v16p 9) | Open |
| Zig-zags on the centre, yellow boxes, side hatching, arrows (review-v16q 3.3) | Part: discs, STOP and SLOW drawn; the rest not re-checked |
| Paint layers in one plane (review-v16q plan 7) | Open |

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the course possible, at
pass/fail frame rate and load time.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | No warm load, no fps since v12; new foliage unmeasured; 46 objects of headroom at 2 km | 5 |
| 2 | **The look is being judged blind** | Colour convention unproven in the game; the only pictures of v16r come from a renderer that shows it at 42 % brightness; four agents score from it | 2 |
| 3 | **Race furniture does not match the films** | Barriers 48 % agree; none on the start straight, none at Glen Helen right, short at Ballacraine | 3.1, 3.2, 3.3, 4 |
| 4 | **Banks are boxes** | 58 km of bank drawn 1.6 m thick; 7 km over 1.5 m reads as a dark wall; face sheer and even; no growth on it | 3.1 |
| 5 | **Edges and buildings off the film** | 1,317 station-sides wrong, 381 extra (mostly fences and walls on open moor), 282 missing; a quarter of film buildings absent, worst Ballacraine to Ballaugh (64 %) | 4 |
| 6 | **Landmarks are shapes, not places** | Courthouse, Ginger Hall, Quarterbridge pub, Bray Hill block: blank faces; no lettering judged; Ballaugh Bridge and pub, the Hairpin, Creg-ny-Baa, Signpost, Governor's not yet done from the film | 3.3 |
| 7 | **The Mountain** | Longest wrong runs; never seen in the game; open moor fenced where the film shows none | 4 |
| 8 | **Light and depth** | No shadows from walls, hedges, buildings, crowd; hills one colour; no haze; trunks orange | 3.4 |
| 9 | **Signs and street furniture** | 8 signs in the road; signs mostly by rule (estimated); blank boards; survey furniture hardly used | 6, 7 |
| 10 | **Paint and surface remnants** | Kerb drawn length unknown; centre zig-zags, boxes; rule patches; bump change unfelt | 6, 7 |
| 11 | **Pits, AI, package** | Pit waypoints, AI pace 10 % off, `.rfcmp` not made | review-v16q |

### Plan

Shaped round the four sector agents now working on v16s (Grandstand to Ballacraine, Ballacraine to Ballaugh,
Ballaugh to Ramsey, the Mountain). Effort: S under half a day, M one to two days. Risk = to frame rate or load.

| # | Who | Item | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris | Drive v16r before v16s is built | Ballacraine white or grey; banks at Glen Helen; fps at 2 km, Glen Helen, Lezayre, Ramsey; warm load; then on to the finish with captures | A "Run" section with the colour answer and the figures | S | none |
| 2 | Main session, now | Fix the offline renderer's detail decode | `tools/render_offline_blender.py`: `sBase1` as non-colour (mid-grey neutral). Re-render the ten demo places. Tell the four agents | A white house renders near 200; banks olive, not black | S | none |
| 3 | Main session, after 1 | Colour, only if the game shows grey | `settings.detail_mean` about 0.73, textures only | Ballacraine white in the game | S | none |
| 4 | One owner, not the sector agents | Bank form (generator) | `pipeline/scenery.py` `_wall`: banks over 1.2 m get a foot 2 to 3 m wide, a face at 50 to 60 degrees with an uneven line, a rounded turf top, scattered growth (fern, bramble cards) and vertex-colour variation; never nearer than the shoulder unless the survey setback is 0 | Glen Helen 14,700 beside f_0307; lap table in 3.1: thickness median over 2.5 m for banks over 1.2 m | M | about +100,000 triangles lap-wide (estimate); check 2 km |
| 5 | One owner | Race barriers reach the build | Why film barrier rows are not drawn: pit strip block, "behind the edge" rule, row overlap. Print barrier metres wanted and drawn per sector in the build log | Barrier class over 80 % in the checker; boards both sides 60,554 to 70 m; blue barrier 14,662 to 14,725 R; boards the full 12,279 to 12,331 L at Ballacraine | M | small |
| 6 | Sector 1 agent | Start straight, Quarterbridge, Bray Hill | Boards (with 5); the pub at Quarterbridge as the film (f_0057, f_0058) with its boards; the 40 m block at 379 to 421 L against the film; Ballagarey 5,900 to 6,060 L | Sheets at 60,600, 30, 420, 1,900, 5,950 | M | none |
| 7 | Sector 2 agent | Glen Helen, Kirk Michael, buildings | Glen Helen survey gap on the left before 14,759 (add the row: seen in f_0307); Courthouse battlements and three pointed blind windows; Kirk Michael terrace; the 36 % of film buildings missing from Ballacraine to Ballaugh | Buildings present over 80 %; sheets at 14,700, 22,985, 23,290 | M | small |
| 8 | Sector 3 agent | Ginger Hall, station fixes | With the survey re-registered (45 to 85 m off), the white hotel must be what the rider sees on the outside; windows on the stone wing or lower it; Ballaugh Bridge and pub | Sheet at 32,450 beside f_0655 to f_0657 | M | none |
| 9 | Mountain agent | Fences and banks on the moor | The seven long runs in section 4: remove fences and walls where the film shows open moor (check against a second film: half those rows are "hidden" in the notes), bank for fence at 47,430 to 47,760 L and 49,010 to 49,390 R | Mountain agree over 90 % on the corrected checker; no new run over 100 m | M | lowers |
| 10 | Main session, at the merge | One integrator for shared files | The four branches all touch `data/roadside_survey.csv` and `pipeline/scenery.py`. Merge data by station range; take generator changes one at a time with the checker run after each | Checker not lower in any sector after each merge | S | none |
| 11 | Main session | Accuracy and budget in every build | The corrected checker's table by sector and by class, plus barrier and kerb metres drawn, in the build log and CHANGES; fail the build on a sign or furniture vertex inside the carriageway under 2.2 m | v16s log shows them; the 8 signs gone | S | none |
| 12 | Later | Light and depth | Shadow casters for walls, hedges and buildings near the road at Medium shadows; moor colour and field pattern on the hills; trunk colours | Captures at Glen Helen and the Mountain | M | shadows cost objects: measure at 2 km first |

**Order.** 1 and 2 at once: they are independent, and until both are done nobody can tell whether the look pass
worked. 4 and 5 are generator work that every sector depends on, so one owner does them while the sector agents
stay on data and landmarks (6 to 9). 10 and 11 at the merge. Build v16s, review, drive.

**Not next:** more landmark detail or lettering before the colour question (1 to 3) is answered; more foliage
detail before a frame rate exists for Glen Helen and Lezayre.
