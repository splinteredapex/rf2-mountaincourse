# Review of full-lap 0.30.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus). It was read-only: this file is its only repo output. Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.29.0.md` and
`review-v0.28.0.md`.

**0.30.0 was built but not exported** (CLAUDE.md, "Export and install only on Chris's word", 14 Dec), so it has no game
files and has not been driven. It is judged from:
- the backup `out/backup/build_lap_v0.30.0`;
- the pipeline log;
- the film check;
- offline renders.

0.31.0 is building. Not planned again here:
- what 0.31.0 does (`docs/handoff.md`, "14 Dec, late night"): Douglas house forms, sheet heights, dropped boards,
  crowds at 0.5 on weak evidence, banner print, the height test, ramps, rough verges, the Brandish sign;
- what agents are running for 0.32.0: Brandish grass tint, the Spar's raised spectators, the `moor_value` bug, the Sulby
  Bridge row, Handley's edge, St Ninian's gabled bays, 2023 timing near 59,400, the release guard and the fps kit.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.30.0.md`, `review-v0.29.0.md`, `review-v0.28.0.md`;
- logs: `out/logs/build_v0.30.0.log` (pipeline part only; the stopped export at its end is ignored) and
  `film_check_v0.30.0.log`, against the 0.29.0 logs;
- the film check `out/film_check/v0.30.0/` against `v0.29.0/` (`regressions.csv`, `heights.csv`,
  `height_misses.csv`, `accuracy.csv`);
- the backup, compared file by file with 0.29.0's: `signs.csv`, `crowd_supports.csv`, `crowd_film_cap.csv`,
  `crowd_people.csv`, `buildings.csv`, `corner_boards.csv`, `build_info.yaml`;
- the race-day board meshes in `scenery_s01.obj` at Braddan, located by a throw-away script;
- config and code:
  - `config/signs.yaml` (`plate_clearance`, `back_to_back_check`);
  - `config/course.yaml` (`pit.exit_lane`, the Windy strips, Milntown);
  - `config/track.yaml` (`exit_wall`);
  - `config/branding.yaml` (`kaneens_kiosk`);
  - `pipeline/signs.py` (`sign_pads`) and `pipeline/crowds.py` (`sf_step`);
  - the commits 1754b70, 028068a, 9c7dee4 and 8337da4;
- data: `data/sign_audit.csv`, `data/raceday_survey.csv` and `data/roadside_survey.csv`, at the places below.

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Renders (not for committing: several show partner boards):**
- **16 of my own**, of the backup, one at a time with `tools/render_offline.py`, in
  `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/r30/`, at stations 40, 660, 710, 900, 1,730, 2,660,
  2,780, 4,190, 4,235, 12,160, 22,430, 27,150, 34,900, 36,590, 46,960 and 52,060.
- **The main session's** `out/renders_0.30.0_places/` 01-19 (the corner set had not started). Of these, `19_bungalow` was
  set beside 0.29.0's.

**Sources credited:**
- **The 2023 onboard lap** (`work/video_2023/tt2023_raw.mp4`, Richard Quayle, chase camera). Frames were cut into the
  scratchpad only, with ffmpeg, at: 14.06, 26.77, 28.11, 31.02, 47.2, 79.2, 79.95, 82.28, 83.21, 111.5, 112.34, 113.02,
  246.4, 247.1, 468.6, 556.6, 556.75, 556.9, 557.1, 557.3, 705.5, 742.0, 742.4, 975.58, 994.54, 1044.5, 1075.0,
  1075.66, 1076.8 and 1077.0 s.
- **The 2025 onboard lap** (`work/video_harrison/harrison_raw.mp4`, Dean Harrison): used through its survey rows only
  (Braddan 2,673-2,714 R).
- **The project's surveys:** `data/sign_audit.csv`, `data/raceday_survey.csv`, `data/roadside_survey.csv`.

**Caveats (carried):**
- **Offset:** a render at a station shows a place about 40-50 m further on than the film frame at the same station.
- **Colour:** the offline renderer grades saturation x1.5. Colours are compared by hue and lightness only, and
  lightness is only a guide to what the game will show.

## 1. Summary, most important first

1. **Braddan's white chairs draw every seated spectator in front of a tall white panel** (SEEN: `r_2780`, crop
   `r2780_crop.png`, against 82.28 s). This is new in 0.30.0.
   - **What the render shows:** in the churchyard row at 2,787-2,845 L, each seated person sits in front of an opaque
     white rectangle as wide as the person, reaching about 0.3 m above the head. From the saddle the row reads as people
     framed in white boards, not people on chairs.
   - **The cause (ESTIMATED):** `crowds.WHITE_CHAIR_CELLS` recolours four camping-chair cells of the crowd atlas white.
     A camping chair has a tall fabric back to head height. Dark, it reads as a chair; white, it reads as a board.
   - **The film:** low white monobloc garden chairs, their backs at the sitters' shoulders, with gaps of grass
     between them (82.28 s).
   - **Answer to the brief:** the chairs are the right colour and the wrong form. In this state they are worse than
     0.29.0's red and blue chairs.
2. **The start's crowd step shows in front of the stone wall as a concrete plinth, and the crowd stands too high**
   (SEEN: `r_40` and crop `r40_crop.png`, against 14.06 s).
   - **The plinth:** at 0-90 L the rider sees a smooth blue-grey band, about 0.6-0.7 m tall, at the foot of the rubble
     wall, with the wall standing on top of it.
     - The step's front edge is at `front_beyond_strip_m` 0.6 (`pipeline/crowds.py` `sf_step`). The wall's near face
       is at about strip + 0.75 (`exit_wall` `beyond_strip_m` 1.0, `width_m` 0.5).
     - So the step, raised up to 0.72 m, stands 0.15 m in front of the wall.
     - The film shows the wall running straight down to the lane, with no plinth.
   - **The crowd:** 101 people stand at 30-70 L (0.29.0: 63; COMPUTED from `crowd_people.csv`).
     - The render shows them from the waist up over the wall. The film shows them from the chest up.
     - The film also shows several rows, shoulder to shoulder, with a dark gazebo and white marquees behind. The render
       has one loose row.
     - **ESTIMATED:** the step is about 0.2-0.3 m too high, and the crowd is about half the film's density.
   - **The wall's top:** it undulates in waves of 0.2-0.3 m. The film's wall has a level mortar coping.
   - **What is right:**
     - **The lane:** the 4 m grey exit lane at 0-15 m (`pit.exit_lane`), and the wall about 4.5 m out from the edge line,
       as 14.06 s shows.
     - **The boards:** none in the lane mouth.
   - **The film check's five regressions (0-40 L, `wall@4.7 far`) are this change, not an error.** `accuracy.csv` holds
     the row's set-back at 1.5 m (`film_setback_max_m`). The film shows the lane between the road and the wall, so the
     wall is right and the check's expectation is wrong.
3. **Two-faced village signs: fixed. One board each, no rear face over the top** (SEEN: `r_12160` crop, `r_22430`,
   `r_27150`; `signs.csv`).
   - **The renders:**
     - Ballacraine 12,199 L and 12,209 R: one yellow board each, with no arc above.
     - Kirk Michael 22,467 L and Ballaugh 27,237 R: the same.
   - **The build check holds:** `back_to_back_faults` is 0, and `back_to_back_check: fail` stops the build on any
     mismatched pair.
   - **Ballaugh 30 L** now stands on the open verge at 27,187, before the TT corner board, clear of the hedge bank, as at
     556.6-556.9 s.
     - The film puts the left and right 30s nearer level than the build's 50 m stagger (27,187 L, 27,237 R). ESTIMATED,
       from the fisheye frames at 556.6-556.75 s.
     - On race day a blue METZELER banner hangs on the left post, under the sign (556.9 s). The build has none.
   - **The 0.94 m board against the films** (ESTIMATED: scaled from the people under the Ballacraine left sign at
     246.4 s, crop `crop_246.png`):
     - **The film:** the board is about 0.8 m wide by 0.95 m tall, portrait, with a disc of about 0.6 m.
     - **The build:** a 0.94 m square board with a 0.75 m disc. Back-to-back pairs take the larger face's size, so the 30
       disc grew to the NSL or 40 disc's 750 mm.
     - **The gap:** about 15 % too wide and 25 % too large in the disc, and square where the film's board is taller than
       it is wide. At speed, from the saddle, this is small.
     - **A side effect:** the lap now has two sizes of 30 on a yellow board. Single faces keep 0.75 m (24,087 R; 20 at
       22,827 L); pairs have 0.94 m. Whether the films show the singles smaller is not checked.
   - **Signs in the road:** 0 (0.29.0: 19). 139 posts were set out so their plates are 0.45 m clear of the road, and none
     needed moving after.
4. **Bray Hill: the garden walls are right; the bottom-of-hill hut is a large building, and the dark walls read light**
   (SEEN: `r_710`, `r_900` against 26.77, 28.11 and 31.02 s; COMPUTED: lightness of matched patches).
   - **Right:** a rubble garden wall with piers and gates runs along the pavement at 690-737 L (`r_710` against
     26.77 s).
   - **The hut at 918 L is drawn from the 136 m2 map footprint:**
     - it is single-storey, grey pebble-dash, under a large hipped slate roof, 3.0 m from the edge;
     - in `r_900` it fills the left of the view like a large bungalow, its roof taller than its walls.
     - The film (31.02 s) shows a small grey shelter with a low roof, about 5-6 m long (ESTIMATED), a chain-link fence,
       and the crowd beside it behind yellow barriers.
     - The kind is fixed, not the size.
   - **The dark rendered walls at 726-803 R render light grey.** Lightness:
     - `r_710`: 0.53-0.58;
     - the film's: 0.23-0.27 (28.11 s).
     - The film's wall may be in shade there, and the renderer lifts dark values (review-v0.29.0 1.11, painted kerbs).
       Check one in the game before changing it.
   - **The houses** are still the flat-fronted boxes of 0.29.0's retype. 0.31.0 restores the semis.
   - **The right-hand house at 942 R** is grey and two-storey, as the film shows, but hipped. The film shows a white
     mock-Tudor gable to the road (31.02 s). Small.
5. **1,773: the left pad is right, but the QUARTERBRIDGE corner board lost its pad** (SEEN: 47.2 s, crop `crop_47.png`;
   `signs.csv` 0.29.0 against 0.30.0).
   - **The film shows both:**
     - a red-and-white pad round the road-side post of the green map sign on the left (0.30.0's fix; `r_1730` shows it);
     - a red MOTUL pad round the post of the QUARTERBRIDGE corner board on the right (1,786 R).
     - It also shows a second MOTUL pad on a lamp column nearer the camera, with a blue barrel beside it.
   - **The build:** 0.30.0 rewrote the one survey row from R to L. The corner board's pad, which 0.29.0 drew, is gone.
   - **One pad still has no sign** (`sign_pads_no_sign_drawn` 1). It is probably 1,761 R, "red pad on post", low
     confidence, 25 m from the corner board and outside `match_m` 15 (ESTIMATED). The log does not say which.
6. **The mountain ground: the combed ribbons are gone, but the plants still read as dots, and the verge is still about
   0.2 too light** (SEEN: `19_bungalow` 0.29.0 against 0.30.0, `r_46960`, `r_52060`; COMPUTED: hue and lightness against
   975.58 and 1077.0 s).
   - **The fringe:** the two long parallel straw ribbons along the Bungalow's left verge are now short, broken runs
     (`MoorFringe` ribbon quads 15,807 to 4,283). Each run is still a straight strip.
     - The verge between them is now mostly bare turf. The film (1027.99 s) shows a continuous straw sward.
   - **The patches:** the moor plants on the slopes now group in loose clusters with open grass between (`r_46960`,
     left slope). Close to the road they still stand as separate dark clumps on smooth ground. The film's ground is a
     fine, even sward with no clumps (975.58 s).
   - **Lightness, 47 km:**

     | Patch | Render | Film (975.58 s) |
     | --- | --- | --- |
     | Right verge | 0.63 | 0.42 |
     | Left bank | 0.42 | 0.38 |
     | Right slope | 0.57 | 0.50 |

     - Hue reads greener in the render (87 against 58), within the grade's error.
     - Chris's card leaves brightness to the game, so this is recorded, not planned.
   - **Windy:**
     - The bare-earth strip at 52,075-52,230 L shows as a flat band 1.3 m wide (`r_52060`). It is smooth and even, and
       pinker and lighter (0.61) than the film's grey-brown, rutted earth (1077.0 s).
     - The wet drain at 52,000-52,075 L is behind the camera at 52,060, so it is not judged.
     - The film also shows a wet brown channel along the left edge at 47 km (975.58 s). The build has none there.
   - **The Windy sign:** a yellow board beside the sentry box (`r_52060` against 1075.0 s). **Right.**
7. **Milntown's hedge reaches the film's height, as a block** (COMPUTED: `heights.csv`; SEEN: `r_36590` against
   742.4 s).
   - **The height:** 3.3-3.8 m at 36,620-36,670 R, all within the band (0.29.0: 2.7-3.2, four cells below).
   - **The ends:** it steps from 1.1 m (36,610) to 3.3 m (36,620) and back to 1.2 m (36,680), two vertical ends of about
     2.2 m. 0.31.0's tapered film heights should soften them.
   - **The face:** the film shows a wall of dense ivy and foliage (742.4 s). The build draws a moss-on-rock bank face.
     It reads as stone, not hedge (ESTIMATED).
8. **Braddan Bridge: the parapet is cleared of boards from 2,700; boards are still drawn at 2,640-2,700 R** (SEEN:
   `r_2660`, crop `r2660_crop.png`; COMPUTED: board vertices in `scenery_s01.obj`).
   - **The boards:**
     - Right-side boards now end at about 2,700 R (0.29.0: about 2,760).
     - The boards at 2,640-2,700 R come from the Harrison row (2,673-2,714 R, med). They stand along the parapet beyond
       the blue air fence, which the 2023 row (2,642-2,690 R, high) places there.
     - The 2023 frame at 79.2 s shows the parapet past the air fence bare.
   - **The coping** reads cream in the render. The film's is grey stone (79.2 s). ESTIMATED: it may be the renderer's
     grade.
   - **The film check's 2,840 L regression has cleared** (the wall now ends at 2,830).
   - **The staging:** runs holding two people or fewer fell from 48 to 3 (COMPUTED, `crowd_supports.csv`); 504 m of staging
     went to banks. The churchyard tiers in `r_2660` still read as brown stepped blocks at 60-100 m. The open decks only
     show close up.

**What is right (beyond the above):**
- **34,938:** both discs read 50, the left post with its white pad (`r_34900` against 705.5 s). The digits are
  unreadable in my crop, so this rests on the 0.30.0 frame-by-frame read (medium confidence; Chris's Street View check
  stands).
- **Spar:** the red SPAR board is over the door (`r_4190` against 111.5 s). The 1.8 m sheet still hides the shop front;
  0.31.0 fixes it.
- **The Kaneens totem and canopy** are right (`r_4235`).
- **The film stretches hold more of their people:**

  | Measure | 0.29.0 | 0.30.0 |
  | --- | --- | --- |
  | Stretches under 0.9 x | 103 | 57 |
  | Stretches where nobody is seen | 46 | 17 |
  | People seen, against the films' heads | 1.04 x | 1.06 x |

  The two 3+ head stretches that place nobody are unchanged (12,810 L, 19,120 R; 0.31.0 adds Handley's wall-top people).

## 2. The 0.30.0 changes against the films

| Change | Verdict | Evidence |
| --- | --- | --- |
| Two-faced terminals back to back | **Fixed**: one board, no rear arc; build check in place | 1.3 |
| 0.94 m boards for 30s | Close; about 15-25 % large and square where the film's is portrait; two 30 sizes on the lap | 1.3 |
| Plates 0.45 m clear | **Fixed**: 0 in the road (19) | 1.3 |
| Ballaugh 30 L out of the hedge | **Right**; L-R stagger maybe too long; race-day banner missing | 1.3 |
| Yellow boards on older rows | Windy and the Bungalow tram **right**; five more are on mapped or rule rows whose sign is not itself SEEN (7,921, 10,448, 28,833, 49,517, 57,635 L; 42,848 L is a rule bend) | `signs.csv` |
| 1,773 pad | **Right** on the L; the R corner-board pad was lost | 1.5 |
| 34,938 roundels 50 | Right in the render; medium-confidence read | §1 |
| Moor patches, broken fringe | **Better**; clumps still dots, verge bare | 1.6 |
| Windy drain and earth strip | Strip **present**, too smooth and light; drain not in view | 1.6 |
| Pit exit lane | **Right** in width and colour | 1.2 |
| Start crowd step | **Wrong in form**: a concrete plinth in front of the wall; crowd too high and one row | 1.2 |
| Staging for 3+, open decks | **Works**: 48 to 3 runs; tiers still read as blocks at distance | 1.8 |
| Braddan parapet and rails | Bare and grey over the bridge; boards at 2,640-2,700 R; coping reads cream | 1.8 |
| Braddan white chairs | **Regression in look**: tall white panels | 1.1 |
| Braddan wall end 2,830 | **Right**: regression cleared | 1.8 |
| Bray Hill garden walls, 690-737 L | **Right** | 1.4 |
| Bray Hill dark walls, 726-803 R | Render light grey (0.55 against 0.25) | 1.4 |
| Bray Hill grey hut, 918 L | Right kind; drawn as a 136 m2 building | 1.4 |
| Milntown uncapped | **Right height**; block ends; stone face | 1.7 |
| Kaneens kiosk lettering | **Not seen**: the kiosk is behind the canopy in `r_4235` | — |
| Spar board over the door | **Right** | §1 |
| Film check: bank-toe fix, brand class | Works: bank:high within 92.2 % to 99.6 %; misses 85 to 75 | 3 |

## 3. Reliability

**Build:** clean.
- `build_info`: commit 375b335, `git_dirty` false.
- Survey alignment: worst km median 72 m (km 49); 0 failed (unchanged).
- The verge-overlap warning ("a bend is tighter than the corridor width") is still there.
- **Not exported, by rule.** There is no mesh or material count from an export, and nothing has been loaded in the game.
  The first export of 0.30.0's content (or of 0.31.0, which carries it) is its first real load test.

**Film check:**
- Edges 96.8 %, buildings 92.1 %, runs of 30 m or more 20 (all unchanged).
- Unclassified 1: `Walls_bld_metalroof`, 1 object (fixed for 0.31.0).
- **Regressions, 5:** 0-40 L, the start wall `far`. These are the narrower exit lane, as built on purpose (1.2). 0.29.0's
  three regressions (710 R, 19,080-19,090 R) are gone from the list.
- **Heights:**
  - within the band: 95.1 % (0.29.0: 94.5 %);
  - `bank:high` within: 99.6 % (92.2 %);
  - `hedge:frame` within: 100 % (78.9 %);
  - misses: 75 (85).
- All 31 places `ok`.

**Film coverage (build log):**

| Side | Film | Map | Old log | Film-open | Rule | Bare runs over 100 m |
| --- | --- | --- | --- | --- | --- | --- |
| Left | 82.0 % | 3.3 % | 0.2 % | 10.7 % | 3.8 % | 0 |
| Right | 82.8 % | 2.8 % | 0 % | 11.2 % | 3.2 % | 0 |

The rule column is the remainder. Coverage moved by 0.1-0.2 points: the exit lane and openings.

**Crowd:**

| Measure | 0.29.0 | 0.30.0 |
| --- | --- | --- |
| Spectators | 6,508 | **6,683** |
| Sunk (card top under road + 0.9 m) | 1.04 % | 1.11 % |
| Head hidden | 5.15 % | 5.19 % |
| Unsupported | 21 | 23 |
| Film cap | 1.10 x (worst 3.00 x) | 1.12 x (worst 3.00 x) |
| Supports: bank / staging / step (m) | 3,916 / 934 / 202 | 4,359 / 741 / 201 |
| Support triangles | 28,798 | 46,576 |

- Blind film stretches: 0.

**Signs:**
- Back-to-back faults 0; signs in the road 0; 160 signs drawn (unchanged).
- **Not checked: signs in hedges and banks** (tooling gap from review-v0.28.0, still open).
  - Setting posts out moved the 1.30 m boards' posts to about 1.1 m from the edge.
  - COMPUTED, roughly (post offset from the plate rule against the built edge offset in `heights.csv`, edges over
    0.8 m): 19 signs stand behind the foot of a bank, hedge or wall 0.8 m or taller (0.29.0: 20). Examples: 14,096 L
    chevron, 28,833 L, 45,930 L (by a bridge parapet), 51,404-51,929 L.
  - Banks slope back, so not all of these are buried. None was looked at in a render.

**Tooling gaps (new):**
1. The film check holds the start row's 1.5 m set-back against a lane the film shows (1.2).
2. `sign_pads` counts a lone pad without naming its station (1.5).
3. One survey row can carry only one pad, where a frame shows pads on both sides at one station (1.5).

## 4. Performance (COMPUTED from the logs; the game unmeasured)

| Measure | 0.29.0 | 0.30.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,246,729 tris / 888 objects | **1,244,715 / 891** | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.009 M / 1.119 M / 1.191 M | 1.007 M / 1.118 M / 1.190 M | — |
| Lap triangles | 15,183,454 | 15,177,834 | — |
| Textures | 1,709.3 MB, 526 DDS | 1,709.7 MB, 530 DDS | 3 GB per view |
| Collision | 1,332,050 tris | 1,330,152 tris | — |
| Spectators / MoorFringe / MoorCover (lap tris) | 57,260 / 89,070 / 660,296 | **75,038** / 81,410 / 655,176 | — |

- **0.30.0 is cost-neutral against 0.29.0:** 0.2 % lighter in the worst view, with three more objects.
- **The Spectators object grew by 17,800 triangles.** The open timber decks add 16,328 triangles of frame, and the
  supports went from 28,798 to 46,576. These are opaque, so the cost is cheap.
- **Alpha cost fell:** the fringe lost 7,660 triangles of alpha-tested ribbon and the moor cover 5,120.
- **Frame rate has still not been measured since v12.** Ranked fps risk (ESTIMATED), unchanged:
  1. moor and tuft alpha;
  2. hedges and crown cards;
  3. crowd cards.
- The fps kit for Chris's 15 Dec drive is being made for 0.32.0.

## 5. Cards for Chris

None new. The 34,938 Street View check and the eight direction signs are already on his list.

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60+ fps on the
Sim Centre's RTX 3080 rigs. Ranked by how far each holds the course back.

Not listed, because 0.31.0 or the 0.32.0 agents already do them:
- house forms; sheet heights; boards where both films show none; crowd evidence; banner print; the height test and its
  misses; ramps; rough verges; the Brandish sign;
- Brandish grass; the Spar people; `moor_value`; Sulby Bridge; Handley's edge; St Ninian's bays; the 59,400 timing;
- the release guard and the fps kit.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate unproven; build not loaded** | No fps since v12. 0.30.0 is not exported, so its meshes and textures have never loaded in the game | 3, 4 |
| 2 | **Start/finish** | A concrete step face in front of the start wall; the crowd waist-high over it, one row where the film has several; a wavy wall top | 1.2 |
| 3 | **Braddan** | White chairs drawn as tall white panels; boards at 2,640-2,700 R on a bare parapet; tiers still read as blocks; coping reads cream | 1.1, 1.8 |
| 4 | **Mountain ground** | Plants still read as dots on smooth turf, the verge bare between the fringe runs; verge about 0.2 too light (card: game check); earth strip too even; no drain at 47 km | 1.6 |
| 5 | **Bray Hill bottom** | The 918 L hut drawn as a 136 m2 building; dark walls rendering light (check in the game) | 1.4 |
| 6 | **Edge faces** | Tall film-height edges are a stone-faced block (Milntown ivy); vertical ends (0.31.0 tapers them) | 1.7 |
| 7 | **Race-day dressing at signs** | Quarterbridge corner-board pad lost; Ballaugh 30 L banner missing; one lone pad unnamed | 1.3, 1.5 |
| 8 | **Sign detail** | 30 boards about 15-25 % large and square; two sizes of 30 on the lap; up to 19 signs may stand in banks | 1.3, 3 |
| 9 | **Check tooling** | Start set-back expectation; lone pads unnamed; one pad per row; no sign-in-bank check | 3 |
| 10 | **Shader state, road feel, light, AI, package** | Carried: scenery IBL off since 0.19.2; Ballaugh −2.72 g (27,497); mist and dusk untested; `.aiw`; ModMgr | review-v0.26.0 |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris + main session | **fps and first load** | When Chris is ready: export the newest good build (0.31.0 or 0.32.0, carrying 0.30.0's content), run the fps kit at Full and High, captures at Bray Hill 700, Braddan 2,700, the start, Windy and Ramsey | Clean load; fps by km in a findings section | S | none |
| 2 | Main session | **White chairs** | Give the seated rows a monobloc chair: back to the sitter's shoulder (about 0.85 m from the ground), legs visible, white. Draw it as its own small atlas cell or a low quad behind each sitter, instead of recolouring the camping-chair cells. Until then, `white_chairs: false` | `r_2780` against 82.28 s: chair backs below the heads, grass between them | S | none |
| 3 | Main session | **Start step and wall** | Set the step's front behind the wall's back face (strip + `beyond_strip_m` + `width_m`/2), so no face shows on the road side. Lower `clear_m` so the back row shows chest-high (0.2 to about 0.0-0.05). Level the wall's coping. Add a second standing row at 30-70 L (heads per film). Set the film check's row set-back at 0-90 L to the lane width + 1 m | `r_40` against 14.06 s: one rubble wall to the lane, crowd chest-high in two rows; no regressions at 0-40 L | S | crowd alpha: small |
| 4 | Main session | **Bray Hill hut** | Draw 918 L at the film's size (about 6 x 4 m, eaves 2.4 m, low hipped roof; ESTIMATED from 31.02 s) at the back of the pavement, not the 136 m2 map footprint; give 942 R a front gable with white bargeboards | `r_900` against 31.02 s | S | none |
| 5 | Main session | **Pads at signs** | Add a second race-day row: 1,786 R, red MOTUL pad round the QUARTERBRIDGE corner-board post (SEEN 47.2 s). Log each lone pad's station and side. Add the blue METZELER banner on the Ballaugh 30 L post (SEEN 556.9 s) | `r_1730` shows both pads; `sign_pads_no_sign_drawn` names its pad | S | none |
| 6 | Main session | **Braddan boards and coping** | Drop the board run 2,690-2,714 R from the Harrison row where the 2023 row (high) logs the air fence and then nothing; keep the air fence. Check the parapet coping's albedo (grey stone, not cream) | `r_2660` against 79.2 and 79.95 s | S | none |
| 7 | Main session | **Moor near-road texture** | Near the road (0-6 m), replace the separate dark clumps with a denser, lower-contrast straw tuft scatter, so the sward reads continuous. Fill the bare turf between the fringe runs. Give the Windy earth strip a rutted, darker grey-brown texture. Add the brown drain along the left edge near 47 km where a survey row logs one (975.58 s shows it; the row is not checked here). Leave brightness to the game (card) | `r_46960`, `19_bungalow`, `r_52060` against 975.58, 1027.99 and 1077.0 s: no clumps read as dots within 10 m | M | moor alpha: measure, keep under 0.29.0's tris |
| 8 | Main session | **Sign checks** | Add a sign-in-bank check: a post behind the foot of an edge 0.8 m or taller moves to the verge side or onto the bank top. Review the 19 candidates. Re-measure the 30 board at Ballacraine and Kirk Michael against the frames, and use one 30 board size lap-wide | 0 signs inside an edge face; one 30 size | S | none |
| 9 | Main session | **Ivy face for film-height hedges** | Where a framed film height marks a hedge (Milntown "ivy hedge bank"), draw a foliage face, not the moss-on-rock bank | `r_36590` against 742.4 s | S | hedge alpha: small |
| 10 | Main session | **Kaneens kiosk check** | Render from about 4,265 looking back, or move the camera off the road, to confirm the lettering is drawn and faces the road | Lettering visible as at 113.02 s | S | none |

**Order:**
- Item 1 decides every cost, and is also the first load of this content.
- Items 2 and 3 are the most visible faults per hour: the start and Braddan are the first two minutes of every lap, and
  both are new in 0.30.0.
- Items 4-6 are small and local.
- Item 7 is the largest remaining look gap on the Mountain.
- Items 8-10 are checks.
