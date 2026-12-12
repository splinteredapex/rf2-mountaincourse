# Race-day crowds and life (v13)

`pipeline/crowds.py`, knobs in `config/crowds.yaml`, spots in `data/viewing_spots.csv`. It runs at the
end of the trackside dressing (`pipeline/dressing.py`), so it fills what walls, hedges and furniture
leave free. Crowds, marshals, flags, car parks and campsites are race-day items (`scenery.race_day`);
cars on drives and sheep on the Mountain are always there.

## Where the crowds are

`data/viewing_spots.csv`: 87 published viewing spots, one row per spot and side.

| Column | Meaning |
| --- | --- |
| `station_m` | data-file station (same frame as `data/pace_notes.csv` and `roadside_reference.csv`) |
| `side` | L / R / B, driver's left or right; the course runs clockwise, so "inside the course" = R |
| `length_m` | stretch centred on the station |
| `density` | 0 to 1, 1 = the busiest (Bottom of Bray Hill, Creg-ny-Baa, Ballaugh Bridge): `people_per_10m / 25` |
| `kind` | pavement, bank, field, hedge_top, hillside, perch, pub, seats, car_park, campsite |
| `people_per_10m`, `rows` | people per 10 m of each side, and rows deep |
| `stars_2008` | the official 2008 spectator guide's view rating (1 to 5) |
| `building` | a mapped building to centre the spot on (pubs, churches); the station is used if not found |
| `sources`, `evidence` | G08 / W (below) and what is published vs estimated |

The build writes `build/lap/crowd_spots.csv` (same spots in current build stations, with the head
count placed) and `build/lap/life_items.csv` (every car park, campsite and group).

**Sources.** G08: the official TT 2008 Circuit Guide, Spectators pages (iomtt.com, archived copies in
the project files, 14 to 26): spot names, star ratings, side where stated, facilities, parking fields.
W: current guides from web search excerpts (iomtoday "ten of the best places" 2024/2026, BikeSocial
spectator guide, roadracingcircuits Quarry Bends, Manx Radio and Visit Isle of Man on campsites, CAMRA
and pub guides). Facts only; no text copied.

**Estimated:** every head count, row depth and the exact extent of each spot; the side where the guide
does not say; campsite positions (Glenlough, Ballaugh, Braddan Bridge, Cronk-ny-Mona/Glen Dhoo). Not
modelled: people in the Douglas Grandstand and on the Hillberry stand (landmark models; would need
their seat geometry).

## Behind the real edge (v16r)

Chris, v16q lap: "the crowd stands unrealistically close to the circuit's edge; they should always be behind
barriers, walls, verges". Until v16q people stood at a nominal boundary (`edge_to_boundary_m`, or on the pavement),
whatever was drawn there. Now every wall, hedge, bank, fence, board and barrier panel the build draws is logged
(`Scenery.edge_log`), `Dressing.build_edges` turns the log into the edge groups at each station and side, and
everybody (spot crowds, background groups, marshals, marshal posts, stands, flags, car parks) is placed behind the
far face of the nearest one (`Life.where`, knobs under `edges:` in `config/crowds.yaml`):

- behind an edge they can see over: on the ground, `setback_m` behind it, never under 1.5 m from the road edge;
- behind a taller edge at a published spot: on higher ground behind it (lift, ESTIMATED), so heads show over the top;
  background groups are left out there;
- on the bank of a spectator enclosure: on its top;
- a published spot with nothing drawn in front: crowd barriers along the kerb where there is a pavement, else stakes
  and red-and-white tape 3 m off the road (`street_furniture.tape_fence`), and the crowd behind that (ESTIMATED);
- no edge and no spot: nobody in towns and villages; on open ground (the Mountain, unfenced fields) 5 to 9 m back.

**The measure, printed by every build** and written to `crowd_edge_check.csv` (the offenders, by station): people
nearer the carriageway than the nearest edge drawn at their station, and people with no edge who stand under 4 m
from the road. Pilot (Union Mills to Crosby): v16q rule 906 of 2,302 spectators (39.4 %) and 10 of 106 marshals -> 0 of 1,950 and 0 of 106. Full lap: v16q rule 17,720 of 35,866 spectators (49.4 %) and 203 of 358 marshals -> 8 of 32,303 (0.02 %) and 1 of 365; the nine left are listed in `crowd_edge_check.csv` (2,011 R, 23,693 R, 24,564 L, 31,148 R, 37,469 R, 38,148 R, 38,216 L, 47,826 R, marshal 54,624 R). `CROWD_BEHIND_EDGES=0` in the
environment builds with the v16q rule, to measure against.

## What is placed

| Item | Rule |
| --- | --- |
| Spot crowds | per spot: people_per_10m on each side, rows behind the wall or hedge line; nearer rows if a building is in the way; on a pavement where there is one |
| Scaffold grandstands (`seats`) | Braddan Bridge and Creg-ny-Baa: timber tiers rising from the road, seated crowd |
| Car parks (`car_park`) | rows of cars, vans, camper vans and motorbikes in the field 7 to 42 m behind the boundary |
| Campsites | dome and bell tents, camper vans, motorhomes, bikes, flagpoles, 8 to 58 m back |
| Background | small groups everywhere else: villages 1.2, towns 0.8, rural 0.3, Mountain 0.12 people per 10 m |
| Marshals | 2 orange tabards at every race-day marshal post, one more each ~320 m per side |
| Flags, bunting | flagpoles (mostly Manx, some Union, Irish, chequered) at pubs, campsites, car parks, stands; bunting along pub frontages |
| Cars on drives | 65 % of the house driveways from the front-boundary dressing |
| Sheep | groups of 2 to 9 every ~140 m on the open Mountain, 18 to 160 m out, both sides (white hill sheep, some brown Loaghtan) |

## Art and performance

One cut-out atlas `crowd` (2048 x 2048, DXT5, alpha test 191 like the trees), drawn by
`crowds.atlas()`: 96 people (standing, from behind, on camping chairs, children, marshals, flag
wavers), 7 vehicle profiles and 3 back views, 4 motorbikes, 2 tents, 4 flags, 6 sheep, bunting. Our
own drawings; no brands. Vehicles and tents are drawn white and tinted by vertex colour.

People are single cards facing the road, turned 35 degrees towards oncoming cars so they never show
edge-on. Each is 4 triangles; a car 32.

Kinds (`config/track.yaml` performance): Crowds (people, flags, tents) High and up, 450 m; Parked
(cars, vans, bikes) Medium and up, 400 m; Livestock (sheep) High and up, 500 m. Medium shows only
parked cars and the existing Spectators kit; Low shows none of this. Nothing collides.

Knobs: `density_scale` (all spot crowds), `background`, per-kind `fill`, `marshals.every_m`,
`sheep.enabled`.

## Numbers (full lap build, 8 Dec 2026)

38,300 people, 4,234 car park items, 839 campsite items, 49 cars on drives, 560 sheep. Worst view at
Full 693,000 triangles / 1,081 objects (v12 685,000 / 1,075). Texture memory: one 2048 atlas, about
5 MB with mips.
