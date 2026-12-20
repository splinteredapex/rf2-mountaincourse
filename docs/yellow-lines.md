# Yellow lines: where they run and how they are drawn (T-101 audit, 19 Dec 2026)

Chris, 19 Dec 08:35: "Also review our placement of yellow lines". This is a read-only audit of build 0.40.4. The
data file is `data/yellow_line_audit.csv`: one row per stretch and side, in lap stations. It changes nothing: the
survey, the drawing rule and the config are as they were. **SEEN** means read in a film frame at the time given.
**ESTIMATED** means a rule, a measurement taken off a frame, or a guess.

## Method

- **Films.** I read the 2022 car film (`video_car2022`, April 2022, low camera, slow) first, then the 2023 onboard. Where
  those two disagreed I also read Harrison 2025. The 2025 sidecar fairing hides the kerbs in most frames, so it settled
  only Ballaugh and Glencrutchery Road. Frames were cut at the aligned film time for each station
  (`film_survey.Alignment.time_at`, the checked anchors), not by the frame's file name.
- **Sheets** (in `work/yellow_lines_t101/`, not committed):
  - `car/c_*.jpg`: 28 sheets of the car film, 15 frames each, every 50 m.
  - `x_*.jpg`: the three films side by side at the same station.
  - `p*.jpg`: pairs of car film and 2023 frames.
  - `sheet_A` to `sheet_D`: film frame beside the offline render at 11 places (700, 1200, 1930, 4180, 7540, 22990,
    23330, 31790, 37880, 38330 and 30880 m; `render_offline.py`, 1280 x 720, eye 1.2 m).
- **What is drawn now.** I rebuilt the drawn result from `data/road_paint_survey.csv` with the precedence rules in
  `markings.py` (`work/yellow_lines_t101/emulate.py`). It gives L 3.40 km and R 2.85 km, which matches the build's
  6.1 km after the cuts at mouths.
  - Only the 2023 rows and the additions tagged `[car2022 paint]` are drawn. The car film's own yellow rows are never
    drawn.
  - The 14 km "unclear" is the car film's stretch 2 (15.0-22.9 km and 24.0-30.0 km), where nobody logged the yellows.
    The 2023 rows there say none, and that is what is drawn.
- **Geometry.** I measured the line offsets from the OBJs (`objpaint.py`, `kerbpos.py`, Bray Hill 1,100-1,500 m):
  - Road surface edge: 0.115 m inside width/2. Kerb mesh: 0.07-0.19 m inside width/2.
  - Near yellow line: 0.35-0.43 m inside width/2. Far line: 0.50-0.58 m.
  - So the near line is about 0.23 m off the road edge, and the pair spans 0.23-0.46 m (MEASURED from the mesh).

## Where: findings in numbers

I reviewed 19,048 m of each side: every built-up or junction stretch in the brief except 56.0-58.25 km.

| Verdict | Left (m) | Right (m) | Places |
| --- | ---: | ---: | --- |
| agree | 18,847 | 18,906 | everywhere else reviewed |
| add | 0 | 0 | none found |
| remove | 48 | 0 | Union Mills bus stop 4,176-4,224 L |
| change | 0 | 0 | |
| move_ends | 153 | 0 | Ramsey, Albert Square to May Hill, 38,231-38,384 L |
| still_unclear | 0 | 142 | Kirk Michael 22,956-23,021 R and 23,218-23,295 R |
| not reached | 41,750 | 41,750 | open road, the Mountain, 56.0-58.25 km (rows marked `not_reached`) |

Of the 6.25 km drawn, about 6.07 km is in the right place and of the right kind (single or double).

**The empty stretches really are empty.** No yellow kerb lines were SEEN at Union Mills, Glen Vine, Crosby (apart
from the bus stop), Greeba, the Hawthorn, Ballacraine, Ballaugh, Milntown and Schoolhouse, Cruickshank's to the
Hairpin, or Cronk-ny-Mona to Governor's and Glencrutchery Road:
- In the car film, all of these (`car/c_3750` to `c_12500`, `c_26950`, `c_36350`, `c_37100`, `c_38600`, `c_58250`,
  `c_59000`).
- In the 2023 film, at the places checked.
- At Ballaugh and Glencrutchery Road, in all three films.

Cars park at both kerbs in Ballaugh (27,300-27,650 m) and on the right at Cruickshank's (38,650-38,800 m). So
"no yellows in the villages" is the real place, not a gap in the data.

**Where the films differ, the newer one is kept** (the rule is a modern look). Four times the April 2022 car film shows
no right-hand yellow where the 2023 onboard shows a fresh double:
- Bray Hill 447-963 R
- Kirk Michael 23,295-23,864 R (a van is parked at the kerb at 23,330 in 2022; fresh double in 2023)
- Ramsey 37,751-37,792 R
- Quarterbridge Road 1,790-1,969 R (the car camera does not see that kerb)

The 2023 rows are what is drawn, so the verdict is "agree" at medium confidence. These are the first places to check
with a 2024-2026 photo.

**Ends.** Every surveyed run starts and ends within 20 m of where the car film puts it, with one exception: Ramsey
38,231-38,294 L. The 2023 rows have it there; the car film has it at 38,270-38,345 and SEES it at 38,350. The films
are about 45 m apart across the Albert Square mouth. ESTIMATED fix: 38,250-38,345. A photo would settle it.

## How: drawing faults, with counts

The comparisons are 11 renders against film frames, plus the mesh and the survey.

1. **A white dashed edge line is drawn beside the yellows where the white is really the kerb's own paint.**
   - 26 runs: 1,524 m on the left and 782 m on the right.
   - Main places: Kirk Michael 22,998-23,522 L, 23,653-24,001 L and 23,053-23,218 R; Ramsey 37,834-38,122 L and
     38,258-38,348 R; Sulby 31,816-31,910 L.
   - The survey logged "white dashes beside double yellow". SEEN in the 2023 film (23,040 m, 482 s; 37,930 m, 769 s)
     and the car film (37,930 m, 2,152 s): these are the black-and-white blocks painted on the kerb, with the yellows
     just inside them. There is no separate white line on the carriageway.
   - The 14 Dec kerb pass found and fixed the same misreading on Bray Hill only.
   - The model draws the dashes 0.15-0.25 m from the edge and pushes the yellows out to 0.25-0.475 m. The result is a
     stack of white, yellow and yellow that is half a metre wide (renders at 22,990 and 31,790).
   - A further 111 m of yellow overlaps a solid white edge line (Kirk Michael 22,893-22,936 L; Ramsey 37,751-37,792 R;
     Union Mills 4,176-4,186 L).
2. **The yellows stop dead at side-road mouths.**
   - 35 public-road mouths (from `junctions.csv`) lie inside or at the ends of the yellow runs.
   - In life the double yellow turns round the kerb radius into the side road. SEEN in the car film at Kella Road,
     Sulby (31,800 m, 1,818 s) and at Kirk Michael (23,050 m R, 1,335 s).
   - In the model the line is cut at the mouth and nothing is painted on the side road.
3. **The yellows sit too far from the kerb.**
   - Near line about 0.23 m from the edge, pair out to 0.46 m (measured from the mesh).
   - The films show the pair tight to the kerb: the near line about 0.10-0.15 m off, which is one or two line widths
     (ESTIMATED from the 75 mm lines in the car frames at 1,200, 31,790 and 37,880 m).
   - This affects every run: 6.25 km of line in 26 runs.
4. **A bus stop is drawn as a kerb yellow line.**
   - One place: Union Mills 4,176-4,224 L, a 48 m solid single at the kerb.
   - SEEN in the 2023 film (111.6 s): a broken yellow bay border out in the lane by the shelter, BUS STOP style.
   - It should be a `bay` / `bus_stop` row, as Crosby 7,555-7,590 already is.
5. **Colour.**
   - In all 11 renders the yellow is a saturated lemon.
   - The films show pale cream (2022, worn) or warm mustard (2023, fresh).
   - ESTIMATED, because the offline render grades differently from the game. Check this in the game before changing
     anything; `paint_wear.csv` already darkens it.
6. **Yellow beside crossing zig-zags.**
   - Possibly one place: Kirk Michael 22,893-22,950 L. The 2023 film starts the double 50 m before the car film does,
     alongside the crossing.
   - Low confidence.

No faults found:
- **End bars:** none were SEEN at any run end that was read, and none are drawn. This agrees with the films.
- **Single against double:** every run agrees.
- **Zig-zags at crossings:** they replace the yellows correctly (Kirk Michael 22,907 R and 23,560; Ramsey 37,800;
  Crosby 7,540).

## Proposed changes

1. **`pipeline/markings.py`, the edge and yellow block (about lines 699-772): kerb dashes beside yellows.**
   - Where a side has yellow ≥ 1 and the survey's edge is `broken`, draw the dashes as kerb paint, black and white at
     0-0.15 m, or leave them out where a `painted_kerb` row already covers them. Do not draw a white line on the
     carriageway.
   - New switch `markings.yellow_side_dashes_are_kerb: true`; false restores 0.40.4.
   - Why: fault 1. Films: 2023 at 482 s and 769 s; car film at 2,152 s.
2. **`config/track.yaml` `markings.yellow_inset_m`: from 0.25 to 0.12 (ESTIMATED).**
   - Keep 0.20 where kerb paint lies between the yellows and the kerb. That needs an `if` in the same block.
   - Why: fault 3. Films: the car film at 106.5 s, 1,818 s and 2,148 s.
3. **`pipeline/markings.py`, yellow runs that end at a public mouth (`mouth_gw`): junction returns.**
   - Carry the line round the mouth's kerb radius and 10 m (ESTIMATED) into the side road. Use the mouth's span and the
     built side road from `scenery.junctions()` / `sc._mouths`.
   - New switch `markings.yellow_junction_returns: true`.
   - Why: fault 2. Films: car film at 1,818 s (Kella Road) and 1,335 s (Kirk Michael).
4. **Data, through `data/paint_survey_additions.csv` (hand rows, with the merge rules):**
   - Union Mills 4,176-4,224 L: a yellow `none` row plus a `bay` / `bus_stop` row instead of the single line.
   - Ramsey 38,231-38,384 L: move the run to about 38,250-38,345, once a photo confirms it.
   - Write the reason in `docs/windows-findings.md`: Chris's request of 19 Dec and this audit.

## What no film can show: one photo or screenshot from Chris would settle each

| Place | Stations, side | Question | Shot that settles it |
| --- | --- | --- | --- |
| Bray Hill, St Ninian's to Tromode Road | 447-963 R | yellows on the right kerb today? (none in 2022, double in 2023) | Street View from the crossroads looking down the hill |
| Kirk Michael main road | 23,218-23,864 R | double on the right between the lychgate and Cooper's Close? (none in 2022) | Street View outside the church |
| Kirk Michael, by the courthouse crossing | 22,893-23,021 L and R | where the yellows start against the zig-zags | Street View at the crossing |
| Ramsey, Parliament Square exit to May Hill | 38,231-38,384 L | where the run starts and stops at the Albert Square mouth | Street View at the mouth |
| Ramsey, Bowring Road approach | 37,751-37,792 R | yellows before the crossing? | Street View at the school |
| Braddan, "Welcome to Braddan" sign | 2,457-2,512 R | single yellow on the right? | Street View |

Not reached: Glen Helen, Ginger Hall, Lezayre, the Bungalow (a yellow box is already drawn from the 2023 film), the Creg,
and Hillberry to Cronk-ny-Mona (56.0-58.25 km). The drawn values there are the 2023 survey's, mostly none.

## Drawing fixes made (T-101, road lane, 19 Dec 2026)

Four switches in `config/track.yaml` `markings`, all on; each `false` gives back the paint of 0.40.4. They were proved on
five section builds that hold every yellow line on the lap (Bray Hill to Braddan 0.05-2.6 km, Union Mills 3.9-4.7, Kirk
Michael 22.6-24.2, Sulby 30.5-32.1, Ramsey 37.4-38.7). Code: `pipeline/markings.py` (edge and yellow block; `Paint.yellow_returns`);
tests: `tests/test_t101_yellow_lines.py`.

| Switch | What it does | Before (0.40.4) | After |
| --- | --- | --- | --- |
| `yellow_side_dashes_are_kerb` | A broken edge line logged under a yellow line is drawn as 1 m black-and-white kerb blocks (0-0.15 m), not white dashes on the tarmac; `plain_kerb_m` runs get neither, `keep_dashes_m` runs keep the dashes | 20 runs of white dashes inside the yellows, 1,606 m L and 777 m R | none; 1,646 m of kerb blocks added; 353 m left plain; 23 m kept as an edge line |
| `yellow_tight` | Near yellow line 0.12 m inside the road edge, 0.20 m where kerb paint lies inside it | 0.25 m (pair 0.25-0.475 m) | 0.12-0.345 m; 0.20-0.425 m beside kerb paint |
| `yellow_junction_returns` | A yellow line that reaches a public side road's mouth turns round the kerb (the rule bellmouth radius, at most 4.5 m) and runs about 10 m into the side road, on built tarmac only | cut dead at every mouth | 56 corners at 35 mouths, 1,385 m of line (both lines of each double); no corner had to stop for want of tarmac |
| `union_mills_bus_stop_t101` | The data row tagged `[T-101 bus stop]` (Union Mills 4,176-4,224 L, yellow none) | a 48 m single yellow at the kerb | none; the bay row 4,191-4,223 draws the broken yellow bay border |

Yellow along the course (MEASURED in the section builds): left 3,298 m before, 3,277 m after (-48 m at Union Mills, +27 m
where lines now run on to the kerb's corner); right 2,771 m before, 2,774 m after.

**Each run of white dashes, checked in the frames** (full-resolution 2023 frames and 2022 car frames,
`work/yellow_lines_t101/t101/`, not committed). SEEN: a black-and-white painted kerb with the yellows just inside it at
Bray Hill 417-429 L (2023, 21.9 s), 540-614 R (24.4 s), 1,470-1,546 R (41.2 s); Kirk Michael 22,998-23,521 L (car film
1,336.9-1,366.0 s; 2023 482.9 s), 23,053-23,217 R (2023 482.9 s), 23,577-23,635 L (492.2 s), 23,653-23,999 L (495.0 s);
Sulby 31,816-31,909 L (639.2 s, at full resolution: the white blocks lie on the dark kerb between the yellows and the
footway); Ramsey 37,834-38,121 L (car film 2,150.1 and 2,158.0 s; 2023 770.0 s) and 38,240-38,347 R (781.3 s). Taken as
kerb paint where kerb paint was already logged (not checked by eye): 22,899-22,935 L, 1,914-1,968 R, 38,072-38,122 R,
38,395-38,530 L. SEEN plain (no white at all): 1,001-1,025 R (32.1 s), 23,577-23,647 R (492.2 s), 23,731-23,863 R (495.5,
496.7 s), 31,674-31,690 R (636.7 s), 38,240-38,346 L (car film 2,184.8 s; 2023 782.0 s). SEEN a real broken edge line on
the tarmac: 22,998-23,020 R (481.3 s; the single yellow there is still unclear). Not looked at: Crosby 7,595-7,600 L (6 m)
and Sulby 30,934 L (1 m).

**Returns.** ESTIMATED: the radius (the rule bellmouth's, by road class), 10 m into the side road, and that every public
mouth reached by a yellow line has them (SEEN at two: Kella Road, Sulby, car film 1,818 s; Kirk Michael 23,050 m R,
1,335 s). Where two mouths share one cut (Alexander Drive, Parliament Square), only the outer corners get one; the
course's line is never drawn between them. The returns follow the built mouth, which is the map's: at Devonshire Road
(1,767-1,779 L) the map's mouth is about 9 m before the film's, so the line turns there too. The course's line now ends at
the tangent of the corner: up to 14 m further into the old cut (Alexander Drive 1,652-1,665 L) or a few metres short of it.

**Not changed here:** the ends at Ramsey 38,231-38,384 L (a photo first), the colour, and Kirk Michael 22,956-23,021 R. The
0.40.4 build draws yellow at Ramsey 38,155-38,196 L and 38,213-38,294 L, which the audit table lists as "drawn none"
(38,123-38,231 L): the 2023 survey is unclear there and the older film log fills it. To check with the Ramsey photo.

**Recheck of the "none seen" places** (item 5; a fork of this session, 13 minutes; `work/yellow_lines_t101/recheck/`).
A thin-yellow-line detector read every decoded frame (car film 11,564, 2023 3,239, Harrison 898; tuned on Kirk Michael,
Sulby and Ramsey). It works on the 2023 film and is weak on the 2022 car film's pale lines, so the verdicts are from the
eye: all 345 car-film frames at 20 m (39 sheets) over the seven places it covers, 16 of 23 sheets of the 2023 film, one of
four Harrison sheets (its fairing hides the kerbs). Result, SEEN: no yellow kerb line on either side at Union Mills
(3,700-4,800), Glen Vine, Crosby (apart from the bus stop 7,540-7,600 L, drawn), Ballacraine, Ballaugh (a yellow utility
plate at 27,620 L, 568.4 s, not a line), Hillberry, Signpost (59,160 R, car film 3,205.6 s: buff blocks between white
dashes read as weathered kerb, low confidence), Governor's and Glencrutchery Road (a yellow box marking inside the Police
HQ entrance at about 60,520 L, 1,264.2 s, off the carriageway). The audit's verdicts stand.
