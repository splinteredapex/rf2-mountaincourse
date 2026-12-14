# Review of full-lap 0.28.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus). It was read-only: this file is its only repo output. Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.27.0.md`. **0.28.0 has not
been driven.** 0.29.0 is building in `build/lap`. What it already does (`docs/handoff.md`, "14 Dec, late evening") is not
planned again here.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.28.0.md`, `review-v0.27.0.md`, and the 14 Dec sections of
  `docs/windows-findings.md`;
- logs: `out/logs/build_v0.28.0.log`, `export_v0.28.0.log` and `film_check_v0.28.0.log`, against the 0.27.0 logs;
- the film check `out/film_check/v0.28.0/` (`regressions.csv`, heights);
- the backup `out/backup/build_lap_v0.28.0`, each file compared with 0.27.0's where both builds have it:
  - `signs.csv`, `sign_atlas.png`, `buildings.csv`, `landmarks.csv`;
  - `crowd_people.csv`, `crowd_film_cap.csv`, `crowd_supports.csv`;
- config: `config/crowds.yaml` (busy, seated, start_finish step, sight fallback), `config/track.yaml` (apron_wall,
  exit_wall, start_lights), `config/course.yaml` (Windy), and `pipeline/signs.py` (`boarded`, how sign faces are stacked);
- data: `data/sign_audit.csv` and `data/raceday_survey.csv`, at Windy and Kirk Michael.

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Renders (not for committing: several show partner boards):**
- **The main session's:**
  - all 20 of `out/renders_0.28.0_places/`;
  - the first eight of `out/renders_0.28.0_corners/` (the rest were still rendering).
- **18 of my own**, of the backup, one at a time with `tools/render_offline.py`, in
  `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/r28/`, at stations 0, 40, 100, 660, 740, 900,
  2,560, 2,660, 2,680, 2,745, 2,780, 22,800, 23,890, 27,215, 46,960, 50,420, 52,060 and 60,620.

**Sources credited:**
- **The 2023 onboard lap** (`work/video_2023/tt2023_raw.mp4`, Richard Quayle, chase camera). Frames were cut into the
  scratchpad only, with `tools/film_survey.py frame video_2023 ... --grab` and ffmpeg: 14.06, 15.87, 26.77, 28.11, 30.17,
  31.02, 74.80, 79.2, 79.95, 82.28, 82.8, 83.21, 110.15, 476.1, 476.6, 477.07, 498.08, 933.41, 975.58, 994.54, 1036.8,
  1044.5, 1074.3, 1075.0, 1075.66, 1076.41, 1076.8 and 1265.50 s.
- **The 2025 onboard lap** (`work/video_harrison/harrison_raw.mp4`, Dean Harrison, handlebar camera; race day): 18.78,
  21.52, 29.98, 32.45, 62.54, 407.50, 767.78, 802.66, 854.41, 888.11 and 1047.66 s. The handlebar framing hides most
  verges, so it was used only where it shows the place.
- **The project's surveys:** `data/sign_audit.csv` (reverse check rows) and `data/raceday_survey.csv`.

**Caveats (carried):**
- **Offset:** a render at a station shows a place about 40-50 m further on than the film frame at the same station.
- **Colour:** the offline renderer grades saturation x1.5 (`windows-findings.md`, 14 Dec). Colour numbers below compare
  hue and lightness, and lightness is the less exposed to that grade. They are still only a guide to what the game shows.

## 1. Summary, most important first

1. **Every two-faced speed terminal on a yellow board shows its rear sign above the front one** (SEEN in two renders;
   21 signs, all new in 0.28.0, COMPUTED from `signs.csv`).
   - **The Ballacraine 30 (12,209 R),** in corner render `05_ballacraine` (cropped in the scratchpad,
     `ballacraine_sign_crop.png`):
     - a second yellow board stands about 0.25 m higher than the front board;
     - the top of the rear "national speed limit" disc shows as a black-ringed arc over the front board;
     - the post runs up the face of the board.
   - **Ballaugh's 30 (27,237 R),** in my `r_27215`: the same, with the red ring of the rear 40 showing over the top. Its
     partner on the left (27,237 L) is buried in the hedge bank: only one yellow corner shows.
   - **Which signs:** every sign written `backed | rear backed` in `signs.csv`:
     - Quarterbridge area 3,587 L/R; Ballagarey 5,607 L/R; Ballacraine 12,199 L and 12,209 R; 12,308 L;
     - Cronk-y-Voddy 16,557 L/R; Kirk Michael 22,467 L; Ballaugh 26,907 L/R and 27,237 L/R;
     - Sulby 30,822 L and 30,827 R; Ginger Hall 32,639 L/R; Ramsey 39,505 R; Hillberry 57,535 L and 57,537 R.
   - 0.27.0 had none of these.
   - **The likely cause (ESTIMATED):** `pipeline/signs.py` stacks the front and rear faces from the same foot height.
     So the rear board must come out taller than the front: the NSL and 40 cells in `sign_atlas.png` are taller than the
     30 cell. Either way, the rear face is drawn where the rider sees it.
   - These are the village gateways: every rider passes about 20 of them a lap, at eye height.
2. **The moor's colour is now right, but it is too light, and its plants read as spots and stripes** (COMPUTED: mean
   hue and lightness of matched patches in the renders and the 2023 frames; SEEN by eye).
   - **Hue is fixed:** the `moor_film` olive brought the Verandah's ground from hue 55 to 66 (0.27.0 against 0.28.0,
     place render 18). The film's bank there is hue 61 (994.54 s).
   - **Lightness is the gap:**

     | Patch | Render | Film | Frame |
     | --- | --- | --- | --- |
     | Verandah right bank (sunlit) | 0.52 | 0.33 | 994.54 s |
     | 47 km near right verge | 0.65 | 0.39 | 975.58 s |
     | 47 km slopes | 0.55-0.59 | 0.55-0.61 | 975.58 s |
     | Windy left ground | 0.48 | 0.55 | 1076.41 s |

     - The slopes and Windy roughly match. The sunlit near verges and banks are about 0.2 too light, about 50 % too much
       light.
     - **Answer to the brief: the sunlit verge is still too bright.**
   - **The moor plants:**
     - The tussock and heather cards stand as evenly spaced dark clumps on a smooth ground: a polka-dot look (`r_46960`,
       `r_50420`, `r_52060`, place renders 17-19). The films show a fine, continuous sward of bleached straw grass, with
       darker patches only where heather or gorse grows (1036.8, 1044.5, 1075.0 s).
     - The verge fringe draws its straw tufts as long parallel ribbons along the road edge, which read as combed rows.
       These are the `MoorFringe` ribbon quads (15,807 of them).
   - **The verge itself:** between 51,900 and 52,150 L the films show a strip of bare earth and a wet ditch, 1-1.5 m
     wide, along the left edge (1075.0, 1076.8 s). The build has grass to the tarmac.
3. **The Braddan Bridge right parapet is drawn white, but the film shows grey stone and galvanised rails** (SEEN: `r_2660`
   and `r_2680` against 79.2 and 79.95 s).
   - **The build:** a white-rendered parapet with a white picket-style railing on top, from the bridge to about 2,760 R.
   - **The film:**
     - a grey rubble parapet about 1 m tall, bare at 79.2 s;
     - over the bridge itself, a galvanised grey railing of two or three tubular rails with a mesh panel under them, and
       a green lamp post (79.95 s).
   - The 14 Dec finding's "white steel mesh" is not what these two frames show.
   - **The left-side bars before the roundabout are right:** white upright bars on a low wall (74.80 s; `r_2560`).
4. **The start and finish crowd now shows, as the films do** (SEEN).
   - **What works:**
     - **The start-line wall:** behind it, heads and shoulders clear the wall at 40 m (`r_40` against 14.06 s).
     - **Glencrutchery Road:** a line of people stands behind the pit wall and in the Grandstand (`r_60620` against
       1265.50 s and 2025 1047.66 s). In 0.26.0 the render showed only the boards there.
   - **What is still off:**
     - **The pit-exit strip:** at 0-90 L the build draws a pale concrete apron about 14 m wide between the white line
       and the wall. The 2023 frame (14.06 s) shows one grey tarmac lane, about 3-4 m wide, with the wall at its far side.
       `track.yaml` already marks the width ESTIMATED. It is the most visible wrong surface at the start (ESTIMATED).
     - **Crowd density:** the film's crowd along the wall at 30-70 L is shoulder to shoulder. The render's is a sparse
       line, about a third as dense by eye.
     - **The marquees:** the white marquee roofs behind the crowd in the film are not in view.
   - The grey railings behind the apron wall (-178 to -22) are there, but too thin to judge in the offline render.
5. **The Windy Corner sign has no yellow board; the fence change is right** (SEEN).
   - **The fence:** 1076.8 s shows open grass and gorse to the marker posts past 52,120 L, with the wire fence far up the
     slope. `r_52060` agrees.
   - **The sign:**
     - The film shows the bend sign beside the sentry box on a **yellow backing board**: 1075.0 and 1075.66 s, where it
       reads as yellow with two red diagonal bars at an angle.
     - The build's sign (52,135 L, `warn:bend_right`) has no board. It is a 13 Dec placing-check row, so the reverse
       check's board pass never reached it.
     - Every other Mountain warning on a yellow board matches its frame, for example 50,454 L (`r_50420` against
       1044.5 s).
6. **The sight fallback raised 1,061 people on new banks and timber staging, much of it for one or two people**
   (COMPUTED: `crowd_supports.csv`, 0.27.0 against 0.28.0).
   - **What grew:**

     | Support | 0.27.0 | 0.28.0 |
     | --- | --- | --- |
     | Bank | 2,731 m, 989 people | 3,891 m, 1,323 people |
     | Timber staging | 556 m, 267 people | 910 m, 441 people |

   - **Most staging is for a handful:**
     - 62 of the 112 staging runs (289 m) hold two people or fewer, on boxes 2-14 m long, up to 2.2 m tall
       (`film_fallback.max_m`).
     - The staging is drawn as plain brown stepped blocks; the Braddan churchyard tiers in `r_2680` and `r_2745` are an
       example.
     - The films show these people standing on natural raised ground: banks, gardens, field edges (ESTIMATED from the
       frames above).
   - **The top-up mostly reaches its target, with exceptions:**
     - It added 509 people to 115 stretches.
     - **But not every stretch is 0.9-1.5 x:** 118 of the 397 film stretches still show under 0.9 x their heads, and 41
       place nobody. Most of those are one or two heads, 155 heads in all.
     - 33 stretches with three or more heads sit at 0.81-0.89 x. Examples: Hillberry's stand, 57,740 L, 51 of 57;
       Braddan seated, 2,790 L, 37 of 41; Laurel Bank, 14,340 R, 23 of 28.
     - That is close, and not a problem in itself. But the CHANGES line overstates it.
7. **The Braddan seated crowd is in the right place at the right size, with the wrong chairs** (SEEN: `r_2780` and
   `r_2745` against 82.28, 82.8 and 83.21 s).
   - **Right:** about 40 seated in rows behind the padded boards, past the church (37 of 41 heads seen from the saddle).
   - **The chairs:** the film's are white plastic. The render's are red and blue camping chairs, from the crowd atlas.
   - **The new wall runs too far:** it is the film check's only regression. At 2,840 L the low coped wall of the seated
     row runs into the block-paved forecourt, which the film logs as open (`regressions.csv`). End the wall about 2,830.
   - **A field to check:** at 2,650-2,780 L the render shows an open field of motorhomes and tents behind the boards.
     The 2023 frames (79.2, 82.28 s) show churchyard trees, the church and a few marquees (ESTIMATED: the field may lie
     beyond what the chase camera frames).
8. **Bray Hill reads as 1930s semis now; the gardens in front of them and the bottom of the hill still do not** (SEEN).
   - **The houses are right in kind:** brown pebble-dash and buff brick semis, hipped tile roofs, canted bays, two
     storeys (`r_660` and `r_740` against 26.77 and 28.11 s).
   - **What is still wrong, along the road:**
     - **At about 660-700 both sides,** the houses stand behind open sloping lawns and wide flat junction aprons. The film
       (26.77 s) shows an unbroken line of brick or rendered garden walls with piers, gates and clipped hedges at the
       pavement.
     - **At 740-800 R,** the low retaining wall in front of the gardens is drawn pale cream. The film's is dark grey
       (28.11 s).
     - **At 900-960 L,** the render shows a large cream two-storey Georgian block, with about 40 people standing on the
       lawn in front of it. The film (31.02 s) shows a grey flat-roofed shelter, and people behind yellow barriers on the
       pavement.
     - **The right-hand house there** is drawn as a hipped bungalow. The film shows a grey-rendered two-storey house
       with a mock-Tudor gable.
   - **The painted kerbs are right:**
     - 939-963 R: the black-and-white kerb blocks are clear in 31.02 s.
     - 730-865 L: they show in `r_740`.
9. **Sign reliability: more signs land in the road, and each is moved clear** (SEEN: build log).
   - 19 signs were placed in the road (0.27.0: 3); 136 were moved clear (83). Every move is 0.08-0.61 m (`signs.csv`),
     so none ends far from where the film puts it.
   - The 53 new rows are all SEEN. Two spot checks:
     - Kirk Michael's 20 is on a black board, as its audit row reads.
     - The Mountain warnings at 50-52 km are on yellow boards (1044.5 s).
   - `sign_reverse.py` failing the build on an unexplained filmed sign is the right guard.
10. **The Kirk Michael garden walls are right** (SEEN: `r_23890` against 498.08 s).
    - The low white garden walls, white piers and planting in front of the stone terrace at 23,902-23,960 R read as the
      film does.
    - **The houses:** the first stone houses read a storey taller than the film's long, low two-storey row (ESTIMATED).

**What is right (beyond the above):**
- **Mountain warnings:** triangles on yellow boards at 50-52 km, as the film shows.
- **Ballacraine 30:** the yellow board is the right colour and size, apart from finding 1.
- **The 2,600 L bar railing.**
- **Union Mills:** the parapet rail is in the data, and the film shows it (110.15 s). It is not in view in the corner
  render.

## 2. The 0.28.0 changes against the films

| Change | Verdict | Evidence |
| --- | --- | --- |
| Reverse sign check, 53 new rows (the log says 54) | Rows SEEN and placed; **two-faced yellow-board terminals show their rear face** (21) | 1.1, 1.9 |
| Yellow backing boards | Right colour and size; Windy's 52,135 L missed | 1.5; 1044.5, 1075.0 s |
| Start/finish step and railings | **Works:** heads over the wall, Glencrutchery Road crowd seen; exit strip too wide and pale; crowd thin | 1.4 |
| Sight fallback and top-up | Works; +1,514 m of supports, many brown boxes for one or two people; 33 stretches of 3+ heads at 0.81-0.89 x | 1.6 |
| Braddan seated crowd | **Right** place and count; chair colour; wall into the forecourt (regression 2,840 L) | 1.7 |
| Start-line wall to +90 m | **Right** in form and height | `r_40`; 14.06 s |
| Windy near-left fence off | **Right** | 1076.8 s |
| Kirk Michael garden walls | **Right** | `r_23890`; 498.08 s |
| Bray Hill 1930s houses | **Right type**; garden walls missing at 660-700, wrong block at 900-960 L | 1.8 |
| Braddan Bridge railings | Left bars right; **right parapet white, film grey stone and galvanised** | 1.3 |
| Bray Hill painted kerbs | **Right** (31.02 s for 939-963 R) | 1.8 |
| Moor colour olive | **Hue right; 0.2 too light** on sunlit verges and banks | 1.2 |
| Offline renderer `--textures` | Works: section renders show the real tarmac | all renders |

## 3. Reliability

**Build:** clean.
- Survey alignment: worst km median 72 m (km 49); 0 failed (unchanged).
- The verge-overlap warning ("a bend is tighter than the corridor width") is still there, as in 0.26.0 and 0.27.0.

**Export:** 14,470 meshes (0.27.0: 14,411), 195 materials, no error or traceback lines, exit 0.

**Film check:**
- Edges 96.8 %, buildings 91.9 %, runs of 30 m or more 20, unclassified 0. All the same as 0.27.0, except that 0.28.0
  classifies the Nook blocks.
- **One regression:** 2,840 L, `extra` barrier and wall on an open forecourt (1.7).
- Heights: all within 94.5 % (unchanged).
- All 31 places `ok`.

**Film coverage (build log):**

| Side | Film | Map | Old log | Film-open | Rule | Bare runs over 100 m |
| --- | --- | --- | --- | --- | --- | --- |
| Left | 82.1 % | 3.3 % | 0.2 % | 10.5 % | 3.9 % | 0 |
| Right | 82.6 % | 2.9 % | 0 % | 10.7 % | 3.8 % | 0 |

Coverage is unchanged within 0.1 point.

**Crowd:**

| Measure | 0.27.0 | 0.28.0 |
| --- | --- | --- |
| Spectators | 11,119 | **12,151** |
| Rule-made | 6,918 | 7,113 |
| Film-seen | 3,529 | 4,328 |
| Sunk | 0.86 % | 0.86 % |
| Head hidden | 5.01 % | 4.73 % |
| Unsupported | 26 | 27 |
| Film cap | 0.89 x | 1.10 x (worst stretch 2.33 x) |

- Blind film stretches (seen by the films, nobody visible in the build): 0.

**Tooling gaps (new):**
1. No check that a two-faced sign's rear face stays inside its front board's outline (1.1).
2. No check that a sign stands clear of a hedge or bank face (27,237 L).
3. Signs placed before the reverse check (13 Dec rows) are not offered the yellow board (1.5).

## 4. Performance (COMPUTED from the logs; the game unmeasured)

| Measure | 0.27.0 | 0.28.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,244,909 tris / 881 objects | **1,250,050 / 887** | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.007 M / 1.117 M / 1.191 M | 1.011 M / 1.122 M / 1.196 M | — |
| Lap triangles | 15,224,220 | 15,236,516 | — |
| Textures | 1,687.2 MB, 523 DDS | 1,687.2 MB, 523 DDS | 3 GB per view |
| Collision | 1.33 M tris | 1,329,515 tris | — |
| Spectators / Crowds / Signs / Walls (lap tris) | 46,964 / 165,538 / 4,358 / 2,298,080 | 56,976 / 171,832 / 6,562 / 2,309,286 | — |

- **0.28.0 costs about 0.4 % more in the worst view than 0.27.0.** The extra 1,032 spectators and the supports
  under them are the largest part (ESTIMATED). Crowd cards are alpha-tested, so they are fill-rate cost in the dense
  views (Bray Hill, Braddan, the start).
- **Frame rate has still not been measured since v12.** The TestBed fps run is still waiting on Chris. Ranked fps risk
  (ESTIMATED), unchanged in kind:
  1. moor and tuft alpha (`MoorCover` 648,696 tris);
  2. hedges and crown cards;
  3. crowd cards: now 12,151 people. 0.29.0's 0.2 rule share will cut these.

## 5. Cards for Chris

None new. The two from review-v0.27.0 (rule crowds where both films show nobody; corner boards) are taken up by 0.29.0.

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60+ fps on the
Sim Centre's RTX 3080 rigs. Ranked by how far each holds the course back.

Not listed, because 0.29.0 already does them:
- the crowds at 0.2 where the films show none; sign pads tied to signs; the Ballacraine under-panels;
- the Nook bales, kerb and barrier ends; the corner-board sketches; far crown cards only over film woods;
- edge heights and the height test; the Grandstand run-in; the Douglas suburb types and St Ninian's walls;
- Snugborough; the Bungalow turf; rough lowland verges; banner boards; the forecourts and Spar.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No fps since v12; 15.2 M lap tris, 1.7 GB, moor and crowd alpha; 12,151 spectators | 4 |
| 2 | **Village gateway signs** | 21 two-faced yellow-board terminals show their rear face over the top; 27,237 L in the hedge | 1.1 |
| 3 | **Mountain ground: value and texture** | Sunlit verges and banks about 0.2 too light; moor plants as evenly spaced dark spots; fringe straw as combed ribbons; bare earth and ditch at the edge not drawn | 1.2 |
| 4 | **Start/finish ground** | Pit-exit strip about 14 m of pale concrete, against one grey lane of about 3-4 m; crowd density about a third of the film's | 1.4 |
| 5 | **Crowd supports** | Brown timber boxes for one or two people (62 runs); stands as plain stepped blocks | 1.6 |
| 6 | **Braddan detail** | Right parapet white, film grey stone and galvanised; seated chairs red and blue, film white; wall into the forecourt; camp field to check | 1.3, 1.7 |
| 7 | **Bray Hill frontages** | Garden walls, piers and hedges at the pavement missing at 660-700; bottom-of-hill block and crowd at 900-960 L; pale retaining wall at 740-800 R | 1.8 |
| 8 | **Board coverage** | Windy's 52,135 L, and any other pre-reverse-check row the film shows on a board | 1.5 |
| 9 | **Check tooling** | No checks for rear faces, signs in hedges, or boards on older rows; no ground-value check against the films | 3 |
| 10 | **Shader state, road feel, light, AI, package** | Carried: scenery IBL off since 0.19.2; Ballaugh −2.72 g; mist and dusk untested; `.aiw`; ModMgr | review-v0.26.0 |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris | **fps** | Carried: TestBed lap at Full and High on the installed build; captures at Bray Hill 700, Braddan 2,700, the start, Windy | fps by km in a findings section | S | none |
| 2 | Main session | **Two-faced boards** | In `signs.py`, centre the rear board on the front board's outline: the same board size for both faces (the larger), each disc at the same height; the post stops under the board top, or runs behind it. Move 27,237 L clear of the hedge face. Add a build check: a rear face's outline must lie inside its front board's | `05_ballacraine` and `r_27215`: one yellow board, no arc above it; 27,237 L in view | S | none |
| 3 | Main session | **Mountain ground value** | Darken `moor_film` and the moor verge in sunlight by about 0.15-0.2 in lightness (albedo about 0.7 x on the verge and bank); add a bare-earth and ditch strip where the survey logs one (51,900-52,150 L first). Thin and cluster the tussock cards (patchy, not even); replace the fringe ribbons with scattered tufts | Place renders 17-19 and `r_46960` against 975.58, 994.54, 1075.0 s: lightness within 0.05 of the film on the matched patches; no visible rows | S-M | moor alpha: measure |
| 4 | Main session | **Pit-exit strip** | Narrow the drawn strip at 0-90 L to one tarmac lane of about 4 m (track.yaml `exit_wall`), in grey tarmac, not hardstanding; the crowd stays at the wall. Raise the 30-70 L film stretch so the crowd stands shoulder to shoulder | `r_40` against 14.06 s | S | none |
| 5 | Main session | **Supports** | Draw staging only where it carries three people or more, or where a film row names a stand or scaffold; otherwise a raised earth bank, or the person stays hidden. Give timber staging planks and a rail, not a solid block | `r_2680` against 79.2 s; staging runs with two people or fewer under 10 | S | lowers |
| 6 | Main session | **Braddan** | Right parapet at 2,671-2,760: grey rubble, with galvanised tubular rails and mesh over the bridge span (79.2-79.95 s); white chairs in the seated rows; end the seated-row wall at about 2,830 L; check the 2,650-2,780 L camp field against Chris's aerial | `r_2680` and `r_2780` against the frames; regression cleared | S | none |
| 7 | Main session | **Bray Hill frontages** | Garden walls with piers and hedges at the pavement, 640-720 both sides (26.77 s); grey retaining wall at 740-800 R; 900-960 L: the grey shelter, crowd on the pavement behind yellow barriers, the right house grey two-storey mock-Tudor (31.02 s) | `r_660`, `r_740`, `r_900` against 26.77, 28.11, 31.02 s | S-M | none |
| 8 | Main session | **Older sign rows on boards** | Re-read the 13 Dec placing-check signs against their frames and set `board` where the film shows one (Windy 52,135 L first) | Windy render against 1075.0 s | S | none |

**Order:**
- Item 1 decides every cost.
- Items 2 and 3 are the largest look gaps per hour: the signs are at every village, and the moor fills a quarter of
  the lap.
- Items 4-8 are small, local and independent.
