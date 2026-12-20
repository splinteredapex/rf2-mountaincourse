# QA round 2: the lap against the films, lap 0.40.21 (T-132)

Read-only QA session, 20 Dec 2026. Build: `out/backup/build_lap_v0.40.21`.
Method: 60 stations, each half way between two of round 1's (`docs/reviews/qa-lap-v0.40.20.md`), plus 250 m
before round 1's first. At each one the offline render (`tools/render_offline.py`, triple screen, 1280 x 720,
**eye 1.2 m**) was set above one frame from each film at the same place, found with `tools/film_survey.py`
alignment: the 2023 onboard (`video_2023`) and the April 2022 car film (`video_car2022`). Observation only:
nothing from the films is copied or committed. All times are film seconds. Sheets: `work/qa_lap2/sheets/`
(private). Second sheets were made at 32,570 and 17,190; the other findings rest on one sheet and, for the worst
places, on the survey and build CSV rows named.

**SEEN** means looked at in the render and in at least one film frame. **ESTIMATED** means a judgement: a
height read from a frame, which data row an object comes from, or a fix not yet tried. Heights are judged
against the road width, kerbs, marker posts, cars and people in the frame.

Not reported as faults: no game lighting or shadows, walls' weathering, sign faces, plain sky and sea, tree
shade patches; crowds, cars, marshals, flags and bunting (off by decision); where the two films differ
(race week against an ordinary day). Not reported again because they are merged for 0.40.22 or in work:
the Mountain's fence gaps and bank run-outs (T-124), the Mountain's verges lawn-green and mown (T-127, T-130),
round 1's eleven too-tall edges and 8.75 km of lowered hedge (T-128), hedge over film rows of another kind
(T-131: new places are listed below for it), Glen Vine, Crosby, Sulby and Gorse Lea (T-129). Tree crowns as
flat slats (T-092) and the far sea's colour (T-064) are counted only.

Score: **0** agrees with the films; **1** small faults a driver would hardly notice; **2** a fault a regular
would notice; **3** the place does not read as itself.

## Summary

| Score | Round 2 (0.40.21, eye 1.2 m) | Round 1 (0.40.20, eye 0.9 m) |
| --- | --- | --- |
| 0 | 1 | 1 |
| 1 | 26 | 28 |
| 2 | 33 | 29 |
| 3 | 0 | 2 |

No station is lost and no station shows a road fault: line, paint, junction mouths and the big landmarks read
as themselves (Ballaugh Bridge and the Raven, the Bedstead footbridge, Barregarrow, the Mountain Mile blocks,
Keppel Gate). As in round 1 the faults are at the edge and just beyond it, and they repeat.

**The most repeated faults in round 2 (SEEN):**

1. **Faceted lumps and blocky hedge forms (12 stations).** Hedge banks and shrub masses drawn as big smooth
   humps with hard facets, stepped tops or box-like blocks: 1105, 3210, 6071, 8130, 18265, 19325, 22300,
   24324, 33532, 34624, 36661, 60234. Not yet in work (the handoff lists it as next, QA edge 2).
2. **Too open: lawn or parkland where the films show a hedge, a bank or scrub (10 stations).** The opposite of
   round 1's top fault, and now the bigger one: a mown, striped or park-like lawn with planted round trees,
   or a bare low wall, where the films show a hedge at the verge, a rough bank or gorse scrub. 250, 7121,
   12070 L, 13210, 14240, 18265, 21375, 31510, 55840, 58055.
3. **Edge of the wrong kind (8 stations).** Hedge where the films show a wall or a bank (15205 R, 16285 R,
   17160 R); a wall where they show a hedge (11100 L, 33532 R, 34624 L); a rail or fence where they show a
   hedge (14240 R, 6071 R).
4. **Flat hedge walls, too tall or streaked (6 stations).** One flat dark face 2.5-4 m high, sometimes with
   pale slash marks: 5190 L, 10145 R, 17160 R, 25475 L, 28512 L, 57025 R. Several may already be lower in
   0.40.22 (T-128); the form is T-131's.
5. **Buildings the wrong colour or form (6 stations).** Saturated pastel blue, yellow, pink and olive render
   where the films show white and cream (4300, 23394, 38705); a plain grey three-storey box (7121); an orange
   house (8130); Barregarrow chapel drawn as a house (20325).
6. **Race-week dressing missing or in the wrong form (6 stations).** 20325 (yellow barriers), 27493 (blue
   sheeting), 28512 (scaffold stand), 32515 (blue boards over the red-white blocks), 39830 (banner as a plain
   orange slab), 45829 (blue air barrier drawn long, its stone wall missing).
7. **Bank ground (6 stations).** Lichen-grey, camouflage-patched or zigzag-ridged bank faces: 15205, 46794,
   47812, 51925, 55010, and the Creg approach.

Next: far sea a wide saturated blue band (4: 47812, 51130, 55010, 55840; T-064); stray crossed cards and
palm-like plants (3: 19325, 26607, 55840); gorse belt missing on a bank top (2: 41617, 55010); black-white kerb
blocks where the films show a plain kerb (2: 23394, 26607 L, the latter in deep shade).

**Round 1's repeated faults in 0.40.21 (these stations, not round 1's):**

| Round 1 fault | Round 1 count | Round 2 count | Note |
| --- | --- | --- | --- |
| Edges too tall or closed | 11 | 6 | Fewer, and the 1.2 m eye accounts for part. T-128's 8.75 km is not in 0.40.21 |
| Bank ground | 10 | 6 | Zigzag and camouflage patches persist on the Mountain and the Creg banks |
| Faceted lumps | 9 | 12 | **The most persistent fault**; nothing in 0.40.21 or 0.40.22 addresses it |
| Trees missing, wrong kind, slats | 7 | 4 (+ slats at most wooded stations) | Parkland round trees on open slopes (18265, 58055); broadleaf for spruce at 14240 |
| Buildings wrong kind or colour | 7 | 6 | Colour saturation is the common thread |
| Garden walls wrong kind | 6 | 4 | 11100 L, 27493 parapet, 34624 L, 40680 R colour |
| Barriers wrong form | 5 | 6 | Mostly missing runs, not wrong texture |
| Kerbs | 4 | 2 | |
| Mountain verges lawn | 5 | (not counted) | T-127, T-130 |

## All 60 stations

Film times: 2023 / car 2022, seconds (rounded). L and R are the driver's left and right.

| Station (m) | Place | Score | Finding (SEEN unless marked) | Films |
| --- | --- | --- | --- | --- |
| 250 | Glencrutchery Road, start | 2 | R: low wall, white pier and open lawn to a big house; both films a continuous clipped hedge about 2 m at the pavement. | 19.0 / 31.2 |
| 1105 | Bray Hill, lower | 2 | L: faceted green humps on a bank; films a dense hedge and trees about 2.5 m. R white wall and houses fair. | 34.1 / 100.9 |
| 2130 | Quarterbridge Road | 1 | Low rubble walls and trees agree. R 2023 hedge on the wall top not drawn. Crowns slats. | 62.4 / 168.9 |
| 3210 | Braddan to Union Mills | 2 | L: flat verge with dark box shrubs; both films a steep grass cutting bank 2-3 m with hedge on top. | 91.1 / 233.9 |
| 4300 | Union Mills | 2 | R: saturated sky-blue and yellow semis behind a mown hedge band; films white and cream render behind low walls and clipped hedges. | 113.9 / 294.9 |
| 5190 | Ballahutchin Hill | 2 | L: one flat clipped hedge face about 3 m; films an untrimmed hedge about 2 m. R black-white kerbs agree (2023). | 128.4 / 340.4 |
| 6071 | Glen Vine, east | 2 | L: faceted hedge humps over the boards. R: brown close-board fence and a cream gate on lawn; 2022 hedge on a stone-faced bank. | 142.3 / 390.9 |
| 7121 | Crosby, east | 2 | R: low wall and open lawn rising to park trees; both films a tall overgrown hedge bank. Ahead R a plain grey three-storey box. | 158.3 / 470.5 |
| 8130 | Crosby to Wagon & Horses | 2 | Faceted humps both sides; a bare scaffold tower L and an orange-brick house ahead, in neither film. | 172.9 / 529.5 |
| 9140 | The Highlander, approach | 1 | Grey rendered wall R is real (survey 9,121-9,145 R, both films). Hedges dark and dense; agree. | 188.2 / 582.8 |
| 10145 | Appledene | 2 | R: a flat hedge wall about 4 m with pale slash marks; films an overgrown hedge with trees, softer and lower. | 209.7 / 640.6 |
| 11100 | Harold's | 1 | Stone barns R fair. L long rubble wall where films show a low hedge and trees; R white rendered wall, 2022 peach. | 228.6 / 691.1 |
| 12070 | Ballacraine approach | 1 | Tree tunnel agrees; L opens to a field and a far hill where films show trees close. | 243.8 / 745.6 |
| 13210 | Doran's Bend | 2 | R: striped mown parkland with planted trees; films a grass bank, an untrimmed hedge and trees. L timber fence fair. | 271.2 / 811.1 |
| 14240 | Laurel Bank | 2 | R: dark post-and-rail on open lawn; both films a clipped hedge about 1.5 m at the pavement. Spruce backdrop broadleaf. | 297.3 / 866.6 |
| 15205 | Glen Helen | 2 | L: bank lichen-grey with brown blotches; films fern and grass. R: clipped hedge where 2022 shows a mossy stone wall about 0.8 m. | 319.7 / 919.1 |
| 16285 | Lambfell | 2 | R: clipped hedge about 1.3 m; films a rough grass bank with gorse. L cream wall runs long (survey: garden walls to 16,305 only). | 349.5 / 983.4 |
| 17160 | Cronk-y-Voddy cross | 2 | R: dark hedge face 3-4 m hides the cottages for about 25 m; 2022 low stone garden walls. From 17,190 on it is right (second sheet). | 364.1 / 1025.9 |
| 18265 | Drinkwater's | 2 | L: mown parkland with many round trees; films a wide rough verge falling to scrub and gorse, open to the sea. R hedge top stepped. | 382.8 / 1081.9 |
| 19325 | Handley's approach | 2 | L: big faceted humps with red-brown crossed cards sticking out; films an untrimmed hedge about 1.8 m. | 404.3 / 1137.0 |
| 20325 | Barregarrow | 2 | L: the chapel drawn as a two-storey house; films a gable to the road with arched windows. R 2023 yellow barriers not drawn. | 421.1 / 1186.8 |
| 21375 | 13th Milestone approach | 1 | L too open (low scrub); films hedge and ivy-clad trees. R leaning trees set back from the bank top. | 446.0 / 1242.4 |
| 22300 | Kirk Michael, south | 2 | Hedges both sides drawn as blocky boxes with stepped tops; films soft overgrown hedges and trees about 3 m. | 466.0 / 1292.0 |
| 23394 | Kirk Michael village | 2 | Pink, turquoise and strong blue houses; films white and cream. L white kerb blocks; films a plain kerb, double yellow. | 488.9 / 1350.1 |
| 24324 | Rhencullen | 1 | Rubble wall, black-white kerbs L and houses agree. L hedge behind the wall lumpy. | 505.7 / 1419.1 |
| 25475 | Birkin's to Alpine | 1 | Tunnel agrees. L hedge face with pale slash marks. | 527.0 / 1477.3 |
| 26607 | Alpine | 1 | Tunnel agrees. L pale crossed cards on the bank; L black-white kerb (2023 in deep shade, not confirmed). | 547.1 / 1547.1 |
| 27493 | Ballaugh Bridge | 2 | Raven and bridge read well. Parapets drawn as smooth concrete; films dark rubble under the white rails. R blue sheeting (both films) not drawn. | 568.1 / 1587.1 |
| 28512 | Ballacrye | 2 | L hedge about 3 m; films clipped about 1.5 m. R scaffold stand with banner behind the hedge, in both films, not drawn. | 584.7 / 1647.3 |
| 29531 | Quarry Bends exit | 1 | Rubble wall and black-white kerbs R agree; Sulby sign agrees. L yellow barrier where 2023 shows a dark rail. | 601.8 / 1698.2 |
| 30490 | Sulby Straight | 1 | R yellow barrier on the wall; 2023 has none (race-week choice). Trees agree. | 619.6 / 1747.2 |
| 31510 | Sulby Straight, Sulby end | 1 | R open lawn to grey houses; films a hedge about 1.5 m before the bungalows. L hedge box blotchy. | 634.5 / 1800.9 |
| 32515 | Ginger Hall | 2 | Second sheet at 32,570: R blue boards where both films show red-white blocks; L white rail fence drawn as a low white wall. | 657.8 / 1861.4 |
| 33532 | Kerrowmoar | 2 | R: a pale grey stone wall about 3 m right at the road, then faceted hedge blocks; both films a tall clipped hedge. | 680.8 / 1916.2 |
| 34624 | Glen Tramman | 2 | L: sandstone rubble wall; films clipped hedges (2023) and a timber fence (2022). R hedge-bank top smooth humps. | 700.9 / 1970.7 |
| 35642 | Churchtown | 1 | L wire fence and field agree. R hedge clipped about 1 m; films untrimmed about 2 m on a bank. | 723.4 / 2019.6 |
| 36661 | Milntown approach | 1 | Blue sheeting R agrees (2023). L hedge face lumpy with yellow patches. | 743.6 / 2070.0 |
| 37655 | Schoolhouse Corner | 1 | Blue sheeting, red-brick school and low hedge agree. L hedge blotchy. | 761.9 / 2134.3 |
| 38705 | May Hill | 2 | L boards cover the white wall with piers that 2023 shows bare. R beige brick terrace with one olive and one strong yellow front; 2022 pale blue and pale yellow. | 792.9 / 2214.4 |
| 39830 | Waterworks | 1 | Kerbs and hedge agree. L banner (2023) drawn as a plain orange slab; R cutting smooth where films show rock, fern and gorse. | 827.6 / 2284.8 |
| 40680 | Tower Bends | 2 | R rubble wall orange-brown about 2 m; films grey slate about 1.3 m. L a row of tall cypress cards; films gorse and scrub. | 851.2 / 2335.5 |
| 41617 | Joey's approach | 2 | L bank a smooth tube with two lone gorse clumps; films a continuous flowering gorse belt (2022: stone wall then gorse). | 876.8 / 2381.2 |
| 42637 | Guthrie's approach | 1 | Wall on the bank, fence and plantation agree. Grey wrapped bales R not in either frame here. | 895.7 / 2424.5 |
| 43655 | Mountain Mile | 0 | Red-white blocks and white wall L, fence and posts R, the valley: agree. | 920.0 / 2473.0 |
| 44810 | Mountain Mile, upper | 1 | Bank and fence L agree. R a thin black curve over the moor again (round 1 at 44,301). | 937.9 / 2516.5 |
| 45829 | Mountain Box | 2 | L: blue air barrier runs about 40 m (survey 45,807-45,826 L, 19 m) and the low stone wall before it is not seen. | 952.7 / 2562.2 |
| 46794 | Black Hut approach | 1 | Fences agree. L bank camouflage two-tone patches. | 972.2 / 2608.6 |
| 47812 | Verandah | 1 | Stone revetment R agrees. Bank patches; sea a wide saturated band (2023 a thin haze). | 991.5 / 2656.0 |
| 48932 | Graham Memorial approach | 2 | L a steep 3-4 m cutting bank; 2023 the land falls away to the sea on the L (ESTIMATED: alignment may be out, 2022 in fog). | 1012.9 / 2707.5 |
| 50055 | Hailwood Rise | 1 | Posts and fences agree. | 1037.9 / 2761.6 |
| 51130 | Brandywell | 1 | Valley view good. L dark timber hut on the bank, not in the 2023 frame. Sea band. | 1059.0 / 2808.3 |
| 51925 | Duke's approach | 1 | Agrees; bank stripes L. | 1073.0 / 2844.1 |
| 52839 | Windy Corner approach | 1 | Wall and posts agree. Far fields lime with a yellow-orange field (round 1 at 53,469). | 1092.0 / 2884.8 |
| 54054 | Keppel Gate | 1 | Black bales and posts agree. White box beside the bales (2023) drawn as a red box and a far hut. | 1113.6 / 2937.7 |
| 55010 | Kate's to the Creg | 2 | Both banks ridged zigzag faces about 1.5 m, no gorse; films heather and flowering gorse L, a low hedge R open to the fields. Sea band. | 1135.5 / 2985.0 |
| 55840 | Creg to Brandish | 2 | R park trees and a white gate on lawn; films an untrimmed hedge and fields with cattle. L palm-like cards; sea a wide band. | 1155.5 / 3028.5 |
| 57025 | Brandish approach | 2 | R one flat even hedge face about 2.5 m; films about 1.5 m, uneven, with gorse. L verge and farm agree. | 1173.4 / 3085.0 |
| 58055 | Hillberry approach | 2 | L mown parkland with round trees in rows; films a rough grass bank with hawthorn and long grass. R open lawn where films show scrub and wind-bent trees. | 1191.8 / 3137.6 |
| 59115 | Bedstead | 1 | Footbridge reads very well. R boards in place of 2023 blue sheeting and 2022 yellow barriers. | 1218.7 / 3202.9 |
| 60234 | Glencrutchery Road | 1 | R stone wall and white houses agree; the clipped hedge on the wall top (2023) not drawn. L faceted shrubs. 2022 frame is at Governor's. | 1259.2 / (none) |

## The 15 worst places

Ranked by how much they show from the driver's seat.

1. **7,121 Crosby, east (2).** R: a low stone wall and an open lawn rising to round park trees, and ahead R a
   plain grey three-storey box with no detail. Both films show a tall overgrown hedge bank about 2.5 m on the
   R (2023 158.3 s; 2022 470.5 s), with the castellated stone building and terraced houses of Crosby ahead.
   Fix: hedge bank on the R from the films; check the grey box's building row and its style (ESTIMATED: a map
   outline styled by rule). Lanes `edge`, `objects`.
2. **33,532 Kerrowmoar (2).** R: a pale grey stone wall about 3 m right at the kerb, then a run of faceted
   hedge blocks. Both films show a continuous tall clipped hedge on the R (2023 680.8 s; 2022 1,916.2 s); the
   tall grey wall in 2022 is on the L. Fix: check the R edge rows near 33,530 (ESTIMATED: a building's
   boundary wall or a wall row on the wrong side). Lane `edge`.
3. **18,265 Drinkwater's (2).** L: mown parkland with many round broadleaf trees and a white bungalow. Films: a
   wide rough verge falling to scrub and gorse, open to the sea; a few wind-bent trees (2023 382.8 s; 2022
   1,081.9 s). Survey: open_grass and sod_bank on the L from 18,087 to 18,340. Fix: no field trees on rows the
   films read as open moor-edge grass; rough grass, not lawn. Lanes `edge`, `far`.
4. **58,055 Hillberry approach (2).** Both sides open mown parkland with rows of round trees; films a rough
   grass bank with hawthorn and long grass on the L, scrub and wind-bent trees on the R (2023 1,191.8 s;
   2022 3,137.6 s). Same family as 18,265 and 55,840. Lanes `edge`, `far`.
5. **13,210 Doran's Bend (2).** R: a striped mown lawn with planted trees. Survey 13,160-13,330 R: grass verge,
   low bank, hedge, ivy-clad trees, bracken hillside; films agree (2023 271.2 s; 2022 811.1 s). Fix: the
   hedge_bank row (13,188-13,254 R) drawn, and rough ground beyond, not lawn. Lane `edge`.
6. **14,240 Laurel Bank (2).** R: a dark post-and-rail fence on open lawn with a cream house; both films a
   clipped hedge about 1.5 m at the back of the pavement (2023 297.3 s; 2022 866.6 s). The spruce behind (2023)
   is broadleaf (round 1 at 13,840). Lane `edge`.
7. **4,300 Union Mills (2).** R: saturated sky-blue and strong yellow semis set back behind a mown hedge band
   and a yellow railing. Films: white and cream render, one pale blue-green house (2022), behind low stone
   walls, clipped hedges and gate piers (2023 113.9 s; 2022 294.9 s; survey 4,295-4,352 R). Fix: render colours
   nearer white and cream, pale tints desaturated; garden walls and hedges at the pavement. Lanes `objects`,
   `edge`.
8. **23,394 Kirk Michael village (2).** Pink, turquoise and strong blue house fronts and white kerb blocks on
   the L. Films: white and cream terraces, a dark stone hall with arched windows, a plain kerb with double
   yellow lines (2023 488.9 s; 2022 1,350.1 s). Same colour fault as 4,300 and 38,705. Lanes `objects`, `road`
   (kerb, needs a reason in `docs/windows-findings.md`).
9. **10,145 Appledene (2).** R: a flat hedge face about 4 m with pale slash marks over it, reading as a
   painted wall. Films: an overgrown hedge with trees, broken outline (2023 209.7 s; 2022 640.6 s). Same face
   at 25,475 L. Fix: the slashes are ESTIMATED to be `photo_hedge_masses` patches (handoff: `amp` 0.4 is the
   dial); and a broken top. Lane `edge` (T-131's form work).
10. **27,493 Ballaugh Bridge (2).** The Raven and the bridge read well, but both parapets are smooth pale
    concrete; films show dark rubble stone under the white railings. The blue sheeting along the R, in both
    films (2023 568.1 s; 2022 1,587.1 s), is not drawn. Lanes `edge` (parapet), `objects` (dressing).
11. **55,010 Kate's to the Creg (2).** Both banks are ridged zigzag faces about 1.5 m with no gorse. Films:
    heather and a flowering gorse belt on the L; on the R a low hedge about 1 m open to the fields and the sea
    (2023 1,135.5 s; 2022 2,985.0 s). The sea is a wide bright band; 2023 a thin haze. Lanes `edge` (bank,
    gorse), `far` (sea, T-064).
12. **17,160 Cronk-y-Voddy cross (2).** R: a dark hedge face 3-4 m for about 25 m hides the cottages. Survey
    17,154-17,180 R has `hedge_bank high` from 2023 over car 2022's `garden_wall_low` (17,156-17,198); 2022
    1,025.9 s shows low stone garden walls. The second sheet at 17,190 is right: low wall with ivy, white
    cottages. Fix: garden wall wins here. Lane `edge` (T-131 list).
13. **22,300 Kirk Michael, south (2).** Hedges on both sides drawn as blocky boxes with stepped, faceted tops;
    films soft overgrown hedges and trees about 3 m (2023 466.0 s; 2022 1,292.0 s). The clearest case of the
    faceted-lump fault. Lane `edge`.
14. **32,515 Ginger Hall (2), confirmed at 32,570.** R: blue boards run where both films show red-white barrier
    blocks (2023 659.3 s; 2022 1,864.4 s); L: white tubular rails drawn as a low white wall. Lane `objects`.
15. **45,829 Mountain Box (2).** L: the blue air barrier runs about 40 m; survey (2023) has it 45,807-45,826 L
    and a low dry-stone wall with delineators before it (45,714-45,810 L), which is not seen. ESTIMATED: the
    barrier stretched or the wall hidden behind it. Lane `objects`.

Close behind: 20,325 Barregarrow chapel drawn as a house (building row 20,352 L is `church`, so the form, not the
data, is wrong); 40,680 Tower Bends (orange-brown wall and a row of cypress cards, round 1's 40,390 fault next
door); 3,210 (missing cutting bank L); 41,617 (no gorse belt); 28,512 Ballacrye (scaffold stand); 55,840.

## New places for T-131 (hedge where the films show another kind)

One line each; SEEN in the frame named.

- 15,205 R: clipped hedge drawn; 2022 919.1 s a mossy dry-stone wall about 0.8 m (survey 15,014-15,262 R car
  2022 stone_wall against 15,184-15,243 R 2023 hedge).
- 16,285 R: clipped hedge drawn; both films a rough grass bank with gorse (survey 16,200-16,274 R sod_bank;
  16,229-16,305 R hedge_bank won).
- 17,160 R: hedge_bank high (17,154-17,180, 2023) drawn 3-4 m; 2022 1,025.9 s low garden walls.
- 35,642 R: clipped hedge about 1 m; films an untrimmed hedge on a grass bank about 2 m (same kind, wrong form).

The reverse (wall or fence drawn where the films show a hedge), for whoever takes edge kinds next: 11,100 L,
14,240 R, 33,532 R, 34,624 L, and 6,071 R (fence from a 2022 row where 2023 shows a hedge on a stone face).

## What is clearly good: do not break it

All SEEN against at least one film.

- The road everywhere: line, paint, junction mouths. No road fault at any station.
- The Mountain Mile's red-white blocks and white wall, posts and fence (43,655); the wall on the bank at
  Guthrie's approach (42,637); the stone revetment at the Verandah (47,812); Keppel Gate's bales (54,054).
- Marker posts and wire fences across the Mountain (44,810-52,839).
- The Bedstead footbridge (59,115): form and colour very close.
- Ballaugh: the Raven, its lettering and the bridge railings (27,493).
- Rhencullen: rubble wall, black-white kerbs on the L and the houses (24,324).
- Quarry Bends exit: rubble wall, kerbs, the Sulby sign (29,531).
- Cronk-y-Voddy cross from 17,190: the low ivied wall and white cottages.
- The grey rendered wall at the Highlander (9,140) and the stone barns at Harold's (11,100).
- Milntown and Schoolhouse: the blue sheeting and the red-brick school (36,661, 37,655).
- Tree tunnels at Ballacraine, Birkin's, Alpine, the Sulby Straight (density and enclosure right).

## Actions by lane

Ranked within each lane by how much they would lift tonight's drive. The overall top ten are marked **[1]** to
**[10]**. **(1 h)** marks one small enough for an hour.

### edge

1. **[1] Replace the faceted lumps and blocky hedge tops.** 12 stations this round, 9 in round 1, the most
   persistent fault, and not yet in work: broken, rounded outlines in place of polygon humps and stepped
   boxes. 1105, 3210, 6071, 8130, 18265, 19325, 22300, 24324, 33532, 34624, 36661, 60234 (and round 1's list).
   (T-013, T-091.)
2. **[2] Close the over-open edges.** Hedge or rough bank where the films show one and the model draws lawn or a
   bare low wall: 250 R, 7121 R, 13210 R, 14240 R, 31510 R, 1105 L, 3210 L (cutting bank), 21375 L. Check first
   why `hedge_bank` rows at 13,188-13,254 R and 7,1xx R are not drawn (ESTIMATED: a lower-priority row or a
   parkland rule winning).
3. **[3] No field trees or mown lawn on open moor-edge rows.** 18265 L, 55840 R, 58055 both sides, 40680 L
   (cypress cards): rough grass and scrub instead. (T-121's rule widened from cards to 3D trees; ESTIMATED.)
4. **[6] Edge kinds both ways.** The T-131 list above, and the reverse list. 17,160 R (garden wall wins) is
   **(1 h)**.
5. **[8] Gorse belts and bank ground.** Continuous gorse on bank tops at 41617 and 55010 (and round 1's 48375);
   no zigzag or camouflage faces at 46794, 47812, 51925, 55010; lichen-grey at 15205 L. (T-013, T-116.)
6. **Pale slash marks on hedge faces** at 10145 R and 25475 L: try `photo_hedge_masses` `amp` lower. **(1 h)**
7. **Walls' material.** Ballaugh Bridge parapets dark rubble under the rails (27493); Tower Bends R grey slate
   about 1.3 m (40680, also round 1's 40390). (T-090.)

### objects

1. **[4] Render colours from the films.** Desaturate the pastel render (sky-blue, pink, turquoise, strong
   yellow, olive) toward the white, cream and pale tints the films show: 4300, 23394, 38705. ESTIMATED to be
   one palette change in the building style. **(1 h)** for the palette; check against the films after.
2. **[5] Race-week dressing the films confirm.** Blue sheeting R at Ballaugh Bridge (27493); red-white blocks in
   place of blue boards at Ginger Hall R (32515-32570); the scaffold stand with banner R at Ballacrye (28512,
   both films); yellow barriers R at Barregarrow (20325); the air barrier at the Mountain Box to its 19 m and
   the stone wall before it (45829). Each is **(1 h)** if the dressing rows exist. (T-105.)
3. **[7] Building forms.** Barregarrow chapel (20,352 L, `church`) drawn as a gable-on chapel with arched
   windows (20325); the grey three-storey box at Crosby (7121); the orange-brick house ahead at 8130; the
   scaffold tower at 8130 L (in neither film: check its row). (T-123.)
4. **Small objects.** The dark hut on the bank at Brandywell (51130), the grey bales at 42637, the white box at
   Keppel Gate (54054), the banner at Waterworks as a printed banner, not a plain slab (39830).

### far

1. **[9] The far sea's width and colour** at 47812, 51130, 55010, 55840 (round 1: 53469, 54640, 55380): a thin
   hazy line, not a wide saturated band. Waits for the drive (T-064), but it now shows at 7 stations in two
   rounds.
2. **[10] The black curve over the moor** at 44810 (round 1 at 44301) and the yellow-orange field at 52839
   (round 1 at 53469): find the far-land strip or wall line drawn black. **(1 h)** to find.
3. **The Graham Memorial approach (48932):** check the L ground against a second 2023 frame (the model has a
   tall cutting bank where 2023 looks open to the sea).

### road

1. **Kerb blocks where the films show a plain kerb:** 23394 L (white blocks; double yellow lines in both
   films). 26607 L to be checked in a lit frame. Needs a reason in `docs/windows-findings.md` before any
   change. (T-109.)

### platform

1. **Film alignment:** the 2022 frame at 60,234 is at Governor's (the known end of that film); 48,932 may be out
   on the 2023 film. No other station needed stepping this round.

## What could not be checked

- Anything that needs game light: shadows, weathering, how colours sit on the projectors. Colour judgements are
  from the offline render and may be a shade out (ESTIMATED).
- Sign faces.
- Only two stations had a second sheet (32,570, 17,190), because of the hour: the other 13 worst places rest on
  one sheet plus the survey and build rows named. Heights were read from frames, not measured with
  `tools/edge_height_audit.py`.
- On the Mountain (44,810-54,054) the 2022 frames are in fog; 2023 carried those stations.
- Small objects between stations are not covered.
- 0.40.22 (T-124, T-127, T-128, T-129 merged) was not rendered: some of the too-tall hedges above may already be
  lower there.
