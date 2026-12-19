# Race-week dressing audit for T-105 (19 Dec 2026)

Research for T-105: what the model holds, what `race_day.life: false` switches off, and what the race films show
that nothing covers. Data: `data/race_dressing_audit.csv` (471 rows, each SEEN with film and time; columns `survey_rows`,
`covered`, `v0404`, `prominence`). Build counts from `out/backup/build_lap_v0.40.4` (build log, `dressing_items.csv`,
`landmarks.csv`, `objects.csv`). Frames, sheets, crops, renders: `work/race_dressing_t105/` (private, not committed).

## 1. Inventory: what the model has and draws today

Survey rows and metres (h/m/l = high, med, low) from `data/raceday_survey.csv`; "drawn" from the v0.40.4 build log.

| Kind | Survey rows (h/m/l), metres h+m | Drawn in v0.40.4 | Gate | Model |
| --- | --- | --- | --- | --- |
| Red-and-white padded modules | 14/13/14, 1,198 m | blocks 1,336 m | `race_day.survey_barriers` (on; life does not gate it) | boxes 1.05 x 0.55 m, red/white stripe texture |
| Air fence | 42/22/10, 2,637 m | 1,616 m, plus 326 m of padded boards | survey_barriers | extruded pillow 1.2 x 0.7 m, plain colour; printed only where boards merge |
| Straw/wrapped bales | 17/23/12, 322 m | bale runs 142 m, 15 single bales, 11 config `round_bales`, 6 wrapped blocks, 6 white bags | survey_barriers, `round_bales`, `wrapped_blocks` | 16-sided smooth drum, glossy wrap; white blocks as boxes |
| Tyre stacks | 2/1/2 (5 rows) | 5 (log), 2 placed rows (29,780 R, 40,987 L) | survey_barriers (single things) | one black 8-sided drum, 0.62 m across |
| Padding on poles and objects | 55/53/45 (153 rows) | 66 film pads and 52 lamp pads | `film_padding` (only needs `film.enabled`) | 8-sided sleeve, 3 bands; plain colour |
| Yellow / grey crowd barriers | 92+2 / 33+6 / 23, 3,902 m | panels 3,124 m (119,508 triangles, the heaviest race kind) | survey_barriers | open steel panels, mesh |
| Sheeted fence | 3/7/4, 426 m | fence 258 m, sheet 152 m (+302 m by row) | survey_barriers | slab or board |
| Boards and banners | 59/18/23, 2,950 m | boards 1,900 m (26 banner runs, 7 printed) | survey_barriers, `banner_boards` | board 1.0-1.2 m; partner hoarding art |
| Tape | 2/7/2, 237 m | 220 m (80 m drawn as wire, Bungalow) | survey_barriers | thin strip |
| Marshal huts (film) | 17/18/13 (48 rows) | 0 film huts | `race_day.life` (off) | `marshal_hut`: timber shed, cabinet, caravan, sentry box |
| Marshal posts (film) | 20/13/4 (37 rows) | 0 film posts; 0 corner-rule posts | `race_day.life` (off) | `marshal_post_board`: white board on 2 posts, bench |
| Older-log posts and huts (`roadside_reference.csv`) | 17 posts, 6 huts | **14 posts and 10 huts drawn** | `scenery.race_day` only: life does not reach them | as above |
| Landmark huts and stands | n/a | about 20 huts and shelters, 4 stands, timekeepers' box | `config/landmarks.yaml` | modelled buildings |
| Scaffold platforms | 13/18/13 (44 rows; about 9 builders') | 0 | `race_day.life` (off) | `tv_tower(h=3.2)`: legs, deck, rail |
| TV towers / camera platforms | 0/1/0 and 0/0/1 | 0 (14 rule towers also off) | `race_day.life` (off) | `tv_tower(h=6)` |
| Stands (scaffold seating) | 11/4/0 | landmarks only (Glen Helen terrace, Creg x3, Hillberry) | the enclosures rule is off with life | landmark models; no film-stand generator |
| Big screens | 3/1/1 | 1 trailer screen (57,775 R) plus the Grandstand screen (`config/track.yaml`) | `film_screens` (on) | box trailer with a dark panel |
| Footbridges | 7/0/1 | 5 landmarks (418, 37,576, 38,406, 49,741, 59,144) | landmarks | modelled |
| Flag panels | (config `seen`) | 4 | `flag_panels` | grey cabinet on a post |
| Speakers | 1/0/0 | 0 | no generator | none |
| Tents, gazebos, toilets, vans, cars, campsites, people, flags | 1,267 people rows, etc. | 0 | `life` / `crowds.yaml enabled` (off) | stays off (Chris, 19 Dec) |

Points for T-105: `life: false` already leaves the whole barrier family on (blocks, air fence, bales, tyres, pads,
panels, sheeting, boards, tape); it switches off only the film's huts, posts, scaffold, towers and tents and the rule
posts, towers and enclosures. Leak: the older log's 14 posts and 10 huts are drawn whatever `life` says. 15 of the 48
film hut rows stand within 60 m of a landmark hut, which `film_furniture` already skips.

## 2. The film pass

**Method.** Sheets cut at stations placed by the checked alignment (`tools/film_survey.py Alignment`). 2023 onboard:
every 20 m within 110 m of each of the 88 named corners, over 0-2,200 m and past 59,400 m, every 60 m elsewhere
(1,657 frames, 332 sheets of five 1280-px bands). Harrison 2025: every 30 m at corners, 150 m elsewhere (873 frames,
219 sheets). Four readers, one quarter each, read every sheet of both films in station order and cut 77 full-resolution
crops. The 2023 trailing camera sees about 60 m ahead, so the 20 m steps are effectively frame by frame; on 60 m steps
a small object in view for under about 40 m can be missed. Station error about 20 m; Cronk-ny-Mona rows moved 50 m
back and Nook rows 23 m on for the known anchor errors.

**Coverage, honestly.** Harrison's roll, fairing and glare hide the roadside in most rural frames: it confirms 2023
sightings in villages and at corners and is not an independent survey (13 rows are 2025-only). 2023 blur or deep shade
hid 10,040-10,160, 11,060-11,180, 11,920-12,140, 12,620-12,720, 21,280-21,600, 24,920-25,600 and small items at
59,560-59,960. The 2025 anchor is broken at 260-410 m (one place in all frames).

**Finds by kind (471 rows; h/m/l):**

| Kind | h | m | l | Drawn | Not drawn | Off (life) | Survey has a row within 40 m |
| --- | --- | --- | --- | --- | --- | --- | --- |
| padding at an object | 34 | 36 | 17 | 56 | 31 | 0 | 67 |
| mouth closure (barriers, blocks or boards across a side road) | 28 | 38 | 8 | 62 | 12 | 0 | 62 |
| bale group | 21 | 27 | 5 | 21 | 32 | 0 | 24 |
| marshal post board | 1 | 24 | 25 | 4 | 37 | 9 | 13 |
| air fence at an object | 42 | 5 | 0 | 41 | 6 | 0 | 42 |
| scaffold platform (marshal or spectator) | 16 | 14 | 4 | 4 | 16 | 14 | 22 |
| marshal hut | 8 | 14 | 4 | 6 | 12 | 8 | 13 |
| red-and-white blocks / barrels | 12 | 10 | 3 | 23 | 2 | 0 | 24 |
| permanent shelter | 8 | 4 | 2 | 7 + 7 to check | 0 | 0 | 9 |
| flag panel | 1 | 6 | 0 | 0 | 7 | 0 | 0 |
| footbridge | 5 | 0 | 0 | 5 | 0 | 0 | 3 |
| tyre stack / tyre wall | 3 | 0 | 1 | 3 (see 4) | 1 | 0 | 3 |
| scaffold tower, camera platform, TV tower | 4 | 0 | 1 | 2 | 3 | 0 | 2 |
| big screen, speaker pole, timing hut, container, catch fencing | 7 | 6 | 2 | 10 | 3 | 0 | 9 |
| other (TT corner boards, A-frames, unclear) | 7 | 5 | 16 | 0 | 28 | 0 | 0 |

"Drawn" = a v0.40.4 item of that family within 40 m on that side, a landmark, or a med/high survey row of that
family the barrier generators draw. It does not establish the object's form (a pad round The Raven's corner may be a
straight run). The survey column counts rows only.

**By section** (rows / drawn / not drawn / off): 1A 59/31/23/5, 1B 44/23/20/1, 1C 35/20/13/2, 2A 29/9/17/3,
2B 34/7/25/2, 2C 28/11/14/3, 3A 25/16/7/2, 3B 57/39/17/1, 4A 51/31/18/2, 4B 31/13/15/3, 4C 34/17/11/6, 4D 44/25/18/1.

Most not drawn: 2B, 1A, 1B and 2A: mostly scaffold marshal platforms with red boards (about 14,440, 16,060, 18,230,
19,620, 24,130-24,240) and wrapped bales at gate and wall ends.

## 3. The 30 most prominent missing pieces

These are med or high confidence and not drawn, or off with life. The ranking is an ESTIMATED prominence: the size in
view divided by (1 + the set-back), so long pieces near the kerb come first. "Survey" says whether a survey row
already stands within 40 m.

| # | Place, station, side | What (set-back, length) | Conf., film time | Now |
| --- | --- | --- | --- | --- |
| 1 | Glencrutchery Rd 60,200-60,330 L | blue foam pads round 4 pavement lamp posts (1 m, 130 m) | med, 1,256.3 s | not drawn, no row |
| 2 | Appledene 9,985-10,060 L | white sheeted padding on the wall face, blue end block (0.2 m, 75 m) | med, 206.8 s | not drawn, no row |
| 3 | Ballaugh 27,565-27,620 L | Metzeler blue padding on wall and fence after the bridge (kerb, 55 m) | high, 567.3 s | not drawn (row low/2025) |
| 4 | Ballaugh 27,555-27,600 R | Metzeler padding on the wall after the Raven (kerb, 45 m) | high, 566.7 / 2025 463.2 s | not drawn, no row |
| 5 | Glencrutchery Rd 60,085-60,170 R | blue pads on lamp posts (85 m) | med, 1,254.1 s | not drawn |
| 6 | Kirk Braddan 2,700-2,830 L | tiered terraces in the churchyard behind the air fence (3 m) | med, 81.0 s | off (life) |
| 7 | Glencrutchery Rd 60,215-60,235 R | yellow panels closing a side-road mouth | high, 1,256.3 / 1,040.8 s | not drawn |
| 8 | Ballaugh Bridge 27,500-27,520 L | Metzeler padding on the parapet facing the jump | high, 564.5 / 460.9 s | not drawn, no row |
| 9 | St Ninian's 395-430 R | Monster air fence along the corner kerb | high, 22.0 / 24.7 s | not drawn, no row |
| 10 | Milntown exit 36,750-36,775 L | air fence with a white end block | med, 743.7 s | not drawn, no row |
| 11 | Barregarrow bottom 20,880-20,900 R | 6 white padded blocks (wrapped square bales) at the kerb | high, 434.8 s | not drawn, no row |
| 12 | Grandstand 10-90 L | scaffold bleacher stand behind the wall, 4 m high | high, 13.1 / 22.0 s | off (life) |
| 13 | Milntown-Schoolhouse 37,040-37,060 L | low air fence or sheeted pads, outside of the bend | med, 749.5 s | not drawn |
| 14 | Union Mills approach 3,705-3,718 L | yellow barriers across a side-road mouth | high, 99.9 s | not drawn, no row |
| 15 | Black Dub 14,690-14,710 L | blue air fence outside the right-hander | med, 307.0 s | not drawn, no row |
| 16 | Schoolhouse approach 37,170-37,185 L | crowd barriers across a side-road mouth | high, 752.7 s | not drawn, no row |
| 17 | Park Avenue 225-235 R | yellow barriers across the mouth | high, 18.4 s | not drawn, no row |
| 18 | Crosby 6,445-6,458 L | yellow barriers across a side-road mouth | high, 148.1 s | not drawn, no row |
| 19 | Union Mills approach 3,845-3,858 R | yellow barriers across a mouth | med, 102.3 s | not drawn, no row |
| 20 | Kirk Michael-Rhencullen 24,130-24,240 L | two tiered scaffold stands with a red banner (5 m) | high, 501.9 s | off (life) |
| 21 | Glencrutchery Rd 185-195 R | yellow barriers across an opening | med, 17.6 s | not drawn, no row |
| 22 | Kirk Michael north 23,730-23,745 L | white padded blocks against a house front | med, 494.5 s | not drawn, no row |
| 23 | Ballaspur exit 12,575-12,595 L | 4 black round bales behind the blue pad | med, 259.6 s | not drawn, no row |
| 24 | Highlander approach 8,562-8,572 L | mesh barrier and sign stand across a lane | med, 179.0 s | not drawn, no row |
| 25 | Glencrutchery Rd 215-260 L | scaffold seating stand behind the wall | high, 18.4 / 24.1 s | off (life) |
| 26 | Kirk Michael 22,915-22,917 L | 3 round bales on end between the blocks and the blue run | high, 479.6 s | not drawn, no row |
| 27 | Halfway House 8,135-8,165 L | two-tier scaffold viewing stand, Monster banners | high, 173.0 s | not drawn, no row |
| 28 | Bray Hill 600-650 L | scaffold bleachers in Hillary Park behind Heras fence | high, 25.4 s | off (life) |
| 29 | Ramsey Hairpin 39,375-39,385 R | large campaign board on legs | high, 813.2 s | not drawn, no row |
| 30 | Lambfell 16,170-16,175 R | round bale on its side beside a white wrapped block | high, 347.1 s | not drawn, no row |

Just outside the 30: marshal scaffold platforms with red boards (14,440 R, 19,620 R, 24,450 R), the Gooseneck
scaffold tower (40,975 L, high), the sentry box before Governor's (59,805 L, high, in no survey), 7 flag panels the
config `seen` list lacks, and 12 marshal huts neither drawn nor landmarks (8 of them survey rows held off by life).

## 4. Quality notes: v0.40.4 beside the 2023 film

Renders: `tools/render_offline.py --triple --res 1280x720 --height 0.9`, beside the 2023 frame at the same station
(`work/race_dressing_t105/renders/cmp_<station>.jpg`). The framings differ: these judge form and colour, not placing.

- **Gooseneck (40,955; film 860.5 s).** The film shows about six upright black tyre stacks at the wall end, about
  1 m tall, with a scaffold tower behind. The build draws four 1.2 m glossy round bales lying along the road, which
  read as oil drums, beside one small 8-sided "tyre stack". Verdict: **primitive and the wrong object**. The tower is
  missing.
- **Governor's island (59,840; 1,240.0 s).** The film shows a ring of about 12 flat black tyres round the island,
  with Arai padding on the right. The build shows a grey cube (the pillar), a small blue post and partner hoardings;
  there is no tyre ring. Verdict: **missing**. The row is logged as one bale.
- **Quarterbridge (1,925; 53.9 s).** The film shows a long low red MOTUL air fence that sags with the print, and a
  round Motul sleeve on the lamp post. The build shows a short plain red slab and a tall square red column. Verdict:
  **primitives**: flat colour, square section, no print and no taper.
- **Kirk Michael (22,815; 476.7 s).** The film shows the hedge at the kerb, then 4-5 black bales stood on end, then
  low red-and-white modules further on. The build shows tall grey-and-red slabs starting at the camera. They read as
  painted concrete rather than padding. Verdict: **semi-real**: the run starts too early (the config `extra` row from
  22,800), and the bales are not seen.
- **Parliament Square (38,200; 778.0 s).** Yellow panels **real** at range; the blue air fence faceted blobs, **primitive**.
- **The Nook (59,545; 1,230.1 s).** The white blocks and two black bales across the A18 mouth are boxes and drums.
  They read acceptably at 30 m. The film's orange arrow board on legs at the mouth is missing.
- **Braddan (2,620; 75.8 s).** The film shows a low navy Metzeler air fence leaning out over the kerb. The build
  shows a white "RL360" board run (from the hoarding art set) and a flat blue sheet. Verdict: **reads as signboards,
  not padding**. The colour is wrong, from the hoarding rotation.
- **Windy approach (52,105; 1,076.1 s).** The film shows a timber sentry box beside the bend sign (52,140 L, survey
  high). It is held off by life, so the build has the sign alone. The landmark hut beyond reads well.
- **Hillberry (57,745; 1,185.4 s).** Trailer screen a black panel on a box, **plausible**; the stand (landmark) real.
- **Guthrie's (43,000; 904.6 s).** The film shows rounded white tops on a black-yellow-black faced wall. Two readers
  logged these as white wrapped bales. `data/mountain_white_walls.csv` reads them as whitewashed culvert walls with
  rounded coping, bare in race week. The build draws the walls. The audit marks these rows as drawn (walls). A close
  frame is needed to settle bales or coping.

**Summary.** Read as real: yellow panels, landmark huts and stands, footbridges, printed board runs. Read as
primitives: plain air-fence pillows and blobs, square pole pads, oversized glossy round bales, the single tyre drum,
white boxes. No model at all for what the films show most often at corners: tyre walls, rings of flat tyres, upright
bale stacks, scaffold marshal platforms with a red board, sentry boxes, arrow boards.

## 5. What could not be judged, and what a second look should cover

- Harrison 2025 is a weak second witness, so many med rows rest on one 2023 frame; another race-week onboard with a
  level camera would lift them to high.
- Not read frame by frame: the open road (2023 every 60 m, Harrison every 150 m) and the blurred 2023 stretches above.
  A 20 m re-read would matter most at Glen Helen to Cronk-y-Voddy (14,500-17,200), Barregarrow to Kirk Michael
  (20,300-22,700) and the Mountain Mile (43,750-45,450). Station error is about 20 m, worse near Glen Helen (the films
  about 150 m apart) and at 260-410 m in the 2025 film.
- The 25 low marshal-board rows and 16 low "other" rows are small and unreadable; they are below the T-105 bar.
- Open: are the Guthrie's white tops bales or coping? Is the Bedstead footbridge (59,150) temporary or permanent?
  Neither film settles either. Not checked here: whether the drawn padding and air-fence rows have the object's form
  (a sleeve round a pole, a pad on a wall end) rather than a straight run.
