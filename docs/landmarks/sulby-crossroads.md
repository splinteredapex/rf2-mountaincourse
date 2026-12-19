# Sulby crossroads: the Methodist church, the corner house and the shop corner (T-103)

**Record, 19 Dec 2026.** Sulby crossroads, lap about 30,900-30,990 (map = lap + 3.4 m here). The course runs north-east
through the crossroads; Sulby Glen Road leaves on the right at about 30,930. On the far right corner stands the spired
church; on the near right corner the building the map calls "Caley's General Store". The Sulby Glen Hotel (left) has
its own page, `sulby-glen-hotel.md`.

Sources: SEEN = 2022 car film 1,766-1,771.5 s, 2023 onboard 625.4-626.7 s, April 2025 360 lap 2,019.5-2,027.0 s
(yaw 39 = forward, 70, 100, 129, 160), Harrison June 2025 onboard 511.9-512.8 s; frames and sheets in
`work/sulby_church/` (private, not committed). MAP = OSM footprints (the church id 45cffcb1, 260 m2; the corner
building 203f4c91, 73 m2) and the mapped wall w1197716931. ESTIMATED = rule or judgement. Church history: Waymarking
WM13ZM7 and methodist.org.im (Sulby Methodist Church, Wesleyan, built 1912-14).

## The church is Sulby Methodist, not St Stephen's

The review that opened T-103 called the spired church "St Stephen's". The map and the sources name it **Sulby
Methodist Church**. St Stephen's is the white-rendered chapel at about 31,166 R (its own entry in
`config/landmarks.yaml`).

## What the films show (SEEN)

- **Church.** Dark grey rubble with pale dressings, cruciform. The nave gable faces the road. A square tower stands at
  the north-west corner, flush with the road gable, under a tall slated octagonal spire with a flared foot. The road
  gable has one big pointed traceried window. A gabled porch with a red-brown pointed door is at the north-east corner.
  A slate lean-to runs across the gable's foot between porch and tower. Pairs of lancets run down the west side under
  a long low roof slope, and the cross range's west gable has a tall triple lancet. In front: a low rubble wall with
  rounded coping, a lawn and a notice board. The spire stands clear above the trees from 30,860 on (all four films;
  Harrison in June, in leaf, too).
- **Corner building (near right).** The films disagree by year. 2022 car 1,768.5-1,769.2 s and 2023 626.2 s: a grey
  rendered shop under a steep dark roof, pink fascia and a pink-and-red awning. April 2025 360 lap 2,019.5 s and
  2,022.5 s: a new house going up on the plot (grey blockwork, steep dark tiled roof, front gable, roof lights).
  Harrison June 2025 512.2 s: the new house finished, dark grey.
- **The corner itself.** 2022 car 1,769.2 s: the hedge on its low grey wall ends at a stone pier; then a low white
  rendered wall with white piers, a dark gate and a bench before the shop; open pavement round the kerb. April 2025
  2,021.0 s: a white post and a low white wall stub beside open pavement. No rubble stubs on the grass.

## What is built (config only, plus two small model features)

| Part | Switch (`config/course.yaml` scenery) | Drawn | false = |
| --- | --- | --- | --- |
| Church | `sulby_methodist_t103` | `config/landmarks.yaml` "Sulby Methodist Church, T-103": `model: blocks` on the map outline (nave, west aisle lean-to, cross range, back range, tower 11 m with an 8-sided broached spire to 17.5 m, porch with a red lancet door, lean-to), lancet windows; and "Sulby Methodist Church, lawn kept clear of trees" (30,938-30,985 R) | the plain stone block with rows of small windows of 0.40.13 |
| Corner house | `sulby_corner_house_t103` | grey render under a steep (52 degree) dark slate roof, one storey with rooms in the roof | the white house with a brown tile roof of 0.40.13 |
| Shop corner | `sulby_piers_t103` | the mapped wall w1197716931 recast to none (`mapped_barriers_as`); the rule's splayed rubble return at the mouth dropped (`junction_return_drops` 30,922-30,934 R); the 2023 hedge row stopped at the corner (`survey_edge_fixes` 30,917-30,936 R, `pavement_only`); a 0.9 m low white rendered wall drawn behind the pavement 30,920-30,926 R | the two lone rubble stubs on the grass of 0.40.13 |

The pink-awning shop is **not drawn**: it is gone by April 2025. What every film from 2022 to 2025 agrees on is
drawn: grey walls under a steep dark roof. The 2025 house's front gable and roof lights are not modelled.

**The two "lone piers"** were not piers: one was the mapped 9 m wall w1197716931 drawn as 1.2 m rubble (the scenery's
mapped-barrier loop), the other the side-road rule's splayed return (`scenery._junction_ends`). The frame that decides:
2022 car film 1,769.2 s (white rendered wall and piers, no rubble).

Model features added (`pipeline/landmark_pubs.py`): opening `kind: lancet` (a pointed window or door, with mullions or
a head) and a block `spire: {h, sides, over, look}` (8 sides with four broaches, 12 triangles; or a 4-sided pyramid).

SEEN/ESTIMATED: the outline is the map's; every height is ESTIMATED from the 360 lap at 2,021.0 s from about 43 m (eaves
4-6 m, ridge about 10 m, tower top 11 m, spire tip about 17-18 m); window counts and sizes, the porch and lean-to
depths and the back range are ESTIMATED.

## Checks (section builds 30.3-31.3 km, 19 Dec)

- Switches off: `scenery.obj` and `track.obj` byte-identical with the base build at the branch point.
- Switches on: `track.obj` has the same vertices and faces; 152 vertex colours differ, all contact darkening on the
  right verge (field, kerb, pavement, side-road mouth) where the rubble stubs stood. Proven by a build with only
  `sulby_piers_t103` off, whose `track.obj` is byte-identical. No RaceSurface change.
- `lone_piers` 0, `walls_on_pad` 0 objects on tarmac, `pad_on_road` 0. `feet_on_pad`: only the yellow crowd barriers at
  30,933-30,945 (feet +0.00 to +0.21 m, unchanged from the base).
- Cost, 180-degree view (`tools/view_budget.py` method): 30,853: 150 to 151 objects, 221,481 to 219,087 triangles;
  30,918: 151 to 151 objects, 220,377 to 217,953 triangles (the trees cleared off the lawn outweigh the church, about
  1,100 triangles in all). No new textures.
- Sheets (private): `work/sulby_church/sheets/church.png` (30,860, 30,880, 30,900, 30,915 beside the 2022 car and
  360 lap frames), `shop_corner.png`; the wide view toward the spire `renders/sulby1_wide_30918.png`.

## Open

- The church's tracery is drawn as mullions in one lancet; the notice board, the rubble front wall's rounded coping and
  the small tree before the tower are not drawn.
- The 2025 house's front gable and roof lights; the white piers, gate and bench at the corner.
- The church's heights are ESTIMATED from one frame; a measured photo would fix the spire.
