# Review of full-lap 0.29.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus). It was read-only: this file is its only repo output. Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.28.0.md`. **0.29.0 has not
been driven.** 0.30.0 is building in `build/lap`. What it already does (`docs/handoff.md`, "14 Dec, night") is not
planned again here: all 8 findings of review-v0.28.0, the Milntown hedge, the film check's bank-toe measure, the 1,773 pad,
the 34,938 roundels, the Kaneens kiosk lettering, the Spar board over the door, open timber staging and the `bld_brand`
class.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.29.0.md`, `review-v0.28.0.md`, and the 14 Dec sections of
  `docs/windows-findings.md` (filling stations, sign pads, the Nook);
- logs: `out/logs/build_v0.29.0.log` (pipeline and export) and `film_check_v0.29.0.log`, against the 0.28.0 logs;
- the film check `out/film_check/v0.29.0/` against `v0.28.0/` (`regressions.csv`, `heights.csv`, the new
  `height_misses.csv`, `accuracy_runs.csv`, `accuracy_buildings_missing.csv`);
- the backup `out/backup/build_lap_v0.29.0`, compared file by file with 0.28.0's: `crowd_people.csv`,
  `crowd_film_cap.csv`, `crowd_supports.csv`, `signs.csv`, `buildings.csv`, `corner_boards.csv`,
  `corner_board_atlas.png`, and the race-day meshes of `scenery_s01.obj` (board positions, by a throw-away script);
- config and data: `config/crowds.yaml` (`spot_when_film_empty`), `config/course.yaml` (rough verges, petrol brands),
  `config/branding.yaml` (Spar, Kaneens), `config/dressing.yaml` (banner boards, sheeting), `tools/film_check.py` (the
  height test), `data/raceday_survey.csv`, `data/roadside_survey.csv`, `data/sign_audit.csv`.

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Renders (not for committing: several show partner boards):**
- **The main session's:** the first 19 of `out/renders_0.29.0_places/` (20 was still rendering), each set beside the
  same place in `out/renders_0.28.0_places/`.
- **15 of my own**, of the backup, one at a time with `tools/render_offline.py`, in
  `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/r29/`, at stations 320, 670, 4,110, 4,190, 4,235,
  12,090, 12,120, 19,020, 23,940, 24,660, 37,990, 56,460, 59,400, 59,470 and 60,390.

**Sources credited:**
- **The 2023 onboard lap** (`work/video_2023/tt2023_raw.mp4`, Richard Quayle, chase camera). Frames were cut into the
  scratchpad only, with `tools/film_survey.py frame video_2023 ... --grab` and ffmpeg: 20.92, 22.5, 25.43, 26.93, 100.67,
  102.0, 109.0, 110.15, 111.5, 112.34, 113.02, 164.23, 192.24, 244.84, 398.26, 399.41, 498.93, 500.0, 509.25, 513.92,
  585.4, 657.5, 742.19, 771.05, 772.5, 1027.99, 1165.46, 1165.9, 1167.0, 1227.84, 1229.0 and 1261.62 s.
- **The 2025 onboard lap** (`work/video_harrison/harrison_raw.mp4`, Dean Harrison, handlebar camera; race day): 414.0,
  416.5, 962.0 and 964.0 s, at the places where the rule crowds were thinned most.
- **The project's surveys:** `data/raceday_survey.csv` (people and barrier rows), `data/roadside_survey.csv`.

**Caveats (carried):**
- **Offset:** a render at a station shows a place about 40-50 m further on than the film frame at the same station.
- **Colour:** the offline renderer grades saturation x1.5. Colours are compared by hue and lightness only.

## 1. Summary, most important first

1. **Union Mills: the Spar is right in design but hidden behind a blue sheet twice the film's height** (SEEN: `r_4190`
   against 111.5 s).
   - **Right:** the white two-storey shop, the red SPAR board and the green tree in its ring on white (the board's place
     over the door is 0.30.0's).
   - **The sheet:** the 2023 row 4,167-4,212 R reads "plain blue sheeting over barriers in front of shop" (height `mid`).
     In the frame the sheet is crowd-barrier height, about 1.1 m: the shop door and the bottom of the ground-floor windows
     show over it (ESTIMATED from the door). The build draws every `sheeted_fence` as a 1.8 m fence
     (`pipeline/dressing.py`, the `"fence": (1.8, 0.06)` size), whatever the row's height class. In `r_4190` the sheet
     covers the whole shop front up to the fascia; only two heads show over it.
   - **Boards the films do not show:** printed boards (house and partner `ad_` slots) stand at the kerb on both sides at
     4,107-4,175 (COMPUTED from the race-day meshes of `scenery_s01.obj`, tops 0.8-1.4 m). The 2023 rows there are
     `barrier none`, high confidence (L 4,129-5,061; R 3,662-4,167), and the frame at 110.15 s shows the bridge parapet
     rail on the left and a bare ivy wall on the right. `r_4110` shows MOTUL and RL360 boards along that wall.
     0.28.0 has the same boards (not new). Lap-wide, about 0.58 km of board meshes within 15 m of the road stand where
     every film row says no barrier (COMPUTED; some, at 32-228 L, may be the pit wall by design).
   - **The forecourt:** see 2.1 (render `r_4235`).
2. **The Douglas suburb change retyped 54 houses as "detached", including seven 1930s semis on Bray Hill** (COMPUTED:
   `buildings.csv` 0.28.0 against 0.29.0; SEEN: `r_670` against 26.93 s).
   - **What changed:** 31 `semi_half`, 9 `semi` and 14 `villa` became `detached`: St Ninian's 422-549 R, Bray Hill
     654-714 R, Ago's Leap 1,264-1,463.
   - **Bray Hill 688-714 R is a regression.** The 2023 frame at 26.93 s (about 710 m) shows a pebble-dash semi with
     two-storey canted bays and a hipped tile roof, as review-v0.28.0 found the build drew it. `r_670` now shows
     flat-fronted gabled boxes with end chimneys on the right.
   - **St Ninian's reads better in colour, not yet in kind.** `01_st_ninians` now has cream and white fronts behind low
     grey walls with piers (0.28.0: red brick and a rubble wall). The film (25.43 s) shows 1960s-70s rendered houses with
     big picture windows and a canopy or balcony, and clipped hedges on the low walls. The `detached` model still reads
     as a period box: the type changed, the form did not.
   - **One film-check regression** belongs here: 710 R, film "clipped hedge on low wall", now built as a wall only
     (`regressions.csv`; 0.28.0 had the hedge).
3. **The thinner crowd keeps every film stretch's people; the course is not empty where the films show people**
   (COMPUTED: `crowd_people.csv`, `crowd_film_cap.csv`; SEEN: renders against both films).
   - **The numbers:**

     | Measure | 0.28.0 | 0.29.0 |
     | --- | --- | --- |
     | Spectators | 12,151 | **6,508** |
     | Rule-made crowd | 7,113 | 1,513 |
     | Film-seen crowd | 4,328 | 4,290 |
     | Heads the films show, on the 397 film stretches | 3,751 | 3,751 |
     | People a rider sees there | 3,911 (1.04 x) | 3,899 (1.04 x) |
     | The 102 stretches of 10+ heads | 1.05 x | 1.04 x |
     | Stretches under 0.9 x / with nobody seen | 118 / 41 | 103 / 46 |

   - **Where the rule people went** (rule, 0.28.0 to 0.29.0): km 38 (Ramsey) 772 to 154, km 24 (Rhencullen) 664 to 125,
     km 56 (Brandish to Hillberry) 446 to 94, km 20 (Barregarrow) 329 to 55.
   - **The films agree there.** Harrison's race-day lap shows empty banks at Brandish (962.0, 964.0 s, lap 6), and one
     man at a house front at Rhencullen (414.0 s). The 2023 frames at 24,500, 24,700 and 56,500 show nobody. The renders
     match: `06_greeba_castle` went from about 60 people on the slope to about 15 (the 2023 frame shows none there);
     `r_24660` keeps the four seated by the field gate that the 2023 row logs (24,676 R).
   - **Small losses:** 43 film stretches lost two or more visible people. Most stay at 0.85 x or more of their heads
     (Ballaugh 27,520 L, 42 seen for 48.8 heads; Black Dub 14,500 R, 65 for 69.6). Six stretches of 1.5-2.5 heads now
     place nobody: 7,120 R, 23,020 R, 24,140 L, 27,390 R, 35,780 R, 57,530 L. Two 3+ head stretches place nobody:
     Ballacraine 12,810 L and Handley's 19,120 R ("2-3 seated on raised wall top behind steel railing"; SEEN at 399.41 s).
   - **Where the evidence is thin:** of the 94.6 side-km where both films log nobody, 28.9 km rest on a Harrison row that
     itself says "side partly out of frame in leans", "camera rolled", blur or reflections (COMPUTED). There the race-day
     film did not really see the verge, and the 2023 session is the quieter one (`crowds.yaml`). The 0.2 share is
     Chris's card; see 5, card 1.
4. **The new height test is useful, but about half its 85 "misses" are the test's own errors** (COMPUTED:
   `height_misses.csv` against `tools/film_check.py` `NOTE_H`).
   - **False misses, 44:**
     - 25 read a verge width as the edge's height: "grass verge ~3 m", "verge ~1.5 m", "wide grass verge ~4 m"
       (3,100-3,630 R, 4,480-4,540 R, 2,860-2,880 R, 1,850-1,860 L). `NOTE_H` skips "m wide" but not a number after
       "verge" or "pavement".
     - 6 take the top of a range: "conifer hedge 3-5 m tall" wants 5.0; built 2.9-3.4 m, inside the film's range
       (18,040-18,090 L).
     - 10 take a fence's height for the bank under it: "steep grass bank; grey close-board timber fence about 1.8 m"
       (58,730-58,830 L).
     - 3 take the bottom of a range ("2.5-3 m") with a 0.3 m band: 3,630 L, 3,820 L, 33,020 R.
   - **Real misses, about 41.** The largest, by how much a rider sees them:
     - 220 R: "dense clipped privet hedge about 2 m at the pavement edge"; built 0.01 m at 7.3 m (no hedge).
     - 1,720-1,840 (Quarterbridge approach): walls and banks built 2.4-2.6 m where the notes say 1-1.5 m. Some may be
       the bank-toe measure that 0.30.0 fixes.
     - 2,620 and 2,660 R (Braddan): rubble walls built 0.8-1.0 m where the notes say 1.5-2 m.
     - 4,140-4,170 R (Union Mills): low rubble walls built 1.1-1.2 m where the notes say 0.5-0.6 m.
     - 7,510-7,520 L: "curving tall stone wall about 1.7 m"; built 0.9-1.0 m.
     - 34,250 R: "steep grass and wildflower bank about 1.5 m"; built 4.15 m.
     - 51,430 L: "heather and grass bank about 1 m at the tarmac edge"; built 0.17 m.
     - 59,970-59,990 L (Governor's): "dense ivy-covered hedge or wall about 1.2 m"; built 2.0-2.4 m.
5. **The film edge heights work where they were aimed, with hard ends** (SEEN: `10_handleys`, `12_ballacrye`, `r_19020`
   against 399.41 and 585.4 s; COMPUTED: `heights.csv`).
   - **Right:** Handley's tall dark slate retaining wall, 3.3-3.6 m at 19,100-19,150 R, matches the frame at 399.41 s.
     Ballacrye's hedge, 2.6-3.2 m at 28,520-28,640 R, matches 585.4 s. May Hill's wall is 1.8-1.9 m (38,550-38,570 R).
   - **Handley's starts 20 m early:** the wall runs from 19,080 R, where the 2023 row logs "mown lawn and verge in front
     of white house" (two regressions, `regressions.csv`). In `10_handleys` the wall's near end is a cut vertical face
     standing on the lawn, and the raised ground behind it shows as a green box with vertical sides.
   - **Ballacrye's hedge** steps from about 1.2 m to 3 m in one cell: a vertical block end in `12_ballacrye`.
   - **Still short** (0.30.0 fixes Milntown): Crosby 7,580 R, one cell at 0.49 m against the frame's 1.1 m;
     May Hill 38,580 R 1.25 m against 1.8 m.
6. **The forecourts are one per site and in the right places** (SEEN: build log `petrol_brands`, `petrol_skipped`;
   `r_320` against 20.92 s; `r_23940`, `r_37990`).
   - Four drawn: 399 R EVF (St Ninian's), 4,259 L Kaneens (Union Mills), 24,021 L EVF (Kirk Michael), 38,089 L EVF
     (Ramsey). Five rule or map forecourts stood back (Bray Hill, Kirk Michael twice, Ellan Vannin Fuels, Ramsey).
   - St Ninian's: the red canopy stands past the crossroads on the right in `r_320`, as at 20.92 s; the rubble wall on
     the left with people leaning on it also matches.
   - Kirk Michael and Ramsey show their red canopies and totems at the far end of `r_23940` and `r_37990`; neither render
     is close enough to judge the fascia. The Ramsey frame (772.5 s) shows a white kiosk with the red canopy and yellow
     barriers along the forecourt edge.
7. **Signs: every pad now stands on a drawn sign; the new rows are SEEN** (SEEN: `signs.csv` diff, build log).
   - 16 pads, all on a drawn sign within 15 m; the log's one "pad with no sign" is the 1,773 pad that 0.30.0 fixes.
   - New: the Douglas Rugby Club board (1,999 R), plain boards at 3,320 R and 29,011 R, the 34,933 L/R roundels (0.30.0
     corrects them), and two triangles moved onto their pads (11,688 L, 45,930 L).
   - The pad at 14,098 L is noted "round the chevron sign post" but wraps the speed terminal 2 m on (14,096 is the
     chevron). The same post, by eye, at speed.
   - Unchanged: 19 signs placed in the road, 139 moved clear (0.28.0: 19 and 136).
   - **A missing sign:** the 2023 frame at 1165.46 s shows a warning triangle on a yellow board on the left, about
     56,560-56,600 (ESTIMATED from the frame). `data/sign_audit.csv` has no row between 56,200 and 57,000.
8. **Rough verges are right in kind but cover a fraction of where the films show them** (SEEN: `r_56460` against
   1165.46 s; `11_rhencullen`; `config/course.yaml`).
   - 0.29.0 gives five stretches (1.2 side-km: Brandish, Cronk-y-Voddy, Rhencullen 24,490-24,575 R) the straw turf and
     tussock clumps.
   - The 2023 frame at 56,500 shows the same long, seeding grass on both banks 300 m before the Brandish stretch starts
     (56,750). `r_56460` draws there a low mossy bank on the left and a 2.1-2.4 m bank on the right with a moss-on-rock
     face; the film's right bank is long grass about 1.2 m tall (ESTIMATED). The survey calls it "tall overgrown hedge
     bank with bracken and gorse" (`high`), so the build follows the survey, not the frame.
9. **Banner boards: the form is right, the faces are blank** (SEEN: `13_ginger_hall` against 657.5 s).
   - The left board at Ginger Hall is now a flat 1.2 m board on posts, not 0.28.0's pillow.
   - Both the left board and the long blue run on the right are plain blue. The film shows white lettering on blue
     (the survey reads "Carole Nash"). Lettering a brand needs Chris's permission; a plain white band of "print" would
     read right from the saddle without naming one (ESTIMATED).
10. **Carried: a large red-brick block at 59,450 R in plain view at the Nook approach** (SEEN: `r_59400` against
    1227.84 s). The 2023 frame shows trees, a hedge and a dark shed on the right. `buildings.csv` 59,450 R: 684 m2,
    `brick_red`, from a 2023 row that reads "pale rendered house with concrete panel fence"; the Harrison row (low)
    reads "large modern red-brick building, flat roof". The same in 0.28.0.
11. **The Bungalow turf moves the right way; the black of painted kerbs does not read** (COMPUTED: median hue and mean
    lightness of matched patches, `19_bungalow` 0.28.0 and 0.29.0 against 1027.99 s; SEEN: crops).
    - **Turf:** the left verge went from hue 81 to 75 (film 68), the far left slope from 75 to 66 (film 45, bleached
      straw). Lightness 0.56 against the film's 0.49: the same "a little too light" as review-v0.28.0 finding 2, which
      0.30.0 leaves to the game (Chris's card).
    - **Painted kerbs:** the black-and-white kerb at 49,515-49,606 L (`road_paint_survey.csv`, high; strong black and
      white blocks at 1027.99 s) and the Nook's at 59,452-59,500 L both render as white dashes on mid grey.
      `line_black` is `[52, 52, 52]` with a ground macro (`config/materials.yaml`); in sun it lands near the tarmac's
      value (ESTIMATED; the offline renderer may lift it). Check one in the game before changing it.
    - The two parallel straw ribbons along the Bungalow's left verge are the fringe rows 0.30.0 breaks up.

**What is right (beyond the above):**
- **Corner board sketches:** 36 of 41 boards draw a bend sketch (4 from frames, 32 from our centre line, ESTIMATED), 5
  keep the shop design. The atlas reads cleanly; Quarterbridge's arch and Governor's hook match their frames as
  `windows-findings.md` records.
- **The Grandstand run-in:** the two buildings `accuracy_buildings_missing.csv` listed at 60,472 and 60,489 R are now
  drawn; `r_60390` shows the right-hand house with its low stone wall, and the campers behind the timber fence on the
  left, as at 1261.62 s.
- **The Union Mills approach:** `r_4110` shows the red-and-white barrier run on the left where the 2023 row (4,085-4,129 L)
  and Harrison (4,078-4,122 L) put it (109.0 s).
- **Ramsey, Waterloo Road** (`r_37990` against 771.05 s): Regency terraces both sides, railings on low walls. The piers
  are rubble in the build, rendered with caps in the film (small).

## 2. The 0.29.0 changes against the films

| Change | Verdict | Evidence |
| --- | --- | --- |
| Union Mills: one forecourt, Kaneens, Manx Petroleum | **Right**: one canopy, totem at the far end | 2.1 |
| Spar, Union Mills | **Right design**; hidden by a 1.8 m sheet the film shows at about 1.1 m | 1.1 |
| EVF at St Ninian's, Kirk Michael, Ramsey | **Right places**, one per site; fascias not judged up close | 1.6 |
| Rule crowds at 0.2 where films empty | **Works**: film stretches hold (1.04 x); 28.9 side-km rest on weak race-day evidence | 1.3 |
| Sign pads tied to signs; signs under lone pads | **Right**: 16 of 16 on signs | 1.7 |
| Ballacraine under-panels | **Right** | 2.1 |
| Nook bales, kerb, barrier ends | Barrier end and blocks **right**; bales grey not black; kerb's black too light | 2.1 |
| Corner board sketches | Right; 32 of 36 sketches ESTIMATED from our line | atlas |
| Far crown cards only over film woods | No gap seen in 16 place renders; FarWoods -20,060 tris | build log |
| Film edge heights and the height test | **Right** at Handley's, Ballacrye, May Hill; Handley's starts 20 m early; 44 of 85 test misses false | 1.4, 1.5 |
| Grandstand run-in | **Right**: two missing buildings now drawn | `r_60390` |
| Douglas suburbs, St Ninian's walls | Walls right; **7 Bray Hill semis regressed**; houses still read period | 1.2 |
| Snugborough town houses | Four three-storey blocks at 3,781-3,805 R from the 2023 row (101.1 s); not in a render close up | `buildings.csv` |
| Bungalow moor turf | **Closer**: left verge hue 81 to 75 (film 68), far slope 75 to 66 (film 45); lightness 0.56 against the film's 0.49 | 1.11 |
| Rough verges | **Right in kind**, 1.2 side-km of a much longer need | 1.8 |
| Banner boards | **Right form**, blank faces | 1.9 |

### 2.1 Union Mills forecourt, Ballacraine and the Nook, close up

- **Union Mills forecourt** (SEEN: `r_4235` against 112.34 and 113.02 s). **Right:** one canopy, white with the red
  band, after the grey rendered terrace on the left; the Kaneens totem (red emblem, price windows) at the far end by the
  wall; on the right the white bungalow and the church spire. The double of 0.27.0-0.28.0 is gone.
  - **Small:** the canopy end facing the approach shows only the red band in the render; the 2023 frame shows the
    emblem and "Kaneens" on the fascia's end (0.30.0 adds the kiosk lettering, not this).
  - **The boards on the right** at 4,212-4,263: the 2023 row reads "yellow and black banners on barriers across
    junction" (yellow padded boards with a black emblem at 112.34 s). The build draws house and partner boards there,
    white and black (`ad_01`, `ad_02`, `ad_05`, `ad_14`, `ad_18`). The place is right; the colour is the slot's, not the
    film's (by design: `config/hoardings.yaml`).
- **Ballacraine under-panels** (SEEN: `r_12120`, cropped `r_12120_crop.jpg`). Under the green Peel / Castletown /
  Ramsey stack, on the same posts: the brown panel with the heritage V and a white arrow, and the blue panel with
  POLICE at its top, as `windows-findings.md` reads the 2023 frame at 244.7 s. **Right.**
- **The Nook** (SEEN: `r_59470`, crops `r_59470_crop.jpg` and `r_59470_kerb.jpg`, against 1229.0 s).
  - **Right:** the yellow barriers end at the mouth; the white block with its grey diagonal wrap and two round bales
    stand at the road edge in the mouth.
  - **The bales are mid grey, not black.** The film's are black-wrapped (`raceday_survey.csv` "black wrapped round
    bale"; 1229.0 s). The grey is too light to be the renderer's grade alone (ESTIMATED); check `bale_wrap_gloss`'s
    albedo in the lap textures. They also stand on edge like wheels side by side, which is how the film shows them.
  - **The painted kerb** at 59,452-59,500 L reads as white dashes on a grey kerb: the black blocks show about as light
    as the verge (ESTIMATED: the paint's black is too light, or the offline renderer lifts it).
  - The chevron block is not in view from 59,470; the hedge still runs on behind the blocks (the mouth is not an
    opening: open item in `windows-findings.md`).
  - **People on the hedge top:** at 59,470-59,490 L two spectators stand on top of the hedge bank, about 3 m up. The
    film's crowd stands at road level behind the barriers (1229.0 s).

## 3. Reliability

**Build:** clean.
- Survey alignment: worst km median 72 m (km 49); 0 failed (unchanged).
- The verge-overlap warning ("a bend is tighter than the corridor width") is still there.
- `build_info`: git_dirty False, commit b5e86e6.
- The `landmarks._ground_now` fix (a GEOS overlay error had stopped the first build) held.

**Export:** 14,598 meshes (0.28.0: 14,470), 196 materials, no traceback, exit 0.

**Film check:**
- Edges 96.8 %, buildings 92.1 % (0.28.0: 91.9 %), runs of 30 m or more 20 (unchanged).
- **Unclassified 1:** `Walls_bld_brand`, 4 objects (0.30.0 fixes).
- **Three regressions:** 710 R (1.2) and 19,080-19,090 R (1.5). 0.28.0's 2,840 L regression is gone from the list.
- **Heights:** 94.5 % within (unchanged); the new `height_misses.csv` lists 85 station-sides, about 41 of them real (1.4).
- All 31 places `ok`.

**Film coverage (build log):**

| Side | Film | Map | Old log | Film-open | Rule | Bare runs over 100 m |
| --- | --- | --- | --- | --- | --- | --- |
| Left | 82.1 % | 3.3 % | 0.2 % | 10.5 % | 3.9 % | 0 |
| Right | 82.8 % | 2.8 % | 0 % | 11.1 % | 3.3 % | 0 |

The right side gained 0.2 points of film and 0.4 of film-open (the new film edge heights and openings).

**Crowd:**

| Measure | 0.28.0 | 0.29.0 |
| --- | --- | --- |
| Spectators | 12,151 | **6,508** |
| Sunk (card top under road + 0.9 m) | 0.86 % | 1.04 % |
| Head hidden | 4.73 % | 5.15 % |
| Unsupported | 27 | 21 |
| Film cap | 1.10 x (worst 2.33 x) | 1.10 x (worst 3.00 x: 23,860 L, 9 placed for 3 heads) |
| Supports: bank / staging / step (m) | 3,891 / 910 / 210 | 3,916 / 934 / 202 |

- Blind film stretches: 0.
- The sunk and hidden shares rose because most of the 5,600 people removed were well-placed rule people; the film-seen
  people's placement is unchanged (ESTIMATED).

**Tooling gaps (new):**
1. `NOTE_H` reads verge and pavement widths, a range's far end and a fence's height as an edge's height (1.4).
2. No check that a race-day board run stands where a film row logs a barrier (1.1: 0.58 km of boards where both films log
   none).
3. No check of a building's type against the film row that typed it, when a later pass retypes it (1.2).
4. Film-height overrides start and end as vertical steps; no taper or end check (1.5).

## 4. Performance (COMPUTED from the logs; the game unmeasured)

| Measure | 0.28.0 | 0.29.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,250,050 tris / 887 objects | **1,246,729 / 888** | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.011 M / 1.122 M / 1.196 M | 1.009 M / 1.119 M / 1.191 M | — |
| Lap triangles | 15,236,516 | 15,183,454 | — |
| Textures | 1,687.2 MB, 523 DDS | 1,709.3 MB, 526 DDS | 3 GB per view |
| Collision | 1,329,515 tris | 1,332,050 tris | — |
| Crowds / Spectators / FarWoods (lap tris) | 171,832 / 56,976 / 98,054 | **128,102** / 57,260 / **77,994** | — |
| MoorCover | 648,696 | 660,296 | — |

- **0.29.0 is about 0.3 % lighter in the worst view and 53,000 triangles lighter over the lap.** The crowd cut is
  43,730 triangles of alpha-tested cards, mostly in the village views (Ramsey, Kirk Michael, Rhencullen) where they
  cost fill rate; the far crown cut is 20,060.
- Textures grew 22 MB (the brand panels, `bale_wrap_gloss`, the corner board atlas).
- **Frame rate has still not been measured since v12.** Ranked fps risk (ESTIMATED): moor and tuft alpha
  (`MoorCover` 660,296 tris, up 11,600); hedges and crown cards; crowd cards (now about half of 0.28.0's).

## 5. Cards for Chris

1. **Rule crowds where the race-day film did not see the verge.** 28.9 of the 94.6 side-km thinned to 0.2 rest on a
   Harrison row that notes the side was out of frame, the camera rolled, or blur; there the "nobody" is the 2023
   (quieter) session's alone. Options: keep 0.2 everywhere (as built; recommended only if the fps run is tight);
   **0.5 in those 28.9 km, 0.2 elsewhere (recommended: about +700 people, about +5,000 triangles, ESTIMATED)**; 1.0 in
   those 28.9 km.
2. **Banner board print.** The films show white lettering on the blue banners at Ginger Hall and elsewhere (a real
   brand). Options: **a plain white "print" band, no brand (recommended)**; leave plain blue; ask the brand for
   permission and reproduce it.

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60+ fps on the
Sim Centre's RTX 3080 rigs. Ranked by how far each holds the course back.

Not listed, because 0.30.0 already does them: the two-faced speed boards, moor brightness patches and fringe, the Windy
drain and earth strip, the pit-exit lane, start crowd density, staging for three or more and open staging, Braddan's
parapet, chairs and wall end, Bray Hill's garden walls and bottom-of-hill block, the Windy board, Milntown's hedge, the
bank-toe measure, the 1,773 pad, the 34,938 roundels, the Kaneens kiosk, the Spar board's place and `bld_brand`.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No fps since v12; 15.2 M lap tris, 1.7 GB, moor alpha up 11,600 tris | 4 |
| 2 | **Douglas house forms** | Seven Bray Hill semis retyped as detached boxes (regression); St Ninian's 1960s-70s rendered houses drawn as period boxes; the `detached` model has no picture windows, canopies or balconies | 1.2 |
| 3 | **Race-day boards and sheets** | Sheets drawn 1.8 m whatever the film's height (Spar hidden); 0.58 km of printed boards where both films log none (Union Mills 4,107-4,175); banner faces blank | 1.1, 1.9 |
| 4 | **Lowland verges and banks** | Rough long grass in 1.2 side-km against a much longer filmed need; banks with a moss-on-rock face where the films show grass (Brandish approach) | 1.8 |
| 5 | **Edge heights, the real misses** | About 41 cells: 220 R hedge missing, Quarterbridge approach too tall, Braddan walls short, Union Mills walls tall, 34,250 R bank 4.15 m, 51,430 L bank 0.17 m | 1.4 |
| 6 | **Height override ends** | Handley's wall 20 m early with cut ends and a green box; Ballacrye hedge steps in one cell | 1.5 |
| 7 | **Check tooling** | `NOTE_H` false misses; no board-against-film check; no retype check; no override-end check | 3 |
| 8 | **Crowd evidence** | 28.9 side-km thinned on weak race-day evidence (card 1); eight small film stretches with nobody, two of 3+ heads | 1.3 |
| 9 | **Single items** | Brandish warning on a yellow board (about 56,580 L) unaudited; the 59,450 R red-brick block in view; painted kerbs' black reads grey (Bungalow, Nook); the Nook's bales grey, two people on its hedge top | 1.7, 1.10, 1.11, 2.1 |
| 10 | **Shader state, road feel, light, AI, package** | Carried: scenery IBL off since 0.19.2; Ballaugh −2.72 g; mist and dusk untested; `.aiw`; ModMgr | review-v0.26.0 |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris | **fps** | Carried: TestBed lap at Full and High on the installed build; captures at Bray Hill 700, Braddan 2,700, the start, Windy, Ramsey 38,200 | fps by km in a findings section | S | none |
| 2 | Main session | **Bray Hill types back; a 1960s-70s house** | Restore `semi_half` at 654-714 R (the 26.6 s row; film 26.93 s). Give `detached` houses typed from a "1960s/70s rendered" film row a form of their own: wide picture windows, a flat canopy or balcony over the door, low-pitch roof; keep the low walls and add the clipped hedge on top where the row says so (St Ninian's 420-650 R, 25.43 s) | `r_670` against 26.93 s: canted bays; `01_st_ninians` against 25.43 s; regression 710 R cleared | S-M | none |
| 3 | Main session | **Sheets by height; boards by film** | Draw `sheeted_fence` at the row's height class (low 0.9, mid 1.1, high 1.8 m; "over barriers" = barrier height). Drop printed board runs in cells where every covering film row logs `barrier none` at med or high confidence, except the pit wall | `r_4190` against 111.5 s: the shop door shows over the sheet; `r_4110` against 110.15 s: no boards on the bridge; board-against-film metres near 0 outside the pit | S | lowers |
| 4 | Main session | **Height test parse** | In `NOTE_H`: skip a number after "verge", "pavement", "strip", "fence" and "railing"; take a range as its range (lo-hi, plus the band). Re-run the film check on 0.29.0 and 0.30.0 | False misses under 5; the real list kept | S | none |
| 5 | Main session | **Real height misses** | Fix the cells listed in 1.4 from their notes (220 R hedge 2 m at the pavement; 2,620-2,660 R walls 1.5-2 m; 4,140-4,170 R walls 0.6 m; 7,510-7,520 L 1.7 m; 34,250 R 1.5 m; 51,430 L 1 m; 59,970-59,990 L 1.2 m), checking each against its frame first | Height misses (after item 4) under 15 | S | none |
| 6 | Main session | **Override ends** | Handley's frame row from 19,100, not 19,080; taper every film-height override over 5 m at each end; close the terrace behind a retaining wall with a sloped end, not a vertical grass face | `10_handleys` against 398.26 and 399.41 s: no wall on the lawn, no green box; regressions 19,080-19,090 R cleared | S | none |
| 7 | Main session | **Rough verges from the survey** | Extend the rough verge to every lowland cell whose survey notes say long, rough, dry or overgrown grass, or bracken; start Brandish's at 56,430 (1165.46 s); give the 56,245-56,599 R bank a grass face, not moss on rock | `r_56460` against 1165.46 s | S-M | moor-type alpha: measure |
| 8 | Main session | **Single items** | Audit the Brandish yellow-board warning (1165.46 s) into `sign_audit.csv`; re-read 59,450 R against 1227.1 s (rendered house, not a red-brick block, or move the block behind the trees); banner print per card 2; check `line_black` and `bale_wrap_gloss` in the game at the Bungalow and the Nook first, then darken if they read grey there too; keep the Nook's crowd off the hedge top (road level behind the barriers) | Renders at 56,520, 59,400 and 59,470 against the frames; a game capture of the Bungalow kerb | S | none |
| 9 | Main session | **Crowd evidence** | Per card 1: a separate share where the only race-day row for the cell is caveated | Spectator count and `crowd_film_cap.csv` unchanged on the film stretches | S | crowd alpha: small |

**Order:**
- Item 1 decides every cost.
- Items 2 and 3 are the largest look gaps per hour: Bray Hill is the first thing a rider sees after the start, and Union
  Mills is the Sim Centre's own village.
- Item 4 before item 5, so the real list is short.
- Items 6-9 are small, local and independent.
