# QA: the whole lap against the films, lap 0.40.20 (T-126)

Read-only QA session, 20 Dec 2026. Build: `out/backup/build_lap_v0.40.20`.
Method: 60 stations, about one every km. At each one the offline render (`tools/render_offline.py`, triple
screen, 1280 x 720, eye 0.9 m) was set beside one frame from each of two films at the same place, found with
`tools/film_survey.py` alignment. Films (observation only, nothing copied or committed): the 2023 onboard
(`video_2023`) and the April 2022 car film (`video_car2022`). All times are film seconds. The sheets are in
`work/qa_lap/` (private). For 19 stations a second sheet 40 m on was made to confirm the finding.

**SEEN** means looked at in the render and in at least one film frame. **ESTIMATED** means a judgement: a
height read from a frame, which data row an object comes from, or a fix not yet tried.

Not reported as faults (known limits of the offline render, or Chris's decisions): no shadows or game lighting,
walls' weathering, sign atlas pictures, plain far sea and sky, and the absence of crowds, cars, marshals, flags
and bunting. Where the two films differ (race week against an ordinary day), the model is not marked down.

Score: **0** agrees with the films; **1** small faults a driver would hardly notice; **2** a fault a regular
would notice; **3** the place does not read as itself.

## Summary

| Score | Stations |
| --- | --- |
| 0 | 1 |
| 1 | 28 |
| 2 | 29 |
| 3 | 2 |

No station is lost: road, line, paint and the big landmarks (grandstand, Parliament Square, Sulby church,
Creg-ny-Baa, the Bungalow, Guthrie's, the Gooseneck) all read as themselves. The faults are at the edge and on
the banks. They repeat, so a few fixes in the generators would lift many places at once.

**The five most repeated faults (SEEN):**

1. **Edge too tall or too closed (11 stations).** A 2-4 m hedge or wall where the films show a low hedge, a
   bank, a wire fence or an open field. The view out of the road is lost. 4850, 16800, 19010, 21740, 37171,
   40390, 13840, 30040, 32080, 34115, 53469. (The opposite, a hedge missing on an open lawn, at 4 more:
   5530, 21010, 24720, 26984.)
2. **Bank ground wrong (10 stations).** Lichen-grey or zigzag-striped bank textures, flat pale terraces, and
   stray dark slabs or crossed plant cards stuck on the bank. 14640, 15770, 17520, 43010, 44301, 46338,
   48375, 51640, 54640, 59870.
3. **Faceted lumps (9 stations).** Shrubs and hedge-bank tops drawn as big smooth polygon humps with hard
   facets. 3750, 7630, 10640, 19010, 26230, 32950, 39270, 56300, 58360.
4. **Trees missing, the wrong kind, or cut-out slats (7 stations).** 620, 1590, 13840, 14640, 19640, 36152,
   57750.
5. **Buildings the wrong kind or colour, or missing (7 stations).** 3750, 6612, 7630, 23928, 28003, 32080,
   58360.

Next most common: garden walls the wrong kind (6: 1590, 7630, 23928, 28003, 39270, 40390); Mountain verges a
smooth lawn (5: 42264, 45320, 47250, 50620, 43010); race-week barriers the wrong form (5: 9650, 11560, 12580,
35133, 55380); far land and sea too saturated or the wrong shape (5: 44301, 46338, 53469, 54640, 55380);
black-white kerbs where the films show none (4: 23928, 26984, 29022, 59870).

## All 60 stations

Film times: 2023 / car 2022, seconds.

| Station (m) | Place | Score | Finding (SEEN unless marked) | Films |
| --- | --- | --- | --- | --- |
| 620 | St Ninian's | 1 | L: row of mature trees beyond the fencing missing. | 25.4 / 59.0 |
| 1590 | Quarterbridge Road | 1 | R: red-brown brick wall and piers drawn as grey rubble. Crowns read as slabs (T-092). | 42.8 / 128.5 |
| 2670 | Braddan Bridge | 2 | R: blue sheeted fence; 2023 the grey stone parapet, then a railing. Known (T-087, T-093, T-097). | 78.9 / 202.3 |
| 3750 | Snugborough | 2 | R: faceted shrub lumps where films show a wide grass verge, a utility box and willows. L houses too close. | 100.0 / 261.7 |
| 4850 | Ballahutchin | 3 | L tall ivied wall about 2 m against a low rubble wall about 0.8 m and a gate; R 3 m hedge against a verge, wire fence and open field. | 123.1 / 324.4 |
| 5530 | Elm Bank | 2 | R: open mown lawn where films show a hedge bank with trees. | 133.5 / 357.3 |
| 6612 | Glen Vine | 2 | R: two-storey white terrace on the pavement against low whitewashed cottages behind a garden bank. L: white bungalows against a close-board fence and conifers. | 150.7 / 438.4 |
| 7630 | Crosby approach | 2 | R: clipped hedge against low white rendered walls with black railings. L: plain white box in the field. | 165.6 / 500.9 |
| 8630 | Wagon & Horses | 0 | Rubble wall and tree belt agree. | 180.0 / 555.9 |
| 9650 | Greeba Castle | 1 | Barriers follow the other race film; 2023 has none (not a fault). Blue fence texture crumpled and saturated. | 200.0 / 612.4 |
| 10640 | Greeba Bridge approach | 1 | L bank top drawn as faceted humps; films a tall tree and conifer line. | 219.8 / 667.3 |
| 11560 | Gorse Lea | 2 | Air fence (red, white lettering in 2023) drawn as a plain rust slab, and runs past its 2023 end at 11,539. | 236.0 / 715.8 |
| 12580 | Ballaspur | 2 | R: films a continuous red-white barrier over 100 m; model a short run with gaps and a black tyre roll. | 258.6 / 776.5 |
| 13840 | Laurel Bank | 2 | Backdrop dark spruce drawn as lime broadleaf cut-outs. R: clipped hedge where films show a grass verge. | 286.8 / 845.0 |
| 14640 | Black Dub | 1 | Blue fence good. L bank lichen-grey with thin conifer cards; films fern and long grass. | 307.1 / 888.6 |
| 15770 | Sarah's Cottage | 1 | Cottage fair. R bank lichen-grey with palm-like plants. | 337.0 / 954.6 |
| 16800 | Cronk-y-Voddy | 3 | Both sides 2-4 m clipped hedge walls; films a low hedge on a bank and open fields (L), a grass bank with gorse (R). | 358.4 / 1008.4 |
| 17520 | Molyneux's | 2 | L bank: dark crossed plant cards stick out like broken flags. | 369.8 / 1043.5 |
| 19010 | Handley's | 2 | R: 4 m solid ivy hedge against an open grass bank, trees, a drive with a grassy island. | 397.0 / 1120.0 |
| 19640 | McGuinness's | 2 | R: line of mature ash trees on the bank missing (both films). | 409.6 / 1153.1 |
| 21010 | Barregarrow bottom | 2 | R: bare lawn and wire fence where films show a low hedge and scrub. | 437.9 / 1223.1 |
| 21740 | Cronk Urleigh | 2 | Pale canyon: R white wall about 2.5 m where films show dark slate rubble about 1 m; L white wall too tall. | 454.0 / 1261.7 |
| 22860 | Kirk Michael | 1 | R: tall grey bar palisade against a lower dark mesh fence. L: lone wall block. | 478.3 / 1322.8 |
| 23928 | Rhencullen approach | 2 | R: saturated sky-blue house and a white picket fence; films slate terrace and low whitewashed walls. L black-white kerb. | 498.0 / 1395.6 |
| 24720 | Birkin's | 1 | L: open lawn under trees; films a dense hedge to the verge. | 514.3 / 1440.1 |
| 26230 | Alpine | 1 | R hedge bank faceted lumps with grey triangles. 2022 frame not the same place. | 539.7 / 1523.7 |
| 26984 | Ballaugh approach | 2 | L pavement and black-white kerb, scattered shrubs; 2023 dry verge and 2 m hedges. R lone wall cube. | 553.7 / 1563.6 |
| 28003 | Ballaugh, leaving | 2 | R: cream rendered house at the road edge missing; wall stone-coursed. | 576.3 / 1620.7 |
| 29022 | Ballacrye to Quarry Bends | 2 | R: green direction signs at a hedge opening missing. L black-white kerb and yellow barrier. | 593.4 / 1673.9 |
| 30040 | Quarry Bends | 1 | Kerbs agree. L mown lawn against rough grass; R wooded bank drawn as a flat hedge wall. | 611.7 / 1724.2 |
| 30940 | Sulby crossroads | 1 | Church good. L yellow barrier run where 2023 shows a low hedge. | 626.5 / 1770.6 |
| 32080 | Sulby | 2 | R: bungalow blue-grey with slate; 2023 beige render, brown tile hipped roof. L flat hedge wall against trees. | 643.8 / 1833.0 |
| 32950 | Kerrowmoar | 1 | Dark green box juts from the hedge top. L faceted lumps. | 668.1 / 1885.6 |
| 34115 | Glen Tramman approach | 1 | L closed shrub mass; 2023 trees with an open field behind. | 692.0 / 1946.7 |
| 35133 | Churchtown | 1 | R air fence drawn as concrete-looking blocks. | 713.9 / 1995.0 |
| 36152 | Milntown approach | 1 | Films a tunnel of tall ash both sides; L drawn low and open. | 733.0 / 2044.8 |
| 37171 | Milntown junction | 2 | L: 1.8 m hedge on the pavement; films a low hedge, wide verge, a tree, a bench, a grit bin. | 752.9 / 2099.7 |
| 38140 | Parliament Square | 1 | Good. One plain grey panel by the Swan, in neither film. | 775.7 / 2170.1 |
| 39270 | Stella Maris | 1 | R: rubble wall; 2022 a smooth rendered wall. | 807.9 / 2254.1 |
| 40390 | Tower Bends | 2 | R: orange 2 m wall with spiky coping; 2022 grey mossy wall about 1.2 m. L open parkland against scrub and gorse. | 844.9 / 2318.2 |
| 40970 | Gooseneck | 1 | Shelter and wall good. R bank uniform; films exposed slate. | 861.3 / 2352.5 |
| 42264 | Joey's | 2 | Smooth yellow-green lawn verges; films tussock, bracken, gorse, heather. Neat taut fence. | 889.6 / 2408.7 |
| 43010 | Guthrie's | 1 | Bales and store good. L bank flat pale terraces. | 904.3 / 2440.2 |
| 44301 | Mountain Mile | 2 | R: no deep valley drop; a thin black curve over the moor. L: black rectangle in the bank. | 930.5 / 2496.7 |
| 45320 | Mountain Box approach | 1 | Posts and fence good. Verges an even lawn. | 945.0 / 2539.2 |
| 46338 | Mountain Box to Black Hut | 1 | Flat pale patches on the bank top; far R a near hill where 2023 shows a valley. | 963.5 / 2587.2 |
| 47250 | Black Hut | 2 | Bright even lawn verges against straw-olive tussock and peat; posts thick and regular. | 980.3 / 2630.0 |
| 48375 | Graham Memorial approach | 2 | R: gorse belt missing; zigzag streaks in the bank texture. | 1002.3 / 2681.7 |
| 49490 | The Bungalow | 1 | Tram crossing good. R loose-stone strip missing. Floating house known (fixed for 0.40.21). | 1024.4 / 2735.5 |
| 50620 | Brandywell | 1 | Even yellow-olive lawn verges. | 1047.6 / 2785.8 |
| 51640 | Duke's | 1 | Far view good. Flat black slabs on the L bank. | 1067.8 / 2831.0 |
| 52210 | Windy Corner | 1 | Good. | 1078.5 / 2857.2 |
| 53469 | Keppel Gate approach | 1 | Box and bales good. Far valley lime with a bright yellow field. L wall high on the bank. | 1102.1 / 2912.5 |
| 54640 | Kate's Cottage | 2 | Sea a wide saturated blue band; 2023 a thin hazy line. L bank zigzag-striped. R green hut where 2023 shows a bush and a sign. | 1127.8 / 2967.2 |
| 55380 | Creg-ny-Baa | 1 | Pub, tower, barriers good. R hoarding run long and tall; 2023 low boards. | 1143.0 / 3002.9 |
| 56300 | Kate's to Hillberry | 2 | L smooth faceted mounds; films a stone-faced bank. R palm-like cards; 2023 tall grass and fern. | 1162.7 / 3054.4 |
| 57750 | Hillberry | 2 | Trees as hard-edged cut-out slats; 2023 dense round broadleaf canopy. | 1185.5 / 3120.5 |
| 58360 | Cronk-ny-Mona | 2 | R shelter a roofless stone cube; films a small hipped-roof shelter. Big clipped hedge block missing. | 1197.5 / 3155.1 |
| 59870 | Signpost to Governor's | 2 | R bank striped texture; L black-white kerb not in 2023; pale blotches on the road. 2022 frame out of place. | 1243.2 / (none) |
| 60599 | Glencrutchery Road | 1 | Grandstand and tower good. R lone stone pillar at the junction mouth. | 1265.1 / (none) |

## The 15 worst places

Ranked by how much they show from the driver's seat. Each was SEEN on the first sheet; those marked
"confirmed" were checked again 40 m on.

1. **16,800 Cronk-y-Voddy (3), confirmed.** Both sides are 2-4 m clipped hedge walls with a blocky stepped
   top on the R. The films show a low hedge about 1 m on a bank with open upland fields beyond on the L, and a
   grass bank with gorse on the R (2023 358.4 s, 359.1 s; 2022 1,008.4 s and 1,010.3 s show bare banks). The
   wide, fast, open straight reads as a lane. Fix: set the edge rows here to low hedge on bank / bank with gorse
   from the films, heights about 1 m (ESTIMATED). Lane `edge`, T-091, T-070.
2. **4,850 Ballahutchin (3), confirmed.** L: a tall ivied wall about 2 m; films a low rubble wall about 0.8 m,
   a metal field gate and open fields (2023 123.1 s, 123.7 s; 2022 324.4 s). R: a 3 m hedge with foxgloves;
   films a grass verge, a wire fence, an open field and scattered trees. Fix: re-survey both sides from 4,700
   to 5,000; low wall L, verge and wire fence R. Lane `edge`.
3. **21,740 Cronk Urleigh (2), confirmed.** A pale canyon. R: a whitewashed wall about 2.5 m runs on where the
   films show dark slate rubble about 1 m (2023 454.0 s, 454.9 s); `data/roadside_survey.csv` has the white wall
   only at 21,707-21,718 and 21,733-21,754, so the generator stretches it. L: the white wall (SEEN in both films)
   is drawn about 2.5 m against 1.2-1.5 m. Fix: check why the white wall fills the gaps; cap the height from the
   survey. Lane `edge`, T-070.
4. **19,010 Handley's (2), confirmed.** R: a 4 m solid ivy hedge behind black-white kerbs. Films: an open grass
   bank rising to scattered trees, a drive with a grassy island, a timber rail and houses (2023 397.0 s,
   397.9 s; 2022 1,120 s, 1,122 s). Fix: replace with bank, trees and the drive opening. Lane `edge`.
5. **37,171 Milntown junction (2).** L: a continuous 1.8 m clipped hedge on the pavement hides the bungalows.
   Films: a low hedge about 1 m behind a wide grass verge, with a tree, a bench and a blue grit bin (2023
   752.9 s; 2022 2,099.7 s). Fix: lower the hedge, set it back behind the verge. Lanes `edge`, `objects`
   (bench, grit bin).
6. **6,612 Glen Vine (2).** R: a plain two-storey white terrace hard on the pavement; films low whitewashed
   cottages with big chimney stacks behind a stone-based garden bank (2023 150.7 s; 2022 438.4 s). L: white
   bungalows on open lawn; films a red-brown close-board fence and conifers. Fix: building rows from the films;
   a fence edge on the L. Lanes `objects` (T-123), `edge`.
7. **7,630 Crosby approach (2), confirmed.** R: a clipped hedge; films white rendered low walls with black
   railings (2023 165.6 s, 166.2 s; 2022 500.9 s). L: a plain white box in the field. ESTIMATED to be outbuilding
   `fd2a6568` in `buildings.csv` (7,636 L, 8 m2), whose film row copies a neighbour's look. Fix: rendered wall
   with railing on the R; check or drop the box. Lanes `edge`, `objects` (T-123).
8. **13,840 Laurel Bank (2).** The backdrop is a dark spruce plantation in both films (2023 286.8 s; 2022
   845.0 s); the model draws lime broadleaf cut-outs. R: a clipped hedge right behind the kerb where films show a
   grass verge and low growth. Fix: conifer backdrop species here and at Black Dub (14,640); verge, not hedge.
   Lane `edge`, T-092, T-015.
9. **40,390 Tower Bends (2).** R: an orange-brown 2 m rubble wall with a spiky upright coping. 2022 shows a grey
   mossy wall about 1.2 m (2,318.2 s); 2023 a green hedge on a bank (844.9 s). L: open parkland with tall trees;
   films scrub and gorse on a bank. Fix: wall colour and height from the films; coping irregular. Lane `edge`.
10. **47,250 Black Hut, and the Mountain verges (2).** Bright, even lawn green on both verges; films straw-olive
    tussock moor with peat and rush (2023 980.3 s; 2022 2,630.0 s). Same at 42,264 (heather and bracken under
    the wall in 2022 2,408.7 s), 45,320, 50,620 and 43,010. Fence posts thick and regular; films thin and
    weathered. Fix: Mountain verge ground from photographs. Lane `far`, T-114, T-084.
11. **44,301 Mountain Mile (2).** R: 2023 looks down into a deep valley with hills beyond (930.5 s); the model
    has a flat moor rolling to the sea, and a thin black curve lies over it. L: a black rectangle in the cut bank.
    Fix: far terrain drop on the R; find the black curve and rectangle (ESTIMATED: a stray far-land strip and a
    drain or board). Lane `far`, T-064.
12. **11,560 Gorse Lea (2), confirmed.** The air fence (data 11,458-11,594; red with white lettering in 2023,
    234-236 s) is drawn as a plain rust-brown slab, and runs past 11,539 where 2023 shows it ending. Fix: printed
    air-fence texture; end it from the 2023 film or mark the longer run as from the other film. Lane `objects`,
    T-105.
13. **23,928 Rhencullen approach (2).** R: a saturated sky-blue house and a white picket fence between square
    piers. Films: a dark slate-stone terrace and white cottages behind low whitewashed walls, no picket fence, no
    blue house (2023 498.0 s; 2022 1,395.6 s). L: black-white kerbs; films a plain kerb with double yellow
    lines. Fix: colour and wall from the films; kerb. Lanes `objects` (T-123), `edge`, `road` (T-109).
14. **19,640 McGuinness's (2), confirmed.** R: the line of mature ash trees on the bank, in both films (2023
    409.6 s; 2022 1,153.1 s, with a green shed), is missing. Fix: tree rows from the films. Lane `edge`, T-015.
15. **54,640 Kate's Cottage (2).** The sea is a wide, bright blue band filling the view; 2023 shows a thin pale
    haze line over olive land (1,127.8 s). The L cut bank has a smooth zigzag-striped texture; films a steep
    rough bank with tussock and yellow flowers. Fix: haze and colour of the far sea and land (also 53,469 and
    55,380); bank texture. Lanes `far` (T-029, T-064), `edge` (T-116).

Close behind: 3,750 Snugborough, 32,080 Sulby (bungalow colour and roof), 56,300 (faceted mounds), 57,750
Hillberry (trees as slats), 58,360 Cronk-ny-Mona (roofless shelter, already in the buildings QA), 26,984
Ballaugh approach, 12,580 Ballaspur.

## What is clearly good: do not break it

All SEEN against at least one film.

- The road, its line, paint and the junction mouths. No station showed a road fault.
- Wagon & Horses: the rubble wall and tree belt (8,630).
- Parliament Square: the Swan, the Lezayre Road wall, the shop fronts and the barriers (38,140).
- Sulby: St Stephen's church and the barriers at it (30,940).
- Black Dub: the blue sheeted fence (14,640).
- Kirk Michael entry: the red-white blocks (22,860).
- Birkin's: the white gable at the road (24,720).
- Quarry Bends: black-white kerbs on both sides, which are real there (30,040).
- The Gooseneck shelter and wall; Guthrie's bales and store (40,970, 43,010).
- The Mountain marker posts and fences; the Bungalow tram crossing (49,490); Snaefell's outline.
- The far views at Duke's, Windy Corner and Keppel Gate (51,640-53,469).
- Creg-ny-Baa pub and tower (55,380); the grandstand, tower and pit wall (60,599).

## Actions by lane

Ranked within each lane by how much they would lift the drive. The overall top ten are marked **[1]** to **[10]**.

### edge

1. **[1] Lower or open the edges that are drawn too tall or closed.** Read heights and kinds from the films
   into `data/roadside_survey.csv`; cap hedges and walls to what is seen. Stations 16800, 4850, 19010, 21740,
   37171, 40390, 13840, 30040, 32080, 34115, 53469. Check 21,740 first: the generator stretches the white wall
   past the surveyed runs. (T-070, T-091.)
2. **[3] Replace the faceted lumps.** Shrub masses and hedge-bank tops need broken, rounded outlines, not big
   polygon humps. Stations 3750, 7630, 10640, 19010, 26230, 32950, 39270, 56300, 58360. (T-013, T-091.)
3. **[4] Fix the bank ground.** Replace the lichen-grey and zigzag-striped bank textures with rough grass, fern
   and stone; remove the stray dark slabs and crossed cards. Stations 14640, 15770, 17520, 44301, 48375,
   51640, 54640, 56300, 59870. (T-116, T-013.)
4. **[5] Trees from the films.** Add the mature tree rows at 620 and 19640; conifer backdrop at 13840 and
   14640; the ash tunnel at 36152; crowns that are not slats at 57750 and 1590. (T-092, T-074, T-015.)
5. **[7] Garden walls of the right kind.** Brick at 1590; rendered wall with black railings at 7630; low
   whitewashed walls at 23928; rendered wall at 39270; grey slate rubble at 21740 R and 40390. (T-070, T-090.)
6. **Fill the missing edges.** A hedge bank at 5530, a low hedge and scrub at 21010, a dense hedge at 24720,
   continuous hedges at 26984.

### far

1. **[2] Mountain verges as moor, not lawn.** Tussock, rush, peat, heather, bracken and gorse, in straw-olive
   colours; thinner, weathered fence posts. Stations 42264, 43010, 45320, 47250, 48375 (gorse belt), 50620.
   (T-114, T-084.)
2. **[8] Far land and sea.** The valley drop on the R at the Mountain Mile and past Mountain Box; the black
   curve over the moor at 44301; haze and colour of the far fields and sea at 53469, 54640 and 55380.
   (T-064, T-029.)

### objects

1. **[6] Buildings from the films.** Glen Vine cottages (6612), Sulby bungalow colour and roof (32080), the blue
   house at Rhencullen (23928), the cream house at the road edge leaving Ballaugh (28003), the white box at
   7630, the Cronk-ny-Mona shelter roof (58360), the houses too close at Snugborough (3750). (T-123.)
2. **[9] Race-week barriers in the right form.** Printed red air fence at Gorse Lea, ending where 2023 shows
   (11560); Churchtown air fence soft, not concrete (35133); the full barrier run at Ballaspur (12580); a
   calmer blue fence texture at Greeba Castle (9650); lower boards at Creg-ny-Baa (55380). (T-105.)
3. **Signs and stray objects.** The direction signs at 29022 (T-017). Lone wall blocks and cubes at 22860,
   26984 and 60599; the green box on the hedge top at 32950; the grey panel by the Swan at 38140; the bench and
   grit bin at 37171; the bush and sign in place of the green hut at 54640.

### road

1. **[10] Black-white kerbs only where the films show them.** Stations 23928 L, 26984 L, 29022 L, 59870 L show
   a plain kerb or a verge. They are real at 30040 (both sides), 28003 L and 26984 R: keep those. Needs a reason
   in `docs/windows-findings.md` before any paint change. (T-109.)

### platform

1. **Check the pale blotches on the road at 59,870** in the game before acting (ESTIMATED: a dappled-shade
   decal that reads as paint in the offline render). The road surface is not to change without a written
   reason.
2. **Film alignment.** The car 2022 alignment gives no usable frame past about 59,800 (the film ends at the same
   frame) and at 26,230 (wrong place). Worth fixing for later QA rounds.

## What could not be checked

- Anything that needs game light: shadows, wall weathering, how the colours sit at 120 Hz on the projectors.
  Colour judgements here are from the offline render and may be off by a shade (ESTIMATED).
- Sign faces (the offline render's atlas pictures can be wrong).
- The car 2022 frame at 26,230 (not the same place) and at 59,870 and 60,599 (the film has ended); 2023 alone
  was used there. On the Mountain some 2022 frames are in fog, so 2023 carried those stations.
- Alignment can be 20-50 m out near 58,360 and 59,870; findings there were read from features both frames share.
- Only one look each way at 41 of the 60 stations: small objects between stations are not covered.
