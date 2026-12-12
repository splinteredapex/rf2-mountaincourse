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

## From the films first (12 Dec 2026)

Chris, 12 Dec (improvement item 4): crowds, marshal posts and race furniture from the films, not rules. The accuracy
pass (`docs/reviews/accuracy-s1..s4.md`) found most remaining 2-out-of-3 places are crowds, huts and panels where the
2023 film has none, or crowds busier than the film; race barriers agreed 48 % (review-v16r 5).

**The survey**: `data/raceday_survey.csv` (3,172 rows; `docs/film-survey.md`, "Race day"): people (density and
place), marshals, posts and huts, race barriers by type, flags and race furniture, every 10 m per side, from the
2023 360-degree film and the 2025 Harrison film. All SEEN. Reader: `pipeline/raceday.py`.

**What the generators do with it** (rules only in cells no film covers, as the edges do):

| Item | From the film | Rule that remains |
| --- | --- | --- |
| Spectators at a published spot | only on the stretch of the spot where a film shows people; density = the spot's published race-day figure times `film.spot_share` (few 0.3, group 0.6, crowd 1.0), never under the film's own class (ESTIMATED: the 2023 lap is a quieter session than race day) | the whole spot where no film covers it; `film.spot_when_film_empty` brings a share back where the film shows nobody (0 = as the film) |
| Spectators elsewhere | `film_people()`: few 1, group 3.5, crowd 9 people per 10 m (middle of each class, ESTIMATED) at the surveyed place (wall, bank top, garden, verge, behind barrier ...), behind the drawn edge; where nothing is drawn, at the surveyed setback but at least `film.bare_min_m` (4 m) off the road | background groups only in cells no film covers |
| Marshals | where the films show orange tabards (count from the row, else 2); two at every film post and hut | one every 320 m only where no film covers |
| Marshal posts, huts | `Dressing.film_furniture()`: film rows `post`, `hut` (not again within 60 m of one from the older film log) | the corner posts only where no film covers the corner |
| Race barriers | `Dressing.survey_barriers()`: the typed rows (red-and-white blocks, air fence, bales, sheeted fence, boards and banners, crowd barriers, tape), in two layers (safety at the road, crowd control behind); a `none` row overrules a lower-ranked sighting; wrapped round bales and tyre stacks as single things | config `extra` runs (seen); a named corner's board run only where the typed rows did not see it |
| Crowd barriers across openings | kept where a film shows crowd barriers within 10 m | drawn across drives and side roads only where no film covers (`scenery.gap_barriers_film_decides`) |
| Pole and lamp wraps | where a film shows padding or bales within 25 m | by distance from the road only where no film covers |
| TV towers, scaffold, tents, toilets | film rows `tv_tower`, `camera_platform`, `scaffold` (builders' scaffold on houses left out), `tent`, `portaloo` | the 14 rule towers and 13 rule enclosures only where no film covers |
| Flags, bunting, vans, cars, bikes, stands, campsites | `Life.film_extras()` | spot flags and pub bunting only where no film covers |
| Car parks and campsites in the fields | not visible from the road | as before, from the published spots (ESTIMATED) |

Which row speaks for a cell: 2023 high, 2023 med, 2025 high, 2025 med. For people the two films are joined (the
denser of the two). A low-confidence sighting places nobody on its own, but counts at a published spot; a
low-confidence `none` still counts as covered. `RACEDAY_FROM_FILM=0` in the environment (or `film.enabled: false`
in `config/crowds.yaml` and `race_day.film.enabled: false` in `config/dressing.yaml`) builds with the old rules.

**The measure**: `python tools/raceday_check.py build/lap` (film rows against the built meshes; a film cell is met
within one cell either way). Full lap, before and after:

| Sector | People agree, before | after | present found, before | after | absent kept, before | after | Right barrier class, before | after | People within 25 m, before | after |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Grandstand - Ballacraine | 65.7 % | 96.6 % | 60.4 % | 91.6 % | 67.1 % | 98.0 % | 45.7 % | 96.4 % | 8,723 | 2,848 |
| Ballacraine - Ballaugh | 74.1 % | 98.7 % | 50.6 % | 93.3 % | 77.9 % | 99.6 % | 32.5 % | 95.2 % | 7,868 | 1,704 |
| Ballaugh - Ramsey | 74.2 % | 97.9 % | 52.9 % | 91.5 % | 79.0 % | 99.3 % | 45.5 % | 92.2 % | 5,367 | 1,866 |
| Ramsey - Grandstand (Mountain) | 66.6 % | 98.5 % | 56.4 % | 91.2 % | 68.2 % | 99.7 % | 44.1 % | 97.0 % | 10,501 | 2,559 |
| LAP | 69.7 % | 98.1 % | 55.6 % | 91.8 % | 72.4 % | 99.3 % | 42.7 % | 95.5 % | 32,459 | 8,977 |

Barriers by class, lap (film cells of the class with the same class built within one cell; share of built cells of the class the film does not show):

| Class | Film cells | Found, before | after | Built and not in the film, before | after |
| --- | --- | --- | --- | --- | --- |
| blocks | 132 | 45.5 % | 75.8 % | 232 of 270 | 64 of 130 |
| air | 307 | 23.8 % | 88.9 % | 37 of 106 | 20 of 269 |
| bales | 74 | 0.0 % | 85.1 % | 6 of 6 | 5 of 62 |
| boards | 317 | 52.1 % | 96.5 % | 124 of 278 | 59 of 352 |
| panels | 475 | 49.9 % | 96.0 % | 510 of 726 | 24 of 464 |
| fence | 53 | 0.0 % | 90.6 % | 0 of 0 | 7 of 46 |
| tape | 32 | 34.4 % | 100.0 % | 275 of 288 | 41 of 75 |

Cells are 10 m of one side; 12,158 of 12,160 are covered by a film. "Before" is this branch without the change
(grip-and-events a2e4619, rules as v16r), "after" with it; both full-lap builds, both read from the meshes.
Race barriers drawn (m): air fence 2,106, red-and-white blocks 1,370, boards and banners 2,422, crowd barriers 3,178,
sheeted fence 356, bale runs 286, tape 228, plus 14 wrapped bales and 6 tyre stacks (before: air 212, blocks 860,
boards 1,664, panels 1,570, sheet 696). Film furniture placed: 22 marshal posts, 27 huts, 15 towers and scaffolds,
13 tents, 13 toilets, 57 flagpoles, 30 vans, 264 cars, 45 bikes; dropped as rules: 74 corner marshal posts, 14 TV
towers, 11 enclosures. Crowd behind the edge: 8,241 spectators, 1 in front of an edge, 1 on bare ground under 4 m;
373 marshals, 0 in front, 11 on bare ground under 4 m (at film posts where the build draws no edge).
Worst 180-degree view (`tools/view_budget.py`, same tool both builds): 744 objects and 742,011 triangles before,
743 and 732,651 after; the build has 116,000 fewer triangles. Still off: tape is drawn at published spots the film
shows people at with no edge in front (41 of 75 cells are that rule, ESTIMATED); blocks "not in the film" are mostly
red-and-white runs the new rows call air fence (drawn as blocks where their notes say alternating red and white); boards on bridge parapets and footbridges
(landmarks) stand where the 2023 film shows bare stone (Union Mills bridge, 4,110 to 4,170 m).

**Renders beside the 2023 film** at 12 places (Bray Hill, Quarterbridge, Braddan, Union Mills, Ballacraine, Glen
Helen, Barregarrow, Kirk Michael, Ballaugh, Parliament Square, the Bungalow, Creg-ny-Baa): `out/renders/raceday_<place>/
film_vs_render.jpg` (offline renders, not the game).

**Seen and estimated.** SEEN: that people, marshals, a barrier of that type, a hut, a tent stand at that station and
side (to about 20 m), and the density class. ESTIMATED: head counts within a class, the race-day share at published
spots, offsets within the setback class, which flag, vehicle types, the models. Not placed: big screens, loudspeakers,
gantries (no model); padding on walls and trees (only poles and lamps the build has are wrapped); people seen in
side-road mouths where the side road's own tarmac is.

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

### Marshals in openings (12 Dec, review-v16r)

The film marshals flagged as standing on bare ground 4 m from the road were at stations where nothing is drawn: the
rows say "at gateway", "at junction", "at junction mouth", "at wooden bus shelter", "at end of air fence". They now
stand in the opening, 0.7 m behind the line of the wall, hedge or bank that ends beside it (`Life.edge_line`, within
20 m along the road); a step back where something is in the way; on a closed side-road mouth where the film puts them
there (Quarterbridge, 1,988 m L, where none could be placed before). With no edge within 20 m they stand 4.3 m out on
the open verge. SEEN: station, side, count and the opening named in the row. ESTIMATED: the exact spot. The check
counts a person in an opening behind the edge line separately (`in_opening_behind_edge_line`), not as bare ground.
Seven section builds over the flagged stations (1,987 L, 4,686 R, 4,735 R, 7,538 R, 18,384 R, 33,482 L, 56,761 L,
58,024 R): marshals in front of an edge 0, on bare ground 0; every film group now has its full count. All of them go
through `self.tag == "marshal"`, so the Mountain's closed zone keeps them.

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
