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

## T-135: raised kerbs beside the survey's broken edge line (20 Dec 2026; switch `scenery.kerb_edge_paint_t135`)

Chris, 20 Dec 2026, 07:44: "I think we're confusing black and white painted kerbs for a broken white painted line at the
edge of the road in a lot of places. [...] As a general rule, if we're modelling a raised kerb, it's likely that it has
black and white paint, rather than a broken painted line next to it." The reason for the paint change is in
`docs/windows-findings.md` (20 Dec, 07:50).

**What the build does now.** Where the paint survey's edge line is broken and the build stands a raised kerb (the
pavement's own kerb, `scenery.pav`, or a T-109 lone kerbstone), `scenery._kerb_edge_t135` marks the row;
`pipeline/kerbstones.py` paints that kerb's face and top (its skin) and `pipeline/markings.py` draws neither the dashes
nor a flat band. The new rows take the blocks of the nearest painted kerb-form row on that side within 300 m
(`inherit_m`; 3,957 m of them, so Glen Helen keeps K029/K030's 1 m white and 2 m black), else 1 m black and white.
The dashes stay:
- across every mouth, drive and track the build cuts (`scenery.junc`): the kerb drops there and the line is diagram 1010;
- on kerb-form rows read `none`, `dropped`, `flush_paint` (K025), `unread`, or raised but plain;
- on T-101's `plain_kerb_m` and `keep_dashes_m`, and on this switch's own `keep_dashes_m`;
- wherever no kerb is built (3.1 km R and 1.0 km L, Cronk-y-Voddy's lone strips, the country).

`plain_kerb_m` (new): runs whose frames show a plain kerb and no line on the tarmac get neither dashes nor paint.

**The report.** Every build writes `build/<section>/kerb_edge_paint.csv`, on or off: one row per run of the survey's
broken edge line, with what stands there (pavement kerb, lone kerbstone, none), what the survey read, what the switch-off
build draws, what is drawn now and why. The figures below are from it, for the lap (a lap scan: `build_track.py lap` run
to the paint, both switch settings, 20 Dec).

### Totals (lap, MEASURED from the build's own rows)

| | Switch off (lap 0.40.22 paint) | On |
| --- | ---: | ---: |
| `edge_broken_km` (broken white edge line drawn) | 15.72 | 5.26 |
| Broken line drawn along a raised kerb the build stands (the "guilty" list), mouths left out | 10.85 km: 4.30 L, 6.55 R (of which 0.44 L and 1.05 R beside a kerb T-109 already painted: line and paint both) | 0.39 km (26 m L, 361 m R), every metre listed below as kept |
| Flat kerb band on the tarmac (`kerb_paint_m`) | 1,729 m | 1,537 m |
| New painted kerb (skin on a kerb that was plain) | | 8.65 km (3.75 L, 4.90 R) |
| Plain kerb, line taken away, no paint (`plain_kerb_m`) | | 353 m |
| Give-way lines at side roads (`side_road_give_ways` / half width) | 108 / 96 | 108 / 96 |
| Solid edge line, yellow lines | 61.59 km, 6.46 km | unchanged |

Of the survey's broken line, the build still draws it across mouths and drives (0.29 km L, 0.33 km R; T-101 already
removed 0.15 km L and 0.07 km R there) and along the 4.2 km with no kerb.

### Runs changed (lap stations, merged where under 30 m apart; SEEN with the film and time, else ESTIMATED)

Films were read for every run of 40 m or more: `video_2023`, `video_car2022` and the April 2025 360 lap, three to four
stations a run (`work/kerb_paint/fr/`, not committed). "Already painted" = T-101 or T-109 painted the kerb before, so
only a doubled line goes (or nothing visible changes).

| Side | Stations | m | What the frames show | Confidence |
| --- | --- | ---: | --- | --- |
| L | 316-377 | 61 | Bray Hill: black-and-white kerb blocks (2023 20.7 s) | high |
| L | 22,899-24,000 | 883 | Kirk Michael: T-101's kerb paint already; nothing visible changes | (T-101) |
| L | 24,060-24,721 | 609 | Rhencullen: raised kerb, black and white, tarmac footway (2023 505.3 s, car 1,418.3 s) | high |
| L | 24,980-25,308 | 328 | Raised kerb and footway; white on the kerb line (car 1,455.5 s; 360 1,721.9 s) | med |
| L | 30,944-31,007 | 63 | Kerb and footway (360 2,039.5 s) | med |
| L | 31,815-32,230 | 404 | Sulby: black-and-white raised kerb, tarmac footway (car 1,832.7 and 1,839.5 s) | high |
| L | 32,743-33,195 | 445 | Kerrowmoar: raised kerb, footway, white blocks with dark gaps on the kerb face (2023 664.6, 665.6, 672.0 s full size; 360 2,165.5 s) | high |
| L | 33,265-33,570 | 305 | Raised kerb, footway, white blocks on the kerb, not on the tarmac (car 1,904.9, 1,907.5 s; 2023 678.0 s full size) | high |
| L | 34,226-34,310 | 84 | Kerb and footway (car 1,954.0 s) | med |
| L | 34,507-34,621 | 114 | Black-and-white kerb (2023 699.9 s) | high |
| L | 34,925-35,312 | 365 | Kerb with footway, white blocks (360 2,317.5, 2,324.4 s) | med |
| L | 36,040-37,185 | 958 | Lezayre Road: black-and-white raised kerb, footway (360 2,419.5, 2,431.3, 2,383.5 s; 2023 745.7 s) | high |
| L | 37,655-37,793 | 138 | Ramsey: black-and-white kerb (car 2,136.5, 2,141.0 s) | high |
| L | 37,833-38,122 | 255 | Parliament Square: already painted (T-101) | (T-101) |
| L | 38,410-38,621 | 188 | May Hill: kerb paint at the kerb (car 2,198.6 s); 113 m already painted | med |
| L | 38,769-38,828 | 59 | Ramsey Hairpin approach: black and white (360 2,575.4 s) | high |
| L | 60,130-60,214 | 84 | Glencrutchery Road: **plain kerb, no line** (2023 1,257.6 s) | SEEN plain |
| R | 1,470-1,546 | 69 | Bray Hill: already painted (T-101) | (T-101) |
| R | 1,914-2,090 | 176 | Quarterbridge: black and white (360 361.8 s) | high |
| R | 2,666-2,830 | 164 | Braddan Bridge: black and white on the kerb (2023 80.1 s; 360 418.9 s) | high |
| R | 2,880-3,415 | 494 | Braddan to Union Mills: white blocks with dark gaps on the kerb in front of the footway (360 449.9 s; 2023 89.1 s and car 228.2 s at full size) | high |
| R | 3,623-3,790 | 167 | Black and white kerb along the verge (360 477.4, 482.5 s) | high |
| R | 3,980-4,291 | 285 | Union Mills: black and white (2023 106.3 s; 360 499.8-512.4 s) | high |
| R | 4,340-4,407 | 67 | Black and white (2023 115.3 s) | high |
| R | 5,196-5,279 | 83 | Glen Vine: black and white (2023 129.1 s) | high |
| R | 5,922-5,988 | 55 | Black and white at the corner (2023 140.3 s) | high |
| R | 7,138-7,285 | 147 | Crosby: black and white (2023 159.0 s) | high |
| R | 8,008-8,085 | 77 | Kerb with dashes along it (2023 171.6 s) | med |
| R | 8,784-8,940 | 156 | Black and white (2023 182.8, 184.1 s) | high |
| R | 9,170-9,254 | 84 | White at the kerb, footway (2023 189.9 s) | med |
| R | 9,339-9,462 | 123 | Black and white (2023 193.8, 195.3 s) | high |
| R | 9,677-9,757 | 80 | Black and white (2023 201.3 s) | high |
| R | 10,306-10,422 | 116 | White at the kerb, footway (2023 213.5 s) | med |
| R | 10,680-10,755 | 68 | Black and white (2023 221.7 s; 360 907.7 s) | high |
| R | 11,064-11,247 | 183 | Black and white (2023 228.8 s) | high |
| R | 13,126-13,571 | 431 | Glen Helen: white blocks, dark between, on the kerb (2023 275.7 s); blocks from K028/K029 | high |
| R | 14,146-15,073 | 771 | Glen Helen: white blocks on the kerb, tarmac footway (2023 296.3, 303.0, 315.7 s); 1 m white, 2 m black from K029/K030 | med |
| R | 16,317-17,403 | 994 | Cronk-y-Voddy: white blocks on a low kerb in front of the hard strip, not on the tarmac (2023 355.0 s at full size; 360 1,254.9 s). The brief expected a real edge line here; the frames say kerb | high |
| R | 19,253-19,370 | 117 | Kerb and footway (car 1,136.3 s) | low |
| R | 19,499-19,678 | 179 | **Plain kerb and footway, no line** (2023 408.0 s) | SEEN plain |
| R | 22,062-22,150 | 88 | White blocks at the kerb (2023 462.1 s) | med |
| R | 22,682-22,928 | 219 | Kirk Michael approach: black and white (car 1,319.8 s) | high |
| R | 23,880-23,970 | 90 | **Plain kerb, no line** (2023 497.0 s; car 1,392.0 s), as T-101's 23,731-23,863 R | SEEN plain |
| R | 32,261-32,495 | 184 | Sulby: black and white (car 1,849.0 s; 2023 655.2 s) | high |
| R | 38,075-38,330 | 137 | Ramsey: black and white (2023 773.8, 781.5 s); mostly already painted | high |
| R | 38,530-38,598 | 57 | May Hill: kerb paint (2023 789.7 s) | med |
| R | 38,830-38,951 | 103 | Ramsey Hairpin: black and white (2023 798.1 s; car 2,224.7 s) | high |
| R | 59,016-59,091 | 75 | White blocks on the kerb (2023 1,217.0 s) | med |
| R | 60,628-60,705 | 77 | White blocks at the kerb by the barriers (2023 1,265.4 s) | med |

Shorter runs (under 40 m: 34 runs, 671 m in all; `kerb_edge_paint.csv`) were not looked at one by one: Chris's rule
decides them (ESTIMATED). Among them the Gooseneck K080 (40,900-40,934 R) and Hillberry K085 (57,784-57,801 R), where
T-109 already stood a painted lone kerbstone and the line beside it was a double.

### Broken line kept beside a raised kerb

| Side | Stations | m | Why |
| --- | --- | ---: | --- |
| R | 22,998-23,030 | 33 | SEEN a broken edge line on the tarmac, no kerb paint (2023 481.3 s; T-101 `keep_dashes_m` and T-135's 23,020-23,030 R) |
| R | 9,884-10,063 (K025) and others | 179 | Kerb-form `flush_paint`: the line is on the tarmac about 1 m in from the verge (SEEN 2023 205.4 s) |
| L/R | kerb-form `none` rows | 116 | The films show no kerb paint (K017 end, K026, K041 and others) |
| L/R | kerb-form `dropped` rows | 39 | Drives and crossings: kerb lowered, no paint |
| R | kerb-form `unread` | 15 | K092 Governor's road and K016 end |
| R | T-101 `plain_kerb_m` | 5 | SEEN plain kerb |

### Checked on section builds (20 Dec; not committed: `work/kerb_paint/sheets/`)

Six sections built with the switch off and on (35.85-37.75, 23.95-24.85, 31.70-33.70, 2.85-4.45, 13.00-15.20 and
7.00-9.60 km), rendered beside the 2023 and 2022 frames at 36,150, 36,860 (Milntown) L, 24,300 L, 31,900, 32,900,
33,400 L, 3,100, 3,700, 4,150, 13,400, 14,400, 14,900, 7,200, 8,850 and 9,400 R. On every sheet the switch-on kerb
is painted, the dashes beside it are gone and no flat band lies under the skin; where the switch-off build had both
(Rhencullen, Crosby, Greeba Castle, Union Mills) only the double goes. At full size the films show the white on the kerb
face, with the footway behind, at Milntown (2023 747.4 s), Kerrowmoar (665.6 s), Sulby (car 1,907.5 s) and Braddan
(2023 89.1, 99.1 s). At the side road at 36,983-37,006 L (sheet `lez36975`) the painted kerb stops at the mouth and the dashes run across it.
Lezayre section: broken edge line 1.26 -> 0.20 km, 1,064 m of new kerb skin.

### Not done, or still to check

- The QA's call to take the paint off at 23,928 L, 26,984 L, 29,022 L and 59,870 L is not acted on (Chris's rule).
- The pavement mask is the build's (film strip, then the map rule): where a map-rule pavement stands in front of what is
  really a verge with a real edge line, the rule paints a kerb that is not there. None was found in the frames read.
- Blocks are 1 m black and white where no kerb-form row is within 300 m (ESTIMATED); the country kerbs of Cronk-y-Voddy
  are white blocks with long plain gaps (2023 355.0 s), inherited from K031 there only near its end.
