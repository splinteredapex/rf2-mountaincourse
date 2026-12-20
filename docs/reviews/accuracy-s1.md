# Accuracy pass, sector 1: Grandstand to Ballacraine (-150 to 12,300 m)

12 Dec 2026. Build under test: v16r, then a test section `s1` (0 to 12,450 m) built from this branch.
Method: each place rendered offline (`tools/render_offline.py`, 25 m back, driver's eye) beside the 2023 onboard film
frame for the same station (`tools/accuracy_sheet.py`), scored 0 to 3. Sheets (film | before | after) are in
`out/renders/accuracy_s1/sheets/` in the main tree (not committed).

Score: 3 = edges, buildings and furniture read as the film; 2 = edges right, a building or barrier wrong or missing;
1 = a main feature wrong on one side; 0 = nothing matches.

## Result

| Measure | v16r | After |
| --- | --- | --- |
| Places scored | 84 | 84 |
| Mean score | 2.06 | 2.33 |
| Places below 3 | 66 | 52 |
| Places at 1 | 13 | 4 |
| Edges agree (checker as shipped in v16r) | 77.2 % | not comparable: that checker judged against the wrong film row |
| Edges agree (corrected checker) | 91.5 % (wrong 122, missing 26, far 29, extra 31) | 95.3 % (wrong 32, missing 9, far 36, extra 38) |
| Runs of 30 m or more not agreeing | 19 after the re-registration | 8 |
| Buildings the film saw, present within 45 m | 78.9 % | 86.4 % |
| Scenery faces, objects (s1 section) | 1,382,422, 2,063 | 1,399,590, 2,062 |
| Busiest 180-degree view (estimate, `tools/view_budget.py`) | not measured for the section | 1,007,555 triangles, 682 objects at 2,000 m |

The scores are mine, from offline renders. The offline renderer shades white render grey and shadow sides blue; the
v16q game capture at Crosby shows the same houses white, so colour is scored from the data, and form and place from
the render. The start (-150 to 0 m) is not in the test section and is not re-scored.

## What was wrong, and what changed

1. **The film survey was placed wrongly along the road** (SEEN, measured). Only 17 of the 2023 film's 49 junction
   mouths in the sector lay within 12 m of a mapped mouth. 21 anchors were checked against the map
   (`data/film_anchors.csv`, evidence on each row) and the sector's rows re-placed
   (`tools/film_survey.py merge --window`): 1,666 rows moved, median 26 m, most 111 m. Rows beyond 12,264 m are
   untouched. **Road paint:** `data/road_paint_survey.csv` is placed by the same film times, so its 355 rows in the
   sector moved with the survey; nothing else about the paint, surface or line changed.
2. **Buildings took a random style** where the film says what they are. Each building now takes wall, roof,
   storeys and kind from the best film row at its station and side (433 buildings in the sector; SEEN colour and
   storeys, ESTIMATED window layout). Houses the film shows and the map lacks are added from 2023 rows and
   high-confidence Harrison rows (7; footprint and exact place ESTIMATED, listed in `film_buildings.csv`).
3. **White render read as dressed stone** (Ballacraine Hotel, every rendered house): the wall texture's colour
   drift, now a tenth of what it was for render and pebbledash. The 2023 film (249-251 s) shows the hotel white, and
   the config already said white.
4. **Race boards and barriers were dropped beside any parallel mapped road** and on both sides of the pit strip:
   this hid the boards on the right of Glencrutchery Road and 22 of 59 surveyed barrier runs in the sector. They are
   now blocked only by real junction mouths, and the pit strip only clears its own side.
5. **Walls with a hedge above them** were drawn bare (1,142 m in the sector); the hedge is now drawn where the
   film notes say so.
6. **Buildings on sloping ground stood on their highest corner** (72 within 30 m of the road, up to 4.4 m high);
   the floor is now at the ground on the road side.
7. Data: Braddan boards run on across the Saddle Road arm (2,715-2,780 m L, film 80.0-82.6 s); 7,608-7,657 m R is
   hedge over a low white wall (film 165.2 s).
8. `tools/accuracy_check.py` judged each cell against the last film row in the file, not the row the generator
   uses; it now ranks rows as the generator does, counts railings as fence and race blocks as barriers, and reads
   section builds. It measures the build against the row the generator chose, so two films disagreeing is not shown.

## Coordinator's three items

- **Ballacraine colour:** texture fault, fixed (item 3).
- **Boards right of Glencrutchery Road:** both films show them; cause and fix in item 4. The run at -220 to 0 m is
  sector 4's ground and outside this test section: check it in the next lap build.
- **Tall block at 1,900 m left:** it is the Quarterbridge pub's corner bay (`config/landmarks.yaml`, from Chris's
  photo set), drawn as a windowless turret 6.4 m to the eaves. Not changed: it needs windows on the bay, a model job.

## Score per place

| Station (m) | Place | Before | After | Reason for the after score |
| --- | --- | --- | --- | --- |
| 0 | Start line | 1 | 2 | Boards on the right kerb now stand (films: 5-52 m R); grandstand side is outside the test section |
| 110 | Glencrutchery Road | 1 | 1 | Right: a three-storey shop block where the film has a white gabled house beside a side-road mouth |
| 200 | Glencrutchery Road | 1 | 2 | Tall hedge on the right now; houses beyond are generic |
| 400 | St Ninian's | 2 | 2 | Footbridge, yellow barriers and canopy right; left building colour unsure |
| 450 | St Ninian's school | 1 | 2 | School is tan brick, three storeys; semis cream with brown tiles; houses stand taller than the film's |
| 600 | Bray Hill top | 1 | 1 | Film: playing field and fence left, detached houses set back right; build: wall left, houses at the pavement |
| 800 | Bray Hill | 1 | 2 | Yellow barriers on the right now; left bungalows are still two-storey houses |
| 900 | Bray Hill | 1 | 2 | Right bungalow is low, with hedge and barrier; left is a two-storey block where the film has bungalows |
| 1,000 | Bray Hill foot | 2 | 2 | Walls and hedges agree; yellow villa on the right is a grey house |
| 1,200 | Ago's Leap | 2 | 2 | Hedge over the wall on the left now; terrace form right |
| 1,300 | Selborne Drive | 1 | 3 | Hedges over white walls both sides, as film 37.5 s |
| 1,400 | Quarterbridge Road | 2 | 2 | Hedge both sides; film's low garden wall and white houses left are hidden |
| 1,600 | Quarterbridge Road | 2 | 3 | Tree tunnel, hedge both sides |
| 1,800 | Quarterbridge Road | 2 | 2 | Right: film has a house under scaffold behind a low wall; build has a bank |
| 1,900 | Quarterbridge approach | 2 | 2 | The pub's corner bay stands as a blank tower at the left (config landmark, Chris's photos); floor now at road level |
| 1,950 | Quarterbridge | 2 | 2 | Boards on the outside, but black board art where the film has red; pub reads tan in the offline render |
| 2,000 | Quarterbridge exit | 2 | 3 | Low flat-roofed cream building behind boards, as film 59 s (was a tall house) |
| 2,100 | Braddan approach | 3 | 3 | Wall, trees, boards |
| 2,200 | Braddan approach | 3 | 3 | Walls and woodland both sides |
| 2,400 | Braddan approach | 3 | 3 | Wall left, hedge right |
| 2,600 | Braddan Bridge | 2 | 3 | Railings left, red-brick building ahead as the film |
| 2,700 | Braddan Bridge | 2 | 2 | Film: blue boards left, steel rail right; build: fence left, stone wall right (the config extra covers 2,715-2,780) |
| 2,760 | Braddan Bridge | 2 | 2 | Boards left; the church tower the film shows at the left is not in view |
| 2,800 | Braddan exit | 2 | 2 | Blue boards and hedge right; a tan house stands where the film has the church and trees |
| 3,000 | Snugborough | 3 | 3 | Hedges both sides |
| 3,200 | Snugborough | 3 | 3 | Hedges and verge |
| 3,400 | Snugborough | 3 | 3 | Hedge, verge, trees |
| 3,600 | Union Mills approach | 3 | 3 | Hedge left, gate and trees right |
| 3,800 | Union Mills approach | 2 | 2 | Film: three-storey flats at the road on the right; build: hedge and trees |
| 4,000 | Union Mills | 2 | 2 | Hedges right; buildings ahead generic |
| 4,050 | Union Mills (Railway Inn) | 1 | 2 | Pub cream, not dark stone; red-and-white blocks left; the blue air fence at the forecourt is missing |
| 4,150 | Union Mills | 2 | 2 | Boards both sides where the film shows stone walls with boards only on the left |
| 4,200 | Union Mills (shop) | 1 | 1 | Right: a long building at the road where the film has an open junction, barriers and bungalows beyond |
| 4,400 | Ballahutchin | 2 | 2 | Wall left, hedge right; white wall of the film on the left is dark stone |
| 4,600 | Ballahutchin | 2 | 3 | Tall hedge left, open field right (the pale wall is gone) |
| 4,800 | Ballahutchin | 2 | 3 | Stone wall left, hedge right |
| 5,000 | Ballahutchin | 3 | 3 | Hedges both sides |
| 5,200 | Ballagarey approach | 3 | 3 | Hedges both sides |
| 5,400 | Ballagarey | 2 | 3 | Hedges and trees; the pale block on the right is gone |
| 5,600 | Glen Vine | 2 | 3 | Hedge left, stone wall right; the pale block is gone |
| 5,800 | Glen Vine | 2 | 2 | Film: low barn and forecourt left; build: two-storey houses |
| 5,900 | Glen Vine | 2 | 2 | Film: tall hedge left, bungalow forecourt right; build: low wall left |
| 6,000 | Glen Vine | 2 | 2 | Red-and-white blocks left as the film; right is a wall where the film has hedge over wall |
| 6,200 | Glen Vine | 2 | 2 | Hedges and lawns; right-hand houses are tall brick |
| 6,300 | Glen Vine | 2 | 2 | Low houses left; stone wall and hoarding on the right missing |
| 6,400 | Crosby (white cottages) | 2 | 2 | Cottage row at the kerb is there and white in the data; reads grey and too tall in the offline render |
| 6,600 | Crosby | 2 | 2 | Fence left and hedge right; houses generic |
| 6,800 | Crosby | 2 | 3 | Wall left, bank and hedge right |
| 7,000 | Crosby | 2 | 2 | Walls both sides; raised house on the right is hidden by trees |
| 7,200 | Crosby | 2 | 2 | Cream semis with red roofs on the right now; they stand as a long terrace, not pairs with bays |
| 7,400 | Crosby | 2 | 2 | Hedge right, semis behind; crowd on the left verge where the film has trees |
| 7,500 | Crosby crossroads | 2 | 3 | Stone wall left, yellow barriers and red box right, junction |
| 7,600 | Crosby | 1 | 2 | Low hedge and white-walled gardens on the right now; houses are one long block, not the film's cream semis |
| 7,700 | Crosby (pub) | 1 | 2 | The brick block on the right is gone; white pub with crowd is far smaller in view than the film's |
| 7,800 | Crosby | 3 | 3 | Hedges both sides |
| 8,000 | Crosby hill | 2 | 2 | Trees and junction right; left sign board missing |
| 8,200 | Crosby hill | 2 | 2 | House on the left is brick, three rows of windows; film: pink, two storeys with dormers |
| 8,270 | Highlander | 2 | 3 | Stone wall and open fields left, bank right |
| 8,400 | Highlander | 3 | 3 | Hedges, trees |
| 8,600 | Highlander | 2 | 2 | White cottage on the right now (added from the film; footprint estimated); gate left |
| 8,800 | Greeba approach | 2 | 3 | Hedges both sides |
| 9,000 | Greeba | 2 | 2 | White house on the right behind its wall is hidden; crowd where the film has none |
| 9,200 | Greeba Castle approach | 2 | 2 | House at the roadside right added from the film; the blue barrier is thin in view |
| 9,300 | Greeba Castle | 3 | 3 | Wall left with red-and-white blocks, wall and trees right |
| 9,400 | Greeba Castle | 3 | 3 | Red-and-white blocks left, hedge right |
| 9,600 | Appledene | 3 | 3 | Trees left, hedge right |
| 9,800 | Appledene | 2 | 2 | Film: hedge left, white cottage under scaffold right; build: wall left, brick house ahead |
| 10,000 | Greeba Bridge | 3 | 2 | Film 207.5 s: long plain rendered wall on the left; build now has a hedge there (the wall was right before the re-registration) |
| 10,200 | Greeba Bridge | 2 | 2 | Cottage on the left present but hidden by a tree |
| 10,400 | Gorse Lea | 2 | 2 | A long two-storey building at the pavement on the left where the film has hedge and a white cottage beyond |
| 10,560 | Gorse Lea (Mill Road) | 2 | 2 | Red-and-white blocks at the junction right as the film; boards on the left where the film has a stone wall |
| 10,600 | Gorse Lea | 2 | 2 | Wall left; the film's barriers and white cottage on the right are thin |
| 10,800 | Ballagarraghyn | 2 | 2 | House and lawn left; yellow barriers where the film has a low wall |
| 10,870 | Ballagarraghyn (Hawthorn) | 2 | 3 | Crowd and bunting at the forecourt left, hedge right |
| 11,000 | Ballagarraghyn | 2 | 3 | Hedge left, low wall and open field right |
| 11,200 | Ballagarraghyn | 2 | 2 | Buildings at the road left; right hedge |
| 11,400 | Ballacraine approach | 2 | 2 | Trees and hedge; barriers left thin |
| 11,500 | Ballacraine approach | 2 | 3 | Red boards on the left as film 234.7 s |
| 11,600 | Ballacraine approach | 3 | 3 | Hedges, trees |
| 11,800 | Ballacraine approach | 1 | 1 | Film 239.4 s: a long white house wall right at the road edge left; build: crowd behind a low wall, the house stands back |
| 12,000 | Ballacraine approach | 3 | 3 | Hedge left, hedge and field right |
| 12,100 | Ballacraine approach | 3 | 3 | Trees and hedges |
| 12,200 | Ballacraine | 2 | 2 | Crowd on the left verge where the film has trees |
| 12,250 | Ballacraine | 2 | 2 | Hotel wall is even in colour now (white in the data); the white house on the right of film 248.7 s is hidden by trees and crowd |

## Still below 3, by cause

1. **House form** (about 30 places): houses are extruded map footprints with a rule's windows. Douglas semis with
   bays, bungalows and the Crosby pairs read as tall plain blocks. Colour and storeys are now right; form needs
   house models per type.
2. **Buildings the map has in the wrong place or shape**: 110 m R, 600 m, 4,200 m R, 10,400 m L, 11,800 m L (the
   white house wall at the road edge).
3. **Survey placement between anchors**: 10,000 m L lost a correct wall. More checked anchors from Greeba to
   Ballacraine would settle it.
4. **Missing landmarks**: Braddan church in view at 2,760-2,800 m, flats at 3,800 m R, the blue air fence at the
   Railway Inn.
5. **Board art**: runs are in the right place but take whatever art the slot gives (black at Quarterbridge where
   the film is red).

## Only the game can show

- Wall colours in the game's light (white render, cream, pebbledash) and whether the evened texture still looks
  like render up close.
- Whether hedges above walls and the added barrier runs cost frame rate through Bray Hill and Union Mills.
- Crowd placement against the new edges, and the lowered buildings' doors against their paths.
- The start straight from -220 to 0 m: boards on the right, cemetery wall.
