# Ballacraine: junction plan (T-009)

**Record, 17 Dec 2026.** A four-way signalled crossroads at 12,255 m (map station of the A1/A3 node). The course comes
in on the A1 Peel Road from Douglas and turns right onto the A3 to Kirk Michael. Straight on is the A1 to St John's,
left is the A3 Curragh Road; a short link from the St John's arm to the A3 runs in front of the former hotel.
Data: `data/junction_layouts.yaml`. Method: `docs/junction-layouts.md`. Place page: `docs/landmarks/ballacraine.md`.

![Plan](ballacraine-plan.png)

Plan drawing from the build (north up, metres from the A1/A3 node; dark grey the course, light grey the pad, orange
the corner fillets, red the signal poles). Lines from OpenStreetMap, (c) OpenStreetMap contributors, ODbL.

Sources: SEEN = 2022 car film 754-759 s, 2023 onboard 246-251 s (looked at, not copied), photos in the reference pack
(2011 "Former Ballacraine Hotel", 2011 "Ballacraine, TT Course", 2011 "A3 approaching junction with the A1",
2023-08-15 "A3 at Ballacraine"). MAP = OpenStreetMap extract of 17 Dec 2026 (positions by volunteers, not checked
against a film). ESTIMATED = rule or judgement.

## Arms

Levels are metres above the section's datum, from the section build (`build/balla2/junction_layouts.csv`).

| Arm | Width | Modelled | Level at the course edge | At 60 m | Steepest | Stop line | Footways | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| St Johns Main Road (A1 west) | 7.0 m ESTIMATED (two lanes SEEN 2022 757.1 s) | 295 m | 48.76 | 48.22 (0.54 m down) | 1.5 % (ESTIMATED: films show no fall; the ground model falls 3-4 %) | 38.5 m out, eastbound half (MAP signal at 37 m; ESTIMATED 1.5 m before it) | both sides 1.8 m (MAP; widths ESTIMATED) | line MAP |
| Curragh Road (A3 south) | 6.8 m ESTIMATED (two lanes, centre line SEEN photo 2011) | 290 m | 48.66 | 47.40 (1.26 m down) | 3.5 % (SEEN photo 2011: a gentle climb to the junction) | 18.5 m out, northbound half (MAP signal at 16.6 m) | west side 1.8 m (MAP); east side not drawn | line MAP |
| Link in front of the former hotel | 6.0 m ESTIMATED | 20 m | 49.08 | level | 0 % (SEEN 2022 757.8 s: one level sheet) | none | none | MAP way 1167584109 |
| Peel Road (A1, the course in) and A3 north (the course out) | the course | | | | | course stop line moved to 12,228 m (below) | the course's own | the course |

0.36.0 for comparison: the map ribbons fell 1.8 to 2.1 m within 10 to 50 m on the St John's arm and 2.8 m within
20 m on Curragh Road (7.4 m by 150 m), as the ground model does.

## Corners, areas, furniture

| Item | Value | Source |
| --- | --- | --- |
| Corner Peel Road / Curragh Road | kerb radius 10 m | SEEN 2022 755.5-756.2 s, a wide curving kerb on the left; radius ESTIMATED |
| Corner Curragh Road / St John's | 5 m | MAP footway corner by the stone house; radius ESTIMATED |
| Corner link / A3 north | 6 m | SEEN photo 2023-08-15, the forecourt edge sweeps into the A3; radius ESTIMATED |
| Traffic triangle between St John's arm, link and A3 | tarmac, no island | SEEN 2022 757.1-757.8 s |
| Hotel forecourt | tarmac at road level to the hotel's front, white edge line along its front | SEEN photo 2011; depth ESTIMATED |
| Bollards | five on the hotel's corner, 1.0 m, black with a white band | MAP nodes; look ESTIMATED |
| Signals | 8 poles, 11 heads: the course's primary at 12,230 L, heads at 12,259 R and 12,284 R, the cottage pole at 12,205 R (far side for St John's), primaries on the St John's and Curragh arms, the stone-house corner pole (3 heads), the hotel corner pole | each pole's `why` in the data; 4 SEEN, 2 MAP, 2 ESTIMATED; faces partly ESTIMATED |
| Markings | stop lines on both side arms (300 mm, approach half), centre lines in warning then lane modules, forecourt edge line, no box, no give-way lines | SEEN crossing unmarked 2022 755.5-758.1 s; centre dashes SEEN photos; sizes ESTIMATED (TSRGD) |

## Paint on the course changed here

- The course's signal stop line moved from 12,213-12,219 m to 12,228-12,234 m: the 2022 frame at 755.17 s, matched
  to the build at 12,219 m by the former hotel's size, shows the line 9 to 10 m ahead; the mapped signal stands at
  12,231 m.
- The rule give-way line across the Curragh Road mouth (12,262 m) is gone: the junction is signalled.

Reasons in `docs/windows-findings.md`, 17 Dec, Ballacraine.

## Open

- Chris's drive (T-009 acceptance 6).
- Stop-line positions on the side arms and the arms' grades are ESTIMATED (no film looks down them far enough).
- Race-day yellow barriers across the St John's and Curragh mouths (`config/dressing.yaml`, SEEN 2023) still stand,
  as Chris's 15 Dec decision keeps barriers with race-day life off. They hide much of the open junction from the
  approach: a card for Chris.
- The former hotel renders lilac (the map's building colour) where the films show white (objects lane).
- The hotel's planters are not modelled; the east footway on Curragh Road beyond the corner is not drawn.
