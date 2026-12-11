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
