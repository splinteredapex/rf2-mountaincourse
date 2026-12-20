# Stone walls: what the course has, and how they are drawn

16 Dec 2026. Chris: "the textures look quite good at the moment, but the shape is not realistic, especially the top."
Data: `data/wall_tops.csv`. Generator: `pipeline/stone_walls.py`. Switch: `scenery.stone_walls` (`config/course.yaml`).
Every size here is ESTIMATED; every place and kind in the csv is SEEN.

## What was wrong (0.35.1)

| Fault | What the films show |
| --- | --- |
| A sharp tent-shaped ridge, 11 cm high, along the middle of every stone wall | None of about 340 frames read shows one |
| The top waved by up to 19 % of the height (about 20 cm) over 5 to 13 m | Tops follow the road; the unevenness is stone by stone |
| The kind of top was mostly a random draw (`coping_share`) | It is local: each kind holds for tens to hundreds of metres |
| Rounded and slab copings drawn as one smooth strip, wearing a shrunken wall texture | Single stones, or plain concrete and mortar |
| The masonry jumped every 2 m on a bending wall (each face projected on its own axis) | Continuous courses |

History: 0.32.0 stood box-shaped stones on edge on 60 % of the rough tops and they read as battlements, so 0.33.0 held
them to the places a note names. The films show stones on end are common, but irregular, rounded or leaning, and
touching. The shape and the rule were at fault, not the idea.

## The tops, by kind

Read from the 2023 onboard and the 2022 road-car film, with the 2025 onboard as a check: 147 runs, 14.5 km of wall.

| Kind | Metres read | What it looks like | Best places to see it |
| --- | --- | --- | --- |
| `slabs` | 3,329 | Flat irregular stones laid across, ragged, slightly proud | Greeba 9,852 L, Westwood 16,630 L, 19,600 R, 47,495-48,205 R |
| `flat` | 3,022 | Level dressed or concrete slab, proud of the face | Bray Hill 553 R, 838 L; Crosby 7,185 R; Kirk Michael 23,649 R |
| `rounded` | 2,281 | Weathered stones and boulders side by side on end, touching | Start straight L, 8,272 L, Milntown 36,904 R, 41,010 L |
| `cap` | 1,868 | Half-round mortar or concrete cap | Sarah's Cottage 15,600 L, Kirk Michael school 22,819 R, the Gooseneck 40,819 L |
| `spaced` | 1,635 | Short uprights about a stone apart on a level ledge | Braddan 2,079-2,529 L, Crosby 7,520 R, 60,115 R |
| `sod` | 1,225 | Turf and moss over the stones | Glen Helen road 15,000 R, 36,654 R |
| `slate` | 749 | Thin slates on end, a whole run leaning one way, tops broken obliquely | Kate's Cottage 54,446 R, 40,260 R, Sulby 32,119 R |
| `saddle` | 297 | Thick concrete cap sloped to the road | Signpost 57,629, both sides |
| `double` | 85 | Two rows of upright slates with earth between | Lambfell 16,410 L |

## Background

- Manx walls are mostly Manx slate, with rounded beach and river stone round Kirk Michael and the northern plain, and red
  sandstone north of Peel. The films agree: red uprights at 24,691 L.
  ([Traditional construction materials on the Isle of Man](https://www.designingbuildings.co.uk/wiki/Traditional_construction_materials_on_the_Isle_of_Man))
- General practice elsewhere, used for the sizes: walls 45 to 60 cm thick, faces leaning in 1 in 6 to 1 in 10, slabs 5 to
  20 cm thick, upright copes 25 to 30 cm tall in Galloway.
  ([Types of coping](https://conservationhandbooks.com/dry-stone-walling-introduction/variations-in-walling/types-of-coping/),
  [Dry stone walling](https://www.designingbuildings.co.uk/wiki/Dry_stone_walling),
  [North York Moors specification](https://www.northyorkmoors.org.uk/__data/assets/pdf_file/0035/509696/SPECIFICATIONS-Drystone-walling.pdf))

## How they are drawn

- **Which top.** Within 8 m of the road edge, the film run in the csv (where two overlap, the shorter). Then the film
  note's own words ("grass on top", "concrete-capped"). Then shares by place (`rule`), with uprights kept rare off the
  Mountain. The build reports metres per kind and per basis: `stone_wall_tops_m`, `stone_wall_tops_basis_m`.
- **Stones.** Each coping stone is its own shape and wears one whole stone of the existing dry-stone texture, so the
  texture Chris likes is unchanged. Neighbours share a size and a lean that drift along the wall.
- **Made copings** (`flat`, `cap`, `saddle`) wear the pack's concrete (`wall_industrial`), darkened to mortar.
- **Body.** Leans in 8 cm per metre; masonry runs on without a jump; square ends. The height as surveyed is the height
  to the top of the stones.
- **Distance.** The stones are in the near level only. The far level is a plain flat-topped wall of the same height.
  A wall running off across a field is plain from 30 m beyond the road edge.
- **Not changed:** rendered, whitewashed and brick walls, the Mountain's white culvert walls, stone under ivy faces.

`enabled: false` puts every wall back as in 0.35.1.

## Measured (lap test build, 16 Dec 2026, not a numbered build, not exported)

- 23.4 km of bare stone wall beside the road: top from a film run 10.3 km, from a note 0.8 km, by rule 12.3 km
  (ESTIMATED kind). 51,771 coping stones. 15.9 km of wall running off into fields drawn plain.
- Walls over the whole lap against 0.35.1: near level 2.53 M triangles (2.29 M), far level 0.37 M (0.45 M), 893 near
  objects (822). Worst 180-degree view 1,273,703 triangles and 886 objects (budget 1.5 M and 1,200; 0.35.1 was
  1,274,643 and 911, with race-day life still on). No frame rate has been measured: that needs the game.
- Fixed after that build: pale blocks on the foot of some walls (Kate's, Sarah's Cottage). A face cut into five corners
  by the contact darkening was lit as if it lay flat (`normals.mesh_normals`). The fix reaches every mesh that mixes its
  own normals with such faces. Checked on two section builds; the next lap build is the first whole lap with it.
- Looked at in offline renders only, at 15 places, beside film frames of the same kinds of top.

## Open: walls the films show and the model lacks

About 2.1 km of the 14.5 km read has a hedge, a bank or nothing where a wall was seen; another 0.35 km is a white or
rendered wall, which keeps its own coping. The edge comes from `data/roadside_survey.csv`, so these need a second look
at the film before a row is changed. Some are only run ends. The largest, by metres lacking a wall: 12,950-13,045 R,
33,480-33,634 L, 58,545-58,872 R, 40,469-40,599 L, 9,240-9,329 R, 40,260-40,480 R, 56,200-56,299 R, 15,000-15,240 R,
35,146-35,307 L, 5,874-5,995 R, 41,591-41,640 L, 36,654-36,807 R, 41,200-41,344 L, 10,780-10,913 L.

## Adding to it

Add a row to `data/wall_tops.csv`: stations, side (L or R), `top` (a kind above), `paint` (`white` for painted stones),
confidence, film and time, and what was seen. A wrong top Chris spots in the game is one new row.

## T-140: three wall faults on the Mountain (20 Dec 2026, section builds and offline renders; no lap build, no game run)

Switch `scenery.wall_faults_t140` (block and each part on; `enabled: false` = as lap 0.40.23). Code:
`pipeline/wall_faults.py`, `pipeline/far_walls.py` (`mid_part`), hooks in `pipeline/scenery.py`. Tests:
`tests/test_t140_hedge_bodies.py`.

- **The black rectangle in the left bank at 44,301 (`peat_foot`).** MEASURED (section build, depth grid of the render):
  `Walls` / `moor_earth`, the foot-band peat scar of `data/moor_scars.csv` 44,170-44,342 L. A foot-band scar painted
  the whole foot band (the drain's side, about 0.6 m from the foot row to the toe row) and a share of the cut face
  above it, in the peat tint 0.24: a near-black parallelogram 0.85 m tall (z -0.29 to 0.56 m against the road) for
  170 m. SEEN 2023 onboard 928.6-930.2 s: a narrow dark peaty drain at the toe, grass on the face. Now the peat stands
  at most `max_m` (0.3 m) above the foot row, the turf face takes the rest, nothing is left on the cut face, and the
  tint is a wet dark brown (0.36, 0.31, 0.28). Measured after: z -0.29 to 0.01 m. ESTIMATED: max_m, tint.
- **The wall at 53,469 L, 33rd Milestone (`wall_shift`).** MEASURED: the mapped wall stood 11-14 m from the centre line
  at 53,400-53,480 and 14-19 m at 53,540-53,640, its foot 1.1-2.9 m up the rising ground, its top 2.6-4.8 m over the
  road. SEEN: 2023 onboard 1101.4-1105.4 s (the wall on the crest of a heather bank about 1 m high, 4-8 m behind the
  verge; the keep-right sign of 53,533 stands just in front of it), 2022 car film 2910.4-2912.0 s, 2025 360 film
  3342.8-3345.7 s. Each `wall_shift` entry moves a mapped wall's points on its side and stretch toward the road, to
  `to_off_m` plus `keep_k` of their excess (so the wall keeps its own wander), faded over `fade_m`, after the wall has
  marked the side (nothing else there changes); points past `reach_m` (a wall turning up the hill) stay. One entry:
  53,380-53,690 L, 9.0 m, keep 0.25, fade 40 m. Measured after: 9.2-11 m from the line at 53,420-53,600, foot
  0.6-1.5 m, top 2.1-3.0 m over the road. ESTIMATED: 9.0 m (within about 1.5 m), the ends.
- **Dark wall faces from 100-400 m ahead (`mid_walls`).** MEASURED: walls 30-150 m from the line (inside the far walls'
  band of T-138) showed their shaded face in dark slate, darkened again at the foot: Walls_007 on the skyline at
  44,810 L (61-149 m out), two lines at 41,500 (56-60 m out, 218 m from the eye), a segment at 55,000. Their faces now
  have the contact darkening lifted (up to `lift` 1.0) and the shading normal bent toward the sky (up to `bend` 0.35),
  eased in from 30 m (ramp ** 0.35); the far walls' bend starts from there at 150 m, so there is no step. Same objects,
  same triangles. Walls under 30 m from the line (every wall beside the car) are untouched. Renders: the lines at 41,500
  and 55,000 read mid-grey instead of black. ESTIMATED: every number.

Counts (section builds, scenery.obj): objects unchanged (41.2-41.7 km 79, 44.0-45.0 km 118, 53.1-53.7 km 111); `Walls`
triangles -0.9 % at 44 km (the scar's face cut gone) and +0.6 % at 53 km (the moved wall on steeper ground).
Left: the wall at 53,469 is still darker than the films' pale grey stone at that range (the wall texture, not its
place); the concrete shelter at 44,285 L reads as a pale box (objects lane).
