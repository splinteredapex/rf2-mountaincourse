# 0.40.4: fix-only rebuild of 0.40.3 (walls and buildings at the pavement, St Ninian's school, the Gooseneck's ground, two cuttings)

Built 19 Dec 2026 (07:01 to 08:00) from `staging-0.40` at `57af91c`. **Not exported, not installed:** ModDev still
holds 0.39.1. Nothing here has been seen in the game. It is 0.40.3 (`docs/changes/CHANGES_v0.40.3.md`; 0.40.0's notes
hold Chris's 33 points) plus the fixes below, each behind its own switch. The road, its paint and the collision
settings are unchanged.

## What changed since 0.40.3

- **Walls the films show at the pavement** (T-090): at five places a mapped service way or track opened a 7 m mouth
  5-10 m away from the opening the films show, so the film's wall stopped short and the nearest wall stood 6-8 m back.
  Five mouths are trimmed to the films' openings and two dropped: Glen Helen car park (15,450 / 15,461 R), Laurel
  Bank's track (13,764 R), the 11th Milestone farm (17,757 L), the lane on the Ballaugh approach (24,621 L), Ramsey's
  side street (38,833 / 38,847 R). Switch `scenery.walls_at_pavement_t090` (false = the map's mouths, as 0.40.3).
- **Inside the Gooseneck, 40,800-43,100 m** ("Inside of gooseneck landscape"; T-064): the rough grazing below the moor
  line was drawn lawn green, like a park. MEASURED (Sentinel-2) and SEEN (2023 onboard 866.7 s): straw grazing with
  gorse, the moor's colour. It is now drawn as moor grass on the same grass surface; the pasture across the road stays
  green. Switch `rough_grazing` in `config/materials.yaml` (false = 0.40.3).
- **Kate's Cottage cutting, 53,640-53,790 L** (T-013): a sheer grey rock band with a ruled top is now a heather and
  grass slope with rock in outcrops, as the films show (2023 onboard 1105.8-1107.4 s). The rule applies to every
  Mountain rock cutting. ESTIMATED: the share of rock (35 %) and the outcrops' sizes. Switch `scenery.cutting_outcrops`
  (false = 0.40.3).
- **Laurel Bank, 13,700-13,760 L** (T-013): the 1.8 m bank is the steep 4 m mossy rock face of the films (2022 car film
  837.5-839.3 s). Its foot has not moved. ESTIMATED: 4.0 m +-1 m. Switch `scenery.laurel_bank_face` (false = 0.40.3).
- **Buildings at the pavement** (T-100): Glen Vine's grey two-storey terrace after the blue shop (6,578-6,596 L) and
  the cream two-storey building at Parliament Square's corner (38,217-38,238 L) stood 3-10 m back behind grass; both
  now stand on the pavement, squared to the road (SEEN 2023 onboard 150.1 s and 778.6 s, 2022 car film, Harrison).
  ESTIMATED: the ends (+-3 m), 2.0 m from the road's edge. Switch `scenery.fronts_at_pavement_t100` (false = 0.40.3).
- **Gateposts the films name are back** (found in the checks of 0.40.3): the final check on piers had taken out 21
  gateposts and pillars that stand at a hedge or alone because a film shows them so. A pier a film names is now
  spared. Switch `scenery.piers_gates.final_check_spares_film` (false = pruned, as 0.40.3).
- **St Ninian's school, 400-470 m, left** ("St Ninian's school building needs making more realistic"; T-044): two
  tall storeys of big white windows in regular bays, blue downpipes and fascia, a hipped slate roof and the entrance
  gable facing the crossroads, on the map's outline (was a three-storey buff box with small windows). SEEN 2022 car
  film 39.8-49.1 s, 2023 onboard 21.8-23.2 s, Harrison 24.9-26.2 s. 2,890 triangles fewer. Switch
  `scenery.st_ninians_r2` (false = 0.40.3).
- **Hedges on side-road tarmac** (T-099): at four places the films show no opening where the map has a way leaving
  the course, and its ribbon ran under the hedge: Barrule Park's north arm in Ramsey (38,914 R), tracks at 7,937 L and
  25,300 R, a service way at 56,438 L. Those ways are dropped; the hedge runs on. Switch `scenery.hedge_mouths_t099`
  (false = 0.40.3).

## Checks

All run on the lap; logs `out/logs/build_v0.40.4/`. Tests: 736 passed at the build's commit. The table is
`tools/build_compare.py` (new with this build, T-096): every total beside 0.40.3's, the wrong moves marked.

| Check | Before | This build | Change | |
| --- | ---: | ---: | ---: | --- |
| worst view, triangles (full detail) | 1,018,963 | 1,016,347 | -2,616 |  |
| worst view, objects (full detail) | 726 | 726 | = |  |
| worst view, at station (m) | 2,250 | 2,250 | = |  |
| textures, MB | 2,090.30 | 2,090.30 | = |  |
| textures, DDS files | 651 | 651 | = |  |
| scenery objects | 12,454 | 12,442 | -12 |  |
| collision, triangles | 220,528 | 219,842 | -686 |  |
| collision, objects | 595 | 595 | = |  |
| collision, objects without an outline | 0 | 0 | = |  |
| AI lap (s) | 1,126.80 | 1,126.80 | = |  |
| edges on tarmac, objects | 113 | 107 | -6 |  |
| junction pieces proud of the road, objects | 4 | 4 | = |  |
| speed signs | 54 | 54 | = |  |
| speed-sign pairs | 24 | 24 | = |  |
| single speed signs (faults) | 0 | 0 | = |  |
| speed-sign pairs not level (over 0.05 m) | 1 | 1 | = |  |
| piers | 264 | 283 | +19 |  |
| piers not joined to a wall | 1 | 1 | = |  |
| film piers | 0 | 21 | +21 |  |
| gates | 54 | 54 | = |  |
| marker posts, left | 23 | 23 | = |  |
| marker posts, right | 184 | 184 | = |  |
| fence doubles, left (m) | 148 | 148 | = |  |
| fence doubles, right (m) | 114 | 114 | = |  |
| fence open gaps, left (m) | 108 | 108 | = |  |
| fence open gaps, right (m) | 136 | 136 | = |  |
| film check, agreement (%) | 97.20 | 97.25 | +0.05 |  |
| film check, station-sides that left 'agree' | 2 | 0 | -2 |  |
| film check, station-sides fixed | 0 | 6 | +6 |  |
| film check, height misses | 13 | 14 | +1 | **rose** |
| film check, runs of 30 m not agreeing | 21 | 21 | = |  |
| pop-in, nearest switch-in seen (m) | 150 | 150 | = |  |
| pop-in, triangles switching in (p95) | 1,732 | 1,732 | = |  |
| leaf overdraw at 2,000 m (screens) | 10.25 | 10.25 | = |  |
| leaf overdraw at 2,250 m (screens) | 9.95 | 9.95 | = |  |
| leaf overdraw at 13,500 m (screens) | 14.50 | 14.50 | = |  |
| leaf overdraw at 13,850 m (screens) | 12.97 | 12.97 | = |  |
| leaf overdraw at 59,700 m (screens) | 17.52 | 17.52 | = |  |

Marked lines, each looked at:

- **Height misses 13 -> 14:** the new row is Laurel Bank's own (13,750 L: wants 4.0 m, built 3.4 m; it was 1.8 m).
  One old miss went (51,430 L, a Mountain bank).
- **New on the tarmac, 15,459 R** (`Walls_061`, 49 vertices): the Glen Helen car park wall now runs to the entry the
  films show (T-090) and its end stands on the mapped mouth's tarmac. In the render the wall ends at the entry beside
  the phone box. To trim with the mouth (T-090).
- **On the tarmac, 38,070-38,237 L** (`Buildings_153`, 52 -> 112 vertices): Parliament Square's cream corner building
  now stands at the pavement (T-100), over the side street's pad behind it. Not on the course; seen from the road it
  stands behind the barrier line. T-100.

Proved on the lap:

- **Piers:** 283 (0.40.2: 286, 0.40.3: 264), 21 that a film names, 1 alone. The final check kept 186, spared 21, took
  out 1 (38,859 L, as meant). **19,995 L still stands alone, and `piers_final_check.csv` does not list it:** it is not
  a pier of the piers-and-gates rule at all (`Walls_079_bld_stone`), so another maker draws it. T-094.
- **Leaf cost** at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m: 10.25 / 9.95 / 14.50 / 12.97 / 17.52, as 0.40.3.
- **Film check:** 97.20 -> 97.25 %, 6 cells fixed, 0 lost. Of T-090's and T-100's seven cells, four now agree
  (15,460 R wall at 1.0 m; 38,830 R; 6,570 L and 38,220 L buildings at 2.0 and 1.7 m). **Three still read far:**
  13,760 R (wall at 7.5 m), 17,750 L (wall at 6.4 m; the barn's gable is at 0.9 m), 24,610 L (wall at 6.1 m behind a
  hedge at the edge). The section builds had shown them fixed: T-090 stays open for these.
- **Hedges on tarmac:** 15 -> 11 objects; 38,921 R, 7,940 L, 25,303 R and 56,392 L are gone (T-099).
- **Collision:** 219,842 triangles, 595 objects, 0 without an outline (Laurel Bank's 4 m face and Kate's included).
- **Film coverage of the edges:** left 82.2 % film, 11.5 % film says open, 3.3 % map; right 78.4 %, 17.1 %, 2.8 %;
  no bare run over 100 m on either side.

SEEN in lap renders (`work/review_v0.40.0/p4/`, private): the Gooseneck's inside in the moor's straw colour with no
step against the fields (41,000); Laurel Bank's tall mossy rock face (13,720); the wall running to Glen Helen's car
park entry (15,440); St Ninian's two storeys of big windows behind its wall and blue rails, the brick mauve-brown
(430); Parliament Square's corner building behind the barrier line with a green strip at its foot where the films
have pavement (38,200); Kate's cutting as a heather slope, its outcrop a flat grey slab (53,720).

## Known faults

As 0.40.3's list. Three of T-090's walls are still 6-7 m back on the lap (13,760 R, 17,750 L, 24,610 L). The pier at
19,995 L. St Ninian's brick reads mauve, not the films' brown. Green strips where the films have pavement (Chris,
19 Dec; T-011), Parliament Square's corner among them. Kate's outcrops read as flat slabs with level tops; Laurel Bank's face lacks the film's pale rock
patches and stops at 13,760 where the film's runs on to about 13,790.

## To check in the game

As 0.40.3's list of sixteen, and:
17. The Gooseneck to Guthrie's: the ground inside the bend straw-olive under the gorse, no colour step against the
    fields or the far land.
18. Kate's Cottage (53.7 km, left) and Laurel Bank (13.7 km, left): do the faces read as the places? Anything nearer
    the road than before?
19. Glen Helen car park entry (15.46 km, right) and Ramsey (38.83 km, right): the wall running to the entry.
20. St Ninian's school (0.4 km, left): does it read as the school? The brick's colour (the films: brown, tan in sun).
21. Glen Vine's terrace after the blue shop (6.58 km, left) and the cream building at Parliament Square's corner
    (38.22 km, left): on the pavement now.
