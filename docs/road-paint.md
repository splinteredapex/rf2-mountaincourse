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
| Give-way lines at side roads | **Rule**: every public road that joins (map). Films confirm ten of them | Two rows of 0.6 m dashes |
| Quarterbridge junction (1,925-2,016 m) | Chris's Google aerial (13 Dec 2026) and the 2023 film 53-59 s; see below | Give-way lines and triangles as at side roads |
| Deflection arrows | Films: three on the Mountain, one at Bishopscourt. **Rule**: two before each double white line of 150 m or more, both ways | 6 m |
| Speed roundels | **Rule**: where the mapped speed limit changes. None was seen in the films (too small at one frame a second) | 4.3 m by 1.6 m |
| Black and white kerbs, white kerbs | Films, nine places | 1 m blocks |
| Green cycle lane | Film: Ramsey approach | 1.5 m |
| Yellow box | Film: the Bungalow tram crossing | 10 m |
| Zebra crossings | Map | 0.5 m bars |
| Zebra crossings with zig-zags | Open-roads film: Kirk Michael, two | 0.5 m bars; eight 2 m zig-zag marks each way |
| Mini-roundabout discs | Open-roads film: Braddan (2.70 km), Signpost (58.92 km) | 3 m white disc on the centre line |

`build/lap/road_paint_items.csv` lists every arrow, roundel and give-way with its station and whether
it was seen or drawn by rule. To remove the rule-drawn ones, set `give_way_at_side_roads`,
`deflection_arrows_by_rule` or `speed_roundels` to `false`.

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
