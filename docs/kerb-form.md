# Kerb form: are the black-and-white kerbs raised? (T-109 step 1)

Research of 19 Dec 2026, from Chris's note that day: "Lots of the black and white kerbs show flat in our renderings but
they're actually painted raised kerbs in real life, so we need to verify that." Data: `data/kerb_form_survey.csv`
(one row per run or part of a run). Frames and scripts stay in `work/kerb_form_t109/` (private, not committed).
**SEEN** = looked at in a frame; **ESTIMATED** = judged or worked out.

## Answer

**Chris is right.** Of 14,642 m of kerb paint in the build, the films show **13,461 m (92 %) on raised kerbstones**.
The paint covers the vertical face as well as the top. Only 208 m is flat paint on the tarmac. 629 m has no kerb paint
at all, so the survey or T-101 put it there by mistake.

## Method

- **The runs.** The list is every run the build paints:
  - the `painted_kerb` rows of `data/road_paint_survey.csv`;
  - the T-101 runs, where white dashes inside yellow lines are drawn as kerb paint. These were found the way
    `markings.py` finds them (broken edge under a yellow line, less `plain_kerb_m` and `keep_dashes_m`);
  - the `kerb_painted` rows of `data/roadside_reference.csv`.

  Overlaps were merged per side into **94 runs, 14,642 m: 8,235 m L and 6,407 m R**. The build measured 13,033 m plus
  1,646 m from T-101. It leaves out public mouths, so it is a few metres less.
- **Frames for each run:**
  - From the films each survey row names, at the row's own times: `video_2023` (race week) and `video_car2022`
    (April 2022). Each frame is a full-resolution crop of that side.
  - From the **April 2025 open-road 360 lap** (`video_lap360_2025`): 1 to 3 flat views looking down at that side.
    It was timed from the proposed anchors in `docs/film-witnesses.md` §6, plus three added for Bray Hill
    (404 m at 248 s, 955 m at 289 s) and three for the Nook and Governor's (3,688 s, 3,708 s, 3,722 s). Its timing is
    only good to ±40 m.
  - The 360 lap was the best witness. It looks down from above an open car onto both kerbs, so a kerb's face and the
    step behind it are plain to see.
- **Who read them.** Four read-only helpers read the 94 runs (K001-K094) at full size, under one rubric
  (`work/kerb_form_t109/BRIEF.md`). I spot-checked the Gooseneck, Bray Hill, Kirk Michael, Waterworks and K025.
- **How a kerb was judged.** Raised = a lit or shadowed vertical face and a step down to the tarmac. Height ESTIMATED
  against the 0.10 m line width, the ~0.3 m kerb width or a tyre.
- **Paint changes by year; the kerb does not.** Paint is renewed for race week: the 2023 race film shows more and
  fresher paint than April 2022 or 2025. Many country kerbs are plain or faded in April 2025. The row's **form** is the
  kerb's, whatever the paint that year.

## Totals (metres)

| Form | Left | Right | Total |
| --- | ---: | ---: | ---: |
| raised_kerb (kerbstone, paint on face and top) | 7,774 | 5,687 | **13,461** |
| flush_paint (on the tarmac) | 15 | 193 | 208 |
| dropped (kerb lowered at a mouth, drive or zebra, inside a run) | 158 | 89 | 247 |
| none (no kerb paint in any film) | 288 | 341 | 629 |
| unread | 0 | 97 | 97 |
| **All logged runs** | **8,235** | **6,407** | **14,642** |
| New (not in any run): raised 20 m L (Ballaugh island), unread 26 m R (Bray Hill) | 20 | 26 | 46 |

**Confidence of the raised metres:** high 10,887, med 2,144, low 430 (all ESTIMATED).

**Kerb heights (ESTIMATED):**

| Height | Metres | Where |
| --- | ---: | --- |
| 0.11-0.13 m | 11,172 | Most kerbs |
| 0.15-0.17 m | 281 | Gooseneck, Governor's road and hairpin island, Ballaugh Bridge plinth |
| 0.06-0.10 m | 2,028 | Low country kerbs at Cronk-y-Voddy (K032, K033, K037), Highlander (K020, K024), K028, Brandywell |

**What stands behind the raised kerbs:**

| Behind | Metres |
| --- | ---: |
| Footway or pavement | 10,662 |
| Grass verge | 1,698 |
| Tarmac strip (country footways and lay-bys) | 992 |
| Bank | 95 |
| Railings | 34 |

## Beside a built pavement?

**About half the paint lies beside a surveyed pavement** (ESTIMATED).

- **The measure.** It is taken from `data/ground_strip_survey.csv` (`strip = pavement`), against the run metres:
  - 7,347 m of the 14,642 m;
  - 6,660 m of the 13,461 m raised.
- **Why it is only estimated.** The per-row `pav` of `scenery.py` is not written to the build (`build_info.yaml` has
  totals only), so this needs no build. The build also draws map-rule pavements (1,935 m L and 1,895 m R in 0.40.x),
  so the built figure is a little higher.
- **The gap.** The films show a footway behind 10,662 m of raised kerb. So about 4 km of painted kerb fronts a footway
  that the ground-strip survey logs as verge or none, mostly narrow tarmac footways in the country (Glen Helen,
  Cronk-y-Voddy, Kirk Michael to Ballaugh).

## The famous places

The film and time are the clearest frame. "360" is `video_lap360_2025`.

| Place | Run, metres, side | Form | Frame |
| --- | --- | --- | --- |
| Start/finish, pit wall | K001, 6-53 L | Raised, about 0.12 m, white face lit; pavement behind | 2023 12.1 s |
| Bray Hill | K002, 416-927 L; K003, 540-614 R; K004, 939-963 R | Raised pavement kerb throughout, blocks about 0.8 m. Painted round each mouth's corner in April 2022 and 2025; along the whole run in race week 2023. Mouths at about 420, 690, 745 and 810 m | car 2022 66.8 and 72.8 s; 360 250-281 s; 2023 29.4 and 31.0 s |
| Quarterbridge | K010, 1,914-1,969 R; K011, 2,000-2,040 L | Raised, 0.12 m; pavement behind on the right, grass behind on the left | 2023 53.2 and 60.5 s |
| Braddan Bridge | K012, 2,700-2,745 R | Raised, 0.11 m, 1.5 m blocks; pavement and railings | 2023 80.5 s |
| Union Mills | K013, 4,176-4,223 L | Raised, about 0.10 m; a mouth at about 4,195-4,207 | 360 510-512 s |
| Crosby | K018, 7,510-7,600 L | Raised, 0.13 m, 2 m blocks; plain at the zebra (7,542-7,558) | 2023 164.0 s |
| Ballacraine | K027, 11,220-11,235 L | **Flush**: a continuous white band about 0.3 m wide across a STOP mouth, not kerb blocks | 360 941.5 s; car 2022 696.8 s |
| Glen Helen | K030, 15,084-15,412 R | Raised, 0.12 m; 1 m white and 2 m black; tarmac footway behind | 2023 318.9 s |
| Kirk Michael | K040, 22,899-23,522 L; K042, 23,576-24,000 L | Raised pavement kerb with blocks about 1 m. The T-101 "dashes" are white blocks on the kerb, not on the tarmac. Plain on the right (K041) | car 2022 1,330.7-1,341.9 s; 360 1,608.7 s |
| Ballaugh Bridge | K050, 27,470-27,504 L | Raised plinth about 0.15 m at the foot of the white railings, painted on face and top | car 2022 1,587.1 s; 360 1,845.7 s |
| Ballaugh village | K052, 27,569-27,608 L | Raised, but the kerb stands **1-2 m back** behind a parking strip, not at the road's edge | 2023 567.5 s |
| Quarry Bends | K057, 29,439-29,537 R | Raised, 0.12 m, 2 m blocks; grass behind | 2023 601.3 s |
| Sulby Straight | K059, 29,780-30,272 L; K060, 29,800-30,272 R | Raised, 0.13 m, 2 m white and 2 m black, drain slots in the face; a yard at about 30,150-30,185 R | 2023 613.8 and 609.5 s |
| Sulby Bridge | K064, 32,225-32,253 R | Raised, 0.13 m, 1 m blocks; grass behind | 2023 649.2 s |
| Ramsey, Parliament Square (Swan corner) | K069, 37,833-38,140 L; K070, 38,072-38,205 R | Raised, 0.12-0.15 m, blocks 1.2-1.8 m, painted round the corner | 2023 775.9 s; car 2022 2,156.1 s |
| May Hill and Cruickshank's | K072-K075 | Raised, 0.12 m, 1 m blocks; a car-park mouth at 38,394-38,410 L | car 2022 2,203.8-2,224.9 s |
| Ramsey Hairpin | K076, 38,870-39,060 L; K078, 39,060-39,350 R | Raised, 0.12 m, 1 m blocks. **No kerb 39,060-39,260 L**, only an edge line | 360 2,585.1 s; 2023 806.1 s |
| Waterworks | K079, 39,400-40,040 L | Raised, 0.12 m, 1 m blocks, face and top; footway and bank behind | 360 2,639.2 s |
| Gooseneck | K080, 40,900-40,986 R | Raised, **about 0.15 m**, 1 m blocks, face and top; grass verge behind | 2023 861.8 s; 360 2,721.2 s |
| Black Hut / George's Folly | K081, 47,070-47,195 L | Raised, 0.12 m, 1.5 m blocks; verge behind | 2023 978.7 s |
| Bungalow | K082, 49,515-49,606 L | Raised, 0.12 m; nothing after 49,606 (low) | 2023 1,027.8 s |
| Brandywell | K083, 50,725-50,905 L | Raised but low, 0.08-0.10 m; stone fill and bank behind | 2023 1,050.8 s; 360 3,208.3 s |
| Creg-ny-Baa | K084, 55,390-55,500 R | Raised round the grass island, 0.12 m, 1.5 m blocks | 2023 1,146.1 s; 360 3,441.0 s |
| Hillberry | K085, 57,735-58,011 R | Raised, 0.10-0.12 m; grass behind | 2023 1,186.4 s |
| Cronk-ny-Mona | K086-K087, 58,238-58,676 R | Raised, 0.12 m; footway behind | 2023 1,194.7-1,198.8 s |
| Signpost Corner | K088, 58,855-58,928 R | Raised, 0.13 m, drain notches in the face | 2023 1,210.1 s |
| Bedstead | K089, 59,135-59,226 R | Raised, 0.12 m; plain in April 2025 | 2023 1,220.9 s |
| The Nook | K090, 59,452-59,500 L | Raised along the footway; the grass-island nose at the closed main road is a painted raised kerb | 2023 1,228.8 s; 360 3,685.4 s |
| Governor's road | K091, 59,580-59,675 L; K092, 59,580-59,652 R | Left: raised, about 0.15 m. Right: **unread** | 2023 1,231.7 s |
| Governor's hairpin island | K093, 59,809-59,830 L; K094, 59,843-59,888 L | Raised, **0.15-0.17 m**, 1 m blocks; grass island and marshal's hut behind | 360 3,710.3 s |

## What the survey got wrong

**Kerb paint logged where there is none** (629 m; all SEEN in two or three films unless marked):

| Run | Metres, side | What the films show |
| --- | --- | --- |
| K005 | 1,270-1,282 L | The T-101 "dashes" are the broken give-way line across a side-road mouth |
| K007 | 1,668-1,681 L | The same, at a mouth with a STOP marking |
| K008 | 1,765-1,778 L | The same |
| K017 end | 7,285-7,357 R | Plain low kerb |
| K018 | 7,542-7,558 L | The Crosby zebra, where the kerb is plain |
| K026 | 10,560-10,620 R | Source is only the 2008 circuit guide. Plain kerb in 2022, 2023 and 2025 |
| K041 | 23,030-23,218 R | Kirk Michael: plain kerb with double yellows in all three films. Survey row 1376 is wrong |
| K076 end | 39,060-39,260 L | Edge line, then a hedge. Row 2272's own note says the kerb ends at 39,060 |
| K077 | 38,951-38,972 R | Plain kerb. Row 2265 is a side error: the paint is on the left (K076) |
| K082 end | 49,606-49,640 L | Low confidence |

**Wrong kind of paint:**
- **K062** (Sulby, 31,657-31,671 R): a broken white line on the tarmac across a yard mouth. It is not a kerb.
- **K068** (Ramsey, 37,751-37,792 R): there is a real painted kerb along the verge, and also a flush broken line
  about 1 m out. T-101 probably read the line.
- **K025** (9,884-10,063 R): this really is flush. In 2023 the broken edge line has its gaps painted black. It lies
  about 1 m in from the verge (SEEN 2023 205.4 s; 360 866 s), not at 0-0.15 m.

**Paint the survey missed** (new; low confidence unless marked):
- Ballaugh, the island just past the bridge (raised, black and white; 360 1,845.7 s). In the CSV as a new row.
- Bray Hill R, about 614-640 m. In the CSV as unread.
- Leads not added as rows, which need a second film:
  - black-and-white kerbs on both sides at Union Mills, outside K013;
  - Quarterbridge R, beyond K010;
  - Ramsey 38,840-38,930 L, opposite K075 (car 2022 2,228.8 s). Probably covered by K076 from 38,870.

**Plain kerb inside a logged run:** Bray Hill 501-670 L is plain outside race week. Survey row 93 already says that
2023 has no paint at 860-900. Many country runs have no paint in April but are painted for race week.

## The typical real section (ESTIMATED from the frames)

- **The stone.** A kerbstone with a rounded or splayed top, **0.10-0.13 m** high and about 0.12-0.15 m wide at the
  top. The paint **wraps the face and the top**: no row shows paint on the top only with a clear face.
- **Block lengths:**

  | Where | Block |
  | --- | --- |
  | Towns, corners and islands (Bray Hill, Kirk Michael, Ramsey, Gooseneck, Governor's) | about 1 m of each colour (0.7-0.8 m on Bray Hill) |
  | Country runs (Glen Helen to Cronk-y-Voddy, Ballaugh to Quarry) | about 1 m white and 1.5-2 m black |
  | Sulby Straight | 2 m white and 2 m black |
  | Mountain, and Creg-ny-Baa to Bedstead | about 1.5 m |

- **In April** the black is often only bare grey concrete between white blocks.
- **Behind the stone:** in villages and towns, the footway. In the country, a narrow tarmac footway, grass or a
  ditch. On the Mountain, verge or stone fill.
- **At drives and mouths** the kerb is lowered and unpainted, or the paint wraps round the corner radius into the
  side road (Bray Hill, the Swan corner, Signpost).

## Village pavement kerbs

**Yes: the painted kerb is the pavement's own kerb**, wherever a pavement is there. Examples: Bray Hill, Kirk Michael,
Ballaugh, Sulby, Ramsey, Cronk-ny-Mona and Signpost. Nowhere did a frame show a second, painted kerb in front of the
pavement kerb, or paint on the tarmac in front of it.

So in the build, the built 0.12 m pavement kerb is what should carry the black and white, on its face and top. Today it
stands plain beside a flat band.

There is one exception, Ballaugh K052, where the painted kerb is 1-2 m back behind a parking strip.

## What is unread and why

| Where | Why |
| --- | --- |
| K092, Governor's road R (72 m) | 2023 is too far away and in shade; 2025 shows no paint and no clear face |
| K016 end, 6,640-6,665 R | Past a mouth, the frames cannot place the paint |
| New 614-640 R | One film only |
| Most dropped rows | Stations ESTIMATED ±10-40 m. The 360 frames give ±40 m |

The 360 timing also missed K001, K018, K023, K067-K075 and Hillberry, which were read from the 2023 and 2022 films
instead. K028 (white-parapet bridge), K033 and K020/K024 are low confidence on height (0.06-0.08 m: maybe a
`low_strip`).

## Recommendation for the build step (T-109 step 2)

1. **Raise every `raised_kerb` row** (13.5 km). Put the blocks on a solid kerb at the road's edge and remove the flat
   band. Heights:

   | Height | Where |
   | --- | --- |
   | 0.12 m | Default |
   | 0.15 m | Gooseneck K080, Governor's K091/K093/K094, Ballaugh Bridge K050, Swan corner K070 |
   | 0.08 m | The low rows (K020, K024, K028, K032, K033, K037, Brandywell K083) |

   Paint the face and the top.
2. **Where a pavement is built:** paint the pavement's own kerb, and add no second kerb. **Where none is built:**
   build a lone kerbstone with what the row says behind it: verge, tarmac footway or bank. That means the Gooseneck,
   the Mountain, Creg, the Governor's island and much of the country between Glen Helen and Sulby.
3. **Block lengths and race-week extent.**
   - Block lengths per the section above, with a per-row block length (in the CSV) instead of the fixed 1 m.
   - Use the race-week extent: the 2023 film is the race-day look.
   - Optional: a switch for the April look, white blocks on bare concrete.
4. **Drop the kerb, unpainted, at:**
   - the `dropped` rows: 247 m, the Bray Hill and Kirk Michael mouths and drives, the Crosby zebra, May Hill and the
     Sulby yard;
   - every drive the films show. The edge-lane mouth list already exists.

   Do not run a block across a public mouth. Wrap the paint round the corner radius, as the films show at Bray Hill,
   the Swan and Signpost.
5. **Take out the `none` rows (629 m).**
   - K005, K007 and K008 are give-way lines, already drawn by the give-way code. Exclude them from T-101's dash rule:
     dashes at a mouth are the junction line.
   - The rest: K017 end, K018 zebra, K026, K041, K076 end, K077.
   - For K062, draw the broken line across the yard.
6. **Leave flush:**
   - K025 as a black-and-white broken edge line about 1 m in from the verge;
   - K027 as a white band across the Ballacraine STOP mouth (check it against the stop-line code first).
7. **Ballaugh K052:** put the kerb 1-2 m back, on the line of the pavement.
8. **Collision:** use the same solid kerb as the pavement kerb, rounded at the top, so that a car clipping 0.12-0.17 m
   does not launch (Chris's drive). The Gooseneck and the Governor's island are the tallest and the most often hit.

## As built (T-109 step 2, 19 Dec 2026; switch `scenery.raised_kerbs_t109`)

Chris, 19 Dec 2026: "Make the raised kerbs solid at real height". `pipeline/kerbstones.py` reads this survey row by row
(the build's own stations, as the paint survey's). Section builds only so far; the lap's figures come from its
`build_info.yaml` `raised_kerbs` block.

| Survey form | What the build does |
| --- | --- |
| `raised_kerb`, pavement built | The pavement stands at the row's height (0.08-0.17 m; 0.12 m where the row gives none) and its own kerb carries the paint: a skin over the face and the first 0.16 m of the top. No band on the tarmac |
| `raised_kerb`, no pavement | A lone kerbstone: the corridor's first verge column (0.05 m beyond the edge) raised by the row's height, the verge falling back to the 0.5 m column; painted skin with a battered face, a rounded edge, a top and a back. Solid: it is the drivable ground and CollVerge mesh, as the pavement kerb (kerb surface on the face) |
| `dropped` | No stone, no paint; a pavement's kerb lowered to a 0.025 m crossover |
| `none` | No kerb paint (the three T-101 give-way "dashes" included: their junction line is the give-way code's) |
| `flush_paint`, `unread` | The flat band, as 0.40.7 |
| Any row in a junction mouth, a layout's pad or the pit strip | No stone, no paint (the kerb drops) |

- **Blocks** per row (`block_m`, white and dark lengths), phased from the row's start, cut between mesh rows where a
  block ends mid-row. White in the road paint's `line_white` (its wear), black in the atlas black (`line_black` renders
  dark grey on a lit face), plain gaps in `kerb`. `faded` rows painted as race week (the 2023 film's extent).
- **Visual skin**: kind `Markings`, drawn to 350 m like the road paint; no collision of its own (the corridor is the
  collision). Measured on seven sections: 6.7 triangles a metre of painted kerb.
- **Not done (later slices):** paint wrapped round the mouths' corner radii (the paint stops cleanly at each mouth);
  Ballaugh K052 1-2 m back (built at the edge); a second kerb line for the Ramsey K068 flush line; film-log kerb runs
  the step-1 list did not include (`data/road_markings.csv`, e.g. 35,700 L, 54,200 L, 59,950-60,050 B white) keep the
  flat band; the map-rule bellmouths that swallow surveyed raised runs (Tromode Road 939-963 R; 312 m of 4,086 m on the
  seven sections).
