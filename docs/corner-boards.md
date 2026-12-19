# TT corner name boards (13 Dec 2026)

Chris, 13 Dec: "start placing the corner name boards around the course (in accurate places). It's always an orange
background, a depiction of the corner in white, the corner name, and the TT logo at the top." Later the same day:
"Don't invent the corner sketch for the boards. They can be researched on the official website."

Files: `data/corner_boards.csv` (where each board stands), `data/corner_board_sketches.csv` (the official road
sketches, traced), `pipeline/corner_boards.py` (draws and places them), `tools/corner_board_trace.py` (traces the shop
images), knobs in `config/signs.yaml` `tt_corner_boards` (`enabled: false` brings back the old white name plates).
Each build writes `build/<section>/corner_boards.csv` (station, side, name, SEEN or ESTIMATED, where the sketch came
from) and `corner_board_atlas.png`.

Branding: the TT logo and the board design are reproduced under the project's branding exception (CLAUDE.md; Chris has
permission). The logo is `assets/branding/tt.png` (official vector, `assets/branding/SOURCES.md`); the rest is drawn
by our code. The shop photographs stay in `work/corner_boards/shop/` (git-ignored, never committed).

## 1. The design (SEEN)

Sources: Chris's photo of the MD'S board (`work/corner_boards/example_mds_chris_20261213.png`, "IoMTT corner board,
photo supplied by Chris, 13 Dec 2026"), the IoMTT official shop's replica boards (straight-on product photos), the
2025 onboard (Harrison, five clear sightings, `docs/film-2025-harrison.md` 2d) and the 2023 onboard (17 sightings,
section 3).

| Part (top to bottom) | Share of the height | What | Measured on |
| --- | --- | --- | --- |
| Navy band | 19.3 % | TT logo, white letters, orange triskelion and swoosh | shop HAIRPIN board; Chris's photo 18 % |
| White band | 10.9 % | the name in bold navy capitals ("MD'S", "CREG NY BAA") | shop; photo 11 % |
| Orange panel | 59.1 % | the road through the corner as a white ribbon: two white lanes (8.7 % of the width each) with a thin darker orange divider (1.4 %), an orange gap (1.2 %) and a thin yellow-orange line (1.65 %) outside each edge; the road enters at the bottom and runs off the panel | shop HAIRPIN, row by row |
| Navy foot | 10.4 % | MOUNTAIN COURSE in orange capitals, EST. 1911 small beneath | shop; photo |

- **Colours.** Shop print: orange about (254, 107, 11), navy (52, 63, 136), the thin line (255, 165, 17). Chris's
  photo in shade: orange (199, 81, 67), navy (27, 74, 100). The 2023 film: amber, hue 34 degrees (graded). Used:
  orange (240, 106, 22), navy (36, 48, 118): ESTIMATED between the print and the photo, for the legacy shader
  (`pbr.scenery` is off). Check on the Windows run against the films; change in `config/signs.yaml`.
- **Size.** Shop boards 1 : 2.94; Chris's photo about 2.0 m tall beside a man. Used 0.68 x 2.0 m (ESTIMATED from the
  photo; the 2025 film's estimate was 0.7 x 2.0 m).
- **Mounting.** 2025 film at Brandish (56,680 R, 16:05): one round post under the middle of the board, the foot about
  0.8-1 m above the verge (SEEN). The 2023 boards (the old design) stand lower, the foot near the grass. Used: one
  76 mm post behind the board (never on the road side), foot 0.8 m, 1.5 m from the road edge (films: 1-2 m on the
  verge), turned 8 degrees towards the road (ESTIMATED). None seen on a wall or fence.
- **Seen from behind:** the course is ridden one way, but the boards stand on public roads: the back is a plain grey
  plate (one quad), as the films show nothing on the backs.
- **Permanent.** The boards stand all year (they are the course's markers, replaced in 2024 "to bring them in line with
  the TT's visual identity"; Manx Radio, iomtoday 686517). Not race-week items.
- **Era.** The 2023 film shows the previous design: black top band with the TT logo, a white band, an amber panel with
  the road as one white line, a chequered strip at the foot, standing near the ground. In 2024 the logo turned orange
  and the tops changed (iomtoday 686517); six boards with rider emblems (Ago's Leap, Molyneux's, McGuinness's, Joey's,
  Guthrie's, Duke's) became uniform (iomtoday 710211). We model the 2024 design (the 2025 film and Chris's photo).

## 2. The road sketches: from the official shop

The shop (Shopify, `shop.iomttraces.com/products.json` and its search, fetched with a generic client, one request at a
time) sells six replica metal boards and pin badges of eight corners. Images downloaded 13 Dec 2026 into
`work/corner_boards/shop/` (18 files, each opened and checked with PIL).

| Board (as written) | Product | Image traced | Sketch |
| --- | --- | --- | --- |
| HAIRPIN | https://shop.iomttraces.com/products/tt-races-hairpin-metal-sign-orange | S003195E-0090-IOM_2.jpg | hairpin, up the right lane and down the left (left-hander) |
| BUNGALOW | https://shop.iomttraces.com/products/tt-races-bungalow-metal-sign-orange | S003189E-0090-IOM_2.jpg | up, then a long sweep left off the top left |
| GLEN HELEN | https://shop.iomttraces.com/products/tt-races-glen-helen-metal-sign-orange | S003193E-0090-IOM_2.jpg | up with a right-left wiggle, then round to the left |
| GOOSENECK | https://shop.iomttraces.com/products/tt-races-gooseneck-metal-sign-orange | S003192E-0090-IOM_2_...jpg | left kink, then a tight right off the top right |
| KATE'S COTTAGE | https://shop.iomttraces.com/products/tt-races-kates-cottage-metal-sign-orange | S003190E-0090-IOM_2.jpg | a long curve to the left |
| GRANDSTAND | https://shop.iomttraces.com/products/tt-races-grandstand-metal-sign-orange | S003196E-0090-IOM_2.jpg | straight, with chequered bands either side |
| BALLAUGH BRIDGE | https://shop.iomttraces.com/products/tt-races-ballaugh-pin-badge-orange (pin badge) | S003184E-0004-IOM_2.jpg | a right-left jog with the bridge's parapets as ticks either side |
| CREG NY BAA | https://shop.iomttraces.com/products/tt-races-creg-ny-baa-pin-badge-orange (pin badge) | S003185E-0004-IOM_2.jpg | up and a square right-hander off the top right |

Image URLs: `https://cdn.shopify.com/s/files/1/0852/4408/4505/files/<image>` (in `data/corner_board_sketches.csv`).
`tools/corner_board_trace.py` finds the orange panel, closes the two white lanes into one band, thins it to its centre
line (Zhang-Suen; row by row for the two that only climb), smooths it and writes it every 3 % of the panel width, with
the band's width (0.16-0.20 of the panel). `pipeline/corner_boards.py` redraws the ribbon from those numbers at game
resolution: our drawing of the official sketch, not the photo.

**Gaps.** The shop has nothing for the other 81 boards. Their sketch is ESTIMATED from our centre line: 100 m either
side of the corner's sharpest point (within 60 m before and 150 m after its station), turned so the approach comes up
from the bottom, smoothed over 15 m and scaled to the panel. The real sketches are stylised and may differ (a long
corner may be drawn tighter or looser): **these 81 are listed in `build/<section>/corner_boards.csv` with "ESTIMATED:
our centre line"**; the boards Chris can photograph or find elsewhere can be added as rows of
`data/corner_board_sketches.csv` (any traced image) and named in the board's `sketch` column.

## 3. Where they stand: the film survey (SEEN)

Method: the 2023 onboard (`work/video_2023`, 2560 x 1440) scanned at 5 frames a second for an orange portrait patch
with a dark band and a light band above it (the board's layout), 263 candidates checked by eye on contact sheets, 17
boards found; the 2025 onboard (1 frame a second) checked at the five sightings of `docs/film-2025-harrison.md` 2d.
Bike stations from the films' checked alignment (`tools/film_survey.py`, `Alignment.station`); the board stands ahead
of the bike by about 450 / (the orange panel's height in pixels at 1280 wide) metres, calibrated on the Ballaugh board
growing from 11 to 72 px in 0.8 s (+-30 m in all). The pictogram is read where the frame shows it and checked against
the bends after the board.

| Station | Side | Board | Seen in | Pictogram (seen) | Corner after it |
| --- | --- | --- | --- | --- | --- |
| 2,315 | R | BRADDAN BRIDGE | 2023 67.8 s | S, left then right | L 2,609, R 2,679 |
| 11,040 | L | GORSE LEA (name not read) | 2023 226.8 s; 2025 3:11 | "7": a right-hander | R 11,117, R 11,356 |
| 13,716 | L | LAUREL BANK | 2023 281.4 s | S | R 13,838, L 14,016 |
| 15,219 | R | GLEN HELEN | 2023 319.0 s | curve | R 15,464, L 15,731 |
| 15,684 | L | SARAH'S COTTAGE | 2023 333.8 s | not read | L 15,731 |
| 16,960 | L | CRONK-Y-VODDY (name estimated) | 2025 4:58 (doc) | not read | straight |
| 18,123 | L | DRINKWATER'S BEND (name estimated) | 2023 379.6 s | right-left jog | R 18,159, L 18,277 |
| 18,837 | R | HANDLEY'S | 2023 394.0 s | S | Handley's 19,101 |
| 20,233 | L | BARREGARROW | 2023 419.2 s | not read | 20,344 |
| 22,685 | L | DOUGLAS ROAD CORNER | 2023 473.0 s; 2025 6:28 | "7": right-hander | R 22,817 |
| 27,192 | L | BALLAUGH (name estimated) | 2023 557.0 s | not read | the bridge 27,456 |
| 27,434 | R | BALLAUGH BRIDGE | 2023 561.0-561.8 s | not read | R 27,456, L 27,515 |
| 29,340 | L | QUARRY BENDS | 2023 599.2 s | not read | L 29,525, R 29,773 |
| 39,253 | R | HAIRPIN | 2023 807.4 s | hairpin | L 39,310 (191 degrees) |
| 40,754 | L | GOOSENECK | 2023 852.4 s | hook | R 40,923 |
| 49,480 | L | BUNGALOW | 2025 14:04 (probable) | not read | L 49,559 |
| 56,710 | R | BRANDISH | 2025 16:05 | left-hand curve | Brandish |
| 58,598 | L | SIGNPOST CORNER | 2023 1201.4 s | curve | R 58,879 |
| 59,840 | L | GOVERNOR'S BRIDGE | 2025 17:05 | hairpin hook | R 59,841 (172 degrees) |

What they show: every board stands on the **outside** of the corner it names (19 of 19), on the verge, **50-350 m
before** the corner (median about 170 m; less where the corner is slow: Governor's Bridge, the Hairpin, Sarah's
Cottage). Names are not readable in either film (too small): the name is the corner the pictogram and the bends
match, from `data/corner_names_film.csv` (the caption list) and `data/pace_notes.csv`.

Not used: the Devonshire Road anchor note ("TT corner board on the right", 47.3 s) shows a pale landscape notice board
there, not a corner board; a probable board at 5,579 m (134.8 s, too blurred); 60,446 m (1262.2 s, too small). The
2011 Subaru film predates the orange boards (2013 design) and was not surveyed for them. None were picked out on the
Mountain (43-54 km) in the 2023 film: the 360 camera's frame often looks elsewhere there.

## 4. The rest: ESTIMATED by rule (70 boards)

Every name of `data/corner_names_film.csv` (the caption list, 93 names) without a seen board, plus MD'S (Wikipedia
27.00 miles; Chris's photo) and HAILWOOD'S HEIGHT (pace notes). Left out: the start line, Glencrutchery Road,
Quarterbridge Road, Kirk Michael (a village) and the second captions of Glen Helen and Barregarrow. The corner's
station is the pace notes' where it lies within 400 m of the caption's, else the caption's. **Rule:** the board 150 m
before the corner, on the outside of the first bend within 120 m before and 200 m after it (left where there is no
bend), 1.5 m from the edge; moved 60 m back where it would stand within 60 m of a seen board. GRANDSTAND (shop board)
at 60,450 L, before the timing line. Each row's notes give the rule's bend.

## 5. Cost (per board, measured in the section builds)

- 20 triangles: front quad, back quad, a six-sided post with its top. 89 boards on the lap: about 1,800 triangles in
  all; a 180-degree view holds 2-6 boards (under 120 triangles).
- Objects: the boards go into the chunk's existing `Signs` object kind in their own material (`corner_boards`), so one
  more object in a chunk that has boards; the posts join the chunk's `Poles_steel_grey` object.
- Texture: one atlas, 2048 wide, 160 px/m (each board 109 x 320 px): 89 boards and the grey back fill a 17 x 6 grid in
  2048 x 2048 (a section build crops it to the rows it uses), DXT5 with mips about 5.3 MB.
- Collision: the posts are `Poles` (solid, as lamp posts); the board itself is not collidable.

Checked in six section builds (13 Dec, `tools/render_offline.py`, legacy shader): Quarterbridge, Ballacraine, Glen
Helen, Ballaugh Bridge, Ramsey Hairpin and Creg-ny-Baa each show the board on the outside of the bend, post behind,
2-6 boards' worth of triangles per section (20 each). Renders are local only (`out/corner_boards/`).

## 6. Open questions for Chris

1. Gorse Lea or Harold's at 11,040 L? (A "Harold's" board was added at Gorse Lea; the 2023 board there predates it.)
2. Are there boards at every caption name (70 placed by rule), or only at some? Remove rows from `data/corner_boards.csv`
   (or set `estimated: false` for the 19 seen only).
3. Photos of more boards would replace estimated sketches: 81 of 89 are from our centre line.
4. Colour: the shop's print orange or the redder orange of your photo?
