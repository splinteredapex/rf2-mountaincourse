# 2022 road-car film, stretch 1: 0 to 15,000 m (film 15.0 to 908.8 s)

Survey of `video_car2022` (a slow road-car lap in April 2022, before the TT), done frame by frame from the 10 m frames and
the 120 m sheets in `work/video_car2022/survey/`. It is compared with the 2023 race onboard (`video_2023`), the 2025
Harrison onboard and the data in `data/`. Agent worktree, 15 Dec 2026. Row-file tag: **car2022 stretch 1**.

- Paint rows: `work/paint_out/video_car2022__00000_15000.csv` (paint-survey format, film=video_car2022).
- Roadside rows: `work/survey_out/video_car2022__00000_15000.csv` (film-survey format).
- Neither file has been ingested or merged; the main session does that after all four stretches are in.

Station and time: every row carries its film times. Stations come from the alignment in `place.csv`: they are exact
at the anchors and interpolated inside the anchor gaps. In the longer gaps that can put a row 20 to 40 m off; for
example the Greeba Bridge phone box sits at 10,530 to 10,545 in the rows, but the anchor puts it at 10,578.

**SEEN** means read in a 2022 frame. **ESTIMATED** means inferred: filled from a neighbouring row, or set by a rule.

## 1. Summary counts

| | rows | by kind |
|---|---:|---|
| Paint | 495 | edge 203, centre 107, yellow 61, arrow 44, give_way 37, other 13, crossing 12, hatch 7, surface 4, race 4, word 3 |
| Roadside | 1,072 | edge 516, furniture 227, opening 143, building 124, side_road 47, trees 15 |

- **2022 pre-TT dressing:** 62 rows note it, using that exact phrase. They cover red/white and blue water-filled
  blocks, padded posts, blue sheeting, banner boards, the Gorse Lea white boarding and the marshal number boards.
  None of them are race-day rows.
- **Compared with the existing survey** (the 2023 and Harrison films), the furniture, opening, building and side-road
  rows are NEW where the existing survey has no row of the same kind and value, on the same side, within 30 m:
  - furniture: 126 of 227 are new;
  - openings: 56 of 143;
  - side roads: 15 of 47;
  - buildings: 8 of 124.
- **Edges against the existing survey,** cell by cell at 10 m: 1,650 cells agree (hedge and bank are counted as a
  match) and 824 disagree. The largest groups of disagreement, as this film / the existing survey:
  - wall / hedge: 1.77 km;
  - wall / bank: 1.47 km;
  - wall / race barrier: 0.85 km;
  - bank / wall: 0.80 km;
  - hedge / wall: 0.78 km.
  Most of the "wall" cells come from bare April growth: the leafless film shows the stone where the summer films see
  only foliage (see CONTRADICTS 1-3).

**Film coverage of the edges in this stretch:**

| Side | From this film | Unclear |
|---|---:|---:|
| L | 96.6 % | 508 m |
| R | 96.9 % | 460 m |

The unclear rows are blur, glare or a passing vehicle; each is marked ESTIMATED. Junction and drive mouths are filled
as `pavement_only` (1,650 m), and building frontages from the building rows (1,675 m).

There are three runs of 100 m or more with no edge read:

| Run | Side | Why |
|---|---|---|
| 10,440 to 10,560 | R | Greeba Bridge approach: water-filled blocks and a van hide it |
| 12,210 to 12,330 | L | Ballacraine: the car turns and waits at the lights; the corner is out of frame |
| 11,440 to 11,545 | L | Gorse Lea: hidden behind the white pre-TT boarding |

The 2023 and 2025 films cover all three.

## 2. NEW (not in the data), ranked by what the rider would notice

| # | Station | Side | What (SEEN unless marked) | 2022 film time |
|---|---|---|---|---|
| 1 | 9,960 to 10,045 | L | Long, smooth, white-painted wall about 1.2 m high, right at the edge line on the left-hander after Appledene. The 2023 rows have only an edge line here. **It is not Greeba Bridge:** the film's caption for Greeba Bridge comes at 10,370 to 10,430. | 629.7 to 634.1 s |
| 2 | 7,555 to 7,590 | L | **Crosby:** a yellow BUS STOP box with the word, a yellow kerb line and a green shelter at 7,545. A second green shelter at 7,510 R. No bus-stop paint exists in the data. | 496.7 to 497.9 s |
| 3 | 870 to 955 | L | **Bray Hill foot:** buff high-friction surfacing across the left lane on the approach to the signals, ending square. | 80.3 to 86 s |
| 4 | 7,715 and 7,745 | C | **Crosby:** two long left-pointing deflection arrows before the double line (see CONTRADICTS 5). | 506.3 s, 508.1 s |
| 5 | 12,212 to 12,218 | C | **Ballacraine:** signal stop line with angled ends across our lane, with signal heads at 12,210 L and 12,245 R. The data has a give-way "by rule, not confirmed" (`road_markings` 12,200 to 12,350). | 754.3 to 755.5 s |
| 6 | 4,795 / 6,305 / ~8,025 / 11,010 / 11,265 / 11,370 / 14,405 | L | **Orange numbered milestone plates:** "3" under a 40 mph roundel, "4" at the Glen Vine bus shelter, a probable "5", three "7" boards round the 7th Milestone caption, and "9" next to an orange S-bend board. Only the 13th Milestone has a row in `corner_boards.csv`. As briefed, **check the 2023 and 2025 films before modelling them**; the 2022 boards may be pre-TT kit. | 322.1, 409.5, 524.4, 686.9, ~699, ~705, 875.7 s |
| 7 | 7,080 / 7,160 to 7,200 | R | **Crosby:** Methodist chapel; castellated house. | 467 s, 471 to 474 s |
| 8 | 11,120 to 11,165 | R | **Harold's:** a tall stone mill building hard on the road. It is in the data only as a generic building, not as a mill (now value `other`, with "mill" in the notes). | ~692 s |
| 9 | 13,440 to 13,480 | R | **River bridge after Ballig:** a white-painted parapet with a red-and-white post. | 823.5 to 825.1 s |
| 10 | 963 L / 4,195 R / 10,530 R | | **Red K6 phone boxes:** at Bray Hill foot (beside a small red-roofed kiosk), at the Union Mills SPAR, and at Greeba Bridge. | 86 to 88.3, 288.8, 660.6 to 662.8 s |
| 11 | 390 L, 530 R | | Red pillar boxes, at St Ninian's corner and on Bray Hill. | 39.8 s, 50.7 s |
| 12 | Whole stretch | | **Street furniture:** about 90 road-sign rows, 16 telegraph poles, 14 street-lamp rows, 7 bus shelters, 2 grit bins. Lamp spacing on the start straight and Bray Hill is 35 to 40 m. | |
| 13 | 1,890 | L | Lamp columns with Union-flag banners. These are 2022 Platinum Jubilee dressing, so **do not model them**. | 150.4 s |
| 14 | 2,190 to 2,280 | R | Rugby pitch with posts, advert boards and a club house beyond (the playing fields before Braddan). | 172.9 s |

## 3. CONTRADICTS the data, with which film is right

| # | Station, side | Data says | 2022 film says | Verdict |
|---|---|---|---|---|
| 1 | 13,510 to 13,730 R, 13,930 to 14,020 R (Laurel Bank) | `hedge` / `sod_bank` (2023, 279 s) | **A low, mossy, moss-capped stone river wall all the way** (830.0 to 842.4 s, frame `s_13600`) | **2022 is right.** The 2023 frame at 13,600 (279.05 s) shows the same line buried in summer growth. Model a stone wall with ivy and moss cover, not a hedge. |
| 2 | 2,070 to 2,280 R (Braddan approach) | `hedge` | Dark rubble stone wall about 1 m high at the back of the pavement, with an avenue of big trees (164 to 178 s) | **2022 is right; the 2023 film agrees.** Its frame at 2,150 (64.1 s) clearly shows a coped stone wall on the right; the hedge row is a survey slip. |
| 3 | 0.85 km in total, e.g. 2,660 to 2,770 L, 9,400 to 9,480 L, 1,890 to 1,940 L, 4,060 to 4,110 L, 10,560 to 10,620 R | `barrier_temp` (race day, 2023) | The permanent edge behind the barrier: stone wall or hedge | **Both are right.** Keep the 2023 barrier rows for race dressing, but the permanent edge under them should come from 2022. Today the generator gets no wall behind these barriers. |
| 4 | 416 to 927 L (Bray Hill) | `edge broken` ("bold white dashes along kerb inside double yellow", 2023, 21.9 s, med) | No white dashes inside the left double yellow 430 to 830 (42.7 to 75.8 s) | **2022 is right; the 2023 film agrees.** Its frame at 500 m (23.4 s) shows only double yellows on both sides. The 14 Dec kerb pass already set 730 to 865 to `none`; set the rest (416 to 730 and 865 to 927) to `none` as well. **Paint reason:** two films show no white edge marking there. |
| 5 | 7,727 C (Crosby) | `arrow ahead` (2023, med, "could be a deflection") | Two long deflection arrows pointing left, at 7,715 to 7,725 and 7,745 to 7,755 (506.3 s, 508.1 s) | **2022 is right:** a slow car, the arrows are clear, and the 2023 note already doubted it. **Paint reason:** this is the standard warning before the double line. |
| 6 | 7,766 to 7,842 C | `warning_dashes`, then `solid_L_broken_R` from 7,814; double from 7,842 (2023) | `solid_L_broken_R` from 7,760, double solid from 7,805 (509.3 to 511.7 s) | **Within placement error;** the 2023 rows sit about 40 m later. Keep the 2023 order of marks. Trim only if an anchor at the pelican crossing moves it. No change proposed. |
| 7 | 8,150 to 8,300 C (`road_markings`, "solid side not resolved", low) and 8,300 to 8,620 C (`double_solid`, "may be the same stretch") | as quoted | Double solid continues to 8,300, then `broken_L_solid_R` 8,300 to 8,420 (538 to 544.5 s), then short dashes | **2022 and 2023 agree** (2023 has `broken_L_solid_R` 8,305 to 8,366). Retire both trail-film rows. **Paint reason:** both onboard films resolve them. |
| 8 | 9,021 to 9,138 C | `warning_dashes`, low, "may be solid" | Plain lane dashes through the Greeba left-hander (575.5 to 588 s) | **2022 is right,** being a slow car in sharp frames. Change to `lane_dashes`. **Paint reason:** resolved by the clearer film. |
| 9 | 9,138 to 9,586 L | `edge none` | Thin solid left edge 9,250 to 9,310, near the wall on the right-hander before Greeba Castle (588.5 to 591.7 s), med | **2022 wins on resolution,** but the line is faint. Add it only if the 2025 film confirms it. |
| 10 | 10,400 to 10,600 C (`road_markings` "Greeba Castle", `double_solid`) | double solid at "Greeba Castle" | Greeba Castle is at 9,300 to 9,400, with lane dashes. At 10,500 to 10,640 there is a **hatched ghost island** between solid lines, then double solid (659.5 to 669 s) | **Both onboard films are right** (2023 has the hatch 10,492 to 10,613). The trail-film row is misplaced; retire it. |
| 11 | 10,507 to 10,574 R | `edge solid` (2023, med) | Broken right edge round the outside of Greeba Bridge (660.6 to 669 s) | **Unresolved:** the pre-TT water-filled blocks hide much of it in 2022. Keep 2023. |
| 12 | 12,200 to 12,350 C (`road_markings`: "give-way across the course lane by rule, not confirmed") | give-way by rule | Signal stop line on our approach; no lines across the junction body; an angled stop line for the opposite direction at 12,270 to 12,290 (758.7 to 759.8 s) | **2022 is right,** and the 2023 row at 12,289 (a line across the opposing half) confirms the far line. **Paint reason:** the junction is signalled, so a give-way line is wrong. |
| 13 | 13,585 to 14,167 R | `edge solid` with painted kerb (2023, high) | Broken right edge along the stone wall 13,880 to 14,040, solid 14,040 to 14,100, broken 14,120 to 14,280 (847 to 868 s) | **Placement differs between the films here** (see section 5): the 2023 frame at 14,140 shows the scene the 2022 film shows at about 14,070. Keep 2023 until the two films are re-anchored. |
| 14 | 14,037 to 14,167 C (chevron bend after Laurel Bank) | `warning_dashes`, then `broken_L_solid_R`, then `double_solid` 14,106 to 14,167 (2023) | `broken_L_solid_R` 14,020 to 14,115, then lane dashes. In frame `s_14070` the broken line is on our side and the solid on the far side. | Same placement problem as 13. The **order of marks agrees** once the 2023 rows are moved back about 70 m. No paint change before re-anchoring. |

## 4. CONFIRMS low-confidence rows

| Station | Row (2023 unless noted) | 2022 film |
|---|---|---|
| 435 to 472 C | `hatch`, low: "short hatched island ending with arrow" | Narrow island between broken lines, with a deflection arrow at 488 (43.5 to 47.4 s) |
| 7,516 R | `give_way_line`, "may be a stop line" | A broken give-way line, not a stop line (492.3 to 493.6 s). Both Crosby side roads have give-ways. |
| 7,530 to 7,595 | crossing zigzags, signal stop line low ("not clearly seen") | Pelican crossing with zigzags 7,520 to 7,565, stop line at about 7,528, signals both sides, red tactile paving (494.2 to 497 s) |
| 9,034 to 9,138 L | `edge solid`, med | Solid 9,015 to 9,125 (576.5 to 581.8 s) |
| 9,586 to 9,988 L | `edge solid` | Bold solid left edge 9,530 to 10,045, high, broken only at the Appledene mouth (605.7 to 634.1 s) |
| 9,884 to 10,063 R | `race painted_kerb`, "may be a broken edge line on dark ground" | A broken white edge line painted on the road (625.3 to 635.2 s), not kerb blocks. Keep the edge row; the painted-kerb row is doubtful. |
| 8,305 to 8,366 C | `broken_L_solid_R`, med | Yes, and it runs on to 8,420 |
| 12,289 C | opposing-direction line at Ballacraine, med | Yes: an angled stop line |
| 10,492 to 10,613 C | ghost island | Yes, 10,500 to 10,640 |
| Bray Hill `race painted_kerb` | `road_markings` 450 to 560 L; kerb pass 730 to 865 L | Black-and-white blocks only on the corner kerbs: 435 to 450, 675 to 690, 725 to 745, 795 to 810. **Not a continuous run** in April 2022; the 2023 race-day film may show extra painting. Keep the kerb-pass rows. |

## 5. Proposed anchors (do not edit `data/film_anchors.csv` here)

These are features inside the long anchor gaps that a map can place. The station given is the one interpolated from
this film; the main session should take the map station of each named feature.

| Gap | Film time | Station here | Feature (SEEN) |
|---|---|---|---|
| 1,993 to 2,633 | ~196 s | ~2,600 | Braddan Bridge river parapet on the left (stone wall curving into it) |
| 1,993 to 2,633 | 172.9 s | 2,190 | Start of the rugby pitch on the right: posts abeam (OSM pitch) |
| 2,775 to 3,752 | 254.7 s | 3,615 | Snugborough: side road on the right with a right-turn lane, mouth abeam |
| 4,918 to 5,972 | 352.3 s | 5,385 | Elm Bank: side road on the left between white rendered walls, name board |
| 4,918 to 5,972 | 374.8 s | 5,815 | Side road on the right with a give-way line, abeam |
| 9,687 to 10,578 | 629.7 / 634.1 s | 9,960 / 10,045 | Start and end of the long white wall on the left (map wall, or culvert parapet) |
| 9,687 to 10,578 | 646.9 s | 10,272 | Side road or yard on the right with a long white post-and-rail fence |
| 11,787 to 12,258 | 731.3 s | 11,845 | Concrete farm entrance on the right with red machinery |
| 13,109 to 14,235 | 823.5 s | 13,440 | **River bridge:** start of the white parapet on the right (map bridge, best of the list) |
| 13,109 to 14,235 | 822.7 s | 13,425 | Lane mouth on the left with a noticeboard and wheelie bins |
| 13,109 to 14,235 | 855.8 s | 14,040 | Chevron right-hander after Laurel Bank: chevron board abeam on the left |

**Placement between the two films.** The 2023 frame at 14,140 (294.4 s) shows the red-and-white blocks on the outside
of the chevron right-hander, which the 2022 film shows at about 14,070 (`s_14070`). Either 2023 runs about 70 m late
here or 2022 runs early. Both films have an anchor gap here (2022: 13,109 to 14,235). An anchor at the chevron bend in
both films would settle it.

The 2022 film's own place captions are **not anchors.** They come up well before the corner: "Doran's Bend" at about
13,220, against 13,662 in the pace notes; "Laurel Bank" at about 13,670, against 13,868.

## 6. Proposed generator and data changes, ranked by realism gain for the rider

1. **Stone walls under summer growth** (CONTRADICTS 1 and 2, and much of the 1.77 km wall / hedge disagreement).
   - Where the 2022 film shows a wall and 2023 shows hedge or bank, make it a stone wall with an ivy or moss
     overgrowth look. The ivy wall rows from the last merge already do this.
   - Start with Laurel Bank, 13,510 to 14,020 R, and the Braddan approach, 2,040 to 2,380 R; both are SEEN in two films.
   - Data change in `data/` (roadside survey or `ivy_stone_base.csv`), not in a generator.
2. **Permanent edge behind the race barriers** (CONTRADICTS 3).
   - When `barrier_temp` is the surveyed edge, the generator should also place the permanent edge from the 2022 rows
     behind it, so the barrier stands in front of a wall, not of nothing.
   - This is a generator change: a second edge layer where the barrier is race-day only.
3. **The long white wall after Appledene,** 9,960 to 10,045 L (NEW 1): 85 m of bright wall at the edge line in a
   fast left-hander, a strong visual cue. It is a data row (`rendered_wall`, about 1.2 m, white).
4. **Paint fixes with reasons** (section 3, items 4, 5, 7, 8, 10 and 12):
   - Bray Hill left edge to `none`;
   - Crosby deflection arrows;
   - retire the three trail-film `road_markings` rows (8,150 to 8,300; 8,300 to 8,620; 10,400 to 10,600);
   - Greeba left-hander centre to `lane_dashes`;
   - Ballacraine signal stop line in place of the rule give-way.
5. **Crosby village dressing** (NEW 2 and 7):
   - BUS STOP box and yellow kerb;
   - two green shelters;
   - the chapel and the castellated house;
   - the pelican crossing's red tactile paving.
6. **Bray Hill foot:**
   - the buff high-friction patch, 870 to 955 L (`surface buff`);
   - the phone box and kiosk at 963 L.
7. **Phone boxes and pillar boxes** (NEW 10 and 11): five small, iconic red objects in the villages.
8. **Milestone plates** (NEW 6): only after the 2023 and 2025 films confirm them, as the brief requires. If confirmed,
   add a `milestone` board kind with the orange plate and number, placed by the film station.

## 7. Fog and visibility

- **Light:** grey, overcast April light throughout, with low cloud on the hills behind Crosby and Greeba. There is
  no fog on the road. The road is readable for 150 m or more in every sheet, and the far hillsides are soft but clear.
- **Motion blur:** some frames are blurred, mostly on the faster open stretches. There, edge types were read from
  the neighbouring sharp frames, and the rows left `unclear` are listed in section 1.
- **Unread:** the car's own bonnet covers the near kerb at the bottom of each frame, and paint closer than about 6 m
  was not read.
- **Lights and queues:** the car waits at red at St Ninian's, Bray Hill foot, Glen Vine and Ballacraine, so those
  stretches have many frames. It is held up behind traffic at Quarterbridge and Braddan. Traffic is ignored.
- **Leafless April:** this is what makes the film the best record of what stands under the hedges and trees (see
  section 6, item 1).
