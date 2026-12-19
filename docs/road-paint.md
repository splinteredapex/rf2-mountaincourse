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
| Yellow lines | Films: Bray Hill, Kirk Michael, Sulby, Ramsey, the Bungalow (where they run: T-101 audit, `docs/yellow-lines.md`) | 75 mm, double where seen as double; near line 0.12 m inside the edge, 0.20 m beside kerb paint; carried round the kerb about 10 m into public side roads (T-101, below) |
| Give-way lines at side roads | **Rule**: every public road that joins (map). Films confirm ten of them | Two rows of 0.6 m dashes on the side road's approach half (kerb to centre) and a 2 m centre line back from them; the whole mouth only where `data/give_way_width.csv` has a film showing it (14 Dec; see below) |
| Quarterbridge junction (1,925-2,016 m) | Chris's Google aerial (13 Dec 2026) and the 2023 film 53-59 s; see below | Give-way lines and triangles as at side roads |
| Deflection arrows | Films: three on the Mountain, one at Bishopscourt. **Rule**: two before each double white line of 150 m or more, both ways | 6 m |
| Speed roundels | **Rule**: where the mapped speed limit changes. None was seen in the films (too small at one frame a second) | 4.3 m by 1.6 m |
| Black and white kerbs, white kerbs | Films, nine places; and (T-101) where the survey logged white dashes inside yellow lines | 1 m blocks. **T-109 (19 Dec, switch `scenery.raised_kerbs_t109`)**: where `data/kerb_form_survey.csv` reads the kerb raised, none or dropped there is no band on the tarmac; the blocks are painted on the raised kerb (`pipeline/kerbstones.py`, `docs/kerb-form.md` "As built"). Flush and unread runs, and film-log runs the kerb survey did not cover, keep the band |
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

Not drawn: SLOW (none seen; add stations to `markings.slow`), STOP at St Ninian's (it is in the side road), surface patches,
race-week paint (none seen).

## Yellow lines at the kerb (T-101, 19 Dec 2026)

Chris, 19 Dec: "Also review our placement of yellow lines". Where they run was nearly right (`docs/yellow-lines.md`, the
audit); how they were drawn was not. Four switches in `markings`, each `false` = 0.40.4:

- `yellow_side_dashes_are_kerb`: the white dashes logged inside the yellows are the kerb's black-and-white paint (SEEN in
  the frames of each run, list in `docs/yellow-lines.md`); drawn as kerb blocks, not as a broken edge line on the tarmac.
  `plain_kerb_m` and `keep_dashes_m` list the runs whose frames show a plain kerb or a real edge line.
- `yellow_tight`: near line 0.12 m inside the edge (0.20 m beside kerb paint), was 0.25 m (`yellow_inset_m`). With T-109 on,
  the kerb paint is on the raised kerb, so the yellows beside it sit at 0.12 m too.
- `yellow_junction_returns`: carried round the kerb about 10 m into every public side road a yellow line reaches, on the
  built mouth and side road (or a junction layout's pad) only; `road_paint_items.csv` lists each corner
  (`yellow_return_*`, and `yellow_return_not_drawn_*` where no tarmac would carry it).
- `union_mills_bus_stop_t101`: no kerb yellow at the Union Mills bus stop (4,176-4,224 L); the bay border is drawn.

The white paint is otherwise unchanged (centre lines, edge lines, give-ways: face for face, MEASURED on section builds).

## The Bungalow tram crossing (T-104, 19 Dec 2026)

Read per 10 m from 49,500 to 49,760 in four films: the April 2025 360 lap and the June 2025 Mountain film (both aligned
to the map's rails and Sulby Glen Road here), the 2022 car film and the 2023 onboard (whose placement is 20-30 m early
through the crossing). Table, frames and reasons: `docs/windows-findings.md`, 19 Dec 18:24. As drawn now (lap stations):

| Lap m | Centre | Left edge | Right edge | Across |
| --- | --- | --- | --- | --- |
| to 49,610 | warning dashes | solid, black-and-white kerb to about 49,606 | solid | |
| 49,610-49,650 | double white | solid to 49,619, then broken (the tramway leaves the road) | solid (the station forecourt beyond it) | stop line 49,622 (course's lane); rails 49,641-49,646 |
| 49,650-49,671 | double white | solid | solid to 49,664, then broken | stop line 49,667 (opposing lane) |
| 49,671-49,712 | lane dashes | solid | broken along the Sulby Glen Road merge | Sulby give-way 49,698 (full width) |
| 49,712 on | lane dashes | solid | solid | footbridge 49,747 |

Rows tagged `[Bungalow T-104]` (switch `markings.bungalow_paint_t104`; false = 0.40.12, the six 2023 rows tagged
`[before Bungalow T-104]`). The rails: each running rail of both mapped tracks has its head between two thin dark lines
(flangeway groove 40 mm, sealed joint 30 mm, `line_black`), flush paint cut to the carriageway (switch
`markings.tram_rail_grooves_t104`; false = only the rails of `landmarks.py`, which are in the road's own grey and do
not read). The road's mesh, heights and grip are not touched (`track.obj` byte-identical in the section builds).

Not drawn, beyond the course's edge (a junction layout for the Bungalow would carry them; none exists yet): the station
forecourt on the right (its yellow box over the rails, white lettering and its own edge line), the hatched triangle
between the course and Sulby Glen Road and that road's give-way triangle, the tarmac strip left of the edge line from
49,650. Where the paint crosses the rails the films show the lines cut by the rails; drawn continuous.

## Governor's Bridge: the A18 give-way and the nose (T-071, 19 Dec 2026)

Two items drawn round the landmark ring rather than along the course (`markings.ring_paint`, polar points from the
ring's centre and the course's away bearing; the part on the course goes through the course's paint, the part beyond it
lies on the landmark's level pad): `governors_nose` (`kind: solid_area`, a flush white wedge, 35.2 m2) and
`governors_a18_give_way` (`kind: broken_arc`, six dashes). Each has its own switch; false = the paint as driven in
0.39.1. SEEN and ESTIMATED: `docs/windows-findings.md`, 19 Dec evening.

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
   The course's own signal stop line at 38,140 is drawn since T-061 (19 Dec; SEEN 2022 car 2,169.5 s, 2023 774.5 s,
   2025 360 2,458-2,470 s; switch `markings.parliament_stop_line_t061`): no studs or zig-zags on the course there.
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

## Wear and discolouration (T-041, 18 Dec 2026)

Chris, 17 Dec, after driving 0.36.0: "Line paintings are too perfect: we need to add some general wear and
discolouration to them." The places and shapes of the paint do not change; only its look. Switch
`config/track.yaml` `markings.worn` (false = the clean paint of 0.36.0-0.37.0).

### What the films show (SEEN, frames in `work/worn_paint_t041/`)

Read from full frames of the 2022 road-car film (April 2022, open roads, slow, dull light) and the 2023 onboard
(race week, bright sun). Both are compressed web video: chips and hairline cracks finer than about 5 cm are not
resolved, so what is read is the state of a line over metres: bright or greyed, continuous or broken, white or dirty.

| Place (station) | Kind of paint | 2022 car film | 2023 onboard (race week) |
| --- | --- | --- | --- |
| Bray Hill (760) | centre dashes, double yellows, edge line | 69.2 s: dashes crisp, yellows pale | 27.8 s: yellows faded pale cream, dashes grey and thin, the right edge line soft |
| Quarterbridge (1,950) | discs, arrows, give-way dashes, edge line | 156.1 s: not resolved (barriers, dusk) | 55.4 s: all clean and bright: repainted |
| Glen Vine (5,960) | stop line, edge line, black and white kerb | 382.4 s: stop line thin and greyed; edge line bright | |
| Crosby (7,550) | zig-zags, bus bay | 496.1 s: readable, a little greyed | |
| Kirk Michael (22,930) | double yellows, SLOW, zig-zags, kerb paint | 1327.8 s: yellows faint, dashes bright | 479.8 s: yellows, SLOW and kerb paint fresh and saturated: repainted for the races |
| Ballaugh Bridge (27,500) | centre line, edge | 1587.6 s: the centre line nearly worn away | |
| Ramsey, Parliament Square (38,150) | stop lines, box, double yellows | 2171.0 s: stop lines thin, grey and broken; yellows pale; road patched | 776.1 s: the yellow by the kerb dull |
| The Mountain (45,500; 49,700) | centre and edge lines | 2547.2, 2746.0 s: bright, continuous, crisp | 947.5 s: the same; the edge lines a little grey at their edges |
| Windy Corner (52,260) | hatching, edge lines | 2859.4 s: fresh, one diagonal thinner | 1080.0 s: fresh and bright |
| Signpost Corner (58,890) | give-way blocks, disc, arrows | 3189.0 s: freshly painted, bright, on a cracked and patched road | |

So: **the paint is not uniformly worn.** Town and village streets (Douglas, Glen Vine, Ballaugh, Ramsey) show the most
wear: lines greyed, thinned and broken, yellows bleached pale. The Mountain and the junctions the organisers repaint
(Quarterbridge, Windy, Signpost, Kirk Michael before race week) are bright and crisp. Wear is greatest where wheels
cross a marking (stop and give-way lines, the Ballaugh centre line on the bridge); centre and edge lines that wheels
rarely touch hold up best. Many lines are repainted before the races: the 2023 film shows race-week paint fresher
than the April 2022 film at Kirk Michael.

### What is drawn

- **Texture, everywhere** (`config/materials.yaml` `macro_worn` of `line_white` and `line_yellow`,
  `pipeline/texgen.py macro_paint_wear`): the paint's base map carries grime mottle (1-4 m), blotches worn thin
  towards the asphalt (5-40 cm, 10 % of the area), chips (1-3 cm), cracks through the paint, and on the yellow broad
  pale patches (bleached). 16 m tile at 2048 px (8 mm a texel), in world metres as the paint's UVs are. The paint
  comes out about 12 % darker on average (mean 0.885 of the clean map; it is not scaled back to the clean colour),
  and about 8 % of its area falls under 0.45, the part that reads as worn through the exposure (the rest still reads
  white: the paint is stored at 1.0, twice its colour). Cost: 2048 px in place of 1024, +4.2 MB a map, +8.4 MB for
  the two (2,064 to about 2,072 MB of the 3 GB budget). ESTIMATED: every size and level.
- **By stretch** (`data/paint_wear.csv`, one row per stretch, SEEN or ESTIMATED per row with film and time): a wear
  level 0-1 per stretch, drawn in `pipeline/markings.py` as vertex colour on the paint cells, scattered patch by patch
  (1.5 m) and raised where the road's wheel tracks cross the marking (the same four tracks across the width as the
  road's details map). A fully worn patch goes to 0.25 and a little warm (deep: the paint is drawn far above the exposure's white, so only marks under about 0.45 of it read as worn) (`markings.worn.dim`, `grime_rgb`). Town 0.4-0.6,
  open road 0.3, junctions repainted 0.15, the Mountain 0.15.
- Nothing is added: no triangle (the same paint faces, coloured), no new object.

### In the game

- The paint materials are on the legacy two-stage shader (`L2BUMPSPECMAPT0XT1`), never on the IBL ones
  (`docs/pbr-materials.md`). Their base map is what the game draws today, so **the texture wear is certain to show**
  (the same map, new content, same size class: 2048 px each).
- **The stretch wear is vertex colour.** The game ignored vertex colour on IBL materials until 0.37.0 (T-053), but the
  legacy two-stage shader draws it: SEEN on the moor in 0.19.2 (olive-brown patches that are vertex colour). Not yet
  seen on the paint objects themselves: ESTIMATED, likely. If it does not show, the texture wear still does.
