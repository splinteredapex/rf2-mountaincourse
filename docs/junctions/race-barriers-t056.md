# Race barriers at the opened junctions, against the 2023 film (T-056)

**Record, 18 Dec 2026.** The review of 0.37.0 (section 2.5, plan item 8) found that race boards and barriers still
covered most of the six opened junction mouths from the driver's eye, so they read as race-track corners. Chris's
decision of 15 Dec stands: race barriers, boards and padding stay, and the films decide where they stand. This is a
correction of the rows against the 2023 onboard, not a removal.

**Switch:** `race_day.mouth_fixes.enabled` in `config/dressing.yaml` (on). `false` restores the 0.37.0 rows. It also
switches the extra runs marked `mouth_fix: new` / `old` in `survey_barriers.extra`, the `boards_by_film.extra_clear`
entry marked `mouth_fix: new`, and `survey_barriers.wrapped_blocks.by_row`.

**How:** `data/raceday_survey.csv` and `data/roadside_survey.csv` are not edited, so the hand-set rows and the survey
merge are not touched. Each fix matches one row by film, side, value and its surveyed stations and gives it new
stations, a set-back (a class, or metres: `"9"`), or `drop`. `pipeline/raceday.py apply_row_fixes` applies them for
every reader of the race-day rows; `pipeline/dressing.py survey_barriers` applies the `kind: edge` ones to the
roadside rows. Tests: `tests/test_t056_mouth_fixes.py` (every fix matches exactly one row).

**Evidence:** 2023 frames every 10 m through each junction (`tools/film_survey.py frame video_2023 ... --grab`), section
builds before and after, offline renders from the driver's eye beside the frames: `work/boards_t056/final_t056.jpg`
(not committed). SEEN = in those frames, with the film time; ESTIMATED = ends +-3 m and metre set-backs.

## Quarterbridge, 1,900-2,050 m

| Run | Rows (film, stations) | What the 2023 film shows | Done |
| --- | --- | --- | --- |
| Motul air fence, left, along the cafe and the pub front | 2023 1,904-1,988 L; 2025 1,933-1,982 L; roadside 2023 1,924-1,982 L | runs to the pub's corner and ends beside the marshals (57.10 s); 57.76-58.31 s the left is open grass and footway to the New Castletown Road mouth | **shortened** to 1,973; the 2023 `none` row starts at 1,973 |
| Motul air fence, right, inside the first mini | 2023 1,969-1,984 R; 2025 1,959-1,970 R; roadside 2023 1,959-1,984 R and 2025 1,955-1,975 R | a short run against the wall end beside the first disc (55.43 s); from 56.41 s the right is bare stone wall and hedge | **moved** to 1,948-1,960 R; the 2023 `none` row starts at 1,960 |
| Motul fence at the lodge, left | 2023 2,016-2,043 L, roadside 2,007-2,040 L | as the rows (59.3-60.6 s) | kept |
| Pads on posts, right | 1,890, 1,929, 1,997, 1,999 R | as the rows | kept |
| The cafe's white crowd blocks (extra) | 1,909-1,921 L | as the extra | kept |

## Braddan Bridge, 2,600-2,700 m

| Run | Rows | Film | Done |
| --- | --- | --- | --- |
| Metzeler banner on the left railings | 2023 2,627-2,648 L | as the row (76.2-77.1 s) | kept |
| 2025 sheeted fence, left | 2025 2,627-2,668 L | bare white railings past 2,648 (77.83-78.49 s) | **shortened** to 2,648 |
| 2025 boards, left | 2025 2,689-2,786 L | railings bare to the churchyard; the Metzeler run starts at 2,698 (79.69-79.95 s) | **shortened**: from 2,698 |
| Rule boards on the bridge parapet, left | `boards_by_film` | bare (77.83-79.69 s; the 2025 row there is low, which kept the rule boards) | **cleared** 2,649-2,697 L |
| Metzeler air fence, right, round the outside | 2023 2,642-2,690 R | as the row (77.1-79.7 s) | kept |

## Kirk Braddan, 2,700-2,850 m

| Run | Rows | Film | Done |
| --- | --- | --- | --- |
| Metzeler air fence along the churchyard, left | 2023 2,698-2,841 L | along the kerb to about 2,752 (81.2 s), low wall with people seated behind to the arm; across the Saddle Road arm well back in front of the church (82.0-82.3 s); at the kerb again past it (82.6-83.5 s) | kept: the build already cuts it at the mouth and the extra 2,715-2,780 L (3-5 m back) stands across the arm |
| Printed padded boards past the church (extra) | 2,786-2,826 L | as the extra | kept |

## Ballacraine, 12,150-12,350 m

| Run | Rows | Film | Done |
| --- | --- | --- | --- |
| Grey steel barrier, left | 2023 12,231-12,240 L | the field gate with the blue toilet (246.99 s); 247.77-248.20 s low stone wall with people on chairs, no barrier | **moved** to 12,213-12,222 L |
| Yellow crowd barriers across the St John's arm (extra) | 12,246-12,279 L, set-back 1 | well back across the arm, its tarmac open in front, crowd behind (248.75-249.82 s) | **moved back** to 9 m (ESTIMATED) |
| Yellow barriers "along road edge" | 2023 12,266-12,299 L | the same barriers across the arm, seen again | **dropped** |
| Black stack at the junction corner | 2023 12,299-12,306 L | at the far end of the yellow line by the stone house (249.29 s) | **moved** to 12,272-12,277 L, 9 m back (ESTIMATED) |
| "Boards across junction mouth" | 2023 12,306-12,316 L | no boards across a mouth there (250.3-252.1 s) | **dropped** |
| White HONDA air fence along the hotel | 2023 12,316-12,342 L; extra boards 12,279-12,300 L | from the hotel's corner (250.34 s) to beside the camera at 251.66 s; hedge from 252.07 s | **moved** to 12,279-12,312 L; the extra boards are off with the switch. Not drawn in the section build: the hotel's footprint reaches the course edge, so there is no room (open, objects lane) |
| Navy boards on the bank inside the corner, right | none (the 2023 row says none) | dark navy boards with white lettering behind the kerb (247.77 s ahead, 249.82 s beside) | **added** 12,240-12,272 R |

## Signpost Corner, 58,850-58,950 m

| Run | Rows | Film | Done |
| --- | --- | --- | --- |
| Bales in the Hillberry road mouth, left | 2023 58,885-58,899 L | one black wrapped round bale and one white block, set back in the mouth (1209.4-1209.8 s) | **one bale and one block** (`wrapped_blocks.by_row`), not a 14 m dark block |
| Shield blocks inside the corner, right | landmarks.yaml (T-036) | on the brown timber fence behind the verge (1210.0 s) | kept; ESTIMATED they stand 2-3 m nearer the road than the film's fence (worth a look, T-036 owner) |

## Parliament Square, 38,040-38,300 m

Checked against the 2023 frames (771-777 s) and `work/parliament_t035/final_films_barriers.jpg`: the yellow panels along the
square's front and the blue lamp-island covers stand as the film shows. Not changed (own switch
`scenery.parliament_square_race_barriers`). Noted: in that render at 38,170 a yellow run stands on the right where the
2023 frame shows footway and planters; worth a check by the T-035 owner.

## Cost

Section builds 1.70-2.95, 11.90-12.50 and 58.60-59.10 km: race-barrier metres drawn 430 -> 386 (Quarterbridge and
Braddan), 42 -> 50 (Ballacraine: +16 m of boards drawn on the right, -8 m of red-white blocks there), Signpost the same plus 2 items. No new
materials. Triangles change by well under 1,000 in any view.
