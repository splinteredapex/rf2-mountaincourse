# Trackside dressing (v12)

`pipeline/dressing.py`, knobs in `config/dressing.yaml`, models in `pipeline/street_furniture.py`.
It runs inside the scenery build after the mapped walls, canopy hedges and film-logged items, so it only
fills what is still empty. `build/lap/dressing_items.csv` lists every item: kind, station, side, source.

Source column: **map** = OpenStreetMap / Overture point or line; **rule** = placed by a rule
(ESTIMATED: right kind of thing for the place, not a surveyed position).

| Item | Source | Rule |
| --- | --- | --- |
| Telegraph poles + 2 overhead wires | rule; map poles within 60 m too | every ~58 m on one side of rural and village road, behind the boundary; none in towns or on the open Mountain; side per stretch in the config |
| Street lamps | rule | towns every 32 m (staggered both sides), villages 40 m; style by stretch: column (Douglas), swan-neck concrete (villages), heritage black (Ramsey), post-top (Mountain approaches) |
| Front garden walls, hedges | rule | where houses face the road within 28 m and the map has no boundary; render / stone / hedge by stretch; a driveway with pillars or a garden gate per house |
| Field gates | map track + rule | at the mouth of every mapped farm track or service road outside towns, 5 m in (70 % gated), or at the mapped gate on it |
| Grit bins, bollards | rule | grit bins at public junctions on hills and on the Mountain; bollard pairs at some town junction corners |
| Benches, bins, bollards | map | OSM points within 25 m |
| Bus stops | map | OSM stops get a flag and timetable case; benches / bins at some (rule) |
| Petrol forecourts | map place | Overture gas_station places within 45 m: canopy, two pump islands, plain fascia (no brand) |
| Pub / shop fascias | map | lettering strokes on the fascia (no real names) |
| Marshal posts | rule | at every named corner in data/pace_notes.csv, outside of the bend, unless one is logged within 250 m |
| TV towers | rule | 14 corners listed in the config, outside of the bend, 9 m back |
| Spectator enclosures | rule | 13 corners: grass bank, crowd barriers, gazebos, 70 m long |
| Padding | rule | bales round poles and lamps within 3-4 m of the road; bales along the outside wall of corners tighter than 45 m |
| Woodland depth | canopy data | crowns from the canopy-height map 120-150 m from the road (beyond that: far woodland blocks with the horizon terrain) as crossed cards (TreesFar); bracken and saplings under dense canopy within 60 m; scrub along wood edges |
| Buildings out of reach | map | buildings more than 12 m from the road edge are `BldBack`: visual only, no collision |

## Race barriers, lamp heads and footbridge banners (v16r)

Chris's v16q lap: blue barriers are thin pieces without ends or depth; few red-and-white barriers; footbridges carry
no hoardings; lamp-post tops look terrible. The capture review (`docs/reviews/run-v16q-captures.md`) adds: 2 to 3 m
blue masses, loose blue sheets, striped pillars 2 m wide.

**Where the race barriers stand** now comes from the film survey, not the older log: every `edge` row of value
`barrier_temp` in `data/roadside_survey.csv` (187 rows, 7.8 km; SEEN, each with its film and time) at high or medium
confidence, the 2023 film first. `Dressing.survey_barriers` reads the kind from the row's notes:

| Notes say | Drawn as | Model (`pipeline/street_furniture.py`) | Triangles |
| --- | --- | --- | --- |
| red and white barrier, blocks, panels | red and white padded modules, 2.7 m long, 1.05 m high (film 2023 f_0108 Union Mills, f_0141 Ballagarey, f_0195 Glen Vine, f_0480 Kirk Michael, f_0712 Glen Duff) | `block_barrier` | 6 a metre |
| air fence, padded, foam | air fence: modules, rounded shoulders, pinched joins, closed rounded ends, at most 1.3 m (f_0258 Ballaspur) | `air_fence` | 16 a metre |
| sheet, tarpaulin, bales, "blue barrier" | sheeting on a body 0.45 m thick with posts, sagging between them (f_0308 Glen Helen) | `sheeted_barrier` | 9 a metre |
| board, hoarding, banner, sponsor names | printed hoarding 0.12 m thick on posts with back feet; our own boards (`ad_NN`), never the sponsor in the film | `sheeted_barrier(board=True)` | 9 a metre |
| yellow, crowd, pedestrian barrier | the existing yellow crowd barriers | `Scenery._panels` | 40 a metre |
| tyre stacks, concrete blocks, scaffold | not drawn (no model yet) | | |

Each run stands at the surveyed setback, pulled towards the road where a wall or hedge is drawn, so it is in front of
the permanent edge. `race_day.survey_barriers.extra` in `config/dressing.yaml` adds what the rows miss (white padding
at Ballaspur, f_0258; the red and white modules at Kirk Michael, f_0477 to f_0480). ESTIMATED: offsets, heights,
module sizes. Seen but not modelled: black-and-white painted kerbs (f_0321, f_0605, f_0655), tyre stacks.
`scenery.race_barriers_from_survey: false` (config/course.yaml) draws the older log's race rows instead.

**Depth and ends.** Every barrier is a closed body: `Scenery._wall` hands air fences, boards, sheeting and
red-and-white runs to the models above. Before, printed boards were 5 cm sheets with no top or ends, corner boards
12 cm slabs, and the air fence took the old log's 1.6 m height.

**Pole pads**: 0.44 m across, 1.6 m high, plain blue, plain red (both seen, f_0141) or red-white-red bands
(`bale_wrap`; the mix is ESTIMATED). They were 0.64 m across with metre-wide upright stripes.

**Lamp heads** (`lamp_head`): `column` 8 m tapered column, raked arm, flat LED lantern with a light panel underneath
(seen, f_0077 Braddan, f_1219 Hillberry); `column6` post-top lantern; `swan` concrete swan neck (ESTIMATED);
`heritage` black column, crook and hexagonal lantern (Ramsey). 40 to 80 triangles each, in the Poles kind.

**Footbridge banners** (`pipeline/landmarks.py _footbridge`): a footbridge the survey saw with a banner (Bray Hill
427 m, Ramsey 38,407 m) carries one board the width of the span on both faces, over the truss, from the public house
boards; the private build fills the same `ad_NN` slots from `private/`. Race-week bridges are now the lattice truss
too (f_0784), not a slab. Seen without banners, and left bare: the Bungalow (f_1030), Lezayre Road (f_0759),
Hillberry (f_1219).

Performance: new kinds in `config/track.yaml` `performance`: Poles (solid, 700 m), Wires (250 m, High),
Spectators (700 m, Medium), TreesFar (2,600 m, High), BldBack (2,000 m). So Medium stays light.
