# Review of full-lap 0.32.0 (15 Dec 2026)

Written 15 Dec 2026 by a review session (Opus). It was read-only: this file is its only repo output. Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.31.0.md`.

**0.32.0 was built but not exported** (CLAUDE.md, "Export and install only on Chris's word"), so it has no game files and
has not been driven. It is judged from the backup `out/backup/build_lap_v0.32.0`, the pipeline log, the film check and
offline renders. It is the first build with scenery IBL back on, 3D people (`life3d`), hedgerow plants (`near_tufts`),
house extras and wall coping (`near_detail.detail_v2`), tree form v2 and nine landmark remodels, all on at once
(Chris, 14 Dec night: everything on, each behind its own switch).

Not planned again here, because `staging-0.33` (now merged into `grip-and-events`, f7e92a5) already does it:
- the review-v0.31.0 fixes (fd4f138): film floor and top-up obey the sight test and the cap (the 24 x at 28,020 L), no
  rule crowd where both films say nobody, the long-grass sward on lush rough verges, low-backed seated chairs, Handley's
  ramp, handrail and backfill, St Ninian's hips, top hedges and colours, the Braddan wall, four height rows;
- edge faces v2 and the film-class build guard (1d912a2); Mountain cut-bank faces and film hedge heights (3b50724);
- landmark passes C, D and E (Railway Inn, Crosby, Ballacraine, Greeba Castle, Parliament Square, Ramsey Hairpin,
  Guthrie's, Kate's, Hillberry and Cronk-ny-Mona, and their follow-ups); the fix pass e64bdc6 (Ballaugh bench group,
  59,997 L mouth, 59,400 R clipped hedge, Governor's Bridge left hedge).

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/backup/build_lap_v0.32.0/CHANGES.md`, `review-v0.31.0.md`;
- `out/logs/build_v0.32.0.log` against `build_v0.31.0.log` (group triangle table, draw budget, life and tuft stats);
- the film check `out/film_check/v0.32.0/` (`accuracy.txt`, `regressions.csv`, `height_misses.csv`, `heights.csv`, the
  31 sheet renders and `sheet_01`-`sheet_11`) against `v0.31.0/`;
- the backup: `objects.csv`, `crowd_people.csv`, `crowd_film_cap.csv`, `landmarks.csv`, `near_tufts.csv`,
  `textures/materials.json`, `materials/*.json`, `textures/` (DDS headers decoded), `build_info.yaml`;
- code and config: `pipeline/hedgerow.py` (`_Rates`, the clipped factors), `pipeline/textures.py`
  (`scenery_pbr_selection`), `config/course.yaml` (`near_tufts`, `near_detail.detail_v2`, `edge_faces`),
  `config/crowds.yaml` (`life3d`), `config/track.yaml` (`performance`), `config/materials.yaml` (`pbr.scenery`);
- `git log grip-and-events..staging-0.33` and the commit messages of 6aec2aa (tree form v2), 5b339a9 (life3d),
  0746a78 (hedgerow plants), 3541492 (near detail), 1bd3e01, and the staging-0.33 commits named above;
- `docs/landmarks/*.md` (the nine remodels of 0.32.0), `docs/scenery.md` ("Near-field hedgerow foliage"),
  `docs/offline-render.md`.

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Renders (not for committing: several show partner boards and the private banner print):**
- **My own**, of the backup, with `tools/render_offline.py` (defaults: `--draw game`, Full detail), in
  `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/review032/`: stations 7,280 (and `--only Trees`,
  `--hide TreeDapple,TreeShadow`), 15,400, 22,960, 27,480, 30,850, 32,450, 55,380, 60,560, and the rest of the batch
  listed in section 6.
- **The film check's 31 renders** (`out/film_check/v0.32.0/r_*.png`, sheets 01-11) beside 0.31.0's.
- **The main session's** `out/renders_0.32.0_places/` 01-08 beside `out/renders_0.31.0_places/` (the rest and the
  corner set were still rendering).

**Sources credited:**
- **The 2023 onboard lap** (`work/video_2023/tt2023_raw.mp4`, Richard Quayle, chase camera). Frames cut into the
  scratchpad only, with ffmpeg: 25.43, 56.3, 161.3, 219.0, 221.0, 327.0, 479.8, 481.5, 565.2, 625.9, 657.2, 1144.2,
  1145.6 and 1265.6 s; and the frames on the film check's sheets.
- **The 2025 onboard lap** (`work/video_harrison/harrison_raw.mp4`, Dean Harrison): through `data/roadside_survey.csv`.
- **The project's surveys:** `data/roadside_survey.csv`, `data/raceday_survey.csv`.

**Caveats (carried and new):**
- **Offset:** a render at a station shows a place about 40-50 m further on than the film frame at the same station.
- **Colour:** the offline renderer grades saturation x1.5. Colours are compared by hue and lightness only.
- **IBL is new in the renders.** The renderer draws IBL scenery from its PBR maps with no probe, no mipmaps and no
  anisotropic filtering (`docs/offline-render.md`). So in 0.32.0 renders: grass verges sparkle with bright green specks
  (the 4,096 px blade albedo with no mipmaps: `smc_grass_verge_Alb` decoded here is an even grass, mean sRGB 78, 93, 54),
  and legacy materials carry a Fresnel sheen. Neither is judged as a fault. **Everything about light in this build is for
  Chris's lighting test**, not for these renders.

## 1. Summary, most important first

1. **The 3D people work, and read as people** (SEEN: sheets 01-11, `r_60560`, `r_55380`, `r_27480`, `r_30850`, the
   film check's `r_10640`).
   - They render in the backup with its own textures: clothes in varied colours, skin, hair, caps, faces; marshals in
     orange tabards read at once (Laurel Bank 13,840 R, Governor's 59,870, Snugborough). Standing, leaning on rails,
     seated, photographing: the poses read at 10-80 m. They are the largest single gain in life since the crowds began.
   - **Close up they are mannequins.** Under about 8 m (`r_60560`, the seated group on the bank at 60,600 R, and the
     man on the pit apron at 60,560 L) the limbs are square tubes, the hands blocks, the faces flat with closed-looking
     eyes. At race speed this matters little; on the grid and in a slow corner (Quarterbridge, Ramsey Hairpin, Governor's)
     the rider sees them for seconds. ESTIMATED: acceptable for 1.0; a rounder torso and tapered limbs (still under 500
     tris) would lift them.
   - **Placement:** a seated man at 60,600 R stands cut off at the waist by the hedge top he sits behind; people on the
     pit apron at 60,540-60,580 L, where the 2023 frame at 1265.6 s shows the apron empty and the crowd behind the
     wall (ESTIMATED: officials are plausible, a dozen spectators are not).
   - **Cost:** the 3D bodies are LOD0 to the 60 m cell's switch (40 m + radius), cards beyond; COMPUTED per 180-degree
     view (centres within reach, LOD rule as built): Crowds 10,000-40,000 triangles at the busy places (Quarterbridge
     1,950: 33,000; Ballaugh 27,530: 40,000; Creg 55,420: 39,000; the start 0: 29,000), against 1,500-14,000 in 0.31.0.
     Lap-wide the Crowds group went from 134,400 to 3,246,312 triangles, Parked from 280,394 to 1,335,639 (3,573 3D
     bikes, 1.08 M). Within budget per view; see section 4 for memory and export time.
2. **The hedgerow plants dress clipped hedges as wild banks, and read as pasted cards** (SEEN: sheet_05 Cronk y Voddy
   16,800 and Barregarrow 21,010 against 0.31.0's; `r_60560` R; `r_22960` L; `r_30850` R; `r_32450` L; film check
   `r_10640` L).
   - **Where the films show a clipped hedge, the build now shows a flowering bank.** Cronk y Voddy 16,768-16,861 L is
     "clipped hedge with gorse behind" (2023 row); 0.31.0 drew a smooth clipped hedge that matched the frame at 358 s;
     0.32.0 draws ferns, foxgloves, campion and shoots over it. The same at the Grandstand 60,483-60,621 R ("clipped
     green hedge on low wall"), Kirk Michael 22,960 L (the frame at 479.8 s: a neat clipped hedge), Sulby 30,892-30,939 R
     ("trimmed hedge"; frame 625.9 s: a smooth hedge).
   - **Why (COMPUTED from `pipeline/hedgerow.py`):** the clipped factors (face x0.25, top x0.1, foot x0.6) come from the
     one best row's words. Where the two films disagree (60,546-60,644 R: Harrison "low hedge and pavement, trees",
     2023 "clipped green hedge") the row without "clipped" can win, and the hedge gets full rates. A hedge on a bank or
     low wall also gets the bank-face plants (`face_look`: fern, campion, foxglove) at full rate whatever the hedge's note.
   - **The look:** the cards stand proud of the face at their full size and contrast, many with a darker backing, so a
     hedge face reads as a collage of separate stickers; on hedge tops dark spiky sprigs stand against the sky
     (`r_10640` L, 10,640-10,700). In `r_60560` R some cards show as black rectangles. ESTIMATED: partly the renderer
     (no mipmaps, alpha clip at 191, the legacy sheen), but the size and contrast are the build's.
   - **They are on the legacy shader** (SEEN: `materials.json` has no `pbr` for `veg_hedge`; no `veg_hedge` JSON in
     `materials/`): `veg_hedge` is `{group: vcol}` and `vcol_group` is off, so 1bd3e01's foliage-group entry does
     nothing. In the game the plants are lit by the legacy shader on an IBL hedge face, under IBL crowns. Check the match
     in the lighting test.
   - **Right:** on uncut banks and verges (Sarah's Cottage 15,770 R, Handley's, Barregarrow's banks, Snugborough) the
     plants give the June flowers the films show (2023 337 s: stitchwort and grasses), and their alpha cost is small
     (section 4).
3. **The new wall coping reads as battlements, lap-wide** (SEEN: `r_07280` R, `r_10640` L, `r_15400` R; against
   161.3 s and 221.0 s).
   - `detail_v2.edge_coping` stands stones on edge along the top of 60 % of rough-topped walls (`share_of_rough 0.6`),
     0.14-0.30 m tall, 0.08-0.22 m thick, 3 cm apart. From the saddle they read as square merlons with gaps: a castle
     wall, not the tight, thin "cock and hen" coping. The build log lists 231 places (`near_wall_edge_at`); the survey
     names on-edge coping once (4,320 L).
   - **Crosby 7,280-7,380 R** is the clearest case: the build draws a stone wall with upright coping and bright green
     moss blocks; the 2023 frame at 161.3 s shows a white rendered retaining wall with a smooth flat coping and a
     Three Legs emblem, white-capped piers, then a garden wall (rows 7,302-7,344 R "render wall", "white retaining
     wall"). The heads of the people behind it poke over the merlons.
   - **The moss** (`moss.share_green 0.15` of the on-edge stones) shows as bright yellow-green cubes on grey stone.
     ESTIMATED: too saturated and too regular.
4. **Tree form v2: more varied and darker, with two artefacts** (SEEN: sheets 02-05 against 0.31.0's; `07_ballaspur`,
   `05_crosby_coop` against 0.31.0's; `r_07280`).
   - **Better:** crowns have dark hearts and separate masses; the lime, evenly lit domes of 0.31.0 (sheet_02 Braddan,
     Union Mills) are gone; the copper beeches and pines read. Alpha area per view fell slightly (section 4).
   - **White squares on some crowns:** at Crosby 7,280 L and `05_crosby_coop` L, a crown is covered in small, even,
     pale grey-white squares, like confetti (crop in the scratchpad). The crown atlas has almost no white texels (0.26 %
     of its opaque texels; COMPUTED). **The Trees kind draws them** (SEEN: the same squares in `r_07280_trees`, drawn
     with `--only Trees`, and with TreeDapple and TreeShadow hidden). ESTIMATED cause: crown v2's "gap windows" written
     as small pale opaque cells instead of clear ones, or specular glints on cards facing the sky under the IBL settings
     (`veg_crowns.json`: Specular 1.0, Roughness 0.5, Metallic 0.5). The same render shows a flat tan rectangle in the
     crown beside the trunk at 7,300 L.
   - **Flat planes under the canopy:** in tree tunnels (`07_ballaspur`) the crown undersides read as large flat grey-tan
     polygons overhead. ESTIMATED: the skeleton crowns' cards seen edge-on from below.
5. **Landmarks: the remodels read as the buildings, with colour and context gaps** (SEEN: `r_01970` crop against
   56.3 s; `r_55380` against 1144.2 s; `r_27480` against 565.2 s; `r_32450` against 657.2 s; `r_22960`; `r_30850`
   against 625.9 s; `r_15400` against 327.0 s).
   - **Quarterbridge** (1,940-1,970 L): right. The cream hipped east end with OKELL'S over FINE ALES, the flat-roofed bar
     front with its four-light window, navy trim: as the frame. The barrier in front is plain red where the film shows
     MOTUL boards (partner boards; not judged).
   - **Creg-ny-Baa** (55,420-55,460 L): right in form. The long two-storey hotel with gables and the verandah, the
     lettering, the commentary box with its green roof to the left, the grandstand behind. The hotel reads a cool
     grey-white where the frame shows a warm cream; the commentary box is grey where the frame shows tan-brown.
   - **The Raven** (27,530 R): right. The west wall with its two rendered stacks and THE RAVEN; the terrace beyond.
   - **Ginger Hall** (32,490-32,520 R): the white house reads; the black trim, arched windows and "Hotel" lettering of
     the frame at 657.2 s are not visible from 32,450. **Regression:** the film check reads the remodel's footprint at
     1.8 m from the road edge at 32,490 R where both films show the Carole Nash boards at the kerb (`regressions.csv`).
     Not in staging-0.33.
   - **Sulby Glen Hotel** (30,890-30,920 L): from 30,850 the first building on the left reads as a plain rendered box
     with no visible roof and small windows; the frame at 625.9 s shows the hotel's ornate three-storey front with bays,
     pilasters and a balcony, the crowd leaning on a railing along the pavement. Needs a close render (section 6).
   - **The Mitre** (23,000-23,030 R) and the Old Courthouse (22,985 R): the courthouse is a tall castellated stone block
     with lancet windows close to the pavement; the 2023 frame at 479.8 s shows it small and grey in the distance, so
     the form is plausible (ESTIMATED).
   - **Glen Helen Inn** (15,440 L): from 15,400 only its cream gable end with arched windows shows; the frame at 327.0 s
     shows a long white front with a black plinth and arched double doors with oval lights. Not judged.
6. **Film check: unchanged, with three regressions** (SEEN: `accuracy.txt`, `regressions.csv`, `height_misses.csv`).
   - Edges 96.8 %, buildings 92.1 %, runs of 30 m or more 20, unclassified 0 (the af_banner_print class fix worked).
   - **19,090 R** wall where the film shows lawn (Handley's near end): fixed in 0.33.0 (e64bdc6 backfill).
   - **32,220 R** barrier on the kerbed grass wedge at Sulby Bridge (2023 row: "kerbed grass wedge ... painted black and
     white"); ESTIMATED: the 0.32.0 Sulby Bridge boards (kept 32,240-32,290 R on the frame at 648.7 s) start 20-30 m
     early. **Not in staging-0.33.**
   - **32,490 R** Ginger Hall footprint over the hoarding (above). **Not in staging-0.33.**
   - **Height misses 8** (0.31.0: 9). New: **2,760 R** Braddan Bridge parapet built 0.2 m where the 2023 note says a
     0.8 m rubble parapet with white mesh rails (staging-0.33's Braddan parapet work, 7963f2b, may cover it; check).
     Gone: 4,170 R, 2,010 R. Carried: 3,850 L (the test's own), 4,400 R, 7,510 L, 10,680 R, 38,580 R, 51,430 L, 59,990 L
     (the last is fixed in e64bdc6).
7. **The roadside rendered walls read as flat tan-brown boards** (SEEN: sheet_02 Glen Vine 6,110 R in 0.31.0 and
   0.32.0; `r_32450` R at Ginger Hall). The 2023 rows at 6,151-6,176 R say "white garden wall". `smc_wall_house_Alb`
   decodes as a light grey render (mean sRGB 178, 174, 164); the brown comes from the wall's tint or vertex colour
   (ESTIMATED). Carried from 0.31.0, more visible now that the walls carry a coping.

8. **St Ninian's left: a sawtooth of dark green triangles behind the blue railing** (SEEN: `01_st_ninians` in 0.31.0
   and 0.32.0, stronger in 0.32.0). The 2023 frame at 25.43 s shows a mesh fence along a playing field with a
   scaffold stand and trees; nothing like a toothed hedge. ESTIMATED: a hedge or bank shell with a ragged crown on a
   very low edge. Carried, not flagged before.

**What is right (beyond the above):**
- **Budgets hold:** worst view (Full) 1,296,002 triangles and 911 objects at 2,000 m, against 1.5 M and 1,200;
  textures 2,186 MB against 3 GB (section 4).
- **Crowd count and film cap held** through the change to 3D: 7,585 spectators (0.31.0: 7,605), 440 marshals; 396 film
  stretches at 1.09 x; head hidden 4.13 % (5.15 %), cards under the road line 0.92 % (1.14 %).
- **Signs:** 161 drawn, back-to-back faults 0, signs in the road 0 (unchanged).
- **Release guard works** on the backup: `tools/release_check.py out/backup/build_lap_v0.32.0` lists 15 private
  materials (partner boards and the banner print) and says NOT FOR A PUBLIC RELEASE.
- **Union Mills** 4,040: the white house, the red door, the bays: unchanged and right against 107 s.
- **Greeba Bridge** 10,640 R: the people are there behind the barrier and the yellow railing (full-resolution render;
  the sheet's thumbnail hides them).

## 2. The review-v0.31.0 plan against 0.32.0 and staging-0.33

0.32.0 was cut before the review-v0.31.0 plan; staging-0.33 holds it. Verdicts are on the staging-0.33 commits' own
reports, not on a build.

| Plan item (review-v0.31.0) | In 0.32.0 | In staging-0.33 |
| --- | --- | --- |
| 1. fps and first load | Not done (not exported) | Not done |
| 2. Floor top-up keeps only seen tries | No: 28,020 L 24 people for 1 head (log "worst stretch 24.00 x") | fd4f138 |
| 3. Rough verge density | Tint only (lush) | fd4f138 (sward) |
| 4. Handley's end and rail | Edge only; 19,090 R regression | fd4f138, e64bdc6 (backfill) |
| 5. Braddan wall top | Not judged here | fd4f138 |
| 6. Film-empty cells keep nobody | No | fd4f138 |
| 7. Douglas house detail | St Ninian's gabled bays | fd4f138 (hips, top hedges, colours), e64bdc6 (59,400 R hedge) |
| 8. Colours from notes | No | fd4f138 (colours) |
| 9. Height misses | 8 left (section 1.6) | fd4f138 (four rows), 3b50724, e64bdc6 (59,990 L) |
| 10. Material class check in the build | No (the film check caught nothing new) | 1d912a2 |
| Card 1: rule crowds where both films say nobody | No | fd4f138 |

## 3. Reliability

**Build:** clean.
- `build_info`: commit 40b0a57, `git_dirty` false.
- One warning: "film stretch 28,120-28,139 L: 5 heads in the film, 0 placed" (Ballaugh bench; e64bdc6 fixes it).
- Survey alignment: worst km median 72 m (km 49); 0 failed. Film coverage unchanged: film 82.0 % L / 82.8 % R, map
  3.3 / 2.8 %, film-open 10.7 / 11.2 %, bare runs over 100 m 0.
- The verge-overlap warning ("a bend is tighter than the corridor width") is still there (carried).
- `landmarks: not_found` lists "Bridge: Mountain Road" eight times (carried; harmless if intended, otherwise a dead
  entry).
- **Not exported, by rule.** The first export of 0.30.0-0.32.0 content will be its first load test, and the first
  game test of IBL on scenery, the 3D bodies and the LOD1 crowd cards together.

**Things the game will see differently from the renders (check in the first drive):**
1. **`veg_hedge` on legacy beside IBL hedges and crowns** (1.2). Intended by `group: vcol`, but it contradicts
   1bd3e01's intent.
2. **`bale_black_wrap` renders olive-khaki** under IBL in `07_ballaspur` (black in 0.31.0). The "kerb black" check on
   Chris's list may be the same family: wrapped bales and black kerbs on IBL lose their black.
3. **Crown white squares** (1.4) and the hedge cards' black rectangles (1.2): renderer or build, to see in the game.

**Tooling gaps (new):**
1. **`tools/alpha_cost.py` and `tools/view_budget.py` do not know life3d's Crowds LOD** (`life3d.lod_kinds` adds Crowds
   to `performance.lod.kinds` at build time; the tools read only `config/track.yaml`). `alpha_cost.py` therefore counts
   the 3D bodies to 450 m: 161,194 Crowds triangles at station 0, where the build's rule gives about 29,000 (COMPUTED).
   The build's own draw budget does know it.
2. **The clipped test in `hedgerow.py` reads one row's words.** It should take "clipped" from any covering row, or from
   the hedge's class.
3. **No build check that a material listed in a pbr group is on IBL** (`veg_hedge`).

## 4. Performance (COMPUTED from the logs and the backup; the game unmeasured)

| Measure | 0.31.0 | 0.32.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,244,558 tris / 893 objects | **1,296,002 / 911** | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.005 M / 1.117 M / 1.189 M | 1.043 M / 1.156 M / 1.246 M | — |
| Lap triangles | 15,189,765 (14,877 meshes) | **21,756,207 (21,144 meshes)** | — |
| Textures | 1,710.7 MB, 531 DDS | **2,186.4 MB, 680 DDS** | 3 GB per view |
| Collision | 1,331,432 tris, 3,158 objects | 1,417,376 tris, 3,165 objects | — |
| Crowds / Parked | 134,400 / 280,394 | **3,246,312 / 1,335,639** | — |
| Walls / Trees / TreesNear | 2,298,408 / 2,316,472 / 1,176,868 | 3,011,434 / 2,699,794 / 1,044,380 | — |
| NearTufts (new) | — | 1,308,926 (153,017 tufts) | — |

**Per view (worst view +51,444 triangles, +18 objects).** The new content is near-field and short-ranged (NearTufts
45 m, the 3D bodies about 70-80 m, wall LOD0 250 m), so it barely moves the 2,000 m worst view. Near the road it
adds more: Walls LOD0 went from 26,000-53,000 to 25,000-104,000 triangles per view (the coping and moss), Crowds
LOD0 adds 10,000-40,000 at the busy places (1.1).

**Alpha (fill rate) per view**, `tools/alpha_cost.py` on both backups, the rig's three 1,920 x 1,080 screens, in
screens of overdraw (COMPUTED; Crowds triangles there are overstated, see 3):

| Station | 0.31.0 | 0.32.0 | of which Trees + TreesNear | NearTufts |
| --- | --- | --- | --- | --- |
| 0 (start) | 2.87 | 2.48 | 2.47 | 0.00 |
| 220 Park Avenue | 4.27 | 4.22 | 3.91 | 0.07 |
| 700 Bray Hill | 1.87 | 1.97 | 1.48 | 0.20 |
| 2,000 Quarterbridge approach | 16.34 | 14.71 | 14.65 | 0.00 |
| 2,700 Braddan | 11.49 | 10.93 | 10.91 | 0.00 |
| 4,190 Union Mills | 5.55 | 4.94 | 4.93 | 0.00 |
| 10,640 Greeba Bridge | 5.44 | 5.57 | 4.96 | 0.18 |
| 14,500 Black Dub | 12.18 | 12.31 | 11.62 | 0.20 |
| 19,100 Handley's | 5.74 | 5.70 | 5.17 | 0.08 |
| 28,000 Ballaugh | 8.22 | 8.87 | 5.95 | 0.70 |
| 32,500 Ginger Hall | 8.20 | 8.10 | 7.43 | 0.25 |
| 38,140 Parliament Square | 0.96 | 0.99 | 0.95 | 0.00 |
| 56,500 Brandish | 1.47 | 2.36 | 0.06 | 0.50 |
| 59,400 | 9.80 | 10.20 | 8.57 | 0.57 |
| 60,400 Grandstand | 2.78 | 2.54 | 2.47 | 0.00 |

- **Tree form v2 lowered the trees' alpha by 1-10 %; the hedgerow plants add 0-0.7 screens.** Net, alpha is flat
  against 0.31.0 except Brandish (+0.9: the plants and the moor kinds there) and Ballaugh (+0.65).
- **The real fps risk is the trees, not this build's additions:** 14.7 screens of cut-out overdraw at 2,000 m,
  12.3 at Black Dub, 10.9 at Braddan, 10.2 at 59,400. At 5,760 x 1,080 (6.2 M pixels) that is up to about 90 M
  alpha-tested fragments a frame before occlusion, all now on the IBL shader (ESTIMATED: on an RTX 3080 the IBL
  foliage pass with shadows at 60 Hz is where the frame time goes; early depth cannot reject cut-out pixels).
- **Memory and export (ESTIMATED):** the lap grew by 6.6 M triangles (+43 %), most of it 3D bodies and bikes held in
  memory the whole session (about 150-250 MB of vertex buffers on top of 2.19 GB of textures, within the 10 GB of the
  rigs' cards). The Blender export (about 85 min for 0.29.0) may take about 2 h. Load time is not critical (CLAUDE.md).
- **Textures +476 MB:** 410 MB are 149 new IBL maps (`smc_*_Alb`, `_Ova`, `_Mr`), of which `smc_stone_wall_Alb` and
  `smc_wall_moor_Alb` are 8,192 px BC3 sRGB (85 MB each) and six more are 4,096 px (21 MB each); the legacy maps stay
  in the build for `windows/ibl_switch.py --legacy`. If the game keeps both sets resident (the GMTs reference the legacy
  maps), about 0.4 GB of the 2.19 GB is the price of the switch (ESTIMATED; measure VRAM in the lighting test). Opaque
  `_Alb` maps in BC1 sRGB would halve the 410 MB (textures.py names the option `bc1_srgb`).
- **Frame rate has still not been measured since v12.** 0.32.0 stacks IBL on every scenery group, 3D bodies, hedgerow
  plants and tree form v2 on top. Chris's fps run on the export is the first measure of all of it; `docs/fps-run.md`
  and the per-feature switches are ready.

## 5. Cards for Chris

1. **Hedgerow plants on clipped hedges.** Clipped and trimmed hedges (Kirk Michael, Sulby, the Grandstand, Cronk y
   Voddy) now carry ferns, foxgloves and campion as if wild. Options: **treat a hedge as clipped when any covering film
   row says so, and give a clipped hedge's bank face and foot the clipped rates too (recommended: the films are the
   primary source; fewer cards, so cheaper)**; keep the plants as built until the drive.
2. **Edge coping.** Stones on edge on 60 % of rough wall tops read as battlements. Options: **only where a film note or
   frame shows it, thinner and tighter (recommended)**; keep the rule share and only make the stones thinner; off.

## 6. Places rendered for this review

- **7,280 Crosby** (full, `--only Trees`, `--hide TreeDapple,TreeShadow`): findings 1.3 and 1.4.
- **49,450 Bungalow:** right. The footbridge, the station building and the tram line on the left; the bank on the right
  lined with spectators, vans and caravans as the 2023 frame at 1025 s; the yellow tram-crossing boards.
- **1,900 Quarterbridge approach:** the house with its flags, the red sheet, the rubble wall on the right with people
  on its top. A figure on the wall top reads tan with a blue band (a shirtless man, ESTIMATED).
- **Not finished when this was written:** 700, 3,900, 14,480, 28,000 and 57,560 (in the scratchpad as they finish), and
  the main session's places 09-40 and the corner set.

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60 fps on the
Sim Centre's RTX 3080 rigs (three 60 Hz projectors at 5,760 x 1,080). Ranked by how far each holds the course back.

Not listed, because staging-0.33 (merged into grip-and-events) already does them: the review-v0.31.0 plan (floor and
cap, film-empty cells, rough-verge sward, chairs, Handley's, St Ninian's, Braddan, colours, heights), edge faces v2,
Mountain cut-bank faces, film hedge heights, the film-class build guard, landmark passes C-E and the e64bdc6 fixes.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate unproven; four builds' content never loaded** | No fps since v12. 0.32.0 adds IBL on all scenery, 3D bodies and plants; trees carry 10-15 screens of alpha overdraw at the worst places | 4 |
| 2 | **Hedgerow plants on clipped hedges** | Clipped and trimmed hedges dressed as wild flowering banks; cards read as pasted stickers; dark sprigs on hedge tops against the sky | 1.2 |
| 3 | **Wall coping and moss** | Upright stones on 60 % of rough tops read as battlements; moss as bright cubes; coping where the film shows render (Crosby) | 1.3 |
| 4 | **Light: IBL on scenery untested** | Verges, crowns, bales and kerbs all change shader; plants stay legacy; crown white squares and olive "black" bales seen offline | 1.4, 3 |
| 5 | **People close up** | Square limbs and flat faces under 8 m; a few placement faults (sunk at a hedge top, a crowd on the pit apron) | 1.1 |
| 6 | **Landmark finish** | Ginger Hall footprint over the kerb hoarding; Sulby Glen Hotel's front unconfirmed; Creg colours cool | 1.5 |
| 7 | **Film-check regressions left** | 32,220 R barrier on the grass wedge; 32,490 R; 2,760 R parapet height | 1.6 |
| 8 | **Rendered walls brown** | White garden walls drawn tan-brown (Glen Vine 6,150 R, Ginger Hall) | 1.7 |
| 9 | **Tooling** | alpha_cost and view_budget blind to the Crowds LOD; no check that a pbr-group material is on IBL; clipped from one row | 3 |
| 10 | **Shader state, road feel, AI, package** | Carried: Ballaugh -2.72 g (27,497); mist and dusk untested; `.aiw`; ModMgr | review-v0.26.0 |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris + main session | **First load and fps** | When Chris is ready: export the newest good build (0.33.0 if it is built clean, else 0.32.0), run `docs/lighting-test.md` and `docs/fps-run.md` at Full and High at the start, Bray Hill 700, Quarterbridge 2,000, Braddan 2,700, Black Dub 14,500, Ballaugh 28,000, Brandish 56,500 and 59,400; switch off one at a time `near_tufts`, `life3d`, scenery IBL foliage, then TreesNear density where a km is under 60 | Clean load; fps by km in a findings section; VRAM noted; the switch that buys the most fps named | S | none |
| 2 | Main session | **Clipped hedges stay clipped** | In `hedgerow._Rates`, clipped if any covering row (either film) or the value class says clipped, trimmed or garden hedge; apply the clipped rates to the bank-face and foot plants under a clipped hedge; cap the top sprigs' height above the hedge's drawn top (no card more than 0.15 m above it on a clipped hedge); halve the card contrast against the hedge face (tint toward the face colour) | Renders at 16,800 L, 22,960 L, 30,900 R, 60,560 R show a smooth clipped hedge as the frames (358, 479.8, 625.9, 1265.6 s); NearTufts triangles fall | S | lowers |
| 3 | Main session | **Edge coping only where seen, and thinner** | `detail_v2.edge_coping`: share_of_rough 0 (film notes and frames only); stones 0.04-0.08 m thick, 0.10-0.18 m proud, 1 cm apart, tops ragged within 3 cm; moss as a vertex tint on the coping, not separate green stones; Crosby 7,300-7,345 R a white rendered wall with a flat coping and capped piers (161.3 s) | `r_07280`, `r_10640`, `r_15400`: no merlons; Crosby against 161.3 s | S | lowers |
| 4 | Main session | **Lighting checks the renders cannot make** | In the lighting test, look at: hedgerow plants against hedge faces (legacy against IBL); black bales and kerbs; crowns for white squares; verge sparkle. Fix by putting `veg_hedge` on IBL with VERTEXCOLOR (its own `vertex_colour: true`) if it reads lighter or darker than the face; set `bale_black_wrap` and the kerb blacks' albedo and metal/rough so they stay black | Each of the four noted in the lighting findings with a verdict | S | none |
| 5 | Main session | **Crown white squares** | The Trees kind draws them (`r_07280_trees`). Check crown v2's gap-window cells in `veg_crowns` (alpha 0 there, colour dilated from the leaves, not pale); render once with `--legacy-scenery` to rule the IBL specular in or out, and if it is specular lower `veg_crowns` Specular and Metallic; find the flat tan rectangle in the same crown | `05_crosby_coop`, `r_07280`: no white squares, no flat card | S | none |
| 6 | Main session | **Regressions left** | 32,220 R: start the Sulby Bridge boards at the frame's 32,240 and keep the grass wedge open; 32,490 R: set the Ginger Hall footprint's road face behind the hoarding line (the frame at 657.2 s: boards at the kerb, pavement, then the front); 2,760 R: check the Braddan parapet height after 7963f2b | `regressions.csv` empty at those places; 2,760 R within 0.6 m | S | none |
| 7 | Main session | **Rendered walls white** | Find why `wall_house` walls draw tan-brown (tint, vertex colour or the house-colour draw); give a roadside rendered wall the colour of its note ("white garden wall") | Glen Vine 6,150 R and Ginger Hall white in renders | S | none |
| 8 | Main session | **People: placement and form** | Drop spectators from the pit apron where the frames show it empty (60,540-60,580 L); seat the hedge-top people on the bank's own height (60,600 R); give the bodies tapered limbs and a rounded torso within 500 triangles | `r_60560`: no figure cut at the waist; under 500 tris a body | S-M | small |
| 9 | Main session | **Tools know the Crowds LOD** | `alpha_cost.py` and `view_budget.py` read `life3d.lod_kinds` (or the build's `.scn`) for two-level kinds; add a build check that every material listed in a pbr group is on IBL or listed as legacy on purpose | alpha_cost at station 0: Crowds about 29,000 triangles | S | none |
| 10 | Main session | **Sulby Glen Hotel and Glen Helen Inn, close** | Render 30,880 L and 15,430 L against 625.9 s and 327.0 s; fix the front (bays, pilasters, balcony; the long white front with a black plinth) if they do not read | Both read as the frames from 20-40 m | S | none |
| 11 | Main session | **IBL albedo format** | Write opaque `_Alb` maps as BC1 sRGB (`bc1_srgb`) once the lighting test passes, after a load test of one map (BC1 sRGB loaded in 0.19.1, `smc_water_Alb`) | Textures down about 200 MB; no load fault | S | lowers memory |

**Order:**
- Item 1 decides every cost and is the first load of four builds' content; nothing above it matters more.
- Items 2 and 3 are the largest look regressions of this build, both small, both lower the cost; do them before the
  export if the export waits.
- Items 4 and 5 hang on the lighting test.
- Items 6-11 are small and local.
