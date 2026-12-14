# Road paint

`pipeline/markings.py` draws the paint; `markings` in `config/track.yaml` holds the settings.

**Where** each marking is comes first from the continuous paint survey, `data/road_paint_survey.csv`
(every 20 m of the 2023 onboard, all colours, `docs/paint-survey.md`; from v16q), then from
`data/road_markings.csv` (98 stretches seen in the onboard films; positions good to about 150-300 m) and the map
(side roads, crossings). The survey's findings against the v16p paint: `docs/reviews/road-paint-review.md`.
Where the survey and this table differ, the survey wins.
**Sizes** are the UK standard ones (Traffic Signs Regulations and General Directions 2016, Schedule 11):
no film frame gave a measurable size.

The paint is thin geometry 8 mm above the road, cut at every mesh row so it follows crests and camber.
It is in `RoadPaint_*` objects, which the car drives on, with materials `line_white`, `line_yellow`,
`line_green` and `line_black`. Their grip is in `config/surfaces.yaml` (white and yellow: dry 0.92,
wet 0.55). Set `markings.collide: false` for paint that is only seen.

| Marking | Where it comes from | Size drawn |
| --- | --- | --- |
| Centre line, short lane dashes | Films: Bray Hill top, Cronk-y-Voddy, Kirk Michael, Ramsey, the Mountain, Creg to Hillberry | 3 m line, 6 m gap; 2 m and 4 m where the mapped limit is 40 mph or less |
| Centre line, long warning dashes | Films: most of the lowland. Within a stretch, used within 80 m of a bend (rule) | 6 m line, 3 m gap; 4 m and 2 m at 40 mph or less |
| Double white lines | Films: Crosby, Greeba Castle, Bishopscourt, the Bungalow, Keppel Gate approach, Kate's Cottage and nine shorter stretches | Two 100 mm lines, 175 mm apart |
| One solid, one broken line | Films, five stretches. Which side is solid was not seen: the left is taken | Solid 100 mm, and 1 m dashes with 5 m gaps |
| No centre line | Films: Ballacraine, Ramsey Hairpin, Creg-ny-Baa | |
| Hatched centre | Films: St Ninian's, Kirk Michael entry, after Ramsey Hairpin, Cronk-ny-Mona | 1.5 m wide, tapered over 25 m |
| Solid edge lines | Films: Cronk-y-Voddy, the Mountain (both sides), Creg to Hillberry (left) | 100 mm, 0.15 m inside the road edge |
| Broken edge lines | Films, nine stretches | 1 m line, 1 m gap |
| Edge lines at bends only | Films: Braddan to Glen Vine, Glen Helen | Solid, where the bend is tighter than 250 m radius |
| Yellow lines | Films: Bray Hill, Kirk Michael, Sulby, Ramsey, the Bungalow | 75 mm, double where seen as double |
| Give-way lines at side roads | **Rule**: every public road that joins (map). Films confirm ten of them | Two rows of 0.6 m dashes on the side road's approach half (kerb to centre) and a 2 m centre line back from them; the whole mouth only where `data/give_way_width.csv` has a film showing it (14 Dec; see below) |
| Quarterbridge junction (1,925-2,016 m) | Chris's Google aerial (13 Dec 2026) and the 2023 film 53-59 s; see below | Give-way lines and triangles as at side roads |
| Deflection arrows | Films: three on the Mountain, one at Bishopscourt. **Rule**: two before each double white line of 150 m or more, both ways | 6 m |
| Speed roundels | **Rule**: where the mapped speed limit changes. None was seen in the films (too small at one frame a second) | 4.3 m by 1.6 m |
| Black and white kerbs, white kerbs | Films, nine places | 1 m blocks |
| Green cycle lane | Film: Ramsey approach | 1.5 m |
| Yellow box | Film: the Bungalow tram crossing | 10 m |
| Zebra crossings | Map, only where the paint survey has no crossing within 30 m | 0.5 m bars |
| Zebra and signal crossings with zig-zags | Paint survey: Kirk Michael (two zebras), Glencrutchery Road, Crosby, Ramsey (two), Glencrutchery Road by the Grandstand | Zig-zags on both edges and the centre, as far as the survey has no centre line (4-36 m a side); signal crossings from the surveyed stop line, 7 m long, opposing stop line by rule |
| Turn arrows | Paint survey (turn_left, turn_right) | 6 m, stem and a 45-degree head (diagram 1038, simplified) |
| Mini-roundabout discs | Open-roads film: Braddan (2.70 km), Signpost (58.92 km) | 3 m white disc on the centre line |

`build/lap/road_paint_items.csv` lists every arrow, roundel and give-way with its station and whether
it was seen or drawn by rule. To remove the rule-drawn ones, set `give_way_at_side_roads`,
`deflection_arrows_by_rule` or `speed_roundels` to `false`.

**Give-way width (14 Dec 2026, Chris).** TSM chapter 5, diagram 1003: on a two-way side road the double broken
line covers the approach half, from the kerb to the side road's centre line, with a short centre line (diagram 1004
or 1008) back from it; the exit half is unmarked. Wide mouths with a hatched island, and one-way slips, are the
exceptions. Until 0.22.0 the line ran along the whole built mouth (road plus both splays). Now half width is the
default (`markings.give_way_half_width`), with per-mouth exceptions in `data/give_way_width.csv`. The 2023 onboard
at full resolution (1 frame each, by film time; small mouths seen at 50-150 m are often not resolvable):

| Junction (station, side) | Film time | What the film shows |
| --- | --- | --- |
| Quarterbridge, New Castletown Road (1,993 L) | 57.8 s | Half: the line and triangle cover the entry lane; the exit lane is separate |
| Braddan, side road (2,813 R) | 82.3 s | Line along most of the mouth with a box at its far end; half or full not resolved |
| Snugborough Trading Estate (3,619 R) | 97.6 s | Wide mouth: line along most of it, a triangle on the near (approach) half and a second marking beyond; not resolved |
| Ashlar Drive (3,752 L) | 99.3 s | Half: a short centre mark meets the line (the survey's "angled lines") |
| Cronk Genall (3,866 R) | 101.8 s | Mouth hidden by the bend and hedge; not resolved |
| Glen Vine Road (6,644 R) | 150.8 s | Too far to resolve |
| Crosby, right arm (7,664 R) | 165.9 s | **Full**: wide skewed mouth, line the whole way, triangle near its middle (exception) |
| Little London Road (17,408 R) | 367.6 s | Behind the barriers; not resolved |
| Kirk Michael, side road (22,694 R) | 472.6 s | Half (likely): the triangle sits on the near (approach) half, by the near kerb |
| Princes Road, Ramsey (38,371 R) | 783.3 s | Line along the mouth from the near kerb; far end not resolved |
| The Bungalow, Sulby Glen Road (49,697 R) | 1029.5 s | **Full**: wide hatched mouth, the line runs the whole way (exception) |
| Lancaster Road / Inner Circle (672 L/R) | 26.2 s | Short dashes on the near half of the right mouth only (low confidence): half |

So: two clearly half, two clearly full (both wide mouths), the rest not resolvable at this film's distance. Stop
lines (diagram 1002.1) are not changed. No triangle is drawn on side roads.

Not drawn: SLOW (none seen; add stations to `markings.slow`), STOP at St Ninian's (it is in the side road), bus-stop boxes, surface patches,
race-week paint (none seen).

## Quarterbridge (13 Dec 2026)

Chris, 13 Dec: "check the line painting at the Quarterbridge for accuracy. Some of the dashed white lines are being drawn
where they shouldn't be." Checked against his Google aerial of the junction (a phone screenshot, reference only, kept
out of the repo) laid on the build's own stations by the mapped Quarterbridge pub footprint (good to about 3 m), and
the 2023 onboard at 53-59 s. The junction is two mini-roundabouts 40 m apart: the first where the road from the south
joins at the apex of the right-hander, the second where the road from the west joins Peel Road.

Removed (not in the aerial or the film): the two lane lines in place of the centre line from 1,880 m, the four-lane
lines curving round the bend (1,942-2,010 m), the hatched strip through the middle of the junction, a zebra with
zig-zags at 2,010 m (it was the Peel Road give-way line), an ahead arrow at 1,937 m, and the second disc on the centre
line at 1,993 m.

Drawn now (SEEN in the aerial and the film; ends and positions across the road ESTIMATED): one centre line down
Quarterbridge Road, a second entry lane and a ghost island from 1,925-1,941 m; four give-way lines with triangles,
across the race-direction lanes at 1,941 and 1,981 m and across the opposing lanes at 1,956 and 2,003 m; discs at
1,950 m (on the centre line, 3.5 m) and 1,989 m (3.5 m left, 3 m); the Peel Road splitter island 1,962-1,982 m with
a lane line in the opposing lanes; the centre line again from 2,004 m. The rows are in
`data/paint_survey_additions.csv`; the survey rows they replace are kept with the value `none` and the reason. Not
drawn: the turn arrows in the Peel Road lanes (film 57.0 s; the generator draws straight arrows only) and the arrows
round the discs.

## Lap-wide line-paint check (13 Dec 2026)

Chris, 13 Dec: check every junction, crossing, island and lane change against the onboard films. Method: the built
v16v paint and section builds drawn as straightened plans (station up, offset across) beside the 2023 frames, each
frame labelled with the build station its film time has in the paint survey (not the frame's own label, which is
up to 90 m off, e.g. St Ninian's). Seen = in the frames; positions across the road and ends are ESTIMATED (+-10 m).

Changed:

| Place | Stations | What changed | Basis |
| --- | --- | --- | --- |
| Glencrutchery Road crossing | 75-142 | Zig-zags on the centre and both edges either side of the crossing (were 16 m on the edges, centred on the span and through the crossing); no edge line beside them | Seen (film 15.3-16.7 s) |
| St Ninian's | 323-384 | Lane line of the left-turn lane; turn-left arrow in it, ahead arrow beside the centre | Seen (20.2-21.2 s) |
| Peel Road to Braddan | 2,420-2,566 | Lane line between two race-direction lanes; arrows in their lanes; right-turn arrow drawn as one | Seen (70.3-73.6 s) |
| Snugborough | 3,360-3,870 | Paint moved 40-50 m later (`data/paint_survey_holds.csv`): it sat early against the mapped 30 mph signs and the Snugborough and Ashlar Drive mouths. Their give-ways are now drawn (were "seen, no mouth") | Seen (94-103 s) against the map |
| Crosby crossing | 7,530-7,572 | Centre and edge zig-zags either side of the stud lines; stop lines | Seen (163.9-164.8 s) |
| Kirk Michael | 22,956 | Second zebra (from the map, 11 m before the surveyed one) removed; centre zig-zags added at both zebras | Seen (479.7-481.1 s, 491.0-492.0 s) |
| Ramsey crossings | 37,811, 38,380 | Zig-zags placed either side of the crossings, on the centre too | Seen (survey rows) |

Checked and left as built (paint matches the frames to the survey's +-10 m): Bray Hill foot signals (958), Quarterbridge
(13 Dec fix), Union Mills village and its ghost island and bus stop (4,170-4,225), Glen Vine signals (5,948-5,993),
Greeba ghost island (10,492-10,613), Ballacraine (12,249-12,300), Ballaspur crossroads and ghost islands
(17,400-17,770), Windy Corner hatching (52,205-52,339), Signpost mini-roundabout and the islands after it
(58,860-59,170).

Not settled by the films (an aerial would settle them):

1. **Ramsey, Parliament Square (38,130-38,260)**: the rider is on the half of the road with the STOP word and
   arrows of the opposing lanes (film 778 s); the built road has one centre line, and which lanes run where is not
   readable from the onboard.
2. **Cronk-ny-Mona (58,250-58,450)**: the hatched island lies between a left-turn lane and the course lane (film
   1,195 s), not on the centre line, and the road is wider than the built 7.3 m; the right-hand junction (survey
   58,442 m) is 40-75 m from the mapped Johnny Watterson Lane (58,365 m). Needs the road width and the island's place.
3. **Glencrutchery Road (60,150-60,310)**: the ghost island's right turn and its give-way (survey 60,266 m, "seen,
   no mouth") match no mapped side road; Second Avenue is mapped at 60,195 m.
4. **Signpost approach (58,863-58,901)**: the pair of lines into the mini-roundabout is drawn as a double white line;
   the film may show two broken lines.
5. **Bray Hill foot (958-990)**: whether an opposing stop line is painted after the crossroads.
6. **Union Mills to Snugborough (3,500-3,650)**: the ghost island is drawn centred; the film shows a right-turn pocket
   beside it. Island shape and width from an aerial.
7. **May Hill, Ramsey (38,930-38,960)**: the right-hand road merges with a give-way line along the course and a
   chevron island beside it; the build has a give-way across a square mouth.
8. Give-ways seen with no mouth built, so not drawn: 3,699 L, 14,622 R, 22,694 R, 58,442 R, 60,266 R, 60,676 R
   (the map has no side road there, or it is more than 25 m away).

Braddan (2,615-2,830 m) was left to the road reshaping there. Seen in the film (76-83 s): a give-way across the
course at the junction entry (2,623 m), a hatched area with arrows on the left (2,681-2,750 m), four lanes, a
give-way with triangles at 2,786 m and the painted disc at 2,813 m. The build has all but the hatched area on the
left (the generator draws hatching on the centre only).

The open road between junctions had a lighter look only (the frames named above and their approaches): dash types,
edge lines and yellow lines matched the survey there; no lap-wide frame-by-frame pass of the open road was done.
