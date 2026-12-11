# Independent review of build v16o

Written 11 Dec 2026, about 18:30, by a review session (Fable 5.2; read-only, this file is its only output).
Nothing was built, run in the game or in Blender, committed or pushed. Follows `review-v16m.md`.

**v16o is installed in ModDev and has not been seen in the game.** The newest trace in
`ModDev/UserData/Log` is dated 10 Dec 21:41 (seen). Chris drives v16o tonight. Every in-game claim below is
an **estimate**.

Which copy: every measurement is from the frozen copy `out/backup/build_lap_v16o` (not `build/lap`, which
is being rebuilt for v16p), from `out/logs/build_v16o.log` and `out/logs/export_v16o.log`, and from the
installed folder `ModDev/Locations/SnaefellMountain` (sizes, names and dates only).

Read: `CLAUDE.md`, `docs/handoff.md` (top), `review-v16m.md`, `out/logs/CHANGES_v16o.md`, both logs; all 30
OBJs of the frozen copy; `objects.csv`, `draw_budget.csv`, `edge_coverage.csv`, `crowd_spots.csv`,
`centreline.csv`, `landmarks.csv`, `textures/materials.json`, `textures/crowd.dds`; `pipeline/crowds.py`
(`CELLS`, `atlas`, `card`, `Life.person`), `pipeline/landmark_models.py` (`grandstand`), `pipeline/scenery.py`
(`Mesh.face`, `write_obj`), `tools/render_crowd.py` (styles and team colours); `assets/crowd/people.png`
(all 96 front or back views and two of the six side strips, viewed at full size) and `people.json`; the
survey as v16o used it (`git show 0b10ec5:data/roadside_survey.csv`; the file in the working tree was
re-merged at 17:58 for v16p).

Words: **seen** = read in a file, a log or the people sheet; **computed** = worked out here from the build's
files with throw-away scripts (not kept); **estimate** = my judgement. Stations are metres from station 0.

Sources credited: spectators are MakeHuman CC0 figures and clothes (`tools/render_crowd.py`, `CREDITS`);
map data OpenStreetMap (ODbL), Overture Maps, ESA WorldCover (OBJ headers); films as logged in the survey
(`video_2023`, `video_harrison`). **No film frame was opened for this review.** The film checks in section 6
are against the survey rows the films produced, not against the pictures.

## 1. Summary, most important first

1. **The build is sound and the export is clean** (computed and seen). 12,506 objects in 30 OBJs: v and vt
   counts equal in every object, every face index in range, v index equals vt index on every corner, no
   empty object, no duplicate name. The export log has no traceback and no `ANIM NOT SET`; its mesh count
   equals the `o` lines for all 30 files; 12,506 GMTs are installed, all dated 17:37 to 18:15, names equal
   to `objects.csv`. The pre-flight line is the first line of the log. Section 2.
2. **Still nothing seen in the game.** This is the thirteenth or later build stacked unseen. It remains the
   largest gap. Tonight's drive closes it or re-orders everything below.
3. **The crowd cards are right** (computed, all of them). 38,815 front cards: none mirrored. 20,362 side
   cards: every one cropped to the middle 60 %, 0.6 m wide, sharing its base with a front card of the same
   person, the figure's front towards the road. No side card on a back view. All 358 marshals have one. The
   built atlas holds the sheet at the cells the code maps to, and the installed `crowd.dds` is that file.
   Section 3.
4. **The sheet carries a real logo and name** (seen). MakeHuman's stock t-shirt prints the MakeHuman figure
   in a ring on the chest, and the word "MAKEHUMAN" across the back. About 15 of the 96 cells show it. The
   asset is CC0, so it is not a licence fault. It is still a real project's mark on TT spectators in a
   public release, and it is the only lettering on the sheet. Swap the shirt texture for a plain one before
   a release. Section 3.4.
5. **It does not yet read as a motorsport crowd** (seen; estimate of the look). The leathers and the
   panelled jackets work. The "team tees" are flat colour blocks with a plain disc for a badge: no numbers,
   no lettering, no caps. Thirty figures are still plain casual, four wear dungarees, and two of those are
   a red shirt under blue dungarees. Heights run from 1.39 to 2.0 m on the sheet (1.29 to 2.12 m in the
   world). Two stances. Section 3.5.
6. **The Grandstand crowd is there, feet on the treads, and cheap** (computed): 1,686 people, 14 tiers of
   113 to 131, each 2 cm into its tread, none floating, 6,744 triangles in 2 objects. Three things to look
   at tonight: they stand, where the real stand is seated; the stand itself sits low (its front wall top is
   1.0 m below the road centre at its upstream end); and there is still nobody on the ground between the
   road and the stand. Section 3.6.
7. **Performance inside budget on paper** (seen): worst view 1,143,404 triangles and 1,140 objects at
   2.0 km (budget 1.5 M and 1,200; 60 objects spare, as in v16k and v16m). Textures 273.4 MB of 1 GB.
   Installed 3.0 GB (GMTs 2.8 GB). The lap grew 168,729 triangles since v16m: stone-wall ridges 86,948 and
   fanned shrubs 76,476. Load time is unmeasured. Section 4.
8. **Film coverage is unchanged** (seen): film L 79.7 %, R 78.7 %; map 4.8 and 3.6 %; bare runs over 100 m
   L 3 (0.4 km), R 6 (1.6 km). Three of the four old bare runs lie where the second film logged a wall or
   hedge; the Mountain Mile runs lie where the 2023 film logged a wire fence. Section 6.
9. **The build copy holds partner boards** (seen): `textures/c_ad_05.dds` to `c_ad_17.dds` come from
   `private/hoardings`. That is right for the rigs. It must not be zipped as a public release. Section 5.

## 2. Reliability

### 2.1 OBJ checks (computed, all 30 files of the frozen copy)

| Check | Result |
| --- | --- |
| Objects | 12,506 (`objects.csv` 12,506 rows; names equal) |
| Triangles | 9,943,784 (build log 9,943,784) |
| v count equals vt count, per object | 12,506 of 12,506 |
| Face indices inside the object's own vertex range, v index equals vt index | all |
| Objects with no faces; duplicate names in a file | 0; 0 |
| Most vertices in one object | 35,272 (limit 65,535) |
| Most triangles in one object | 16,354 (`Walls_221_stone_wall`); 16,112 (`Walls_167`); Parked at 16,100 |

### 2.2 Export log (seen: `out/logs/export_v16o.log`, 641,493 lines)

- Line 1: `preflight: every OBJ object has v and vt in step and its faces in range`. The guard asked for in
  review-v16m (plan 7) ran.
- No `Traceback`, no `Error`, no `ANIM NOT SET`, no `padded` warning. `ANIM flag_anim: 12 frames at 12.0`.
- "GMT file: N meshes" equals the OBJ's `o` lines for all 30 files (computed). Sum 12,506. `GMT done: 12506
  meshes, 121 materials, 12506 files`.
- Changed counts against v16m: `scenery_s02` 748 to 749, `s09` 380 to 381, `s12` 690 to 691, `s13` 132 to
  135. Six more objects in all; two of them are the Grandstand crowd.
- Installed (seen): 12,506 `.gmt`, none missing, none extra, none under 200 bytes, oldest 17:37, newest
  18:15. So no v16m mesh is left behind.

### 2.3 Still open from review-v16m section 2

- The log prints mesh counts, not triangle counts. A file that kept its objects and lost faces would pass.
  The pre-flight now covers the cause seen in v16l; the after-import triangle total is still not printed.
- `Mesh.uv_mismatch` is still not in the build log. A padded UV list still only warns.
- The build log's one warning is the old one: "a bend is tighter than the corridor width; the verge mesh
  overlaps itself there" (seen, line 102).
- `docs/windows-findings.md` still has no section after v16b. Tonight's run needs one.

### 2.4 Small mismatches between the notes and the build (seen)

- `CHANGES_v16o.md` gives the wear as 28 % tees, 19 % softshells, 8 % leathers, 8 % leather jackets, 25 %
  casual, 8 % marshals, and the mix as 86 % white, 7 % Asian, 7 % African. `people.json` holds: tee 30,
  jacket 14, leathers 10, leather jacket 4, casual 30, marshal 8 (of 96), and 84 white, 8 Asian, 4 African.
  The sheet was rendered again at 17:33 after the note was written. Correct the note.
- The handoff asks Chris to check that "team-shirt lettering reads the right way". There is no lettering
  on the team shirts. The only lettering is the MakeHuman print (3.4).

## 3. Crowd

### 3.1 The cards in the world (computed from every `Crowds_*_crowd` object)

| | v16m (its review) | v16o |
| --- | --- | --- |
| People (front cards) | 37,129 | **38,815** = 37,129 + 1,686 on the Grandstand |
| By kind | standing 26,834, seated 4,915, backs 2,884, kids 1,444, arms raised 694, marshals 358 | standing 28,520, seated 4,915, backs 2,884, kids 1,444, arms raised 694, marshals 358 |
| Front cards mirrored, seen from the road | all checked | **0 of 38,815** |
| Side cards | 21,771, full cell, 1.0 m wide | **20,362**, middle 60 % of the cell, 0.56 to 0.64 m wide |
| Side card on a back view | 1,767 | **0** |
| Marshals with a side card | 0 of 358 | **358 of 358** |
| `Crowds` triangles | 279,980 | 281,088 |

How each was tested:

- **Mirror.** For each front card: the nearest centreline point is the viewer; the image's left edge (low
  u) must be on the viewer's left. 38,815 of 38,815 pass (median cosine 0.83, which is the 35 degree turn
  towards oncoming bikes). Cause of the fix (seen): `right = (-face[1], face[0])` at `crowds.py`,
  `Life.person`. The same handedness test on the road signs of `scenery_s01.obj`, taken against each sign
  face's own winding, gives 1,313 right-reading and 115 mirrored quads (the 115 are back or edge faces, I
  take it). So the cards now follow the signs' convention. Whether the game shows both the right way round
  is one look at any sign tonight.
- **Side cards.** Each has a front card within 5 cm of its base with the same person index (20,362 of
  20,362), crosses it at 90 degrees, and its low-u end (the figure's front: the side renders face
  image-left, seen) points to the road (20,362 of 20,362).
- **Upright.** Every person card has the top of its cell at the top.
- **On the road.** None. Nearest 0.65 m from the edge; 189 within 1 m (the 31.9 to 32.1 km pavement, as
  v16m); median 3.1 m.
- **All 96 cells are used.** Most used 675 times, least 32 (a marshal).

What is left of review-v16m's five risks:

- **The X is smaller, not gone.** A 1.0 m front and a 0.6 m side still cross at the middle. 52 % of
  people have both. Judge it at Bray Hill and Quarterbridge from 30 to 60 degrees tonight.
- **Seated side cards cut the knees.** On 11 of the 12 seated side views, 10 to 27 % of the figure (knees,
  shins, chair back) lies outside the middle 60 % (computed from the sheet's alpha). 2,537 seated people
  have a side card. Standing figures lose nothing (median 0 %). Give seated people the full cell or no
  side card.
- **Who still has one card:** the 1,686 on the Grandstand, 2,884 backs, the background groups, and 1,366
  of the 9,992 people within 2 m of the edge.

### 3.2 Sheet against atlas (seen and computed)

- Sheet 4096 x 3840: mains at `((i%16)*256, (i//16)*512)`, sides at `((i%32)*128, 3072+(i//32)*256)`.
  `crowds.atlas()` reads exactly those and writes them to `CELLS` (`p0-p63` right half, `p64-p95` bottom
  left, `s0-s95` top left).
- I decoded `textures/crowd.dds` (4096 x 4096) and compared each of the 96 front cells and 96 side cells
  with the sheet: mean colour difference at most 3.3 of 255 on fronts and 6.8 on sides (DXT loss), alpha
  difference under 1. **Every cell holds the figure the code expects.**
- The installed `MAPs/crowd.dds` is byte-identical to the frozen copy's (MD5).
- The cards' UVs land on whole cells: fronts 254 x 510 px inside a 256 x 512 cell (1 px inset), sides
  from 20.3 to 79.7 % of a 128 px cell.

### 3.3 Figures on the sheet (computed from alpha, seen)

| Kind | Cells | Height on a 2.0 m card | Notes |
| --- | --- | --- | --- |
| Standing | 0-47 | 1.39 to 2.00 m, mean 1.70 | two fill the whole cell; times the 0.93-1.06 scale gives 1.29 to 2.12 m in the world |
| Backs | 48-63 | 1.49 to 1.96 m | |
| Seated | 64-75 | 1.11 to 1.53 m | still upright dining chairs with a coloured back; hands held out in the air; one sits 1.53 m tall |
| Children | 76-83 | **1.16 to 1.54 m** | were 0.94 m; right for 8 to 16 |
| Marshals | 84-91 | 1.60 to 1.97 m | plain orange shirts and jackets, no tabard, no lettering |
| Arms raised | 92-95 | 1.44 to 2.00 m | open hand at head height: reads as a wave |

- Feet reach the bottom row on all 96. Nobody floats on the card.
- Cut at the cell edge: cells 19, 25 and 94 touch the top (two heads, one hand); 94 and 95 touch a side.
  The wave fix holds for three of the four wavers.
- The spread of adult heights is too wide. A 2.12 m man beside a 1.29 m adult reads as a fault. Clamp
  standing figures to 1.55 to 1.92 m (estimate).
- Eyes: at full size some faces show pink or red eye patches (seen on cell 82 and others). At card size it
  is a few pixels. Worth one look close to a pavement crowd.
- A small grey disc sits on the lower left trouser leg of many figures (seen): a badge or stripe panel
  landing on the shin. Harmless at range, odd up close.

### 3.4 Brands, logos, copied art (seen)

- **No real motorsport brand, team name, sponsor, number or lettering anywhere on the sheet.** The ten
  team schemes are colour triples in `tools/render_crowd.py:230-234` with no names. `grep` for maker and
  sponsor names in the renderer finds none. Some colour pairs recall real teams (green and black, orange
  and black, blue and yellow); colour alone is not brand art.
- **One real mark: MakeHuman's.** The stock MakeHuman t-shirt carries the MakeHuman figure in a ring on the
  chest, large on cells 6, 18, 23, 45, 46, 78, 82, 83 and 94 and as a small chest print on about five more
  (16, 22, 67, 68, 69: estimate at that size), and the back view of cell 49 reads "MAKEHUMAN" across the
  shoulders. It is CC0 and credited, so the rule on sources is met. It is still a real project's name and
  logo, it is now un-mirrored and legible, and the release is public. **Replace the shirt's diffuse with a
  plain one in the renderer** (the recolour already owns the panels), then re-render.
- The partner boards are a separate matter: section 5.

### 3.5 Does it read as a motorsport crowd? (seen; the verdict is an estimate)

Better than v16m: there is colour, there are riders in leathers, and the jackets have yokes and bands.

Not there yet:

- The team tee is a colour-blocked shirt with a disc. A fan shirt reads by its big chest print, a number,
  a sleeve patch and a cap. None of those is here. An invented team mark and number (our own art) on chest
  and back would do more than any colour change.
- 30 of 96 are plain casual. Four wear MakeHuman's dungarees; cells 0 and 9 are a red shirt under blue
  dungarees, which will be recognised for the wrong reason. Drop the dungarees.
- No caps, beanies, hoods, waterproofs, rucksacks, ear defenders, cameras, phones, programmes, or helmets
  in hand. TT crowds are full of all of them.
- One-piece leathers: knee panels and bands are right; none has a helmet, and they stand like the others.
- Stances: arms hanging, or both hands flat across the stomach (a new one, on about a quarter), plus a few
  shading the eyes or pointing. The crossed hands look posed.
- Men 66, women 30. Skin 84 white, 8 Asian, 4 African: mixed, as asked.
- Light: flat studio front light, card lit by its own flat normal. A bank will brighten and darken as one
  (estimate, as v16m).

### 3.6 The Grandstand (computed; code seen at `landmark_models.py:526-548`)

| | |
| --- | --- |
| People | 1,686, all standing figures (cells 0-47), no backs, no marshals, no children |
| Tiers | 14, with 113 to 131 people each; tier step 0.47 m up, 1.16 m back |
| Along the stand | 111 m (60,639 to 60,754 m), 27 to 42 m beyond the road edge, left side |
| Feet against the tread under them | -0.02 m on all 1,686 (the tread found in `BldBack_241`); **none floating, none sunk** |
| Facing | square to the road (cosine 0.9998); not mirrored; one card each |
| Cost | 6,744 triangles in 2 objects (`Crowds_243_crowd` 6,440, `Crowds_244_crowd` 304) |
| In the worst view of 60 to 60.8 km | 801,358 triangles, 779 objects (seen, `draw_budget.csv`) |

To look at tonight:

- **They stand; the real stand is seated** (estimate from published pictures of the stand; no frame opened).
  Three tiers in four are drawn as seats (`seat_blue`), and people stand on them. The 12 seated cells exist
  but bring a dining chair with them. A seated render without the chair, sunk to the seat, would be right.
- **The stand sits low** (computed). Its front wall top, where the first row stands, is at 78.70 m. The
  road centre beside it runs from 79.70 m (60,640) to 78.03 m (60,760). So at the upstream end the front
  row's feet are 1.0 m below the road, and at the far end 0.7 m above. The code means them to be 2.5 m
  above the ground at the stand (`front_wall_m: 2.2` plus 0.3). The base is taken from the ground under
  the footprint's centre, 36 m from the road, which is about 2.4 m below the road there. From the grid the
  lower tiers will be behind the pit wall and pit buildings (estimate). This is the model, not the crowd,
  and it was the same in v16m. Fix: take the base from the pit strip's height at the stand's front.
- **All cards are parallel and nearly in one plane per tier.** From the grid, looking along the road, they
  are seen at about 70 degrees from square, as a thin frieze. That is acceptable at 30 m and more
  (estimate). From the pit lane, closer, it will look flat.
- **Nobody on the ground.** 0 people from 60,000 to 60,792 m other than the tiers: no one at the pit wall,
  behind the pit boxes, at the scoreboard side, or in the paddock. The pit rows are still skipped by every
  crowd routine. The start still has an empty foreground.
- The 100 m with most people on the lap is now here: 871 and 815, all single cards. Next are Ballaugh 434,
  Glen Helen 427, Sulby 417, Bray Hill foot 401, Quarterbridge 400, each with 150 to 240 double-card
  people.

## 4. Performance

| | v16m | v16o | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2.0 km) | 1,136,560 / 1,140 | **1,143,404 / 1,140** | 1.5 M / 1,200 |
| Worst view, High | 1,097,944 / 1,135 | 1,104,836 / 1,135 | |
| Worst view, Medium | 1,058,720 / 1,086 | 1,065,276 / 1,086 | |
| Worst view, Low (2.25 km) | 950,888 / 1,009 | 957,544 / 1,009 | |
| Next worst by objects | 897 (41 km), 871 (38.75 km) | 898 (41 km), 871 (38.75 km) | |
| Meshes, lap triangles | 12,500 / 9.78 M | 12,506 / **9.94 M** | |
| Textures | 273 MB, 295 DDS | **273.4 MB**, 295 DDS | 1 GB |
| Collision | 1,218,824 / 2,633 / 74 MB predicted | 1,217,273 / 2,633 / 74 MB predicted | |
| Installed | 2.9 GB | **3.0 GB** (GMTs 2.8 GB in 12,506 files, MAPs 277 MB) | |

All seen in the logs or measured on the installed folder. The cache size is a prediction from one point
(v11).

What grew since v16m (seen, the two build logs' kind tables; total +168,729 triangles):

| Kind | v16m | v16o | Change | Why |
| --- | --- | --- | --- | --- |
| Walls | 699,850 | 786,798 | +86,948 | the ridge on stone-wall tops |
| Shrubs | 625,772 | 702,248 | +76,476 | 3 or 4 fanned cards a clump, were 2 |
| Trees, TreesNear, TreeShadow | | | +3,984 | |
| Crowds | 279,980 | 281,088 | +1,108 | Grandstand +6,744, narrower set of side cards -5,636 |
| BldBack, Buildings | | | +1,764 | |
| CollSolid | 194,087 | 192,536 | -1,551 | |

- **Objects: 60 spare at 2.0 km**, for the third build running. v16p adds gateposts, gates, shelters,
  forecourts, flag phases (four materials where there was one) and near-tree limbs. Each new material in a
  chunk is a new object. v16p's own draw budget line is the first thing to read when it is built.
- **Triangles: 357,000 spare in the worst view.** The wall ridge costs 12 % more wall triangles for a
  shape seen in passing at speed. It is worth it only if Chris notices it tonight; if not, keep it within
  a short range of the road and save about 80,000.
- **Stone walls are at the split size.** `Walls_221_stone_wall` has 16,354 triangles, over the 16,000 the
  Parked objects split at. Vertices are fine (35,272 at most). No fault, but the ridge has pushed wall
  objects to the limit the build chose.
- **Shrubs have grown 2.15 times since v16j** (326,476 to 702,248) in three steps. They are alpha-tested
  cards near the road. Overdraw is the cost the triangle budget does not see.
- **Load time is the pass/fail at risk and is unmeasured.** 3.0 GB to read, 0.1 GB more than v16m and
  0.5 GB more than v16j; 12,506 files. The pass mark is a warm scene load under 20 s on the test PC.
- **Frame rate**: unmeasured since v12. Tonight: 2 km, Glen Helen, Ballaugh, Ramsey, and now the grid
  (1,686 cards and the whole paddock in one view).
- Textures: 27 % of the budget. The 4096 crowd atlas is 22.4 MB of it.

## 5. Other things that hold the course back

- **Partner boards in the build copy** (seen). `textures/c_ad_01.dds` to `c_ad_18.dds`; the build log says
  "18 boards: house in assets/hoardings, partners in private/hoardings". `assets/hoardings` holds five
  (01-04, 18), `private/hoardings` thirteen (05-17). `CLAUDE.md`: a public release zip "must hold nothing
  private (no partner logos or boards)". This Windows-built copy is right for ModDev and the rigs. If
  v16o or v16p is ever zipped from this PC for a release, build it without `private/` first, and have the
  zip step refuse a build whose log names partner boards.
- **Collision is as v16m** (seen: `CollVerge` 327,089, `CollGround` 129,290, one `CollSolid` a chunk, 235
  objects). The cliffs at 13 to 15.7 km and 39.5 km, the open end at 150 to 170 m, hollow buildings past
  12 m, rivers that drive as ground, and solid trees on mouth tarmac are all still in v16o. The fixes are
  commits `50c2ec8`, `3e0cae9`, `11da491`, `bb89fb7`, `d2a96ed`, `9c1fbf4`, all for v16p. Do not test
  off-road behaviour tonight beyond the two the handoff lists.
- **Vehicles are as v16m** (seen: `Parked` 429,390 triangles, unchanged). The commit that scaled the back
  ends (`bb22e12`) says it is in; the row parking and tyre trim (`07f487b`) are v16p. I did not re-measure
  the camper and saloon ends. Look at the Bungalow car park from behind tonight.
- **Flags**: one material, one clock, flat card in v16o (seen: `Crowds_NNN_flag_anim`, 708 triangles in
  all). The four phases and the bent flag are v16p. Tonight only answers "does the animation play".
- **The new wall ridge and fanned shrubs were checked only by count here.** Their look is for the drive.

### v16p commits, read in code (not built, not judged as a build)

| Commit | Looks right? | Note |
| --- | --- | --- |
| `36e4331` edge behind race barriers | mostly | The notes rule takes any "bank" in a barrier row's notes as a sod bank, so "spectators on bank beyond" (32,596 R) becomes a bank at the barrier. The neighbour rule measures to a neighbour row's midpoint, so a long wall next door can be missed. Verify with the four old bare runs in v16p's `edge_coverage.csv` |
| `5a53356` survey anchored on landmarks | yes by its own log | `survey_merge_v16p.log`: 2023 film median 3 m at 31 landmark rows, one over 40 m (46 m at a footbridge); Harrison median 0 m at 13. Its edge-matched shifts of up to 250 m at 2.0 to 6.0 km need one check against a frame |
| `0611137` pre-flight | yes | ran in v16o's export, line 1 |
| the rest | not read | collision, water, gateposts, hillside, furniture, forecourts, limbs, shop fronts, flags |

## 6. Film coverage (CLAUDE.md rule)

Build's report (seen, `build_v16o.log` line 3 and `edge_coverage.csv`):

| Share of each side | Left | Right |
| --- | --- | --- |
| Edge from the film survey | 79.7 % | 78.7 % |
| Edge from the map | 4.8 % | 3.6 % |
| Canopy rule | 0.1 % | 0.1 % |
| Old roadside log | 0.7 % | 0.2 % |
| Film says open | 7.8 % | 8.3 % |
| Not stated (mouths, pit, film openings, removed fences, short bare runs) | 6.9 % | 9.1 % |
| Bare runs over 100 m | 3 (0.4 km) | 6 (1.6 km) |

Every figure equals v16k's and v16m's. v16o used the survey of commit `0b10ec5` and the same edge code.
The survey has an edge row from both films on 99.7 % of 10 m cells on each side (computed), so the films
are not short of rows; the question is which row wins and where it lands.

The nine bare runs against the survey rows (seen in the survey; no frame opened):

| Bare run | What the films' rows say there | Verdict |
| --- | --- | --- |
| L 5,910-6,059 | 2023, high: red and white barrier blocks, then a blue race barrier, houses 3 to 5 m behind. 2025, low: "low wall, white houses" 5,841-6,088 | **A garden wall the second film saw is missing.** Barrier row wins the cell and draws no edge |
| L 9,320-9,459 | 2023, high: barrier blocks. 2025, low: stone wall under trees to 9,392, then hedge and trees | **Wall and hedge missing**, same cause |
| L 59,855-59,959 (Governor's Bridge) | 2023: junction mouth, sandbags, then a blue hoarding "against dense trees". 2025, low: hedge bank to 59,920, dark stone wall 59,920-59,969 | **Hedge bank and wall missing** on the last corner of the lap |
| R 32,533-32,649 | 2023, high: yellow pedestrian barriers, blue hoarding, scaffold stand and a three-storey hotel behind. 2025: "hidden by tilt" | Barriers are right; the hotel front and stand are the edge. Check the hotel is built there |
| R 43,180-43,313, 43,322-43,518, 43,532-43,719, 43,790-44,629, 46,008-46,169 (Mountain Mile, 1.5 km) | 2023, **med**: post and wire fence 2 to 5 m out for 43,175-43,332, 43,372-43,716, 43,789-44,406, 44,400-44,630 and 45,914-46,168. 2025: fence on a grass bank 43,251-43,439 (med) and 43,763-43,922 (med), then "right edge mostly hidden", "fence far right from about 44,480" (low) | **The films and the config disagree.** `config/course.yaml:185` removes all fencing from 43,066 to 46,165 ("removed 2023"). Both films log a wire fence on the right for much of it, set back 3 to 5 m. One 2025 frame at 43,400 and one at 44,000 would settle it. If the fence is there, 1.5 km of the right side is bare where regulars know a fence |

So the "bare by decision" runs on the Mountain are the least certain edge on the lap, and the three short
left-side runs are known misses that v16p's `36e4331` is meant to close.

Still standing from review-v16j, v16k and v16m, unchanged in v16o: the 2023 film supplies nearly all
winning cells; rows sat a median 32 m (v16p's log says 28 m) from mapped landmarks; the report does not
print coverage by film or by confidence, where films disagree, or the unstated 7 to 9 %. Crowd, vehicles,
tents and stands are placed by rule and marked estimated; nothing of where people stand or what they wear
has been read from a film.

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the course
possible, at pass/fail frame rate and load time. "v16p" in the last column means a fix is committed and
not yet built or seen.

| Rank | Area | Missing or wrong | Evidence | v16p |
| --- | --- | --- | --- | --- |
| 1 | **Unproven in the game** | Nothing seen since v12. Load never timed at 3.0 GB, 12,506 files, 1.22 M collision triangles. Frame rate, road shader, pits, timing, 96 km of film edges, flags, people, vehicles, Grandstand: none seen | 1, 4 | no: tonight's drive |
| 2 | **Roadside edges: right kind, wrong place or missing** | Wall, hedge and bank behind race barriers missing at 5.9, 9.3 and 59.9 km L; Mountain Mile right side bare for 1.5 km against two films' fence rows; rows 28 to 32 m off at landmarks; fences on banks; hillside as bank; pavement and building cells | 6 | most of it committed |
| 3 | **Leaving the road** | Cliffs at 13 to 15.7 and 39.5 km; world ends at 150 to 170 m; buildings past 12 m hollow; rivers drive as ground; one response a chunk; trees on mouth tarmac | 5 (as review-v16m 3) | committed |
| 4 | **Crowd: who they are** | MakeHuman logo and name on about 15 cells; team tees without print, number or cap; dungarees; adult heights 1.29 to 2.12 m; two stances; no helmets, caps, rucksacks, cameras; flat light | 3.3, 3.4, 3.5 | no |
| 5 | **The start and Grandstand** | Stand sits about 2.4 m low against the road; its crowd stands on seats; nobody at the pit wall, pit boxes, scoreboard or paddock; one card each | 3.6 | no |
| 6 | **Load time and size** | 3.0 GB and rising about 0.1 to 0.4 GB a build; wall ridge +87,000 and shrubs +76,000 triangles this build; about 150,000 unseen wheel triangles; no `.rfcmp`; no measured figure | 4 | tyre trim only |
| 7 | **Crowd: the cards** | X of front and side on 52 %; seated side cards cut at the knee; 1,366 people within 2 m of the edge with one card; backs single | 3.1 | scaffold stands only |
| 8 | **Object headroom** | 60 spare at 2.0 km for three builds; v16p adds materials and furniture in town | 4 | at risk |
| 9 | **Vehicles, tents, flags, signals** | Back ends unverified; random headings; flat flags in step; animation unproven; lenses not emissive | 5 | rows, phases, bent flag committed |
| 10 | **Buildings, furniture, side roads from the films** | Thousands of survey rows unused in v16o; furniture by rule | review-v16m | shelters, boxes, forecourts, shop fronts committed |
| 11 | **Public release hygiene** | Partner boards in the Windows build copy; MakeHuman mark on the sheet; no guard in the zip step | 3.4, 5 | no |
| 12 | **Notes and logs** | `CHANGES` percentages differ from `people.json`; handoff asks for lettering that does not exist; no findings section since v16b; `uv_mismatch` and imported triangle totals not logged | 2.3, 2.4 | no |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive v16o tonight and write it down | `TestBed.exe`, `docs/windows-findings.md` | Cold and warm load; `.cbash` size; fps at 2 km, Glen Helen, Ballaugh, Ramsey and on the grid (Medium and Max shadows). Then look: any road sign and a logo tee read the right way; the X at Bray Hill and Quarterbridge from 30 to 60 degrees; a seated front-row person from the side; a marshal; the Grandstand from the grid (is it low, do the tiers show over the pit wall, do standing people look right); wall tops; shrubs; the Bungalow car park from behind; flags | A "Run" section for v16o with figures and stills; trace free of `flag_anim` errors | S | none |
| 2 | Build and export v16p only after item 1's figures are in | `docs/handoff.md` | v16p holds about twenty unseen changes. Read its draw budget line first: objects at 2.0 km must stay under 1,200. If item 1 fails load or fps, cut before adding | v16p log: worst view under 1.5 M and 1,200; pre-flight line; then the section 2 checks on its OBJs | S | objects in town |
| 3 | Clean the sheet for release | `tools/render_crowd.py`, `assets/crowd/people.png` | Plain diffuse on the MakeHuman tee (no logo, no word); drop the dungarees; clamp adult height to 1.55 to 1.92 m; fix the red eyes if seen in item 1; move the shin disc | No MakeHuman mark on a contact sheet of all 96; standing fill between 0.78 and 0.96 of the cell | S | none |
| 4 | Make it a motorsport crowd | `tools/render_crowd.py` | Our own invented team marks and numbers on chest and back of tees and jackets (now safe: cards are not mirrored); caps and beanies; a helmet in hand or at the feet with leathers; a rucksack or camera on some; a seated pose without the dining chair; two more standing poses (hands in pockets, arms folded properly); marshals in a tabard | Chris's eye on a contact sheet, then stills at Bray Hill against a film frame | M | none (same atlas) |
| 5 | The start as it is on race day | `pipeline/landmark_models.py`, `pipeline/crowds.py`, `data/viewing_spots.csv` | Grandstand base from the pit strip's height at its front, not the ground 36 m back; seated figures on the seat tiers; people at the pit wall and behind the pit boxes, crews in the boxes, people at the scoreboard side; side cards for the front two tiers | Front wall top 2 to 2.5 m above the pit lane along the whole stand; people at 60.0 to 60.8 km on the ground over 300; a still from the grid | M | about +2,000 cards in one view: measure on the grid |
| 6 | Close the edge gaps the films already answer | `pipeline/scenery.py`, `config/course.yaml`, `data/roadside_survey.csv` | Confirm v16p closes 5.9, 9.3 and 59.9 km L (and that "bank beyond" notes do not draw a bank at the barrier). Open two 2025 frames on the Mountain Mile right side (43,400 and 44,000): if the wire fence is there, shorten or drop the `course.yaml:185` removal and let the film rows draw it at 3 to 5 m | v16p `edge_coverage.csv`: bare runs over 100 m L 0; the Mountain runs either drawn or each backed by a named frame in the data's notes | S | few objects on the Mountain (plenty spare there) |
| 7 | Side cards, second pass | `pipeline/crowds.py` | Seated: full cell or none. Decide the X from item 1: keep, or side card only within 2.5 m of the edge, or three narrow cards. Side card for everyone within 2 m | 0 seated side cards cropped; a still at 45 degrees | S | lowers or level |
| 8 | Trim what nobody sees | `pipeline/scenery.py`, `pipeline/crowds.py` | Wall ridge only within a set range of the road if item 1 does not show it further out; wheel drums without the hidden half; 4-sided bike tyres; cap wall objects at 16,000 triangles | Lap triangles under 9.8 M; `Parked` under 300,000; installed under 2.9 GB | S | lowers load |
| 9 | Release and log guards | `windows/build_mod.py`, `windows/export_gmt.py`, zip step | Refuse to zip a build whose log names partner boards; print `uv_mismatch` and the imported triangle total per file and fail on a difference; correct `CHANGES` from `people.json` | A build with `private/` present cannot be zipped; a face-dropped OBJ stops the export | S | none |
| 10 | Carried over | as review-v16m plan 4, 5, 8, 9 | Coverage report by film and confidence and where films disagree; crowd numbers at two spots from a film; signal state; side roads on the ground; shader decision; rig profile; `.rfcmp`; `auxspots` | as review-v16m | M | lowers |

**Order.** 1 tonight: it is the only item that closes rank 1, and it decides items 5, 7 and 8. Then 2, so
v16p's collision and edge work is built on a measured base and not on a fourteenth unseen build. 3 before
any public release, since it is small and it is the one thing in v16o that should not ship. Then 6, where
closeness to the films is won for a few hours' work, and 4 and 5 together, since the start line is the
first thing every driver sees. **Not next:** more roadside detail in Douglas, where 60 objects are left,
or more triangles in walls and shrubs before the load time has been timed once.
