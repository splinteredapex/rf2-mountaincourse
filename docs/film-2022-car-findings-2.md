# 2022 road-car film, stretch 2: 15,000 to 30,000 m (Glen Helen to Sulby Straight)

Film `video_car2022`, film time 908.8 to 1,720.2 s; survey of 15 Dec 2026 (car2022 stretch 2). Read from the
10 m true-station frames (20 m sheets), with extra frames cut from the film where a close look was needed.
Compared with `data/road_paint_survey.csv`, `data/paint_survey_additions.csv`, `data/roadside_survey.csv`,
`data/roadside_reference.csv`, `data/edge_heights_film.csv` and the 0.34.0 build (`junctions.csv`,
`corner_boards.csv`, `landmarks.csv`). Rules as in `docs/film-2022-car.md`: open road, traffic ignored; April 2022
pre-TT kit is noted below and never written as race-day or fixed rows.

Frame times: "2022 t" is this film; "2023 t" is `video_2023`. Every row here is SEEN in the 2022 film unless
marked ESTIMATED. Stations are true stations from the current alignment (see the anchors: around 25,700 m the rows
are about 28 m early).

## Summary

| | rows | notes |
| --- | --- | --- |
| Paint (`work/paint_out/video_car2022__15000_30000.csv`) | 351 | centre, edge L/R and yellow L/R continuous over 15,000 m |
| Roadside (`work/survey_out/video_car2022__15000_30000.csv`) | 879 | 495 edge, 144 furniture, 96 opening, 87 building, 36 trees, 21 side_road |

- Edge coverage: both sides fully covered. Edge type read from the film on **95.3 % of the left** (707 m
  `unclear`) and **94.6 % of the right** (816 m `unclear`). The `unclear` metres are mostly junction and drive
  mouths, plus houses set back where the front boundary was not legible. Bare runs over 100 m: none.
- Centre line: lane_dashes on 13,645 m. Hatch on 330 m, double_solid on 280 m, warning_dashes on 255 m,
  broken_L_solid_R on 205 m, solid_L_broken_R on 100 m, unclear on 185 m (inside zebras and the pelican crossing).
- Edge lines: left solid 5,783 m / none 5,690 m / broken 1,629 m; right solid 5,985 m / none 6,720 m / broken
  1,105 m. Long runs with no edge line on the left: 19,335-19,590, 19,655-20,360 and 20,520-20,760.
- Agreement with the data on matching 10 m bins: centre type 77 % (1,131 of 1,474); left edge class 73 %; right
  edge class 75 % (banks and hedges counted as one class).
- 2022 pre-TT dressing (noted only, not in the rows):
  - red-white water blocks: 15,240-15,610 R, 15,795-15,880 L, 18,335-18,400 R, 21,660 R, 26,250-26,330 L,
    29,885-29,935 R;
  - blue sheeting: 15,490-15,520 R, 21,890-21,945 R, Ballaugh Bridge 27,440-27,500 R;
  - white boarding: 15,795-15,880 L;
  - scaffold platforms or advertising towers: 16,045 L, 18,190 L, 18,690 R, 19,598 R, 28,545 R.

## Ranked findings

### NEW: not in any data

1. **Give-way and stop lines at side-road mouths** (all SEEN, high unless noted):
   - 20,325 R: Brandywell Road at Barregarrow, give_way_line (2022 t 1,186.8 s).
   - 23,130 R: give_way_line (2022 t 1,339.5 s).
   - 23,475 L: give_way_line (2022 t 1,364.1 s).
   - 23,525 L: Balleira Road, give_way_line (2022 t 1,367.9 s).
   - 25,705 L: the 16th Milestone side road (map 25,715), give_way_line (2022 t 1,491.0 s).
2. **SLOW in the left lane at Cronk-y-Voddy**, 17,495 L (2022 t 1,042.3 s). The 2023 survey logged only an
   "arrow_unclear" shape at 17,500 (2023 t 369.4 s). This is the same marking, now read.
3. **Deflection arrows** on the centre line:
   - 19,225 and 19,268 (after Handley's; 2022 t 1,131.8 / 1,133.9 s);
   - 25,615 (Bishopscourt exit; 2022 t 1,486.5 s).
4. **Black-and-white kerbs on the left in Kirk Michael and Rhencullen**: 22,920-23,170, 23,660-23,725,
   24,260-24,475 and 24,600-24,720 (2022 t 1,327-1,378 / 1,415-1,440 s).
   - They were already painted in April 2022, and the 2023 frame at 23,135 (483.9 s) shows them too.
   - They are missing from `road_paint_survey.csv`.
5. **Milestone plates (orange) and their sides.** `roadside_reference.csv` puts every milestone on the LEFT at the
   published mileage (ESTIMATED). In the film:
   - 11th, 17,675 L (2022 t 1,051.5 s): confirms the reference, 17,711 L.
   - 13th, about 21,410 R (1,244.2 s): the reference has 20,931 L, about 480 m off. The corner board
     "13TH MILESTONE" is at 21,499 R.
   - 14th, about 22,650 R (1,311.3 s): the reference has 22,541 L.
   - 17th, 27,405 R (1,582.0 s; film caption "17th Milestone" 1,579-1,582 s): the reference has 27,372 L.
   - 18th, about 29,080 R (1,676.4 s; caption 1,676-1,679 s): the reference has 28,982 L.
   - Also a low-confidence orange "7" plate at 17,415 R.
6. **Speed-limit gateways** (roundels on yellow backing boards, both sides):
   - 40 at 16,545;
   - 30 "Kirk Michael" at 22,385 (2023 has a yellow 30 sign at 22,456 L);
   - 30 at 24,060;
   - 40 "Rhencullen" at 24,265;
   - 40 at 24,990;
   - 40 at 26,775 (2023 has 40s at 26,892, 117 m later: check);
   - 30 "Ballaugh" at 27,125 (Harrison has 27,169 L);
   - 40 at 27,995 (NEW: end of Ballaugh).
7. **Street furniture with a strong look:**
   - Glen Helen: red K6 phone box, 15,475 R (anchor 15,475).
   - Bus shelters:
     - 17,425 R, green, Cronk-y-Voddy;
     - 25,700 R, cream rendered and gabled, 16th Milestone (2022 t 1,490.5 s);
     - 26,245 L;
     - 26,850 R, dark timber (2022 t 1,557.1 s).
   - Belisha beacons at 22,975 L and 22,985 R.
   - Pedestrian signal heads at 23,250 L and 23,255 R.
   - Red post boxes at 22,628 R and 23,368 L.
   - The Mitre hanging pub sign, 23,010 R (real branding, allowed).
   - Green primary direction sign "Ramsey & North A3 / Peel A4" at 22,770 L.
   - Vehicle-activated signs at 20,048 L and 26,645 L.
   - Wildlife Park green oval name sign at 29,600 L.
   - Tractor-turning warning at 28,745 L.
8. **Corner-style boards not in `corner_boards.csv`:**
   - 16,725 L, grey-orange: the board list has CRONK-Y-VODDY at 16,957 L, 230 m later.
   - 28,365 L, red bend arrow on white, Ballacrye (2022 t 1,637.2 s).
   - 29,455 L, orange with the TT logo, at Quarry Bends (1,692.7 s): the list has QUARRY BENDS at 29,335 L.
   - 25,945 L, Alpine: the list has 26,037 L.

   These may be 2022 positions of boards that moved by 2023, or the second board of a pair. Check them against 2023
   before moving any board.
9. **Surface**:
   - fresh resurfacing at Drinkwater's, 18,060-18,400 (2022 t 1,071-1,088 s): may since have weathered;
   - a transverse patch at the Ballacrye crest, 28,462-28,475 (1,642.5 s);
   - a longitudinal repair strip in the left lane, 29,185-29,225 (1,680.7-1,682.5 s).
10. **Kirk Michael bus-stop bay** (white bay line), 22,920-22,960 R, by the school (2022 t 1,327 s).

### CONTRADICTS the data

Which film is right, and why:

1. **Centre dash type, about 2.5 km in all.** 2023 says `warning_dashes` (long dash, short gap), mostly at med or
   low confidence. 2022 reads short dash and long gap (`lane_dashes`) at high confidence on these runs:
   - 15,080-15,140;
   - 16,040-16,140;
   - 20,370-20,470;
   - 20,940-21,060;
   - 21,260-21,720 (several runs);
   - 21,900-22,130;
   - 22,730-22,930;
   - 23,980-24,040;
   - 24,450-24,940 (several runs);
   - 25,160-25,280;
   - 25,740-25,820;
   - 26,060-26,530;
   - 27,140-27,340;
   - 27,760-27,890;
   - 28,300-28,490.

   Example: 21,300 (2022 t 1,237 s, clearly short dashes; 2023 t 444 s). The slow car resolves the dash-to-gap
   ratio far better than the race onboard, where perspective stretches the near dash. A repaint between April
   2022 and June 2023 is possible but unlikely over so many separate runs. **2022 is the better-resolved source
   here**: change to `lane_dashes` where the 2023 row is low or med. Keep warning_dashes where 2022 itself saw
   them: 15,770-15,810 and 18,840-18,985 (2022 t 1,110.9 s).
2. **Handley's double-line sequence** (2022 t 1,110-1,134 s; 2023 t 394-402 s):

   | Stretch (m) | 2023 data | 2022 film |
   | --- | --- | --- |
   | 18,840-18,985 | lane | warning dashes |
   | 18,925 | | deflection arrow |
   | 18,985-19,035 | | solid_L_broken_R |
   | 19,035-19,130 | | double_solid |
   | 19,130-19,190 | double_solid | broken_L_solid_R (2022 t 1,127.3 s) |
   | 19,225 and 19,268 | | arrows |

   2022 is right in detail; it is close and slow.
3. **Bishopscourt double lines** (2022 t 1,464-1,487 s; 2023 t 523-529 s):

   | Stretch (m) | 2023 data | 2022 film |
   | --- | --- | --- |
   | 25,230 and 25,270 | one arrow at 25,257 | two arrows |
   | 25,280-25,330 | | solid_L_broken_R |
   | 25,330-25,515 | | double_solid |
   | 25,515-25,605 | lane_dashes, high | broken_L_solid_R (2022 t 1,480.2 s) |
   | 25,615 | | arrow |

   The frames at 1,470-1,473 s show the double line clearly.
4. **The Raven, 27,540-27,595.** 2023 has double_solid (565.5 s). 2022 has broken_L_solid_R (1,590.8-1,593.1 s): the
   rider's own line is broken. Medium confidence; the curve and glare make it harder to read.
5. **Cronk-y-Voddy ghost islands, 17,430-17,755.** They are continuous hatch with transverse ("ladder") bars, not
   diagonals (2022 t 1,039-1,056 s; extra frames at 1,054-1,056 s). 2023 has a double_solid gap at 17,550-17,610
   between two islands. 2022 shows the ladder carrying straight through. Upgrade the 17,637 row from low.
6. **Give-way lines logged "none, low" by 2023 but plainly painted** (2022 is right: open road, no barriers in the
   way):
   - 17,409 L: Cronk-y-Voddy left arm, give_way_line plus a triangle (2022 t 1,038.0 s; 2023 t 367.9 s "behind
     barriers").
   - 18,936 L: give_way_line (1,115.8 s; 2023 395.6 s).
   - 23,135 L: Station Road, Kirk Michael, give_way_line (1,339.8 s; 2023 at 23,103, 483.6 s "none").
   - 29,013 L: Ballacrye Road, a **thick stop line with a STOP sign** (1,673.3-1,673.8 s; 2023 at 28,968, 593.5 s
     "barriered").
7. **Kirk Michael signal crossing, 23,225-23,290.** It is a pelican-type crossing with white zig-zags both sides and
   signal heads on both footways (2022 t 1,346-1,349 s). 2023 logged only a signal stop line at 23,242 (486.3 s).
   Add the zig-zags.
8. **Zebra positions.** 2022 has about 22,995 (2023: 22,967) and about 23,580 (2023: 23,555); both about 25 m later.
   This is within the alignment error. Keep the 2023 stations until the merge re-places the rows.
9. **Right-edge line type from Cronk-y-Voddy to Barregarrow and at the 13th Milestone.** 2023 has `broken` (med or
   high), where 2022 sees a **solid** white edge line at high confidence:
   - 16,110-17,390 (2022 t 965-1,036 s);
   - 21,290-21,940.

   The 2023 frame at 21,500 (448.3 s) shows black-and-white painted kerb blocks at the right kerb, so the race-time
   kerb striping was probably read as a broken line. Both may be true: a solid edge line plus a race-painted kerb.
   Keep the 2023 painted_kerb rows; set the edge line to solid from 2022.
10. **Painted kerbs on the right not seen in April 2022:**
    - Glen Helen, 15,084-15,412;
    - Cronk-y-Voddy, 17,416-17,618;
    - 17,928-19,730 in several runs;
    - 20,156-20,305.

    Either they are hidden by the red-white blocks, or they are race-time paint. No change: 2023 is the race-day
    look.
11. **Edge classes** (2022 is high confidence in each case and close to the road):
    - 15,240-15,340 L: rock cutting, not sod_bank (2023 318 s).
    - 16,860-17,080 L and 18,090-18,330 L: sod banks or a hedge, not open grass (Harrison).
    - 21,630-21,740 L: a tall white rendered wall at Cronk Urleigh, not a hedge bank.
    - 21,870-21,945 R: the white bridge parapet (anchor 21,943).
    - 22,800-22,940 R: school railings, not a stone wall.
    - 29,690-30,000 L: a kerbed footway with a wide grass verge (open_grass), not a hedge (2023 604.8 s).
12. **Ballaugh, 27,505-27,545 L.** 2023 has a single "give_way_line low" at 27,510. 2022 shows a double broken
    give-way line at about 27,510 and a thick solid bar at about 27,530 (1,589.9 s, med). It may be the stop line of
    the same splayed mouth; check before adding a second row.

### CONFIRMS low-confidence rows (upgrade)

- 17,637-17,763 ghost_island, low: confirmed and ladder-barred (2022 t 1,049.7 s) → high.
- 18,905 deflection arrow, low: seen at 18,925 (1,115.2 s) → med.
- 22,860 Coast Road give_way_line, low: a long double broken line, 22,862-22,900 L (1,322.9 s) → high.
- 27,510 Station Road give_way_line, low: seen (1,588.0 s) → high.
- 24,237 Orrisdale give_way_line, med: seen at 24,245 (1,414.1 s) → high.
- 27,513 / 27,515 Glen Road STOP line and word, high: confirmed (1,588.9 s).
- 27,485-27,504 painted kerb, Ballaugh Bridge: confirmed, already painted in April 2022.
- `edge_heights_film.csv` 28,520-28,650 R, tall hedge (Ballacrye): confirmed; a sod bank with trimmed hedge, trees
  from 28,540.
- Corner boards confirmed within 25 m:
  - DRINKWATER'S 18,126 L (2022 at 18,120);
  - MCGUINNESS'S 19,541 L (19,550);
  - 13TH MILESTONE 21,499 R (21,500);
  - DOUGLAS ROAD CORNER 22,688 L (22,670);
  - RHENCULLEN 24,167 R (24,190).
- Furniture matched: 23,180 R phone box (Harrison); bus shelters at 22,935 R, 23,172 and 27,565 R; the
  roundels at 24,978 and 24,251; the STOP sign at Ballacrye 29,021.

### Not confirmed (low confidence, left as they are)

- 2023 yellow school zig-zag with SCHOOL KEEP CLEAR, 22,907-22,956 R: not seen in 2022; the right side there shows a
  white bus-bay line. Possibly added after April 2022. Keep 2023.
- 2023 buff band, 24,059-24,080: not clearly seen (sun glare); 2022 row "buff, low".

## Proposed anchors (for the merge; `data/film_anchors.csv` not edited)

The current car2022 alignment was checked by cutting frames at the model's time ±1.5 s for mapped junctions in the
long gaps.

| Station (map) | Side | Feature | Film time abeam | Model time | Offset | Confidence |
| --- | --- | --- | --- | --- | --- | --- |
| 25,715 | L | 16th Milestone side road: give-way line at the bottom-left edge, cream bus shelter opposite | **1,491.1 s** | 1,492.9 s | model about 28 m late | high (frames 1,490.5 / 1,491.0 / 1,491.5 s) |
| 18,451 | L | left fork with the whitewashed stone pier at its nose | 1,091.5 s | 1,091.1 s | about 8 m | med |
| 17,757 | L | stone gate pier with a white ball finial (caption "11th Milestone" at 1,054 s) | 1,055.5 s | 1,055.7 s | about 3 m | med (confirms) |
| 18,013 | R | concrete apron and farm track, Drinkwater's approach | 1,068.8 s | 1,068.7 s | about 2 m | med (confirms) |
| 25,370 | R | Bishopscourt stone gate piers | 1,471.9 s | 1,471.6 s | about 5 m | med (confirms) |
| 28,198 | L | drive mouth between low walls | about 1,627.5 s | 1,627.8 s | about 5 m | low |

- The 25,715 anchor is the one that matters: it sits in the 25,410-26,485 gap and moves the rows there by up to
  about 28 m.
- No clear mapped feature was found for 26,485-27,412. Ballacurn Road (26,983 R) is not visible as a mouth at
  1,562-1,564 s. The tracks at 26,593 R and 26,869 L are not legible in the glare.
- Film captions usable as soft checks, not anchors:
  - "11th Milestone" 1,054 s;
  - "16th Milestone" 1,491-1,493 s;
  - "17th Milestone" 1,579-1,582 s;
  - "Ballaugh Bridge" 1,584-1,588 s;
  - "Ballacrye" 1,638-1,641 s;
  - "18th Milestone" 1,676-1,679 s;
  - "Quarry Bends" 1,693-1,696 s.

## Proposed generator and data changes

Ranked by how much each would improve realism for the rider:

1. **Centre-line pattern (data, `road_paint_survey.csv`).** Switch the 2.5 km of 2023 warning_dashes listed above to
   lane_dashes where the 2023 row is low or med. The dash rhythm is the most visible marking at speed, and long
   warning dashes where the road has short ones make the lowland sections read as constant hazard zones.
   - Reason (for the paint rule): the 2022 slow car resolves the dash-to-gap ratio clearly.
   - Before changing the med rows, have the merge confirm a sample with the 2023 frame at the same station (the 2023
     rows' `t_from_s` gives the frame).
2. **Double-line sequences at Handley's, Bishopscourt and The Raven, and the Cronk-y-Voddy ladder hatch (data).**
   Replace with the 2022 sequences above. These are braking-zone and apex references the driver uses. Reason: seen
   close and slow in 2022; 2023 has the bare outline only.
3. **Give-way and stop lines plus triangles at the 10 mouths above (data).** Add or upgrade, with the snap to the
   map mouths (`place_paint` does this within 40 m). Reason: SEEN on the open road with no barriers.
   - It is worth a generator check that a give_way row also draws the triangle when the notes say "triangle".
4. **Kirk Michael crossings (data).** Change the signal crossing to `pelican_zigzag` at 23,225-23,290, and add the
   signal heads on both footways and the Belisha beacons at the 22,995 zebra. Kirk Michael is the busiest street
   scene in this stretch.
5. **Black-and-white kerbs on the left through Kirk Michael and Rhencullen (data, kind race / painted_kerb).** Add
   the 4 runs. They are seen in 2022 and visible in 2023 frames.
6. **Milestone plates (data `roadside_reference.csv`, and the furniture generator).** Move the 13th, 14th, 17th and
   18th to the right side at the 2022 stations. Model them as small orange plates on posts, not stones. The
   plates and the TT corner boards are what riders read as course furniture.
7. **Speed-limit gateways (furniture generator).** Model each as a pair of roundels on yellow backing boards, with
   the village name plates at Kirk Michael, Rhencullen and Ballaugh. These are strong visual cues at the village
   entries. Add the 40 at 27,995.
8. **Bus shelters and phone boxes (furniture).**
   - Shelters: the green timber shelter at Cronk-y-Voddy 17,425 R and the cream gabled shelter at the 16th
     Milestone 25,700 R. Each is distinctive and sits at a named place.
   - The K6 phone box at Glen Helen 15,475 R.
9. **Edge-class fixes (data `roadside_survey.csv` via the merge):** the six runs in CONTRADICTS item 11.
   - The tall white rendered wall at Cronk Urleigh (21,630-21,740 L) and the white parapet at 21,870-21,945 R are
     high-contrast and currently drawn as hedge banks.
10. **Corner-board positions (`corner_boards.csv`).** Check 16,725 L (Cronk-y-Voddy), 25,945 L (Alpine) and
    29,455 L (Quarry Bends) against 2023 before moving anything. Add Ballacrye (28,365 L) if 2023 shows it.
11. **Surface patches (data, low priority).** The 2022 Drinkwater's resurfacing may have weathered by now. Leave
    unless a newer film shows it.

## Fog and visibility

- No fog on this stretch. The light falls through the stretch: overcast and flat from Glen Helen to Kirk Michael;
  low sun ahead from Rhencullen on.
- **Sun glare**:
  - 26,100-27,250 (1,518-1,575 s): edge lines and yellow lines are low confidence there; signs are read from shape
    and backing colour only;
  - again at 27,240-27,300, 28,200-28,320 and 29,460-29,500.
- Motion blur in the tree tunnels at 29,100-29,400 (1,677-1,690 s): roadside classes are still clear, small signs
  are not.
- Frames show the road 10-50 m ahead of their station. Point features were placed where they are abeam, judged from
  the 20 m sheets, so they carry about ±10 m before the merge re-places them.
