# QA: map buildings against the films, lap 0.40.19 (T-119)

Read-only QA session, 20 Dec 2026. Build: `out/backup/build_lap_v0.40.19` (`buildings.csv`, 2,215 rows).
Films (observation only, nothing copied): the 2023 onboard (`video_2023`), the April 2022 car film
(`video_car2022`) and the 2025 360 lap (`video_lap360_2025`, reprojected to side views). All times below are
film seconds. SEEN means the building, or its absence, was looked at in that frame. ESTIMATED means a judgement
(which map outline a building in the film belongs to, how tall it is, what it is made of when the light is poor).

## Summary

- **107 map outlines checked** (113 rows below, 6 of them listed but not checked; the paddock marquee outline has
  seven rows in `buildings.csv` and counts once). They cover the Mountain (39,300-55,000) within 150 m, the rule
  buildings within 25 m in open country, the ones near a marshals' hut or landmark, and the big rule sheds within 60 m.
- **43 are drawn wrong: 13 with high confidence, 20 medium, 10 low.** They are the wrong kind of building, have
  the wrong roof or walls, or stand where the films show none. 3 of the 43 are probably not there at all ("leave out").
  41 are right ("keep"). 21 were hidden by hedges and trees in every film ("cannot tell"). Those are screened from
  the driver too, so they matter less.
- **Two patterns cause most of the errors.** (1) The rule draws a big footprint as a farm **barn** even inside a
  housing estate, and even when the map tags it as a house (Signpost Corner approach, 58,5xx-58,8xx;
  Governor's Bridge; a guest house at 30,719). (2) The **Mountain shelters** (stone base, glazing all round, a dark
  pyramid slate roof) are drawn as white or dark gabled huts, except Duke's. Four landmark styles there are marked
  ESTIMATED in `config/landmarks.yaml`, and the films contradict them.
- **The worst five, by how much they show from the driver's seat:**
  1. 58,712 / 58,734 / 58,755 R, 19-22 m, approach to Signpost Corner: three bungalows of a housing estate are drawn
     as farm barns with green, grey and red metal roofs (360 3619.4-3620.8 s).
  2. The Mountain shelters: Mountain Box (46,170 R), Black Hut (47,468 R), the hut at 50,792 R, and the roofs of
     George's Folly (47,070 L), 54,251 R and Cronk-ny-Mona (58,377 R, 9 m from the road at a junction the owner knows).
  3. 30,719 R, 14 m: a two-storey rendered guest house (OpenStreetMap: house, bed and breakfast) is drawn as a
     430 m2 dark timber barn (360 2009.2 s).
  4. 42,039 R, 7 m, 26th Milestone: a green ribbed steel store is drawn as a pastel-blue gabled hut. The blue came
     from the portaloo beside it (360 2777.7 s).
  5. 35,371 L, 10 m: a white two-storey house with twin gables and tall stacks is drawn as a grey pebble-dash
     bungalow (360 2288.6 s).
- Next in line: Kate's Cottage. A flat-roofed stone outbuilding north of the house is in all three films but left
  out, while a dark timber hut is drawn 27 m back. Also the stone cottage at 16,800 R, drawn freshly whitewashed.
- The two buildings already with T-117 are only listed here: 18,340 R `4c50106e` (a grey outbuilding behind the
  11th Milestone wall: the green store drawn twice) and the cream house at 49,470 R beside the Victory Cafe. That
  house is not in `buildings.csv`, `house_types.csv`, `film_buildings.csv` or `dressing_items.csv` between 49,380
  and 49,560, so some other generator draws it.

## Actions for the objects lane

High confidence first. Styles use the names already in `buildings.csv`.

| # | Where | map_id | Action |
| --- | --- | --- | --- |
| 1 | 58,712 R | 5f2e8826 | style: bungalow, 1 storey, render_cream, tile_brown, hipped (not barn) |
| 2 | 58,734 R | 2b0712d8 | style: bungalow, 1 storey, render_white, tile_brown, hipped (not barn) |
| 3 | 58,755 R | 0f05632b | style: bungalow, 1 storey, render_cream, tile_brown, hipped (not barn) |
| 4 | 46,170 R | cc42e1c6 | landmark `Mountain Box` style: stone base with dark-framed glazing all round (nearest: stone_manx, large windows), slate_dark, **pyramid** roof with eaves |
| 5 | 47,468 R | 284b6f4d | landmark `Black Hut` style: stone_manx, glazed all round (pale frames), slate_dark, **pyramid** (the name is historical; the hut is not black) |
| 6 | 50,792 R | 9e6afcc0 | style: stone_manx with glazing, slate_dark, **pyramid** (was render_white, mono) |
| 7 | 58,377 R | a7e34f57 | style: stone_manx, slate_dark, **pyramid**, glazed front (was felt gabled) |
| 8 | 54,251 R | 4f2581c6 | roof_shape **pyramid**, glazed front (walls are right) |
| 9 | 47,070 L | 8532c447 | landmark `George's Folly hut`: roof_shape **hipped**, big glazed corner to the road (walls are right) |
| 10 | 30,719 R | 4b14228b | style: house, 2 storeys, render_white (faint pink), slate_grey, gabled, porch. Not barn: the map says house |
| 11 | 42,039 R | a8a89c76 | style: green ribbed steel store, flat roof, no windows (as `data/marshal_huts.csv` `steel_store`, metal_green) |
| 12 | 35,371 L | d36dbdb3 | style: house, 2 storeys, render_white, slate_grey, two gables to the road, tall stacks |
| 13 | 16,789-16,803 R | b32a321a, 163def54 | style: cottage, stone_manx (whitewash mostly gone), slate_grey, big end stacks. Which of the two outlines is the cottage seen: ESTIMATED, the nearer (b32a321a) |
| 14 | 25,120 R | 2c2e47f8 | leave out (landmark `omit`): open field behind a tree belt in two films |
| 15 | 25,162 R | 00971a84 | leave out (landmark `omit`): same field, a gate, no building |
| 16 | 54,585-54,602 R | d9423cc2, 7a7fd15f | Kate's Cottage: draw the north outbuilding as stone_manx, flat grey roof, 1 storey, 10-15 m back (un-omit `yard north of the house` or restyle d9423cc2), and drop the dark timber hut |
| 17 | 59,942 R | a2900c58 | style: house, 2 storeys, render_white, slate_grey (not barn) |
| 18 | 56,048 R | 146e54aa | style: farmhouse, 2 storeys, grey stone/roughcast, slate, end stacks (not barn) |
| 19 | 58,538 / 58,555 L | 291dc066, 038930f6 | style: house or bungalow, render_white, slate or tile_brown (not barn) |
| 20 | 58,773 L | 78952078 | style: bungalow (not barn), low confidence: hidden behind a garden hedge |
| 21 | 7,917 R | 5480a6c7 | style: bungalow, render_white, slate_grey (a housing close, not a barn) |
| 22 | 19,958 L | 775d10c2 | style: house, 2 storeys, render_cream, slate (no barn there; a farmhouse 30-70 m further on) |
| 23 | 19,062 L | 94487521 | roof: slate_grey, gabled (not flat felt); the building sits below road level |
| 24 | 19,681 R | 69a71acf | style: outbuilding, dark green (steel or painted timber), flat or mono roof |
| 25 | 55,360 R | 3d35232f | style: green ribbed steel store, flat roof |
| 26 | 56,934 R | c24ecc39 | style: outbuilding, grey stone or block, flat roof |
| 27 | 32,692 R | 782e4026 | style: bungalow, 1 storey, render_white, slate_grey (was 2 storeys pebble-dash) |
| 28 | 29,505 L | cbe83ade | style: dormer bungalow, brick_red ground floor, slate_grey with a box dormer |
| 29 | 29,535 L | 1be038e9 | style: 1 storey, render_white, slate_grey (the Wildlife Park's low entrance building) |
| 30 | 23,005 R | dbbe8fd1 | storeys 1, render_white, slate_grey (was 2-storey cream) |
| 31 | 22,977 / 22,985 R | 651d7a4c, e6ed0571 | render_white, slate_grey, gabled. They borrowed the Old Courthouse's castellated stone look |
| 32 | 39,485 / 39,520 L | 026811bf, 9f0e7c14 | roof tile_red (or tile_brown); check they sit below road level as in the film |
| 33 | 38,945-39,057 R | fbe67e35, 1ef77f27, dcf92334, fe7d96ce | group: bungalow / dormer bungalow, render_white, tile_brown or tile_red (fbe67e35 is stone_manx now) |
| 34 | 3,252 R | a606650b | style: outbuilding, cladding_green (a green clad shed in a works yard) |
| 35 | 25,452 L | d79ec013 | wall stone_manx or pebbledash_grey, slate (low confidence on which outline) |
| 36 | 57,779 L | 25e30529 | style: timber shed, red-brown (no white rendered box seen) |
| 37 | 30,749 R | 20694835 | leave out, low-medium: open field; a tree clump could hide it |

**Rule fixes these suggest** (for the objects lane to weigh; ESTIMATED): do not pick `barn` when the map class is
`house`, or when the outline's neighbours within about 60 m are houses. In a housing cluster, an outline of 140 to
260 m2 is a bungalow or a detached house. On the Mountain and at Cronk-ny-Mona, give every marshals' shelter
the Duke's look (`913dc3b8`: stone base, glazing, pyramid slate). When a film row styles an outline, keep the look of
the neighbouring building or object it described (Old Courthouse, portaloo) off the outline.

## Every building checked

Set-back is `edge_m`. "Drawn" is `kind / storeys / wall / roof / roof_shape` from `buildings.csv`. Films:
**car** = car 2022, **2023** = 2023 onboard, **360** = 360 lap 2025; times in seconds. All film entries are SEEN
unless they say hidden. The verdict, and which outline a film building belongs to, are ESTIMATED.

### The Mountain, 39,300-55,000 (group a, all 23)

| Station | Side | Set-back | map_id | Drawn | Films | Verdict | Conf. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 39,309 | R | 49.0 | 4f13f65d | landmark house beyond the deck, 1 st white, brown tile | 2023 808.7 a grey house roof beyond the hedge | keep | med |
| 39,309 | R | 23.8 | f21165f7 | barn, stone, green metal | 360 2612.6-2616.5 paling fence, ground falls steeply, no roof seen; car 2255.6 trees | cannot tell (a barn on a suburban hillside is unlikely) | low |
| 39,485 | L | 4.5 | 026811bf | detached 2 st cream, slate | 360 2629.8-2631.6 a red-brown tile roof and a brick stack just above the hedge, the house below road level; car 2266-2268, 2023 817-819 hedge | restyle roof tile_red | med |
| 39,520 | L | 11.7 | 9f0e7c14 | detached 2 st white, slate | 360 2632.6 roofs below the hedge; car 2269.4 hedge | restyle roof tile_red | med |
| 39,570 | L | 38.2 | a0f37d30 | barn, stone, red metal | car 2270.3 a white rendered wall in trees; 2023 820.3, 360 2636.3 trees | cannot tell | low |
| 40,978 | L | 2.2 | 35095df1 | Gooseneck marshals' shelter (model) | car 2352.3, 360 2723.3 stone shelter, glazing, dark pyramid roof | keep (check the model's roof is pyramid) | high |
| 42,039 | R | 7.0 | a8a89c76 | outbuilding pastel_blue, felt, gabled (film:2023) | 360 2777.7 green ribbed steel store and a blue portaloo behind blocks by a gate; car 2397.5 blue box; 2023 885.1 portaloo and marshals | restyle green steel store | high |
| 46,170 | R | 17.2 | cc42e1c6 | Mountain Box, render_white, slate_grey, gabled | 360 2977.5-2979.0 stone plinth, glazing all round, dark pyramid roof, mast; car 2577.2/2578.7 the same; 2023 959.6 marshals by it | restyle | high |
| 47,070 | L | 1.1 | 8532c447 | George's Folly hut, stone, slate_dark, gabled | car 2620.9, 2023 976.6, 360 3022.0 stone, big glazed corner, hipped roof | restyle roof hipped | high |
| 47,468 | R | 5.6 | 284b6f4d | Black Hut, timber_dark, felt, gabled | car 2639.7, 2023 983.8, 360 3040.2/3041.2 stone base, glazed all round, pyramid slate, a bench | restyle | high |
| 48,851 | R | 7.6 | 90c8e886 | Graham Memorial (own model) | not looked at (landmark with its own model) | not checked | - |
| 49,474 | R | 54.0 | 02c50eec | Victory Cafe | with T-117 | not re-checked | - |
| 49,620 | R | 20.7 | 06d8cf8f | Bungalow stone hut, stone, slate, gabled | car 2741.7, 2023 1027.6, 360 3144.2/3145.6 small stone hut, slate gable | keep | high |
| 49,638 | R | 47.0 | a8a9aeda | outbuilding white, flat (rule) | 360 3145.6 portaloo, signs, fencing; nothing distinct at 47 m | cannot tell | low |
| 49,643 | R | 27.5 | af603a9f | Bungalow tram station (model) | 360 3144.2 steep-gabled station | keep | high |
| 50,792 | R | 9.0 | 9e6afcc0 | outbuilding render_white, slate, mono (film:2023) | car 2791.5, 2023 1051.0, 360 3210.2/3211.3 stone glazed shelter, dark pyramid roof | restyle | high |
| 51,624 | L | 4.1 | 913dc3b8 | Duke's shelter, stone, slate, pyramid | car 2829.8, 2023 1067.3, 360 3253.7 stone base, brown-framed glazing, pyramid | keep (the model for the others) | high |
| 52,219 | L | 15.9 | 67e1bd41 | Windy Corner marshals' hut (model) | car 2857.1, 360 3284.2/3285.3 pyramid-roofed stone shelter at the gate | keep (check roof) | high |
| 53,615 | L | 6.4 | ccad5df7 | Keppel Gate shelter, stone, pyramid | car 2918.4, 2023 1104.7 pyramid-roofed shelter on the bank top with a portaloo; 360 3349.5 shows only the bank (the 360's station is about 40 m off here) | keep | med |
| 54,251 | R | 7.2 | 4f2581c6 | outbuilding stone, slate, gabled (film:2023) | car 2945.6, 360 3377.8/3378.8 stone shelter, glazed front, pyramid roof | restyle roof pyramid | high |
| 54,585 | R | 27.4 | d9423cc2 | outbuilding timber_dark, felt, flat (rule) | 360 3399.0 a long low stone outbuilding with a flat grey roof 10-15 m back, north of the house; 2023 1126.9 its flat roof beyond the house's gate; car 2964.2 a low grey roof at the north end | drawn wrong: restyle stone, flat roof (or omit, and un-omit the yard outline) | med |
| 54,602 | R | 2.4 | 7a7fd15f | Kate's Cottage yard (omitted: "no building there") | as the row above | un-omit, or draw the outbuilding from d9423cc2 | med |
| 54,614 | R | -0.8 | 1167dd86 | Kate's Cottage (model) | not re-checked (own model, remodelled 15 Dec) | not checked | - |

### Open country, rule buildings within 25 m (group b), sheds over 150 m2 within 60 m (group d), and near huts or landmarks (group c)

| Station | Side | Set-back | map_id | Drawn | Films | Verdict | Conf. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3,069 | R | 11.4 | 255ceeb6 | outbuilding pebble-dash, slate | 360 447.4 low light shed behind trees in a works yard; car 225.1 yard mouth | cannot tell | low |
| 3,089 | R | 9.4 | 829f98c4 | barn, grey cladding | car 225.1 yard with a grey-white structure; 360 447.4 low shed; 2023 88.0 yard mouth | keep (works yard) | med |
| 3,252 | R | 8.0 | a606650b | outbuilding pebble-dash, metal grey | 360 459.5 dark green clad shed in a scrap/works yard below the road; 2023 91.6 yard | restyle cladding_green | med |
| 3,521 | R | 24.0 | 95d36344 | detached 2 st white, 457 m2 | car 249.3, 2023 96.0, 360 475.1 all trees | cannot tell (screened) | - |
| 3,940 | L | 24.8 | b9234724 | semi 2 st cream | car 271.9, 2023 104.0, 360 501.7 hedge and trees | cannot tell | - |
| 3,957 | L | 26.1 | 4a82fe7b | detached 2 st magnolia | as above | cannot tell | - |
| 3,958 | R | 15.5 | 5f820827 | semi 2 st pebble-dash | 2023 104.2 grey-white house over the hedge; 360 502.3 white wall above it | keep | med |
| 7,917 | R | 47.2 | 5480a6c7 | barn, stone, metal grey | 360 750.3 white bungalows and a white garage block in a close ~40 m back; 360 752.1 hedge; car 515.1, 2023 168.9 white bungalows | restyle bungalow | med-low |
| 12,260 | L | 22.3 | 76c9ae80 | detached 2 st stone (film) | car 756.3/758.1, 360 1001.6 stone two-storey range left of the Ballacraine Hotel | keep | high |
| 12,266 | L | 36.1 | 69a8d5a0 | detached 2 st stone (film) | 360 1003.0 cream two-storey cottage behind | keep (cream, not stone, low) | med |
| 12,286 | L | 37.2 | 9c12bc59 | outbuilding timber, flat (rule) | not seen | cannot tell | - |
| 14,526 | R | 13.0 | e0f05c3a | The Black Dub sheeted building | not looked at (named landmark) | not checked | - |
| 16,497 | L | 14.6 | 6d152081 | cottage 1.5 st white, slate | 360 1243.5 brown timber garden shed in front, a white low house with grey roof behind trees; car 993.1 white building behind trees | keep | med |
| 16,789 | R | 21.3 | 163def54 | cottage 1.5 st white | 360 1259.5-1260.5 one old stone cottage, whitewash mostly gone, ivy, end stacks; car 1007.6 and 2023 358.2 hidden | restyle stone (see 16,803) | med |
| 16,803 | R | 9.6 | b32a321a | cottage 1.5 st white | as above, ~15 m back across a field | restyle stone_manx, weathered | high |
| 18,340 | R | 4.8 | 4c50106e | outbuilding pebble-dash | with T-117 (drawn twice with the 18,350 R store) | not re-reported | - |
| 19,039 | L | 9.6 | a6bc6f03 | cottage 1.5 st white, slate | 360 1370.7 a slate pitched roof at the road edge, the building below road level | keep | med |
| 19,062 | L | 1.2 | 94487521 | detached 1 st cream, felt, **flat** | as above; beyond it a yard with a small green-and-blue painted hut | restyle roof slate, gabled | med |
| 19,681 | R | 3.6 | 69a71acf | outbuilding white render, slate | car 1153.6 a dark green hut by a gate; car 1155.0 a grey-green shed at the hedge; 360 1408.8-1410.4 gorse bank hides it; 2023 410.1 hidden | restyle dark green hut | med |
| 19,958 | L | 23.2 | 775d10c2 | barn, stone, green metal | 360 1421.5 open field, no barn; 360 1423.9-1424.6 a cream two-storey house and a whitewashed stone cottage at ~19,990-20,030; car 1169.6/1171.0 a drive and a white wall | restyle house | med-low |
| 22,977 | R | 21.4 | 651d7a4c | detached 2 st stone, brown tile (film: "castellated") | 360 1577.6 behind the Old Courthouse a white rendered two-storey house with slate and stacks | restyle render_white, slate | med-low |
| 22,985 | R | 15.1 | e6ed0571 | detached 2 st stone, red tile, hipped (film) | as above | restyle render_white, slate, gabled | med-low |
| 22,985 | R | 0.2 | 38673862 | The Old Courthouse (civic) | car 1331.6, 2023 480.9, 360 1577.6 | keep | high |
| 23,005 | R | 31.6 | dbbe8fd1 | detached 2 st cream (rule) | 360 1578.9 set back between the Courthouse and the Mitre: a white one-storey cottage with slate | restyle 1 storey white | med |
| 23,015 | R | 17.0 | 6b57c0cb | The Mitre south wing | 360 1578.9 the Mitre, white, two storeys | keep (double drawing with the Mitre landmark ranges not checked: needs a render) | med |
| 23,051 | R | 1.3 | 565ec4e7 | terrace 2 st white, slate, **hipped** | 360 1582.6, car 1335.9 white 1.5-2-storey cottages, slate, gabled, green doors | keep (roof gabled, minor) | high |
| 25,120 | R | 12.7 | 2c2e47f8 | outbuilding stone, felt | 360 1718.8/1719.9 (bare trees, see-through) tree belt and an open field; car 1457.7/1459.1, 2023 520.7/521.1 trees | leave out | med |
| 25,162 | R | 8.6 | 00971a84 | outbuilding stone, felt | 360 1721.1/1722.2 field, a gate, no building; car 1461.1, 2023 521.8 trees | leave out | med |
| 25,438 | L | 45.7 | babd2922 | detached 2 st cream | 360 1737.1 a grey stone or roughcast two-storey house with slate and brick stacks | keep | low |
| 25,452 | L | 24.3 | d79ec013 | semi 2 st white, grey tile | as above | restyle stone or grey roughcast | med-low |
| 25,473 | L | 12.4 | 5dde0749 | bungalow white, slate | 360 1735.9 side-road mouth, trees | cannot tell | - |
| 26,842 | L | 46.7 | bc78c245 | bungalow cream, grey tile | 360 1802.9/1804.3 white house with grey roof across a field | keep | med |
| 28,704 | R | 7.3 | 8ca69f0b | outbuilding pebble-dash, slate | 360 1912.0/1912.9 cream-rendered single garage, timber up-and-over door, hipped grey roof | keep (minor: render_cream, hipped, garage door) | high |
| 28,788 | R | 23.1 | f0b6747a | cottage white | 360 1916.6 long low white building, grey roof, behind trees; car 1661.1 white through trees | keep | med |
| 28,790 | R | 35.2 | 666e906b | barn, white render | as above | keep | med |
| 29,505 | L | 21.7 | cbe83ade | detached 2 st stone, hipped | 360 1946.8 a dormer bungalow: brown brick ground floor, slate roof, box dormer, behind a stone wall | restyle dormer bungalow | med |
| 29,535 | L | 29.0 | 1be038e9 | detached 2 st stone, hipped | 360 1948.0 a long low white building with grey roof at the Wildlife Park entrance, a green kiosk, a portakabin | restyle 1 storey white | med-low |
| 29,537 | L | 54.2 | 087325ca | cottage stone | not seen | cannot tell | - |
| 29,562 | L | 23.2 | 87de7d60 | outbuilding stone, felt | 360 1949.9 tarmac car park | cannot tell (maybe the kiosk) | low |
| 30,645 | L | 9.1 | 23b90ace | cottage white | car 1753.2 white cottage, grey roof | keep | med |
| 30,646 | L | 22.4 | 01393d87 | bungalow white, brown tile | 360 2005.3 gate between curved walls, a white house behind trees | keep | med |
| 30,719 | R | 13.8 | 4b14228b | **barn** timber, metal grey, 430 m2 (map: house, B&B) | 360 2009.2 a pale rendered two-storey cottage with a gabled porch, gate and paling fence; 2023 623.3 fence and gate | restyle house | high |
| 30,749 | R | 59.7 | 20694835 | barn, green cladding | 360 2011.3-2012.8 open field to the hills, a tree clump | leave out | low-med |
| 32,692 | R | 45.9 | 782e4026 | detached **2 st** pebble-dash, grey tile | 360 2139.8 a long low white bungalow across a lawn; 2023 661.5 the same | restyle bungalow | med |
| 32,698 | L | 22.6 | 3e59fac5 | bungalow magnolia | car 1870.9, 2023 662.2, 360 2141.7 trees | cannot tell | - |
| 32,797 | R | 44.5 | aef444c3 | bungalow white | car 1876.2, 2023 664.3, 360 2147.2 conifers, palms | cannot tell | - |
| 35,371 | L | 10.1 | d36dbdb3 | bungalow 1 st pebble-dash grey, brown tile | 360 2288.6 a white two-storey house with twin gables and tall stacks behind a stone wall; car 2004.6 white house | restyle | high |
| 35,479 | R | 54.8 | 5db2001a | detached 2 st brick | car 2010.8, 2023 720.7, 360 2294.7 trees | cannot tell | - |
| 38,945 | R | 53.3 | fbe67e35 | detached 1 st **stone**, slate | car 2233.6, 360 2587.5, 2023 801.3 white bungalows and dormer bungalows with brown/red tile roofs on the slope below the road | restyle (group) | med |
| 38,947 | L | 11.7 | 24181a57 | outbuilding timber | 360 2582.8 bungalows behind a hedge, garden | cannot tell (a garden shed is plausible) | low |
| 39,011 | R | 54.7 | 1ef77f27 | detached 2 st white, grey tile | as 38,945 | restyle (group) | med |
| 39,033 | R | 55.4 | dcf92334 | detached 2 st white, slate | as 38,945 | restyle (group) | med |
| 39,057 | R | 57.7 | fe7d96ce | detached 2 st pebble-dash, red tile | as 38,945 | keep roof; walls white | med |
| 39,087 | L | 8.4 | b8aa73d3 | outbuilding pebble-dash | 360 2593.6/2595.3 cream houses behind a hedge and paling fence | cannot tell | low |
| 39,123 | R | 20.2 | 56e33b46 | villa 2 st buff | 360 2598.8/2600.6 a white two-storey house with slate, a red-tile mock-Tudor bungalow, a buff house; car 2242.8 | keep | med |
| 39,146 | R | 21.3 | b2392547 | villa 2 st white, brown tile | as above | keep | med |
| 39,169 | R | 18.9 | d6583b27 | detached 2 st white, grey tile | as above | keep | med |
| 55,360 | R | 18.8 | 3d35232f | outbuilding white, felt, flat | 360 3437.2 a green ribbed steel store behind the bank; 2023 1142.1 a dark green box (1141.3: a white race-week cabin at the verge) | restyle green steel store | med |
| 55,415 | L | 9.7 | 7b847b3f | Creg-ny-Baa stepped stand | not looked at (landmark) | not checked | - |
| 56,048 | R | 57.0 | 146e54aa | barn, stone, green metal | 360 3475.2-3477.4 a two-storey grey stone or roughcast farmhouse, slate, end stacks, abeam ~56,045; 2023 1157.9 its roof over the hedge | restyle farmhouse | med-high |
| 56,085 | R | 32.1 | 418f5598 | barn timber | 360 3475.8 low grey sheds and a stone byre | keep | med |
| 56,096 | R | 53.5 | fe0e1d6f | barn green cladding | as above | keep | med |
| 56,934 | R | 21.6 | c24ecc39 | outbuilding timber_dark, slate, gabled | 360 3512.8 a small grey stone or block hut with a flat roof alone in the field; car 3080.7, 2023 1171.7 too wide to pick out | restyle grey, flat roof | med |
| 57,769 | L | 22.9 | 658b9ccd | outbuilding timber | 360 3554.6/3555.8 terraced spectator site behind a paling fence, two small red-brown timber sheds; 2023 1185.8 the race-week grandstand | keep | med |
| 57,772 | L | 2.0 | bcd0705b | Hillberry building in the trees, timber | as above | keep | med |
| 57,779 | L | 6.7 | f24b9fe0 | Hillberry building in the trees, timber | as above | keep | med |
| 57,779 | L | 12.0 | 25e30529 | outbuilding white render, flat (rule) | as above, no white box | restyle red-brown timber | low-med |
| 57,792 | R | 19.2 | 8b72a4aa | "industrial", green cladding, 12 m2 | car 3122.1, 360 3556.9 trees and undergrowth | cannot tell (kind should be outbuilding) | low |
| 58,377 | R | 9.4 | a7e34f57 | outbuilding stone, felt, gabled | car 3153.6/3155.4, 2023 1197.7, 360 3594.0/3595.4 Cronk-ny-Mona shelter: stone, glazed front, pyramid slate roof | restyle roof pyramid | high |
| 58,509 | R | 59.9 | 345f8556 | detached 1 st cream, brown tile | 360 3602.2/3604.8 housing estate: brown-roofed bungalows, cream semis | keep | med |
| 58,538 | L | 50.3 | 291dc066 | **barn**, grey cladding | 360 3605.3 a white rendered house with dormers; 3607.4 garden fences | restyle house | med |
| 58,555 | L | 24.7 | 038930f6 | **barn**, stone | as above | restyle house | med |
| 58,565 | R | 11.9 | 0d471b05 | detached 2 st cream | 360 3608.8 a house with a red (brick or painted) gable; car 3165.6 a bungalow | keep (maybe brick_red) | low |
| 58,586 | L | 24.2 | 07a1d768 | villa 2 st stone | 360 3605.3 white render with slate nearby | restyle render_white | med-low |
| 58,712 | R | 19.2 | 5f2e8826 | **barn**, green cladding, red metal | 360 3619.4/3620.8 bungalows, cream/white render, brown tile hipped roofs, conservatories, behind a stone wall and paling fence; 2023 1204.2 bungalows; car 3178.2 | restyle bungalow | high |
| 58,734 | R | 18.6 | 2b0712d8 | **barn**, stone, metal grey | as above | restyle bungalow | high |
| 58,755 | R | 22.3 | 0f05632b | **barn**, grey cladding | as above | restyle bungalow | high |
| 58,773 | L | 23.9 | 78952078 | **barn**, grey cladding | car 3180.8/3182.6, 2023 1205.7, 360 3624.3/3625.7 tall garden hedge, paling fences | restyle bungalow | low-med |
| 58,802 | L | 21.7 | 5d37c3f3 | villa 2 st white | as above | cannot tell | - |
| 58,831 | L | 20.3 | 748c992d | bungalow white | as above | cannot tell | - |
| 58,998 | L | 33.0 | 1fbc8f0d | detached 2 st pebble-dash grey | 360 3638.9/3640.5, car 3193.2, 2023 1214.9 an estate of cream/buff two-storey houses, brown-grey tile roofs | keep (cream render reads closer) | med |
| 59,049 | L | 20.2 | 5131700f | villa 2 st cream | as above, seen as a group | keep | low |
| 59,079 | L | 35.3 | 718cb9ac | detached 2 st cream | as above | keep | low |
| 59,092 | L | 18.7 | dc853e96 | detached 2 st brick | as above | keep | low |
| 59,187 | L | 25.0 | d84c6673 | semi brick_buff, red tile | as above | keep | low |
| 59,202 | L | 25.0 | 03875545 | semi pebble-dash | as above | keep | low |
| 59,700 | R | 48.0 | a338e4b0 | barn stone, flat, 394 m2 | 2023 1232.9, 360 3707.0 woodland above a slate wall; a faint grey wall deep in the trees (360 3702.8) | cannot tell | low |
| 59,734 | R | 34.7 | f7b593f5 | barn timber | as above | cannot tell | low |
| 59,942 | R | 26.9 | a2900c58 | **barn**, green cladding, 349 m2 | 360 3751.4 a white rendered two-storey house with large windows up the wooded bank; 2023 1246.1/1248.0 trees | restyle house | med |
| 60,543-60,577 | L | 23.0-23.9 | 5aba0f7c (7 rows) | white canvas marquees (rule; hand) | 2023 1264.2/1264.5 white temporary structures behind the paddock wall in race week; 360 3808.5/3811.0 (2025, not race week) empty tarmac | keep as race-week dressing | high |

The car film does not cover 59,600 onward (Governor's Bridge is closed to traffic; its frames stop at 3242.6 s).

## Method

1. Candidates from `buildings.csv` (`work/qa_buildings/cands.py`, private): (a) every building at 39,300-55,000
   within 150 m (23); (b) `rule` buildings within 25 m where the survey's edge rows within 60 m on that side are
   hedge, bank, wall, fence or field and the other side has at most one town edge (55); (c) buildings within 30 m
   of a `data/marshal_huts.csv` row or a placed landmark with its own model (cabin, stand, memorial, building) on
   the same side (16); (d) `rule` buildings over 150 m2 within 60 m outside the towns (23). That gave 117 rows,
   grouped into 72 film places (outlines on the same side within 30 m share a place).
2. For each place, a sheet of six frames: the car film and the 2023 onboard each at the station minus
   max(40, 1.1 x set-back) and minus max(12, 0.35 x set-back), using `film_survey.Alignment`; the 360 lap at a
   forward-side view and an abeam view (`work/lap360_t108/align360.py` and its v360 view, yaw 39 = ahead).
   Where a sheet was unclear: more 360 frames with zoom, pitch or other yaw, and crops of the car and 2023 frames.
3. Judged by what is beside what (gates, junctions, walls), not by the station alone. The 360 lap was about 40 m off
   at Keppel Gate (53,600), and up to 20 m off elsewhere.
4. No render was needed. `buildings.csv` states what is drawn, and the lap build was running.

## Not checked

- Skipped as named landmarks with their own models: Graham Memorial, Kate's Cottage house, the Victory Cafe,
  Creg-ny-Baa stand, the Black Dub sheeted building, the Ballacraine Hotel front and walled terrace, the Mitre
  south wing's model. The Mitre's possible double drawing (map outline 6b57c0cb and the landmark ranges) needs a render.
- Candidates not looked at for time: 39,239 R `2aea51fa` and 58,665 R `2a3fe608`.
- Not in scope: town streets (Douglas, Union Mills, Crosby, Ballacraine village, Kirk Michael, Ballaugh, Sulby,
  Ramsey), rule buildings 25-60 m back under 150 m2, and anything beyond 150 m.
- Harrison's onboard was not used (three films covered every place but Governor's, where two did).

## Noticed in passing (not chased)

- 19,040 L: a small bright green-and-blue painted hut in a yard beside the road (360 1370.3, 1370.7). No outline in `buildings.csv`.
- 20,010-20,030 L: a whitewashed rubble-stone cottage at the road edge (360 1424.6). No L outline between 19,958 and 20,100.
- 26,830-26,850 R: a small dark timber shed at the verge (car 1556.7). No R outline there.
- 25,400-25,440 R: the haulage yard is drawn (4 barns). It agrees with car 1473.3 and 2023 525.8.
- Kate's Cottage: the landmark note "2023 onboard 1126.9-1127.4 s, no building there" is contradicted by the same
  frames' right edge (a flat grey roof behind the wall) and by the 360 lap 3399.0 s.
- Ramsey's edge (38,900-39,600) has many brown and red concrete-tile roofs. The rule mostly gives slate there.
- The sheets and frames are in `work/qa_buildings/` (private, not committed).
