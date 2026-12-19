# The Quarterbridge pub (14 Dec 2026)

Chris: "The Quarterbridge is a really iconic building but I don't think we've nailed the modelling of it." An
independent review of the 0.30.0 model, what the building is, and the rebuild (`scenery.quarterbridge_v2`, default
on; `pipeline/quarterbridge.py`; config in `config/landmarks.yaml`, the second "Quarterbridge pub" entry).

Where: the outside of the Quarterbridge right-hander, lap 1,940-1,970 m, on the left. Riders coming down
Quarterbridge Road face its **east end** across the junction; the long **north front** faces Peel Road and New
Castletown Road and is seen side-on through the corner.

## Sources

Photographs are used for shape, size and colour only (none copied into the repository).

| Source | Date | What it shows |
| --- | --- | --- |
| 2023 onboard (`work/video_2023`), 53.5-58.0 s | June 2023 | the east end from the approach (55.0-56.8 s), the north-east corner, the wing's roof beyond |
| 2025 onboard (`work/video_harrison`), 49.0-50.5 s | 2025 | the cream hipped east end, low detail |
| Geograph 5734331, Ian S, CC BY-SA 2.0 | 31 Mar 2018 | the whole north front and the wing, square on |
| Geograph 2389995, David Dixon, CC BY-SA 2.0 | 2 May 2011 | the wing close up: cornice brackets, round-headed sashes, pilasters, string course |
| Geograph 2389987, David Dixon, CC BY-SA 2.0 | 27 Apr 2011 | the wing's west side, its QB sign, the rear behind it |
| Geograph 1883807, Chris Gunns, CC BY-SA 2.0 | 13 Apr 2010 | the pub across the junction from a bus |
| CAMRA WhatPub IOM/48 (text) | updated 3 Jul 2023 | flooded late 2015, reopened for the 2016 TT with the exterior "fully repainted"; closed 30 Jun 2020, "future uncertain" |
| Manx Radio (text) | 27 May 2016; 10 Sep 2026 | reopened after the flood; 2026: government-owned since 2007, closed since Covid, work planned to improve its condition, then a commercial lease |
| Wikipedia, "Quarter Bridge" (text) | | the earlier Union Hotel burnt in 1830 and was replaced by the present building; 2008 road scheme proposed its demolition (not carried out) |
| Map (Overture/OSM footprint "The Quarterbridge") | | 241 m2; its north-west corner is the canted bay |

The modern look (2016-2026) is the 2016 repaint: cream render, navy trim. The building still stands, closed and
unrestored; the 2023 film shows the same cream with the brewery lettering, so that look is modelled.

## What the building is

| Part | Fact | Seen or estimated |
| --- | --- | --- |
| Plan | Three parts: a two-storey main block along the front, a taller wing at the west end whose whole front is one canted bay, and a flat-roofed rear along the south side | SEEN (photographs 2011, 2018; film 56.3 s); the footprint fits: the bay is its north-west corner, the rear its south strip |
| Main block | Two storeys, about 11 x 8.3 m, hipped slate roof, no stack on its ridge; the two-storey east end is about 0.58 of the east side's width (the rest is the lower rear) | SEEN; sizes ESTIMATED (eaves 6.0 m, pitch 32) |
| East end | Blank cream wall, thin dark gutter, OKELL'S (0.34 of the wall's width) over FINE ALES (0.20) in dark serif capitals, centred 0.56 from its south end, a small dark fitting to the left | SEEN film 55.8-56.8 s; real branding, allowed (Chris, 13 Dec) |
| North front | Three 6-over-6 sashes, white frames, navy sills; THE QUARTERBRIDGE in black Roman capitals over a door at the east end; a flat-roofed bar front with a wide four-light window under a dark canopy, a navy-topped ledge under it; a small side door by the wing; two black gooseneck lamps | SEEN photograph 2018; positions scaled off it |
| Yard | Low rendered wall with navy coping and white picket railings, gate piers, at the north-east corner | SEEN 2018; extent ESTIMATED |
| Wing | The canted bay (face 2.7 m with two lights, one on each splay) the full height; tall square-headed sashes between pilasters below; round-headed sashes in white moulded surrounds above; a navy string course level with the main eaves; bracketed eaves cornice; hipped slate roof with red ridge and hip tiles; a rendered stack on its east side; QB in black on its west side | SEEN 2011, 2018 (QB was a red panel in 2011, black letters in 2018); eaves 8.8 m ESTIMATED (3 m over the main eaves in the 2018 photograph) |
| Rear | Flat roof, about one tall storey, dark fascia, dark-framed glazing on its east face; a tall rendered stack against the main block's south wall | SEEN film 56.3 s; height 4.6 m ESTIMATED |
| Colours | Cream render (the film's warm off-white in sun), navy plinth, sills, gutters, string course and coping; white frames; grey slate | SEEN; 2010-11 pink-cream with red trim (before the 2016 repaint) |

## Review of the 0.30.0 model (renders from 1,880-1,965 m and the 2018 photograph's viewpoint)

1. **One block on the whole footprint.** The 241 m2 footprint was drawn as one two-storey hipped block 14 m deep, so
   the east end the riders face is 14 m of two-storey wall; the film shows 8-9 m of two-storey wall and a lower
   flat-roofed block to its left.
2. **The wing was an octagonal turret** (r 3.2 m, 7.3 m, a pyramid roof) set into the front, not the taller block
   with a three-sided canted bay, bracketed cornice and hipped roof; its windows were square sashes all round.
3. **Too low.** The turret's top stood 1.1 m over the main eaves (7.3 against 6.2 m); the photographs put them about 3 m over, with its
   roof the highest thing on the junction.
4. **Chimney in the wrong place.** One stack with pots in the middle of the main ridge; the main ridge has none. The
   stacks are a tall one at the back (south) of the east end, which the film shows left of the lettering, and one
   on the wing.
5. **Windows on the wrong walls.** The south wall, seen at a grazing angle from 1,950 m, had a row of sashes; it is
   hidden by the rear block. The wing's ground floor had small sashes; it has tall ones between pilasters.
6. **Lettering too big.** OKELL'S was 0.34 of the 14 m wall (4.8 m), so 70 % too wide against the film.
7. **The front read as a navy band and a black canopy:** a navy band across the front at 3 m that the photographs
   do not show (the navy is the plinth, sills, gutter and the wing's string course), no bar-front projection, no
   yard wall, railings, lamps or ledge.
8. **No red ridge tiles, no cornice brackets, no round-headed windows, no QB.**

What was right: the cream colour (since 0.28), the blank east end, the hipped roofs, the name and the brewery
lettering as images, the 340-degree front.

## The rebuild

`pipeline/quarterbridge.py` draws the three parts on a frame set by the front's bearing and the footprint's extent
(every number in `model_opts`, so a photograph can correct it). It keeps the map's position and the building's
place in the film; nothing at the road (paint, surface, line, roundabout) changes. `quarterbridge_v2: false` gives the
0.32 model.

- The rear follows the footprint's south strip (its east face 4.3 m, about half the two-storey east end, as in the film).
- Cost (section 1.60-2.40 km, `tools/view_budget.py --step 50`, switch on against off): worst view 505,922 ->
  506,627 triangles (+705), objects 261 -> 261; the whole section +705 triangles. No new materials or textures
  (atlas looks and the existing qb_* lettering images), so no texture-step change.
- Renders (offline, `--draw reach`, same stations, switch off and on) were compared with the 2023 film frames 55.8 and
  56.3 s and the 2018 photograph's viewpoint (`tools/render_offline.py --cam-at --look-at --lens`, added for this).

## Open

- A photograph of the east end and the south side close up (the film is the only source for the rear and the tall
  stack): Chris's Street View if he has one.
- The state after 2020: if the 2026 works repaint or strip the OKELL'S lettering, change `east_texts`.
- The wing's ground floor seems to sit lower than the main front (the ground falls to the river): `wing.ground_drop_m`.
