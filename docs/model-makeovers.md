# Model makeovers: what is flat or crude, worst first (audit of v16j, 11 Dec 2026)

Chris (11 Dec, after driving v16h): flags rigid, crowd poor, traffic lights flat; "what other models need improving?".
Read-only audit of the generators and build counts (`build/lap/*.csv`, `out/logs/build_v16j.log`). Triangle counts
from the code; counts marked ~ are estimated from slots and config.

**Cost rule.** Each kind is merged into one object per chunk and material, so more triangles inside an existing kind and
material add no objects. A new kind or material adds about one object per chunk in view, and the worst view has 33
objects to spare (1,167 of 1,200). Makeovers stay inside existing kinds and atlases.

| # | Model | Now | Count | From edge | Where | Makeover (cost) |
|---|---|---|---|---|---|---|
| 1 | Spectators | one double-sided cartoon card each (4 tris), turned 35 deg; no shadow | 37,266 | 1-5 m | `crowds.py` person, card, draw_person | rendered 3D people (MakeHuman CC0, needs Blender 4.2 + MPFB; Chris to approve the install) on cards or 40-60 tri bodies, blob shadow; +60-80 k tris in the worst view, more at dense spots |
| 2 | Hedges, hedge banks | flat extruded slab, cut-out fringe on top | ~40 % of edges | 0.2-2 m | `scenery.py` `_wall` | lumpy 5-7 point profile, leaf cards out of the sides (+0.3-0.5 M lap, ~+12 k view) |
| 3 | Air fences, sheeted barriers | rectangular slab | 319 runs | 0.6 m | `scenery.py` RACE_DAY, `_wall` | pillowed section, module joins every 2.5-3 m, straps |
| 4 | Traffic signals | box head, flat square lenses, **all three lit** | 45 | 0.8 m | `street_furniture.py` signals | housing with depth, round recessed lenses, one aspect lit, tube visors, backboard rim (~400 tris each) |
| 5 | Parked cars, vans, campers | hollow box of 5 cards | ~2,600 | 5 m+ | `crowds.py` vehicle | closed 60-80 tri body, glass band, 8-sided wheels |
| 6 | Buildings near the road | no eaves; windows flat, 4 cm proud | 6,527 | 1-5 m | `scenery.py` `_building` | 0.2-0.3 m eaves and verges, window reveals, door recess |
| 7 | Flags on poles | rigid card on crossed-card pole | ~290 | 2.5-6 m | `crowds.py` flagpole | animated texture (done in code, untested), bent flag mesh, 6-sided pole with finial |
| 8 | Road signs | zero-thickness plates on square posts | 637 | 0.5-0.6 m | `signs.py` | plate rim, round posts, clips |
| 9 | Roadside trees | 3 crossed cards + cluster cards; X shows close up | 39,956 | from the hedge line | `scenery.py` `_tree`, `trees.py` | more clusters and limbs for trees within ~15 m |
| 10 | Motorbikes, tents, yellow barriers | single or crossed cards, zero-thickness bars | ~6,700 / ~435 / 1,355 panels | 2-8 m | `crowds.py`, `scenery.py` `_panels` | cheap 3D (bikes ~30 tris, tents 30-50, tube bars) |
| 11 | Digital flag panels | zero-thickness screen | 41 | 0.4-1 m | `street_furniture.py` | cabinet with hood |
| 12 | Bunting | rigid straight strip | ~430 | 0.6 m | `crowds.py` bunting | sagging cord, pennants |
| 13 | Shop fronts | flat window, bar "lettering" | 133 shops, 23 pubs | 1-5 m | `scenery.py` | recessed window, pilasters, fascia with depth |
| 14 | Shrubs on banks | 2-3 crossed cards at eye height | ~13,000 | 1-2 m | `trees.py` | 4-5 fanned, tilted cards |
| 15 | Field gates, marshal boards, start gantry | zero-thickness bars and boards | 144 / 64 / 1 | | `street_furniture.py`, `build_track.py` | bars with thickness; board with depth; lamp housings |
| 16 | Walls | flat top | ~10 % of edges | | `scenery.py` `_wall` | coping, cock-and-hen tops |
| 17 | Sheep, poles, gazebos, small furniture, landmarks, far buildings | fair, or far away | | | | low priority; landmarks to be checked one by one against the films |

Count gaps from the film survey (sightings across two films, not unique items): bus shelters 16 seen, 3 modelled;
petrol stations 7 seen, 3 modelled; phone boxes 4 seen, 1 modelled.

**Done (11 Dec):** 1 spectators (v16m rendered MakeHuman people, front-row side cards; v16n/o motorsport wear,
unmirrored, Grandstand crowd), 2 hedges (shaggy, v16l), 3 air fences (v16k), 4 traffic signals (v16k), 5 parked
vehicles (closed bodies, v16m; end cards fitted v16o), 6 eaves (v16l), 7 flags (animated, round poles), 8 signs (round
posts, plate rails), 10 bikes, tents, barriers (v16m), 11 digital flag panels, 12 bunting (v16m), 13 shop fronts
(pilasters, stallriser, fascia box; v16p), 14 shrubs (fanned cards; v16o), 15 gates and marshal boards (v16o), 16
wall tops (ridge; v16o), 9 near trees (limbs and 11 clusters within 20 m; v16p), gateposts and gates in film gaps
(v16p). **Open:** 17 landmarks one by one against the films; the count gaps below.

Order: Chris's three first (people, flags, traffic lights), then hedges, race-day barriers, parked vehicles,
building fronts, signs, near trees, bikes/tents/yellow barriers.

## 17 Landmarks against the films (stream D, 11-12 Dec)

Source: the 2023 onboard (`work/video_2023`), film times in each entry's `measured` note in `config/landmarks.yaml`;
`estimated` marks what no film shows. Offline renders beside the film frames: `out/renders/landmark_*` (not committed).

| Place | Seen in the film and modelled | Estimated or not modelled |
| --- | --- | --- |
| Grandstand | open terraces on a red-brick base, white board band, rails, flags; brick tower, three glazed floors, lattice mast (1266.0-1267.6 s) | tower position along the stand (`along: 0.3`), heights |
| Ballacraine | white block, cornice and parapet, three-bay front to the approach; white cottage right, stone house left (249.6-250.6 s) | two tall storeys in the film, Chris recalls three: check in the game |
| Parliament Square | the Central three storeys with gable name; the Swan cream with low white wall; buff brick Town Hall with dormers; tarmac square left, paved corner right | extents +-10 m; the road width there is stream A's |
| Kirk Braddan | `church` model: nave, aisles, lancets, buttresses, apse, tower with louvres and cap; churchyard kept clear of trees and vehicles | tower corner, heights; the oak is not modelled |
| The Crosby | post sign, garden fence, beer garden kept open | dormers do not read in the render; fence height |
| The Mitre | white pub behind a tarmac forecourt, post sign; the Old Courthouse in stone before it (480.4-481.6 s) | battlements and pointed windows of the Courthouse |
| Ginger Hall | three storeys, forecourt, dark stone wing, white bungalow (654.4-656.3 s) | marquee not modelled |
| Curraghs Wildlife Park | entrance apron, open verge, name board (plain text), cream houses right, marshals' hut | board size, colour, wording; car park beyond the entrance not modelled |

New landmark kinds (`pipeline/landmarks.py`): `wall` (film-seen wall run), `board` (panel on posts, block letters),
`ground` (car park or hardstanding by station, side and distance from the road edge) and `clear` (no trees, vehicles,
tents). `inn` options: `front`, `storey_h`, `bays`, `side_bays`, `sill_m`, `door`, `cornice`. A `station_ref`
building entry matches on the footprint centre: `within_m` is centre to road edge, and the first matching entry wins.

Cost, test sections before and after (scenery faces): Grandstand 189,515 -> 187,793; Braddan 188,312 -> 187,909;
Crosby 283,107 -> 283,393; Ballacraine 327,056 -> 327,919; Ramsey 148,438 -> 149,996; Mitre 175,866 -> 174,991;
Ginger Hall 126,904 -> 127,300; Curraghs 279,185 -> 279,102. Objects unchanged or lower. No new materials.

Not done: Quarterbridge and Braddan Bridge buildings, Ballaugh pub (27,621), the white cottage at 8,761, the
village terraces (capture review item 12), the Wildlife Park car park beyond the entrance.

## Ballacraine and the Grandstand, from dated photographs (12 Dec 2026)

Chris (12 Dec): Ballacraine "is actually a light lilac colour on the external walls ... an iconic building"; "refine
the grandstand building and the pit lane/pit wall area again. There are lots of photographs online". Photographs were
used as reference for shape, size and colour only: nothing is copied or traced, and no logo or lettering is drawn.
Marks: **photo** = seen in a dated photograph online, **film** = seen in an onboard frame, **map** = measured from map
data, **text** = read in a published page, **est** = estimated. Renders: `out/renders/grandstand_*/` (not committed).

Photographs (Wikimedia Commons, most from Geograph, CC BY-SA; viewed 12 Dec 2026):

| Ref | File | Date |
| --- | --- | --- |
| B1 | A3 at Ballacraine (geograph 7603610) | 15 Aug 2023 |
| B2 | Former Ballacraine Hotel (geograph 8167593) | 5 Oct 2023 |
| B3 | Former Ballacraine Hotel, Main Road, St John's (geograph 6286992) | 22 Sep 2019 |
| B4 | Ballacraine Cornering.JPG | 30 May 2014 |
| G1 | TT Grandstand in Douglas.jpg | 19 Dec 2020 |
| G2 | TT Grandstand (geograph 8155090) | 6 Oct 2023 |
| G3 | TT Grandstand, Glencrutchery Road (geograph 8170923) | 6 Oct 2025 |
| G4 | Isle of Man TT Course, Glencrutchery Road (geograph 8397402) | 6 Oct 2025 |
| G5 | TT Grandstand Isle of Man pit refuelling stands and scoreboard.jpg | 4 Jun 2013 |
| G6 | Pit lane on TT circuit (geograph 3620961); Pit lane and leaderboards from VIP area (3620984) | 25 Aug 2013 |
| G7 | Rear of Manx TT Grandstand (geograph 3620170) | 25 Aug 2013 |
| G8 | Douglas, grandstand (geograph 4613938) | 10 Aug 2015 |
| G9 | Pit lane exit IMG 0269.JPG; The Pits (geograph 416604) | 2010; about 2007 |

Text: Wikipedia "TT Grandstand"; iomttraces.com 8 Oct 2020 and Manx Radio 4 Mar 2022, 20 Mar 2024 (scoreboard);
iomtoday.co.im 29 Aug 2025 (screens); Manx Radio 9 Feb 2025 (winners' enclosure); planning 06/01678/B (units under the
seats); Motorcycle News June 2010 (pit lane limit). Map: OpenStreetMap way 59392898 (Grandstand) and 1163905683 (pit
lane); our own building data. Films: 2023 onboard `work/video_2023` (249.3-250.6 s, 1266.0-1268.4 s), 2025 onboard
`work/video_harrison` (f_0015 to f_0018).

### Ballacraine (the former hotel, 12,250 m, outside of the right-hander)

| Fact | Source | Modelled |
| --- | --- | --- |
| Walls a very pale pink-lilac; near white in full sun or at dusk | photo B1 (clearest), B2, B3, B4; film 2023 250.0 s wall 222, 217, 222; Chris | look `render_lilac` 0.90, 0.85, 0.91 (value est) |
| No repaint seen between 2014 and 2023; nothing newer than Oct 2023 found | photo B1-B4 | |
| Two storeys; smooth render, plinth, moulded cornice | photo B2, B3; film | as before |
| Dark grey fascia band above the cornice, low hipped slate roof hidden behind | photo B2, B3; film 249.6 s | `cornice.parapet_look: flashing_lead` |
| Two tall end stacks in the wall colour, dark caps, four or five terracotta pots | photo B2, B3 | `end_stacks` (height 2.6 m est) |
| Six-over-six sashes, white frames, plain white sills | photo B2, B4 | `window_style: cottage_white`, white sills |
| Door with a white surround and transom light, no porch; black in 2014 and 2019, grey-blue in Oct 2023 | photo B2-B4 | grey door |
| Black iron railings before the two ground-floor front windows; small dark plaque between the floors by the corner | photo B2, B3; film 250.0 s (plaque) | `window_guards`, `plaque` |
| Three bays face the riders, one window column on the wall along the A3 (the photographs count four bays, the fourth on a canted corner) | film 249.6-250.0 s; photo B2 | three bays and a side column; the cant is not modelled |
| Open tarmac forecourt, no front wall; planters | photo B2, B3 | forecourt open; planters not modelled |
| Dark stone wall about 2 m and a slate-roofed outbuilding along the A3 | photo B1; film 250.6 s | existing entry (left) |
| Race week: boards across the junction mouth in front of it and round its foot, blue sheeting; red-and-white padding with banners in 2014 | film 2023 249.6-250.6 s; photo B4 | `config/dressing.yaml` extra boards 12,243-12,300 L (36 m drawn; stations est from the mapped mouth); the yellow barriers that stood across the mouth are gone |
| Size: frontage 12-13 m, cornice about 6.5 m | est from photographs; map 12.7 x 12.4 m | eaves 7.5 m (storey 3.6 m, est) |

### Grandstand, pit lane and pit wall (Glencrutchery Road)

| Fact | Source | Modelled |
| --- | --- | --- |
| Built for the 1986 TT in brick, replacing the 1920s timber stand; seating 30 ft further from the refuellers | text (Wikipedia) | |
| No roof: one raked tier of bench rows on a single-storey red-brick base, about 8-10 rows, pale grey seats, dark rail | photo G1, G2, G7, G8; film 2023 1266.0 s | 10 rows, top at 8.3 m (rows est) |
| Footprint 112.7 x 8.3 m, long axis 51 deg, with a 7.7 x 6.6 m step at the back 45-53 m from the south-west end | map (OSM, our data) | seating 8.3 m deep (was 12.5) |
| Row of about ten white flagpoles along the back | photo G1, G2; film 2023, 2025 | flags every 7 m |
| Under the seats, facing the pit lane: brick bays with doors and small windows; a banner strip on the deck edge | photo G2, G8; text (planning 2006); film | doors and windows (rhythm est), white band with generic boards |
| Rear: glazed units, two open brick stairs, lift towers at both ends | photo G7, G8 | not modelled (not seen from the road) |
| Tower: red brick, near the middle of the stand, control floors over the pit-lane side on concrete columns with a canted front, banner bands under white-framed glazing, flat roof with rails, lattice mast behind | photo G1, G2, G3, G8; film 2023 1266.0 s, 2025 f_0016-17 | rebuilt so; three glazed floors (film), 17.5 m (est) |
| Tower 59 m from the north-east end (reached first), 48 m from the other | map (the step at the back); film 2023: tower 1266.5 s, stand end 1267.2 s | 56 % along (was 30 %) |
| Pit lane on the grandstand side, between road and stand, pale concrete slabs with white lane lines | photo G5, G6, G8; film 2023 | `road_pitlane` pale concrete; lane lines not drawn |
| Pit lane about 330 m, centre about 11 m from the road centre; stand front about 17 m beyond | map (OSM) | ours 310 m, strip 14 m wide, stand front 24.6 m from the road edge: left as it is |
| Pit wall: low concrete barrier, dark road face (2020), Armco in 2013; race banners on the road face | photo G1, G5; film 2023 | `pit_wall.look: concrete`, 1.0 m (est); boards from the film survey |
| Refuelling stands on the road side of the pit lane against the wall: posts with numbered head boards and galvanised stepped frames, about 3 m apart | photo G1, G2, G5, G6; film 2023 1266.0-1268.0 s | 56 at 3.4 m (count and pitch est) |
| Low white wall with gaps and "No smoking" signs between pit lane and apron; concrete apron | photo G2, G5, G6 | `apron`, `apron_wall` (run, height est); signs not drawn |
| 60 km/h sign and STOP box at the pit entry; limit from 2010 | photo G9; text (MCN 2010) | not modelled |
| No start gantry; start lights on a post at the pit exit (2010) | photo G9; film 2023 | our gantry stays: the game needs its lamps to start a race |
| Brown flat-roofed hut and a chequered board on a pole where the pit wall ends | film 2023 1268.4 s | `exit_hut` (size est) |
| Scoreboard opposite dismantled Nov 2020; replacement on hold; temporary screens since 2022 | text (iomttraces, Manx Radio, iomtoday) | scoreboard off, big screen on (already so) |
| Opposite, out of season: two-storey grey timber-clad timekeepers' hut, mesh fence | photo G4, G1; film 2025 f_0015 | existing cabin |
| Opposite: Douglas Borough Cemetery, stone wall with coping, green railings between stone piers, trees, pavement with lamp posts | photo G1; film 2023 1266.6-1267.6 s | film survey rows (right side); railings not modelled |
| Rider leaving for Bray Hill has the stand on the left | map; films | as built |
| Capacity about 1,050 | text (secondary; unconfirmed) | |
| Noble's Park behind: grass, paths, marquees in season | photo G7 | paddock as before |

**Pit layout: boxes against the wall (later on 12 Dec, Chris).** The first pass left the `.aiw` pit path alone: the
driving lane ran beside the wall and the stands reached 0.65 m into it. Now `config/track.yaml` `pits.layout:
boxes_at_wall` puts the pit boxes against the wall beside the stands (centre 3.9 m from the road edge), the fast lane
on the paddock side (5.4 to 9.4 m) and the garage spots beyond it; the stands start at -163.4 m so every fifth post is
at a box. The strip, wall and gates are unchanged. Table and checks: `docs/windows-findings.md`, 12 Dec note.

Cost, test sections before and after (scenery faces / objects): Grandstand 60.19-60.80 km 198,725 / 152 -> 202,867 /
153; Ballacraine 11.95-12.55 km 342,325 / 184 -> 342,338 / 186 (the two objects are the boards). No new material.

Full-lap build on the merged branch (70c0c36 plus this work): 56 refuelling stands, 1 exit hut, 9 lengths of apron
wall, apron 8,117 m2; the boards on the pit wall's road face are sector 4's (`pit_wall.boards`). `tools/view_budget.py
lap`: busiest view 744 objects and 765,227 triangles at 2,000 m, so the start area is not the worst view. The `.aiw`
made from it has 45 pit lane waypoints and 11 pit boxes, and its pit, garage and AUX lines are the same as the main
tree's.

Not done: the stand's rear (stairs, lift towers); the canted corner of Ballacraine; pit lane lane lines, STOP box and
60 km/h sign; cemetery railings; a 2024-2026 photograph of Ballacraine (none found); the boards and blue
sheeting along Ballacraine's side wall after 12,300 m (the wall is too close to the road edge for the board model).

## Named landmarks from photographs, place by place (12 Dec 2026, improvement item 3)

Chris approved "photo research for every named landmark, then model". Method as for Ballacraine and the Grandstand:
dated photographs and published pages online for shape, size and colour (nothing copied or traced, no logo or brand
lettering drawn), checked against the 2023 onboard (`work/video_2023`, 2560 x 1440, times in seconds) and the map
footprints, then `config/landmarks.yaml` and `pipeline/landmark_models.py`. Marks: **photo** = seen in a dated photograph
online, **film** = seen in an onboard frame, **map**, **text** = read on a page, **est** = estimated. Geograph numbers are
photo ids (`geograph.org.uk/photo/<id>`, most also on Wikimedia Commons, CC BY-SA); CAMRA = the pub's page on
camra.org.uk. All viewed 12 Dec 2026. Test sections were built before and after (scenery faces / objects).

### 1 Quarterbridge (1,900-2,030 m)

| Fact | Source | Modelled |
| --- | --- | --- |
| Riders coming down Quarterbridge Road face the pub's east end: a blank buff wall two storeys high under the hipped end of a slate roof, "OKELL'S / FINE ALES" in dark letters, a rendered stack behind, a fenced terrace with spectators at its foot | film 55.4-56.3 s | east wall without windows (`blank_bearing_deg`), hipped roof, second row of lettering only (no brewery name) |
| Long north front on the junction: flat-roofed bar front with a dark canopy and a wide window, three first-floor sashes, "THE QUARTERBRIDGE" in black capitals | photo Geograph 5734331 (31 Mar 2018), CAMRA (29 Jun 2020) | `bar_front`, `front_bearing_deg: 340`, name |
| Two-storey canted bay at the west end of that front, taller than the eaves, own hipped slate roof, a sash on every face (round-headed above) | photo 2011, 2018, 2020; map (the footprint's north-west corner is canted) | `turret` moved from the east end to the footprint's bay; square-headed sashes |
| Cream-yellow render with navy plinth, band, sills and gutters since about 2016 (pink-cream with red in 2010-11) | photo Geograph 1883807 (2010), 2389987 (2011), 5734331 (2018); text CAMRA | cream, blue trim |
| Closed 30 Jun 2020, "future uncertain"; nothing dated after June 2020 found, the June 2023 film shows it still cream | text CAMRA (3 Jul 2023); film | |
| No bridge over the road at the junction | film 56.1-57.9 s | the map's "footway on a bridge" (the footway of the Quarter Bridge itself) built a lattice footbridge across the course at 1,965 m: removed (`no_footbridge_at`) |
| White flat-roofed 1930s cafe building hard on the left before the junction, two stepped tiers, outside stair | film 53.2 s; photo Geograph 7602770 (15 Aug 2023), 8183816 (5 Oct 2023); text Wikipedia | white, flat roof, two storeys (tiers and stair not modelled) |
| White single-storey lodge, hipped slate roof, one central stack, on the left after the turn | film 59.1-60.1 s; photo Geograph 3408164 (4 Apr 2013) | so |
| Rubble wall under trees on the right of Quarterbridge Road; stone walls about 1.2 m both sides of Peel Road | photo Geograph 7602770, 5742804 | film survey rows (unchanged) |

Cost, t_qb 1.75-3.00 km: 318,344 / 283 -> 318,130 / 283. Not done: the cafe's tiers and stair; the pub's terrace fence;
round heads on the bay's upper windows.

### 2 Braddan (2,620-2,800 m)

| Fact | Source | Modelled |
| --- | --- | --- |
| New Kirk Braddan (J. L. Pearson, consecrated 1876): the polygonal apse is the end towards the road and the tower stands against the chancel beside it, on the side riders approach from; nave and lean-to aisles run away from the road | film 81.3-82.5 s; photo Geograph 2539787 (1 Aug 2011), 7638761 (24 Oct 2023); text Archiseek; map (long axis 48 deg) | `apse_bearing_deg`, tower `beside_apse` (it stood at the far end, with a plain gable to the road) |
| Tower square, four stages, paired louvred belfry lancets, flat top with a plain parapet: the timber spire blew down in 1884 and 1886 | photo; film; text Manx Notebook, Archiseek | `cap_m: 0` (it had a pyramid cap); 24 m (est) |
| Dark grey-brown rubble, pale dressings, steep slate roofs, lancets, buttressed apse | photo; film | as before |
| Banked churchyard with benches and spectators, copper beech between church and road, stone wall 1.2-1.5 m | film 81.0-82.8 s; photo Geograph 6197377 (30 Jun 2019) | churchyard kept open (as before); beech not planted |
| Old Kirk Braddan (1773), 66 m to the left behind trees: grey rubble, never whitewashed, slim west tower with an open bell stage and pinnacles | photo Geograph 7638812, 7638813 (24 Oct 2023); text Manx Notebook; map | stone (was white), west tower 13 m (est); pinnacles not modelled |
| Braddan Bridge House (Joey Dunlop Foundation) straight ahead on the outside of the left-hander: red brick, two storeys, slate, two front gables, balcony | film 76.2-76.9 s; photo Geograph 7602773 (15 Aug 2023) | red-brick front with windows facing the approach, two dormers for the gables (it was a blank brick box) |
| Bridge: low two-arch stone bridge; from the road rubble parapets about 1 m, white railings on the left of the approach | photo Geograph 7638802 (2023), 4428592 (2015); film 77.5-79.0 s | map bridge and film survey rows (unchanged) |
| Jubilee Oak on the mini-roundabout island at the left-hander (roundabout built round it from 2007) | photo Geograph 5742825 (14 Apr 2018); text Wikipedia, Manx Radio (6 Feb 2024) | not modelled: it stands inside the carriageway the riders use |

Cost, t_qb: 318,130 / 283 -> 318,389 / 283. Not done: the lych gate, parish rooms, the copper beech, the Jubilee Oak.

### 3 Union Mills (4,040-4,300 m)

There is no Anglican church in the village (text: Wikipedia, Manx Notebook); "its church" is the Methodist church, and
the skyline marker is the spired former chapel beside the Memorial Hall.

| Fact | Source | Modelled |
| --- | --- | --- |
| Railway Inn, left, inside of the bend: two storeys, three bays, cream render on a dark plinth, slate gabled roof, dark stack on each gable, black fascia the full width between the floors with the name in cream capitals, open forecourt; open in 2026 | film 107.5-108.0 s; photo Commons (21 Apr 2009), CAMRA (2020-21; survey 24 Jan 2026) | cream, fascia band and name, dark stacks (it was white with a green sign) |
| Methodist church (1930), right, behind the shop: grey-buff pebble-dash, red-brick quoins and surrounds, slate, two gabled ranges | film 111.0 s; photo Geograph 7602876 (15 Aug 2023) | pebble-dash and slate (it was dark stone); brick dressings not modelled |
| Shop and post office, right: white roughcast, two storeys, slate, two stacks, red fascia, red kiosk and pillar box | film 111.4-111.8 s; photo Geograph 5736039, 5736042 (31 Mar 2018) | white shop with a plain red fascia |
| Memorial Hall (1903), right, opposite the filling station: single storey, white roughcast, red clay tile hipped roof, black-and-white timbered porch gable, white stacks with red pots | film 112.6-112.9 s; photo Geograph 7602877 (15 Aug 2023) | so (which of two footprints is the hall: est) |
| Former chapel next to it: dark rubble, lancets, short tower with a clock and a slim slated broach spire, monkey-puzzle beside | film 112.2-112.9 s; photo Geograph 5736113 (2018), 7602877 (2023) | stone church with a 10 m tower and 9 m spire (sizes est); identity (Congregational, 1863) unconfirmed |
| Filling station, left: white canopy with a red stripe (2018 and the 2023 film) | photo Geograph 5736047; film 112.6 s | not touched here (street furniture; ours has a red canopy) |

Cost, t_um 3.70-4.50 km: 267,295 / 225 -> 267,314 / 225. `station_ref` entries can now be told apart by `area_m2: [min, max]`.

### 4 Crosby (6,780 m and 7,600-7,720 m)

No church stands on the A1 in Crosby village: Crosby Methodist (1833) is on Old Church Road south of the crossroads
(text: Manx Notebook, planning 2011), and old St Runius further south. The church riders pass is the new Marown parish
church on the A1 between Glen Vine and Crosby.

| Fact | Source | Modelled |
| --- | --- | --- |
| Marown parish church (1859), LEFT, at the road edge: brown rubble, steep slate roofs, a lower chancel with three lancets reached first, the nave, a stone bellcote with one opening on the far gable, porch near the far end, headstones; no tower or spire | film 152.6-153.1 s; photo Geograph 4619270 (10 Aug 2015); text Wikipedia | stone, steep roof, `bellcote` on the far gable; the 16 m tower and 12 m spire it had are gone |
| The Crosby, right, 14 m back behind a lawn: white render (unchanged 2020-2023), two storeys and attic, two gabled bays to the road with black timbering and bargeboards, gabled porch with THE CROSBY in black, steep dark slate, three stacks | film 166.0-166.4 s; photo CAMRA (23 Jun 2020), Geograph 7602970 (15 Aug 2023), 7455407 (6 Apr 2023) | `front_gables` (two timbered gables), porch, name, white stacks; one low hipped roof (est) |
| Beer garden with picnic tables, grey timber palisade fence about 1.2 m with banners, tall post sign with a cream board | film; photo | existing entries (fence, sign, garden kept open) |
| Pair of cream semi-detached villas with gabled bays before the pub, right | film 165.6 s; photo Geograph 7455407 | village houses (the other stream) |
| Halfway House (former Waggon & Horses), closed about 1995, now a house | text CAMRA (10 Jan 2019) | unchanged (salmon render from Chris's photo set) |

Cost, t_cr 6.50-8.50 km: 360,091 / 362 -> 360,161 / 362. New: `style.bellcote`, inn `front_gables`.

### 5 Kirk Michael (22,980-23,330 m)

| Fact | Source | Modelled |
| --- | --- | --- |
| Old Courthouse (1835, registered), right, hard on the pavement before the Mitre: grey rubble, battlemented parapets hiding the roofs; from the south a small single-storey cell block, the hall of two-storey height with three tall pointed windows (closed in grey in 2023), a lower castellated wing with two smaller pointed windows and a plank door facing the Mitre forecourt | film 480.4-481.0 s; photo iomtoday (9 Oct 2019, agent's photograph of about 2016-19); text iomtoday (19 Feb 2017) | new `castellated` model: three parts 3.6 / 6.8 / 4.4 m (est), merlons, pointed windows (it was a windowless box) |
| The Mitre, right, behind an open forecourt: long two-storey range of about seven bays, smooth render (pale grey-green 2015, pale warm grey with a darker plinth 2020, near white in the 2023 film), slate, white two-over-two sashes, flat-roofed porches with a navy door, three white stacks, THE MITRE in black letters between the floors, post sign; "Mitre Hotel 1789" | film 481.3-481.7 s; photo Geograph 4614608 (5 Aug 2015), Waymarking (12 Jun 2020), CAMRA (29 Jun 2020) | seven bays, grey plinth, porch, navy door, name; white (est, as the film) |
| Beer garden at the north end above a rubble wall about 1.3 m, people on benches | film 482.1 s; photo CAMRA | not modelled |
| Village hall, right: pebbledash, steep red tile roof, green bargeboards, big round-arched gable window, lower red-tiled porch range, gate piers with green railings | film 483.8 s; photo Geograph 5076613 (8 Aug 2016) | new `chapel` model (which footprint and which wall is the front: est) |
| Ebenezer chapel (1868), right: dark rubble gable front to the road, three tall round-headed windows and one each side, yellow-brick arches, slate roof, rendered sides, green railings | film 484.0-484.2 s; photo Geograph 4614644 (6 Aug 2015); text Manx Notebook | `chapel` model, gable front to 295 deg (it was a cream box) |
| Former bank, left, opposite: dark stone, two storeys, five bays, round-arched ground-floor windows, parapet, steps | film 484.0 s; photo Geograph 3781274 (11 Dec 2013) | stone block with parapet and five bays |
| St Michael and All Angels (1835), left at the north end, 30-50 m back: brown-buff render, slate, cruciform, east turrets, west tower of three stages with battlements and four pinnacles, lych gate on the road edge | film 485.6-486.2 s (tower above the roofs); photo Geograph 4614699 (2015), 7551356 (16 May 2023), Commons (20 Feb 2024) | buff render, west tower 17 m with pinnacles (it was dark stone, tower at the far end); lych gate not modelled |

Cost, t_km 22.70-23.50 km: 185,852 / 184 -> 185,997 / 185. New models: `chapel`, `castellated`.

### 6 Ballaugh Bridge

| Fact | Source | Modelled |
| --- | --- | --- |
| Hump bridge of about 1739, reprofiled 1953-54; white tubular railings on low white walls both sides | film 564.0-564.6 s; photo Geograph 4615413 (6 Aug 2015), 6286465 (27 Sep 2019); text Wikipedia "Ballaugh Bridge" | already so (railings on low walls); unchanged |
| The Raven, RIGHT just after the bridge: buff-cream roughcast with a black plinth (unchanged 2015-2021), two storeys, five bays, low slate roof behind a panelled parapet with ball finials, white two-over-two sashes, flat porch with a black door, a rendered stack on each gable; THE RAVEN in black letters right of the porch and THE / RAVEN on the blank west gable that faces riders as they land | film 564.6-566.4 s; photo Geograph 4615419 (6 Aug 2015), 6279988 (27 Sep 2019), CAMRA (19 Jan 2021) | cream, black plinth, parapet, five bays, both names, west gable blank (it was grey pebbledash with a generic pub sign and no name). Porch, finials and the brewery name not modelled; heights est |
| Tiny building at the Raven's east end on the road edge | map (8 m2) | 2.6 m high (it stood two storeys, a tower 2 m wide); height est |
| Three-storey Victorian villa opposite, left: pale green and cream, bay windows; a long white two-storey terrace with porches after it | film 564.6-565.2 s; photo Geograph 6286504 (27 Sep 2019) | three storeys, pale green (which footprints: est); bays not modelled. The terrace is not on the map: for the house survey |

Cost, t_ba 27.25-27.85 km: 220,859 / 197 -> 220,661 / 197.

### 7 Quarry Bends, Sulby Bridge, Sulby Glen Hotel and 8 Ginger Hall

| Fact | Source | Modelled |
| --- | --- | --- |
| Sulby Glen Hotel (1806), LEFT before the crossroads, hard on the road: three storeys, cream to pale yellow stucco with dark brown bands and surrounds, two canted bay towers with gabled tops on the east block, portico with four white columns, timber veranda, SULBY GLEN HOTEL on the fascia, tarmac apron 4-5 m, four rendered stacks | film about 626 s; photo Geograph 4876983 (23 Mar 2016), Rightmove 171782375, iomtoday (5 Feb 2026), CAMRA | three storeys, cream, brown plinth and band, two projecting bays at the far end, porch, name, four stacks (it was a two-storey white box with a green band). Bays square not canted, veranda not modelled, heights est |
| Sulby Bridge: steel two-rail fence about 60 m on the outside of the bend, stone terrace on the approach right, stone wall and hedge left | photo Geograph 5770733, 5776094, 5776103 (2018), 8399409 (2025) | checked only: edges belong to the film survey, houses to the house survey |
| Quarry Bends | photo Geograph 8397076, 8397079 (7 Oct 2025) | checked only; entries of v16r stand |
| Ginger Hall Hotel, right on the outside of the left-hander: TWO tall storeys (the config had three), white stucco with gloss-black plinth, bands and hoods (pink before 2015), canted corner, hipped slate roof, one very tall white stack, the name in blackletter; a white lean-to first, a two-storey stone wing set back | film 656.6-657.4 s; photo CAMRA, gef.im (29 Nov 2023), Commons (15 Feb 2015), Geograph 475568, 1888683 | two storeys of 3.3 m, taller stack, generic pub fascia and hanging sign removed. Canted corner, blackletter and the white lean-to not modelled |

Cost, t_su 29.40-32.70 km: 529,120 / 610 -> 529,359 / 611.

### 9 Parliament Square, Ramsey

| Fact | Source | Modelled |
| --- | --- | --- |
| The Central, left on the way in: TWO storeys of five bays (the config had three), grey-beige with cream dressings, parapet, four stacks, black fascia boards with gold letters; the grey gable towards Lezayre Road carries the name | film 774.8 s; photo Commons (6 Jun 2016), iomtoday (7 Sep 2023), CAMRA | two storeys, five bays, grey with cream trim, parapet, four stacks, names kept; generic pub sign removed. Grey is our roughcast look (est) |
| The Swan, right on the inside: cream render, two storeys, dark concrete tile roof, canted bay on the east gable, name on a cream board, low wall round the corner | film 775.6 s; photo CAMRA, Geograph 7643183 (25 Oct 2023), 4618670 | dark tile roof, generic pub sign removed; bay not modelled |
| Town Hall and Library (2002), across the square: two storeys and an attic in a grey slate mansard with about twelve dormers, curved front of ten bays, banded buff ground floor, cream first floor, dark blue frames, taller centrepiece | film 775.6 s; photo Commons (2 May 2023); text Wikipedia | two storeys under a steep roof with ten dormers (it stood three storeys); cream floor, curve, centrepiece not modelled |
| "Showroom" south of the Swan: the garage closed in October 2017; since April 2020 a filling station forecourt with a flat white canopy and red band, brick shop behind. No photograph of a glazed showroom after 2017 was found | film 778.8 s; text iomtoday (16 Apr 2020) | old 653 m2 footprint drawn as a low flat white block with a red band; shop behind in brick; two small ranges behind the Swan no longer drawn as pubs. An open canopy with pumps is not modelled here |
| Filling station beside the Central, left before the square: flat canopy, red fascia with a white panel, white kiosk | film 774 s | already there from the film survey; unchanged |
| Freemasons Hall: brown-grey pebbledash, blue lettering; three-armed lamp standard, dark blue, about 5.2 m | film 774.0 s; text Waymarking | unchanged |

Cost, t_ra 37.85-39.60 km: 391,535 / 390 -> 390,910 / 390.

### 10 May Hill, Ramsey Hairpin, Waterworks, Gooseneck

| Fact | Source | Modelled |
| --- | --- | --- |
| May Hill: hedges, a stone retaining wall with a timber fence above; houses each side | photo Commons (5 Jun 2015), Geograph 5770798 | checked only: houses and edges come from the film survey |
| Ramsey Hairpin: no house at the hairpin itself, wooded both sides; bungalows on the right on the approach | photo Geograph 469730, 5770812; film 806.5 s | checked only: the build has the film's bungalows before it and nothing at the apex |
| Gooseneck: a marshals' shelter, not a cottage: stone, pyramidal slate roof, glazed front, on the bank on the left just after the bend | film (place frames 40,990-41,010 m); photo Commons (2015), Geograph 4618296 | new shelter at 41,030 m left (it was missing): 3.6 m square, pyramid roof (`cabin` gains `roof_shape: pyramid`); station and size est |
| Waterworks | no photograph of a named building found | nothing changed |

Cost: one shelter, about 60 triangles (t_gn 40.70-41.30 km after: 112,061 / 137).

### St Ninian's High School, Bray Hill (Chris's correction, 12 Dec)

| Fact | Source | Modelled |
| --- | --- | --- |
| The building on the left of the St Ninian's crossroads is St Ninian's High School, not a grandstand | Chris (local, 12 Dec); film 21.2-23.6 s; map point "St Ninians High School" | the estimated "Noble's Park grandstand" at 400 m left is removed (no film shows a stand there) |
| School front 61 m along the road, 457-518 m, 4 m behind the edge: a three-storey grey-tan brick block with big blue-framed windows behind blue railings on stone piers, a gabled range facing the junction, a cream flat-roofed two-storey block at the far end | film 2023 21.2-23.6 s, 2025 25.4-26.3 s; map footprint 6,142 m2 | three-storey brick block with parapet, 15 bays, flat roof on the mapped footprint (it was styled by rule). Cream end block and gabled range not split off; frames white, windows smaller than the real ones (est) |
| Race-week footbridge straight after the lights, its stair at the school's corner | film 21.8-22.1 s (survey row 427 m) | moved from 500 m to 430 m |

Render beside the film frame: `work/landmarks/st_ninians_film_vs_render.jpg` (not committed). Cost, t_bh 0.25-0.80 km after: 172,235 / 153. No photograph was checked online for this entry, and whether a race-week stand stands in Noble's Park nearer the start was not checked either.

### 11 Bungalow, Verandah, Windy Corner, Keppel Gate, Kate's Cottage

| Fact | Source | Modelled |
| --- | --- | --- |
| Bungalow tram station (2001-02): rubble stone lower walls, pale boarded band, very large steep slate gabled roof with deep overhangs, no separate veranda, BOOKING OFFICE on a cream board | photo Geograph 1925920, 5071942, 5770908, 8385399 (2025) | roof 50 deg, the 2.2 m veranda cut to a 1 m eaves canopy, cream board; boarded band and lettering not modelled |
| Cafe site, right, 60-85 m back: charcoal flat-roofed blocks, white script lettering | film (place frames 49,280-49,360 m); photo Geograph 8016392, 8008954 (3 Oct 2023), 8402333 (8 Oct 2025); text iomtoday (5 Sep 2023, 6 Jan 2026) | low grey flat-roofed block (it was a white shop with a slate roof); our grey is lighter than charcoal; no lettering |
| Graham Memorial: an A-frame chalet, roof nearly to the ground | photo Geograph 5778387 | walls 0.9 m under a 3.6 m roof (walls were 2.4 m) |
| Windy Corner and Keppel Gate shelters: stone, pyramidal slate roofs, brown-framed glazing | photo Commons (8 Feb and 25 Apr 2015), Geograph 4876280, 4876273 | Windy Corner roof now a pyramid (it was gabled); glazing not modelled |
| Kate's Cottage: two storeys, white render, slate, blank road-end gable about 1 m from the road, dark grey sashes since 2017, dry-stone wall | film (place frame 54,600 m); text iomtoday (27 May 2026), planning 17/00406/GB, 18/00440/GB, Manx Radio (24 May 2018) | checked in a render: white, gable to the approach, hard on the road; unchanged (one small gable window and white sashes remain) |
| Guthrie's cairn about 2 m with a slate pillar; Joey Dunlop statue on a rubble plinth; Verandah memorials | photo Geograph 7548353; nothing found for the Verandah | cairn unchanged; the statue is modelled (sheet 13) |

Cost, t_bu 49.25-49.95 km: 116,567 / 123 -> 116,552 / 122.

### 12 Creg-ny-Baa to Governor's Bridge

| Fact | Source | Modelled |
| --- | --- | --- |
| Creg-ny-Baa: cream to magnolia with a black plinth, two road-facing gables joined by a lower range, balconies with white balusters, raised gold-brown lettering, THE RESTAURANT on the uphill gable, THE DINING ROOM on the downhill one | photo Geograph 4876288 (23 Mar 2016), 5770934; CAMRA (23 Jun 2020) | black plinth, generic pub fascia and hanging sign removed; lettering stays black; lower middle range not split off |
| Box uphill of the pub: brown pebble-dash, green fascia, green railings | photo Geograph 5770943, 5770968 | buff pebble-dash base under the green roof (it was cream) |
| Hillberry covered stand, 171 seats | text iomtoday (28 Mar 2017) | checked only |
| Permanent green footbridge between Signpost and Bedstead | film 1219.0-1219.6 s; photo Geograph 3936898; text iomtoday (23 May 2024) | present from the map at 59,160 m; its shape is our generic footbridge, not the green arch (est) |
| Signpost bungalows behind a hedge; Governor's Bridge stone walls with slate coping and a white rounded pier; no lodge found | photo Geograph 3936855, 3936929; Commons (12 Jun 2015) | checked only; not changed |

Cost, t_cg 54.60-55.70 km: 112,566 / 190 -> 112,417 / 188.

### 13 Details pass (12 Dec): what review-v16r listed as missing

Each is proved by a render beside the 2023 film frame under `out/renders/details_landmarks/` (not committed).
SEEN means the film or a dated photograph shows it; EST means our guess.

| Detail | Source | Modelled | Knob |
| --- | --- | --- | --- |
| Ballacraine: the corner towards the junction is cut off (canted) with one window column | SEEN film 250.0 s; photo 2019, 2023 (sheet 6) | the footprint's tip towards the approach and the road is cut by a line 2.6 m wide; cant width EST | `canted_corner` on the entry and in `model_opts` |
| Sulby Glen Hotel: two canted bay towers with gabled tops, timber veranda, portico | SEEN photo Geograph (sheet 8); film 626 s | two three-storey canted towers under gables at 66 % and 88 % of the front, a dark timber veranda on posts, portico; positions along the front EST | `canted_bays`, `veranda` |
| Parliament Square: an open forecourt canopy, not a white block | SEEN film 777.8-778.8 s; text iomtoday (16 Apr 2020) | open white canopy on columns with a red stripe and pump islands on 62 % of the old footprint; size EST | `model: forecourt` |
| Ramsey Town Hall: buff ground floor, cream first floor, dark blue frames, taller centrepiece | SEEN film 775.0-775.8 s; photo Commons (2 May 2023) | two-tone, blue frames, one gabled bay in the middle; the curve of the front is not modelled; centrepiece width EST | `bands` with `out_m: 0.015`, `front_gables` |
| The buff range beside the Town Hall: three storeys with shop windows | SEEN film 775.0-775.8 s | the 306 m2 footprint at 38,139 m L as three storeys of buff brick with a shop front; that it is this footprint EST | landmark entry |
| Green footbridge between Signpost and Bedstead (59,155 m): a gently cambered open-lattice span with ramps. The Lezayre Road bridge in Ramsey (37,576 m) is flat and was left alone | SEEN film 1218.6 s; photo Geograph 3936898 | camber 0.7 m, lattice sides, trestles, ramps, copper green; member sizes EST | `footbridges:` under the map bridges |
| Joey Dunlop statue at the Bungalow | SEEN photo Geograph 7548353; text Art UK, Wikipedia | rubble plinth, chamfered base, a rider on his machine blocked out in bronze (no likeness, no lettering); 19 m right of the road at 49,340 m; spot and sizes EST | `type: memorial, model: statue` |
| Ballaugh: the long white terrace on the left opposite and after the Raven, which the map lacks | SEEN film 565.6, 566.4 s | three 20 m lengths 4.5 m behind the edge, 27,538-27,598 m L, white, slate, porches; length and set-back EST | survey row with "not on the map" in its notes |
| Union Mills filling station: white canopy, red stripe (ours was green) | SEEN film 112.8-113.0 s; photo Geograph 5736047 | white slab, thin stripe in the colour the film row names; green only where no film names one (EST) | the row's notes |
| St Ninian's: dark slate-stone piers between the blue railings; a line of small trees behind them | SEEN film 21.2-22.6 s | piers every 3.2 m, six small trees just inside the wall; the school front stands nearer the road than in the film, so the trees touch it | row notes "between ... piers", "behind the railings" |
| Semis opposite St Ninian's: mock-Tudor gables | SEEN film 22.3-22.6 s | white gable with dark studs over the bay, timbering between the upper windows; the row's station is good to about 15 m | row notes "mock-Tudor" |

Cost after (faces / objects): t_bh 133,740 / 151; t_um 195,741 / 173; t_bc 227,805 / 150; t_ba 152,350 / 188;
t_sg 176,001 / 110; t_ra 179,026 / 175; t_bu 95,934 / 103; t_fb 101,261 / 97. No section moved by more than 2 %.

Two general faults found on the way: a landmark given by `station_ref` stood at the end of every section build that
did not hold it (now left out); and YAML reads the key `off` as false, so a band's set-out is `out_m`.

### Gooseneck checked against Chris's photo and the films (13 Dec)

Chris (13 Dec): "The Marshall's post is a lot smaller than the house we currently have there." His photo (Street View,
Apr 2010) is reference only and stays out of the repo. Films: 2023 onboard 855-864 s (primary), 2025 onboard
703-708 s, 2026 film 352-355 s (f_0353 trackside, f_0355 aerial). Apex about 40,950 m; kerb 40,949-40,986 m R.

| Item | Found in v16w | Source | Now |
| --- | --- | --- | --- |
| Marshals' hut | drawn three times: the mapped 18 m2 footprint as a 1.5-storey timber cottage with a chimney and sash windows (film style rule), a glazed cabin from `landmarks.yaml` 12 m back at 41,030, and the race-day survey's hut sighting | 2023 862.2-862.8 s; photo 2010; 2025 707.3 s | one single-storey hut on the mapped footprint (`glazed_hut` model): dark timber walls, a band of big dark-framed windows on the front and ends, low hipped dark slate roof, bench in front; the film sighting is the same hut (not redrawn) |
| Inside barrier | a steel crash barrier at 40,929-40,959 R (2025 row "silver crash barrier") | none in 2023 858-862.5 s, 2026 f_0353 / f_0355, photo 2010 | removed: the pale tops were the raised kerb blocks (row corrected) |
| Inside board row | 30 m of 0.6 m black boards (`slow_corner_bales.corners.Gooseneck`, from the 2025 "low black blocks with white tops") | same | removed: those blocks are the kerb itself |
| Inside crowd | the published spot drew people on both sides | 2023 raceday rows R none (high); 2026 352-354 s; 2025 | spot made outside (L) only |
| Inside bank | flat lawn behind the kerb | 2023 860.3-862.5 s; photo 2010; f_0355 | low turf bank about 1 m (ESTIMATED), bare earth at its foot |
| Black-and-white kerb, edge lines, centre dashes | right | paint survey (2023) | unchanged |
| Outside wall, crowd, bales, tyre stack, scaffold tower, trees behind the wall | right (bales from 2026, tyres from 2023: both drawn) | films | unchanged |
| Rhowin Road mouth, METZELER boards, signs | right | 2023 863-866 s | unchanged |

Cost, temporary section 40.3-41.6 km: worst view 246,029 -> 245,813 triangles, 107 -> 106 objects; whole section
340,403 -> 339,871 triangles, 221 -> 209 objects (inside crowd gone, one hut instead of three, barrier and boards gone,
the bank added).

## Fixes from review-v0.18.0 (13 Dec 2026, for 0.19.0)

Frames looked up at their true stations (`tools/film_survey.py frame`, docs/film-survey.md), not by file name. Each
change has a switch; with every switch off the build is 0.18.0 again.

| Place | 0.18.0 | Film (SEEN) | 0.19.0 (ESTIMATED sizes) | Switch |
| --- | --- | --- | --- | --- |
| Gooseneck exit, 41,040-41,170 L | the corridor kept the ground at road level for about 4 m behind the 1.4 m wall, then the elevation model climbed 1.5-1.8 m by 8 m out: an earth-coloured ramp above the wall's top, the crowd in the trench in front of it or sunk into it ("heads only") | 2023 863.2 s (41,000): a grass bank, people on its top; 864.2 s (41,020): people behind the hedge-bank from the chest up; 864.9 s (41,040): dry stone wall, timber fence behind, the field about level with the wall's top | the field set about 0.75 m up straight behind the wall, rising about 1 in 8 (`corridor.ground_shapes` profile entry), so the crowd stands on it and shows over the wall | delete the 41,040-41,170 entry |
| Gooseneck exit wall rail, 41,027-41,062 L (and every wall row whose notes say "timber rail on top") | the rail drawn as a solid 0.45 m timber board on the wall top: the brown band the review saw, hiding the crowd to their heads | 2023 864.4-865.6 s: "dry stone wall ~1.2 m with timber rail on top", the people seen through and over it | open posts (every 2.4 m) and two rails in `pole_wood` on the wall top (`street_furniture.railings`); the crowd may stand behind it | `scenery.rail_on_wall_open` |
| Windy Corner sentry box, 52,140 L (and 53,491 R) | a 2.4 x 2.0 m timber hut with a window and a mono-pitch roof (about 2.5 times too wide) | 2023 1076.6 s (frame s_52120, true 52,130) and 1102.1 s (53,470): a narrow upright timber box, open to the road, a seated marshal, on a concrete slab; about as wide as the bend sign's yellow board (about 1 m) | `street_furniture.sentry_box`: 1.0 x 0.85 x 2.25 m, back and sides, bench, a flat roof a little over the front, on a 1.3 x 1.2 m slab; for survey rows that say "sentry-box" | `race_day.film.sentry_box` (config/dressing.yaml) |
| Creg-ny-Baa approach, 55,373 L | a mapped 35 m2 outbuilding 5.1 m off the edge, styled by rule as grey pebble-dash: a long grey wall beside the road | 2023 1142.95 s (true 55,373): a gateway with cones, two grey panels and a wire fence, the stand beyond; 1142.57 s (55,360): metal hurdles and wire fence; no building | removed by hand (`data/building_fronts.csv` action `remove`, new: by map id, or every mapped footprint on that side and stretch nearer the edge than `setback_m`) | `scenery.building_fronts_remove`, or delete the row |
| Creg-ny-Baa mesh fence panels, 55,342 L | `fence_mesh`, opaque: a solid grey sheet about 2.5 m high | 2023 1142.6 s: the field shows through the panels | `fence_heras`: one 512 x 256 cut-out map (`textures.heras_fence`), a galvanised tube frame round welded mesh, alpha coverage kept down the mips; the same triangles | `race_day.survey_barriers.heras_cutout` |

Also: `scenery._moor_cover_v2` (and the cut-slope cover beside it) no longer crashes on a short section whose moor starts at
its last row (`rng.choice` on an empty array; the Gooseneck alone, 40.6-41.0 km, now builds); the lap is unchanged
(the guard only skips what used to raise). Cost, section builds before -> after (worst 180-degree view triangles /
objects; whole section): Gooseneck 40.3-41.6 km 248,955 / 108 -> 249,961 / 108 (the open rail is about 500 triangles more than the board); Windy Corner
51.8-52.5 km 84,761 / 75 -> 84,801 / 75; Creg-ny-Baa 54.9-55.7 km 180,116 / 157 -> 180,014 / 156. Textures: one
512 x 256 map (`fence_heras`, 0.17 MB with mips). With the Quarterbridge horizon change (docs/scenery.md) the lap
loses about 26 k triangles.

## The Joey Dunlop Foundation, Braddan Bridge (14 Dec 2026)

Chris: "The house behind the Jubilee Oak is the Joey Dunlop Foundation building. We need to remodel this to more closely
match the real life building." References: his Google Street View screenshot (Sept 2010; reference only, kept in
`work/aerials/`, not committed), the 2023 onboard (75.9-76.7 s), the 2016 Higgins onboard (195.3-196.2 s; the 2025
Harrison film shows only the fisheye sky here), his aerial of 13 Dec. Map footprint 19.2 x 8.9 m, front facing 173 deg,
about 30 m beyond the left-hander at 2,640-2,655 m.

| Fact | Source | Modelled (`config/landmarks.yaml`, `model: wings`) |
| --- | --- | --- |
| Red brick, steep dark slate, orange ridge tiles | SV 2010; 2023 film | `brick_red`, `slate_dark`, `ridge_look: pot_terracotta` (new) |
| West front gable: two tall round-arched windows upstairs, a ground-floor bay under a slate canopy | SV 2010; 2023 75.9 s; 2016 195.6 s | `openings` with `arched: true` (new; `lancet` round head), `bay.canopy` (new) |
| Main roof along the front with two gabled dormers, dark bargeboards | SV 2010; 2023; aerial | `dormers` (new: wall dormers rising from the balcony through the eave), `barge` (new) |
| East end: in 2010 and 2016 a plain side gable; by 2023 a second, wider front gable with two round-arched windows behind the balcony | 2016 195.3-196.2 s; 2023 75.9-76.2 s; aerial; Geograph 7602773 (15 Aug 2023) | the 2023 state: a front gable over the east 38 % |
| First-floor balcony, white railing, over a veranda on white posts, the full front east of the west gable | SV 2010; 2023 (the railing continues in front of the east gable) | `balcony` (new): deck 2.0 m deep at 3.0 m, posts every 3.2 m, railing, walls behind set back (`set_back_m`, new) |
| Black fascia, "The Joey Dunlop Foundation" in yellow bold serif | SV 2010; 2023 75.9-76.2 s (yellow on black still there) | `config/branding.yaml` `jdf_fascia` (Georgia Bold, #e9c227), centred on the balcony front |
| Dry-stone wall and green cabinet at the road (2010) | SV 2010; the aerial and the 2023 film show the paved forecourt and race barriers instead | not drawn (the forecourt entry is unchanged) |

ESTIMATED: every height (eaves 4.2-5.2 m, ridges 8.0-8.7 m), pitches (45-50 deg), the front's split (east gable 38 %,
dormer range 32 %, west gable 30 %), window sizes, the ground-floor openings under the veranda (hidden by spectators in
both films), the balcony depth. Not drawn: the stair at the balcony's east end (2010), the rear part the aerial shows
behind the mapped footprint. Switch: `enabled: false` on the new entry and `true` on "0.22 cottage" below it.

Cost, temporary section 2.35-2.95 km (built without a crash at the Jubilee Oak island): the house 524 -> 652 triangles,
+1 object (its branding quad joins the bld_brand material); whole section 360,021 -> 360,149 triangles, 229 -> 230
objects; worst 180-degree view 355,293 -> 355,419. Textures: none added; the fascia panel (973 x 54 px) fits the
existing 2048 x 1024 branding atlas. Offline render from 2,610 m compared with the 2023 frame at 75.9 s: massing,
gables, arched windows, balcony and lettering read as in the film.

Second pass (14 Dec, Chris: fix what was still unlike the photo and films):

| What | Source | Now |
| --- | --- | --- |
| Roofs too steep and high | 2023 75.6-76.2 s: the main roof's eave just over the balcony railing, its ridge above both gables' apexes, the gables' eaves about level with the arch tops | main eave 4.05 m (railing top 4.0 m), main ridge about 8.1 m; gables 40 deg, eaves 4.4 / 4.6 m, apexes about 7.1 / 7.9 m; dormers 3.0-5.0 m |
| White balusters with heavy rails | 2023 75.9-76.2 s: grey infill panels between light posts | `balcony.rail_style: panels` (new `_panel_rail`: `steel_grey` panels, `steel_white` posts every 1.6 m and top rail) |
| Arched windows plain dark | 2023 76.15 s: white frame and transom | `frame_white` surround, one white mullion and transom (`lancet` bars, passed through `openings`) |
| Ground floor under the veranda | Street View 2010 (ESTIMATED: both films hide it behind spectators) | wide glazed screen at the west end, glazed double doors near the middle, a window under the east gable, brick between (`balcony.ground`) |
| Stair at the balcony's east end (2010) | 2023: that corner is behind the barrier and crowd; the aerial does not resolve it | not drawn |
| Rear part behind the mapped footprint | Chris's aerial: a second slate roof, ridge along the front, behind the front range | `rear` (new): 7 m deep, eave 3.6 m, 35 deg (ESTIMATED); replaced in the third pass by the deep main roof |

Creg-ny-Baa's gable lettering, drawn by the same `wings` sign code, still reads the right way round (section build
54.9-55.7 km, render from 55,400 m). Cost after the second pass: the house 652 -> 480 triangles (the panel railing is
far cheaper than the balusters, the rear range adds about 30); section 360,149 -> 359,977 triangles, 230 objects; worst
view 355,419 -> 355,247. No new texture.

Third pass (14 Dec, the render beside the 2023 frame at 75.9 s): the massing still read wrong, the two gables dominating
with hardly any main roof. Now one big slate main roof runs the whole length with its ridge along the road (a `wings`
range along [0, 1], wall 2 m back, 10 m deep: the aerial shows the house deeper than the mapped 8.9 m; 45 deg, eave
4.05 m, ridge about 9.3 m); the two front gables project 2 m forward of it at the ends (4.5 m deep, 40 deg, apexes about
7.1 and 7.9 m, clearly below the main ridge); the balcony (grey panels), its fascia with the lettering, and the veranda
under it run only across the middle between the gables, the two dormers rising from the main roof just above the
railing; the gables' ground floors carry their own openings (the west bay under a wide slate canopy, 3.6 m; a window and
glazed door on the east gable, ESTIMATED). The orange ridge tiles are on the main ridge only (SEEN in Street View; on the
gables they showed as stray strips). Cost: the house 480 -> 434 triangles; section 359,931 triangles, 230 objects; worst
view 355,201. `tools/render_offline.py --hide` now works in `--draw reach` too (section builds have no .scn), so a
massing check can leave the trees out: the Jubilee Oak's trunk hides the middle of the house from every point on the
approach in our model, whereas in the 2023 film at 75.6 s the oak stands to the right of the house (the oak's or the
house's map position may be a few metres out: not changed here).

**Jubilee Oak against the house, checked (14 Dec).** Map: the oak point (236,541.0, 476,853.1; OSM "Jubilee Oak Tree")
is the centre of the mapped mini-roundabout ring; the house footprint (OSM "Joey Dunlop Foundation") is 25-36 m north
of it, its east end 3 m west of the oak. Chris's aerial of 13 Dec (north-up within about 2 degrees, judged by the
house's long side, 81 against the map's 83 degrees) puts the oak's crown centre about 2 m west and 3 m north of the
map point, within what a crown centre and a satellite's roof lean allow: both map positions stand. From the approach
(2,540-2,610 m) the map puts the oak 2-5 degrees left of the house's middle, so the trunk is in front of its middle,
and the films agree from there: the 2016 Higgins onboard (a true in-car camera, 194.6-195.6 s) has the trunk at 48-54 %
of the house's width from its west end, the 2023 film at 74.5 s 36 % and at 75.0 s 49 % (our render at 2,590 m,
1.1 m: 38 %). Only the 2023 frame at 75.6 s has the trunk at the east gable (about 85 %): that film is a chase camera
above and behind the rider, and from about 2,615 m our model puts the trunk at 26-36 % (render at 2,608 m, 2.2 m high,
1.5 m left: 26 %), reaching the east end only at about 2,628 m. No shift of a few metres fits all four frames (a
least-squares fit wants the oak 7-8 m south-east, into the carriageway, and breaks the 2016 frames), and moving the
point moves the road island and its edge (`road.islands`), which needs a reason in the findings. Not changed; if the
game shows the trunk wrongly placed at the bend itself, a screenshot from about 2,615-2,625 m would settle it.
