# Rule-made road signs against the onboard films (14 Dec 2026)

Chris, 14 Dec 2026 (card): extend the film-only rule of the direction-sign audit (`docs/direction-sign-audit.md`) to the
speed-limit terminals and repeaters, the bus stops, the warning signs (bends, junctions, chevron boards, school signs,
give-way and stop signs on the course) and the other rule-made signs of `pipeline/signs.py`. Keep a sign only if an
onboard film shows one there (within about 30 m, on that side). Known false: a "60" roundel at Ballacraine and a "40"
repeater at Braddan. Not in this audit: the TT corner boards and mile boards (race data), the give-way road paint, the
direction signs and street plates (their own audit), the hand rows of `data/signs_manual.csv`.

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
