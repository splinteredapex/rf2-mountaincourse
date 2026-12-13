# Road signs and the course's boards

`pipeline/signs.py` places them, `pipeline/sign_faces.py` draws them. Knobs: `config/signs.yaml`.
Hand additions: `data/signs_manual.csv` (stations on the first trace, like the film log). Every sign
the build places is in `build/lap/signs.csv` (station, side, which traffic it faces, TSRGD diagram,
size, text, basis) and every side road that meets the course in `build/lap/sign_junctions.csv`.

## The faces

Our own drawings of the TSRGD 2016 designs: no Crown artwork files, no map or game art. Simple
geometry for the shapes and symbols; text in Inter (SIL OFL 1.1) standing in for the Transport
typeface (Liberation Sans or DejaVu Sans if Inter is missing). One RGBA atlas,
`build/lap/sign_atlas.png` (a preview with a green background beside it), becomes `road_signs.dds`,
a DXT5 cut-out (alpha test 191, like the leaf cards), so triangles, discs, octagons and flag points
come from the alpha. Every face has a grey back of the same outline; terminal speed signs carry the
other direction's sign on the back instead.

Faces: warning triangles (bends, double bends, crossroads, side roads, staggered junctions,
T-junction, roundabout, signals, pedestrians, children, uneven road, hump bridge, slippery road,
road narrows, tram, steep hill, other danger, two-way traffic), speed limit roundels (20-60 and
repeaters), the national speed limit sign, give way, stop, no overtaking, mini-roundabout, keep
left, chevron boards (black, or red where the film shows red), village and town names with the
Manx name beneath, street name plates (with the Manx name where OSM has one), flag-type direction
signs with route numbers, bus stop flags, Belisha beacons, corner-name boards, mile boards, plates.

## Where they go

| Sign | Placed from | Basis |
| --- | --- | --- |
| Speed limit terminals, both sides, back to back | change of the OSM speed limit along the course; no mapped limit = derestricted | mapped |
| Repeaters | every 450 m in 40/50/60 zones, each direction | rule |
| Place names (English + Manx) | where a 20/30/40 zone starts, 25 m outside it; name from Overture divisions | mapped |
| Bend and double-bend warnings | bends tighter than 150 m turning 35 degrees or more, outside 20/30 zones; distance before by speed (TSM ch. 4) | rule |
| Chevron boards | bends tighter than 45 m turning 60 degrees or more, on the outside, one per direction | rule (film where seen) |
| Junction warnings | public side roads (OSM) outside 20/30 zones; crossroads, staggered, side road left/right | mapped + rule |
| Give way / stop | OSM give-way and stop points; A/B/C road mouths without one get a give-way (estimated) | mapped |
| Direction signs | A and B road junctions (OSM route numbers); destination = the town or village the road heads for, 2.5-15 km away | mapped + estimated |
| Street name plates | named side roads in 20/30 zones, at the corner, on two legs, angled to traffic | mapped |
| Signals ahead, school | OSM signals on fast roads; Overture schools within 150 m | mapped + rule |
| Belisha beacons | OSM zebra crossings on the course | mapped |
| Bus stop flags | OSM bus stops (replaces the old blue-square placeholder) | mapped; flag design estimated |
| Corner-name boards | TT orange boards, 89 named corners (`tt_corner_boards`, see [corner-boards.md](corner-boards.md)); old white plates when off | 19 SEEN in films, 70 ESTIMATED |
| Mile boards | whole miles from the start line | ESTIMATED: look not seen |
| Manx milestones | OSM milestones where the film log has none within 80 m | mapped |
| Tram crossing, Ballaugh hump bridge, Sulby 200 board, red chevron | `data/signs_manual.csv` | seen / estimated per row |

Sizes by the road's speed: warning triangles 600/750/900 mm high, roundels 600/750 mm, give way and
stop 750 mm, chevron boards 1.2-2.4 m. Text by x-height: place names 100 mm, street names 65 mm,
direction signs 60 mm in towns and 100 mm outside. Lower edge 1.15 m above a verge, 2.1 m over a
pavement; 0.6 m from the road edge (0.5 m from a kerb). Signs for the same traffic on the same side
are kept 25 m apart, the more important one winning.

Isle of Man: UK designs; the national speed limit sign means no limit (much of the island, the
Mountain Road included, is derestricted); place names and many street names are bilingual.

## Clear of the road (12 Dec, review-v16r finding 8)

Signs stood in the carriageway for three reasons: the verge offset was measured to the post, so a wide plate hung
over the lane; give-way, stop and bus-stop signs took their place from a side-road end that lay on the course; and
the carriageway clearance then deleted the faces in the road and left posts. `Signs.off_road` now moves every sign
outwards until its ends and post are `road_clearance_m` (0.45 m, `config/signs.yaml`) beyond the road edge, against
every nearby part of the course. Measured on a full-lap data build: 68 of 643 signs were placed in the road before
(13 sign objects lost faces to the clearance in v16r); 0 after. 300 signs moved, most by 0.1-0.45 m; six by more than
1 m (2,616 R, 23,556 R, 38,294 L, 42,394 L, 60,085 R, 60,125 R: check these in the game). `signs.csv` has the
distance in `moved_off_road_m`. `python tools/road_clear_check.py build/lap` measures signs, furniture, poles, lamps,
dressing and race-day items against the road mesh every build; it still finds 3 furniture items 0.24-0.30 m inside
(1,707 L, 15,984 R, 56,434 L) and the feet of race barriers 0.15 m inside (193 places), which are not signs and are
not fixed here.

## Performance

All signs, posts and backs are one material in one `Signs` object per chunk, drawn to 300 m
(`performance.draw_m.Signs`), at every detail level, not collidable (thin posts; the car passes
through rather than stopping dead). About 700 signs at ~20 triangles each: a few thousand triangles
and one or two objects per view. Atlas: 2048 wide, DXT5.

## For the Windows run

- Cut-out edges: triangles and discs must show no square plate around them; backs grey.
- Faces read the right way round (not mirrored) and the right way up: speed numbers, STOP, village
  names (for example Kirk Michael, Ballaugh, Ramsey: `signs.csv` lists stations).
- Signs face the traffic they are for and do not stand in the road (look at give-way signs on side
  roads and the street name plates in Douglas, 0-2 km).
- Mile boards are guesses, and 70 of the 89 corner boards stand by rule (`docs/corner-boards.md`): compare with what is really there; switch off in
  `config/signs.yaml` if wrong.
