# Accuracy pass, sector 3: Ballaugh Bridge to Ramsey (27,500 to 38,500 m)

12 Dec 2026. Base: build v16r (`build/lap`). After: a section build of 27.3 to 38.7 km from this branch
(`worktree-agent-a9357f9292412dd45`), not installed in the game.

## Method

- 72 places: every 200 m, plus each named corner, village, junction and landmark.
- Each place: the 2023 onboard frame at that station, the v16r render and the section render, side by side.
  Renders are from `tools/render_offline.py --ahead 25` (Blender, not the game).
- Score 0 to 3: 3 = a rider recognises the place at once; 2 = the right kind of place with visible errors;
  1 = generic or wrong features; 0 = wrong place.
- Images (not committed): `out/renders/accuracy_s3/before`, `after`, and film | before | after sheets in `sheets`.

**Renderer.** Until mid-pass `tools/render_offline_blender.py` read the two-stage detail map as a colour, so every
wall rendered at about 0.43 of its brightness and white render showed dark grey. With the one-line fix (detail map
read as data) all 144 stills were rendered again. 11 of the 18 sheets (44 places, all the villages and Ramsey) were
scored again from them; the other 28 places are open country whose scores rest on the earlier stills, where only
the wall brightness differs. No colour in the build was
changed because of the dark stills. The signs in the after stills borrow the lap's sign atlas and are not evidence.

SEEN in the films: every edge, building, railing, bridge and tree row named below. ESTIMATED: heights of low walls
and rails, footprints of the seven added buildings, tree clearance distances.

The film frames of the first survey were up to 85 m out at Sulby village, Ginger Hall, Kerrowmoar and Lezayre
Road; the frames used here are at the corrected stations.

## Result

72 places. Mean before 1.67, after 1.88. Before: 0 at 3, 48 at 2, 24 at 1, 0 at 0. After: 2 at 3, 59 at 2, 11 at 1, 0 at 0.

| Check (`tools/accuracy_check.py --from 27500 --to 38500`) | v16r, checker as given | v16r, checker corrected | Section build |
| --- | --- | --- | --- |
| Edges agree (2,199 station-sides) | 84.4 % | 94.4 % | 94.7 % |
| Edges wrong | 249 | 73 | 75 |
| Edges missing | | 21 | 11 |
| Edges far / extra | | 2 / 27 | 6 / 24 |
| Buildings the film saw, present (189; 190 after) | 83.6 % | 83.6 % | 95.3 % |
| Runs of 30 m or more not agreeing | | 11 | 9 |

The checker was misjudging: it took the last film row at a station, not the row the generator uses (2023 high,
2023 med, Harrison high, Harrison med, 2023 low), and it read railings as a wall. Both corrected, which is the
10-point rise in the middle column; the build did not change there. Of the 75 "wrong" station-sides left, 26 are
race barriers the film saw in front of a permanent edge (Ginger Hall, Parliament Square); the rest are hedge (18),
wall (16), fence (10) and building fronts (5), mostly short pieces at gateways and row joins.

## Places

| Station | Place | Before | After | Before: why | After: what changed |
| --- | --- | --- | --- | --- | --- |
| 27,500 | Ballaugh Bridge | 1 | 2 | Stone parapets and boards where the film has white railings on a low white wall. | White railings on a low white wall both sides (SEEN). The Raven cream. The left rail reads as a fence, posts 2 m apart. |
| 27,560 | Ballaugh, The Raven | 1 | 2 | Three-storey stone-look block left where the film has a white two-storey house; no bus shelter. | White two-storey house left, bus shelter right (both added from the film frame), terraces white, cream and grey. The shelter is the stock glazed one, not the cream block one. |
| 27,700 | Ballaugh, leaving | 1 | 1 | Film: cream terrace behind low white garden walls. Build: yellow crowd barrier along the front. | Barrier still there (stream B). Terrace white, stone cottages beyond stone, as the film rows. |
| 27,900 | Ballacrye approach | 2 | 2 | Hedges both sides, right kind of place; planed turf bank under the right hedge. | Same; bank kept (film row says hedge on bank). |
| 28,100 | Ballacrye | 2 | 2 | Stone wall left, hedge right; trees thinner than the film's tunnel. | Same. |
| 28,300 | Ballacrye | 2 | 2 | Hedges right kind; yellow barrier at a gateway the film shows empty. | Same. |
| 28,500 | Ballacrye jump | 2 | 2 | Hedges both sides; turf slab under the left hedge where the film has hedge to the verge. | Left kept as hedge on bank (film row); right now to the verge. |
| 28,700 | Ballacrye to Quarry Bends | 2 | 2 | Tall hedges both sides; turf slabs under both. | Right hedge to the verge (film). Left bank kept. |
| 28,900 | Quarry Bends approach | 2 | 2 | Clipped hedge left, house ahead; matches in kind. | Cream house added left at 28,932 (film, map had none). |
| 29,100 | Quarry Bends approach | 2 | 2 | Hedge and trees both sides. | Same. |
| 29,300 | Quarry Bends approach | 2 | 2 | Tall hedges, hill right. | White house added left at 29,399 (film). |
| 29,500 | Quarry Bends entry | 1 | 1 | Film: stone wall right under trees, low fence and spectators left. Build: tan wall and yellow barriers left. | Same; race furniture (stream B) dominates. |
| 29,560 | Quarry Bends, wildlife park | 1 | 1 | Film: low bungalow left, open gravel lay-by and hill right. Build: two-storey house hard on the right. | House right restyled only; the open lay-by is still missing (no survey row for it). |
| 29,630 | Quarry Bends | 2 | 2 | Open left, wooded bank right: right kind. | Same. |
| 29,700 | Quarry Bends | 2 | 2 | Trees both sides, bank right. | Same. |
| 29,900 | Quarry Bends exit | 2 | 2 | Low hedge left, wooded bank right. | Same. |
| 30,100 | Sulby Straight start | 2 | 2 | Open left, trees right. | Verge trees left removed (film: open fields). |
| 30,300 | Sulby Straight | 1 | 2 | Hedge on a turf slab left; film: low hedge on the verge, open field. | Left hedge to the verge, field open behind it. |
| 30,500 | Sulby Straight | 2 | 2 | Trees and wall right, field left. | Same. |
| 30,700 | Sulby Straight, village sign | 2 | 2 | Stone wall left, hedge right, 40 signs. | Same. |
| 30,880 | Sulby Glen approach | 2 | 2 | Slate building left, hedge right, hotel ahead: right kind. | Houses before it white (film); the slate building stays stone after the row-precedence fix. |
| 30,900 | Sulby Glen Hotel | 2 | 2 | Hotel in place, green fascia; film: white three-storey with bays, crowd on the forecourt. | Same. |
| 31,100 | Sulby, church | 2 | 2 | Hedge left, houses right. | Same. |
| 31,160 | Sulby, St Stephen's | 2 | 2 | Avenue; church right. | Same. |
| 31,300 | Sulby Straight | 2 | 2 | Avenue both sides; film has the left more open. | Same. |
| 31,500 | Sulby village approach | 2 | 2 | Hedges, trees, houses ahead. | Semis right now where the film has them (survey rows were 50 m early). |
| 31,700 | Sulby village | 1 | 2 | Red brick block right at the pavement; film: long cream terrace. No phone box. | Right block is white render, red phone box left (added from the film frame). The block still shows three rows of windows where the film has two storeys. |
| 31,900 | Sulby village end | 1 | 3 | Garden walls and posts right where the film has a tall hedge; rows 45-69 m early. | Tall hedge right, open field left: as the film. |
| 32,100 | Sulby Bridge approach | 2 | 2 | Hedge left, stone cottages right: right kind. | Same. |
| 32,250 | Sulby Bridge | 2 | 2 | Stone parapet, boards, crowd: right kind. | Same. |
| 32,300 | Sulby Bridge exit | 2 | 2 | Wall left, houses right. | Same. |
| 32,460 | Ginger Hall approach | 1 | 1 | Stone building right at the road; film: timber fence, grass strip, marquee. | Same building; yellow barrier and crowd now where the film has them. The white railing left is not in the film. |
| 32,500 | Ginger Hall | 1 | 2 | Film rows 85 m late: no hotel in the film frame of this station. | Hotel alongside on the right at the bend with its name, blue barrier left: as the film (657.1 s). |
| 32,520 | Ginger Hall bend | 1 | 2 | Hedge left where the film has the blue hoarding through the bend. | Blue hoarding left (plain blue: our own art), hotel behind. |
| 32,700 | Ginger Hall to Kerrowmoar | 2 | 2 | Hedges on turf slabs. | Hedges to the verge both sides (film). |
| 32,900 | Kerrowmoar approach | 2 | 2 | Stone wall left, hedge right. | Hedge left: the wall row now ends at 32,870 (stations re-laid). |
| 33,100 | Kerrowmoar | 1 | 2 | Rows 57-64 m late; white house left missing. | White house added left at 33,089; wall left, hedge right. |
| 33,300 | Kerrowmoar | 2 | 2 | Hedges; white house ahead left in the film is stone here. | Left hedge to the verge; house restyled. |
| 33,500 | Glen Duff | 1 | 2 | Long white wall right drawn, but no bungalow behind it. | White bungalow added right at 33,541 (film). |
| 33,700 | Glen Duff | 2 | 2 | Tree tunnel: hedges on slabs, fewer trees. | Hedges to the verge. |
| 33,900 | Glentramman | 2 | 2 | Hedges and trees. | Same. |
| 34,100 | Glentramman | 2 | 3 | Hedges on turf slabs both sides. | Hedges to the verge both sides, trees behind: as the film. |
| 34,300 | Glentramman | 2 | 2 | Hedges, house right. | Same. |
| 34,500 | Glentramman | 2 | 2 | Hedges; large house left not in the film frame. | Same. |
| 34,700 | Lezayre approach | 2 | 2 | Stone wall left, hedge right. | Pale bungalow added left at 34,738. |
| 34,760 | Lezayre | 2 | 2 | Trees both sides. | Same. |
| 34,900 | Churchtown | 1 | 1 | Film: tall hedge left, avenue in parkland right behind a low fence. Build: barriers, tape posts, crowd. | Same: race furniture (barriers, tape, crowd) still dominates the view. |
| 35,100 | Churchtown to Milntown | 1 | 1 | Dense trees both sides, red and white posts; film: open hillside right. | Trees within 20 m of the right edge removed (film frames); the wood behind still closes the view the film has open. |
| 35,300 | Lezayre Road junction | 2 | 2 | Wall left, hedge and house right. | Cream house added left at 35,269. |
| 35,500 | Lezayre | 2 | 2 | Hedges, trees. | Same. |
| 35,540 | Lezayre | 2 | 2 | Hedges, canopy. | Same. |
| 35,700 | Milntown approach | 2 | 2 | Fence left, hedge right. | Same. |
| 35,900 | Milntown parkland | 1 | 2 | Wall of trees at the left verge; film: stock fence, open pasture, parkland trees well back. | Trees off the verge (film `trees_back`): fence and open pasture. |
| 36,100 | Milntown | 1 | 1 | Trunks at the left fence line. | Same: from 36,109 the film row is `trees_close`. |
| 36,300 | Milntown bends | 2 | 2 | Hedge left, wooded bank right. | Same. |
| 36,500 | Pinfold | 2 | 2 | Hedge left, bank right, open sky. | Same. |
| 36,700 | Schoolhouse approach | 2 | 2 | Hedge left, blue barrier right as the film. | Same. |
| 36,880 | Schoolhouse | 2 | 2 | Stone wall and boards. | Same. |
| 36,900 | Schoolhouse | 2 | 2 | Houses left, wall. | Hedge right replaced by the stone wall the film shows. |
| 37,100 | Lezayre Road | 2 | 2 | Hedge left, wall right. | Same. |
| 37,300 | Lezayre Road | 2 | 2 | Fence left, wall right; houses right kind. | Same. |
| 37,500 | Ramsey Grammar School | 2 | 2 | Park fence left, wall right, footbridge ahead. | Footbridge green (film). |
| 37,560 | School footbridge | 2 | 2 | White lattice bridge; film: green steel. | Green. The real bridge is a solid beam with stairs, not a lattice. |
| 37,700 | Lezayre Road | 2 | 2 | Hedge left, barriers right. | Same. |
| 37,900 | Lezayre Road, terraces | 1 | 2 | Bare low wall right; film: low rendered wall with railings and pillars, terrace gardens. | Black railings on the low wall right (film). |
| 38,080 | Freemasons' Hall, petrol station | 1 | 1 | Hall right in place (rows 40 m late); left a stone shed and hedge where the film has the petrol forecourt, barriers and crowd. | Film rows now lie on the hall; the forecourt with its red canopy on the left is still missing (no petrol-station model). |
| 38,100 | Lezayre Road into Parliament Square | 1 | 1 | Plain blocks at the pavement both sides; film: hall right, crowd barriers left, direction sign. | Same forms, walls pale as the film rows. |
| 38,150 | Parliament Square | 1 | 1 | Petrol canopy right, shops left; film: The Swan (white) right, open square. | Same: the square's buildings are the map's with rule styles. |
| 38,250 | Parliament Square exit | 1 | 2 | Blue-grey block right; film: orange-brick commercial building right, white shop left. | Brick right, pale shop front left (film rows). |
| 38,300 | Bowring Road | 1 | 1 | Barrier and trees left; film: car showroom left, pebble-dash terrace behind garden walls right. | Brick building right as the film; showroom left still missing. |
| 38,380 | Ramsey footbridge | 2 | 2 | Footbridge with banner, wall left. | Same. |
| 38,500 | Past the footbridge | 1 | 2 | Blank wall left; film: railings both sides, flats left, park right. | Black railings on a low brick wall left, park railings right (film). |


## What changed

Generators (all general: they act on the whole lap wherever the survey has such rows):

1. `pipeline/film_buildings.py` (new), called from `Scenery.build`. It reads the rows of
   `data/roadside_survey.csv` with `kind = building` (any film; rank 2023 high, 2023 med, Harrison high, Harrison
   med, 2023 low) and these fields: `station_from_m`, `station_to_m`, `side` (which mapped footprints lie beside
   the row, within 12 m along and 45 m out), `value` (kind of building; bungalow one storey, detached and semi
   two), `notes` (wall look from colour and material words, roof look and shape, storey counts), `setback`
   (only for a building it adds), `film` and `confidence` (precedence). It writes per building a style override
   (`wall`, `chimney`, `roof`, `roof_shape`, `storeys`, `kind`, `windows`, `door`, `chimneys`) used as a
   landmark `style:` is; landmark buildings are left alone. Within one film the row that covers a building best
   names it. Where no mapped building lies within 25 m of a row it adds a rectangle of the kind's size.
   Sector 3: 211 restyled, 7 added (28,932 L; 29,399 L; 32,580 R; 33,089 L; 33,541 R; 34,738 L; 35,269 L).
   Sector 1 merged another restyle from the same rows; the two are to be reconciled at merge.
2. `Scenery._survey_edges` / `_wall`: `hedge` stands on the verge, `hedge_bank` on a turf bank (was a random share).
   Sector 3: 8.0 km of hedge to the ground, 5.3 km on a bank.
3. `Scenery._survey_edges`: `railings` drawn as posts and rails in the film's colour, on a low wall where the notes
   say so (234 m); walls whose notes mention railings get them on top (412 m, Ramsey front gardens). The paint is the colour word before "railings".
4. `Scenery` canopy trees: film `trees_back` / `none` rows keep trees 6 m / 20 m off the road edge (176 trees
   dropped; Milntown parkland, Sulby Straight left, Churchtown right).
5. `Landmarks._map_bridges`: per-bridge `styles:` (parapet look, height, railings); footbridge paint from the
   film's footbridge row (Lezayre Road and Hillberry are green).
6. `tools/accuracy_check.py`: film precedence as the generator, railings read as fence, section builds,
   `--from/--to`.
7. `tools/film_survey.py merge`: applies `data/survey_station_fixes.csv`, then appends `data/survey_additions.csv`.
8. `tools/render_offline_blender.py`: the detail-map fix, the same line as on `grip-and-events`.

Data:

- `data/survey_station_fixes.csv` (new): 24 points, each checked against a mapped building or junction in the
  2023 film. `data/roadside_survey.csv`: 362 rows re-stationed by it (Sulby village +45 to +69 m, Ginger Hall to
  Kerrowmoar -57 to -85 m, Lezayre Road -35 to -40 m).
- `data/survey_additions.csv` (new): five rows seen in 2023 film frames and missing from the survey: white house
  at Ballaugh (27,570 to 27,607 L), Ballaugh bus shelter (27,565 R), Sulby phone box (31,712 L), no trees near the
  road at Sulby Straight (30,040 to 30,340 L) and Churchtown (35,030 to 35,190 R).
- `config/landmarks.yaml`: Ballaugh Bridge is white railings on a low white wall (2023 film, 564.0 to 564.8 s).

## Budget

Section build: 1,259,392 scenery faces with the film buildings alone, 1,250,710 at the end (railings and seven
houses added, hedge banks and 176 trees removed). `tools/view_budget.py`: busiest 180-degree view in the sector
589,144 triangles and 411 objects at 32,250 m, against 1.5 M and 1,200. No new textures. No section build of
unchanged v16r exists to compare with, so the net effect against v16r is not measured.

## Still below 3, and why (ranked by how far it holds the sector back)

1. **Ramsey, Parliament Square and Bowring Road** (38,080 to 38,300): the map's buildings in rule shapes. The
   petrol forecourt with its red canopy (left, 38,082 to 38,121), The Swan, the car showroom and the open square
   are not modelled as themselves. Needs landmark entries and a petrol-station model.
2. **Hedge banks are planed turf slabs** (28,500 to 29,300, 33,300, 36,300). The film's banks are overgrown to the
   verge. The 5.3 km the film calls hedge on a bank still shows a flat green face.
3. **Race furniture where the film has none, or of another kind** (27,700, 29,500, 34,900, 35,100): yellow
   barriers across house fronts and gateways, red and white posts and tape, crowd. Stream B.
4. **Building height and form** (31,700, 37,900): blocks with three rows of windows where the film has two
   storeys; terraces not split into houses with front gardens. Film houses with no storey count now default to
   two storeys, but 31,700 still shows three rows: not traced.
5. **Trees**: a wood closes views the film has open (35,100 right) and tunnels are thin (28,100, 33,700). The
   survey's tree rows are sparse in this sector; they need a second pass.
6. **Small things**: the Ballaugh shelter is the stock glazed one, the school footbridge is a lattice where the
   real one is a solid green beam, the left rail on Ballaugh Bridge reads as a fence.
7. **Film buildings the build still lacks** (9 of 190): 28,030 R, 28,120 L, 28,214 L, 29,530 R, 33,030 L, 33,477 L
   (houses), and three temporary or minor structures.

## Only the game can show

- Whether white and cream render reads clean in the game's lighting (the offline stills now show it pale).
- Hedges standing on the verge with no bank, close up at speed.
- Railings: collision and shimmer at distance (thin rails).
- Frame rate; on paper the sector's busiest view is far inside the budget.
