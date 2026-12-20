# Rule-made road signs against the onboard films (14 Dec 2026)

Chris, 14 Dec 2026 (card): extend the film-only rule of the direction-sign audit (`docs/direction-sign-audit.md`) to the
speed-limit terminals and repeaters, the bus stops, the warning signs (bends, junctions, chevron boards, school signs,
give-way and stop signs on the course) and the other rule-made signs of `pipeline/signs.py`. Keep a sign only if an
onboard film shows one there (within about 30 m, on that side). Known false: a "60" roundel at Ballacraine and a "40"
repeater at Braddan. Not in this audit: the TT corner boards and mile boards (race data), the give-way road paint, the
direction signs and street plates (their own audit), the hand rows of `data/signs_manual.csv`. The TT corner boards got their own pass the same day: section "TT corner boards" below.

Data: `data/sign_audit.csv`, one row per sign 0.24.0 drew (`out/backup/build_lap_v0.24.0/signs.csv`, 427 rows of these
types), plus the signs the films show that the rules lacked (verdict `add`). Columns: type, sign, station and map
station, side, facing, text, the rule's basis (`source`), `seen` (SEEN / NOT_SEEN / UNCLEAR / SEEN_OTHER_KIND), film and
film time, verdict (keep / remove / add), notes (what the film shows).
Switch: `config/signs.yaml` `sign_audit.modes`, one per type, all `film` from now on; `rule` for a type gives 0.24.0
back for it. Code: `pipeline/signs.py` `film_audit` (after the rules, before the hand rows and the thinning),
`_audit_add`, `AUDIT_TYPES`.

## How each sign was checked

For every sign, two crops of the 2023 onboard (`work/video_2023`, 2560 x 1440, the full frame, not the survey frames),
the sign's side of the frame, at the film times where the bike is 24 m and 11 m before the sign's station (station to
film time through `film_survey.Alignment`, as `tools/film_survey.py frame`). Where a crop showed something on a post, or
the film survey (`data/roadside_survey.csv`, 2023 and Harrison 2025) logs a sign within 40 m on that side, a zoom at full
resolution at 40-60, 20-25 and 0-15 m before settled it (Snugborough 3,587; Strang Road 4,182; Glen Vine 5,607; Crosby
7,500; 8,800; Ballacraine 12,213). Harrison's camera is low on a sidecar and rarely shows the verge: its survey rows were
used as corroboration, the 2023 film is the evidence. Crops and sheets stay in the scratchpad (frames are never
committed).

Two things learnt on the way:
- The alignment tends to put the bike 10-25 m behind where it is: signs show a little further ahead than the station
  says. The ±30 m window absorbs this; the 24 m and 11 m crops still catch a sign at the station.
- Where the film shows a sign of the rule's type but well outside ±30 m (the real Ballacraine 30 terminal stands 140 m
  after the rule pair), the rule sign is `remove` and the real one an `add` at its film station.

Verdicts: SEEN (a sign of this kind at this station and side; for a bus stop, a flag or a bus shelter), NOT_SEEN,
UNCLEAR (something on a post whose face is not readable; not kept, per the rule), SEEN_OTHER_KIND (a sign of another
kind stands there: kept as that kind via an `add` row).

## Result

| type | in 0.24.0 (signs.csv) | kept | removed | added | in film mode |
| --- | --- | --- | --- | --- | --- |
| speed terminals | 50 | 16 | 34 | 8 | 24 |
| speed repeaters | 74 | 0 | 74 | 0 | 0 |
| bend warnings | 23 | 2 | 21 | 0 | 2 |
| chevron boards | 26 | 0 | 26 | 0 | 0 |
| junction warnings (incl. 2 signals ahead; mini-roundabout) | 53 | 7 | 46 | 2 (mini-roundabout) | 9 |
| give-way and stop | 78 (56 give-way, 22 stop) | 0 | 78 | 2 (stop; give-way over mini-roundabout) | 2 |
| school signs | 12 | 0 | 12 | 0 | 0 |
| Belisha beacons | 2 (1 pair) | 2 | 0 | 0 | 2 |
| bus stop flags | 109 | 14 | 95 | 0 | 14 |
| mandatory signs (14 Dec, no rule makes them) | 0 | 0 | 0 | 1 (Kate's turn-right / One way) | 1 |
| **all** | **427** | **41** | **386** | **13** | **54** |

The build log counts (speed_terminals 50, bend_warnings 25, junction_warnings 55, ...) are before the thinning
(`min_gap_m`); `signs.csv` lists what was drawn. Seven rows are UNCLEAR (23, 54, 82, 88, 110, 335, 384 in the sheet
order): small plates whose face could not be read; not kept.

**Speed limits.** The rules put a terminal pair wherever the mapped (OSM) limit changes; the films show 16 of those 50
within 30 m, all as roundels, most on a yellow backing board (Glen Vine 5,607; Ballacraine; 32,639 both sides; 39,510)
or plain on a post (Union Mills 4,496; Crosby 7,799; Ballaugh 24,233; 36,878). Known false ones confirmed: Ballacraine
"60" (12,254: spectators and the wall, no sign) and the Braddan "40" repeater (2,422 R: hedge). The real Ballacraine 30
terminals stand at 12,199 L and 12,213 R (zoom 246.4 s, both on yellow boards; replaces the rule pairs at 12,069 and
12,254). Other moves: the 50 terminals at 8,796-8,802 (rule 8,874), the 40 at 26,910 L (rule 26,856), a 50 at 39,510 R
where the rule drew the national-limit sign, and two single 50 roundels facing the course (13,118 R before the green
direction sign; 40,211 R above a blue keep-left sign). Not one of the 74 repeaters shows in the film: the Isle of Man
roads the course follows are derestricted or carry their limits on the terminals. A round speed-limit sign stands at
about 34,935 on both sides (2023 survey) where the rules had none; its number is not readable, so it is not added.

**Warnings.** Bend and junction triangles: 9 of 76 kept, each a triangle (most on a yellow backing board) on that side
within 30 m: 7,921 L (Ballavitchel Road), 10,448 L (Mill Road), 12,941 L, 28,833 L (Ballacrye Road), 40,829 L (Rhowin
Road), 49,517 L (Sulby Glen Road), 57,635 L (Ballacottier Road), and the bends at 42,848 L and 49,792 R (the back of a
sign on a post, facing the other way). The rules' symbols (side road, crossroads, bend) are kept as drawn: the film
shows a triangle there but its symbol is too small to read, so the symbol stays ESTIMATED. Chevron boards: none of the 26
(on the TT course the bends carry the race-day air fences and kerb boards instead). School signs: none of the 12.

**Give-way and stop.** None of the 56 give-way and 22 stop signs placed at side-road mouths shows from the course.
Most mouths have the give-way paint only (kept: not in this audit), race-day barriers across them, or signals. The
Alexander Drive mouth (1,705 L) has a red STOP sign by the wall where the rules drew two give-way signs: added as a stop.
At the Saddle Road mouth by Braddan church the film shows a give-way triangle over a blue mini-roundabout disc, but
facing the course (2023 film 81.45 s): the rule's side-road sign (2,775 L) is removed and the course-facing pair added
at 2,785 L.

**Mini-roundabouts (review-v0.24.0).** The build had no mini-roundabout signs (diagram 611.1). Added where the 2023 film
shows them at Braddan: 2,628 L (blue disc with two white plates beneath, 75.8 s), 2,785 L (under the give-way triangle)
and 2,790 R (81.45 s; station ESTIMATED from the frame). Quarterbridge has none in the film from the course.

**Stop lines (road paint).** Where a film shows a STOP sign or the STOP word, the side road now gets the solid stop line
and the STOP word (Ballaleigh Road 20,334 L, Alexander Drive 1,705 L, and the survey's six existing stop-line rows, which
lacked the word). Reason and details: `docs/windows-findings.md`, 14 Dec.

**Bus stops.** Kept where the film shows a flag or a bus shelter within 30 m (14 of 109): 116 R, Snugborough 3,858 R,
Union Mills 4,202 R and 4,214 L, Glen Vine 6,374 L, Crosby 7,522 R and 7,575 L, Kirk Michael 22,925 R, 23,152 R, 23,571
L and 23,590 R, 24,019 R, Ballaugh 24,450 R (a flag on a post), 60,581 R. The shelters themselves were already
film-only (`data/roadside_survey.csv`, `data/roadside_reference.csv`; `scenery._survey_furniture`, `_log_items`): no
switch, unchanged.

**Belisha beacons.** The one mapped zebra (Kirk Michael, 23,556) has both beacons in the film: kept.

## Before and after (section builds)

Offline renders were not made: a section texture build (needed by `tools/render_offline.py`) ran over 15 minutes and was
stopped. The comparison below is from the section builds' sign logs.

`sa_braddan` (1.9-3.0 km) and `sa_ballacraine` (11.7-12.8 km), mode rule then mode film, `build/<section>/signs.csv`
(not committed):

- Braddan: 27 rule-made signs before (30|40 terminals at the section's first row, two chevron pairs and two give-way
  signs at Braddan Bridge, the "40" repeaters at 2,196 L, 2,421 R and 2,646 L, double-bend triangles, side-road
  triangles, three bus flags, give-way signs at Quarterbridge); after: the Saddle Road give-way sign only (2,775 L).
- Braddan, after review-v0.24.0's additions: the mini-roundabout disc at 2,628 L, the give-way triangle over the disc at
  2,785 L and the disc at 2,790 R (the Saddle Road side-road sign is gone).
- Ballaleigh (`sa_ballaleigh`, 20.0-20.7 km): one side-road stop line with its STOP word (20,338 L).
- Ballacraine: 13 before (NSL|60 at the section start, 30|NSL at 12,080, the "60|30" pair at 12,256, two give-way signs,
  two bus flags, signals-ahead, two "60" repeaters); after: the 30|NSL pair at 12,203 L and 12,213 R, as the film.

## TT corner boards (14 Dec 2026)

Outside the audit above at first; a spot check found the 12,090 L Ballacraine board (ESTIMATED, rule) missing from the
2023 film at 240.6-243.1 s. Every row of `data/corner_boards.csv` (89) was then checked the same way: the 2023 onboard at
full resolution, an orange-panel scan at 5 frames a second over the approach (from 420 m before the corner, or 220 m
before a SEEN row's station, to 40-60 m past), crops of the row's side at 90, 50 and 22 m before the station, and
full-resolution zooms of every board-like candidate (Motul pole pads, marshals' vests, yellow chevron and warning boards
rejected by eye). Board station = the bike's station (`film_survey.Alignment`) + the distance read from the panel's
height (`docs/corner-boards.md` 3), +-30 m. Frames stay in the scratchpad. Harrison 2025 was used only for the rows the
2023 view never shows (Cronk-y-Voddy, Brandish: kept on the 2025 log of `docs/film-2025-harrison.md` 2d, not re-zoomed).

Data: `data/corner_board_audit.csv`, one row per csv row, with the rule's station and side (`rule_station_m`,
`rule_side`), `seen` (SEEN / NOT_SEEN / UNCLEAR), film and film time (a range for NOT_SEEN: the window scanned), the
board's style, verdict (keep / remove; `add` for a board missing from the csv: none needed, every board seen matched a
row) and what the frame shows; for kept rows `station_m` and `side` are the film's. Switch: `config/signs.yaml`
`tt_corner_boards.mode`: `film` (now) places only the keep/add rows at the film's station and side; `rule` places the
csv as before (0.27 and earlier). Code: `pipeline/corner_boards.load_rows`. Test: `tests/test_corner_boards.py`.

| | rows | seen | not seen | unclear | kept (film mode) |
| --- | --- | --- | --- | --- | --- |
| csv SEEN (earlier film survey) | 19 | 18 | 0 | 1 (Bungalow, 2025 "probable") | 18 |
| csv ESTIMATED (rule) | 70 | 24 | 44 | 2 (Sulby Bridge, Grandstand) | 24 |
| **all** | **89** | **42** | **44** | **3** | **42** |

Which film confirms each kept board (`films` in the csv): 2023 only 34, 2023 and Higgins 2016 2 (The Highlander, May
Hill), Higgins 2016 only 2 (Union Mills, Ballahutchin Hill), Harrison 2025 only 2 (Ballagarey, Guthrie's), Higgins 2016
and Harrison 2025 2 (Ballig Bridge, Waterworks).

- **Ballacraine:** the board stands at **12,169 L**, 245.7 s (right-hand curve sketch, 70 m before the turn), 80 m past
  the rule's 12,090 and after the spot check's window. No old orange boards (Chris's 2010 Street View) in the 2023 film.
- **Newly confirmed from rule rows in the 2023 film (18):** Quarterbridge 1,786 R, The Highlander 8,960 L, Appledene
  9,654 R, Greeba Bridge 10,340 R, Ballacraine 12,169 L, Ballaspur 12,444 R, Black Dub 14,455 L, Molyneux's 17,434 R,
  McGuinness's 19,544 L, 13th Milestone 21,503 R, Rhencullen 24,170 R, Alpine 26,040 L, Ginger Hall 32,406 L,
  Schoolhouse 37,521 L, Parliament Square 37,843 L, May Hill 38,430 L, Black Hut 47,208 L, Kate's Cottage 53,971 L.
  Nine of them stand on the other side from the rule (Quarterbridge, Highlander, Appledene, Black Dub, Molyneux's,
  McGuinness's, 13th Milestone, Ginger Hall, Schoolhouse): the "outside of the first bend" rule does not hold.
- **Re-check of the 53 not-kept rows (14 Dec 2026, Chris: only boards that neither film shows are removed).** The same
  orange-panel scan over the Harrison 2025 onboard (`video_harrison`, low bike camera, lean-rotated) and the Higgins
  2016 Subaru onboard (`work/video_higgins`, 1080p, `stations.csv` alignment; timed lap 147.2-1,202.3 s), every
  candidate zoomed by eye. Six more boards are seen and kept at the film's station and side:
  - Union Mills **3,795 R** (Higgins 218.8 s, clear TT board, zigzag sketch; after Snugborough, so Union Mills);
  - Ballahutchin Hill **4,755 R** (Higgins 236.4 s, an older orange board with a white border; moderate);
  - Ballagarey **5,740 R** (Harrison 115.0 s, dark top over an orange body);
  - Ballig Bridge **12,975 R** (Higgins 364.5 s, clear TT board; Harrison 223.5 s, the same board on its post);
  - Waterworks **39,705 L** (Higgins 824.9 s and Harrison 675.3 s, TT board, right-hand curve; after the Hairpin);
  - Guthrie's **42,960 L** (Harrison 741.7-742.2 s, dark top over orange and white on the bank; moderate; Higgins has
    no view there).
  Higgins 2016 also shows the Highlander board (294.9 s, about 8,985 L) and the May Hill board (792.3 s).
  Rejected on the way: yellow chevron and warning boards (Cronk Urleigh, Sulby Bridge, Creg-ny-Baa, Hillberry), red
  and white barriers, hay bales and marker posts (Keppel Gate), a yellow sign at Kerrowmoar, a "24" marker at Stella
  Maris; Ballacrye has a faint orange shape far ahead in Harrison 475.1 s that the windscreen hides as it passes (not
  counted).
- **Names.** No film reads the name at this resolution (the 2025 frames included: the board is small, then passes
  under the screen). Each board takes the next caption corner after it, which the corner order supports: the
  Highlander board stands between Wagon & Horses and Greeba Castle in both 2023 and 2016; Appledene and Greeba Bridge
  are the only boards between Greeba Castle and Gorse Lea; Rhencullen is the first board after Douglas Road Corner;
  Schoolhouse is the first board in Ramsey before Parliament Square; the 53,971 L board is before both Kate's Cottage
  and Keppel Gate, so it could be either (kept as Kate's Cottage). Still to confirm from photos.
- **Style:** every 2023 board is the 2023 design: black top band with the TT logo, white name band, orange panel with
  the white road sketch, chequered foot. Higgins 2016 shows the same design; Harrison 2025 shows a darker (navy) top.
  One exception: Molyneux's (17,434 R) has a red top band with a white emblem. One older orange board (Ballahutchin
  Hill, 2016).
  **Drawn (Chris, 14 Dec 2026):** `tt_corner_boards.style: "2023"` (default) draws the 2023 design as filmed, with
  our own plain white "TT" lettering in the top band, not the official logo artwork, and a white foot with one row of
  black chequers; band shares and colours in `tt_corner_boards.style_2023`. A row's `top: red_emblem` in the audit csv
  (Molyneux's) gives the red band with a white ring-and-dot emblem (our own). `style: "2024"` gives the earlier navy
  design. Code: `pipeline/corner_boards.draw_board` / `_draw_2023`.
- **Not seen in any film (44):** St Ninian's, Bray Hill, Ago's Leap, Snugborough, Elm Bank, Glen Vine, Crosby, Wagon &
  Horses, Greeba Castle, Harold's, Doran's Bend, Creg Willey's, Lambfell, Cronk Urleigh, Birkin's, Ballacrye, Caley's,
  Sulby Straight, Kerrowmoar, Glen Tramman, Churchtown, Milntown, Cruickshank's, Whitegates, Stella Maris, Tower Bends,
  Joey's, MD's, Mountain Mile, Mountain Box, Verandah, Graham Memorial, Hailwood's Rise, Brandywell, Hailwood's Height,
  Duke's, Windy Corner, Keppel Gate, Creg-ny-Baa, Gob-ny-Geay, Hillberry, Cronk-ny-Mona, Bedstead, the Nook.
  Bungalow, Sulby Bridge and Grandstand show a plate too small to read: UNCLEAR, not kept. The Higgins film has gaps
  on the Mountain (Mountain Box, from Mountain Mile), so a third film there would help.

Still to do: read the names on the 42 from photos (above); a third forward-view film over the Mountain and Ramsey.

## Still to do

1. Read the symbols of the nine kept warning triangles from photos (Chris's screenshots) and the number on the round
   signs at about 34,935; add the triangles the survey logs that no rule drew (e.g. 12,185 R, 20,055 L, 3,600 R).
   Geograph pass (14 Dec 2026, `docs/direction-sign-audit.md`): no photo within 250 m shows the face of any of the nine
   (7455416 Ballavitchel Road, 8167606 Mill Road, 8314189 Ballacrye Road, 5770828 Rhowin Road, 4429716 and 5770983
   Ballacottier, 8016405 the Bungalow: side-road views or the backs of the signs), nor the round signs at 34,935
   (5770780, 2018, misses them). Still open. Seen on the way, not one of the nine: two side-road triangles over a
   "For 1/2 mile" plate on the left approaching Rhencullen (1883634, Chris Gunns, 2010, taken about 24,250), side not checked against the course; not added (2010,
   and the 2023 film not yet checked there).
2. Re-check the seven UNCLEAR rows with a second film or a photo.
3. The mapped limits still drive other things (warning sizes, the speed paint): the films say the OSM limits are wrong
   at Ballacraine (30 from 12,200, not 60), Ballagarey (50 from 8,800) and Ramsey (50 at 39,510).

## 14 Dec: Kate's Cottage turn-right sign (review-v0.25.0 plan 6)

The 2023 onboard at 1127.1 s shows a blue turn-right disc (white arrow) over a white "One way" plate, both on one yellow
backing board, on the bank on the left opposite Kate's Cottage; the 2023 survey logs it at 54,614 L (high) and the Harrison
2025 film at 54,606 L (931.2 s). Added as row `mandatory_signs,turn_right,54618` (verdict add, SEEN). The station is
ESTIMATED from the frames (about 10 m ahead of the camera at 1127.1 s, passed by 1127.3 s), the board's size (0.75 x 1.05 m,
a 600 mm disc) from the frame. Face: `backed_disc` in `pipeline/sign_faces.py` (the existing blue disc and plate drawn on a
yellow board). Switch: `sign_audit.modes.mandatory_signs` (`rule` = none, as 0.25.0: no rule makes these signs).

## 14 Dec: reverse check (review-v0.26.0 finding 3, plan 2-3)

The audit above was one-way: it removed rule-made signs no film shows, but of the 357 surveyed road-sign rows 285 had no
drawn sign within 40 m on their side. `pipeline/sign_reverse.py` now checks the other way: every surveyed sign whose
notes name a legible regulatory kind (speed limit, blue mandatory sign, warning triangle / diamond / chevron, give way,
stop; marker posts, tree guards and the like excluded) must have a drawn sign of that kind (keep / add rows of
`data/sign_audit.csv`, hand rows of `data/signs_manual.csv`) within 40 m on its side, or a row in
`data/sign_audit_reverse.csv` with a verdict and evidence: **added** (a new add row; `added_station_m` names it and the
check requires a drawn sign within 5 m there), **duplicate** (the same sign as a drawn one further on, or as another
film's row), **not legible** (no sign at that time at full resolution, or its face cannot be read), **survey error**
(the object is something else, e.g. a striped hazard marker board). `tests/test_sign_reverse.py` fails on any
unexplained row. Run `python pipeline/sign_reverse.py` (exit 1 if any) or `--all` for the unmatched list.

Each of the 130 unmatched legible rows was checked at full resolution in the 2023 film first (side crops and zooms
around the aligned time; the alignment puts signs 10-25 m after the surveyed station), then Harrison 2025. Verdicts:
**51 added, 23 duplicate, 50 not legible, 6 survey error**. The 51 added rows became 54 add rows in
`data/sign_audit.csv` (pairs on both sides, a chevron with a roundel on one post), among them: the Kirk Michael 30 on its
yellow board (22,470 L), the 50s at 12,312 L and 16,560 L/R, the 20 on a black board at 22,830 L, Ballaugh 30s at 27,240
L/R, the Sulby 40s at 30,825 L / 30,830 R, Ramsey 30s, no-entry and one-way signs (37,915 to 41,095; the 50s at
40,216 L / 41,090 L / 41,095 R carry a blue one-way sign above), the keep-left with STOP at 41,025 L, the Mountain warning
triangles on yellow boards (50,050 to 51,935 L, two with a "Max speed 40" plate), the black-and-yellow chevron boards
(14,100 L, 43,100 L, 50,835 R, 54,305 R), the Creg-ny-Baa traffic-control warning with its red plate (54,425 L) and the
57,540 L / 57,542 R 40s. Symbols marked ESTIMATED in the notes where the frame shows the board but not the symbol's way.

New columns in `data/sign_audit.csv`: `board` (yellow / black: the face on a backing board, `signs.Signs.boarded`,
1.25 x the face wide, ESTIMATED from the Kirk Michael 30 at 468.6 s), `above` (one_way or stop, a face stacked above on
the same post) and `plate` (text beneath on the board, lines split by `/`, `red:` = white on red). Keep rows with a board
redraw the kept rule sign on it: the Snugborough 30s (3,587 L/R), Glen Vine (5,607 L/R), Sulby (32,639 L/R); add rows
12,203 L / **12,213 R (Ballacraine: the 30 on the right rendered without its board in 0.26.0)**, 26,910 L, 39,510 R and
40,211 R (also one-way above, the 2023 film 839.8 s) now have board yellow. New faces in `pipeline/sign_faces.py`:
`backed`, `one_way` (diagram 652 / 810), `no_entry` (616), chevron colour `black_yellow`. New audit types (film mode
only, no rule makes them): `mandatory_signs` now also keep_left, one_way, no_entry; `other_warnings` (sign `warning`,
text = the symbol: children, slippery, hump_bridge, danger).

Left for later: plates the frame shows but cannot read are not drawn (the children sign's plate at 6,385 L, the Kirk
Michael 30's plate); the white square boards with a black band at 41,315 / 41,324 L (meaning unsettled); the 20,909 R
roundel by the bridge (number unreadable).

## 14 Dec: film pads round sign posts (review-v0.27.0 finding 4, 0.29)

Since 0.29 a film pad "round a sign post" is drawn only round a sign the build draws within 15 m on its side
(`config/dressing.yaml` `race_day.sign_pads`). 13 of the 20 such pads in 0.27.0 stood alone. Why the audit and the
reverse check missed their signs: the reverse check reads only `data/roadside_survey.csv` `road_sign` rows whose notes
name a regulatory kind, and the pads live in `data/raceday_survey.csv`. Of the 13: five were already drawn by the reverse
check's add rows (in staging after 0.27.0: 11,090, 14,102, 26,907 R), two of them 15-16 m off their own pad (11,700 and
45,945 L); one was a club board logged as a road sign of no regulatory kind (the Douglas Rugby Club board, survey
2,012 R); one a roundel pair logged "not legible" (34,933 L / 34,938 R); two a plate and a board the survey never logged
(3,322 R, 29,015 R); two pads round a timber pole and a lamp column logged "on post" (532 R, 1,192 L, Harrison 2025);
one no padded post at all (the Bungalow 49,553 L).

Full-resolution frames, 2023 film first, then Harrison 2025 (frames in the scratchpad, not committed):

| station | side | what | film | seen / estimated |
| --- | --- | --- | --- | --- |
| 1,999 | R | Douglas Rugby Club board (`board`): white, silver frame, maroon crest and DOUGLAS RUGBY CLUB, black arrow left on a foot strip; two posts behind the wall | 2023 58.5-59.2 s | SEEN; size, lower edge and the crest's shape ESTIMATED; the strip's small text not drawn |
| 3,322 | R | small white plate on a thin post beside the red pad (`board`, plain) | 2023 93.3 s | post SEEN; face ESTIMATED (not readable) |
| 29,015 | R | faded brown board on one grey post in the hedge (`board`, plain) | 2023 593.3 s | board SEEN; face ESTIMATED (not readable) |
| 34,938 | L | red-ringed roundel, the white pad round its post (`speed_terminal` 40\|50) | 2023 705.5 s | sign SEEN; number ESTIMATED |
| 34,938 | R | the pair's other roundel (`speed_terminal` 40\|50) | 2023 705.4 s | sign SEEN; number ESTIMATED |
| 11,692 | L | the slippery-road triangle on its yellow board, moved from 11,700 onto the pad's post | 2023 237.2 s | as the reverse check |
| 45,936 | L | the bend-left triangle on its yellow board, moved from 45,945 onto the pad's post | 2023 953.7-954.0 s | as the reverse check |

`data/raceday_survey.csv`: 532 R now reads "on telegraph pole" (Harrison 26.4 s: a Monster pad round a timber pole) and
1,192 L "on lamp column" (2023 35.2 s: a MOTUL pad round a lamp column), so the pads are drawn on what they wrap.

New add type `other_boards` (sign `board`, `config/signs.yaml` `sign_audit.modes.other_boards`; `rule` = none): a
non-road board drawn plain (`sign_faces.draw_board`), its `text` a spec `WxH;bg=..;fg=..;frame=..;lines=A/B;arrow=left;
crest=1;off=2.0` (`sign_faces.parse_board`); only what the film reads is drawn. Local venue boards may be reproduced
(branding exception, CLAUDE.md).

The check now covers the pads: `python pipeline/sign_reverse.py --pads` (`lone_pads`, `tests/test_sign_reverse.py`)
lists every med/high film pad round a sign post with no drawn sign (any kind: audit keep/add rows, hand rows, direction
signs, TT corner boards, `own_pole`) within 15 m on its side, unless `data/sign_audit_reverse.csv` has a `pad` row for
it. Four such rows: 1,773 R (tied to the Quarterbridge corner board, duplicate), 1,778-1,933 R Harrison (the lamp-column
pads, duplicate), 6,458 L (a dark plate edge-on at the Glen Vine crossing, not legible), 49,553 L (no padded post,
survey error). Left: the 34,938 number (check with a photo); the 1,773 R small plate before the Quarterbridge board.
