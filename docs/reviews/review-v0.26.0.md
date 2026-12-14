# Review of full-lap 0.26.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus; read-only; this file is its only repo output). Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.25.0.md`. **0.26.0 has not
been driven** (it is in ModDev for Chris's 20:00 drive). 0.27.0 is building in `build/lap`; what it already does
(`git log 9ede9dc..9c82a98`, `docs/handoff.md`) is not planned again here.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.26.0.md`, `docs/sign-audit.md`, `data/sign_audit.csv`,
  `data/roadside_survey.csv`, `data/mountain_white_walls.csv`, `config/dressing.yaml` (marker posts),
  `config/materials.yaml` (`wall_mtn_white`), `config/course.yaml` (`painted_walls`);
- logs: `out/logs/build_v0.26.0.log`, `out/logs/export_v0.26.0.log`, `out/logs/film_check_v0.26.0.log`, and the same
  build log of 0.25.0 to compare;
- the film check `out/film_check/v0.26.0/` (`accuracy.csv`, `accuracy_runs.csv`, `regressions.csv`) and `history.csv`;
- the backup `out/backup/build_lap_v0.26.0`: `crowd_film_cap.csv`, `crowd_people.csv`, `signs.csv`, `buildings.csv`,
  `dressing_items.csv`, `landmarks.csv`, `centreline.csv`, and the scenery OBJ around 53,040 R (marker post check);
  the 0.25.0 backup's `crowd_film_cap.csv`, `crowd_people.csv` and `signs.csv` to compare.

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Renders:**
- New ones, of the backup, one at a time with `tools/render_offline.py out/backup/build_lap_v0.26.0 <station>`: 1,670;
  2,760; 23,840; 42,995; 44,000; 53,000. In `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/r26/`.
  The tool now deletes its temp folder (0.27.0 fix); C: had 159 GB free.
- The main session's `out/renders_0.26.0_corners/`: `x_0`, `x_40`, `x_2785`, `x_12200`, `x_23905`, `x_52150`,
  `x_60650`, `03_braddan_bridge`, `16_guthries`.

None of these are for committing: several show partner boards.

**Sources credited:**
- **The 2023 onboard lap** (`work/video_2023/tt2023_raw.mp4`). Frames cut with `tools/film_survey.py frame video_2023
  <station> --grab` and ffmpeg, into the scratchpad only, never copied: 0 (11.3 s), 30 (13.6 s), 85 (15.5 s),
  1,690 (44.9 s), 2,770 (81.7 s), 2,810 (82.9 s), 22,420 (468.2 s), 22,440 (468.6 s), 23,860 (496.9 s), 23,930
  (498.1 s), 30,780 (624.1 s), 44,040 (926.5 s), 904.9 s (Guthrie's white wall W03), 52,190 (1078.0 s), 53,040
  (1095.3 s), 57,505 (1181.1 s), 57,860 (1188.1 s), 60,620 (1265.3 s), 60,660 (1265.7 s).
- **The project's film survey** (`data/roadside_survey.csv`, 2023 onboard and Harrison 2025) and the crowd cap's film
  rows (`crowd_film_cap.csv`, 2023 and 2025).
- **OpenStreetMap** (ODbL) through `buildings.csv`, `landmarks.csv` and `signs.csv`.

**Caveat (carried):** a render at a station shows a place about 40-50 m further on than the film frame at the same
station. I compared like with like by eye.

## 1. Summary, most important first

1. **The crowds got better against the films, not worse; the lower total is people nobody could see** (COMPUTED from
   `crowd_film_cap.csv` and the build logs).
   - On the 397 stretches the films saw people on (3,751 heads), people placed went **2,884 → 3,354 (0.77 → 0.89 of
     the film)**, and **3,147 of them can be seen from the saddle (0.84)**. Median visible share on stretches of 5+
     heads: 0.85; 30 of 182 are under 0.5.
   - Net +953 / −483 people on film stretches. Biggest gains: Braddan churchyard 2,730 L (20 → 100, all visible), the
     start 30 L (0 → 52, 31 visible), Glen Helen 14,500 R (37 → 94), Sulby Glen Hotel 30,880 L (2 → 51), Parliament
     Square 38,210 R (7 → 41), Hillberry stand 57,740 L (24 → 53), Ginger Hall 32,490 R (10 → 34).
   - **The fall from about 14,600 to 11,119 is the rule crowd hidden behind edges**: `life_hidden_behind_edge` 10,879 →
     19,583, and the rule people dropped never showed. Sunk share 0.86 % (target under 2 %). The lap's crowd
     triangles fell 191,466 → 165,538. CHANGES.md's "about 14,600 expected" was the wrong yardstick.
   - **But line of sight now hides 24 stretches the films saw people on (184 heads, 0 visible)**. The edge in front
     is drawn taller or closer than the film's, or the test is stricter than a rider's eye. The largest:
     - **Brandish inside, 57,830-57,909 R**: 0.25.0 had 33, 0.26.0 has 0. The 2025 film (981 s) shows 30+ on the bank
       top under the trees. The 2023 frame at 57,860 (1188.1 s) shows a tall hedge bank there, so the 2025 crowd sits
       above it (ESTIMATED).
     - 17,160 L (15 → 0; 2025 304 s, about 6 seated on the bank with chairs); 22,050 R (7 → 0; 2023 461 s, about 6 in
       front of the white house); 28,600 L (about 6 under trees); 37,710 L (4-5 at a hedge gap).
     - **The start line, 0-19 L**: 13 placed, 0 visible. The 2023 film (11.3 s) shows the hospitality terrace behind the
       stone wall. This is the grid.
   - **Braddan church, 2,790-2,849 L, fell 12 → 3** (41.4 heads). The 2023 frame at 2,810 (82.9 s) shows about 40
     seated on white chairs right behind Metzeler-type boards along the road edge. My render at 2,760 shows an open
     junction mouth, grass, a low wall and the campsite tents there: there are no boards and no edge for them to sit
     behind (SEEN). The new churchyard stand (2,700-2,799 L, 121 people) is right; the row along the road after it is
     missing.
2. **Glencrutchery Road at 60,650 is not empty against the 2023 film; the 0.26.0 fill there is in the wrong place**
   (SEEN: frames 1265.3 and 1265.7 s against `x_60650`).
   - The 2023 frames show **no dense crowd on the left** at 60,620-60,680: the pit lane, the big screen, a few
     marshals at the pit exit, and the stand far off. The 29 people placed at 60,640-60,679 L come from a 2025 row
     ("dense behind grey barriers at top left of frame", 1048 s). They stand behind the pit-lane apron wall, and
     **none are visible**. Raising them over the boards would contradict the 2023 film.
   - The 2023 film's people at Glencrutchery are on the **right**: under the trees behind blue boards at about
     60,600-60,640 R (1265.3 s), and a flag marshal at the houses (1265.7 s). `crowd_film_cap` 60,560-60,649 R has 9
     heads and 3 placed.
   - The render's Grandstand tiers (left) are well filled. The 2023 row 60,680-60,789 L says "main grandstand nearly
     empty". This is a race-day choice (a busy race against a quiet practice lap), not a fault. ESTIMATED: a race-day
     look is right for the Sim Centre.
3. **The sign audit only worked one way: it removed rule signs the film does not show, but it did not add most signs
   the film survey already logs** (COMPUTED: `data/roadside_survey.csv` against `signs.csv`).
   - The survey has 357 `road_sign` rows (248 from 2023, 109 from 2025). **285 have no drawn sign within 40 m on that
     side** (62 of them had one in 0.25.0). Many are small notices or unreadable plates, which is fine. But some are
     legible, SEEN regulatory signs:
     - **Speed limits:**
       - **Kirk Michael's 30 on a yellow board at 22,456 L.** SEEN by me at 468.6 s, about 50 m ahead on the left. The
         audit removed the rule pair at 22,518 (NOT_SEEN in its ±30 m window) and added nothing.
       - **Other speed limits:**
         - Cronk-y-Voddy 50 at 16,546 R (both films) and 16,543 L (2025);
         - 20,909 R;
         - a 20 mph sign at 22,811 L;
         - a yellow speed sign at 24,066 R;
         - 40 at Sulby, 30,804 L and 30,811 R;
         - 30 at 37,893 R and 38,974 L;
         - 50 with a blue arrow at 41,078 L and 41,088 R;
         - 40 roundels at 57,526 L and R;
         - 30 at 58,061 L.
     - **Blue mandatory arrows** (keep left, keep right, one way): 39,429 R, 41,029 R, 42,231 R, 43,051 R, 50,800 L,
       53,533 L. Kate's 54,614 L is done in 0.27.0.
     - **The Mountain warning signs at 50,034-51,923 L**: at least six rows, both films, among them "diamond bend
       warning sign 600 yds".
   - **The effect:**
     - Village entries such as Kirk Michael, Sulby and Ramsey's run-out have no terminal.
     - The Mountain from the Bungalow to Windy has none of its warning signs.
     - Lap-wide, `signs.csv` went 571 → 198 rows (99 signs drawn, 79 faces).
     - ESTIMATED: the removals are right (no false 40 at Braddan, no "60" at Ballacraine). The bareness the films
       contradict is these missing adds, not the removals.
4. **The moor is still tan-pink; the films show olive-green grass and bright-green bilberry banks** (SEEN: render
   44,000 against 926.5 s; 53,000 against 1095.3 s; `x_52150` against 1078.0 s).
   - Carried from review-v0.22.0. Nothing in 0.26.0 or 0.27.0 touches it.
   - It is now the largest look gap per kilometre: the Mountain is 13 km of the lap.
5. **The start-line wall is missing at 50-90 m on the left** (SEEN: film check `missing` at 50-80 L since at least
   0.23.0; frame 15.5 s against `x_40`).
   - The film shows a coped stone wall about 1.5 m high with a full stand behind it.
   - The render shows people standing on open grass beyond a pale apron, with no wall.
   - Every session starts here on the grid, so it is seen more than any other 40 m of the lap.
6. **Kirk Michael is now right** (SEEN: render 23,840 against 496.9 s; `x_23905` against 498.1 s; the film check
   agrees at 23,900-23,990 R).
   - The blue house with the low wall and black railings is first, then the stone terrace and the white end house, in
     the film's order. The hand row now fails the build if it fails (log clean).
   - Left over (ESTIMATED): the terrace's front walls read as one smooth grey-blue slab. The 2023 frame shows short
     white-painted garden walls with planting and gaps.
7. **The marker posts are right; the Windy near-left fence is still wrong** (SEEN).
   - Render 53,000 against 1095.3 s: a black-white-red post every 40 m about 1 m off the right edge, as the film. The
     film's posts are white with a black top; ours add a red band (ESTIMATED: close enough).
   - The 216 posts are logged and in the mesh (COMPUTED: vertices at 53,040 R in `scenery_s11.obj`).
   - `x_52150` against 1078.0 s: the red-banded left posts are there. But a post-and-wire fence runs close on the left
     where the film shows open grass. This is review-v0.25.0 plan item 13, not done in 0.27.0.
8. **The white-wall band and the STOP lines are plausible; I could not verify either closely** (SEEN in part).
   - **The band** was measured on 10 frames (`config/materials.yaml` notes). My frame at 904.9 s (W03) agrees: the
     band's foot sits clearly above the verge, and the yellow is the narrowest stripe. Render 42,995 shows the walls
     too far off to read the stripes, so there is no close render pair (ESTIMATED right).
   - **Alexander Drive** (render 1,670 against 44.9 s): the solid stop line is drawn at the mouth. The STOP word is not
     readable from the saddle at that range, in the film or the render.
     - The render puts yellow crowd barriers across the mouth and red pole wraps on the right. The film frame shows an
       open mouth with a white bollard, and no wraps on the right.
     - ESTIMATED: these are rule race-day items, not 0.26.0 changes.

## 2. The 0.26.0 focus list against the films

| Item | Verdict | Evidence |
| --- | --- | --- |
| Sign audit (386 rule signs removed) | **Removals right**; **adds missing**: 285 survey sign rows have no sign within 40 m, including legible speed limits (Kirk Michael 30 at 22,456 L), blue arrows and the Mountain warnings | 1.3; 468.6 s |
| Braddan mini-roundabout signs | **Right**: the give-way triangle over the disc on the left and the disc on the right, as at 81.7 s | render 2,760 against 81.7 s |
| Ballacraine 30 terminals | **Placed**; the right roundel in `x_12200` shows **no yellow backing board**; the audit says both are on yellow boards (246.4 s) | `x_12200` |
| Quarterbridge map sign | Not rendered here (ESTIMATED done) | — |
| STOP lines and words | Line drawn at Alexander Drive; word not readable at range; rule barriers and pole wraps there that the film lacks | 1.8 |
| Kirk Michael terrace | **Right**; front walls too uniform | 1.6 |
| Marker posts 46-54 km | **Right**, 40 m, both sides at Windy; near-left fence at Windy still wrong | 1.7 |
| White-wall band | Measured; agrees with 904.9 s by eye; no close render | 1.8 |
| Crowds: line of sight | **Better overall** (0.84 of film heads visible); 24 film stretches hidden to 0 | 1.1 |
| Crowds: busy stretches | **Right** at Braddan churchyard, Sulby, Parliament Square; Braddan road-edge chairs lost (12 → 3) | 1.1 |
| Crowds: start/finish | Start wall 30 L good (31 visible); 0-19 L terrace hidden; Glencrutchery fill behind the pit wall, where the 2023 film has none | 1.1, 1.2 |

## 3. Reliability

- **Build:** clean.
  - Survey alignment: worst km median 72 m (km 49), 0 failed.
  - Ballaugh is still at −2.72 g at 111 km/h (27,497).
  - Two signs were placed in the road and moved clear (0.25.0: 5).
- **Export:** 14,465 meshes (0.25.0: 14,537), 194 materials, no error or traceback lines, exit 0.
- **Film check:** flat at edges 96.8 %, buildings 92.1 %, runs of 30 m or more 20, 0 unclassified, **0 "left agree"**.
  Wall:note within 88.9 % (+0.2), bank:note 87.1 %.
- **Crowd checks:**
  - Sunk 0.86 %; head hidden 5.01 %.
  - People floating with no support: 26 (0.25.0: 11), in the new `unsupported_support_*` classes. Small, but it
    doubled.
  - 104 dropped by the film cap (0.25.0: 75); worst stretch 2.12 times the film (0.25.0: 1.52).
- **Tooling gaps:**
  1. The sign audit checks rule against film only, not film survey against build (1.3). A reverse check (every
     legible survey sign without a drawn sign within 40 m) would have caught Kirk Michael.
  2. The crowd report counts "visible" per film stretch, but nothing flags a film stretch whose visible count fell to
     0, or one that fell from the previous build (Brandish 33 → 0).
  3. The film check still has no look check: the start-line wall (1.5) has shown `missing` since 0.23.0 without
     being picked up.

## 4. Performance (COMPUTED from the backup; the game unmeasured)

| Measure | 0.25.0 | 0.26.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,246,283 tris / 880 objects | 1,242,935 / 883 | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.01 M / 1.11 M / 1.19 M | 1.005 M / 1.115 M / 1.189 M | — |
| Crowds + Spectators (lap) | 191,466 + 39,604 | 165,538 + 46,964 | — |
| Signs (lap) | 17,974 | 4,376 | — |
| Textures | 1,688.5 MB, 519 DDS | 1,688.5 MB, 519 DDS | 3 GB per view |
| Collision | 1.33 M tris | 1.33 M tris | — |

0.26.0 is slightly cheaper than 0.25.0: about 18.6 k fewer lap triangles in crowds and signs, and 11.5 k fewer crowd
cards. Frame rate has not been measured since v12. Tonight's TestBed drive is the deciding test.

**fps risk** is unchanged in kind (ESTIMATED), ranked:
1. moor and tuft alpha;
2. hedges and crown cards;
3. crowd cards.

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60+ fps on the
Sim Centre's RTX 3080 rigs. Ranked by how far each holds the course back. The 0.27.0 column lists only what that build
already does.

| Rank | Area | Missing or wrong | Evidence | 0.27.0 |
| --- | --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No fps since v12; 15 M lap tris, 1.7 GB, moor and hedge alpha | 4 | no (tonight's drive) |
| 2 | **The Mountain's look** | Moor tan-pink, not olive-green; banks lack the bright bilberry green; Windy near-left fence | 1.4, 1.7 | no |
| 3 | **Hedge and wooded-edge form** | Opaque hedge domes (review-v0.25.0 1.2) | review-v0.25.0 | no |
| 4 | **Real signs, the adds** | Speed terminals at village entries, blue arrows, Mountain warnings the survey logs but the build lacks | 1.3 | Kate's One way; Braddan and Ballacraine direction signs |
| 5 | **Crowds where the films have them** | 24 film stretches hidden by line of sight (Brandish 35 heads); Braddan road-edge chairs; start terrace; Glencrutchery right side; Governor's slope (review-v0.25.0) | 1.1, 1.2 | no |
| 6 | **Start/finish straight** | Wall missing 50-90 L; Glencrutchery fill in the wrong place | 1.2, 1.5 | Grandstand house and marquees |
| 7 | **Shader state** | Scenery IBL off since 0.19.2 | review-v0.23.0 | no |
| 8 | **Iconic landmarks** | Brands at the hotspots (card); Bray Hill houses; painted kerbs; Kirk Michael garden walls | review-v0.25.0, 1.6 | Governor's wall; Nook; corner boards; Co-op |
| 9 | **Check tooling** | No reverse sign check; no crowd-visibility regression flag; no look check | 3 | render temp clean-up |
| 10 | **Road feel unverified** | Ballaugh −2.72 g; car-run bumps unused | 3 | no |
| 11 | **Light, sky, pits, AI, package** | Mist and dusk untested; `.aiw` speeds; ModMgr install | — | no |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.
- **Not repeated here** (0.27.0 does them):
  - Governor's wall, the Nook blocks;
  - Kate's sign and open grass;
  - the Grandstand house and marquees;
  - the corner boards from the films;
  - the Braddan and Ballacraine signs, the Crosby Co-op;
  - the render temp clean-up.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris, tonight | **fps, load, whites** | Carried: TestBed lap at Full and High; cold and warm load; captures of the moor (44.0, 47.75, 52.2, 53.0 km), the start (0-100 m) and Kirk Michael | A findings section with fps by km and load times | S | none |
| 2 | Main session | **Reverse sign check** | Add a check: every `road_sign` survey row whose notes name a legible regulatory sign (speed number, blue arrow, warning triangle or diamond) with no drawn sign within 40 m on that side is listed and fails the test. Then add `add` rows to `data/sign_audit.csv` from frames: Kirk Michael 30 (yellow board, 22,456 L, 468.6 s); 16,546 R and 16,543 L; 20,909 R; 22,811 L (20); 24,066 R; 30,804 L and 30,811 R (40); 37,893 R; 38,974 L; 41,078 L and 41,088 R; 57,526 L and R (40); 58,061 L; blue arrows at 39,429 R, 41,029 R, 42,231 R, 43,051 R, 50,800 L, 53,533 L; the Mountain warnings at 50,034-51,923 L. Only where a frame reads the face; unreadable stays out | The check lists none of these; render 22,420 shows the yellow-boarded 30 | S-M | none |
| 3 | Main session | **Ballacraine backing boards** | The 12,199 L and 12,213 R terminals: draw them on yellow boards, as the audit notes (246.4 s) | `x_12200`: a roundel on a yellow board | S | none |
| 4 | Main session | **Line of sight against the films** | Where a film stretch has 3+ heads and 0 visible, relax the sight test for that stretch: raise the people (support), lower the drawn edge to the film's height, or let the film row override. Start with Brandish 57,830 R, 17,160 L, 22,050 R, 28,600 L, 37,710 L and the start terrace 0-19 L. Add a build warning when a film stretch with 5+ heads falls to 0 visible, or loses more than half against the previous build | No film stretch of 5+ heads at 0 visible; Brandish 0.7 or more | S | low |
| 5 | Main session | **Braddan road-edge chairs** | 2,790-2,849 L: draw the board line along the road edge where the 2023 film (82.9 s) shows it, with two rows of seated people on white chairs behind (41 heads) | Render 2,760 against 82.9 s: boards and seated rows on the left | S | low |
| 6 | Main session | **Start/finish straight** | (a) Fill the stone wall gap 50-90 L (coped, about 1.5 m, stand behind; frame 15.5 s). (b) Drop the 60,640-60,679 L fill that hides behind the pit wall; fill 60,560-60,649 R behind the blue boards under the trees instead (1265.3 s). Keep the Grandstand race-day full | Film check 50-80 L agrees; `x_40` shows the wall; `x_60650` shows people on the right | S | none |
| 7 | Main session, after item 1 | **Moor hue** | Carried (review-v0.22.0 item 6): bring the moor and bank base colours to the film's olive-green, and the bilberry banks (Mountain Mile, 44 km) to their brighter green | R/G of the near bank within 5 % of frames 926.5 and 1095.3 s in an in-game capture | S | none |
| 8 | Main session | **Windy near-left fence** | Carried (review-v0.25.0 item 13): remove the near post-and-wire row on the left at about 52,050-52,250, where 1078.0 s shows open grass | `x_52150`: no near fence on the left | S | none |
| 9 | Main session | **Kirk Michael garden walls** | 23,905-23,990 R: break the front wall into short white-painted garden walls with planting and gaps (498.1 s) | Render 23,890 against 498.1 s | S | none |
| 10 | Main session, after item 1 | **Hedge form and IBL** | Carried (review-v0.25.0 items 9 and 11) | As there | M | alpha risk |

**Order:**
- Item 1 decides every cost.
- Items 2, 3 and 6 are small, high-visibility fixes. Item 2's check also stops the next audit from repeating this.
- Items 4 and 5 restore crowds the films show.
- Item 7 is the largest look gain on the lap and costs nothing in frame rate.
- Items 8-10 follow.
