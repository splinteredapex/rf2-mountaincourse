# Race-day crowds and life (v13)

> **Off by default since 15 Dec 2026** (Chris, after his 0.35.1 lap: "not adding any immersion due to their low
> quality"): `config/crowds.yaml` `enabled: false`, `config/dressing.yaml` `race_day.life: false`. Race barriers,
> boards, padding and flag panels stay. No work on this area until Chris asks; this page is kept for then.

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

### Supports for film-seen people behind tall edges (14 Dec, `edges.lift_mode: support`)

0.19.2 note 4 (floating crowd at Kirk Michael) brought `lift_mode: ground`: nobody stands above the drawn ground, and
people behind an edge they cannot see over are not drawn. Lap-wide 0.20.0 hid 14,878 people that way; the crowd fell
from 31,169 to 21,403 and the people `film_people` places where the onboard films show them from 2,565 to 1,813.
Compared group by group (life_items.csv, 0.19.2 against 0.20.0), the loss was mostly `crowd@bank_top`, `behind_barrier`,
`garden` and `wall` groups: Creg-ny-Baa approach 55.5-55.8 km L (145), 57.75 km R (77), Barregarrow 20.75 km R (59),
Union Mills 5.5 km L (35), Ramsey 37-38.5 km. The films there (2023 at 55,550, 20,800, 5,550 m) show people on bank
tops, sitting on a hedge bank, leaning on a post-and-rail fence in front of a hedge: they stand higher than the road.

`lift_mode: support` (default) keeps `ground` for everyone else, but people the films show (film_people, and the stretch
of a published spot where a film shows people) behind an edge taller than `see_over_m` stand on a support drawn for
them (`Life.support_at`, `Life.draw_supports`): its top `show_above_m` below the edge's top (the median edge height
over 7 m, so the top runs level), up to `support.depth_m` deep behind the edge, cut short by buildings and the next
edge; gaps up to `join_m` between people are one support; it runs `pad_m` past the last person. By the film's place:
an earth bank (grass top `grass_verge`, `bank` back slope; bank top, verge, field, hillside, behind barrier) or
timber staging, a step or trailer bed (`fence` timber; wall, garden, building, pavement, junction). Kind Spectators:
drawn, not solid; it stands behind a solid edge taller than 1.25 m, so no car reaches it. Taller than
`support.max_m` (bank 1.8 m, staging 1.4 m) or no room: they stay hidden. Rule-placed people the films do not show stay
hidden behind tall edges (no cheap support is plausible without a film; ESTIMATED). `support.skip_data_m` leaves out
39.3-55.4 km while the Mountain's spectators are reworked separately. `lift_mode: ground` = 0.20.0/0.21.0.

Every build writes `crowd_supports.csv` (one row per support: stations, side, kind, length, people on it, edge height,
top height, depth) and the float check counts people on supports as `support_bank` / `support_staging`, and as
unsupported unless the support was drawn under them at their feet's height (within 0.1 m).

SEEN: that people stand there (station, side, density class, place). ESTIMATED: every support, its kind, height and depth.

Full lap, same branch (grip-and-events 4a70332 + this change), `ground` against `support`: people 22,746 -> 24,655;
film_people 1,923 -> 2,494 (0.19.2: 2,565); all film-seen people (film_people and spot stretches the films show)
8,875 -> 10,928; hidden behind an edge 12,792 -> 9,411 (film-seen tries 3,475 -> 150, most of them in the skipped
Mountain stretch); floating 0 -> 0 unsupported (1,241 on banks, 422 on staging over 0.3 m up). Supports: 135 runs, 2,154 m
of bank and 824 m of staging, 17,310 triangles lap-wide. Worst 180-degree view (`tools/view_budget.py`): 684 -> 687
objects, 845,422 -> 845,548 triangles. Kirk Michael section 21.6-24.4 km: 0 unsupported, 29 people on 5 supports.
Before/after renders with the 2023 film at 8 places (Kirk Michael x2, Ballaugh, Union Mills, Braddan, Barregarrow,
Creg-ny-Baa, Hillberry): `out/crowd_support/` (offline renders, not the game). Still off: where the films show people
on the face or top of a hedge bank, or between a fence and the hedge behind it (Barregarrow 20.8 km R, Union Mills 5.55
km L), the merged edge group puts them behind the hedge, so only heads and shoulders show over it.

### Supports by the films (14 Dec, review-v0.22.0 finding 1 and item 2)

The review found 2,170 people on the 129 supports of 0.22.0 where the films show 784 heads (about 2.8 times), most of
them standing in a line on a flat-topped earth plinth behind a hedge where the films show people seated on the verge in
front of it, and timber decks of 56-98 m in the country (Crosby, Sulby). Four parts, each with its own switch
(`enabled: false` = as 0.22.0; `CROWD_FILM_FIT=0` in the environment turns all four off for one build):

| Part | Knob | What |
| --- | --- | --- |
| (a) film cap | `film.cap` | Where a film saw people (med or high rows), the heads it shows per 10 m come from the survey notes (`raceday.heads_per10`: "about 10 seated", "12 per 20 m", "2-4 every 20-40 m"; the class's middle, `PER10`, where the notes give no count; the denser film speaks for a cell). Film-seen people are placed at `rate` (1.0) per head and never more than `max_ratio` (1.5) times the heads of a surveyed stretch (a budget per stretch, shared by the published spots and `film_people`). `class_cap` holds the spots' density by class lap-wide (few 1.5, group 5, crowd 12 per 10 m), as the Mountain's `film_class_cap`. The Mountain keeps its own cap (`skip_mountain`). Every build writes `crowd_film_cap.csv` (stretch, film heads, people, ratio) and `crowd_people.csv` (every person: station, side, what holds them up, film-seen). |
| (b) seated on the verge | `edges.support.verge_seated` | Film place `verge` with setback class 0-2 m: seated cards on the drawn verge in front of the first edge, `min_from_road_m` (0.6) to `max_from_road_m`, `gap_m` clear of the edge; no support, no lift. Narrower verge, padding or a pavement in front: as before. The edge check lists them apart as `verge_seated`. |
| (c) timber only at walls | `edges.support.staging` | Staging only where the film's place is a wall, garden, pavement or grandstand (was also building, junction and the spot's kind: pub, perch); an earth bank elsewhere. A staging run over `max_run_m` (15 m) keeps timber along its busiest 15 m; the rest is a bank at the same top. |
| (d) bank form | `edges.support.bank_form` | Bank ends ease to the ground over `taper_m` (2 m) past the last person (stopped where a building or side road is in the way) instead of a vertical cut; every face `grass_verge` (was a bare `bank` back slope and ends). |
| (e) staging for 3 or more (0.29) | `edges.support.staging.min_people` | A staging run that holds fewer than `min_people` (3) people is drawn as a bank at the same top (review-v0.28.0 finding 7: timber decks under one or two people). 0 = as 0.28.0. Debug count `staging_few_to_bank`. |
| (f) white garden chairs (0.29) | `film.busy.seated.white_chairs` | The seated rows (Braddan's churchyard and the like) use only the four seated atlas cells whose chairs are recoloured white plastic (`crowds.WHITE_CHAIR_CELLS`); the verge seated keep every cell. SEEN: 2023 onboard 82.28 s, white plastic chairs at Braddan. Needs the crowd atlas from `textures.py` (the next lap build); `CROWD_SEATED=0` or false = as 0.28.0. |
| (g) film count fixes (0.29) | `film.cap.heads_fixes` | Sets a survey stretch's head count where a frame shows the notes undercount (start line 30-70 L: 100, 2023 13.9-14.06 s). `cap.top_up.min_heads` 1.0 (was 3.0) so one- and two-head stretches get their people. |

SEEN: the film classes, places, setbacks and counts (`data/raceday_survey.csv`). ESTIMATED: rate, ratio, class caps,
the spot on the verge, the support form.

Full lap, same branch (grip-and-events c5493d4 + this change), switches off (`CROWD_FILM_FIT=0`, identical to the
unchanged build: 2,227 people on 134 supports, 2,236 m bank, 752 m staging) against on (COMPUTED from
`crowd_people.csv`, `crowd_film_cap.csv`, `crowd_supports.csv`; the Mountain excluded, it keeps its own cap):

| | off (as 0.22.0) | on |
| --- | --- | --- |
| film-seen people on the 398 stretches where the films saw people / their heads (3,756) | 9,254 (2.46 x) | 2,870 (0.76 x) |
| stretches over 1.5 x their heads | 246 | 1 (0.7 heads, 1 person; the notes say 2-3) |
| people on supports; runs; bank / staging m; longest staging | 2,227; 134; 2,236 / 752; 79 m | 566; 144; 1,700 / 286; 15 m |
| seated on the verge in front of the edge | 0 | 242 (not seated: verge under 0.9 m 75, pavement 55, no edge 38, padding 3) |
| support triangles | 17,378 | 11,544 |
| floating (unsupported) | 0 | 0 |
| spectators lap-wide (`crowd` tag) | 21,303 | 14,104 |

Per stretch, left side (all spectators; film from `data/raceday_survey.csv`, SEEN):

| Stretch | Film | off | on |
| --- | --- | --- | --- |
| Crosby 7,635-7,690 | 2023 "1 standing, 5-6 sitting or lying on grass bank"; 2025 "about 10 seated on grass bank" | 99 on a 55 m timber deck | 18: 5 seated on the verge, 13 on a 39 m grass bank |
| Cronk-y-Voddy 17,239-17,404 | twos and threes seated on the verge bank; 2025 "about 12 per 20 m" from 17,319 | 109 on a 165 m bank | 65: 63 seated on the verge, 2 on a 6 m bank |
| Sulby 32,000-32,210 | "2 seated on grass", "2-4 seated every 20-40 m", "about 10 seated in a row" | 164 (staging 89 m, bank 106 m) | 17: 12 seated on the verge, 5 on a 32 m bank |
| 27,424-27,460 | 2025 "2-3 standing by parked blue car" | 76 (36 m bank) | 5 |
| Sulby crossroads 30,943-30,980 | 2023 "about 15 standing behind yellow barriers" | 75 (40 m staging) | 11 (38 m bank) |

The lap-wide crowd falls by about 7,200: the published spots stood at their full race-day density on 9.5 km where a film
saw people; they now stand at the films' heads there (spots where the films saw nobody keep `spot_when_film_empty`).
The drawn verge is narrow (the edge's near face at a median 1.0 m beyond the road edge, where the films show 1-2 m of
grass), so the seated people sit 0.6-0.7 m from the tarmac at the hedge foot.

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

### Seen from the saddle, and the film-busy stretches (14 Dec, review-v0.24.0 finding 2, plan items 3 and 4)

The review found the Gooseneck's 72 film-seen people (40,840-41,060 L) standing 5-13 m back on ground falling up to 3 m
below the road behind the wall, so none showed, where the film (2023 858.5 s) shows about 10 at road level behind the
rail; lap-wide 8.8 % of the crowd mesh topped out under road + 0.9 m. `where` only hid people behind an edge taller than
`see_over_m`. And five film-busy stretches were thin: Braddan churchyard tiers, Sulby Glen Hotel pavement, Parliament
Square, Glencrutchery Road and the Grandstand wall.

`edges.sight` (CROWD_SIGHT=0 = as 0.24.0): a person counts as seen when the line from a rider's eye (1.1 m over the
road's middle, 20 m back along the road) to their shoulders (1.35 m over their feet, 0.95 m seated) clears by 0.45 m
every edge drawn in front of them and the drawn ground between. Edge heights count 1.2 times the logged height plus
0.2 m: the drawn walls wander up to 19 % over their logged height and stone walls carry a turf cap (the Gooseneck's
outside wall is logged 1.2 m and drawn 1.5-1.65 m over its foot, measured in the section OBJ). Where a person would not
be seen: film-seen people step nearer the edge to the first spot a rider sees them from, else stand on a support
(`lift_mode support`) raised to the lowest top that shows them (never past its kind's `max_m`), else nobody; rule-placed
people are not drawn; a seated person who would be hidden stands; marshals at their post stay. `crowd_people.csv` gains
`head_clear_m` and `top_above_road_m`; every build prints the share of spectators whose card tops out under road +
0.9 m and whose shoulders are hidden. `film.cap.count_visible`: only people a rider sees use up a stretch's budget;
`crowd_film_cap.csv` gains `visible_heads` and `visible_ratio`. The Gooseneck's outside (40,800-41,100) is taken out of
`support.skip_data_m` (the film shows the crowd on a grass strip at about road level between the wall and the rail).

`film.busy` (CROWD_BUSY=0 = as 0.24.0): `retries` (a film-seen person with no room at their station tries other
stations of the same surveyed stretch), `pavement` (film place building or pavement: on the drawn ground 1.5-4 m from the
road, short of the first hard edge, tagged `pavement_film` in the edge check; Sulby Glen Hotel, 2023 626 s: "30-40
standing on pavement along the building"), `stands` (a scaffold stand's tiers hold the film's heads, counted in the
stretch's budget; a mapped road mouth near the stand no longer stops it, `free()` still does: Braddan's stand stopped at
2,717 m), `pit_rows` (film-seen people in the pit rows: on the far side as anywhere, on the pit side only behind the first
edge past the pit lane and 1.5 m of apron; film stands past `pit_wall.to_m`), `stand_dedupe_m` 20 (was 80, which merged
the Grandstand's 16-36 L and 66-101 L stands).

SEEN: the stretches, heads and places (`data/raceday_survey.csv`), the Gooseneck strip. ESTIMATED: the eye, shoulder
height, clearance and edge allowance, the spots on the pavement, the tier fill, the apron, every support.

Numbers. Section builds (switches off = CROWD_SIGHT=0 CROWD_BUSY=0, as 0.24.0, against on; COMPUTED from
`crowd_people.csv` and `crowd_film_cap.csv`; "visible" = the head clears every edge as a rider sees it):

| Place | Film heads | off: people (visible) | on: people (visible) |
| --- | --- | --- | --- |
| Gooseneck 40,840-41,060 L | about 10 in one frame (2023 858.5 s), 72 film-seen built | 91 (21), 32 under road + 0.9 m | 101 (101), none under |
| Braddan churchyard 2,730-2,789 L | 118 | 16 | 120 |
| Sulby Glen Hotel 30,880-30,939 L | 45 | 0 | 35 |
| Parliament Square 38,210-38,279 R | 39 | 26 | 40 |

Section spectators off / on: Gooseneck 150 / 143 (shoulders hidden 61 % / 0.7 %), Braddan 171 / 266, Sulby 86 / 86,
Parliament 702 / 705; supports at Parliament 274 -> 1,622 triangles. Renders: `out/crowd_vis/final_*.png` (offline,
not the game; Gooseneck 40,900 shows about 20 people behind the rail).

One full-lap build was made with an earlier, stricter form of the test (rule-placed people hidden unless their shoulders
cleared by 0.45 m): spectators 6,189 (0.24.0: 14,642), 0.73 % under road + 0.9 m (review: 8.8 % of mesh cells),
film-cap people 3,278 of 3,751 heads (0.24.0: 2,884), stretches with 10+ heads under 0.4: 6 (13); Grandstand wall
30-69 L 33 of 40 (0), Braddan 118, Sulby 34, Parliament 27 (0.69); support triangles 40,518 (11,882). That test hid
most rule-placed people behind 1 m walls, so the final form decides hidden by the head (1.6 m, no margin) and keeps
the stricter target only for placing film-seen people; it has been checked in the four section builds above, not yet
on a full lap. Still open: Glencrutchery Road 60,640-60,679 L builds 0 (the film, 2025 1048 s, shows the crowd behind
barriers close to the road where the build has the pit lane; nobody is placed inside the pit strip); the Grandstand
wall's 33 are counted but hidden in the render at 0 m behind the pit-wall boards.

**Start/finish step, railings, exit wall and the film fallback (14 Dec, after the 0.26.0 lap and review-v0.26.0
findings 1-2).** Diagnosis from the 0.26.0 csvs, OBJs and renders: the Glencrutchery Road people (60,640-60,679 L) were
placed, 29 of 36, 16.2-18.0 m off the road edge, but on drawn ground 0.2-0.7 m below the road (the elevation model falls
away behind the pit strip), so their card tops were 1.1-1.5 m over the road against a pit wall and boards 1.0-1.07 m
over it: hidden from the saddle (head_clear_m -0.18 to -0.45). The Grandstand wall (30-69 L) had no wall drawn at all;
people stood on lawn 0.7 m below the road behind the pit wall, heads only. Race day is the 2025 film (1047.4-1048.0 s:
heads and shoulders over the pit wall); the 2023 run (1265.6 s) shows the white wall at the people's waist with grey
barriers, the apron at pit-lane level.

- `film.busy.start_finish.step` (CROWD_SF_STEP=0 off): people past the strip stand on a level concrete step behind the
  wall at the strip's edge, top at the strip's outer edge, raised up to 0.3 m until a rider sees their heads. ESTIMATED.
- `grandstand.apron_wall.railing` (track.yaml): grey post-and-rail along the white wall. SEEN that it is there; form ESTIMATED.
- `grandstand.exit_wall` (track.yaml): a 1.1 m rough stone wall at the far side of the strip, 0 to +66 m. SEEN 2023 12.5-15 s;
  line and ends ESTIMATED (the film's exit lane is narrower than the 14 m strip the build draws).
- `edges.sight.film_fallback` (CROWD_SIGHT_FALLBACK=0 off): a film-seen person still hidden after step-forward and support
  stands on a support raised up to 3.0 m (bank) / 2.2 m (staging), or nearer the edge, wherever the head shows. Every
  build prints `WARNING film stretch ...` for a stretch with 5+ film heads and nobody seen.

Section builds (COMPUTED from crowd_film_cap.csv; visible = head seen from the saddle), 0.26.0 lap -> now:
Glencrutchery 60,640 L 29 (0) -> 42 (40); 60,560-60,649 R 3 (3) -> 6 (6) of 9; start terrace 0-19 L 13 (0) -> 19 (19);
Grandstand wall 30-69 L 52 (31) -> 60 (60) of 40; Brandish inside 57,830 R 0 -> 27 (19); 17,160 L 0 -> 13 (9); 22,050 R
0 -> 8 (5); Braddan 2,790-2,849 L 3 -> 30 (23), on supports, not yet seated behind the film's boards. Still open: 28,600 L
places nobody (not a sight problem; the build warns); the Braddan boards. Renders offline only (with the 0.26.0 textures).

**Braddan's seated row, the thin film stretches and the start (14 Dec, review-v0.26.0 finding 1 and plan item 5,
review-v0.25.0 delta 5).** Each part has its own switch.
- Braddan past the church, 2,786-2,850 L. SEEN in the 2023 onboard at full resolution (82.2-83.5 s): the navy padded
  barrier runs on along the kerb to about 2,826, about 40 people sit on white chairs right behind it in two rows, and a
  low coped stone wall stands at the road edge, with chairs behind it at 83.5 s. The build had drawn the plain air
  fence in front of a 1.8 m wall (the 2025 film's "retaining walls" row) and stood the people on 1 m supports behind it.
  Three switches fix it:
  - `race_day.survey_barriers.extra` (2,786-2,826 L): printed padded boards in the house brands only.
    `brands: house` is new, read by `adverts.ad_slot(house_only)`; `layer: safety` gives the boards the air fence's
    cells.
  - `scenery.survey_edge_fixes`: a low stone wall at set-back 1.
  - `film.busy.seated`: the stretch's film-seen people are drawn from the seated cells, and the sight test uses a
    seated head (1.2 m; shoulders 0.95 m).
  - ESTIMATED: the barrier's height (0.8 m), the ends, the wall's height.
- `film.cap.top_up` (CROWD_TOP_UP=0 off): applies to every surveyed stretch of 3+ heads where a rider sees fewer than
  0.8 times the film's heads. After the spots, `film_people` and the stands, more film-seen people are tried along the
  stretch, with its own class, place and set-back, until 1.0 times the heads are seen. It stops at the stretch's
  budget, counting placed people as well as seen ones. It uses its own random generator. ESTIMATED: the ratios.
- 28,600 L (`scenery.survey_edge_fixes`). SEEN in the 2023 film at 587.0 s: shaded verge in front of the hedge bank.
  The bank is now at set-back 2, where it was at 0, which left nobody any room. Still open: the 9 now stand on a bank
  behind the hedge. The verge-seated rule does not seat them, because the edge's near face reads 0.54 m.
- `film.busy.start_finish.step.raise_max_m` is now 0.5 (was 0.3). Behind the start-line wall that staging-0.28 drew to
  +90 m, 28 of the 47 people on the Grandstand wall (30-69 L) had their heads 0.00-0.03 m short of clearing it from
  the saddle.

Section builds on staging-0.28 (COMPUTED from crowd_film_cap.csv). Visible means the head is seen from the saddle;
placed counts are in brackets.

| Stretch | Film heads | Before: visible (placed) | After: visible (placed) |
| --- | --- | --- | --- |
| Braddan 2,790-2,849 L | 41.4 | 24 (30), standing on supports | 39 (39), seated behind boards and low wall |
| Grandstand wall 30-69 L | 40 | 19 (47) | 40 (61) |
| Scaffold platform 70-119 L | 12.5 | 7 (13) | 13 (20) |
| Grandstand stand 230-269 L | 85.7 | 33 (33) | 86 (90) |
| Ginger Hall 32,490-32,519 R | 44.4 | 40 (40) | 40 (40) |
| Governor's 59,820-59,869 L | 10.3 | 7 (7) | 11 (11) |
| Kirk Michael 24,160-24,219 L | 32.1 | 20 (22) | 33 (38) |
| Kirk Michael 24,220-24,259 L | 10.7 | 9 (9) | 9 (9) |
| Hillberry 58,630-58,679 R | 11.8 | 8 (8) | 12 (14) |
| Union Mills 4,190-4,239 R | 11.4 | 15 (17) | 15 (17) |
| 28,600-28,629 L | 9 | 0 (0), warned | 9 (9) |

The overshoots that review-v0.26.0 reported (Grandstand wall 60 of 40, platform 20 of 12.5) were already gone on
staging-0.28: the new start-line wall hid them, giving 19 and 7. They now sit at 1.0 times the film. Not yet measured
on a full lap. Renders are offline only, with the 0.26.0 textures.

## Marshals (13 Dec 2026)

Chris, 13 Dec: "model some marshal characters. They wear orange boiler suit outfits, work in clusters (use the onboard
footage to see where they typically operate) and also wave flags (I know this is possible because I saw them in the
demo tracks)". Knobs: `config/crowds.yaml` `marshals`.

**Where (SEEN).** `data/raceday_survey.csv` already held 355 marshal rows (234 from the 2023 film, 121 from 2025):
merged within 80 m they are 214 groups round the lap, a median 258 m apart (90 % within 467 m). Head counts in the
notes: 1 (89 rows), 2 (88), 3 (18), 4 (15), 5 (6), 6 (4), 7 (1); one or two in view is the rule, clusters of 3-6 at
junctions, scaffold platforms and air-fence ends. Where they stand, by the words of the notes: verge 41, wall 30,
junction 29, behind barriers 28, bank 22, gateway 20, scaffold 16, platform 13, hut 14, side road 12, lay-by 12,
pavement 11, air fence 8, hedge 8, drive 6. Gaps over 700 m with no marshal in either film: 24.7-25.5 km, 49.3-50.3 km
(the Bungalow) and 54.6-55.3 km. The 13 Dec pass looked at the first two in the 2023 film: 513-528 s shows none; at
the Bungalow (1027.8 s, full-resolution crop) about 5 in orange stand by the station buildings behind the blue air
fence and bales (49,585 R) and one at the tram crossing gate (49,609 L): two new rows. Flag points: the marshal rows
that name a flag in hand became `marshal_flag` rows (16,427 R, 19,067 R, 19,993 L, 26,250 L, yellow; 26,426 L, flags
on poles at a post, 2025 film). Rows added 13 Dec carry "marshal pass 13 Dec", "full-res crop" or "(marshal row" in
their notes.

**The look (SEEN, 2023 crops at 153.3 s / 6,811 m L, 194.3 s / 9,422 m L, 294.0 s / 14,152 m L, 1,027.8 s):** orange
overalls top to toe on about half, an orange jacket or tabard over dark trousers on the rest; some sit on chairs, one
leans on the wall. Not readable at the film's size: lettering, caps, radios (ESTIMATED: caps in navy, black, white or
orange on most, a radio on every one, a light reflective band round the chest of the overalls).

**The figures.** `tools/render_marshals.py` (Blender 4.2 + MPFB, the CC0 MakeHuman figures and outfits of
`tools/render_crowd.py`, new styles `marshal_boiler` and `marshal_jacket` in its `tint_clothes`) renders 8 static
marshals at the people's 256 px a metre: standing (2), arms folded (2), forearms forward as on a wall top, a furled
yellow flag held down (2), a radio to the ear. `tools/pack_marshals.py` packs them into `assets/crowd/marshals.png`;
`crowds.atlas()` pastes them over the 8 marshal cells (p84-p91). `marshals.look.enabled: false` = the 0.20.0 marshals.

**Waving flags.** How the demo tracks do it (read from ModDev's plain stock files, nothing copied): Loch Drummond's
`CornerWorker_000..` and `StarterWorker_000` are skinned meshes with `AnimFile=CW_FLAGWAVE.ANM` (and FLAGDOWN, FLAGHELD,
SAFETYCAR, VICTORY) in the .scn; the .ANM names its own object (`CORNERWORKER`), so it drives that stock mesh only and
the game plays it on race events (a yellow, the safety car). Their flag cloth is an animated texture, `MARSHALFLAG.DDS`,
11 frames, sub-type Event. We cannot write .anm (windows/gmt_anim_fix.py notes) and may not reuse the stock ones, so
ours is the flip-book the flying flags use: material `marshal_wave`, 12 frames `marshal_wave00..11.dds` (2048 x 1024:
the 4 wavers side by side, 512 x 768 = 2 x 3 m each), played as a Cycle by the GMT texture animation;
`windows/export_gmt.py` writes the game's frame names (`marshal_wave0000..0011`), `windows/gmt_anim_fix.py` the frame
count. Each waver's loop starts a quarter later than the last, so the phase is the card's cell and one material serves
every phase (the flags needed four materials and four frame sets). Cards are mirrored at random (flag in the other
hand), folded into the shallow V of the crowd (half the bend). The wave: the right arm sweeps a 0.6 m yellow flag on a
0.9 m stick over the head, about 38 degrees each way, once a loop (12 frames at fps 12 = once a second if the unit is
frames a second; ESTIMATED).

Where they wave (`marshals.wave`): at a SEEN flag point (within 40 m on that side) one waver, two in a group of 4+;
elsewhere half the posts and of the film groups of 2+ get one. A waver replaces one static marshal, so the count is
unchanged. NB: at the real TT a waved yellow means danger at that post; a constant wave is for life, not the rules.

Each choice is drawn per place (seed, station, side), so a section build waves where the lap does.

**Found on the way: the flying flags were tiled.** The OBJ writer (`scenery.py`, the `vt = mesh.vt if ... else
metre_uvs(mesh)` line) kept the generator's UVs only for a list of atlas materials; `flag_anim_p*` was not on it, so
every flying flag since v16k carried metre UVs (vt in the thousands) and showed the 2 x 2 flag atlas tiled over it
(the first marshal_wave card showed a dozen tiny wavers the same way in the offline render). `flag_anim*` and
`marshal_wave` now keep their UVs. Unconfirmed in the game: whether this was part of "the flags are still rigid".

**Cost (lap build in the worktree, 13 Dec).** 428 marshals (323 from the films, 9 at 4 rule posts, the rest at the
race-day posts), 85 of them wavers at 6 SEEN flag points and the share. Each marshal is a folded card, 8 triangles:
3,424 triangles lap-wide. The wavers add 80 `Crowds_NNN_marshal_wave` objects lap-wide (680 triangles); within 450 m
ahead of any point (the Crowds draw distance) at most 3 of them and 40 triangles. Textures: 12 frames of
2048 x 1024 DXT5 with mips, 33.6 MB (the export's copies under the game's frame names are the same images); the static
marshals live in the existing crowd atlas (no change).

**ESTIMATED posts (`marshals.posts_rule`).** The TT has about 600 marshals at 100+ posts, each in sight of the next.
Every gap over 600 m between marshals either film shows (any confidence) or the race-day posts gets posts every
~450 m, 2-3 marshals each, behind the drawn edge on a side that has one. Replaces the every-320-m single marshal
(`posts_rule.enabled: false` brings it back).

**Tabards at the corners (14 Dec, review-v0.21.0 item 8).** SEEN 2023 onboard 57.1 s, Quarterbridge 1,970 m L: five
marshals in bright orange tabards over dark trousers and their own tops, standing in a row on the grass behind the Motul
boards. `tools/render_marshals.py --tabard` renders three (standing, arms folded, leaning forward on the boards; style
`marshal_tabard` in `render_crowd.tint_clothes`: an orange torso with a light reflective band over the own sleeves),
`tools/pack_marshals.py` packs them into `assets/crowd/marshal_tabards.png`, and `config/crowds.yaml marshals.tabards`
pastes them over marshal cells 1, 3 and 4 (jacket down, jacket folded, boiler lean). In the `at` stretches
(Quarterbridge 1,850-2,060; Ballacraine 12,200-12,340, where the 2023 film at 249.4-249.8 s shows orange figures by the
tyre stacks too small to tell: ESTIMATED) the marshal groups are drawn from the tabards only; elsewhere from the other
five cells (`elsewhere: false`). No new triangles, objects or textures (the cells are the crowd atlas's own).
`enabled: false` = the eight 0.21.0 figures everywhere.

## Race-day dressing at the spots, checked against the films (0.21.0)

The furniture audit (docs/furniture-audit.md) left 30 yellow kerb-panel runs that `Life.spot_fence` drew by rule at
published viewing spots on a pavement (and red-and-white tape 3 m off the road at the others): 23 stood where the
race-day films show no yellow barrier. Each was checked in the 2023 and 2025 onboards at true stations (frames cut by
`film_survey.grab` at the panel's station less 40 m and less 15 m, both films; the 2025 sidecar often banks the panel's
side out of frame, so the 2023 film decides where they differ). What the films show, by the 0.20.0 lap's stations:

| panel | films (2023 / 2025 s) | what stands there | now |
| --- | --- | --- | --- |
| 2,020 L Quarterbridge exit | 58.2-59.6 / 51.4-52.0 | grass, Motul pole pads, red Motul air fence from 2,016 | air fence (film row) |
| 2,832 L Braddan | 82.4-83.1 / 71.0-71.7 | navy Metzeler air fence to 2,841, crowd seated behind | air fence (film row) |
| 3,763 L | 100.2-100.6 / 84.1-84.5 | hedge and verge | nothing |
| 4,231, 4,293, 4,301 L Crosby | 111.9-114.0 / 93.8-95.7 | bus shelter, houses, low stone wall (the blue sheeting, banners and yellow barriers are on the right) | nothing |
| 9,210 L | 188.9-189.5 / 159.6-159.9 | wall and hedge | nothing |
| 10,686 L | 219.7-220.3 / 184.9-185.3 | hedge and stone wall | nothing |
| 14,216 L | 295.5-296.2 / 250.5-251.0 | black-and-yellow sponsor boards (14,162-14,231), then hedge | boards (film row) |
| 17,193 L | 364.0-364.4 / 303.7-304.0 | grass verge, about 6 seated, marshals | nothing |
| 23,232, 23,364, 23,382 L Kirk Michael | 485.3-488.5 / 396.9-399.2 | stone wall, pavement, house fronts | nothing |
| 23,319 R Kirk Michael | 487.0-487.4 / 398.0-398.3 | yellow barriers across a yard front | yellow (film row) |
| 24,353 R, 24,584 R | 505.4-510.9 / 412.8-417.7 | verge, post-and-rail fence; blue sheeting from 24,600 | nothing |
| 24,469 L | 507.8-508.3 / 414.9-415.4 | hedge; a blue pad on a house corner | nothing (pad from the film) |
| 27,552, 27,577 R Ballaugh | 565.1-566.7 / 461.3-462.6 | yellow barriers across the side road and The Raven's yard | yellow (film rows) |
| 27,617 R Ballaugh | 567.2-567.9 / 462.9-463.5 | Metzeler banner on the pub-garden wall, crowd leaning on it | banner (film row) |
| 27,678 R | 568.9-569.5 / 464.3-464.8 | houses, garden wall, people leaning on it | nothing |
| 27,849 R | 572.8-573.3 / 467.5-467.9 | garden front; 2025: tape along it | tape (film row) |
| 27,876 R | 573.4-573.9 / 467.9-468.3 | grass bank, garden wall | nothing |
| 30,853 L | 624.6-625.0 / 510.9-511.2 | tree-lined verge | nothing |
| 31,957, 31,997 R Sulby | 640.4-641.5 / 523.9-524.8 | hedge, house fronts (the stands are on the left) | nothing |
| 32,054 R Sulby | 642.2-642.8 / 525.4-525.8 | yellow across the junction mouth (32,032-32,045) | yellow (film row) |
| 38,214 R, 38,216 L, 38,246 R Parliament Square | 776.8-779.4 / 634.7-636.3 | yellow barriers along the pavement and across the side road | yellow (film rows) |

So 7 runs are yellow in the films, 5 are something else (air fence, boards, banner, tape) and 18 are bare. All 30 have
typed race-day rows (`data/raceday_survey.csv`), which `pipeline/dressing.py` already draws; the survey rows agree with
the frames at every one. The fix is in the generator, not per panel: `crowds.edges.spot_fence_film` (default true)
keeps the rule's kerb panels and tape off every cell a race-day film covers (any barrier value, `none` included), so
the films' typed rows decide; the rule stands only where no film reads the side. `false` = 0.20.0. SEEN: every
verdict above. The spot's people still stand behind the edge drawn, or `film.bare_min_m` off the road where none is.

**Quarterbridge cafe forecourt (1,899-1,921 m L).** After the cafe anchor (0.21.0) the rule's yellow run stood on the
forecourt (1,902-1,920 L in a section build). The 2023 onboard at full resolution (52.5-53.7 s) shows: the Motul air
fence along the kerb (film row, drawn), a parked white van, a run of white plastic crowd-barrier blocks across the
forecourt in front of the cafe's ground floor (from past the van to short of the shutter), red Motul feather flags on
the building, one man leaning on the air fence at about 1,915 m and three or four at the cafe's east end by the stair,
then the terraced bank with about 20 seated. Now: the blocks as a `survey_barriers.extra` row (1,909-1,921 L, `blocks`,
white, set back 2 m, `layer: crowd` so it stands beside the air fence's safety layer; `extra` rows take `enabled` and
`layer` since 0.21.0); the people from the film row (2023 1,909-1,934 L, `few@behind_barrier`) and the spot. ESTIMATED:
the blocks' ends (+-5 m) and set-back (the map footprint, upper floor included, stands 3.5 m off the built edge).
At rider height the blocks sit mostly hidden behind the air fence, as in the film from the bike.

**Ballacraine (capture review 0.19.2 worst 17, "the large crowd is missing").** The 2023 onboard (248.8-249.35 s,
12,251-12,261 m) shows yellow crowd barriers across the mouth of the straight-on road (Curragh Road / St Johns Main
Road, mapped mouth about 12,243-12,279 L) with 20-30 standing behind them; the white Honda boards start at the hotel
corner. The build drew the `extra` boards row across the mouth and none of the film's yellow (the row's part in the
mouth was masked as a mouth, the rest stood inside the hotel, 0.5 m off the edge), and nobody could stand behind it
(people are kept off side roads). Now: a yellow `extra` row across the mouth (12,246-12,279 L, `layer: crowd`), the
boards from 12,279, and `crowds.side_road_crowds` (new): a strip of a closed side road where people may stand
(12,243-12,280 L, 14 m deep). SEEN: barriers and crowd; ESTIMATED: the ends (the mapped mouth), the depth.

**Other worst-list spots checked.** Quarterbridge 1,946-1,977 m (worst 18, 19): not changed. The render from 1,950 m
shows the Motul air fence and boards as the films do, but only a few people where the 2023 film (55.4 s) shows a long
crowd behind the air fence round the far side of the junction: left for the next pass (it is the spot's density and
where it lets people stand, not a wrong barrier). Ginger Hall (worst 2) is an air-fence look and building fault, not
race-day dressing.

**Measured (section builds, before -> after, `out/raceday`, not committed).** Rule kerb panels / tape: Quarterbridge
18 / 32 m -> 0 / 0, Kirk Michael 36 -> 0, Sulby 102 / 18 -> 0 / 0, Ballacraine tape 22 -> 0 (film-covered metres
skipped by the rule: 1,185, 1,290, 1,118, 442). Scenery faces and objects fall in every section (Quarterbridge
250,110 / 193 -> 249,890 / 191; Sulby 227,227 / 176 -> 224,874 / 174; Ballacraine +492 faces, -4 objects): frame
rate flat. People: Sulby 803 -> 677 (the right-hand spot crowd stood behind rule panels where both films show
nobody and no barrier; the stands on the left keep theirs), Quarterbridge 1,060 -> 1,084, Ballacraine 275 -> 272.

**Also fixed:** `crowds.atlas` put the marshal figures into the atlas at scale 1 when the texture budget draws it at
scale 2 (`crowd_atlas_scale`), so `textures.py` failed on every section of staging-0.21 (the marshal loop reused the
scale's variable name).

## The Mountain's spectators from the films (14 Dec)

Review-v0.20.0 6.2: at the Bungalow "a continuous line of standing figures along a red-and-white tape, three or four deep
up the bank", "cars stacked up the slope", where the 2023 film has small groups sitting on the grass and one line of
cars. Cause: the spot's published 22 people per 10 m (x 0.6 for a car park) at full race-day share, the field mix
(83 % standing), an even Poisson spread, and the car-park rule's six rows of cars from 7 to 42 m back up the hill. The
Hairpin's outside drew 18 per 10 m where both films (2025 a race day) show nobody (`spot_when_film_empty: 1.0`).

What the films show (frames by true station, `out/mountain_spect/film/sheet_*.jpg`; `data/raceday_survey.csv` notes):
about two in three seated (on the grass, on chairs, lying), in groups of 2-6 with grass between; the Bungalow 3-5 per
10 m (2023) to about 6 (2025 race day, 40-50 on 80 m behind a rope); Hailwood's Rise 1-2; the Gooseneck 2-7; Kate's
mostly few; cars in one line in the field behind the people. Windy Corner, the 32nd, 33rd, the Verandah and Keppel Gate
stay closed (Chris, 12-13 Dec): both films show open moor and marshals there.

`config/crowds.yaml` `mountain` (39,000-55,600 m data stations; the Creg's stand is left alone; `enabled: false` or
`MOUNTAIN_SPECTATORS=0` = as 0.21.0):

| Knob | Value | Source |
| --- | --- | --- |
| `seated_share` | 0.65 | SEEN (the notes' counts) |
| `groups` | 2-6, members within ~3 m, one group per equal share of the run; each group 0-12 m up the bank behind the front row (`depth_m`) | SEEN kind and spread up the bank (2023 49,440-49,570: groups from the fence to the cars); ESTIMATED sizes |
| `film_empty_share` | 0.2 of the spot where a film covers it and saw nobody (was 1.0) | ESTIMATED race-day share |
| `film_class_cap` | few 2, group 5, crowd 12 per 10 m where the film saw people | SEEN classes, ESTIMATED headroom |
| `spots` | per 10 m: Hairpin 10 (x 0.2 where empty), Gooseneck 8, Bungalow 6, Hailwood's Rise 2.5, Keppel Gate 3 | films, above |
| `vehicles` | one row, 18 m behind the edge, 3.5 m apart, fill 0.75; where the ground under a car rises over 0.7 m corner to corner it moves back up to 15 m (`search_m`) to level ground; the film's car rows set back the same | SEEN one line (2023: about 10-15 cars and vans at the Bungalow, 49,430-49,570); ESTIMATED distance |

Section build 38.9-55.7 km (`out/mountain_spect`, not committed), before -> after: spectators 2,458 -> 794 (Hairpin
255 -> 23, Hairpin to Gooseneck 358 -> 76, Gooseneck 313 -> 82, Bungalow 184 -> 102, Hailwood's Rise 402 -> 122,
Keppel Gate 63 -> 15, Kate's to the Creg 506 -> 243); 401 groups; 97 car places refused as not level; behind the edge
0 in front (as before). Worst 180-degree view 420 -> 419 objects, 874,981 -> 871,765 triangles.

Second pass (coordinator, 14 Dec: the Bungalow read sparse, people all in the front row, two vans). Film counts at the
Bungalow, true stations 49,420-49,570: 2023 about 35-40 people on the right (most seated, from the fence back toward the
cars), 10-15 cars and vans in a line at the top; 2025 race day 40-50 on 49,439-49,518. The build's 107 there was in
range; what was wrong was where they stood: all groups in the front row and 97 car places refused as not level. Now
groups go 0-12 m up the bank and cars move back to level ground: refused 97 -> 28, the Bungalow's car line about 12
in the triple-screen render (`out/mountain_spect/triple_mt_v2_49480.png`). Seated faces in the Bungalow's chunks 66 %
(atlas cells 64-75, chairs and grass, checked in the OBJ UVs and the renders). Section spectators 801 (Kate's to the
Creg 235, the Creg's stand 529 unchanged). Windy Corner stays closed (Chris's card). Worst view 419 objects, 871,861
triangles.

## Manx flags (14 Dec 2026)

Chris: "research images of the isle of man flag and use them to drastically improve our use of the flag". Before
this, every Manx flag was our own drawing: a flat red (0.80, 0.07, 0.10) field with a white stick triskelion
(`crowds._triskelion`), at one size (1.5 x 0.75 m) on a 3.5-5.5 m pole, flying in a random direction each, and its
back face showed the legs running anticlockwise.

**The real flag** (sources in `assets/flags/SOURCES.md`): 1:2; red #CF142B (Pantone 186C; another source 185C);
three armoured legs, silver/white, "garnished and spurred Or" (gold spurs, garters and knee pieces), conjoined at
the thigh, bent at the knee, running **clockwise** (restored by royal proclamation, 9 July 1968), centred, on a
circle about 3/4 of the hoist. The official flag is two-sided: the legs run clockwise from both faces. No
government construction sheet or colour standard was found online (FOTW reports the same); the Isle of Man
Government's pages call the anticlockwise form "singularly inappropriate".

**What changed** (config/crowds.yaml `flags`, each switch false = 0.22.0):

| Switch | What | Seen / estimated |
| --- | --- | --- |
| `manx_svg` | the flag is the public-domain Commons SVG, rasterised to `assets/flags/flag_manx.png` (2048 x 1024) and resampled into the flying-flag frames and the static crowd atlas | SEEN (the flag's own specification) |
| `back_clockwise` | the back face shows its own cell (`flag_manx_back`, the design mirrored), so the legs run clockwise from both sides | SEEN (official two-sided flag); cheap printed flags show them mirrored |
| `heading` | a white canvas heading tape at the hoist | ESTIMATED (bought flags have one) |
| `drape` | the cloth mesh 8 x 3 (was 6 x 2), drooping from the hoist by `droop_deg` 12-38 at the fly; the Grandstand's 55-75 (hanging in the light wind, SEEN 2023 onboard 1266.6 s); lamp-bracket flags 45-70 | droop ESTIMATED; Grandstand SEEN |
| `wind` | all flags fly downwind, to the north-east (the prevailing south-westerly) +-18 degrees, instead of a random heading each | ESTIMATED |
| `poles` | by mount: garden 5.6-6.4 m, 38-24 mm, 1.8 x 0.9 m flag (6 x 3 ft); spectator 3.0-4.2 m, 18-12 mm, 0.9 m flag (2025 onboard 942.9 s at the Creg: small flags on thin poles along the bank-top rail); bracket: a 1.5 m pole leaning out from 3 m (Ramsey lamp posts, 38,271-38,410 m, 2023 onboard); stand: the Grandstand's 6-7 m poles | sizes ESTIMATED from common products, proportions checked in the frames |
| `survey` | `data/flags.csv`: for each flagpole row of `data/raceday_survey.csv`, which flag (`design`) and how it is mounted (`mount`: garden, spectator, bracket, none), each with its basis | see below |

The atlas `flag_anim` is now 4 x 2 cells (2048 x 512 a frame, was 1024 x 512): Manx, Union, Ireland, chequered,
Manx back, England (SEEN at 27,536 L, "white with red cross"), Scotland, Germany (both ESTIMATED, from "blue and
white" and "black and red" in the notes).

**data/flags.csv** (73 rows, from the survey's notes, 14 Dec): 41 rows Manx (5 SEEN: the notes name it, or the
frame was checked; 36 ESTIMATED: a red, or red and white, flag at TT time on the Island, the legs too small to see),
5 other designs SEEN or ESTIMATED as above, 27 left to the rule mix (5 in 8 Manx). Mounts: 24 garden, 33 spectator,
12 bracket (lamp posts and house fronts, SEEN), 4 none (a Manx flag hung over the hedge at 158 R, checked in the 2025
frame at 22.6 s; one in a barn window at 28,546 L; the Welsh flag on a house wall at 27,690 R; flags draped on the
Ramsey barriers): those are no longer built as poles. Rule flags (`flags.every_m`) take their mount from
`mount_by_kind` (pubs and campsites garden, the rest spectator).

**Cost, section builds before (all switches off) -> after, 14 Dec** (`tools/view_budget.py --step 25`, worst
180-degree view): Creg-ny-Baa 54.75-55.75 km 191,129 -> 191,361 triangles, 210 -> 211 objects; Ramsey 38.0-38.7 km
452,905 -> 453,149, 253 -> 254; Kirk Michael 23.85-24.45 km 257,157 -> 257,867, 205 -> 206. A flag is 96 triangles
(was 48) plus its pole (20, a bracket 32); about 70 flags on the lap, so about +3,500 triangles lap-wide and a few
hundred in any one view; +1 object in a view where the flags now fall in one more phase material. Textures: the
`flag_anim` frames are 2048 x 512 (1.4 MB DXT5 with mips, was 0.7 MB): +8.4 MB for the 12 frames, about +34 MB
with the four phase copies `windows/export_gmt.py` writes. Renders (`tools/render_offline.py --triple --tex-overlay`,
not committed): at the Creg (55,340) the four flags on the tall poles behind the fence were two Irish and two crude
Manx flying four ways; now four Manx flags with readable gold spurs and garters, flying the same way and drooping,
on 6 m poles. Ramsey's lamp-post flags (38,271-38,410) now hang from brackets instead of standing as garden poles.
`tools/render_offline.py --tex-overlay DIR` (new) takes regenerated maps (here the flag frames) before the build's.

The rider-side films are low-resolution at the distance most flags are passed: the design of a flag beyond about
30 m cannot be read in either film, which is why most rows are ESTIMATED. A frame check of the close ones (2023
film at full resolution) would promote more to SEEN.

## What is placed

| Item | Rule |
| --- | --- |
| Spot crowds | per spot: people_per_10m on each side, rows behind the wall or hedge line; nearer rows if a building is in the way; on a pavement where there is one |
| Scaffold grandstands (`seats`) | Braddan Bridge and Creg-ny-Baa: timber tiers rising from the road, seated crowd |
| Car parks (`car_park`) | rows of cars, vans, camper vans and motorbikes in the field 7 to 42 m behind the boundary |
| Campsites | dome and bell tents, camper vans, motorhomes, bikes, flagpoles, 8 to 58 m back |
| Background | small groups everywhere else: villages 1.2, towns 0.8, rural 0.3, Mountain 0.12 people per 10 m |
| Marshals | 2 at every race-day marshal post; the films' groups (up to 6); ESTIMATED rule posts in gaps over 600 m; flag wavers at flag points ("Marshals (13 Dec)") |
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

**Chris, 14 Dec 2026 (cards):** keep the crowd at the films (film.cap.rate 1.0, about 14,100 people off the Mountain); seated verge spectators may sit 0.6-0.7 m from the tarmac where a film shows them seated at the hedge foot (standing crowds keep 1.5 m).

### The Mountain's 0.2 lap-wide where the films show nobody (Chris, 14 Dec 2026 card; review-v0.27.0 finding 1)

`film.spot_when_film_empty: 0.2` (was 1.0). A published spot's rule crowd in a 10 m cell where every film covering it
(both, or the only one) logged "people none" and no sighting (faint ones included) keeps 0.2 of its people; cells no
film covers keep the rule; film-seen people, the `film.busy` top-up, scaffold stands and the Mountain
(`mountain.film_empty_share`) are unchanged. The people are still drawn at full density with the build's random stream
and then thinned by a separate stream (`Life.person`, `thin_rng`), so every other draw is unchanged: in the four
section builds below the dressing, `life_items.csv`, supports, marshals and film-seen people are byte-identical between
1.0 and 0.2. Setting 1.0 gives the 0.27.0 behaviour. The build line `life_film_empty_thinned` counts the people dropped.

COMPUTED. Lap (estimated from the 0.27.0 `crowd_people.csv` against `data/raceday_survey.csv`): 6,918 rule spectators,
6,764 of them off the Mountain in film-empty cells (5,944 where both films logged none), so about 1,500 after (6,918 ->
~1,507); film-seen 3,529 unchanged. Section builds (staging-0.29, 1.0 -> 0.2), rule people on the review's stretches:

| Place | 0.27.0 lap | section 1.0 -> 0.2 | section, all people |
| --- | --- | --- | --- |
| Brandish 56,870-57,150 L+R | 248 | 262 -> 48 | 437 -> 112 (56.3-57.6 km) |
| Rhencullen 24,460-24,600 R | 146 | 189 -> 31 | 649 -> 202 (24.1-24.9 km) |
| Greeba Castle 9,280-9,420 L+R | 110 | 116 -> 20 | 220 -> 63 (8.9-9.8 km) |
| Milntown 36,590-36,760 R | 53 | 41 -> 7 | 79 -> 21 (36.3-37.0 km) |

Renders (`out/crowd_empty/*_before.png`, `*_after.png`, not committed). ESTIMATED: the 0.2 share itself.

## 3D people: detail (15 Dec 2026)

The staging-0.32 bodies (`life3d`) read as flat-coloured mannequins close up: one colour per part, no faces, square
shoulders, everyone standing the same way. `config/crowds.yaml life3d.detail` (people and marshals; each part has its
own `enabled`, all on; `LIFE3D_DETAIL=0` in the environment = all off, byte-for-byte the staging-0.32 bodies, test
`test_detail_off_is_staging_032`):

| Part | What it does |
| --- | --- |
| `texture` | 20 detail tiles (`pipeline/people_tiles.py`, our own, drawn from numbers) in the crowd atlas's free corners (`crowds.BODY_TILES`: twelve along the bottom of the vehicle rows, six and two beside the `white` cell). Faces: plain, female (lashes, lips), sunglasses (`sunglasses: 0.35` of adults), beard (`beard: 0.3` of men), older (lines); hair strands; torsos: T-shirt, printed T-shirt (a plain chevron and bars, no word or mark), zipped jacket, hoodie (pouch, drawstrings), check shirt, bike leathers (panels, sheen), fleece; legs: jeans (seams, fade, knee creases), trousers / shorts (crease, cargo pockets), leathers (knee sliders); sleeve folds, skin, shoe, cap panels. Near white (0.88 mid tone, as the `white` cell), multiplied by the person's vertex colours, so the colours stay those read from their card. Each tube is mapped once round from a seam at the back (front centre u 0.5), the head from a seam vertex at the back with the face at the front vertex column. The tile is picked by the render's style (`people.json`) and the person's own stream. |
| `shape` | Stance: weight on one leg, the hips over it (up to 3.5 cm), shoulders rolled the other way (up to 3 deg), torso turned up to 8 deg, feet 0.85-1.5 x apart and turned out 4-18 deg, the free foot up to 12 cm forward; the head turned up the road towards the bikes coming (`head_yaw_deg: [-10, 40]`, the side the body is already turned to) and pitched +-6 deg. Sloping shoulders (shoulder ring 0.182 m, collar ring 0.105 m at 1.50 m, arms from 1.385 m), the head 2 cm lower on a shorter neck, a nose ridge and the chin brought forward. Women narrower at the shoulders and waist, fuller at hips and chest; some older men with a belly; jackets hang loose over the belt. Hair by the render's hair: bob and long (an arc behind the head to the jaw or the upper back), ponytail. Hood on hoodies; a backpack with straps (`backpack: 0.12` of standing adults); soles on the shoes (white or dark). |
| `ao` | Darkening baked into the vertex colours: ground occlusion at the feet (`feet: 0.6` at the ground, none above 0.55 m), undersides (`under`: chin, arms, seated thighs, cap peak), crevices (`crevice`: between the legs, under and inside the arms), the neck (`neck: 0.8`). |

SEEN (2023 onboard, `work/video_2023/tt2023_raw.mp4`): Bray Hill 27.5 s, two men leaning on the yellow barrier: caps,
sunglasses, a backpack, a grey and a light T-shirt, knee-length black shorts, bare calves, one with a beard; Braddan
81-83 s, the seated rows in light tops and sunglasses, a hot June day. ESTIMATED: every pattern, share and size.

Cost (section build 0.15-3.10 km, 1,057 bodies): 381,810 -> 412,686 triangles (+29 a body; a body 358-466 against
the 600 cap, test `test_detail_people_in_budget_and_on_their_tiles`); objects unchanged (738); textures unchanged (the
tiles sit in free atlas space; the atlas is drawn by the texture step, `crowds.atlas()`, so a lap build needs its
texture step for the tiles: without it the detailed bodies sample empty cells and are cut out by the alpha test).
Renders before/after against the film: Braddan 2,760, Bray Hill 840, close-ups 846 and 2,790 (not committed).
