# Accuracy pass, sector 4: Ramsey to the Grandstand (38.5 km to the end of the lap)

12 Dec 2026. Build compared: `build/lap` v16r (before) and a temporary test section `s4` (38.30-60.75 km, built in
the worktree from this branch after merging `grip-and-events`, not committed). The start straight was also checked in
a full lap build of this branch, because the pit wall is only drawn on a closed lap. Films: the 2023 onboard
(`work/video_2023`, one frame every 20 m, `s_NNNNN.jpg`) first, the 2025 onboard second. Chris has not driven this
sector in a recent build, so the films are the only check here.

**Seen** = read from a film frame or measured from the built meshes. **Estimated** = everything else; marked where it
matters.

## Result

| | Before (v16r) | After (this branch) |
| --- | ---: | ---: |
| Places compared (every 200 m and each named place) | 149 | 149 |
| Mean score (0-3) | 1.63 | 2.24 |
| Places at 3 | 4 | 37 |
| Places at 2 | 92 | 111 |
| Places at 1 | 47 | 1 |
| Places at 0 | 6 | 0 |
| `accuracy_check` edges agree, this sector (4,419 station-sides) | 95.0 % | 97.3 % |
| wrong / missing / far / extra | 52 / 75 / 9 / 86 | 15 / 32 / 7 / 64 |
| Runs of 30 m or more not agreeing | 31 (1,470 m) | 12 (510 m) |
| Film buildings present (97) | 87.6 % | 90.7 % |
| Scenery objects / faces (s4 section) | 2,190 / 1,305,951 | 2,160 / 1,310,994 |

The `accuracy_check` figures use the checker and the survey as they stand on this branch (merged with
`grip-and-events`), on two full lap builds: v16r and a lap built from this branch (the s4 test section alone reads
96.2 %, because a section has no pit wall and so no boards on it). Whole lap: 91.3 % before, 96.3 % on this branch,
most of that from the other sectors' merged work. With the checker as it was when the pass began (commit c8afc22) v16r read 83.2 % for this sector:
most of that difference was the checker, not the course (see "Checker").

Score: 3 = the film and the render show the same thing on both sides; 2 = right kinds of thing, wrong in a detail
(height, length, colour, how busy); 1 = one side clearly wrong; 0 = something there that would stop a regular in his
tracks. The scores are mine, from the image pairs in `out/renders/accuracy_s4/` (main tree, not committed):
`beforeF_NNNNN.png` (v16r), `afterG_NNNNN.png` (this branch), `lapF_60600.png` and `lapF_60700.png` (lap build of this
branch), and the sheets `cmpG_NNNNN.jpg` (film | before | after, four places a sheet). All were rendered with the
corrected offline renderer (detail map read as data); the first set, rendered 58 % too dark, is `before_`/`after_`
and was not used for the scores. No colour was changed because of the dark renders.

## What was wrong, and what was done

Ranked by how much of the sector it changed.

1. **The Mountain's banks were green walls.** Every film `sod_bank` on the open Mountain was drawn as the lowland
   bank: a sheer slab 1.8 m high with a flat top, standing in front of the hillside (41.3-47.0 km, 51.0-55.0 km, left).
   The films show the foot of the hill cut back for the road: a grass face at about 37 degrees, 1 to 2 m high, running
   back into the slope (frames s_43000, s_44600, s_51200). New `scenery._cut_slope`, switched on for the Mountain
   (41.0-55.4 km) by `cut_slope_banks` in `config/scenery_style.yaml`. 9.3 km of bank, 7.3 km of it tied into the
   terrain. Gorse, bracken and heather clumps follow the plant the film row names. Seen: that it is a slope into the
   hill, the plant. Estimated: the angle, each clump.
2. **Culverts drawn as bridges.** Eight mapped "bridges" between 42.4 and 48.8 km had 1 m stone parapets, piers with
   white caps, and banners. The films show no stone at any of them (s_42400, s_42980, s_43060, s_43600, s_45600,
   s_48820). `landmarks._map_bridges` now asks the film survey: no roadside wall on or within 20 m of a bridge side
   means no parapet there (16 sides in this sector). General: it judges every mapped bridge on the lap (19 sides).
3. **A verge across the road at Ramsey Hairpin.** The lower leg's 32 m ground strip ran uphill across the upper leg:
   faces 2 to 3.5 m above the tarmac over 39,380-39,450 m, drawn and solid. In v16r (track_s08). `build_track` now
   gives each leg half the ground between them wherever the road runs back on itself (also Quarterbridge, the
   Gooseneck, Governor's Bridge). I first scored 39,400 m as a camera artefact; it was not. The game must confirm the
   hairpin exit is clear.
4. **The start straight had no race boards on the pit side.** The right-hand boards came back with sector 1's fix
   (merged). The left was still bare: the pit strip's own side refused every film barrier row. The film has boards the
   whole length of the pit wall (s_60680 to s_60740). `dressing.survey_barriers` now stands film boards against the pit
   wall between its ends (`grandstand.pit_wall.boards` in `config/track.yaml`). Checked in a lap build: boards left
   from 60,620 m to 42 m past the line, right from 60,637 m. Pit entry and exit are outside the wall and stay clear;
   the game must confirm.
5. **Keppel Gate approach (53.6 km).** A 6.4 m flat-roofed block and a 5 m sheer face at the kerb. The film has a small
   stone shelter with a slate pyramid roof and a heather cutting with rock at its foot (s_53580, s_53640). The shelter
   is styled on its map footprint; the rock cutting is a cut slope with rock in its lower half.
6. **The Verandah's retaining wall had 250 m of gaps** (right, 47.5-48.2 km; film: one continuous 1 m slate wall,
   s_47800-s_48000). A mapped wire fence 3-8 m back was blocking the film wall at the roadside; it no longer does.
7. **Hillberry (57.76 km).** A two-storey stone house at the left kerb where the film has a 1 m parapet wall, verge and
   trees. The map building is kept, low and dark, behind the wall. The grandstand stays at its map point (57,782 m): the
   film runs 70 to 90 m late there, so its station was not used.
8. **Wire fences on stone walls.** Any survey note with "on top" gave the wall a wire fence. Tower Bends right
   (40.4-40.7 km) has a hedge on the wall in the film; now drawn (590 m with the merged rule). Plain walls lose the
   fence (41.2 km).
9. **Marshals' shelters and huts** styled from the film on their map footprints (George's Folly, Duke's, Windy Corner,
   Keppel Gate), and three cabins the film shows where the map has nothing (42.11 km right, 43.69 km left, 47.92 km
   left). Estimated: sizes; the scaffold under the Guthrie's cabin is not modelled. After the merge the film-buildings
   pass added a second, two-storey house beside each of them; `_film_buildings` now leaves a place alone when
   `config/landmarks.yaml` already has a building there.
10. **Mountain Mile crowd** thinned from 2 to 0.5 people per 10 m (both films: nobody but marshals, 43.4-45.6 km).
11. **Things from older sources the 2023 film does not show**, removed from `data/roadside_reference.csv`: white
    railings both sides at 43.4-43.6 km and at Bedstead (59.15-59.22 km), and a 2 m green cabinet 2 m from the edge at
    42.8 km.

## The film survey is not where the map is

The survey's stations were pinned at named junctions and drift between them. On the Mountain, where there are no
junctions, the drift is large. Checked against things the map places exactly (memorials, huts, bridges, junction
mouths), map station minus survey station:

| Stretch | Shift | Basis |
| --- | ---: | --- |
| Ramsey, 38.5-39.2 km | +4 m | Four junction mouths |
| Guthrie's, 43.0-43.8 km | -107 to -129 m | Memorial (high), the armco on two bridges, a third bridge |
| Mountain Mile to Black Hut, 45.5-47.0 km | +22 to +45 m | Two bridges, George's Folly, Black Hut |
| Verandah to Bungalow, 48.8-49.7 km | +35 to +4 m | Graham Memorial, the footbridge |
| Brandywell to Windy Corner, 50.6-52.2 km | +5 to +18 m | Junction, two shelters |
| Keppel Gate, 53.6-54.3 km | +58 to +22 m | Shelter, car park |
| Kate's to Brandish, 54.6-57.4 km | +9 to -14 m | Cottage, Creg-ny-Baa, two mouths |
| Hillberry, 57.8 km | -98 m | Ballacottier Road mouth |
| Signpost to the Grandstand | +2 to +8 m | Five mouths |

All 33 anchors, with video time, basis and confidence, are in `data/survey_station_fixes_s4.csv`. **They are recorded,
not applied**: the main session is merging the two sectors' re-registration tools into one, and the columns map onto
`data/film_anchors.csv` (film, video_s, map station, evidence). Two effects to expect when they are applied:

- The film's white armco on the Mountain culverts (survey rows at 43,099 and 43,158 m and others) will land on the
  mapped bridges. Today it is drawn up to 129 m late, and the bridges themselves are bare verge.
- The film frames (`s_NNNNN.jpg`) are indexed by a different mapping from the survey rows. At the Bungalow the frame
  under the footbridge is s_49680; the survey row has the bridge at 49,743 m and the map at 49,747 m. So a frame and a
  render at the same station can be 50 m apart on the Mountain. Scores here allow for it; named places were checked
  against the nearest frames either side.

## Checker (`tools/accuracy_check.py`)

All lap-wide, so earlier numbers do not compare. These were merged with sector 1's and sector 3's changes:

- Film rows are ranked as the generator ranks them (2023 high, 2023 medium, 2025 high, 2025 medium, 2023 low). Before,
  the last row read won, so a low-confidence "open" could overrule a high-confidence wall.
- A film bank or rock agrees where the ground itself rises 0.6 m or more within 8 m of the edge (read from the verge
  and terrain meshes). On the Mountain the bank is the hillside.
- `armco` is a rail, and the `metal` material railings are drawn in reads as a fence, not a wall.
- A film building row may sit 30 m along the road from the built footprint (the film sees a building ahead).
- It also reads section builds.

It still reads only the map's buildings and the edge meshes: a cabin or shelter placed by `config/landmarks.yaml` away
from its film row (Keppel Gate shelter, 58 m) counts as missing.

`tools/render_offline.py`: a section build's far terrain is one object of 80,000 vertices, and the 200-vertex sample
that decides whether an object is near the camera could miss. The hill behind Windy Corner disappeared from three
renders while the mesh was complete. Large objects are now sampled 8,000 times.

## Places, before and after

| Station (m) | Place | Before | Before: why | After | After: why |
| ---: | --- | :-: | --- | :-: | --- |
| 38,560 | May Hill | 1 | plain red sheeted wall L and a dark stone block at the kerb; film: open L with white villas set back, railings and park R | 2 | the red sheeted run L is the film's red Honda banner barrier (from 38,558 m, 789.6 s); pale fence before it not drawn; wall R lower |
| 38,600 |  | 2 | high wall with fence R as film; houses grey where film has white render | 2 | unchanged |
| 38,800 | Cruickshank's | 1 | film: white 3-4 storey bay-windowed terraces both sides behind low rendered walls; build: stone-coloured blocks, brick house L | 2 | walls both sides and a tall terrace R as film; L terraces still stand too far back; colour needs the game |
| 39,000 | Whitegates | 2 | clipped hedges and bungalows present; brown timber fence L not in film | 2 | unchanged |
| 39,200 |  | 1 | film: red and blue banners on a bank L, tall hedge R; build: bare wooded bank L, stone wall R | 2 | banner board on the bank L, hedge on the wall R |
| 39,270 | Stella Maris | 2 | wooded, red boards ahead as film | 2 | unchanged |
| 39,310 | Ramsey Hairpin approach | 2 | trees, boards R; name board; right idea | 2 | boards R at the hairpin approach as film (merged dressing fix); blue post L |
| 39,370 | Ramsey Hairpin | 1 | a dark turf slab rises across the road ahead (the lower leg's verge crossing the upper leg, solid) | 2 | slab gone: the lower leg's verge no longer crosses the upper leg |
| 39,400 |  | 0 | turf slab across the left half of the view, 2-3.5 m over the tarmac and solid: the lower leg's verge strip crossing the upper leg | 2 | slab gone; trees and boards R as film |
| 39,600 |  | 2 | dark hedge bank R, trees L as film; bank flat-topped | 2 | unchanged |
| 39,800 |  | 2 | wooded both sides as film | 2 | unchanged |
| 39,960 | Waterworks | 2 | bank R, trees L; chevrons | 2 | unchanged |
| 40,000 |  | 2 | tall bank R, red/white blocks L as film; bank slab-like | 2 | unchanged (lowland bank, outside the Mountain flavour) |
| 40,200 |  | 2 | hedge bank R, trees L | 2 | unchanged |
| 40,370 | Tower Bends | 2 | trees L, hedge R | 2 | unchanged |
| 40,400 |  | 2 | R stone wall carries a wire fence; film: hedge on the wall | 3 | hedge on the wall R, no wire fence |
| 40,600 |  | 1 | R 1.8 m wall with wire fence (film: wall with hedge on top); L wall too tall, no coping | 2 | hedge on the wall R as film; L wall still too tall and plain |
| 40,800 |  | 2 | wall R, scrub L roughly as film | 2 | unchanged |
| 40,920 | Gooseneck | 2 | bend, wall inside, hut, crowd; right place | 2 | unchanged |
| 40,990 |  | 2 | hut L, open R with sea side; crowd tape | 2 | unchanged |
| 41,000 |  | 2 | same; yellow barrier L | 2 | unchanged |
| 41,200 |  | 1 | L wall 2.1 m with wire fence on top; film: 1.2 m dry-stone wall, nothing on top | 2 | no wire fence on the wall; wall still about 2 m |
| 41,400 |  | 2 | grass bank L (sheer), gorse verge R | 3 | bank is a slope into the hill; verge R |
| 41,600 |  | 1 | L stone wall where the film has a grass bank | 1 | unchanged: bare stone wall L for 100 m; the film has 20 m of low wall under gorse, then bank |
| 41,800 |  | 2 | open both sides, hill ahead; no gorse | 2 | unchanged |
| 41,920 | Joey's | 1 | L bank a sheer green slab | 2 | bank a slope |
| 42,000 |  | 2 | open, hut R, fence R | 2 | unchanged |
| 42,200 |  | 1 | L bank a sheer slab; film: heather slope | 2 | bank a slope; no heather colour offline |
| 42,400 |  | 1 | bridge piers with white caps both sides; film: open verge | 3 | bridge piers gone; open verge, wall up the slope L, fence R |
| 42,600 |  | 2 | wall up the slope L, fence R as film | 3 | as film |
| 42,800 |  | 1 | L sheer slab bank; a row of cypress-like trees R on open moor | 2 | slope bank L; the 2 m green cabinet R (low-confidence reference row, not in the 2023 film) removed |
| 42,970 | Guthrie's approach | 1 | piers and banner, sheer bank L | 2 | piers gone; slope bank |
| 43,000 |  | 1 | sheer bank L; film: 37-degree grass slope into the hill | 3 | slope bank into the hill, tape R |
| 43,050 | Guthrie's | 1 | bridge piers and hoardings R; film: open verge, memorial apron | 3 | piers and hoardings gone, open verge, memorial |
| 43,200 |  | 1 | sheer bank with fence L, yellow crowd barrier R | 2 | slope bank with fence; yellow barrier R remains (spot) |
| 43,400 |  | 1 | sheer bank L; white rails R (film: wire fence) | 3 | slope bank and fence L, wire fence R; white rails gone |
| 43,600 |  | 1 | bridge pier, sheer bank | 3 | pier gone, slope bank, fence |
| 43,700 | Mountain Mile start | 2 | white wall L, armco R roughly as film | 2 | unchanged |
| 43,800 |  | 2 | red/white blocks L as film | 2 | unchanged |
| 44,000 |  | 1 | sheer bank L, yellow crowd barrier R | 2 | slope bank; yellow barrier R |
| 44,200 | Mountain Mile | 1 | sheer bank with spectators on top; film: empty hillside | 3 | slope bank, empty hillside |
| 44,400 |  | 1 | same | 3 | same |
| 44,600 |  | 1 | same | 3 | same |
| 44,800 |  | 1 | same | 3 | same |
| 45,000 |  | 1 | same; film: mesh-covered rock and slope | 2 | slope bank; rock foot not drawn here |
| 45,200 |  | 1 | same | 3 | slope bank |
| 45,400 |  | 1 | same | 3 | slope bank |
| 45,600 |  | 1 | bridge piers, banner and hut; film: open | 3 | piers and banner gone |
| 45,800 |  | 2 | low bank L, fence R | 3 | low slope bank L, fence R |
| 46,000 |  | 2 | fences as film; rubber marks | 3 | fences, low bank |
| 46,150 | Mountain Box | 2 | hut R, apron; heavy crowd and yellow barriers (film quiet) | 2 | hut R now stone; crowd heavier than film (race day) |
| 46,200 |  | 2 | fence L on bank, R apron | 2 | same |
| 46,400 |  | 2 | fences both sides as film | 3 | fences, bank slope |
| 46,600 |  | 2 | same | 3 | same |
| 46,800 |  | 2 | same | 3 | same |
| 47,000 |  | 2 | same; hut L rendered box (film: stone hut) | 3 | stone hut L with slate roof |
| 47,200 |  | 2 | fences both sides | 3 | fences |
| 47,400 |  | 2 | Black Hut ahead, lay-by R | 2 | unchanged |
| 47,440 | Black Hut | 2 | hut, gate L, lay-by; walls beyond | 2 | unchanged |
| 47,600 | Verandah | 2 | retaining wall R present | 3 | wall R |
| 47,800 |  | 1 | R retaining wall missing (film: continuous 1 m slate wall) | 3 | retaining wall R continuous |
| 47,900 |  | 1 | wall only a stub | 3 | same |
| 48,000 |  | 1 | wall missing | 3 | same |
| 48,200 |  | 2 | open moor both sides as film | 2 | open moor both sides; the wire fence R stands higher up the slope than in the film |
| 48,400 |  | 2 | same | 2 | open moor both sides; the wire fence R stands higher up the slope than in the film |
| 48,600 |  | 2 | same | 2 | open moor both sides; the wire fence R stands higher up the slope than in the film |
| 48,800 | Bungalow Bridge / Graham Memorial | 0 | stone parapets with hoardings both sides; film: open moor, no walls | 2 | parapets and hoardings gone; crowd tape and tent as film; busier than film |
| 48,820 |  | 0 | same | 2 | same |
| 49,000 |  | 2 | open, hill R | 2 | unchanged |
| 49,200 |  | 2 | open | 2 | unchanged |
| 49,400 |  | 2 | open, car park R ahead | 2 | unchanged |
| 49,560 | Bungalow approach | 2 | station building, crossing | 2 | unchanged |
| 49,600 | Bungalow | 2 | tram station R, crossing, crowd | 2 | unchanged |
| 49,720 |  | 2 | footbridge, fences | 2 | footbridge 30 m ahead where the frame is just past it: the film frames run about 50 m early here (survey row and map agree: 49,743 / 49,747 m) |
| 49,800 |  | 2 | fences both sides | 2 | unchanged |
| 50,000 | Hailwood's Rise | 3 | fences, moor, signs | 3 | unchanged |
| 50,200 |  | 3 | fence L, posts R | 3 | unchanged |
| 50,400 |  | 3 | same | 3 | unchanged |
| 50,600 |  | 2 | car park R ahead | 2 | unchanged |
| 50,650 | Brandywell | 2 | car park R with vans; film has parked cars there | 2 | unchanged |
| 50,800 |  | 2 | junction R, cars | 2 | unchanged |
| 51,000 |  | 1 | sheer bank L | 3 | slope bank |
| 51,200 |  | 1 | same | 3 | slope bank |
| 51,400 |  | 1 | same, spectators on top | 2 | slope bank; spectators on the hillside |
| 51,600 |  | 1 | flat grey box where the film has a stone shelter with a pyramid roof; sheer bank | 2 | stone shelter with pyramid roof; slope bank |
| 51,640 | Duke's | 1 | same | 2 | same |
| 51,800 |  | 1 | sheer bank L | 2 | bank a slope into the hill L, fence R |
| 52,000 |  | 1 | same | 2 | same; junction sign close on the L |
| 52,180 | Windy Corner | 2 | bend, gravel/car park both sides; busier than film | 2 | unchanged |
| 52,200 |  | 2 | same | 2 | unchanged |
| 52,400 |  | 2 | wall L up slope, fence R | 2 | wall up the slope L as film; yellow barrier R not in film |
| 52,600 |  | 1 | sheer bank L; film: steep heather slope | 2 | steep slope L as film (one facet dark); heather colour not shown offline |
| 52,800 |  | 1 | same | 3 | slope bank, wall higher up L, open R |
| 53,000 |  | 1 | same | 3 | same |
| 53,200 |  | 2 | wall up slope L, fence R | 3 | wall up the slope L, fence R |
| 53,400 |  | 1 | sheer bank L | 2 | slope bank L; name board on the bank and bush R not in film |
| 53,600 | Keppel Gate approach | 0 | 6 m flat-roofed block and a 5 m sheer masonry-like face at the kerb; film: stone shelter with pyramid roof, heather cutting with rock at its foot | 2 | stone shelter with pyramid roof on the bank; cutting a slope with rock at its foot (rock reads as masonry offline; slope taller than film) |
| 53,640 |  | 0 | same | 2 | same |
| 53,800 |  | 1 | sheer bank L | 3 | slope L, wall above, fence R |
| 54,000 |  | 1 | same | 2 | slope L; yellow posts R |
| 54,200 | Keppel Gate | 2 | bend, red/white blocks; car park and crowd (film empty) | 2 | unchanged |
| 54,250 |  | 2 | same | 2 | unchanged |
| 54,400 |  | 1 | sheer bank L | 2 | slope L; dry-stone wall R starts about 80 m before the film's |
| 54,580 | Kate's Cottage | 2 | cottage in place, gable to road; renders grey not white | 2 | unchanged (colour needs the game) |
| 54,600 |  | 2 | same | 2 | unchanged |
| 54,640 |  | 1 | sheer slab bank L | 2 | slope L; crowd on top (film: nobody) |
| 54,800 |  | 1 | same | 2 | slope L; R sod bank still a flat-topped wedge (a free-standing bank in the film too, but rounder and lower) |
| 55,000 |  | 1 | same | 2 | same |
| 55,200 |  | 2 | bank L, hedge bank R | 2 | same |
| 55,330 | Creg-ny-Baa approach | 2 | stand L, pub ahead | 2 | unchanged |
| 55,400 | Creg-ny-Baa | 2 | pub, stand, railings; pub renders grey-brown not white | 2 | unchanged |
| 55,420 |  | 2 | same | 2 | unchanged |
| 55,600 |  | 2 | fence L, hedge R | 2 | unchanged |
| 55,800 |  | 2 | open L, hedge R | 2 | unchanged |
| 56,000 |  | 2 | trees L, hedge R | 2 | unchanged |
| 56,200 | Gob-ny-Geay | 2 | banks both sides | 2 | unchanged |
| 56,400 |  | 3 | hedges both sides as film | 3 | unchanged |
| 56,600 |  | 2 | open L, gorse R | 2 | unchanged; bank ends show as dark wedges R |
| 56,800 |  | 2 | open; crowd tape | 2 | unchanged |
| 56,880 | Brandish | 2 | open verges | 2 | unchanged |
| 57,000 |  | 2 | open both sides; shrubs dotted | 2 | unchanged |
| 57,200 |  | 2 | hedge R, verge L | 2 | unchanged |
| 57,400 |  | 2 | gate L, drive R | 2 | unchanged |
| 57,600 |  | 2 | bank L, hedge R | 2 | unchanged |
| 57,760 | Hillberry | 0 | two-storey stone house at the kerb L; film: 1 m parapet wall, verge, trees | 2 | low dark building behind the parapet wall and trees; the kerb-side house is gone |
| 57,800 |  | 1 | stand too early; yellow barriers | 2 | stand back at its map place; yellow barriers |
| 58,000 |  | 2 | bank L, hedge and tree R | 2 | unchanged; gate pier and barrier R |
| 58,200 |  | 2 | bank L, verge R | 2 | unchanged |
| 58,400 | Cronk-ny-Mona | 2 | houses, junction | 2 | unchanged |
| 58,470 |  | 2 | same | 2 | unchanged |
| 58,600 |  | 2 | bank L, wall R | 2 | unchanged |
| 58,800 |  | 2 | bank L (film: timber fence and clipped hedge), wall R | 2 | unchanged |
| 58,860 | Signpost Corner | 2 | hedge bank L, wall R, name board | 2 | unchanged |
| 59,000 |  | 2 | houses, banks | 2 | unchanged |
| 59,130 | Bedstead | 2 | footbridge, rails | 2 | unchanged |
| 59,200 |  | 2 | white rails both sides (film: bank L, hedge R) | 2 | white rails gone; hedge L where the film has a grass bank, hedge R |
| 59,400 |  | 2 | hedge L, shed R | 2 | unchanged |
| 59,560 | The Nook | 2 | bank L, barriers R | 2 | unchanged |
| 59,600 |  | 2 | banks, trees | 2 | unchanged |
| 59,800 |  | 2 | wooded dip | 2 | unchanged |
| 59,850 | Governor's Bridge | 2 | blue sheeting, trees | 2 | unchanged |
| 59,930 |  | 2 | hoardings, wall | 2 | unchanged |
| 60,000 |  | 2 | wooded, walls | 2 | board on the right of the bend as film; green shed L |
| 60,100 |  | 2 | houses, trees | 2 | unchanged |
| 60,200 | Glencrutchery Road | 2 | walls, houses (film frame placement doubtful past 60.2 km) | 2 | brick house R as film; stone wall L where film has a pale fence |
| 60,400 |  | 2 | same | 2 | unchanged |
| 60,500 |  | 2 | same | 2 | unchanged |
| 60,600 |  | 2 | grandstand and tower L | 2 | boards along the pit wall ahead L (lap build of this branch, lapF_60600.png) |
| 60,700 | Grandstand | 2 | grandstand L | 3 | race boards both sides: on the pit wall L, along the wall R (lap build of this branch, lapF_60700.png; film s_60700) |

## Still below 3, and why

112 of 149 places. 'As before' means the place was at 2 and nothing the films show clearly was wrong enough to act on in this pass: mostly the height and shape of lowland banks and hedges, house colours the offline render cannot show, and crowd numbers.

| After | Why | Places (m) |
| :-: | --- | --- |
| 1 | as before: L stone wall where the film has a grass bank (bare stone wall L for 100 m; the film has 20 m of low wall under gorse, then bank) | 41,600 |
| 2 | open moor both sides; the wire fence R stands higher up the slope than in the film | 48,200, 48,400, 48,600 |
| 2 | slope L; R sod bank still a flat-topped wedge (a free-standing bank in the film too, but rounder and lower) | 54,800, 55,000, 55,200 |
| 2 | brick house R as film; stone wall L where film has a pale fence | 60,200, 60,400, 60,500 |
| 2 | as before: trees L, hedge R | 40,370, 56,000 |
| 2 | hut R now stone; crowd heavier than film (race day) | 46,150, 46,200 |
| 2 | parapets and hoardings gone; crowd tape and tent as film; busier than film | 48,800, 48,820 |
| 2 | stone shelter with pyramid roof; slope bank | 51,600, 51,640 |
| 2 | as before: bend, gravel/car park both sides; busier than film | 52,180, 52,200 |
| 2 | stone shelter with pyramid roof on the bank; cutting a slope with rock at its foot (rock reads as masonry offline; slope taller than film) | 53,600, 53,640 |
| 2 | as before: bend, red/white blocks; car park and crowd (film empty) | 54,200, 54,250 |
| 2 | as before: cottage in place, gable to road; renders grey not white (colour needs the game) | 54,580, 54,600 |
| 2 | as before: pub, stand, railings; pub renders grey-brown not white | 55,400, 55,420 |
| 2 | as before: houses, junction | 58,400, 58,470 |
| 2 | the red sheeted run L is the film's red Honda banner barrier (from 38,558 m, 789.6 s); pale fence before it not drawn; wall R lower | 38,560 |
| 2 | as before: high wall with fence R as film; houses grey where film has white render | 38,600 |
| 2 | walls both sides and a tall terrace R as film; L terraces still stand too far back; colour needs the game | 38,800 |
| 2 | as before: clipped hedges and bungalows present; brown timber fence L not in film | 39,000 |
| 2 | banner board on the bank L, hedge on the wall R | 39,200 |
| 2 | as before: wooded, red boards ahead as film | 39,270 |
| 2 | boards R at the hairpin approach as film (merged dressing fix); blue post L | 39,310 |
| 2 | slab gone: the lower leg's verge no longer crosses the upper leg | 39,370 |
| 2 | slab gone; trees and boards R as film | 39,400 |
| 2 | as before: dark hedge bank R, trees L as film; bank flat-topped | 39,600 |
| 2 | as before: wooded both sides as film | 39,800 |
| 2 | as before: bank R, trees L; chevrons | 39,960 |
| 2 | as before: tall bank R, red/white blocks L as film; bank slab-like (lowland bank, outside the Mountain flavour) | 40,000 |
| 2 | as before: hedge bank R, trees L | 40,200 |
| 2 | hedge on the wall R as film; L wall still too tall and plain | 40,600 |
| 2 | as before: wall R, scrub L roughly as film | 40,800 |
| 2 | as before: bend, wall inside, hut, crowd; right place | 40,920 |
| 2 | as before: hut L, open R with sea side; crowd tape | 40,990 |
| 2 | as before: same; yellow barrier L | 41,000 |
| 2 | no wire fence on the wall; wall still about 2 m | 41,200 |
| 2 | as before: open both sides, hill ahead; no gorse | 41,800 |
| 2 | bank a slope | 41,920 |
| 2 | as before: open, hut R, fence R | 42,000 |
| 2 | bank a slope; no heather colour offline | 42,200 |
| 2 | slope bank L; the 2 m green cabinet R (low-confidence reference row, not in the 2023 film) removed | 42,800 |
| 2 | piers gone; slope bank | 42,970 |
| 2 | slope bank with fence; yellow barrier R remains (spot) | 43,200 |
| 2 | as before: white wall L, armco R roughly as film | 43,700 |
| 2 | as before: red/white blocks L as film | 43,800 |
| 2 | slope bank; yellow barrier R | 44,000 |
| 2 | slope bank; rock foot not drawn here | 45,000 |
| 2 | as before: Black Hut ahead, lay-by R | 47,400 |
| 2 | as before: hut, gate L, lay-by; walls beyond | 47,440 |
| 2 | as before: open, hill R | 49,000 |
| 2 | as before: open | 49,200 |
| 2 | as before: open, car park R ahead | 49,400 |
| 2 | as before: station building, crossing | 49,560 |
| 2 | as before: tram station R, crossing, crowd | 49,600 |
| 2 | footbridge 30 m ahead where the frame is just past it: the film frames run about 50 m early here (survey row and map agree: 49,743 / 49,747 m) | 49,720 |
| 2 | as before: fences both sides | 49,800 |
| 2 | as before: car park R ahead | 50,600 |
| 2 | as before: car park R with vans; film has parked cars there | 50,650 |
| 2 | as before: junction R, cars | 50,800 |
| 2 | slope bank; spectators on the hillside | 51,400 |
| 2 | bank a slope into the hill L, fence R | 51,800 |
| 2 | same; junction sign close on the L | 52,000 |
| 2 | wall up the slope L as film; yellow barrier R not in film | 52,400 |
| 2 | steep slope L as film (one facet dark); heather colour not shown offline | 52,600 |
| 2 | slope bank L; name board on the bank and bush R not in film | 53,400 |
| 2 | slope L; yellow posts R | 54,000 |
| 2 | slope L; dry-stone wall R starts about 80 m before the film's | 54,400 |
| 2 | slope L; crowd on top (film: nobody) | 54,640 |
| 2 | as before: stand L, pub ahead | 55,330 |
| 2 | as before: fence L, hedge R | 55,600 |
| 2 | as before: open L, hedge R | 55,800 |
| 2 | as before: banks both sides | 56,200 |
| 2 | as before: open L, gorse R (bank ends show as dark wedges R) | 56,600 |
| 2 | as before: open; crowd tape | 56,800 |
| 2 | as before: open verges | 56,880 |
| 2 | as before: open both sides; shrubs dotted | 57,000 |
| 2 | as before: hedge R, verge L | 57,200 |
| 2 | as before: gate L, drive R | 57,400 |
| 2 | as before: bank L, hedge R | 57,600 |
| 2 | low dark building behind the parapet wall and trees; the kerb-side house is gone | 57,760 |
| 2 | stand back at its map place; yellow barriers | 57,800 |
| 2 | as before: bank L, hedge and tree R (gate pier and barrier R) | 58,000 |
| 2 | as before: bank L, verge R | 58,200 |
| 2 | as before: bank L, wall R | 58,600 |
| 2 | as before: bank L (film: timber fence and clipped hedge), wall R | 58,800 |
| 2 | as before: hedge bank L, wall R, name board | 58,860 |
| 2 | as before: houses, banks | 59,000 |
| 2 | as before: footbridge, rails | 59,130 |
| 2 | white rails gone; hedge L where the film has a grass bank, hedge R | 59,200 |
| 2 | as before: hedge L, shed R | 59,400 |
| 2 | as before: bank L, barriers R | 59,560 |
| 2 | as before: banks, trees | 59,600 |
| 2 | as before: wooded dip | 59,800 |
| 2 | as before: blue sheeting, trees | 59,850 |
| 2 | as before: hoardings, wall | 59,930 |
| 2 | board on the right of the bend as film; green shed L | 60,000 |
| 2 | as before: houses, trees | 60,100 |
| 2 | boards along the pit wall ahead L (lap build of this branch, lapF_60600.png) | 60,600 |

## What only the game can show

- The hairpin exit at 39.4 km: that the ground strip no longer touches the upper leg (measured clear in the meshes).
  The same change acts at Quarterbridge, the Gooseneck and Governor's Bridge.
- The pit wall with boards on it, and the pit lane entry and exit beside them.
- Colours. The section's textures were copied from v16r, so the merged render-colour fix is not in these renders:
  Ramsey's white terraces, Kate's Cottage and the Creg-ny-Baa still read grey. The grass and heather tone of the cut
  slopes against the moor behind them likewise.
- The sea and the far hills: the views north from the Mountain Mile and to Douglas Bay from Kate's and Hillberry are not
  in the offline render (the horizon mesh is left out).
- Whether the cut slopes read as hillside at speed, and whether their solid faces feel right if a rider runs wide.
- Frame rate (see "Budgets").

## Budgets

| | v16r | This branch |
| --- | ---: | ---: |
| s4 section: scenery objects / faces | 2,190 / 1,305,951 | 2,160 / 1,310,994 |
| Lap: scenery objects / faces | 7,937 / 4,326,759 | 7,942 / 4,367,462 |
| Lap, busiest 180-degree view (`tools/view_budget.py`, estimate) | not re-run | 749 objects, 728,073 triangles, at 2.0 km |

Limits: 1,200 objects and 1.5 M triangles per view. The lap's rise in faces (0.9 %) is the merged film-buildings pass
(19 houses), not this sector. No texture was added.

## Film coverage of the edges (s4 test section)

| Side | Film edge | Film says open | Map | Bare runs over 100 m |
| --- | ---: | ---: | ---: | ---: |
| Left | 73.3 % | 14.0 % | 10.7 % | 0 |
| Right | 73.5 % | 17.9 % | 6.9 % | 0 |

## Not done

- The survey's station shifts (above): recorded, not applied.
- Blue tyre barriers at the Bungalow, right, 49.58-49.64 km, and stacked tyres at 47.88 km left: no tyre model.
- 41.6 km left: 100 m of bare stone wall where the film has 20 m of low wall under gorse and then bank (the two films
  disagree; left as the map has it).
- 54.8-55.3 km right and other free-standing sod banks off the Mountain are still flat-topped wedges with dark end
  faces; the films show them rounder and lower. A lap-wide look item.
- Race-day crowd and car parks at Brandywell, Windy Corner and Keppel Gate are busier than the 2023 film, which is a
  practice lap. Kept: they are published viewing spots. Estimated.
- Ramsey town, 38.5-39.2 km: scored from kinds and heights only; see colours above.

## Addendum: station fixes applied (later on 12 Dec)

After the report above, `grip-and-events` 9a1bc3b (sectors 2 and 3) was merged in and the station fixes were applied:

- 30 of the 33 anchors (three low-confidence ones left out) are in `data/survey_station_fixes.csv` as `video_2023`
  rows, closed with a zero at 38,460 m and 60,720 m. `tools/film_survey.py merge --fix-window 38460 60800` moved 789
  rows of `data/roadside_survey.csv`, all 2023 rows in this sector (median 6 m, most 128 m); sectors 1, 2 and 3: 0.
  The 2025 film's rows were not moved: no anchor was checked for that film here.
- `data/road_paint_survey.csv`: the 304 2023 paint rows of the sector not snapped to a junction moved by the same
  shift (24 snapped rows kept), as sector 1 did for its sector. Reason: they were placed by the same film timing.
- `config/landmarks.yaml`: the two cabins placed from film stations moved with them (43,690 to 43,566 m; 47,915 to
  47,941 m). The blue cabin at 42,108 m lands on the mapped building at 42,045 m, so its entry is removed.

`accuracy_check` for this sector with the merged checker (strict building tolerance; 30 m in brackets), against the
corrected survey: v16r 92.0 % edges, 45 runs of 30 m or more, buildings 84.5 % (89.7 %). s4 section of this branch:
96.3 %, wrong / missing / far / extra 48 / 41 / 12 / 63, 18 runs, buildings 89.7 % (94.8 %). Section scenery: 2,188
objects, 1,417,111 faces; the 8 % rise in faces came with the merged edge-tree and bank-growth rules, not this sector.
The place scores and images above were made before this step and were not redone.
