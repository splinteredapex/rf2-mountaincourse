# Road paint review against the films (11 Dec 2026)

Chris asked for the painted lines (all colours) to mirror the real road, checked every few metres, not sampled.
Method: a continuous paint survey of the 2023 onboard (`docs/paint-survey.md`): every 20 m frame of the lap,
each seeing 40-60 m ahead, read by twelve agents (one per 5 km), 1,377 rows, placed on the lap with the
roadside survey's junction and landmark anchors (median move 12 m, max 112 m) and give-ways snapped to mapped
mouths (95 of 176). Result: `data/road_paint_survey.csv`. All of it is **seen** (2023 film); confidence per row.

## Coverage

Centre line 100 %, edge lines 99 % per side (1 % unclear), yellow lines 100 % of 10 m cells, all lap.

## What the v16p paint got wrong (lap totals)

| | v16p (film log by stretch + rules) | Survey (seen) |
| --- | --- | --- |
| Centre: lane dashes | 26.3 km | 43.9 km |
| Centre: warning dashes | 28.5 km (mostly the bend rule) | 9.3 km (many at med/low confidence) |
| Double solid white | 3.8 km | 2.6 km |
| One solid, one broken | 0.75 km (side not known, left taken) | 2.1 km (1.1 solid left, 1.0 solid right) |
| Hatched centre / ghost islands | 0.8 km | 1.2 km, plus 11 ghost islands and 5 chevron areas |
| Edge line, solid (both sides) | 33.8 km | 61.4 km |
| Edge line, broken | 0.9 km | 18.8 km (bold dashes along house fronts and across gateways) |
| Yellow lines | 1.2 km | 6.0 km double, 0.2 km single (Bray Hill, Kirk Michael, Sulby, Ramsey) |
| Black-and-white painted kerbs | 3.6 km | 9.9 km |
| Side-road give-ways | 124, all by rule | 50 give-way and 7 stop lines seen; 125 mouths "none", mostly low confidence (mouths hidden) |
| Speed roundels | 34 by rule | none on the course (30 mph signs at Union Mills 3,480 m: bare road) |
| Deflection arrows | 40 by rule | 21 seen |
| Signals / crossings | few | 14 signal stop lines, 5 zig-zag sets, 3 zebras (St Ninian's, Bray Hill, Crosby, Kirk Michael, Ramsey, Glencrutchery Road) |

The biggest visual misses: too many warning dashes (the bend rule fires on every bend; the real road mostly has
lane dashes), half the edge lines missing (the mapped-mouth mask cut them at every drive and track, while the
films show them running on), the broken edge lines and painted kerbs, and the double yellows.

## Notable places (survey stations)

- Start: start line, chevron hatching right 10-110, signal zig-zags 185-255, stop lines 205 / 394 / 958.
- Bray Hill: double yellows both sides 490-1,950. Quarterbridge and Braddan: give-ways across the course 1,971,
  2,623, 2,786; zebra 2,012.
- Union Mills to Glen Vine: ghost islands 3,470-3,560 and 4,195-4,225, bus stop bay 4,191 L, bold broken edges.
- Crosby to Greeba: double whites 5,055-5,525 (solid side changes), signals 5,892-6,471, Crosby zig-zags 7,546,
  double white 7,745-8,250.
- Ballacraine: give-way across the A3's opposing half, 12,289.
- Cronk-y-Voddy: hatched islands 17,435-17,765 with a double white between.
- Kirk Michael: zebras 22,903 and 23,423, school keep-clear 22,878, signals 23,123, double yellows, buff band
  across the road at the village gateway 23,942.
- Ballaugh Bridge: STOP line in Ballaugh Glen Road 27,515. Sulby crossroads: stop lines both side roads 30,943.
- Ramsey: green cycle lane 37,242-37,520, signal crossings 37,808-38,410, double yellows 37,810-38,560,
  Parliament Square STOP for opposing traffic 38,208. Waterworks to Gooseneck: double solid 39,795-40,090.
- Gooseneck, Ginger Hall, Sulby Bridge, Hillberry, Signpost, Governor's: black-and-white kerbs.
- Bungalow: stop line before the tram crossing 49,597. Verandah to Keppel Gate: double whites that change type
  every 30-60 m (52,470-54,890), hatching at Windy Corner 52,190-52,320.
- Signpost: mini-roundabout 58,915. Governor's: solid line across the course 59,841. Glencrutchery Road:
  SLOW in the oncoming lane 60,196, zig-zags 60,470, bus bay 60,473.

## Fixes made for v16q

`pipeline/markings.py` now reads the survey after `data/road_markings.csv`, and the survey wins where it saw
the paint (unclear rows fall back to the film log and rules):

1. Centre type as seen (lane or warning dashes, double, solid on the left or right, hatch, none); the bend rule
   only for low-confidence dash calls.
2. Edge lines and yellows as seen; a seen edge line runs past drives and tracks and stops only at public roads;
   broken edge lines (diagram 1010) run across mouths and laybys.
3. Painted kerbs from the survey (9.9 km).
4. Give-ways: the rule stays at public-road mouths (most mouths are hidden from the course), but a mouth seen
   with no line (med/high) loses it, a seen give-way where the map has no road gets one, a seen stop line is
   drawn as one solid line.
5. Seen items: deflection and lane arrows, signal stop lines (on the lane they stop, opposing ones too),
   give-way and stop lines across the course, zig-zags, zebras, yellow boxes, bus stop bays with BUS STOP,
   lane words (SLOW, STOP), the green cycle lane, the buff band (new `line_buff` material).
6. Rules switched off where the survey disproves them: speed roundels (`speed_roundels: false`), rule
   deflection arrows, rule roundabout give-ways.
7. Each build reports where its paint came from: `centre_from_survey_pct`, `edge_from_survey_pct`,
   `side_road_give_ways_seen`.

Pilot check (2.8-7.8 km): centre 99.6 % from the survey, edges 94.8 %; solid edge 1.82 km and broken 1.91 km
against 1.9 and 1.9 km surveyed; 13,557 paint triangles (in line with v16p).

## Still open

- Dash type at distance: lane vs warning dashes is medium or low confidence on 40 % of the warning rows. A
  second pass on the Harrison 2025 film where the 2023 call is low would settle it.
- Side-road give-ways: 100 of the 125 "none" rows are low confidence; the rule stays there.
- Not drawn yet: words on side roads (on the side-road mesh), cat's eyes, worn or patched paint, KEEP CLEAR and
  SCHOOL KEEP CLEAR lettering, the cycle symbol, temporary race spray marks (yellow crosses on the Mountain).
- Placement is about +/- 10-20 m (anchors); a give-way or stop line can sit a few metres off its mouth where it
  did not snap.
