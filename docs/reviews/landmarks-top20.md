# The 20 most iconic places on the Mountain Course: how close is 0.23.0? (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus; read-only; this file is its only repo output). Chris asked: "Review the
top 20 most iconic landmarks on the course (ranked by a building, popularity of corner, scenery etc). Do a thorough
review of our modelling of these corners, and suggest any improvements."

Nothing was built, exported or installed. ModDev, `build/lap`, `out/backup` and the game were not touched.

**What was used:**
- **The build:** `out/backup/build_lap_v0.23.0` (the installed build): `buildings.csv`, `signs.csv`, `centreline.csv`.
- **The film check:** `out/film_check/v0.23.0` (`accuracy.csv`, `accuracy_buildings_missing.csv`, sheets).
- **The data:** `config/landmarks.yaml`, `config/hoardings.yaml`, `config/signs.yaml`, `pipeline/adverts.py`,
  `pipeline/signs.py`, and `data/roadside_survey.csv`, `road_paint_survey.csv` and `road_markings.csv`.
- **Earlier work:** `docs/model-makeovers.md` and `docs/reviews/review-v0.23.0.md`.
- **What 0.24.0 changes:** `out/logs/CHANGES_v0.24.0.md`, so nothing it already does is recommended again.

**Renders:**
- **New for this review:** 44 offline renders of 0.23.0, made with `tools/render_offline.py <backup> <station>
  <png> --res 1600x900`, one at a time, at the stations where 2023 film frames were cut.
  - Renders: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarks/r/r_NNNNN.png`.
  - Film-and-render pairs: `.../landmarks/p_*.jpg`.
  - Film grids: `.../landmarks/g*.jpg`.
  - None of these are committed. Some show partner boards.
- **Earlier renders, also looked at:** `out/renders_0.23.0_corners/18_creg_ny_baa.jpg` and
  `out/film_check/v0.23.0/sheet_01.jpg`.

**Film frames** were cut with `tools/film_survey.py frame <film> <station> --grab` into the scratchpad
(`.../landmarks/f23`, `.../landmarks/f25`). The film time of every frame is given in each section.
- The 2023 onboard (`work/video_2023`) is a chase-camera lap in race week. The camera follows the rider at about
  2 m height, with a very wide lens.
- The Harrison 2025 race onboard (`work/video_harrison`) was used to check Ballaugh, Ginger Hall, Kate's Cottage and
  Braddan.

**Words:**
- **SEEN:** in a film frame, a render, or a file of the build or data.
- **ESTIMATED:** my judgement.
- **Grades** run from 0 to 5 against the film:
  - 5: a regular could not tell the place from the film;
  - 3: recognised at once, with clear errors;
  - 1: wrong or broken.

**Caveats:**
- **The offline render is not the game.** It has no IBL and no fog, and it grades saturation ×1.5. So colour
  judgements are marked "render" and need an in-game capture to confirm.
- **The renders sit about 20-30 m ahead of the film frames.** The film frames, labelled by station through the
  survey alignment, show places about 20-30 m later than the build stations (ESTIMATED from the Glen Helen Hotel, the
  Railway Inn and Creg-ny-Baa). Part of this is the chase camera riding behind the bike; part is alignment. Where it
  matters, the comparison uses a render about 25 m earlier.

**Sources credited:**
- OpenStreetMap (ODbL), through the build's `buildings.csv`.
- The two onboard films named above.
- For the ranking: Wikipedia, "List of named corners of the Snaefell Mountain Course"
  (https://en.wikipedia.org/wiki/List_of_named_corners_of_the_Snaefell_Mountain_Course) and "Isle of Man TT Mountain
  Course" (https://en.wikipedia.org/wiki/Isle_of_Man_TT_Mountain_Course); Monster Energy's "TT circuit guide"
  (https://www.monsterenergy.com/en-us/2-wheel/tt-circuit-guide-200-corners-at-200mph/); the Steam Packet "Isle of Man
  TT course explained" (https://www.steam-packet.com/blog/isle-of-man-tt-course-explained).
- The rest of the ranking is ESTIMATED: general knowledge of TV coverage, photographers' spots and the places named
  in the project's own docs.

---

## 1. The ranked list

Each place is weighed on four things:
- how famous it is with riders and fans;
- whether it has a landmark building;
- its scenery;
- how often it appears in coverage (TV cameras, photographs, onboard highlight reels).

| # | Place | Station (m) | Why it ranks here | Grade 0.23.0 |
| --- | --- | --- | --- | --- |
| 1 | Grandstand, start-finish and pit lane, Glencrutchery Road | 60,450-60,800 / 0-120 | Start, finish and pits of every race; tower and pit wall in every broadcast | **3.0** |
| 2 | Bray Hill | 450-1,150 | The first plunge, flat out between houses; the most-shown piece of road racing | **2.0** |
| 3 | Ballaugh Bridge and the Raven | 27,420-27,600 | The jump; the Raven, the railings, the terrace; on every highlight reel | **3.0** |
| 4 | Creg-ny-Baa | 55,300-55,520 | The pub, the braking zone, the crowd and the TV camera tower | **3.5** |
| 5 | The Bungalow | 49,450-49,760 | Tram crossing, Monster footbridge, Joey Dunlop statue, the Mountain's crowd | **3.0** |
| 6 | Ramsey Hairpin | 39,250-39,400 | The slowest corner; wooded; every photographer's frame | **2.0** |
| 7 | Quarterbridge | 1,850-2,050 | First right-hander; the Quarterbridge pub with OKELL'S on its gable | **3.0** |
| 8 | Kate's Cottage | 54,500-54,650 | White cottage at the top of the flat-out descent to Creg | **1.5** |
| 9 | Ginger Hall | 32,450-32,600 | The hotel on the outside of the left-hander; Carole Nash boards | **2.5** |
| 10 | Parliament Square, Ramsey | 38,050-38,250 | Town square, the Swan, the Town Hall, big crowds | **2.5** |
| 11 | Governor's Bridge and the dip | 59,800-60,000 | The last corner, under the trees | **1.5** |
| 12 | Sulby Bridge (and the straight) | 32,150-32,300 | The fastest straight ends in a hard right over the bridge | **3.0** |
| 13 | Glen Helen (hotel and Sarah's) | 15,350-15,550 | The Glen Helen Hotel at the kerb, the wooded glen | **2.5** |
| 14 | Ballacraine | 12,150-12,350 | The lilac former hotel at the right-hander | **3.5** |
| 15 | Braddan Bridge | 2,550-2,750 | Church grounds crowd, Jubilee Oak, Joey Dunlop Foundation | **2.5** |
| 16 | Windy Corner | 52,100-52,350 | The windy right-hander with the view down to the sea | **2.0** |
| 17 | The Gooseneck | 40,880-41,050 | Climb onto the Mountain, crowd on the wall | **2.0** |
| 18 | Union Mills | 3,950-4,150 | The Railway Inn; also the Sim Centre's home village | **2.5** |
| 19 | Kirk Michael | 22,850-23,300 | Village street at speed; the Old Courthouse and the Mitre | **3.5** |
| 20 | The Verandah | 47,400-48,000 | The sweeping Mountain bends above the sea | **3.0** |

**The average is 2.6.** The best are Ballacraine, Creg-ny-Baa and Kirk Michael, where a landmark was rebuilt from
photographs. The worst are Kate's Cottage and Governor's Bridge, which have data errors, and Bray Hill, where the
house forms are wrong.

**Near misses:**
- Hillberry;
- Guthrie's Memorial (its air-fence misread is being worked);
- Signpost Corner;
- Barregarrow;
- Rhencullen;
- Ballagarey;
- Crosby;
- Greeba Castle;
- Cronk-y-Voddy;
- Quarry Bends;
- Joey's.

---

## 2. Each place against the film

Each section gives the stations, the film times, the renders, the grade, what is right and what is wrong.
- All film times are from the 2023 onboard unless marked 2025.
- Renders are in `.../landmarks/r/` and pairs in `.../landmarks/p_*.jpg`; `...` stands for
  `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad`.

### 1. Grandstand and start-finish (grade 3.0)

**Where:**
- Stations: 60,550, 60,650, 60,700 and 30.
- Film: 1264.5, 1265.6 and 1266.2 s, and 13.6 s.
- Renders: `r_60550`, `r_60700`, `r_00030`; pairs `p_gs.jpg`, `p_o.jpg`, `p_l.jpg`.

**Right (SEEN):**
- On the run in, the tower reads as the real one:
  - the stepped brick shaft, the glazed box and the lattice mast stand ahead on the left (`r_60550`);
  - this is the product of the 13 Dec rebuild.
- The pit wall is right:
  - white steel pit gantries and the advertising-board wall on the left;
  - the black timekeepers' cabin on the right;
  - the 2020 scoreboard correctly left out (config/track.yaml).
- The trees along Glencrutchery Road on the right, and the clipped hedge, are right.

**Wrong:**
- **The left side of the run-in, 60,450-60,620 L.**
  - The film (1264.5 s) shows the open paddock side: a low white wall and fence, white hospitality marquees and tents.
  - The build has a tall grey stone wall, about 2.5-3 m, with people on the verge.
  - The film check flags 60,520-60,580 L as wrong or missing (SEEN `accuracy.csv`).
- **The start straight on the left, 30-120 L.**
  - The film (13.6 s) shows the low stone wall with blue lamp posts, railings and scaffold spectator stands full of
    people behind it.
  - The build shows a plain concrete wall and no stands.
  - The film check has 50-80 L as "missing wall".
  - A brown box about 3 m high with a chequered sign on a pole stands on the left at about 40-50 m. No film shows it
    (ESTIMATED: a start-light or cabin entry misplaced).
- **The centre line at the start.** The film shows a double line, solid with broken. The render at 30 m shows a single
  broken line. This is not changed here (road paint rule); it is for the paint survey to confirm.
- **Board brands** are the house mix. The film has Monster Energy on the pit wall and RST on the timekeepers' side.

### 2. Bray Hill (grade 2.0)

**Where:**
- Stations: 700, 900, 1,050 and 1,150.
- Film: 26.8, 30.2, 33.0 and 34.9 s.
- Renders: `r_00700`, `r_00900`; pairs `p_r.jpg`, `p_bray.jpg`.

**Right (SEEN):**
- The fall of the road and the dip at 1,000 m are right (build centreline: 54 m at 700, 28 m at 1,000).
- Houses stand on both sides at the right set-backs; the film check edges agree at 96 %.
- The St Ninian's school and church entries are good.

**Wrong:** the houses read as the wrong era.
- **The film shows 1920s-30s suburbia:**
  - semis and bungalows with big two-storey bay windows, white frames and leaded top lights;
  - hipped roofs in brown and terracotta concrete tile;
  - pebble-dash and brick;
  - low brick-pier walls with white caps, gardens and clipped hedges;
  - mock-Tudor gables (900 m right, 1,061 m right).
- **The build shows flat-fronted two- to three-storey terraced and village houses:**
  - grey-green roofs, no bays, red panels (`r_00700`);
  - at 900 L a three-storey cream block with sashes stands where the film has a bungalow.
- **The data already says what the film shows.** `house_types.csv` rows 680-1,070 read "pebble-dash/brick semis, tile
  roofs, bay windows" and "white/cream bungalows". So the generator drops the bays and turns "tile roofs" into
  `tile_grey`.
- **Crowd:** the 2023 film has almost nobody on Bray Hill. The render has dense crowds behind yellow barriers on both
  sides. 0.24.0's film-driven crowds should take most of this away, so it is not re-planned here.

### 3. Ballaugh Bridge and the Raven (grade 3.0)

**Where:**
- Stations: 27,420, 27,490, 27,510, 27,530 and 27,560.
- Film: 561.6, 564.0, 565.0, 565.7 and 566.7 s; 2025 at 460.9 s.
- Renders: `r_27490`, `r_27530`; pairs `p_ballaugh.jpg`, `p_i.jpg`.

**Right (SEEN):**
- The hump and the white railings on the low wall, on the left.
- The Raven's gable faces the landing with THE RAVEN in black.
- The long white two-storey terrace on the left after the bridge, with porches and stacks.
- The overhead wires and the big tree on the right.

**Wrong:**
- **The villa opposite the Raven is lime green** (`r_27490`: a saturated green three-storey block). The film
  (565.0 s) and the 2025 onboard (460.9 s) show a **white or cream** three-storey Victorian villa. Only its fascias and
  trim are a pale grey-green. It has canted bay windows and an England flag.
  - `config/landmarks.yaml` gives it `wall: pastel_green`. The note "pale green and cream" was taken as the wall.
  - It is the biggest single colour error at one of the three most photographed places.
- **The Raven is too buff in the render.** The film shows a pale grey-white roughcast with black lettering. The build
  uses `render_cream` (render; check in the game).
- **The boards:** both films (2023 and 2025) show Metzeler blue banners on the barrier and the Raven's foot. The build
  has the house brands. See improvement 4.
- **The jump itself** (-2.72 g at 27,497) is unverified, as review-v0.23.0 says. It is not re-planned here.

### 4. Creg-ny-Baa (grade 3.5)

**Where:**
- Stations: 55,300, 55,420, 55,460 and 55,500.
- Film: 1141.1, 1144.6, 1146.3 and 1147.8 s.
- Renders: `r_55300`, `r_55420`, `r_55500`, and `out/renders_0.23.0_corners/18_creg_ny_baa.jpg`; pair `p_l.jpg`.

**Right (SEEN):**
- The pub's three-part front:
  - the gabled wings, CREG-NY-BAA / THE DINING ROOM in serif capitals;
  - the colonnade, the cream walls and the black plinth.
- The race box with its green roof.
- The scaffold stand after the pub.
- The order stand, race box, pub matches the film to about 20 m.
- The sea is in view.

**Wrong:**
- **The approach, right side, 55,250-55,330.** The film shows a white sentry box with a door, small white posts and a
  green gorse and shrub verge at road level. The build has a bare grey-sandy cut bank about 2 m high, with dark tufts.
- **The approach, left side.** The film shows a mesh spectator fence on a grassy bank with a few people and two
  flags. The 0.23.0 render has a dense, flag-waving crowd (`18_creg_ny_baa`). 0.24.0's crowd caps should fix this.
- **Boards:** the film shows the big Monster Energy boards on the bank on the right after the pub (55,460) and Monster
  boards along the stand. The build has house brands.

### 5. The Bungalow (grade 3.0)

**Where:**
- Stations: 49,500, 49,580, 49,650, 49,700 and 49,760.
- Film: 1025.2, 1027.6, 1029.5, 1030.4 and 1031.5 s.
- Renders: `r_49500`, `r_49650`; pairs `p_bung_hair.jpg`, `p_o.jpg`.

**Right (SEEN):**
- The footbridge's form, with the black Monster banner and the in-line stairs.
- The hill's shape.
- The green tram poles near the road.
- The fences.
- The road layout and the crossing paint come from `road_paint_survey.csv`.

**Wrong:**
- **The ground colour is tan.** The film's ground is olive-green and khaki. This is known (review-v0.23.0 item 8).
- **On the right after the crossing,** blue sheeted blocks stand on the verge. The film shows grass, parked vans and
  the paddock.
- **Already handled:** 0.24.0 replaces the tape with posts and wire and adds the gravel strip, which matches the film
  at 49,500 (loose grey stone strip, spectators seated on the bank).

### 6. Ramsey Hairpin (grade 2.0)

**Where:**
- Stations: 39,280, 39,300 and 39,340.
- Film: 808.2, 809.0 and 811.4 s.
- Renders: `r_39280`, `r_39340`; pairs `p_bung_hair.jpg`, `p_a.jpg`, `p_p.jpg`.

**Right (SEEN):**
- Wooded on both sides.
- Banks on the left and boards on the outside.

**Wrong:**
- **The trees.** The film shows a dense broadleaf canopy down to the ground: ivy, ferns and a clipped hedge on the
  right with bungalow roofs behind it, and the view to North Barrule over the hedge. The build has a "pole forest":
  - tall bare grey trunks;
  - high, flat-lit crowns;
  - a big flat card overhead (`r_39280`, top right);
  - no understorey;
  - the hill view and the bungalows on the right are hidden.
- **The inside bank at the apex** is a flat, pale, lit slab (`r_39340`).
- **The painted kerb.** The film shows a raised black-and-white painted kerb all round the outside (39,095-39,350 R in
  `road_paint_survey.csv`). The render shows a plain white edge.
- **Boards:** the film shows Milwaukee red boards round the outside; the build has white and black house boards.

### 7. Quarterbridge (grade 3.0)

**Where:**
- Stations: 1,900, 1,940 and 1,970.
- Film: 52.6, 54.75 and 57.1 s, plus frames cut by time at 55.8 and 56.3 s. **The film is edited here:** 54.75 s shows
  the exit, and 55.8 s shows the approach again, so the station mapping jumps.
- Renders: `r_01940`, `r_01970`, and `out/film_check/v0.23.0/sheet_01.jpg`; pairs `p_q.jpg`, `p_b.jpg`.

**Right (SEEN):**
- The pub's east gable faces the approach, with OKELL'S / FINE ALES in serif capitals.
- The white lodge on the exit.
- The roundabout island paint.
- The low stone wall and kerb on the right.
- The red air fences and boards round the outside.

**Wrong:**
- **The pub is too yellow.** The film (55.8-56.3 s) shows a pale cream to off-white gable with dark lettering. The
  render shows a strong ochre (`render_buff`), and at 1,940 it reads as mustard (render; check in the game).
- **The boards:** the film shows Motul red boards round the whole junction. The build uses house brands on a red
  air-fence base, so the colour is right but the print is not.
- **A film-typed "pub" spills over** onto two buildings 38-44 m back on the left at 1,932 and 1,941 L, from
  Harrison 47.0 s (`buildings.csv`). They are hidden behind the pub (ESTIMATED low visibility).

### 8. Kate's Cottage (grade 1.5)

**Where:**
- Stations: 54,400, 54,500, 54,540, 54,570, 54,600, 54,630 and 54,660.
- Film: 1122.9, 1125.5, 1126.4, 1127.1, 1127.7, 1128.4 and 1129.0 s; 2025 at 930.1 s.
- Renders: `r_54540`, `r_54570`, `r_54280`; pairs `p_n.jpg`, `p_i.jpg`, `p_d.jpg`.

**Right (SEEN):**
- The cottage is white with its gable to the descent.
- The dry-stone walls on the approach.
- The cutting on the left.

**Wrong: two white buildings stand where the films show one.**
- **What the films show** (2023 at 1126.4 and 1127.1 s; 2025 at 930.1 s): one plain two-storey white cottage, gable
  end at the road edge, an iron field gate beside it, stacks on the ridge, a dry-stone wall leading up to it on the
  right, and a blue keep-left sign on the left.
- **What the build has** (`r_54540`, `r_54570`; SEEN):
  - **a full generic pub** at 54,561 R (`buildings.csv`, kind `pub`, 144 m2, 2.0 m from the edge) with a dark fascia
    band and a red hanging sign, right on the road;
  - a separate grey rendered wall slab, about 2.5 m;
  - Kate's Cottage itself about 50 m on, at 54,614 R.
- **Where the phantom comes from:** `data/roadside_survey.csv` row 54,532-54,590 R reads "building, pub, white rendered
  building gable at road edge (Creg-ny-Baa pub)". The 2023 surveyor named the cottage after the white pub seen far
  below.
- **Where the grey slab comes from:** the edge row 54,567-54,585 R "rendered_wall, white rendered gable and wall with
  gate". The cottage's own gable was drawn as a separate grey wall.
- **Not yet settled:** whether the map footprint (54,614) or the film position (about 54,545-54,560, after the
  camera-lag correction) is the true station. A survey anchor at Keppel Gate would settle it (ESTIMATED: the OSM
  footprint is the more reliable).
- **Why the checks missed it:** the film check scores this run 100 % (edges agree). It does not look for duplicate
  landmarks.

### 9. Ginger Hall (grade 2.5)

**Where:**
- Stations: 32,450, 32,500, 32,530 and 32,570.
- Film: 655.2, 657.2, 658.2 and 659.3 s; 2025 at 536.9 s.
- Renders: `r_32500`, `r_32530`; pairs `p_b.jpg`, `p_k.jpg`.

**Right (SEEN):**
- A white two-storey hotel on the outside of the left-hander, with its name in black and a black plinth.
- Blue boards at its foot.
- White tubular railings on the left after the bend.

**Wrong:**
- **On the approach (32,530) the hotel is hidden behind trees.** The film shows it standing clear against the sky:
  - white walls and two tall white stacks;
  - a blue sheeted fence along its front;
  - a Carole Nash banner along the left.
- **Close up (657.2 s) the front is a plain white box with a text band.** The film shows the character:
  - black arched hood moulds over round-headed ground-floor windows;
  - "Ginger Hall Hotel" in **blackletter**;
  - a canted corner;
  - drinkers at the door.
  - landmarks.yaml already lists these as not modelled.
- **Signs and barrels:** a "Ballaugh (B8)" direction flag and a blue barrel on the left verge. The flag goes in 0.24.0.

### 10. Parliament Square, Ramsey (grade 2.5)

**Where:**
- Stations: 38,100, 38,130 and 38,160.
- Film: 773.9, 775.3 and 776.4 s.
- Renders: `r_38130`, `r_38160`; pairs `p_m.jpg`, `p_c.jpg`.

**Right (SEEN):**
- The low white wall round the Swan's corner, with spectators over it.
- Yellow lines.
- The filling-station canopy.
- The Freemasons Hall entry.

**Wrong:**
- **The backdrop across the square** (775.3 s). The film shows the Town Hall's long, curving, cream three-storey
  front: a banded ground floor, a mansard with dormers and blue frames, and cream and white Georgian frontages either
  side. The build shows a row of separate pastel houses (pink, blue, yellow, cream) and a grey stone block.
- **The Central** (left, 38,111) reads as dark grey rubble stone. The photographs and the film show grey-beige smooth
  render with cream dressings (render).
- **The Swan:** the film shows THE SWAN on a cream board over the corner. The build has the white wall, but the
  board's lettering is not seen in the render (ESTIMATED: it is out of shot; check).
- **The real direction sign** at 38,100 L (film 773.9 s: Town centre, Andreas and North A9, Douglas and South A18,
  Grove Museum, Police Station) is one of the 12 the audit records; it waits for Chris's photographs, so it is not
  re-planned.

### 11. Governor's Bridge and the dip (grade 1.5)

**Where:**
- Stations: 59,830, 59,880 and 59,920.
- Film: 1239.3, 1244.2 and 1247.3 s.
- Renders: `r_59880`, `r_59920`; pairs `p_c.jpg`, `p_p.jpg`.

**Right (SEEN):**
- A tree-lined dip.
- A clipped ivy bank on the inside at 59,920.

**Wrong:**
- **The sides do not match** (59,880).
  - The film: blue Arai boards on the **left** in front of dense foliage; on the **right** a steep grass bank rising to
    a dry-stone wall with trees above.
  - The build: a tall rough stone wall about 2.5-3 m on the **left** behind the boards; on the right, open woodland
    floor with low walls.
  - The film check: 59,840-59,860 R wrong (hedge in the film, barrier and blocks in the build).
- **The trees are a "pole forest":** bare grey trunks to 8-10 m and no understorey. The film shows leafy canopy down to
  the road.
- **Boards:** the film has Arai blue all through. The build has white Honda and black house boards.
- **This is Chris's "looks completely broken"** (findings, 13 Dec, note 10). The card "Governor's island and corner
  boards" is still open (review-v0.20.0 item 8). This review adds the side swap as evidence.

### 12. Sulby Bridge (grade 3.0)

**Where:**
- Stations: 32,180 and 32,240.
- Film: 646.6 and 649.3 s.
- Render: `r_32240`; pair `p_d.jpg`.

**Right (SEEN):**
- The red air fence on the outside of the right-hander over the bridge.
- The stone pier and wall on the right.
- Trees on the left.
- A grass verge.

**Wrong:**
- **The kerb:** the film shows a raised black-and-white painted kerb on the inside (right). The render shows flat white
  dashes on the tarmac (the data row 32,225-32,253 R gives colour "white").
- **Boards:** the film shows RL360 red boards (the build's air fence is the right colour without the print).
- **Crowd:** a dense crowd on the right verge; the film has a few people sitting on the grass bank before the bridge.
  0.24.0 caps crowds.

### 13. Glen Helen (grade 2.5)

**Where:**
- Stations: 15,400, 15,440, 15,450 and 15,480.
- Film: 324.5, 325.8, 326.2 and 327.3 s.
- Renders: `r_15450`, `r_15480`; pairs `p_e.jpg`, `p_j.jpg`.

**Right (SEEN):**
- The Glen Helen Hotel stands hard on the left edge, long and cream.
- Yellow barriers, a stone wall and parked cars on the right.
- A steep wooded hillside.

**Wrong:**
- **The hotel's foot.** The film shows a black timber fence along it, black window surrounds, a white door and arched
  first-floor windows. The build has plain cream walls with a flat edge-on green shrub card standing against the wall
  (`r_15450`).
- **Two white blocks** about 1.5 m high stand on the right verge at about 15,470-15,480 R. The film shows nothing
  white there (bins, yellow barriers, a white van further on). Cause not found (ESTIMATED: a race-day or padded-post
  item; compare the Crosby white boxes of review-v0.23.0 item 11).
- **The woods.** The film shows a thick broadleaf and conifer hillside; the build has tall trunks with high crowns, as
  at Ramsey (far-woodland slabs at Glen Helen are being worked, so this is the near trees only).

### 14. Ballacraine (grade 3.5)

**Where:**
- Stations: 12,180, 12,220, 12,250 and 12,300.
- Film: 246.1, 247.3, 248.8 and 251.2 s.
- Renders: `r_12220`, `r_12250`; pairs `p_e.jpg`, `p_q.jpg`.

**Right (SEEN):**
- The former hotel on the outside of the right-hander: two tall storeys, pale lilac-white, three bays of sashes, the
  cornice, black railings.
- The white cottages on the right before it.
- The stone house on the left.
- The traffic lights.

**Wrong:**
- **A "60" speed-limit roundel** on both sides at 12,254 (`signs.csv`, "60|30, mapped (OSM speed limit)"). No 2023
  frame shows one. A "60" is not a Manx limit sign to expect on the TT course (the island's open roads are
  derestricted: config/signs.yaml line 7). ESTIMATED: OSM maxspeed tagging.
- **A blue portaloo** right at the road on the left at 12,220. The film shows trees and a hedge there.
- **Boards:** the film has a Honda-wrapped signal pole and white seating on the left (a hospitality stand). The
  build has yellow barriers.

### 15. Braddan Bridge (grade 2.5)

**Where:**
- Stations: 2,560, 2,600, 2,610 and 2,640.
- Film: 73.4, 74.8, 75.2 and 77.1 s; 2025 at 63.8 s.
- Renders: `r_02610`, `r_02640`; pairs `p_m.jpg`, `p_f.jpg`.

**Right (SEEN):**
- The bridge, the left-hander, the red-brick house behind the oak (the Joey Dunlop Foundation is remodelled in 0.24.0)
  and the island paint.

**Wrong:**
- **The bridge railings.** The film (75.2 s) shows tall white **vertical-bar iron railings** on the bridge's low wall
  on the left. The build has a white timber post-and-rail fence (horizontal rails).
- **A "40" repeater** on the left at 2,647 (`signs.csv`, rule repeater). It is not in the film.
- **Boards:** the film has Metzeler navy on both sides and a red-and-white straw-bale stack at the exit. The build has
  house boards and blue air fences.
- **Already being worked, not re-planned:** the Jubilee Oak's position.

### 16. Windy Corner (grade 2.0)

**Where:**
- Stations: 52,150, 52,210 and 52,250.
- Film: 1077.1, 1078.5 and 1079.7 s.
- Render: `r_52210`; pair `p_f.jpg`.

**Right (SEEN):**
- The right-hander with its hatched mouth.
- The moorland hill ahead.
- Marker posts.
- The hut (0.24.0 glazes its front only).

**Wrong:**
- **No sea.** In both frames the sea fills the left horizon, the corner's signature view. The render shows no sea:
  - a long dark wall band runs across the left mid-distance;
  - the moor rises to the horizon.
  - ESTIMATED cause: far hedge or wall shells, or the far land's height on that side; the 47,800 render does show the
    sea, so the sea plane exists.
- **The ground colour** is tan with dark shrub dots; the film is olive-khaki (known: review item 8).

### 17. The Gooseneck (grade 2.0)

**Where:**
- Stations: 40,900, 40,930, 40,960 and 41,000.
- Film: 857.2, 858.5, 860.5 and 863.2 s.
- Renders: `r_40930`, `r_40960`; pairs `p_n.jpg`, `p_g.jpg`.

**Right (SEEN):**
- The low stone wall on the outside with a rail on top.
- The right-hander.
- The shelter.

**Wrong:**
- **The inside of the bend.** The film (860.5 s) shows a grass bank with exposed earth and a black-and-white painted
  kerb (40,949-40,986 R in the data). The render (`r_40960`) shows a long grey concrete-like retaining face about 1 m
  high and a plain white edge line.
- **The verge colour.** The film shows a green verge with green shrubs and gorse; the build has a tan dry ground with
  dark mounds (0.24.0 redraws the gorse as lobed mounds; the ground colour is the known item 8).
- **The shelter** reads large and dark, close on the left at about 41,000. The film shows a small hut, white-roofed on
  the skyline from 860 s (ESTIMATED; size 3.6 m square in the data, which may be fine at its true place).

### 18. Union Mills (grade 2.5)

**Where:**
- Stations: 4,000, 4,040, 4,050 and 4,080.
- Film: 105.8, 106.9, 107.2 and 108.1 s.
- Renders: `r_04050`, `r_04080`; pairs `p_j.jpg`, `p_g.jpg`.

**Right (SEEN):**
- The cream inn on the inside of the left-hander.
- Red-and-white barriers before it.
- The stone wall on the right.
- Trees.

**Wrong:**
- **Three buildings beside the Railway Inn are typed "pub"** from the same film moment, 107.3 s (`buildings.csv`):
  4,040 L, 4,050 L, and 4,071 L (kind `pub`).
  - The render at 4,050 shows a long, eight-bay, cream gabled block where the film shows the three-bay inn and smaller
    white and cream houses after it.
- **The right-hand wall.** The film (107.2 s) shows a continuous rubble retaining wall about 2.5-3 m high with ivy and
  flowering shrubs on top, hard at the kerb. The build has walls of about 1.5 m, broken by a gap.
- **Place sign:** the "LHERGY CRIPPERTY" sign goes in 0.24.0.
- **Not checked:** the Sim Centre building (4.x km, industrial estate mouth). No frame was cut at it in this pass.

### 19. Kirk Michael (grade 3.5)

**Where:**
- Stations: 22,820, 22,900, 22,950, 22,980 and 23,000.
- Film: 476.8, 479.2, 480.3, 480.9 and 481.3 s.
- Renders: `r_22900`, `r_22980`; pairs `p_h.jpg`, `p_k.jpg`.

**Right (SEEN):**
- **The Old Courthouse** is the best landmark match on the lap: grey rubble, battlements, pointed windows, three
  heights, hard at the pavement (`r_22980` against 480.9 s).
- The red-and-white barriers on the left.
- The clipped hedge.
- The bungalows.
- The white Mitre set back on the right.

**Wrong:**
- **The zigzags at the zebra** (22,973-22,997, real per the survey) are drawn as a few long, irregular jogs across the
  lane. Real zigzags are short and regular (TSRGD diagram 1001.3: about 2 m a zig).
- **The right side at 22,900.** The film shows blue railings on a low stone wall with people and parked vans. The
  build has yellow barriers on grass with crowd.
- **Another film-typed "pub"** at 22,977 R (Harrison 392.9 s), 40 m before the Mitre.

### 20. The Verandah (grade 3.0)

**Where:**
- Stations: 47,500 and 47,800.
- Film: 985.3 and 991.3 s.
- Render: `r_47800`; pair `p_h.jpg`.

**Right (SEEN):**
- The stone retaining wall at the foot of the steep bank on the right.
- The fence on top.
- The post-and-rail and wire fences on the left.
- The sea on the left horizon.

**Wrong:**
- **The bank and verge colour** are tan with dark tuft dots; the film is green-khaki grass (known item 8).
- **The corner board.** An orange TT corner board ("VERANDAH") stands on the left. Its look and place are ESTIMATED in
  the data; the film shows no board here.

---

## 3. What runs across the 20

1. **Landmark duplicates and type spill-over from the film survey (new).**
   - At Kate's Cottage, a film row named the wrong building and became a whole extra pub.
   - At Union Mills, Quarterbridge and Kirk Michael, one film "pub" moment typed two or three buildings as pubs.
   - The film check cannot see this, because it scores edges, not identities.
   - The film-typed pubs in `buildings.csv`: 1,932 L; 1,941 L; 4,040 L; 4,050 L; 4,071 L; 10,446 L; 22,977 R;
     23,699 L; 37,638 R; 38,078 R; 54,561 R.
2. **Colours read from words, not from the films.**
   - Ballaugh villa: "pale green and cream" became a green wall.
   - Quarterbridge pub: buff.
   - The Raven: cream-buff.
   - The Central: dark rubble.
   - Bray Hill roofs: "tile" became `tile_grey`.
3. **Rule-made street furniture where the films show none.**
   - 0.24.0's audit covers direction flags, street plates and place names only.
   - Still rule-made: speed terminals (50) and repeaters (73), bus stop flags (109) and warning triangles and chevrons
     (about 70) (`signs.csv` counts).
   - Seen at landmarks: the "60" at Ballacraine, the "40" at Braddan, and the portaloo at Ballacraine.
4. **The real brands at the real corners.** Every iconic corner in the films has one sponsor's boards, and the build
   puts house brands there (`pipeline/adverts.py` favours house brands at the hotspots, with no per-place choice):

   | Corner | Brand in the films |
   | --- | --- |
   | Grandstand | Monster and RST |
   | Quarterbridge | Motul |
   | Braddan | Metzeler |
   | Ballacraine | Honda |
   | Glen Helen | RST |
   | Ballaugh | Metzeler, in both films |
   | Sulby Bridge | RL360 |
   | Ginger Hall | Carole Nash |
   | Ramsey Hairpin | Milwaukee |
   | Creg-ny-Baa | Monster |
   | Governor's | Arai |

   - All of them except Carole Nash already have a slot in `config/hoardings.yaml`.
5. **Wooded corners read as a pole forest.** At Ramsey, Governor's, Union Mills, Glen Helen and Braddan: bare trunks,
   high crowns, no understorey and no ivy.
   - The far-woodland slabs are being worked.
   - This item is the near trees, and it carries the alpha-overdraw risk, so it waits for the fps table.
6. **Painted kerbs** read as flat white dashes. The films show raised black-and-white kerb faces at Sulby Bridge, the
   Hairpin, the Gooseneck and Ballaugh. Several data rows say colour "white" where the film shows black and white.
7. **Film-check tooling:** frames labelled by station lag the build by about 20-30 m (chase camera plus alignment),
   so pairs compare different spots.

---

## 4. Improvements, best realism per hour first

**Not repeated here:**
- what 0.24.0 already does: the direction-sign audit, the crowds, the Bungalow, the JDF, the Windy hut and phantoms,
  the Gooseneck gorse, the Creg box, the Governor's line;
- what is being worked: the far-woodland slabs (Governor's, Braddan, Glen Helen), the Jubilee Oak's position, the
  Guthrie's air fence, the pole line ends, the Manx bank form.

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **fps:** the change to the worst 180-degree view; "none" means data only.

| # | What to change | Where | Acceptance check | Size | fps |
| --- | --- | --- | --- | --- | --- |
| 1 | **Kate's Cottage: remove the phantom pub and the grey slab.** (a) Correct survey row 54,532-54,590 R: the note becomes Kate's Cottage, and a building row inside a named landmark's footprint is skipped. (b) Make the 54,567-54,585 R "rendered_wall" edge yield to the landmark (no separate wall where the cottage stands). (c) Settle the station: re-anchor the 2023 film at Keppel Gate (`data/film_anchors.csv`) and check the cottage abreast of the camera. | `data/roadside_survey.csv` (or `data/survey_additions.csv` remove row), `pipeline/film_buildings.py` | Renders 54,540 and 54,570: one white cottage, gable at the road edge, gate beside; no pub sign, no grey slab; `buildings.csv` has no `pub` near 54.5 km | S | -1 building (about -300 tris) |
| 2 | **Stop film "pub" types spilling over.** A film building type from one moment applies to the one footprint nearest the film station only. No film `pub` within 80 m of a named landmark inn or hotel. Audit the 11 film-typed pubs listed in section 3. | `pipeline/film_buildings.py`, `pipeline/house_types.py` | Pubs in `buildings.csv` only at named or film-confirmed pubs; render 4,050 shows the three-bay Railway Inn and plain houses after it | S | none |
| 3 | **Ballaugh villa: white, with bays.** Wall `render_white`, trim a pale grey-green (new `trim_sage`, or `pastel_green` as the trim only); two canted bays (the `canted_bays` option the Sulby Glen Hotel uses) | `config/landmarks.yaml` (villa entry), `pipeline/styles.py` if a trim look is added | Renders 27,490 and 27,510 against 564.0 and 565.0 s: white three-storey villa, green-grey trim, two bays | S | about +200 tris |
| 4 | **The films' brand at each iconic corner** (card to Chris: house brands at hotspots was a choice). New `data/board_brands.csv` (from_m, to_m, side, brand, film, t_s), read first by `adverts.ad_slot`; rows for the 11 corners in section 3; house brands keep every other run. Carole Nash needs an approved logo (or a plain-blue board until then) | `data/board_brands.csv` (new), `pipeline/adverts.py`, `config/hoardings.yaml` | Renders at the 11 corners show the film's brand colour and print; partner boards elsewhere unchanged | S-M | none (same atlas); a Carole Nash slot +1-4 MB |
| 5 | **Pub and hotel colours from the films.** Quarterbridge: pale cream to off-white (film 55.8-56.3 s). The Raven: pale grey-white roughcast (565.7 s). The Central: grey-beige smooth render with cream dressings (photographs in landmarks.yaml). Measure the sunlit wall RGB in the frames and set the look | `config/landmarks.yaml`, `pipeline/styles.py` (one new pale look if none fits) | In-game capture: gable mean RGB within ±15 of the film's sunlit value at Quarterbridge and Ballaugh | S | none |
| 6 | **Bray Hill houses as 1920s-30s suburbia.** Honour the house survey's "bay windows" and "tile roofs": two-storey canted or square bays on semis and bungalows; "tile" means `tile_brown` or `tile_red` (not `tile_grey`) unless the note says grey; low brick-pier walls with white caps; a mock-Tudor gable where the note says so (1,061 R; 900 R) | `pipeline/house_types.py` (bay option, roof from the note), `data/house_types.csv` only where the note is wrong | Renders 700 and 900 against 26.8 and 30.2 s: bays on at least 70 % of fronts, brown and red roofs, no three-storey blocks where the film has bungalows | M | +100-200 tris a house, about +10-15 k in the Bray Hill view (worst view stays under 1.27 M of 1.5 M) |
| 7 | **Kate's and Windy: clear the sea view.** Find what draws the dark band across the left at 52,100-52,300 (far hedges or wall shells, or far land) and clear it, so the sea shows as in 1077-1080 s | `pipeline/horizon.py` settings in `config/` (`far_hedges_*`), `data/` | Render 52,210: sea on the left horizon as in the film; no dark band | S-M | none or slightly less |
| 8 | **Ginger Hall: visible on the approach, and its character.** A keep-clear-of-trees zone in front of the hotel (as at the Kerrowmoar chapel); arched ground-floor windows with black hood moulds; the canted corner; "Ginger Hall Hotel" in blackletter as an image (as `qb_*` and `creg_*`) | `config/landmarks.yaml`, `config/branding.yaml`, `pipeline/landmark_models.py` (arched window option) | Render 32,530 against 658.2 s: the hotel and stacks clear against the sky; render 32,500 against 657.2 s: arches, hoods, blackletter | S-M | about +300 tris, +0.5 MB texture |
| 9 | **Rule-made signs and furniture: keep only what the films show** (card: extends Chris's 14 Dec rule). `signs.direction_audit.mode: film` extended to speed terminals and repeaters, bus stop flags, warning triangles and chevrons (keep only those within ±30 m of a film survey `road_sign` row); drop the "60" (the OSM tag) | `config/signs.yaml`, `pipeline/signs.py`, `data/signs_manual.csv` | No sign in renders 12,250 or 2,640 where the films show none; count by kind before and after in CHANGES | S | fewer objects (gain) |
| 10 | **Grandstand run-in and start straight, left side.** 60,450-60,620 L: replace the tall stone wall with the low white wall, fence and white marquees (as the film at 1264.5 s); 30-120 L: low stone wall, blue lamp posts, railings and scaffold stands with people (13.6 s); find and remove the brown box at 40-50 L | `data/roadside_survey.csv` and `data/raceday_survey.csv` rows, `config/dressing.yaml` | Renders 60,550 and 30 against the frames; film check 60,520-60,580 L and 50-80 L agree | S-M | small (+marquees about 2 k tris) |
| 11 | **Governor's: rebuild the dip from the two films** (raise the open card). Swap the sides: hedge and boards left; grass bank and dry-stone wall right at 59,840-59,900; Arai boards (item 4); trees in leaf to the ground | `data/roadside_survey.csv`, `config/landmarks.yaml` (Governor's entries), `pipeline/scenery.py` near-tree settings in `config/` | Renders 59,880 and 59,920 against 1244.2 and 1247.3 s; film check 59,840-59,860 R agree | M | about neutral |
| 12 | **Painted kerbs as raised black-and-white faces.** Where the film shows black and white, set the data colour to black/white (Sulby Bridge 32,225-32,253 R, Hairpin 39,095-39,350 R, Gooseneck 40,949-40,986 R, Ballaugh 27,485-27,554): a reason from the films, per the paint rule. Draw `painted_kerb` as a raised kerb face (0.12 m) in alternating 1 m blocks | `data/road_paint_survey.csv` colour column, `pipeline/markings.py` | Renders 32,240, 39,340, 40,960: black-and-white kerb faces as in the films | S | +a few k tris lap-wide |
| 13 | **Braddan Bridge railings:** white vertical-bar iron railings on the low wall (the Ballaugh `steel_white` railing style) in place of post-and-rail | `config/landmarks.yaml` (bridge `styles` row at 2,600-2,650) | Render 2,610 against 75.2 s | S | none |
| 14 | **Parliament Square backdrop.** The Town Hall's curved front (cream ground floor, mansard with dormers, blue frames); the frontages across the square cream and white, not random pastels (a per-place palette); the Swan's board as an image | `config/landmarks.yaml`, `data/building_fronts.csv`, `config/branding.yaml` | Render 38,130 against 775.3 s | M | about +1-2 k tris |
| 15 | **Small corner fixes.** (a) Union Mills: the right-hand retaining wall continuous at 2.5-3 m with growth on top (4,030-4,070 R). (b) Glen Helen: remove the two white blocks at about 15,470 R; black timber fence at the hotel's foot. (c) Ballacraine: move the portaloo off the road edge at 12,220 L. (d) Creg approach right: a white sentry box and green verge in place of the grey cut (55,250-55,330 R). (e) Kirk Michael: zebra zigzags at TSRGD spacing | `data/roadside_survey.csv`, `data/raceday_survey.csv`, `config/dressing.yaml`, `pipeline/markings.py` (e) | Each against its film frame (section 2) | S each | none |
| 16 | **Film-check tooling.** (a) Shift the paired render about 25 m back (or the frame +0.4 s) so render and frame show the same spot. (b) A "landmark duplicate" check: any film-added or film-typed building within 80 m of a named landmark of the same kind is listed. (c) The 20 places here as a fixed sheet in every film check | `tools/film_check.py` | Re-run on 0.24.0: Kate's flagged; sheet pairs line up at the Glen Helen Hotel and the Railway Inn | S | none |
| 17 | **After the fps table: near woodland at the wooded landmarks.** Lower crown bases, an understorey of shrubs and ivy within 3-15 m, and ivy on banks and walls at Ramsey Hairpin, Governor's, Union Mills, Glen Helen and Braddan; no bare trunks taller than 4 m without leaves in view | `config/scenery_style.yaml`, near-tree settings in `config/` | Renders 39,280, 59,920, 4,080 against the film: foliage to the ground, no pole forest | M | **risk**: alpha overdraw; gate on fps at 100+ on the test PC at these five places |

**Order and reasons:**
- **Items 1-3** are hours of data work. They remove the three errors a regular would spot at once: an extra pub at
  Kate's, an extra pub block at Union Mills, and a green villa at Ballaugh.
- **Items 4-5** make the most photographed corners look like their photographs, at no frame-rate cost. Item 4 needs
  Chris's card.
- **Item 6** is the biggest single gain at the second most iconic place. It is generator work.
- **Items 7-9** restore signature views and remove false furniture.
- **Items 10-15** are the corner-by-corner closers.
- **Item 16** stops the first two classes of error coming back unseen.
- **Item 17** is the biggest look lever for the wooded corners. It is the only one with a real fps risk, so it waits
  for Chris's fps numbers (review-v0.23.0 plan item 1).

**Expected grades after items 1-15:**
- Kate's: 1.5 → 3.5;
- Ballaugh: 3 → 4;
- Ginger Hall: 2.5 → 3.5;
- Bray Hill: 2 → 3;
- Governor's: 1.5 → 3;
- Quarterbridge and Parliament Square: +0.5 each.
- The average of the 20 would move from 2.6 to about 3.3 (ESTIMATED).
