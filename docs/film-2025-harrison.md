# Film reference: Dean Harrison onboard, Honda Fireblade (official, uploaded 1 May 2026)

Credit: Isle of Man TT Races, official onboard, YouTube skaxGKSs9mI. Reference for observation only:
nothing from the film is copied, no logo or sign artwork is reproduced, sponsor boards are described
by colour only. The film and its frames stay in `work/video_harrison/` (not committed).

Logged 11 Dec 2026 from 1 frame per second (1,075 frames), all of them viewed, plus about 50
sub-second frames at the places in section 2.

**Marking.** "seen" = visible in a frame at the video time given. "estimated" = a size, distance or
station worked out from what is seen. Sides are as the rider sees them (L/R, race direction).

## 0. The film in short

- One uncut lap, **standing start**. The bike is stationary on Glencrutchery Road from 0:09 to 0:12.0,
  launches at 0:12.0, and passes the same point at 17:28.9. Lap in the film: 17:16.9 (about 131.0 mph).
- Camera: very wide fisheye behind the screen; it leans with the bike. Heavy sharpening and wide
  dynamic range: colours are exaggerated, small text is unreadable, sizes are judged against the lane
  width (estimated, about +-30 %).
- Dry, sunny, leaves full: late May or June. Crowds, marshals and full race dressing are present, and he
  catches another rider at 6:57 (Rhencullen), so this is a practice, qualifying or race session.
- **Year: not settled by the film.** Harrison rode the Honda in 2024 and 2025. No board I can read dates
  it (the "MD's" board, new for 2025, was not identified; see 2d). The Creg Willey's Hill surface does not
  settle it either (2h). Treat as "2024 or 2025" until a readable board or the session is identified.
- **Start line assumption.** Station 0 is taken as the launch point. At that point the Grandstand is still
  ahead: the tower passes 4.2 s after launch, estimated 70 to 90 m on. `config/track.yaml` puts the pit
  wall at -160 to -10 m, so in the model the Grandstand is *before* the line. One of the two is out by
  about 100 m or more, or riders in this session launched from a point before the timing line. Check
  against the map before using any station under 300 m from this log (see 2j).

## 1. Anchors

`work/video_harrison/anchors.csv`: 32 rows (30 named places, the start and the finish), from 0 to 60,796 m.
The longest gap is 4.9 km (Guthrie's to the Verandah); the next longest are 4.8 km (Ballaugh to Sulby
Bridge) and 4.6 km (Kirk Michael to Ballaugh). All 15 places asked for are anchored.

| Video | Place | Station m | Time accuracy |
| --- | --- | --- | --- |
| 0:12.0 | Start (launch from rest) | 0 | 0.3 s |
| 0:25.05 | St Ninian's crossroads, footbridge (soft) | 550 | 0.1 s; station +-40 m |
| 0:49.0 | Quarterbridge | 1,948 | 0.7 s |
| 1:04.0 | Braddan Bridge (the left; right at 1:07.5) | 2,626 | 1 s |
| 1:29.0 | Union Mills | 4,184 | 1 s |
| 1:57.0 | Ballagarey | 5,940 | 1 s |
| 2:17.0 | Crosby | 7,600 | 2 s |
| 2:41.0 | Greeba Castle | 9,314 | 1.5 s |
| 3:29.0 | Ballacraine | 12,264 | 0.7 s |
| 4:34.0 | Glen Helen | 15,522 | 1.5 s |
| 5:07.0 | Sartfell (Cronk-y-Voddy crossroads) | 17,500 | 1.5 s |
| 5:32.0 | Handley's | 19,114 | 1.5 s |
| 5:50.0 | Barregarrow (top) | 20,310 | 1 s |
| 6:30.0 | Douglas Road Corner | 22,852 | 1 s |
| 7:40.0 | Ballaugh Bridge | 27,474 | 0.5 s |
| 8:50.0 | Sulby Bridge | 32,244 | 0.7 s |
| 8:57.0 | Ginger Hall | 32,542 | 1 s |
| 10:33.5 | Parliament Square | 38,162 | 0.7 s |
| 11:05.0 | Ramsey Hairpin | 39,342 | 0.7 s |
| 11:46.0 | Gooseneck | 40,950 | 1 s |
| 12:20.0 | Guthrie's Memorial | 43,066 | 2 s |
| 13:39.0 | Verandah | 47,970 | 2.5 s |
| 14:07.0 | Bungalow (tram crossing at 14:07.5) | 49,594 | 0.7 s |
| 14:50.0 | Windy Corner | 52,212 | 1.5 s |
| 15:24.5 | Kate's Cottage | 54,262 | 1.5 s |
| 15:45.0 | Creg-ny-Baa | 55,446 | 0.7 s |
| 16:08.0 | Brandish | 56,910 | 1.5 s |
| 16:21.0 | Hillberry | 57,838 | 1 s |
| 16:41.0 | Signpost Corner | 58,890 | 0.7 s |
| 16:48.0 | Bedstead footbridge | 59,170 | 0.3 s |
| 17:07.0 | Governor's Bridge | 59,866 | 0.7 s |
| 17:28.9 | Finish (same point as the launch) | 60,796 | 0.3 s |

**Stations of observations** are straight-line interpolation in time between neighbouring anchors (the
first 550 m use a standing-start curve). Accuracy (estimated): within about 50 m near an anchor,
100 to 200 m mid-stretch, up to 300 m in the middle of the Mountain between Guthrie's and the Verandah.

**Checks that the anchoring holds** (computed): average speed between every pair of anchors is 37 to
83 m/s, slow where the corners are slow. Features placed by interpolation land on rows already in the
data: the tram crossing at 49,620 (log: 49,580 to 49,680); painted kerbs at 50,780 (road markings:
50,770 to 50,870), 54,230 (54,200 to 54,250), 13,640 (13,700 to 13,800) and 8,780 (8,950 to 9,050).

`work/video_harrison/observations.csv` holds 122 placed observations (video_s, station_m, side,
feature, notes, confidence), using the feature names of `pipeline/video_reference.py`.

## 2. The open 2025 questions

### 2a. Start straight, Grandstand, Noble's Park stand, Bray Hill footbridge

| Video | Station (est.) | Side | Seen | Confidence |
| --- | --- | --- | --- | --- |
| 0:09-0:12 | 0 | R | Launch point: cream two-storey house and a low stone wall on the right, lamp posts, marshals on the pavement. Grandstand ahead on the left | high (seen); station by assumption |
| 0:14-0:16.5 | 30-90 | L | Grandstand: red wall at road level, tiered stand, a row of flag poles along the top. Control tower passes at 0:16.2 | high |
| 0:14.5 | 40 | R | Black timber-clad two-storey cabin behind a mesh fence | high |
| 0:13-0:18 | 20-170 | B | Sponsor boards about 1 m high, continuous on both sides, in runs of one colour: black, red, blue, yellow, black | high |
| 0:15.8 (and 17:30) | 60-80 | R | **Big LED screen** on a scaffold frame, directly opposite the Grandstand, about level with the tower. About 8 m wide by 5 m high, top about 9 m up (estimated). Its face is turned towards the Grandstand and angled up the road, so an approaching rider sees the picture | high |
| 0:17.5 | 130-150 | R | Second tall structure, dark blue with a large sponsor front, about 8 m high: the back of another screen or a tower | medium |
| 0:17.5-0:18.1 | 130-170 | L | Pit lane with the refuelling rigs, behind sponsor boards | high |
| 0:18.4-0:19 | 170-230 | L | Long low white-roofed, open-fronted structure with feather flags, beyond the pit exit, in Noble's Park. It faces the road. Could be the Noble's Park stand or a hospitality unit | low |
| 0:18.5-0:20 | 180-250 | R | Cemetery wall, gate pillars, monuments; mature trees both sides | high |
| 0:22.5 | 390 | R | Scaffold tower with a blue banner behind a tall hedge | medium |
| 0:23-0:24.2 | 420-490 | L | Spectators behind a wall under trees, red banner at the crossroads corner. **No grandstand seen on the left at about 400 m** | medium |
| 0:24.7-0:25.1 | 550 +-40 | B | **Bray Hill footbridge: present.** Steel lattice span with a stair tower each side, a dark blue sponsor banner along the span, clearance estimated 5 to 5.5 m. It stands immediately past the St Ninian's signals: the school frontage (L, 0:25.3 to 0:26.1) and the fuel station canopy (R) both come *after* it | high (seen); station medium |

So for the model: the screen opposite the Grandstand is real (`grandstand.scoreboard` is disabled and
nothing stands there); the footbridge belongs at the crossroads end of the school, about 550 m; the
Noble's Park stand is not confirmed at 400 m L.

### 2b. Barriers

No loose straw bales and no bare straw were seen anywhere on the lap. What is seen:

| Kind | Where (video, station est., side) | Colour and size (estimated) |
| --- | --- | --- |
| Sponsor board runs, rigid, continuous | Start straight 0:13-0:18 B; Quarterbridge 0:46-0:49 R and ahead; Braddan 1:05-1:06 L and ahead; Ramsey Hairpin 10:58-11:08 round the outside; Creg-ny-Baa 15:44-15:46 R (on a fence up the bank); Governor's Bridge 17:05-17:13 B | about 1 m high; one colour per run: red (Quarterbridge, Hairpin), blue (Braddan, Governor's), black (Creg), mixed at the start |
| Sheeted barrier runs | Ballagarey exit 1:58, 6,020 R; Greeba Castle exit 2:45, 9,560 R | plain blue sheet over a block barrier, about 1.2 m high, 30 to 40 m long, hard against the hedge or wall |
| Printed padded barrier | Union Mills 1:32, 4,370 L | yellow cover with black print, about 1.5 m high |
| Single wrapped blocks | 4:08, 14,220 L (wall end); 6:12, 21,710 L | plain blue, about 1.2 x 1 x 0.6 m |
| Pole and wall-end pads | 0:26.4, 630 R (lamp post); 0:32, 960 R (wall end and pole); 0:51, 0:55, 0:57, 2,040-2,290 R (lamp posts); 0:24.8 signal pole | red or black sponsor-printed vinyl, about 2 m high, wrapped round the post |
| White faces with a yellow band | 12:24, 43,310 R; 12:36, 44,060 R | white wall or white-sheeted face about 2 m high, 30 to 50 m long, yellow band at mid height. Cannot tell paint from sheeting |
| Low black blocks with white tops | Gooseneck 11:45, 40,930 R; Signpost 16:41, 58,890 R | about 0.5 m high, in a row behind the painted kerb |
| Pedestrian barriers | 0:28, 720 L (red-white); 10:36-10:39, 38,290 L (yellow); Ballaugh 7:38 L (red) | steel crowd barriers closing side roads and pavements |

Confidence: high that the kinds and colours are as listed; medium on heights. Air fence against foam
cannot be told apart at this resolution: the runs listed as "sheeted" keep a flat face and square top.

### 2c. Digital red-flag panels

Seen with medium confidence once, low confidence twice. They are dark and small in a fisheye frame, so
most of the 41 are not found by this log.

| Video | Station (est.) | Side | Seen | Confidence |
| --- | --- | --- | --- | --- |
| 15:40 | 55,160 | R | Dark grey portrait panel on a single post on the verge, face towards the rider, unlit, with a fine grid texture. About 1 m wide by 1.3 m high, foot of the panel about 2.5 m above the road (estimated). About 290 m before Creg-ny-Baa | medium |
| 13:10 | 46,170 | L | Dark square on a post on top of the bank, in a left-hander | low |
| 12:30 | 43,690 | L | Scaffold marshal platform with flags; a dark panel edge-on beside it | low |

Marshal points otherwise show: people in orange, a white post or hut, and on the Mountain scaffold
platforms (12:30 L, 14:07 L at the Bungalow).

### 2d. Corner and milestone boards

Seen clearly five times: 3:10 (11,100 L), 4:58 (16,960 L), 6:27 (22,660 L, before Douglas Road Corner),
16:04 (56,660 R, before Brandish), 17:04 (59,760 L, before Governor's Bridge). Probably also 14:04
(49,450 L, Bungalow).

What they look like (seen): a tall portrait board on a post on the verge, 1 to 2 m from the road edge.
A **dark navy band across the top** carrying a small white mark; the **body is orange-red** with one
large white curved stroke running top to bottom; a **dark band at the foot** with small white lettering.
Size estimated 0.7 m wide by 2.0 m high, foot about 1 m above the ground. All five are the same design.
The lettering cannot be read, so the names, "MD's" and "Duke's" are **not confirmed** from this film. No
board was picked out between Guthrie's and the Mountain Mile (12:20 to 12:45), where "MD's" should be.

This differs from `config/signs.yaml` `course_boards` (white plate, orange band at the top, black
lettering): in the film the orange is the body, and the top band is dark. Confidence high on the colours
and layout, low on the wording. Milestone boards were not identified.

### 2e. Mountain Mile (12:33 to 13:08, about 43,900 to 46,100)

- **Fences (seen, medium confidence):** nothing stands at the road edge. A post-and-wire stock fence is
  still there on both sides, set back an estimated 5 to 15 m across open verge (12:45, 44,620; 12:55,
  45,240). Further on the fence posts come close to the road on the left bank (13:20 to 13:28, 46,800 to
  47,300) with tall dark poles at intervals.
- **Verge marker posts (seen, high):** black and white banded posts with a red band near the top, about
  1 m high, about 1.5 m from the right edge, at 12:53, 12:58, 12:59, 13:01, 13:04, 13:05 (45,100 to
  45,900): spacing estimated 60 to 120 m. The same posts at 14:18 to 14:22 (50,300 to 50,500) and 15:02
  to 15:07 (53,000 to 53,300).
- Other: stone-faced bank with wire mesh at 12:50 (44,930 L); a stone wall on the left at 13:00 (45,550);
  no crowd on the Mile; white edge lines and a broken centre line.

### 2f. Casey's, Brandywell, Creg-ny-Baa, Tower Bends

- **Casey's:** I could not place Casey's from the data (it is not in `data/pace_notes.csv`). The only low
  kerb with no fence seen on the Mountain is a low white kerb inside a left-hander at 12:17 (42,880 L),
  just before Guthrie's. Low confidence that this is it.
- **Brandywell (14:25 to 14:28, 50,700 to 50,900):** black and white painted kerb inside the left, fence
  posts behind. **No chevron boards seen** at 1 frame per second (low confidence that there are none: they
  would be on the outside, which the lean hides).
- **Creg-ny-Baa (15:43 to 15:46):** black sponsor banners on a fence along the inside bank (R), black and
  white kerb at the apex, crowd on the left bank for the 400 m before (15:36 to 15:43) and after, a
  scaffold frame on the left at 15:42, the pub and a stand ahead on the outside. The junction barrier
  system cannot be made out.
- **Tower Bends (11:29, 40,280 R):** dry-stone retaining wall about 3 m high, clean and even, behind a
  grass verge about 1.5 m wide. High confidence on the wall, low on "rebuilt".

### 2g. Kerbs painted black and white (seen; station estimated)

| Station | Side | Video | Where |
| --- | --- | --- | --- |
| 800-900 | L | 0:29-0:30 | Bray Hill, long run, with double yellow lines |
| 1,900-1,950 | R | 0:48 | Quarterbridge |
| 2,800-2,900 | R | 1:07-1:08 | Braddan, foot of the railed wall |
| 3,800-3,850 | R | 1:23-1:24 | junction mouth |
| 4,230-4,280 | R | 1:30 | Union Mills (L side there is red-white at 1:31) |
| 5,950-6,000 | R | 1:57 | Ballagarey |
| 8,750-8,820 | R | 2:33-2:34 | right-hand bend with a side road |
| 9,480-9,520 | R | 2:44 | Greeba Castle |
| 11,450-11,490 | R | 3:16 | Gorse Lea |
| 12,200-12,250 | R | 3:28 | Ballacraine |
| 13,600-13,680 | R | 3:56 | before a stone wall |
| 14,020-14,120 | R | 4:04-4:05 | |
| 17,500-17,560 | R | 5:08 | after Cronk-y-Voddy crossroads |
| 17,900-18,200 | R | 5:14, 5:17 | 11th Milestone approach |
| 20,150-20,200 | R | 5:48 | before Barregarrow crossroads |
| 22,850-22,950 | L | 6:30-6:32 | Douglas Road Corner, red-white |
| 27,470 | L | 7:40 | Ballaugh Bridge |
| 29,600-30,250 | B | 8:11-8:21 | Quarry Bends, on the inside of each bend |
| 32,200-32,260 | R | 8:49-8:50 | Sulby Bridge |
| 35,700-35,850 | L | 9:51-9:54 | with white railings |
| 39,050-39,150 | R | 10:57-10:59 | Stella Maris |
| 40,000-40,100 | L | 11:22-11:24 | Waterworks, red-white |
| 40,900-40,960 | R | 11:45-11:46 | Gooseneck |
| 49,450-49,560 | L | 14:05-14:06 | Bungalow |
| 50,750-50,850 | L | 14:26-14:27 | Brandywell |
| 54,200-54,260 | L | 15:24 | Kate's Cottage, red-white |
| 55,430-55,470 | R | 15:45 | Creg-ny-Baa |
| 57,800-57,860 | R | 16:20-16:21 | Hillberry |
| 58,860-58,920 | R | 16:40-16:41 | Signpost |

About eight of these agree with rows already in `data/road_markings.csv` (8,950; 13,700; 29,700; 38,950; 50,770; 54,200; 55,440; 57,720); the rest are new.

### 2h. Road surface and paint

The film is heavily processed, so surface age is low confidence throughout.

- **Glen Helen (4:33 to 4:37, 15,470 to 15,680):** the darkest surface of the section, near black, with
  crisp white lines (seen). Partly in shade.
- **Creg Willey's Hill (4:42 to 4:48, 15,950 to 16,400):** even mid-grey surface, no patches or seal
  lines visible, clean edge line (seen). It does not stand out as darker than the road either side, so
  "brand new" is **neither confirmed nor denied**.
- **33rd Milestone to Kate's Cottage (14:57 to 15:25):** lighter grey, coarse texture visible at 15:13,
  double white centre lines worn but complete (seen). Fits "old surface" (low to medium confidence).
- Patches seen: a repair with a sealed outline at St Ninian's crossroads at 0:24.5 (about 510); mottled
  patching at Parliament Square 10:33 to 10:36 (low confidence).
- Paint: centre and edge lines are complete and bright everywhere. Double yellow lines on Bray Hill and
  through Ramsey. A green cycle-lane surface at 10:17 (37,200 L). Box and hatch markings by the pit
  exit at 0:18. No race-week paint (arrows, "SLOW") was picked out.

### 2i. Footbridges

| Listed at | Film | Confidence |
| --- | --- | --- |
| 500 (Bray Hill, temporary) | **Seen** at 0:25.05, about 550 m, at the crossroads end of the school (2a) | high |
| 37,380 (Ramsey, green lattice) | **Not seen.** Nothing crosses the road in any frame from 10:08 to 10:24 (36,700 to 37,700), including sub-second frames at 10:17 to 10:18 | medium |
| 38,250-38,350 (Parliament Square sponsor bridge) | **Not seen.** Nothing overhead between the Square (10:33.5) and the left-hander after it (10:36 to 10:38) | high |
| 38,420 | **Seen** at 10:41.0, about 38,440: white steel footbridge, stairs both sides, a dark banner along the span, standing by the bus station just before the red terraced houses | high |
| 49,250-49,350 (Bungalow, temporary) | **Seen, but after the tram crossing**: crossing at 14:07.5, bridge overhead at about 14:10, so about 49,780 (+-60). Steel lattice span, stair towers both sides, dark banner | high on the order, medium on the station |
| 59,170 | **Seen** at 16:48: permanent steel lattice footbridge with an arched truss | high |

So Ramsey has one footbridge in this film, not three. The 38,300 landmark and the 38,420 row look like
the same bridge logged twice.

### 2j. Rows of the 2011 log that look wrong now

| Row (`data/roadside_reference.csv` unless said) | Film | Confidence |
| --- | --- | --- |
| 49,250-49,350 temporary footbridge (Bungalow); `config/landmarks.yaml` 49,300 | about 49,780, after the tram crossing | high |
| 38,250-38,350 sponsor footbridge; `config/landmarks.yaml` 38,300 | none there; the bridge is at about 38,440 | high |
| 37,380 green lattice footbridge | not seen | medium |
| 0-600 start straight; `config/track.yaml` `grandstand` | big screen opposite the Grandstand, second tall structure at the pit end; Grandstand lies after the launch point | high (seen); station by assumption |
| `straw_bales` rows that say white or red-white bales (7,660; 12,200; 15,210; 18,340; 26,475; 51,400-51,800; 58,380; 59,160) | none noticed at 1 frame per second. Ballacraine 3:28: painted kerb only on the inside. Crosby 2:15: a white rendered wall on the right, which may be what was logged | low to medium |
| 32,500-32,700 L blue air fence (Sulby Bridge) | not seen; a yellow banner on the Ginger Hall wall at 8:58 | low to medium |
| 40,700-40,780 R red air fence (Gooseneck) | low black blocks with white tops and a painted kerb at 40,930 | medium |
| 42,400-42,550 R white air fence, L red chevron board | not seen at 12:08 to 12:12 | low |
| 45,350-45,450 bales and air fence both sides | nothing at the road edge on the Mile | medium |
| 51,700-51,850 L long white air fence (Windy) | not seen at 14:44 to 14:50 | low |
| 55,190-55,300 L air fence below a scaffold grandstand | crowd on an open bank; scaffold frame at 15:42 | medium |
| `data/pace_notes.csv` Keppel Gate 54,275 | the left before Kate's is at 15:10 to 15:15, about 53,500 to 53,800; Kate's Cottage itself fits 54,262 | medium |
| `data/pace_notes.csv` 32nd Milestone 50,824 | the lefts with the shelter are at 14:38 to 14:44, about 51,500 to 51,850 | medium |

## 3. Roadside log, 1 km bins

Seen at 1 frame per second; bin edges from the anchors. Crowds as on this day.

| km | Video | Left | Right | Crowds and race-day |
| --- | --- | --- | --- | --- |
| 0-1 | 0:12-0:32 | Grandstand, tower, pit lane, white-roofed unit, park trees and low wall, school (0.6), then house fronts and garden walls | house and stone wall, timber cabin, big screen, sponsor structure, cemetery wall and trees, tall hedge, fuel station, semi-detached houses | Grandstand full; both corners at St Ninian's; school railings; footbridge at 0.55 |
| 1-2 | 0:32-0:50 | houses with low garden walls and pavement, then high stone wall and dense trees | the same; red-padded wall end at 0.96 | spectators in gardens; crowd and red boards at Quarterbridge |
| 2-3 | 0:50-1:10 | stone wall, trees; Braddan railings and banner | hedge and trees, padded lamp posts; railed church wall | crowd under trees R at 2.4; Braddan both sides |
| 3-4 | 1:10-1:26 | grass bank and hedge, trees | trees, modern commercial building, wide junction, new brick flats | few |
| 4-5 | 1:26-1:42 | Union Mills buildings, stone wall, yellow padded barrier; then hedge and houses | stone wall with kerb, trees, gardens | Union Mills, both sides |
| 5-6 | 1:42-1:57 | hedge on a bank, scattered trees, wide grass verge | hedge, trees, closed side road (5.4), houses near Ballagarey | marshals only |
| 6-7 | 1:57-2:09 | houses and low walls (Glen Vine), hedges | blue sheeted barrier, houses, garden walls | spectators in driveways |
| 7-8 | 2:09-2:22 | hedge, then a grass bank | tall hedge, Crosby houses, white rendered wall | crowd on the left bank at 7.7 |
| 8-9 | 2:22-2:36 | low bank, open fields, hills beyond | low bank, fields, side road and kerb at 8.8 | crowds in fields both sides at 8.1 |
| 9-10 | 2:36-2:52 | dense trees, bank | dense trees, high stone wall with banner, blue barrier | few |
| 10-11 | 2:52-3:08 | hedge, cottage (10.3), stone wall with people on it (10.7) | hedge and trees, bank | spectators on the wall L |
| 11-12 | 3:08-3:24 | corner board, hedge, trees, white building | brick house, hedge, kerb at Gorse Lea | L verge at 11.9 |
| 12-13 | 3:24-3:43 | building at Ballacraine, then dense trees and bank | kerb, white house, dense trees | Ballacraine both sides |
| 13-14 | 3:43-4:03 | stone building with parked cars (13.2), dense trees, rock and bank | dense trees, kerb and stone wall (13.6) | few |
| 14-15 | 4:03-4:23 | wall end with blue block, bank, trees | kerb, stone wall, white wall (14.75) | crowd behind a rail R at 14.5 |
| 15-16 | 4:23-4:41 | rock and bank, trees | trees, banner, Glen Helen | Glen Helen, R |
| 16-17 | 4:41-4:58 | bank and hedge, opening to grass banks; parked cars | bank, hedge, grass bank | on a wall L and bank R at 16.75 |
| 17-18 | 4:58-5:14 | corner board, low hedge, open fields, stone wall | high grass bank, white house at the crossroads, kerb | crowd L at 17.4 |
| 18-19 | 5:14-5:30 | hedge, bank, trees | kerbs, hedge, bank, trees | marshals |
| 19-20 | 5:30-5:45 | hedge, trees | high stone wall (19.15), hedge | few |
| 20-21 | 5:45-6:00 | white building at the crossroads, bank, hedge | kerb, hedge, trees, wall | behind a wall R at 20.8 |
| 21-22 | 6:00-6:16 | trees, hedge, blue block | trees, fields beyond a hedge | few |
| 22-23 | 6:16-6:32 | hedge, houses, corner board, red-white kerb | hedge, houses, high stone wall at the corner | corner at 22.85 |
| 23-24 | 6:32-6:47 | continuous house and shop fronts, pavement | the same; bus shelter, pub | on benches and pavements |
| 24-25 | 6:47-7:02 | fuel station, stand with flags (24.2), white houses | grass bank with a wall on top, high bank | stand L at 24.2 |
| 25-26 | 7:02-7:17 | dense trees, building in scaffolding | dense trees, hedge | few |
| 26-27 | 7:17-7:32 | dense trees, hedge | dense trees, open hedge at 26.3, bank | few |
| 27-28 | 7:32-7:47 | hedge, village houses, red barriers, bridge railings | hedge, houses, pub with banners | Ballaugh both sides |
| 28-29 | 7:47-8:02 | trees, hedge | stone wall with people on it, trees, wall at Ballacrye | on the wall R at 28.1 |
| 29-30 | 8:02-8:17 | dense trees, kerbs, bank | dense trees, kerbs, stone wall (29.7) | few |
| 30-31 | 8:17-8:31 | trees, hedge, houses | high bank, hedge, trees | marshals at 30.6 |
| 31-32 | 8:31-8:46 | trees, hedge, bank | houses, pub, white garden walls (31.7) | crossroads both sides at 31.0; bank L from 31.9 |
| 32-33 | 8:46-9:04 | bank with spectators, stone wall, pub wall with banner | brick house, kerb at the bridge, trees | L bank to the bridge |
| 33-34 | 9:04-9:22 | dense trees, hedge, houses | stone wall, trees, timber fence | few |
| 34-35 | 9:22-9:39 | dense trees, stone cottage, timber fence | dense trees, hedge | few |
| 35-36 | 9:39-9:56 | stone wall, trees, white railings with kerb (35.8) | bank, trees | few |
| 36-37 | 9:56-10:13 | hedge, stone wall, trees | bank, hedge, railed wall (36.9) | few |
| 37-38 | 10:13-10:30 | houses, school railings, park, cycle lane | houses, garden walls, trees | school railings L at 37.3 |
| 38-39 | 10:30-10:55 | fuel canopy, pub, town fronts, yellow barriers, houses | town fronts, bus station, red terraces, villas, phone box | Square and May Hill; footbridge at 38.44 |
| 39-40 | 10:55-11:21 | hedge, red boards, stone wall inside the Hairpin, dense trees | kerb, red boards round the outside, dense trees | Hairpin |
| 40-41 | 11:21-11:46 | red-white kerb, trees thinning, open hedge | high bank, stone retaining wall (40.3), bank, kerb at the Gooseneck | Gooseneck |
| 41-42 | 11:46-12:02 | stone wall and bank, continuous | open, falling ground, long views | bank L at 41.1 |
| 42-43 | 12:02-12:18 | grass bank, low white kerb | steel rail fence (42.1), open moor | none |
| 43-44 | 12:18-12:35 | bank, marshal platform | white face with yellow band (43.3), open moor | marshals |
| 44-45 | 12:35-12:51 | open moor, fence set back, mesh-faced bank | white face with yellow band (44.1), open moor, fence set back | none |
| 45-46 | 12:51-13:07 | open moor, stone wall (45.6) | marker posts, open moor, fence set back | none |
| 46-47 | 13:07-13:23 | grass bank, fence posts on top | open moor | none |
| 47-48 | 13:23-13:39 | bank, fence close to the road, tall poles | open, then stone retaining wall | none |
| 48-49 | 13:39-13:56 | open, falling ground | stone retaining wall to 48.2, then grass bank | none |
| 49-50 | 13:56-14:13 | kerb, platform, tram mast, spectators after the bridge | bank with crowd, station buildings | Bungalow both sides; footbridge at 49.78 |
| 50-51 | 14:13-14:30 | open moor, fence, kerb at Brandywell | marker posts, hillside | hillside R at 50.6 |
| 51-52 | 14:30-14:46 | bank, shelter (51.6), fence posts | open moor | none |
| 52-53 | 14:46-15:03 | open, rock bank (52.9) | grass bank, open | few |
| 53-54 | 15:03-15:20 | rock and heather bank, sign | marker posts, open moor, long views | none |
| 54-55 | 15:20-15:37 | red-white kerb, bank | open, falling ground | none |
| 55-56 | 15:37-15:53 | grass bank with a continuous crowd, scaffold frame, pub | flag panel post, banners on a fence, kerb | heavy, both sides |
| 56-57 | 15:53-16:09 | low bank with crowd to 56.3, hedge | stone wall (56.4), hedge, corner board | L to 56.3 |
| 57-58 | 16:09-16:24 | bank, hedge, crowd before Hillberry | hedge, trees, kerb | L at 57.6 |
| 58-59 | 16:24-16:43 | bank, hedge, houses, timber fences | hedge, kerb and blocks at Signpost, banners | Signpost |
| 59-60 | 16:43-17:10 | bank, hedge, corner board, blue boards | bank with red seating, big brick building, dense trees, blue boards | Governor's; footbridge at 59.17 |
| 60-60.8 | 17:10-17:29 | dense trees, stone wall, houses, wall with crowd, sponsor boards | dense trees, houses and garden walls, lamp posts | wall L at 60.65; Grandstand |

## 4. What the model should check first

1. **Bungalow footbridge:** move from 49,300 to about 49,780, after the tram crossing.
2. **Ramsey footbridges:** one bridge at about 38,440. Drop the 38,300 landmark; check 37,380 on the map.
3. **Start straight:** add the big screen opposite the Grandstand (R) and the tall structure at the pit
   end; check where station 0 sits against the Grandstand and tower.
4. **Corner boards:** orange-red body, dark top and foot bands, tall portrait shape.
5. **Barriers:** replace white and red-white bales with sponsor board runs at the slow corners, blue
   sheeted runs on fast exits, and padded wraps on posts; nothing at the road edge on the Mountain Mile.
