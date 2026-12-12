# Independent review of build v16m

Written 11 Dec 2026 by a review session (Fable 5.2; read-only, this file is its only output). Nothing was
built, run in the game or in Blender, committed or pushed. Follows `review-v16k.md`.

**v16m is installed in ModDev but has not been seen in the game, and neither has any build since v15.1
(10 Dec 21:35).** Review-v16k counted eleven unseen builds; v16l and v16m are on top of those. Every in-game
claim below is an **estimate**.

Read: `CLAUDE.md`, `docs/handoff.md`, `review-v16k.md`, `build/lap/CHANGES.md`, `docs/model-makeovers.md`;
`out/logs/build_v16m.log`, `build_v16k.log`, `build_v16j.log`, `export_v16m.log` (641,148 lines); all 30 OBJs
of `build/lap`; `objects.csv`, `draw_budget.csv`, `edge_coverage.csv`, `crowd_spots.csv`, `life_items.csv`,
`centreline.csv`, `textures/materials.json`; `pipeline/crowds.py` (whole), `collision.py`, `scenery.py`
(`Mesh`, `write_obj`), `street_furniture.py` (signals), `windows/export_gmt.py` (`animate`),
`tools/pack_crowd.py`, `config/crowds.yaml`, `config/track.yaml`; `assets/crowd/people.png` and `people.json`
(viewed as contact sheets); the installed folder `ModDev/Locations/SnaefellMountain` (sizes only).

Which copy: every measurement was taken from `build/lap` while it still held v16m (OBJs dated 16:10 to 16:21,
read before 17:18, when the v16n build began to overwrite it). The copy in `out/backup/build_lap_v16m` was
then put through the section 2 checks again with the same result (12,500 objects, no fault, same file
sizes). To repeat any figure here, read the backup, not `build/lap`.

Words: **seen** = read in a file, a log or the people sheet; **computed** = worked out here from the build's
files with throw-away scripts (not kept); **estimate** = my judgement. Stations are metres from station 0.
"From the edge" means beyond the road edge.

Sources credited: spectators are MakeHuman CC0 figures and clothes (`CREDITS.txt`, `tools/render_crowd.py`);
map data OpenStreetMap (ODbL), Overture Maps, ESA WorldCover (OBJ headers); films as logged in
`docs/film-*.md`. No film frame was opened for this review, so nothing here is newly checked against a film.

## 1. Summary, most important first

1. **The v16l export fault is fixed and the export is clean** (computed and seen). All 30 OBJs: v and vt
   counts equal in every one of 12,500 objects, every face index inside its own object, v and vt indices the
   same on every face corner, no duplicate object names, no empty object. Export log: 12,500 meshes, every
   file's mesh count equals its `o` lines, no traceback, no `ANIM NOT SET`. Section 2.
2. **Still nothing seen in the game.** Twelve or more builds are stacked unseen. Frame rate was last
   measured on v12; load time has never been timed with this collision set or this 2.9 GB of meshes. This
   remains the largest gap to the north star, and v16m adds five new things that only a look can judge
   (people, side cards, closed vehicles, tents, flags).
3. **Crowd: a real step up in the figures, with five risks** (seen on the sheet; computed from the OBJs).
   (a) The Grandstand has no people at all: 0 people between 60.0 and 60.79 km, and its seats are bare tiers.
   (b) Every front card is mirrored as seen from the road (3,169 of 3,169 checked): harmless now, wrong as
   soon as the motorsport wear carries lettering or logos. (c) A front card and a side card cross at right
   angles, so at 30 to 60 degrees the rider sees two flat figures in an X; 21,771 people have it. (d) The
   358 marshals, the people nearest the rider's eye, have no side card. (e) The figures stand in one stiff
   stance, all in MakeHuman casual wear, no caps, jackets, helmets or leathers. Section 4.
4. **Parked vehicles: bodies are closed and face outward** (computed, all seven types: no open edge, no
   inward face). Two faults: the drawn back end is larger than the body on 400 campers (0.4 m above the
   roof, 0.15 m wider each side), and on 338 saloons it stands as an upright window over the boot. Cost
   75,712 -> 429,390 triangles, of which about 333,000 are wheels and bike tyres. Section 5.
5. **Collision: three of review-v16k's faults fixed, the rest open** (computed). Ledge at the verge edge:
   median 0.50 -> 0.02 m, but 302 of 6,858 sampled points still step over 1 m (max 7.1 m), 217 of them at
   13 to 15.7 km. Trunk posts 10,098 -> 846. Signal backboards are `Furniture`. Still open: one response per
   chunk, buildings beyond 12 m hollow, side roads drivable to their ends, water drives as ground, the band
   ends in nothing at 150 to 170 m. Section 3.
6. **Survey placement untouched** (seen): `data/roadside_survey.csv` and `tools/film_survey.py` last
   changed in `0b10ec5`, before v16j. Rows a median 32 m off at landmarks, one film in practice, no merge
   log, fences on banks, hillside drawn as a bank: all as review-v16j left them. Section 7.
7. **Performance inside budget on paper** (seen): worst view 1,136,560 triangles, 1,140 objects (budget
   1.5 M, 1,200); textures 273 MB of 1 GB; collision 1,218,824 triangles, cache about 74 MB predicted (v16k
   81). Install 2.9 GB (GMTs 2.6 GB, v16j 2.5 GB in all). Lap triangles 8.43 M -> 9.78 M since v16j. Load
   time is the risk, and it is unmeasured. Section 6.
8. **Film coverage** (seen): film L 79.7 %, R 78.7 %; map 4.8 and 3.6 %; bare runs over 100 m L 3 (0.4 km),
   R 6 (1.6 km). Identical to v16k, because neither the rows nor the edge code changed. Section 7.

## 2. The v16l export failure: is it gone?

Cause as recorded (seen, `CHANGES.md`, commit `6ba5705`): round sign-post caps had 8 corners and 4 UVs;
the OBJ writer gives v and vt one shared index, so every later UV in the file was out of step and Blender
merged 110 objects and dropped about 30,000 faces per scenery file.

Fix (seen): `Mesh.face` pads a short UV list and counts it (`scenery.py:252-257`); `write_obj` pads or
trims vt to the vertex count and prints a warning (`scenery.py:2635-2637`).

Checked here (computed, all 30 files):

| Check | Result |
| --- | --- |
| v count equals vt count, per object | 12,500 of 12,500 |
| Face indices lie inside the object's own vertex range | all |
| v index equals vt index on every face corner | all |
| Objects with no faces, or with no vt | 0 |
| Duplicate object names within a file | 0 |
| `o` lines against "GMT file: N meshes" in `export_v16m.log` | equal for all 30 files (table below) |
| Tracebacks, `ANIM NOT SET`, `WARNING ... padded` in either log | none |
| GMT files in `ModDev/.../Assets/GMTs` | 12,500 |

| File | `o` lines | Exported | File | `o` lines | Exported |
| --- | --- | --- | --- | --- | --- |
| scenery_coll | 559 | 559 | track_gates | 5 | 5 |
| scenery_horizon | 868 | 868 | track_lights | 3 | 3 |
| scenery_s01 | 826 | 826 | track_s01 | 387 | 387 |
| scenery_s02 | 748 | 748 | track_s02 | 331 | 331 |
| scenery_s03 | 719 | 719 | track_s03 | 309 | 309 |
| scenery_s04 | 661 | 661 | track_s04 | 239 | 239 |
| scenery_s05 | 731 | 731 | track_s05 | 338 | 338 |
| scenery_s06 | 700 | 700 | track_s06 | 247 | 247 |
| scenery_s07 | 731 | 731 | track_s07 | 351 | 351 |
| scenery_s08 | 778 | 778 | track_s08 | 367 | 367 |
| scenery_s09 | 380 | 380 | track_s09 | 158 | 158 |
| scenery_s10 | 311 | 311 | track_s10 | 145 | 145 |
| scenery_s11 | 316 | 316 | track_s11 | 136 | 136 |
| scenery_s12 | 690 | 690 | track_s12 | 274 | 274 |
| scenery_s13 | 132 | 132 | track_s13 | 60 | 60 |

Total 12,500 and 12,500. **No mismatch.**

Two limits of this check, so the guard is not over-trusted:

- The export log prints mesh counts, not face counts. A file that kept its objects but lost faces would
  pass. The v16l fault lost both, so the object count would have caught it; a cheap extra guard is for
  `export_gmt.py` to print the imported triangle total per file beside the OBJ's own, and stop if they differ.
- `write_obj` pads a short vt list silently into grey (0.5, 0.5) UVs after one printed warning. The build
  did not print it this time. `Mesh.uv_mismatch` is counted but I did not find it in the build log's
  summary; print it, and treat non-zero as a failed build (the padded faces draw with a smeared texture).
- `zip(mesh.v, col)` at `scenery.py:2630` would shorten the vertex list without a word if the colour array
  were ever shorter. Not the case in this build (counts are equal), but it is the same kind of silent drift.

## 3. Review-v16k's open items

| v16k item | v16m | Evidence |
| --- | --- | --- |
| Ground band 0.5 m below the verge all round | **mostly fixed** | 3.1 |
| Band under the verge for 11 m | **fixed in effect**: no band triangle lies wholly inside 25 m; where the two sheets overlap (outer 6 to 10 m of the corridor) they agree within 0.05 m on 96 to 98 % of samples | 3.1 |
| Open end at 150 m | **open** | 3.1 |
| Water drives as ground | **open**: 12 `CollGround` objects, 134 triangles, material `water` | seen in `scenery_coll.obj` |
| Signal backboards as unseen slabs | **fixed** | `street_furniture.py:115-119` pass `KIND` (Furniture) |
| Trunk posts behind walls and hedges | **fixed**: 846 posts, 10,152 triangles (was 10,098 and 121,176) | build log; `collision.py:222-240` |
| Solid trees on junction-mouth and pit-strip tarmac (40 and 5) | **not addressed** in code; not re-counted here | `collision.py` has no such test |
| One response per chunk | **open** | `collision.py:197-198`, "one object, one material: the commonest here" |
| Outline at the bank foot | open | unchanged |
| Buildings without collision | **open**: still only objects within `solid_reach_m: 12` | `config/track.yaml:237` |
| Side roads drivable to their ends, nothing stops the car | **open** | `rf2_files.py:29` (`SideRoads` drivable), no stop in `collision.py` |
| Flags wave in step | **open**: one material `flag_anim`, one clock | `materials.json`; `export_gmt.py:197-211` |
| Flag animation unproven in rF2 (frame naming, frequency unit) | **open**: export says `ANIM flag_anim: 12 frames at 12.0`; nothing seen | export log |
| Survey placement at landmarks; 2025 film to speak; merge log | **open**: data and tool unchanged since `0b10ec5` | `git log` |
| Hillside drawn as a free-standing bank | **open** | no change to `_survey_edges` since v16k |
| Fences on top of banks (5.2 km left) | **open** | the same |
| Edges in pavements (464 cells), behind buildings (74), openings walled (76), no gateposts | not re-measured; edge code unchanged, so assumed the same | `git diff 4ca1577..HEAD -- pipeline/scenery.py` touches barriers, gates, hedges' look, UV padding only |
| `CHANGES.md` ahead of the install | **fixed**: v16m says installed, and it is (2.9 GB in ModDev, 12,500 GMTs, 17:07) | seen |
| `auxspots`, equal `pathtime`, `aiw.py` solid check, `.rfcmp`, findings sections for v16i-m | open | `docs/windows-findings.md` has no section after v16b |

### 3.1 The ground band, measured again (computed)

Method: the outermost `CollVerge` vertex in each 10 m of each side where the corridor is at least 20 m wide
(6,906 points), against the `CollGround` triangle under the same point.

| | v16k (its review) | v16m |
| --- | --- | --- |
| Step at the outer verge edge, median | 0.50 m | **0.02 m** |
| 95th percentile | about 0.53 | 0.64 m |
| 99th percentile | 3.2 to 4.4 | 3.85 m |
| Maximum | 8.1 m (15,620 L) | **7.12 m (15,573 R)** |
| Points over 1 m | 474 of 11,891 | 302 of 6,858 |
| Points over 0.1 m | nearly all | 444 |
| No ground under the verge edge | | 48 points |

- Where the steps over 1 m are: km 13 (45), 14 (90), 15 (82), 39 (42), 29-30 (28), 36 (10), 9 and 12 (5).
  So the Glen Helen approach (13 to 15.7 km) and Ramsey Hairpin (39.5 km) still have an unseen cliff 32 m
  from the road. The commit message says the same ("599 points over 1 m at cuttings"). Cause (estimate):
  the corridor there is graded or squeezed (`corridor_squeezed_m: 2178`), so the verge edge is not at
  terrain height and lifting the band by `sink_m` cannot close it.
- Inside the corridor the band is never above the verge by more than 0.3 m, with one exception: 0.52 m at
  14,990 R, 30 m from the edge. A car there meets an unseen kerb-high step (estimate).
- Outer end: collision ground under 100 % of samples at 100 and 140 m, 87 % at 155 m, 23 % at 170 m. Past
  that the car still falls out of the world. No wall or bowl was added.

Fix for the cliffs (estimate, small): where the step is over 0.3 m, add a skirt of collision triangles
from the verge's outer row down (or up) to the band, per station; or take the band's inner row from the
verge's outer row. Print the step's median, the count over 0.3 m and the worst station in the build log, so
this review's measurement becomes the build's own.

### 3.2 What collision now costs (seen)

1,218,824 triangles in 2,633 objects (v16k 1,332,368 in 2,699; v16j 1,053,154 in 2,316). By kind:
`CollVerge` 327,089, `CollSolid` 194,087 (361 objects: 235 outlines, 126 trunk groups), `CollGround`
129,290 (198 objects), the rest drawn road, pit lane and kept-as-drawn objects. Predicted cache 74 MB, from
one calibration point (v11). Unmeasured.

One oddity in the log line (seen): "846 posts (9,252 behind walls, hedges or buildings: none)". The
trailing "none" is a leftover; read it as "9,252 skipped".

## 4. Crowd

### 4.1 What was built (seen and computed)

| | v16j/k | v16m |
| --- | --- | --- |
| People | 37,266 drawn cards | 37,129 cards from 96 rendered MakeHuman figures |
| Kinds (computed from the cards' UVs) | | standing 26,834, seated 4,915, backs 2,884, kids 1,444, arms raised 694, marshals 358 |
| Second (side) card | none | 21,771 people (59 %) |
| `Crowds` triangles | 160,164 | 279,980: fronts 148,516, sides 87,084, tents, poles, flag cards and campers 44,000 |
| `Crowds` objects | | 288 (largest 8,076 triangles) |
| Atlas | 2048 | 4096, `crowd.dds` 22.4 MB (DXT5 with mips); cut-out at alpha 191, coverage kept down the mips |
| Published spots | 89 | 89, 34,850 people; background groups 1,921; marshals 358 |

### 4.2 Atlas mapping: `CELLS` against the sheet (seen and computed)

- Sheet `people.png` is 4096 x 3840: six rows of 16 main views at 256 x 512 (fronts; the back view for
  48-63), then three rows of 32 side views at 128 x 256. `tools/pack_crowd.py:31-34` writes exactly that and
  `crowds.atlas()` (`crowds.py:626-630`) reads exactly that. **They agree.**
- Atlas cells (`crowds.py:32-40`): `p0-p63` fill the right half (8 x 8 of 256 x 512), `p64-p95` the bottom
  left quarter (8 x 4), `s0-s95` the top left at 128 x 256 (16 x 6, down to y 1536). Vehicles, tents, bikes,
  flags, sheep and bunting sit in y 1536 to 2048. **No two cells overlap**, and nothing is left on the old
  people's ground.
- `people.json` order matches the index lists: 0-63 standing, 64-75 seated, 76-83 kids, 84-91 marshals,
  92-95 arms raised (`crowds.py:62-67`).
- Feet reach the bottom of the cell on all 96 (bottom 0.994 to 1.0), so nobody floats. Standing figures
  fill 85 % of the cell on average: 1.70 m on a 2.0 m card, times a scale of 0.93 to 1.06, so 1.58 to 1.80 m.
  The shortest "standing" figure fills 66 % (1.31 m): a child-sized adult.
- Kids fill 47 % (0.94 m): all eight are toddler height. There is nobody between 0.95 and 1.3 m, so no
  school-age children.
- Soft-edged pixels are 1 to 2.5 % of a cell (3.4 % on the seated side views): the cut-out should be clean
  at an alpha threshold of 191. Colour is bled into the clear pixels (`_finish`), so no dark fringe is
  expected (estimate).
- Clipped at the cell edge: four arms-raised figures touch the top (hands cut), some pointing arms and the
  seated side views touch the left edge (knees or hands cut by a few pixels). Small.
- The dome and bell tent drawings (`tent_dome`, `tent_bell`) are still in the atlas but no longer used.

### 4.3 The cards in the world (computed from the OBJs)

- **On the road: none.** Nearest card centre is 0.65 m from the road edge; 189 are within 1 m (all near
  31.9 to 32.1 km, a pavement), 9,992 within 2 m. Median 3.07 m, 99th percentile 9.2 m.
- **Facing.** Each front card faces the road turned 35 degrees (plus or minus 20) towards oncoming bikes
  (`crowds.py:814-817`). Side cards: on all 1,909 checked in `scenery_s02.obj` the figure's front points
  towards the road (median cosine 0.81). Right.
- **Mirrored fronts.** On all 3,169 front cards checked, the image's left edge is on the viewer's right when
  seen from the road: the picture is flipped. Cause (seen): `right = (face[1], -face[0])` at `crowds.py:817`
  is the figure's own right hand side, and `card()` puts u = 0 at `base - right`. People are near enough
  symmetrical that it does not show today, though the MakeHuman chest logo on about ten figures is
  reversed. **It will show on team shirts, numbers or any lettering.** Fix before the motorsport wear:
  swap the sign of `right` for the `p` card (and check a side card with lettering the same way). The same
  sum, in the build's own axes, should be run once on a road sign to be sure the convention is the same.
- **The X.** A front card and a side card of the same person share a base and cross at 90 degrees. From
  straight ahead the side card is edge-on and unseen; from the side the front is. In between, both show, as
  two flat people through one another, lit differently. With 59 % of people carrying both, a dense bank will
  read as crossed boards at the angles a rider sees most (30 to 60 degrees ahead). This is the largest
  visual risk in the crowd (estimate). Options, cheapest first: (1) shrink the side card to 0.5 m wide and
  only for people within 2.5 m of the edge; (2) three cards at 60 degrees from three renders, each narrow;
  (3) for the nearest few hundred (pavements, marshals), a 60 to 100 triangle body.
- **Who has no side card.** All 358 marshals (median 3.0 m from the edge, at posts and every 320 m);
  all 1,921 background people (0.8 to 2.6 m beyond the boundary, `crowds.py:1174-1176`); 789 people within
  2 m of the edge. On triple screens the side screens look across the road, so these turn to a line as the
  rider passes (estimate).
- **Backs.** 2,884 people (8 %) show their back to the road, 1,767 of them in the front row with a side
  view that faces the road: the two cards disagree. Keep backs for rear rows only, or drop the side card.
- **Height on the ground.** Card bases follow the ground (5th to 95th percentile -1.65 to +1.02 m against
  the road centre; -8.9 m on a hillside). Cards are 1.86 to 2.12 m tall, 0.93 to 1.06 m wide.

### 4.4 Placement and density (seen: `crowd_spots.csv`; all placement is marked estimated in the data)

- **The Grandstand is empty.** No spot in `data/viewing_spots.csv` covers it; the pit rows are skipped by
  every crowd routine (`crowds.py:835, 932, 1101, 1169, 1197`); the Grandstand model has seat tiers and no
  people (`landmark_models.py:492-560`). Computed: 0 people from 60,000 to 60,792 m; the first 400 m have 123
  in Noble's Park. The most crowded place on the course, and the first thing the driver sees on the grid, is
  bare. The handoff's check list asks for "a car park at the Grandstand": there is no car-park spot there
  either (the nine are elsewhere). Highest-value crowd fix.
- Largest spots: Barregarrow 1,418, Glen Helen 1,388, Rhencullen 1,249, Ballaugh Bridge 997, Bungalow 943,
  Crosby 905, Quarterbridge 868, Sulby crossroads 802, Kirk Michael 787. Bray Hill in four spots 1,530,
  Creg-ny-Baa 502 seated plus 256 and 483 on the hill, Gooseneck 672, Governor's Bridge 500.
- Densest 100 m: Ballaugh Bridge 434, Glen Helen 427, Sulby 417, Bottom of Bray Hill 401, Quarterbridge 400.
  Four people a metre over both sides is a full bank four deep: plausible for those places (estimate).
- Barregarrow as the largest crowd on the lap (600 m, both sides, on hedge tops) looks too many against
  the known favourites (estimate; check against a film before changing `people_per_10m`).
- Glen Helen: "building Glen Helen Hotel not found; station used" (seen in `crowd_spots.csv`).
- People per km run from 18 (km 33) to 1,650 (km 38, Ramsey). The Mountain 42 to 48 km has 109 to 466 a km:
  sparse, as it should be.
- Seated people on the two scaffold stands are the camp-chair figures, sunk 0.35 m into a tier
  (`crowds.py:947`): chair backs and legs will show through the timber (estimate).

### 4.5 How the figures look (seen on the sheet)

Good: real proportions, faces, hair, folds in the cloth, feet on the ground, a believable palette, orange
marshals, a few with a hand shading their eyes or an arm pointing.

Risks:

- One stance. Nearly every standing figure has feet apart and arms hanging a little out from the body
  (the MakeHuman rest pose). Sixty-four of them side by side read as mannequins.
- Clothes are MakeHuman's casual suits and work suits on men and women alike. No caps, hoods, waterproofs,
  rucksacks, cameras, ear defenders, helmets in hand, leathers or team colours. Chris has asked for the
  motorsport wear next; commit `6ede239` adds the styles to `tools/render_crowd.py` but **none of it is in
  v16m** (the sheet is dated 15:56, before that commit).
- Flat studio light from the front. In the game the card takes the sun on its own flat normal, so a bank
  of people will go light or dark together as the road turns (estimate).
- The four "flag wavers" raise empty hands.
- Chairs are upright dining chairs with a coloured back, not camping chairs.
- Skin: 96 of 96 white. Men 68, women 28.
- Specular 0.12 at power 12 with a flat normal map: "not too shiny" should hold (estimate).

## 5. Vehicles, tents, bikes

### 5.1 Closed and outward? (computed by calling `crowds.vehicle()` and `Life.tent()` on a test mesh)

| Model | Triangles | Body closed | Body faces outward | Notes |
| --- | --- | --- | --- | --- |
| Saloon, hatch, estate, SUV | 102 | yes: 36 triangles, every edge matched | all | plus 64 wheel triangles and a 2-triangle end card |
| Van, camper, motorhome | 90 | yes: 24 triangles, every edge matched | all | the same |
| Wheel (each of four) | 16 | open at the inner end, by design | outward from the hub | the open end is inside the body above 0.22 m; below it the far wheel is seen hollow from under the sill (small) |
| Dome tent | 40 | open at the ground only (8 edges) | all | 2.8 x 2.2 x 1.2 m at mid size |
| Bell tent | 24 | open at the ground only | all | 4.0 m across, 3.0 m high |
| Bike tyre | 12 | open tube (tread only) | outward | two a bike; the wheel discs come from the bike's card |

No short UV list from any of them. The side profile is triangulated fully (8 triangles from 10 points,
5 from 7), so no side has a hole.

### 5.2 Faults (computed from the code's own sizes)

- **Camper back end too big.** `END_CELL` gives campers the motorhome's back (`camper_end`, drawn 2.3 m wide
  and 3.0 m high on a 3.0 m square card, `crowds.py:73, 431, 743`). A camper is 2.0 m wide and 2.6 m high,
  so the drawn back stands 0.4 m above its roof and 0.15 m proud each side. About 400 campers (computed from
  the UVs), in car parks and campsites.
- **Saloon back end.** The `car_end` card is an upright 1.48 m back with a rear window, placed at the tail.
  A saloon's boot is 0.77 m high there and its cabin ends 1.2 m further forward, so the card stands up
  over the boot like a board. About 338 saloons. Hatch, estate and SUV: the card stands 0.3 to 0.6 m behind
  the sloping screen, which reads as a squarer back; the SUV's card (1.48 m) is lower than its 1.7 m roof.
  Fix: draw the end per type at its own height and width, or drop the card on saloons and tint the boot run.
- **No front.** The nose is a plain body-colour run; the headlamp exists only on the side drawing.
- **Parking.** Each vehicle takes one of four headings at random (`crowds.py:988`), so a row mixes cars
  along, across and backwards. Real field parking is in rows the same way (estimate). One heading per row.
- **Tents** are flat colour from the atlas's white cell with one dark door panel: closed and round, but no
  seams, guy lines or fly sheet. Sat level at the centre height, so one side floats or digs on a slope.
- **Bikes**: the comment says nose to the fence, the sum puts the nose away from the road (`crowds.py:1002,
  1019`). Small. The bike itself is still one leaning card.

### 5.3 Cost (seen in the log; split computed from the UVs)

`Parked` 75,712 -> **429,390 triangles** in 87 objects (plus about 5,700 camper triangles under `Crowds`).

| Part | Count | Triangles |
| --- | --- | --- |
| Vehicle bodies and end cards | about 2,580 vehicles (SUV 680, van 408, camper 400, estate 370, saloon 338, hatch 319, motorhome 64) | about 90,000 |
| Car wheels | 4 x 16 each | about 165,000 |
| Bike cards | about 7,000 bikes | 28,000 |
| Bike tyres | 2 x 12 each | about 168,000 |

- **Three quarters of the kind is wheels and tyres**, seen from 7 m or more. Four-sided bike tyres and
  wheel drums without their hidden inner half would save about 150,000 triangles for no visible loss
  (estimate).
- In view it is cheap: `Parked` is 0 in the worst view (2.0 km), and at its own worst (Bungalow, 49.5 km)
  74,196 of a 639,298 view. Drawn from Medium detail, to 400 m. No budget risk.
- 17 `Parked` objects are at the 16,000-triangle split (largest 16,100, about 48,000 unshared vertices,
  under the 65,535 limit). The export took them without complaint.
- The cost is on disk and at load: about 90 MB of GMT (estimate from 2.6 GB over 9.78 M triangles).

## 6. Performance

| | v16j | v16k | v16m | Budget |
| --- | --- | --- | --- | --- |
| Worst view, Full (2.0 km) | 1,091,111 / 1,167 | 1,095,051 / 1,140 | **1,136,560 / 1,140** | 1.5 M / 1,200 |
| Worst view, High | | | 1,097,944 / 1,135 | |
| Worst view, Medium | | | 1,058,720 / 1,086 | |
| Worst view, Low (2.25 km) | 907,349 / 1,036 | 917,031 / 1,009 | 950,888 / 1,009 | |
| Next worst by objects | 905 | 896 | 897 (41 km), 871 (38.75 km) | |
| Meshes, lap triangles | 12,550 / 8.43 M | 12,543 / 8.76 M | 12,500 / **9.78 M** | |
| Textures | 248 MB | 257 MB | **273 MB**, 295 DDS | 1 GB |
| Collision | 1.05 M / 2,316 / 64 MB | 1.33 M / 2,699 / 81 MB | 1.22 M / 2,633 / **74 MB** (predicted) | |
| Installed | 2.5 GB | not installed | **2.9 GB** (GMTs 2.6 GB, MAPs 277 MB) | |
| Export time | | | 2,435 s | |

All seen in the logs or measured on the installed folder; the cache size is a prediction.

- **Objects: 60 spare at 2.0 km**, unchanged from v16k. The Low setting is only 131 objects lighter than
  Full, so the detail slider is a weak lever for the object count; `windows/layout_only.py` steps are the
  real one.
- **Where 1.35 M more triangles went since v16j** (seen): Parked +354,000, Shrubs +299,000, Hedges
  +148,000, CollGround +129,000, Crowds +120,000, RaceDay +111,000, BldBack +53,000, Roofs +43,000,
  CollSolid +32,000, Buildings +21,000, Signs +16,000, Furniture +15,000. Shrubs nearly doubled
  (326,476 -> 625,772); `CHANGES.md` does not name it (the shaggy hedge sprays, I take it). Worth a line.
- **Load time is the pass/fail at risk.** 0.4 GB more to read than v16j, 16 % more triangles, and a
  collision set 16 % larger than v16j's. The pass mark is a warm scene load under 20 s on the test PC, with
  "11-12 s so far" (`docs/performance.md:28`) measured on a much smaller build. The rig is slower than the
  test PC. If it scales with bytes read (estimate), v16m is still inside 20 s here, but nobody has timed it.
- **Frame rate**: worst view up 4 % in triangles since v16k, objects level. People, side cards, shaggy
  hedges and leaf sprays are all alpha-tested cards near the camera: the cost that grows is overdraw, which
  the triangle budget does not see. Glen Helen, Ballaugh and Sulby (400 people in 100 m with 59 % double
  cards) are the places to measure (estimate).
- Textures 273 MB is 27 % of the budget; the 4096 crowd atlas is 22 MB of it. Room in hand.

## 7. Film coverage (CLAUDE.md rule)

Build's report (seen, `build_v16m.log` line 3 and `edge_coverage.csv`):

| Share of each side | Left | Right |
| --- | --- | --- |
| Edge from the film survey | 79.7 % | 78.7 % |
| Edge from the map | 4.8 % | 3.6 % |
| Canopy rule | 0.1 % | 0.1 % |
| Old roadside log | 0.7 % | 0.2 % |
| Film says open | 7.8 % | 8.3 % |
| Not stated (mouths, pit, film openings, removed fences, short bare runs) | 6.9 % | 9.1 % |
| Bare runs over 100 m | 3 (0.4 km) | 6 (1.6 km) |

Bare runs (seen): R 43,790-44,629 (840 m), 43,322-43,518, 43,532-43,719, 46,008-46,169, 43,180-43,313 (the
Mountain Mile, bare by decision after the 2025 film); R 32,533-32,649; L 5,910-6,059; L 9,320-9,459;
L 59,855-59,959. The last four are the same four as v16j and v16k: race barriers in the 2023 film, the
permanent edge behind them never logged.

- **Every figure equals v16k's.** Nothing in the survey, its tool or `_survey_edges` changed, so v16m adds
  nothing to closeness-to-film at the roadside and takes nothing away.
- So review-v16j's and v16k's findings stand, unchecked again here: the 2023 film supplies 93 to 94 % of
  cells; rows sit a median 32 m from where landmarks are in the model; no merge log; the report does not
  print coverage by film or by confidence, nor where films disagree, nor the unstated remainder.
- Checked against the films in this review: **nothing new.** The crowd, vehicles, tents and stands are
  placed by rule at published spots and are marked estimated in the data (`crowds.py:10`,
  `config/crowds.yaml:3`). The films show where people stand, what they wear and where the cars are parked;
  none of that has been read from them yet.

## 8. Reliability notes

- The two export failures (v16k, v16l) were both silent data faults that only showed in Blender, 40 minutes
  into an export. A two-minute pre-flight on the OBJs (the checks of section 2, plus "no object without
  faces", plus the frame list for any `anim` material) before Blender starts would have caught both.
- `out/backup/build_lap_v16m` and `out/backup/v16j` exist (seen). No backup of the installed v16m folder is
  needed while `out/SnaefellMountain` holds it.
- `docs/windows-findings.md` has no section for v16i to v16m; the handoff carries it all. When Chris drives,
  the findings need one "Run" section for v16m with the measured load time, cache size and fps.
- The handoff's "v16m checks" list a Grandstand car park that the build does not have (4.4).

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the course possible,
at pass/fail frame rate and load time.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Unproven in the game** | Twelve or more builds unseen. Frame rate last measured on v12; load never timed at 2.9 GB and 1.22 M collision triangles. Road shader, shadows, pits, timing, 96 km of film edges, flags, collision, people, vehicles: none seen | 1, 6 |
| 2 | **Roadside edges: right kind, wrong place** | One film in practice; rows about 32 m off at landmarks; no permanent edge behind race barriers; fences on banks; hillside as a bank; Mountain Mile set-back fence; 464 pavement cells, 74 behind buildings, 76 openings walled | 3, 7 (review-v16j, v16k) |
| 3 | **Leaving the road** | Cliffs of 1 to 7 m at 32 m on 13-15.7 km and at 39.5 km; band ends in nothing at 150-170 m; buildings past 12 m hollow; side roads open to their ends; rivers drive as ground; one response per chunk; 45 solid trees on tarmac | 3 |
| 4 | **Crowd** | Grandstand empty; crossed front and side cards; marshals and background people single cards; fronts mirrored (blocks lettering); one stance, casual wear only, no motorsport wear; nobody's place or dress taken from a film | 4 |
| 5 | **Load time and size** | 2.9 GB, 9.78 M triangles, growing 0.4 GB a build; about 150,000 triangles in wheels nobody sees; no measured figure, no `.rfcmp` | 5.3, 6 |
| 6 | **Vehicles, tents, bikes** | Camper and saloon back ends; random parking headings; no fronts; plain tents; card bikes | 5 |
| 7 | **Flags and signals** | Animation unproven; all flags in step; flat card; lenses not emissive | 3 (review-v16k 4, 5) |
| 8 | **Buildings, furniture, side roads from the films** | 2,948 survey rows unused; furniture by rule; bus shelters 3 of 16, petrol stations 3 of 7 | review-v16j 3, makeovers |
| 9 | **Road look, start, pits, AI; vegetation** | As review-v16j ranks 6 and 7 (`auxspots`, equal `pathtime`, sRGB A/B, green road cause) | review-v16h, v16j |
| 10 | **Build hygiene and docs** | No OBJ pre-flight; `uv_mismatch` not in the log; Shrubs growth unexplained in `CHANGES.md`; no findings section since v16b | 2, 6, 8 |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive v16m | `TestBed.exe`, `docs/windows-findings.md` | Cold and warm load, `.cbash` size; fps at 2 km, Glen Helen, Ballaugh, Ramsey (Medium and Max shadows). Then look: people at Bray Hill and Quarterbridge from 30 to 60 degrees (the X), a marshal as you pass, the Grandstand, a Bungalow car park from behind (campers, saloons), the flags, a Mountain fence at 47.3 km L and back up, the verge at 15.5 km | Figures and stills in a "Run" section; trace free of `flag_anim` errors | S | none |
| 2 | Crowd, second pass, with the motorsport wear | `pipeline/crowds.py`, `tools/render_crowd.py`, `data/viewing_spots.csv`, `pipeline/landmark_models.py` | Un-mirror the front card before any lettering; people on the Grandstand tiers and its pit-side fence, and a car park behind it; side cards for marshals and background people within 3 m, none for backs; narrow the side card or go to three cards; three or four stances, caps and jackets; one or two spots' numbers checked against a film | 0 mirrored cards in the section 4.3 sum; people at 60.0-60.8 km over 1,500; stills against a film frame; `Crowds` under 350,000 triangles | M | overdraw at dense spots: measure at Glen Helen |
| 3 | Collision, finish | `pipeline/collision.py`, `config/surfaces.yaml` | Skirt where the verge-to-band step is over 0.3 m; wall or bowl at the band's end; water not drivable; up to three `CollSolid` a chunk by response; buildings in reach of an open or fenced side solid; side-road collision stops 40 m in; no trunk post on mouth or pit tarmac; print the step figures in the log | Step over 0.3 m: 0 points; ground at 170 m or a wall: 100 %; mixed-response chunks 0; cache prediction under 75 MB | M | lowers or level |
| 4 | Place the survey on landmarks; newer film wins for things that change | `tools/film_survey.py`, `data/roadside_survey.csv` | Review-v16j plan item 2, unchanged: anchors on bridges, signals, named buildings; residual table logged each merge; 2025 over 2023 for fences and barriers; the 21 shifted rows | Median residual under 15 m, none over 40 m; coverage report gains "by film", "by confidence", "films disagree", the unstated remainder | M | none |
| 5 | Finish the edge fit | `pipeline/scenery.py` | Review-v16k plan item 5: pavement rule for mapped and front walls, gateposts in film gaps, fence on top of banks, hillside as slope, permanent edge behind barrier cells | Pavement cells under 50, building cells under 10, openings walled under 20; the four old bare runs closed | M | few objects in town (60 spare) |
| 6 | Vehicles tidy and trim | `pipeline/crowds.py` | End card per type at its own size (camper, saloon, SUV); one heading per row; 4-sided bike tyres; wheel drums without the hidden half; a drawn nose | Section 5.1 test still closed; `Parked` under 300,000 triangles; a still from behind a camper | S | lowers size |
| 7 | Export pre-flight and log guards | `windows/build_mod.py`, `windows/export_gmt.py`, `pipeline/scenery.py` | Section 2's checks before Blender starts; triangle total per file after import against the OBJ; `uv_mismatch` printed and non-zero fails the build | A deliberately broken OBJ stops in under two minutes | S | none |
| 8 | Flags and signals, second pass | `pipeline/flags.py`, `crowds.py`, `street_furniture.py` | After item 1 shows the animation plays: two or three phase-shifted materials, bent flag mesh, signal state from a film frame | Seen in the game | S | +1 to 2 objects a chunk |
| 9 | Carried over | as review-v16j plan 6 to 9 | Other survey columns after item 4; side roads on the ground; shader decision, rig profile, `.rfcmp`, `auxspots`, findings sections | as review-v16j | M | lowers |

**Order.** 1 first: it is the only item that closes rank 1, and it decides how much of items 2, 3, 6 and 8
is needed as written. Then 2 (Chris has asked for the crowd's clothes next, and the mirror fix and the
Grandstand belong in the same pass), with 6 and 7 alongside since they are small. Then 3. Then 4 and 5
together, which is where closeness to reality is won: v16m, like v16k, moved no wall, hedge or fence nearer
to where the films show it. **Not next:** more models on top of an unseen stack, or more triangles in parts
the rider cannot see.
