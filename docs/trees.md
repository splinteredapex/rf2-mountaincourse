# Roadside trees: what the course has, and how they are drawn

17 Dec 2026 (T-015). Chris, after driving 0.36.0: "Trackside trees, hedges, bushes, foliage etc need an upgrade (like we
did for stone walls)." Data: `data/tree_kinds.csv`. Code: `pipeline/tree_kinds.py` (kinds and forms), `pipeline/leafart.py`
(tree form v3 drawings), `pipeline/scenery.py` `Scenery._tree` and `_tree_kind_form`. Switches: `scenery.tree_kinds`
(`config/course.yaml`) and `settings.tree_form_v3` (`config/materials.yaml`), both on; keep them on together.
Every place and kind in the csv is SEEN; every number in the forms is ESTIMATED.

## What was wrong (0.36.0)

| Fault | Seen where | What the films show |
| --- | --- | --- |
| Tall bare grey stems, 6-8 m and more, under the crowns, beside most lowland roads | Chris's drive stills 17 Dec (`c005_010.jpg`, 2,571 m) and the offline render of 0.36.0 at the same place | Broadleaf trees in leaf to the bank or the ground; where a stem shows it is a dark, often ivy-clad column (2023 onboard 2,280-2,380 m, 9,000 m, 13,850 m) |
| Flat, layered, "pine-like" crowns | The same stills; the 0.36.0 crown atlas: each broadleaf crown a few big flat plates of leaves with sky between and a near-black heart | Billowing domes of many small clumps, lit yellow-green on top, with small holes |
| The second drawing of the ten common species was an old high-crowned tree, a third of the card bare stem | Crown atlas cells 22-31 | Such trees stand in parkland only (4,985 side-metres of 121,357 logged) |
| The canopy map's trees take their woodland crown base (28-40 % of the height) wherever they stand | `styles.SPECIES` `base`; a 22 m sycamore starts its leaves at 6.6 m | At a wood's edge by the road the leaves come down to the bank (wood_full: 21.5 side-km) |

## The kinds, by run and side

Read from the 2023 onboard's contact sheets (`work/video_2023/survey/sheets`, every sheet of the lowland lap, one in
three on the open Mountain; labels converted to true stations with `frames_true.csv`), both sides, within about 30 m of
the road edge: 1,057 runs, 121.4 side-km. Each row also gives species where they could be seen, ivy (yes / no /
unknown), undergrowth, where the leaves start, height, distance band, confidence, film time and what was seen.

| Kind | Side-metres | What it looks like | Best places to see it |
| --- | --- | --- | --- |
| `none` | 43,680 | No tree within about 30 m (villages, fields, the open Mountain) | Mountain 43-55 km; Kirk Michael 22.8-23.7 km |
| `wood_full` | 21,485 | Broadleaf wood or belt in leaf to the bank; stems hidden | 2,420-2,602 both sides; Glen Helen 13,229-14,106; 28,680 L |
| `hedgerow` | 17,179 | Trees standing in a hedge, bank or wall line, field or sky between, crowns from 2-4 m | 29,040-29,240 L; Brandish to Hillberry 55.8-57.5 km |
| `garden` | 15,689 | Village trees: copper beech, cypress, cordyline, monkey puzzle | Union Mills 4,165-4,360; Crosby 5,693-6,326 L; Signpost to the finish |
| `tunnel` | 11,341 | Tall trees whose crowns meet over the road; ivy-clad stems, undergrowth | Quarter Bridge to Braddan 2,069-2,420 L; Greeba 8,963-9,130; Governor's 59.6-60.1 km |
| `scrub` | 5,385 | Wind-bent hawthorn, willow and gorse, 2-5 m | 16.3-17.1 km; Hillberry to Cronk-ny-Mona |
| `parkland` | 4,985 | High-crowned trees with clear stems over grass or behind a wall | Bishopscourt 25,100-25,320 L; Sulby Straight 31,160-31,470 (avenue) |
| `conifer` | 1,613 | Conifer belt or plantation | Glen Helen 14,340-14,617 L; 10,613-10,740 L (cypress belt) |

Caveats: crown height and tree height are by eye from contact-sheet frames (about +-2 m), and two of the four readers
filled them with one figure per kind; species are named only where they could be told at that size. Rows with
confidence `low` are the ones to check against a second film.

## How each kind is drawn

Within `reach_m` (35 m) of the road edge a tree takes its run's kind (`tree_kinds.FORMS`):

| Kind | Leaves start | Drawing | Stem value | Ivy (row unknown) | Species |
| --- | --- | --- | --- | --- | --- |
| `wood_full` | 0.6-1.6 m | woodland-edge (v3 second) | 0.55 | 0.5 | no conifer |
| `tunnel` | 2.8-4.2 m (lifted over the road as before) | full | 0.60 | 0.6 | no conifer |
| `hedgerow` | 1.6-3.0 m | woodland-edge | 0.75 | 0.5 | no conifer |
| `parkland` | the species' crown base (clear stems) | full | 0.85 | 0.25 | no conifer |
| `garden` | 1.0-2.4 m | woodland-edge | 0.85 | 0.15 | as placed |
| `conifer` | the species' | as before | 0.60 | 0 | a conifer |
| `scrub` | 0.3-1.0 m | woodland-edge | 0.75 | 0.1 | hawthorn, elder, willow, rowan |
| `none` | the canopy map's trees within 8 m of the edge are not drawn (rows of high or medium confidence) | | | | |

A row's ivy `yes` or `no` gives 0.85 or 0.1; 60 % of the trees take a species the row names. Beyond `reach_m`, or where
no row covers the tree, the RULE (ESTIMATED): a tree in a block of canopy is a wood tree (the woodland-edge drawing,
stem 0.6, leaves from 1.0-2.5 m) and, more than 40 m beyond the edge, leaves from 2.5-4.5 m with two crown cards at right
angles and two leaf clusters (it is seen through and over the roadside trees); any other tree is drawn as before with a
stem of 0.85.

**Undergrowth** (`under_within_m`, 14 m): a `wood_full` or `tunnel` tree within 14 m of the edge (row undergrowth not
`no`) stands in one card of its own woodland-edge drawing, 2.2-3.8 m tall and no higher than 1.5 m over its crown base,
along the road, shaded 0.75 at the foot. A tree lifted over the road keeps its skirts and they stand on the ground. This
is the leafy screen the films show to the wall at 2,300-2,600 m and 13,300-14,100 m; it is part of the tree, not a hedge.

**Thinning** (`thin`): inside a block of canopy and more than 12 m beyond the edge, the canopy map's trees are kept at
least 9 m apart, tallest first, and drawn 1.1 x wider. 0.36.0 drew one tree in every 7.5 m square there, crowns four or
five deep, most of the cut-out fill on screen, and none of it seen past the first row. The roadside trees are not thinned.

**Species that stand out** (`tree_kinds.STRONG`: copper beech, cordyline, cherry, Monterey cypress): drawn only where a
film row on that side names them, and at most one per `strong_per_m` (200 m) of that run; a tree the placer made one
anywhere else becomes a common broadleaf. A row's "broadleaf" counts as one of its names and keeps the placer's tree, so
"broadleaf;copper beech" no longer makes copper half the trees. 69 runs (8.0 side-km) name such a species (copper beech
38, cordyline 28, Monterey cypress 4, cherry 3); 77 runs mix "broadleaf" with a named species. Before the review a copper
beech was every fifth tree near the road at Union Mills (4,165-4,360 m, both sides); the 2023 onboard shows one at about
4,120 m R and one far off on the left at about 4,280 m.

**Conifer runs with broadleaf in front**: 8 of the 23 conifer runs say the conifers stand back or name broadleaf too
(8,733 R; 13,757 R; 14,506 L; 14,617 R; 22,380 L; 32,160 L; 39,344 L; 58,251 L). Their trees within 12 m of the edge
are drawn as `wood_full` broadleaf, and behind that the placer's own trees stay; before the review every tree in them was
turned into spruce or fir, the tall dark columns at Glen Helen 13,850 m R.

**Tree form v3** (`leafart.V3`): every broadleaf crown is drawn with more, smaller and rounder leaf masses (mass x 0.78,
height-to-width + 0.14, spacing 0.47 of their radii), 0.7 x the holes, and the heart and underside shaded 0.72 x as dark.
The second drawing of oak, ash, sycamore, beech, lime, hawthorn and birch is the woodland-edge tree: leaves from the
card's foot to its top, a broad foot, a low fork (0.3 x), the lowest masses small. `data/atlas_trim.json` is re-measured
from the new atlas (`tools/atlas_trim.py`).

The stem's value is vertex colour on the bark (its families draw vertex colour in the game), the same path the ivy uses.
Each tree draws from its own generator: one draw from the shared one per tree, so a species the kind changes does not
move the trees after it. With `tree_kinds.enabled: false` every tree is drawn as in 0.36.0; with
`tree_form_v3: false` the drawings are 0.36.0's.

## Measured

17 Dec 2026, section builds of 600 m round each place (1.4 km at Braddan, 1.0 km at Glen Helen), each built twice from
the same code: `tree_kinds.enabled: false` (before; the same as 0.36.0's trees, checked at 2,250 m: 11.20 against the
0.36.0 lap's 11.14) and on. Cut-out fill from `tools/alpha_cost.py`: leaf-card area in screens (one screen = 1920 x 1080
pixels), the rig's three screens, no occlusion, so it is an upper bound on what the GPU shades. Film frames, renders and
side-by-sides are in `work/trees_t015/` (not in git): `sheets/s_<station>.jpg` (2023 onboard | before | after, then
both triples).

| Station | Place | Main kinds (film) | Before | After | Change |
| --- | --- | --- | --- | --- | --- |
| 2,250 | Braddan, Quarter Bridge Rd | tunnel L; tunnel, wood_full R | 11.20 | 11.04 | -1 % |
| 2,571 | Braddan bridge | wood_full, parkland both | 11.05 | 9.72 | -12 % |
| 4,300 | Union Mills | garden, tunnel both | 6.83 | 4.75 | -30 % |
| 7,300 | Crosby | tunnel, wood_full L; none R | 3.54 | 4.07 | +15 % |
| 9,000 | Greeba | tunnel, garden, hedgerow | 9.30 | 8.87 | -5 % |
| 12,700 | Ballaspur | hedgerow, parkland L; tunnel, wood_full R | 8.89 | 6.02 | -32 % |
| 13,850 | Glen Helen | wood_full L; wood_full, tunnel, conifer R | 22.92 | 13.87 | -39 % |
| 15,900 | Creg Willey's | hedgerow, scrub, tunnel | 8.16 | 8.47 | +4 % |
| 28,800 | Ballaugh approach | tunnel, wood_full, garden | 8.58 | 7.91 | -8 % |
| 33,700 | Sulby | parkland, tunnel L; tunnel, wood_full R | 11.93 | 11.03 | -8 % |
| 36,300 | Milntown | hedgerow, tunnel L; tunnel, wood_full R | 4.98 | 5.39 | +8 % |
| 59,850 | Governor's | tunnel, wood_full, hedgerow, garden | 27.40 | 21.31 | -22 % |

The three rises (Crosby, Creg Willey's, Milntown) are where 0.36.0 drew bare stems under high crowns beside a wood or
tunnel and the films show leaves to the bank: the leaves are now where the film has them. The numbers are after the
coordinator's review of 17 Dec (thinning from 12 m, back trees from 40 m, broadleaf in front of mixed conifer runs);
before it Glen Helen was 11.59 and Braddan 9.57, with darker, streakier woods. The Governor's renders look away from the
film's view (an offline-render camera fault at the dip, not the trees), so that sheet shows fill but not likeness. The 0.36.0 lap gives 21.50 at 13,850 m and 11.14 at 2,250 m (`alpha_cost.py
out/backup/build_lap_v0.36.0`). Most of the saving is the thinning of the canopy map's trees in the woods behind the first
row; trees within 12 m of the edge are not thinned.

Triangles (`tools/view_budget.py --step 25`, a 0.3-4.6 km section built both ways, which holds the lap's worst view):
worst 180-degree view 1,067,408 before (2,150 m) and 910,495 after (2,100 m), -156,913; the section's whole build
1,868,514 before and 1,575,984 after (-16 %); objects in the busiest view 683 and 666. The 0.36.0 lap's worst view is
1,410,714 at 2,250 m (with the far layers a section does not have), so the lap's worst is ESTIMATED at about 1.25 M,
under the 1.35 M mark. To confirm on the next lap build.

Not measured here: frame rate in the game (an fps run on the gaming PC), and the lap as a whole.

Flashing (T-038), what was checked: coplanar crown cards are ruled out (0.36.0 Braddan section, 91,712 leaf faces of
Trees and TreesNear: one overlapping coplanar pair within 0.02 m). The diagonal streaks over crown cards in the offline
renders are the dapple hulls' shadows (TreeDapple, cast as Texture, groups 14): they go at `--shadows low`, which drops
TreeDapple, and stay at medium. (An earlier test with `--hide TreeDapple` proved nothing: `render_offline.py --hide`
filters drawn objects only, not shadow-only hulls.) The hull's leaf-gap texture is mapped from above, so on the hull's
steep sides it runs into streaks, and those fall on every crown card in its shadow. If the game's shadow maps do the
same, a sun-driven shimmer on the crowns as the car moves is a candidate for the flashing; to check in the game by
setting shadows to Low at a place that flashes. Other untested candidates: TreesNear switching at 350 m, the bark's
draw limit at 600 m.

## Adding to it

Add or change a row in `data/tree_kinds.csv`: stations, side, kind, what was seen, film and time. A wrong tree Chris
spots in the game is one row.

## Round 2 (T-057, 18 Dec 2026)

From the review of 0.37.0 (section 3.1, plan items 9 and 10).

**Conifer form** (`scenery.conifer_form` in `config/course.yaml`, on; `false` = the 0.37.0 cones, cards and atlas). SEEN in
the 0.37.0 renders: the cone conifers drew as slim, near-black columns (about 1:5 to 1:8 width to height), where the films
show broad Leyland cypress and shelter-belt conifers (2022 car film 197.9 s at Braddan; 2023 1265.9 s, the tall dark garden
conifer behind the scoreboard wall at 60,640 R). Now:

- crown cards of cone species wider by `width_k` (Leyland cypress 1.25, spruce and Douglas fir 1.1, larch 1.0), and two
  cards at right angles instead of three at 60 degrees (pays for the width);
- the near trees' lower-corner shade no darker than `shade_lo` 0.86 (was 0.70);
- in the crown atlas (`pipeline/leafart.py`, set by `textures.py`), the clipped cypress drawn at 0.82 of the cone's
  half-width (0.62 before), every cone's palette x1.15.

ESTIMATED: every number. Drawn width of a Leyland cypress about 1:2.3 of its height (was about 1:5).

**Cost** (`tools/alpha_cost.py`, section builds 2.10-2.75 and 13.30-14.10 km, the same code with the switch off and on):

| Station | Leaf area off | on | Triangles off / on |
| --- | --- | --- | --- |
| 2,250 | 11.534 | 11.535 | 185,038 / 185,006 |
| 2,500 | 9.752 | 9.752 | 128,030 / 128,006 |
| 2,590 | 5.967 | 5.960 | 127,212 / 127,188 |
| 13,500 | 13.806 | 13.806 | 253,236 / 253,068 |
| 13,850 | 12.191 | 12.139 | 147,468 / 147,348 |
| 14,000 | 8.068 | 8.065 | 121,092 / 121,004 |

2,250 is +0.001 screen (0.01 %, within the tool's rounding); the first try (widths 1.35 / 1.2) was +0.003 to +0.021 and
was cut back. Triangles fall everywhere (one card fewer per cone).

**Rows checked against the films** (`data/tree_kinds.csv`):

- 40,800 L: the rows are right (hedge bank, conifer plantation beyond 30 m; 2023 853-854 s, and the 40,840 frame shows the
  dark plantation behind the field). The columns were the form, not the kind.
- 60,630 R: right (2023 1265.9 s, a tall broad dark cypress behind the scoreboard wall).
- Ballacraine approach, left: 12,110-12,218 `tunnel` split into `tunnel` to 12,185 and `none` 12,185-12,218 (low stone wall
  with a grass top, open field beyond; 2023 246.34-246.99 s, 2022 754.2 s). SEEN.

Renders beside the films: `work/trees2_t057/final_t057.jpg` (not committed). The crown atlas was built for one section only
(`textures.py <section> --only veg_crowns`); the lap's atlas changes at the next texture build.

**The card box, T-060 (18 Dec).** T-057 widened the cypress drawing but `data/atlas_trim.json` kept the 0.62 drawing's box
(veg_crowns cell 13: x 0.208-0.755 of the cell, and its corner cuts held 4,145 of the drawing's texels), so 0.38.0's
Leyland cypress cards were cut to flat vertical sides (review-v0.38.0 finding 3; the build only printed a WARNING). Renewed
with `python tools/atlas_trim.py --draw` (it now draws the atlases with the build's settings, no texture build needed):
cell 13 is x 0.121-0.850; every other cell of both atlases is unchanged (checked against the 0.38.0 section atlas, equal
to the DDS measure). The 0.62 drawing (`conifer_form: false`) lies inside the new box too. Guards: `textures.py` now
**stops** when a drawing reaches outside its box or into a corner cut, and `tests/test_t060_conifer_box.py` draws the
cone cells with the switch on and off against the file. COMPUTED. Picture: `work/conifers_t060/cell13_cards.png`.

**Leaf fill at 13,850 (T-060).** The rise 12.96 -> 14.12 screens from 0.37.0 to 0.38.0 is **not** the conifer form:
section build 13.0-14.5 km, the switch off 11.859, on 11.844 (on 13,500 14.936 / 14.933); in the lap, the cone crowns in
that view fell 0.33 -> 0.28 screens. The rise is in broadleaf crowns and clusters (beech +0.91, oak +0.75), and about 80 %
of the 0.38.0 view's leaf area comes from trees at positions that do not exist in 0.37.0: the lap's tree set was
re-drawn. The canopy squares' tie-break noise and the thinning draw from the scenery's shared random stream
(`scenery.py`, "one tree at its highest point"), so a change anywhere earlier in the lap moves the woods downstream
(13,500 fell 15.87 -> 14.76 in the same build). Section builds do not reproduce the lap's trees for the same reason.
The renewed box costs +0.001 screen at 13,850. Existing levers, section 13,850 / 13,500 (base 11.845 / 14.934):
`tree_kinds.back_from_m` 30 -0.15 / -0.06; `fill_rate.deep_clusters` 30 m -0.17 / -0.03; `fill_rate.deep_crowns` 30 m
-0.41 / -0.10; all three -0.59 / -0.14. None is turned on: they do not reach the -1.17 and thin the woods; the rest of the
fill there is roadside crowns 50-200 m ahead (inner ring).

## Stable woods (T-065, 18 Dec 2026)

**The fault.** Up to 0.39.1 every tree's size, turn, limbs and crown (`scenery._tree`), its shadow hull (`_tree_hull`),
every shrub clump (`_clump`) and the canopy squares' tie-break noise (`_canopy`, the 0.2 m that picks a square's
highest point, so where its tree stands) drew from the scenery's one shared random stream, `Scenery.rng`, in the order
the build called them. The trees the film survey and the hedges plant before the canopy, and the canopy's own trees in
raster order, all moved that stream on, so a change anywhere re-drew the woods everywhere after it. Other plants had
their own streams but still in call order: verge tufts (`_tufts`: one stream for the whole lap, both sides, then the wall
feet), hedge and wall tufts (`hedgerow.place`: one stream through every edge in the edge log), roadside gorse and heather
and mapped scrub (`_shrubs`), and the woodland understorey and saplings (`dressing.woodland`). Two more lap-wide
couplings: the thinning took equal heights in an order that changed with the whole list's length (`np.argsort`
quicksort), and `max_trees` cut the single trees wherever the 40,000th fell (79.2 m in 0.39.1), so a tree added anywhere
moved that line everywhere.

MEASURED (`tools/plant_diff.py`, the 0.39.0 and 0.39.1 lap backups, plants within 150 m of the place): 0.39.1 changed
only the road at 59.5-59.9 km, yet 87 % of the stems at 2,250 m (162 of 1,274 stayed) and 70 % at 13,850 m (358 of
1,198) moved, and nearly all the tree vertices changed (same: 3 % and 21 %); 0.38.0 -> 0.39.0, 2 % and 3 % of the stems
stayed. Tufts: 0.1 % of the vertices the same at both places.

**Now** (`scenery.stable_woods` in `config/course.yaml`, on): every one of those decisions takes its numbers from a
generator seeded by its place, a sha1 hash (`styles.rng_for`, or its vectorised twin `styles.place_uniform` for grids)
of the kind of decision and:

| Decision | Seeded by |
| --- | --- |
| a tree's size, turn, lean, limbs, crown, lift over the road, understorey card | the tree's place to 0.1 m (`Scenery._prng("tree", x, y)`) |
| its shadow hull | the tree's place (`"tree_hull"`) |
| a shrub clump (gorse, heather, bracken; moor look) | the clump's place (`"clump"`) |
| a canopy square's highest point | a noise fixed per cell of the canopy raster (its own seed over the raster's grid) |
| which trees a wood's thinning keeps | tallest first, equal heights in raster order (a stable sort) |
| how far out the single trees go | `trees_reach_m` (79.2 m from the edge, 0.39.1's cut) in place of the `max_trees` count; lap and section alike |
| roadside gorse and heather | the station's row number and side (`Scenery.row_keys`) |
| mapped scrub gorse | a grid fixed to the map (11 m), each point shifted by its own place |
| verge tufts | the station's row number and side (group, count, each tuft's place and cards), each wall's two ends (wall feet) |
| hedge, bank and wall tufts | each edge's kind, material, length and two ends |
| woodland understorey, saplings and edge scrub | the station's row number and side |

The draws the trees already made by place (species, kind form, near-tree stems, ivy, the dapple ring) are unchanged.
A place-seeded tree still moves when its own inputs change: the canopy data, the road edge near it, a survey row, an
open run, the films' clear verges, a building. That is meant. The per-station plants go by the row's number along the
lap (station / row spacing), not its place: a road change that alters the lap's length respaces every row by a few
centimetres, which would have re-drawn them lap-wide; by number they keep their numbers and slide with their row. The
hedge and wall tufts go by their edge's two ends, so the edges that follow the road line (survey walls and hedges) are
re-drawn when a length change moves them; the trees (from the canopy raster) are not. 0.38.0 -> 0.39.0 -> 0.39.1 kept
every station point (the reroutes keep their stations).

**Once.** Switching it on re-draws the lap's plants once: new places within each canopy square, new sizes and turns,
new tufts, by the same rules and densities. After that they hold still. `false` restores the shared stream and the
`max_trees` cut exactly as up to 0.39.1. Not tuned here: leaf area after the reshuffle is for the fps run (T-002).

**Left on their own streams** (not the shared one; each moves only when its own feature's inputs change, never because
of another feature): the Mountain's moor cover (`_moor_cover`, `_moor_cover_v2`, `_moor_patches`, `_moor_fringe`: one
stream per feature, a Poisson count over the whole moor, so a change to the moor's own stretch re-draws all of it; none
changed 0.39.0 -> 0.39.1), hedge-bank growth, garden shrubs, the survey's trees, hedge emergents, rough sward and far
crown cards (all already seeded by their own hedge, wall, run or place).

**Check:** `python tools/plant_diff.py <build A> <build B> [--sections s01,s03] --near 2250,13850` (stems that stand
within 5 cm, and the share of plant vertices both builds share, per kind). Tests: `tests/test_t065_stable_woods.py`.

**Measured** (section builds with the lap's 79.2 m reach, `tools/alpha_cost.py`, leaf area in screens; switch off -> on,
the same code; `work/stable_woods_t065/`):

| Station | off (0.39.1 draw) | on (the one re-draw) | other re-draws, off / on |
| --- | --- | --- | --- |
| 2,000 | 10.24 | 10.88 | |
| 2,250 | 10.37 | 10.80 | |
| 13,500 | 14.96 | 15.19 | 13.26, 13.12 / 15.05, 13.48 |
| 13,850 | 11.98 | 13.18 | 12.85, 13.34 / 13.27, 13.01 |

The random draw alone swings the leaf area at 13,500 by about 2 screens and at 13,850 by about 1.4 (three draws of each
kind, the same rules): the size of the moves between 0.37.0, 0.38.0 and 0.39.0. No sign that place seeding draws denser
woods than the shared stream did (means of three: off 13.78 / 12.72, on 14.57 / 13.15 at 13,500 / 13,850; within the
spread). Not tuned: fill tuning waits for the fps run (T-002), now on woods that hold still. Lap figures: the next lap
build. With the switch on a section build draws the lap's trees (the same raster, places and reach), so a section's
leaf area should now predict the lap's away from the section's ends (ESTIMATED until a lap build is compared).
Build time: section 13.0-14.5 km 66 s off, 66 s on.

## Round 3: crowns read as interlocking slats (T-074, 18 Dec 2026)

Chris, drive of 0.39.1: "Trees look like interlocking slats now." He did not say it of 0.36.0. Switch:
`scenery.crown_open` in `config/course.yaml` (on; `enabled: false` = the 0.39.1 crowns: drawings, normals, hue and
`data/atlas_trim.json`). Work files (private): `work/trees_r3_t074/`.

**What the evidence shows.**

| Cause tested | Evidence | Verdict |
| --- | --- | --- |
| Near-solid crown drawings: each card a board of leaves, so the line where crossed cards meet shows | MEASURED, crown atlas (DDS) of each lap: broadleaf drawings fill 0.82-0.90 of their own outline (convex hull, alpha >= 191) in 0.39.1, 0.65-0.80 in 0.36.0 (mean of all cells 0.78 against 0.68) | Supported |
| Drawings cut straight by their cell | MEASURED: 14 of 32 crown cells of 0.39.1 have leaves on the cell's cut line; hawthorn's woodland-edge drawing (cell 27, the `wood_full` runs at 12,660-12,811 R) on 341 of 1,024 rows at its right side, sycamore's on 139 at its left. SEEN: straight vertical leaf edges against the sky, Braddan 2,288 m R offline render of 0.39.1-style crowns; vertical lines in the crowns of the still at 12,717 m R | Supported |
| Each card lit as one flat plane, so two crossed cards differ in tone along their common line | SEEN in the stills: straight vertical steps in tone across crowns (2,287 m R `c005_009`, 12,717 m R `c012_029`, 13,870 m R `c013_013`). COMPUTED: with `card_round` 0.45 the normals of two cards crossing at 90 degrees, at their common line, are 64 degrees apart | Supported by the stills; NOT shown by the offline renderer (below) |
| Per-card hue (form v2 `hue_card`) since the game draws vertex colour (0.37.0) | A tone step at the same lines; 0.36.0 drew no vertex colour (docs/pbr-materials.md) | Plausible, not separable in the stills |
| Straight-edged shadows of the shadow hulls on crown cards | SEEN offline: diagonal and polygonal dark wedges on crowns at 13,850 m; the diagonal streaks go at `--shadows low` (TreeDapple dropped), the wedges stay | Contributes; not changed here (T-038) |
| Mip-mapping, shadow-casting cards, too few cards | Crowns cast no shadow (no ShadowCaster on Trees in the .scn); mips not modelled offline | Not tested |

The offline renderer does show the slats (0.39.1 lap at 13,866 m R, `r391_13866.png`): straight vertical edges, pale flat
sheets, polygonal shadow wedges. It does not show the normals' part: renders with `card_round` 1.2 and 4 differ by 1.5
grey levels on average, and `--cull-cards` (new: back faces of the leaf cards culled, as the game does) changes little.
Blender lights the cards with its own sun and sky, not the game's IBL and translucency, so judge the lighting in the game.

**Now** (ESTIMATED: every number):

- Crown atlas (`pipeline/leafart.py` `OPEN`, set by `textures.leaf_settings`): the v3 gap x `gap` 4 (at most 0.6), the dark
  fill behind the masses at `interior` 0.25 of its density, so the holes go through the card and the crossed cards behind
  fill them; a mass near the cell's edge drawn smaller (its leaves' reach, 1.25 x 1.34 of its radius, inside `border`) and
  any leaf with a texel within `border` (0.03 of the cell) of the cell's edge left out whole (`leafart.leaf_border`).
  MEASURED on the lap-scale atlas (1,024 px cells, eight cells): fill in the outline 0.867 -> 0.796, texels on the cut
  lines 1,337 -> 0. Cones, pines and the clusters are not changed.
- Cards (`pipeline/trees.py` `CROWN_ROUND`, `CROWN_HUE`, set by `pipeline/scenery.py`): the crown cards' and the
  undergrowth cards' normals turned `card_round` 3 toward "out of the crown and up" (22 degrees apart where two cards
  cross, 64 before); every card of a crown takes the tree's own tint (`card_hue: false`; the per-card draw is still made, so
  nothing else on the tree moves).
- Trim: the open drawings have their own boxes and corner cuts, `data/atlas_trim_open.json` (`crown_open.trim_file`;
  `tools/atlas_trim.py --draw` writes the file the config's switch points at; the texture build checks that file).

**Cost** (section builds with the same code, switch off -> on; `tools/alpha_cost.py`, screens):

| Station | Section | Leaf area off | on | Triangles off / on |
| --- | --- | --- | --- | --- |
| 2,000 | 1.60-2.80 km | 10.904 | 10.384 | 223,766 / 223,750 |
| 2,250 | 1.60-2.80 km | 10.574 | 10.076 | 207,888 / 207,872 |
| 13,500 | 13.20-14.10 km | 15.323 | 14.590 | 235,710 / 235,710 |
| 13,850 | 13.20-14.10 km | 12.786 | 12.261 | 118,376 / 118,376 |

Down 4-5 % (the open drawings' boxes are tighter). The section figures are not the lap's: 0.39.1 predates stable woods.

**To check in the game:** crowns at Braddan (2,250-2,600 m both sides), Ballaspur (12,600-12,800 m R) and Glen Helen
(13,500-13,900 m R): no straight vertical steps in tone or straight-cut leaf edges, light coming through the crowns. If
slats remain, set Shadows to Low at Glen Helen: if they mostly go, the shadow hulls are the rest of it (T-038).
