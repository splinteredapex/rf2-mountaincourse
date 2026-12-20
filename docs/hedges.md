# Hedges and shrubbery: what the course has, what was wrong, how they are drawn

18 Dec 2026 (T-014). Chris, after driving 0.36.0: "Trackside trees, hedges, bushes, foliage etc need an upgrade (like we
did for stone walls)." Trees were done first (`trees.md`); hedges are the most common edge on the lap (about 45 km with
hedge banks). Code: `pipeline/scenery.py` (`_wall`, `_hedge_lumps`, `hedge_billow`, `hedges_v2_part`),
`pipeline/hedgeart.py` (`mass_light`), `pipeline/texgen.py` (`hedge_mass`). Switches: `scenery.hedges_v2`
(`config/course.yaml`) and `texture_budget.items.hedge_face_v3` (`config/materials.yaml`), both on.
Older hedge work this builds on: `scenery.md` "Near-field hedgerow foliage", "Manx banks in place of hedge shells",
"Clipped hedges stay clipped", "Edge faces v2", "Bank faces 0.36" (hedge_depth).

## What was wrong (0.36.0, written before any change)

Renders of the 0.36.0 lap backup (`tools/render_offline.py out/backup/build_lap_v0.36.0 <station> --triple`) beside the
2023 onboard and the 2022 car film at the same stations (`tools/film_survey.py frame ... --grab`), ten places chosen
from the survey (`data/roadside_survey.csv`) to cover the kinds of hedge. Sheets: `work/hedges_t014/look_<station>.jpg`
(private, not in git).

| Station | Place, kind (survey row) | Film (SEEN) | 0.36.0 render |
| --- | --- | --- | --- |
| 200 R | Glencrutchery Rd, clipped privet at the pavement (205-258 R, 2023 18.1 s) | dense dark hedge, level top, lumpy face, square end at the drive | a 2.6 m "loaf": the end a 1.4 m ramp down to 30 % of the height; face an even yellow-olive speckle |
| 3,150 | 2nd Milestone, hawthorn and bramble hedgerow, trees (3,032-3,397, 90.6 s) | continuous tall hedges, lit masses over dark hollows, crowns of hawthorn and hazel on top | short separate lumps with smooth rounded tops and tapered ends; even lime face |
| 5,150 | Ballahutchin, clipped hedge on bank L, overgrown shrubs R (5,115-5,303 L, 128.5 s) | L: long clipped hedge, lumpy face, slightly billowing top; R: loose, deep, sunlit growth with blossom and dark gaps | L: a planed flat wall; R: one flat vertical lime face with sprigs stuck on |
| 16,680 | Cronk y Voddy, grass and hedge on low bank (16,676-16,768 L, 356.5 s) | long-grass banks, continuous | low bank with separate bright plant cards spaced along it |
| 18,470 | Handley's, tall hawthorn on verge R (18,480-18,561 L; 387.4 s; car 1092.5 s) | 2.5-3 m hawthorn, top a row of bush crowns 2-6 m wide against the sky | a long even hedge with a smooth top line |
| 19,230 | Barregarrow, tall hedge on bank with fuchsia and ash (19,234-19,347 L, 402.3 s) | dense hedge and trees L, tall grass and gorse bank R | L: a lime blob beside a wall; R: dark hedge body with spaced cards |
| 22,590 | Kirk Michael, garden shrubs (22,605-22,639 R, 471.4 s) | rounded garden shrubs, low clipped hedges, flowering escallonia | low dark hedge pieces and flat cards |
| 32,600 | Kerrowmoar, overgrown hedge with trees (32,596-32,751 L, 660.1 s) | deep dark masses with sun patches, ragged top | right kinds and heights; face one plane, top a smooth slope, lit face lime |
| 34,450 | Ginger Hall, tall dense hawthorn and ivy hedge bank (34,430-34,606 R, 696.6 s) | tall continuous dark hedge into trees | low flat hedge top, plant cards on its face |
| 56,300 | Brandish, overgrown hedge bank with bracken and gorse (56,245-56,599 R, 1162.7 s) | a continuous mass of long grass, bracken and gorse | separate large plant cards (stickers) over a pale grass band; a green mound L |

The faults, worst first:

1. **The face of an uncut hedge is one plane of even light** (3,150, 5,150 R, 32,600, 34,450). Measured on the sunlit
   faces (sRGB luminance p10/p50/p90): 2023 onboard 54/93/124 at 5,150 R and 33/87/152 at 3,150 R; render 58/73/95 and
   43/62/92. The mean colour is not the fault (the film's sunlit hedges are as yellow-green, hue 61-65, as the renders,
   76-79). The fault is where the light and shade sit: the face map (`leafart.hedge_mass`) varies at the leaf scale
   (2-8 cm), which the mips average away beyond about 10 m; its 4 m tile measured p90-p10 = 39 of 255 at 12.5 cm a texel.
   The geometry's own lumps (`hedge_depth`, 2.4 and 1.2 m, 0.18 m in) fall between the 2 m points a survey hedge is
   drawn on, so they do not show either.
2. **The top of an uncut hedge is a smooth line** (3,150, 18,470, 32,600, 34,450): the top wanders over 9-18 m and
   3-5.5 m with rare dips and bursts; the films show a row of bush crowns 2-6 m wide, 0.3-0.8 m proud of the dips.
3. **Clipped hedges end in a ramp** (200 R): every hedge end tapers over 1.4 m to 30 % of its height and 45 % of its
   width, so a clipped garden hedge reads as a loaf. The films show a cut face at drives and gates.
4. **Plants as stickers on banks and Manx hedge banks** (16,680, 56,300, 19,230 R, 34,450 R): bracken, gorse, grass and
   foxglove cards stand singly, spaced along the bank, large and bright; the films show a continuous mass. NOT DONE in
   this pass (see "What is left").
5. **Heights**: some tall farm hedges are drawn lower than the films (Handley's 18,470 R, 2.5-3 m in the car film), set
   by `manx_banks.classes` (high 1.8 m) from the 13 Dec capture review. NOT CHANGED: needs a per-run height read
   (`data/edge_heights_film.csv`), not a class change.
6. **Garden shrubbery** (22,590): no rounded garden shrubs, flowering escallonia or fuchsia. NOT DONE.

What is right and stays: the kinds of edge per run and side (the survey), clipped against uncut, hedge against hedge
bank, the colour of the face on average, the near-field plants on uncut hedges at close range (Handley's), the trees.

## What changed (T-014, on in the next build)

Faults 1 to 3, by rule over the whole lap, on the faces already drawn: vertex positions, vertex colour and the face
map. No new face, no new object, no alpha (the `hedge_edge` fringe follows the top it is drawn on, same size).

| Part | Switch | What it does | SEEN / ESTIMATED |
| --- | --- | --- | --- |
| Billowing tops | `scenery.hedges_v2.billow` | The top of every uncut hedge (survey style not `c`) is a row of bush crowns 2.5-5.5 m apart, each up to 0.36 (ragged, overgrown, tall) or 0.26 (the rest) of the hedge's height proud of the dips; the mean stays the class height. Runs under 8 m keep their top. At Handley's the tops now move 0.37-0.63 m, mean crown-to-dip 0.49 m over 1,095 m of hedge in the section | SEEN Handley's 18,470 R, 3,150, Kerrowmoar 32,600. Sizes ESTIMATED |
| Deeper lumps | `scenery.hedges_v2.depth` | `hedge_depth`'s lumps on uncut hedges (survey style not `c`) 4.6 and 2.3 m apart (from 2.4 and 1.2: the old ones fell between the 2 m points a survey hedge is drawn on), pushed in up to 0.5 m (never more than half the half-width, never out toward the road), hollows darker (0.42) and masses lighter (0.14). Clipped hedges, tall ones too, keep `hedge_depth` | ESTIMATED |
| Square clipped ends | `scenery.hedges_v2.clipped_ends` | A hedge the film calls clipped (also a tall one the rules loosen on top) ends at 92 % of its height and its full width (a narrowing end showed as a dark facet), not in a 1.4 m ramp to 30 % | SEEN 200 R (2023 18.0 s), 5,150 L (128.5 s). ESTIMATED |
| Face light in masses | `texture_budget.items.hedge_face_v3` (`config/materials.yaml`) | `hedgeart.mass_light`: masses 0.45-1.8 m across lit from above, undersides and deep hollows darker, over the same leaves. The map's light and shade at 12.5 cm a texel (what the game shows at 10-20 m) p90-p10 39 -> 48 of 255; at 3 cm 51 -> 65. Same sizes, +0 MB | Film p10/50/90 above. Every level ESTIMATED |

| Leaf tint | `scenery.hedges_v2.tint` | Review of 0.37.0 (5.3 item 3): with vertex colour on in the game the hedge at 16,854 L read olive with a bright yellow mottle where the 2023 film (359.3 s) shows a greener bank. `manx_banks.leaf_tint` 0.9/0.84/0.78 (red over green 1.07, set while vertex colour was unseen) is replaced by 0.84/0.86/0.80 (same brightness, red under green), and the leaf drift's yellow end capped at 0.02 (was 0.05). Hedge vertex colour at Cronk y Voddy, median r/g 1.00 -> 0.99, mean 0.80/0.80/0.73 -> 0.80/0.81/0.73; render greener (`work/hedges_t014/on/r_16854.png` against `work/review_v0.37.0/vc_16854.png`) | ESTIMATED. Vertex colour only |

Switching off: `hedges_v2.enabled: false` (or one part's `enabled: false`) draws the hedges of 0.37.0;
`hedge_face_v3: {on: false}` gives the 0.37.0 maps.

**What depends on vertex colour** (0.37.0 writes AlbedoMultiply): the darker hollows and lighter masses of `depth`
(`hollow_dark`, `lit`) and the leaf `tint`. The billow, the inset of the lumps, the square ends and
the face map are geometry and texture and show either way.

## Checks

- Sections (test configs, not committed) at the ten places and the six worst views of `performance.md`, each built
  with the switches off and on, measured with `tools/alpha_cost.py` (bands 5, 30, 80, 200 m) and `tools/view_budget.py`
  (step 25 m). Sheets of film | 0.37.0 rules off | on: `work/hedges_t014/sheets/s_<station>.jpg` (private).
- Measured, switches off -> on (alpha: share of the screen covered by alpha-tested faces at the station, 180 degrees;
  triangles: drawn in that view; worst view of the section by `view_budget`). Objects unchanged in every section.

  | Station | Alpha % | View triangles | Hedge triangles | Section's worst view |
  | --- | --- | --- | --- | --- |
  | 2,250 Braddan | 13.340 -> 13.340 | 135,784 -> 135,784 | 2,388 -> 2,388 | 287,280 -> 287,280 |
  | 12,900 Ballig | 17.056 -> 17.057 | 158,756 -> 158,756 | 5,504 -> 5,504 | 256,962 -> 256,962 |
  | 13,850 Laurel Bank | 10.965 -> 10.963 | 174,292 -> 174,292 | 6,504 -> 6,504 | 300,861 -> 300,861 |
  | 32,850 Kerrowmoar | 15.497 -> 15.496 | 135,888 -> 135,884 | 4,228 -> 4,228 | 371,755 -> 371,751 |
  | 39,600 Ramsey Hairpin | 12.937 -> 12.934 | 106,450 -> 106,450 | 2,672 -> 2,672 | 270,822 -> 270,822 |
  | 59,850 Governor's | 21.309 -> 21.314 | 239,644 -> 239,640 | 17,864 -> 17,864 | 398,549 -> 398,545 |

  At the ten places alpha moves by -0.009 to +0.003 points, triangles by 0 to -6. The rises (Governor's +0.005 points,
  0.02 %; Ballig +0.001) are the `hedge_edge` fringe riding a crowned top against the sky; no face was added.
- `tests/test_hedges_v2.py`: switches on, each part off, the billow keeps the mean height and is repeatable, the depth
  only on uncut hedges, `mass_light` spreads the coarse light and keeps the mean colour, `hedge_mass` without masses
  unchanged.
- The darkest texels of the face (p5 of the map's luminance over its mean) go 0.50 (v2) -> 0.37 (v3); the face before
  `hedge_face_v2` (the reference of `test_edge_faces`'s black-hollows test) had
  0.37. Within the films' sunlit range (p10 0.35-0.58 of the mean), but watch for black holes in the game.

## Also from the review of 0.37.0 (section 6, plan items 4 and 11)

- **The plant guard made holes** (`scenery.clear_barrier_faces`): it cut faces out of closed hedges, banks and verges in
  front of race boards (0.37.0 lap `barrier_cleared.csv`: hedge at 933, 1,056, 9,364-9,419, 15,445, 15,856 m; bank and
  grass_verge 57,320-57,327; moor_bank 55,364). Now only cards are cut (`PLANT_CARDS`: veg_*, hedge_edge, tufts, ivy,
  fern); a closed surface's corners in front of a board are moved back along the road's normal to 3 cm behind the
  board's road face, so it bends behind the board with no face removed. What moved: `build/<section>/barrier_setback.csv`
  (sections at 9.2-9.6, 15.3-15.95, 57.15-57.45 km: hedge 14 corners by up to 0.10 m at 9,366-9,422; bank and verge 88
  corners by up to 1.7 m at 57,157-57,329, behind the boards). No solid material in any section's `barrier_cleared.csv`.
  Switch `keep_barriers_clear.solid: setback`; `cut` = as 0.37.0. Renders `work/hedges_t014/bc/`.
- **Glen Vine 5,900-5,960 L**: the 2023 survey had a junction mouth on the left (5,908-5,945, "box lines, black shed") and a
  side road at 5,926 L, so the tall hedge stopped. Both films show the tall trimmed hedge continuing on the left to the
  Ballagarey signals (2023 139.6-140.4 s, car 2022 379.5-381.4 s); the box lines are the signals' stop line, and the side
  road is on the right at 5,945 (car 2022 381.7 s, high). The row is now a tall hedge and the two left rows are gone
  (`data/roadside_survey.csv`). Render before and after: `work/hedges_t014/gvb/r_5920.png`, `gva/r_5920.png`.

## What is left (worst first)

1. **Plants as stickers on banks** (fault 4: 16,680, 56,300, 19,230 R, 34,450 R): the bank plants (`veg_shrubs`,
   `NearTufts`) are single large cards; the films show a continuous mass of grass, bracken and gorse. The fix is a bank
   top drawn as a continuous low mass (geometry on the bank's own top faces) with fewer, smaller cards, which must
   lower, not raise, the alpha at Kerrowmoar (32,850 m, 15.5 % of the screen) and Governor's (59,850 m). Not started.
2. **Heights of tall farm hedges** (fault 5): read per run from the films into `data/edge_heights_film.csv`
   (Handley's 18,470 R about 2.5-3 m in the 2022 car film), not a change to `manx_banks.classes`.
3. **Garden shrubbery** (fault 6: 22,590 Kirk Michael, Union Mills, Ballaugh): rounded shrubs, escallonia, fuchsia.
4. **Uncut hedge ends** still taper over 1.4 m (right for a hedge growing out; the films sometimes show a cut end at
   a gate on an uncut farm hedge too).
5. **In the game**: the face's masses and the billowing tops are geometry and texture; check them at 10-40 m on the
   first drive. The hollow shading needs vertex colour (see above).

Trees (`trees.md`) were not touched. Nothing wrong with them was found at these ten places beyond what `trees.md`
already lists.

## Round 2 (T-058, 18 Dec 2026)

Switch block `hedges_r2` in `config/course.yaml` (code: `pipeline/hedges_r2.py`, called from `scenery._wall`,
`scenery._survey_edges`, `hedgerow.emit` and `build_track.ground_mats`). Every part is on; `enabled: false` on a part
draws it as round 1 did. Sheets (2023 film | 2022 car film | before | after, three screens) are private, in
`work/hedges2_t058/s_<station>.jpg` for 200, 3,150, 5,150, 16,680, 18,470, 19,230, 22,590, 32,600, 34,450 and 56,300 m.

### What was wrong (SEEN in the round 1 renders beside the films)

1. **Plants on banks and hedge faces were stickers**: single clumps and near-field cards spread evenly, each one
   sitting on the mass (pink and white blossom balls at 5,150 R, large top cards above the line at 18,470 R and 16,680).
   The films show growth in patches of one plant that belong to the hedge.
2. **Tall farm hedges too low**: class-high hedges were 2.3-2.4 m and `hedge_max_m` 2.6 capped them. Heights checked
   at ten places against riders and cars in the frames (ESTIMATED from scale): 1,550 L 3+ m (2023 42.1 s, car 126.3 s);
   6,576 R about 2.5 m; 10,915 R 2.5-3 m; 15,875 L ivy bank about 1.5 m with ivy-clad trees; 18,520 R about 3 m;
   20,080 R 2.7-3 m; 24,810 R 3.5-4 m (ivy on a stone-faced bank); 28,845 L 3.5-5 m; 33,440 R 2-2.5 m; 56,400 R 1.5-1.8 m
   gorse. Six of ten are 2.7 m or more.
3. **No garden shrubs** behind village walls.
4. **Handley's, 18,470 m left**: the film shows a low grass bank and an open view down to the old road (2023 387.4-388.9 s,
   car 1092.0-1096.2 s). The model had a hedge bank, plus a 10 m black block: a race-day row "1 bale wrapped in black
   plastic" drawn 10 m long. The big tree left at about 18,440 m is real (2023 frame) and stays.
5. **Ochre lowland verges**: not vertex colour (`--no-vcol` left them ochre). The land cover put `scrub` (the moor's
   mosaic albedo) into the verge strip below the moor line.

### What changed

- `grouped_growth`: bank face, bank top, hedge foot, Manx bank gap and ragged-top clumps come in groups of 2-4 of one
  plant, sunk 0.12 m, shaded toward the foot. Groups start less often, so the card area per metre is no larger.
- `near_groups`: NearTufts the same way; blossom only on the upper face; leafy groups on uncut tops up to 0.65 m over.
- `tall_hedges`: class-high hedges and hedge banks whose note says tall, overgrown, dense, thick, tunnel or trees
  (not gorse, scrub, clipped, or a stated height) at 3.0 m, not capped. About 19 km of the 29.5 km of class-high cells.
- `lowland_verge`: below the moor line, `scrub` within 4.9 m of the road edge becomes `grass_verge` in looks and
  surface (rough grass to grass on that strip: a grip change on the verge only, not the road).
- `garden_shrubs`: behind low walls, fences and railings with a building within 20 m: clipped domes (opaque, hedge
  material, at most 24 triangles each) and loose fuchsia/hawthorn/bramble cards, 0.3 per metre of wall. No cards in
  the four worst-view zones.
- Data (SEEN, locked `hand@`): `roadside_survey.csv` 18,461-18,545 L open grass (2022 and 2023 rows), hedge from
  18,545; `raceday_survey.csv` the bale at 18,465 is 2 m; `edge_heights_film.csv` 18,398-18,561 R hedge bank 3.0 m.

### Measurements (sections built with the round 1 code, then this; `alpha_cost` cover in the 5-200 m bands, tris in view)

| View | Fill before -> after | Triangles before -> after |
| --- | --- | --- |
| 2,250 | 13.253 -> 13.247 | 136,426 -> 134,614 |
| 12,900 | 17.021 -> 16.257 | 158,668 -> 155,406 |
| 13,500 | 14.294 -> 14.022 | 219,164 -> 216,156 |
| 13,850 | 11.814 -> 11.531 | 101,500 -> 99,464 |
| 32,850 | 15.498 -> 15.437 | 135,876 -> 135,214 |
| 59,850 | 21.317 -> 21.216 | 239,632 -> 235,742 |
| 18,470 | 2.726 -> 2.503 | 92,078 -> 86,790 |
| 200 | 1.934 -> 1.976 | 104,886 -> 108,426 (garden shrubs on Bray Hill) |

All six worst views fall a little. Other places fall, except 200 m (+2 % fill, +3.4 k triangles).

### Vertex colour

The shading of groups toward the foot (`shade`, `foot`) is vertex colour (AlbedoMultiply, 0.37.0 on, not yet seen in
the game). Grouping, sinking, sizes, tall heights, domes, the verge material and the survey fixes are geometry, data or
texture and show without it.

### What is left

- The face of an overgrown hedge is still a fairly plain mass at 10-20 m; the step is mostly fewer stickers.
- Ivy-clad stone-faced banks like 24,810 R (3.5-4 m) are not raised: their notes use none of the words.
  15,875 L is raised by its "trees" note but the film shows a lower ivy bank: a survey note to check.
- Garden shrubs are sparse where the survey records the gardens as hedge rows, not walls (Kirk Michael).
- The sticker-like patches on the moor at Brandish (moor code) are untouched.
- All heights and counts are ESTIMATED; check them on the first drive.

## Round 3 (T-063, 18 Dec 2026)

Chris, after driving 0.39.1 (18 Dec): "Hedges generally look too blocky and underdeveloped, especially Vs road".
Switch block `hedges_r3` in `config/course.yaml` (code: `pipeline/hedges_r3.py`, called from `scenery._wall`). Every
part is on; `enabled: false` on the block or a part draws that part as round 2 (0.39) did.

### What makes them blocky (his stills beside the films, worst first)

His stills of the 0.39.1 drive (`out/capture/drive_20261218_2056_20261218_2056`, stations from `windows/lap_sheets.game_stills`)
at 3,137, 5,171, 6,577, 13,327, 16,683, 18,452, 32,646 and 34,496 m, beside the 2022 car film and the 2023 onboard at
the same stations (`tools/film_survey.py frame video_2023|video_car2022 <station> --grab`). Sheets (private):
`work/hedges_r3_t063/look/look_<station>.jpg`, film frames `work/hedges_r3_t063/films/`.

1. **The road face is one extruded slab** (SEEN 18,452 R, 13,327 L, 5,171 L, 6,577 R, 32,646 R). The section (foot,
   bulge at 0.45 of the height, shoulder at 0.78, top edge, crown) is the same along the whole hedge, so the rows read
   as level creases (a long horizontal crease at 13,327 L), and the in-and-out of `hedge_depth` (inward only, a smooth
   wander over 2.3-4.6 m) is too gentle to read. The films (2023 387.0 s Handley's; 90.4 s 3,137 m; 661.2 s 32,646 m)
   show a row of bushes: masses that lean out over the verge, darker hollows between them.
2. **A straight, level foot** (SEEN 18,452 R and 3,137 L): the hedge stands on its bank at 45 % of the bank's height, so
   the bank's lower face shows as a dark box band with a ruler-straight top along the whole run. The films show long
   grass running up into the hedge's shade with no line.
3. **A smooth top with nothing through it** (SEEN 18,452 R, 5,171 L, 6,577 R): billowing crowns 2.5-5.5 m apart fall
   between the 2 m survey points and read as a gentle wave; only ragged hedges had bushes on top. The 2023 film shows
   hawthorn standing out of the line (in blossom at Handley's and 3,137 R; the April 2022 car film shows none).
4. Ends that stop square at gates (32,646 R): right for clipped hedges (round 1, SEEN), not changed.
5. Uniform colour: partly vertex colour, not changed beyond the shading of the new masses and hollows.

### What changed

| Part | Switch | What it does | SEEN / ESTIMATED |
| --- | --- | --- | --- |
| Bushes on the face | `hedges_r3.bush_face` | On the road face of every uncut, film-styled hedge, each 2 m survey point is in a bush mass (runs of one to three points) or a hollow (mostly one point). A mass leans out 0.35 m at the shoulder and top edge (0.12 m at the bulge) and rises 7 % of the height; a hollow goes in 45 % of the half-width and dips 10 %; mean height kept; hollows darker and masses lighter through `hedge_depth`'s vertex colour | SEEN causes 1, 3. Sizes ESTIMATED |
| Soft foot | `hedges_r3.soft_foot` | In a hollow the foot is drawn in (undercut, 30 % of the half-width). On a hedge over its bank, every point hangs at least half of `hang_m` (0.55 m) down over the bank's face and the masses all of it, 0.12 m past the bank's shoulder, smoothed over neighbours (a hang at single points showed the bank between them as sharp grass triangles on the first render) | SEEN cause 2. ESTIMATED |
| Growth through the top | `hedges_r3.breakers` | Round 2's grouped top bushes (thorn, bramble, the note's plants) now on every uncut hedge every 12-34 m, ragged ones every 6-18 m (was 8-25 m, ragged only). Paid for by `sprays_on_masses`: the face's leaf spray cards only where the face is a mass | SEEN cause 3. Rates ESTIMATED |

Clipped hedges, garden hedges, ivy faces and the far face are not touched. No new object kinds, no new faces on the
hedge body (Hedges triangles identical in every section); the breakers are cards in the existing Shrubs mesh.

### Measurements (sections built with this branch, block off then on; `alpha_cost` cover in the 5-200 m bands, tris in view)

| Station | Alpha % off -> on | View triangles off -> on | Hedges triangles | Section's worst 180 view | Objects in it |
| --- | --- | --- | --- | --- | --- |
| 18,470 Handley's | 2.437 -> 2.436 | 88,336 -> 88,564 | 4,952 = | 150,250 -> 150,730 | 171 = |
| 18,540 | 4.162 -> 4.174 | 81,012 -> 81,240 | 4,952 = | | |
| 3,150 2nd Milestone | 4.292 -> 4.275 | 189,856 -> 190,860 | 9,164 = | 273,367 -> 274,371 | 190 = |
| 32,600 Kerrowmoar | 9.184 -> 9.112 | 240,612 -> 241,804 | 20,576 = | 374,117 -> 375,309 | 225 -> 226 |
| 32,850 (worst view) | 15.145 -> 14.908 | 138,430 -> 138,754 | 4,228 = | | |
| 13,500 Glen Helen (worst view) | 14.411 -> 14.411 | 214,890 -> 215,250 | 10,826 = | 321,055 -> 321,415 | 207 = |
| 13,850 Laurel Bank (worst view) | 12.053 -> 12.063 | 100,760 -> 101,156 | 6,316 = | | |
| 59,850 Governor's (worst view) | 19.139 -> 19.140 | 239,868 -> 242,432 | 16,680 = | 410,598 -> 413,162 | 233 = |

Alpha falls or holds within 0.3 % (+0.012 points at 18,540 the most); triangles in view +0.1 % to +1.1 %
(Governor's +2.6 k, the breakers' cards); objects +1 in Kerrowmoar's worst view. All far inside the 1.5 M / 1,200 budgets.

Sheets (2022 car film | 2023 onboard | off | on, three screens, side crops): `work/hedges_r3_t063/sheets/s_<station>.jpg`
for 3,150, 18,470, 18,540, 32,600, 32,850 (private). At Handley's right the bank's straight band is gone under the
hanging leaves, the face shows masses and the top line crowns in the distance; at Kerrowmoar the change is smaller
(the face was already lumpy and under trees).

### What is left

- Blossom: the 2023 onboard (late May-June) shows hawthorn in flower at Handley's and 3,137 R; not added (the modern
  look covers April to June films; a seasonal choice for Chris).
- The face map itself (leaf scale) and the 2 m point spacing limit how round a bush can be; a 1 m spacing on the road
  face would double hedge triangles (+7 % at Governor's).
- The foot clumps of round 2 now sit partly inside the hanging leaves on banked hedges; they still cost fill there.
- Ivy-clad banks (24,810 R), garden shrubs shape at Bray Hill, the Glen Vine seam (not seen in 0.39.0): carried from
  rounds 1 and 2.
- All of it is offline renders: check the faces at 10-40 m and the bank foot on the next drive.

## Round 4, first part (T-091, 19 Dec 2026)

Parts (2), (3) and (4) of T-091, from the review of 0.40.0 (section 3). Part (1), the bush form, waits for Chris's drive of
0.40.1. Switch block `hedges_r4` in `config/course.yaml` (code: `pipeline/hedges_r4.py`, called from `scenery._wall`).
Every part is on; `enabled: false` on the block or a part draws as 0.40.1 (section builds with the block off are byte
for byte the same as with the code before it).

### The faults and their causes

1. **Tops over the edge line** (MEASURED on the 0.40.0 lap OBJs against `centreline.csv`): 10 hedge objects more than
   0.10 m inside the edge line, worst 0.27 m at 34,106 R (1.86 m up, road 7.3 m); also 9,594 R 0.21 m, 22,041 0.12 m,
   24,756 0.21 m, 32,704-34,324 R 0.16-0.24 m. Cause: round 3's masses lean 0.35 m toward the road at the shoulder and
   top, and a hedge with setback 0 then hangs over the tarmac. All ten are on roads 6.7-7.3 m wide.
2. **The foot seam at 59,580 L** (SEEN `work/review_v0.40.0/reviewer/v_59580.png`): there is no hedge there. The edge is a
   film `sod_bank` (2023 onboard 1,231.0 s: "steep earth bank with ferns, ivy and shrubs"), drawn as a Manx bank whose
   steep lower face is fern-rock (`rock_bank_face`, code f) or bare earth in patches. That face ends at ring 1 of the
   bank's section, which wandered only 5 % over 10 m, so where the lower face is rock, stone or earth and turf starts
   above it the line is level and ruled. Round 3's `soft_foot` only works on a hedge standing on its bank, so it never
   reached a bank alone. The same case is on every film bank with a stone, rock or earth foot.
3. **9,590 R a smooth slab**: SEEN in both films (2022 car 608.7 s, 2023 onboard 198.8 s): a long, tall, trimmed hedge
   with a flat face; the survey row (2022 car, high confidence) says "long tall clipped hedge". Round 3 is for uncut
   hedges by design, so it did not touch it. The film shows a clipped hedge, not bushes: not changed. Its lean over
   the edge line (0.19-0.21 m) is fixed by edge_keep.
4. **Kerrowmoar's height** (`height_misses.csv` of 0.40.0: 32,900, 32,910, 33,050 R built 1.30-1.44 m against "very tall
   trimmed hedge about 2.5 to 3 m"): the hedge is not low. MEASURED in the lap OBJs: its top (90th percentile) is
   2.48-2.55 m over the road and its foot at road level, so it stands 2.6-2.7 m. The check read the foot from the
   nearer half of the cell's offsets; with the masses leaning out, that half held only bulge, shoulder and top, and
   its 5th percentile fell 0.9-1.2 m up the face. The tool was wrong.

### What changed

| Part | Switch / place | What it does | SEEN / ESTIMATED |
| --- | --- | --- | --- |
| Leaves kept off the edge line | `hedges_r4.edge_keep` | Every vertex of a hedge (foot, bulge, shoulder, top edge, crown; both faces) that would stand more than 0.1 m inside the edge line where the road is under 7.5 m wide (0 m on wider roads) is drawn back along the road's normal. A soft knee of 0.12 m: points short of it do not move, points far over it come to just inside the limit, so masses still stand out of hollows and nothing is planed along the edge. At most 0.6 m | MEASURED cause. Knee ESTIMATED |
| The bank seam | `hedges_r4.bank_seam` | The top of a sod bank's steep lower face is ragged point by point (12 % of the height either way); where the face below is rock, stone or bare earth, the face's own plants (the note's ferns, ivy, bramble, grass) hang over the seam every 0.7-1.6 m, and bare earth fades into the turf above in vertex colour instead of stopping on a level line | SEEN cause (review render; 2023 onboard 1,231.0 s shows no line). Sizes, rate ESTIMATED |
| Height check | `tools/film_check.py` `HEDGE_FOOT_FACE_M = 0.8` | A hedge's road foot is also read from its lowest hedge vertices within 0.8 m of its least offset (the road face's foot, not the far face's). `None` = as up to 0.40.1 | MEASURED |

### Measurements (section builds 9.3-9.9, 32.6-34.4 and 59.3-59.9 km, block off then on)

| | Off (as 0.40.1) | On |
| --- | --- | --- |
| Worst hedge vertex inside the edge line, roads under 7.5 m | 0.19 m (9,616), 0.24 m (33,574) | 0.05 m in all three |
| Hedge objects more than 0.10 m over the edge line | 1 + 7 + 0 | 0 |
| `walls_on_pad --kinds Hedges` objects | 2 + 7 + 1 | 2 + 1 + 1 (all on junction or drive mouths, `road_mouth`, unchanged by this) |
| Largest move | | 0.19 m (Kerrowmoar), 0.14 m (Greeba) |

On the 0.40.0 lap, the new foot rule changes 391 of 8,809 cells, all upward (median +0.02 m); 9 move from below to
within (32,900, 32,910, 33,050 R among them: 1.44, 1.30, 1.31 m read as 2.67, 2.58, 2.62 m), none leave "within".

| Station | Alpha % off -> on | View triangles off -> on | Hedges triangles |
| --- | --- | --- | --- |
| 9,594 Greeba | 3.527 -> 3.529 | 120,842 -> 121,642 | 7,994 = |
| 32,850 (worst view) | 15.138 -> 15.138 | 293,456 -> 293,816 | 21,750 = |
| 33,304 Kerrowmoar | 5.972 -> 5.972 | 187,784 = | 16,976 = |
| 34,110 | 6.828 -> 6.830 | 153,014 -> 153,190 | 11,168 = |
| 59,587 the Nook lane | 14.437 -> 14.509 | 139,228 -> 140,588 | 12,600 = |
| 59,610 | 14.284 -> 14.478 | 140,046 -> 141,406 | 12,600 = |
| 59,850 Governor's (worst view) | 9.688 -> 9.691 | 140,952 -> 142,312 | 12,600 = |

Hedge triangles do not change (vertex positions only). Alpha rises at most 1.4 % (59,610, the seam growth on the Nook
lane bank); view triangles at most +1.0 %. The 2 % limit of T-091 holds.

Sheets (film frames | off | on, side crop; private): `work/hedges_r4_t091/s_<station>.jpg` for 9,590, 32,900, 33,300,
34,106, 59,580 (render at 59,610) and `s_59580_rock_59690.jpg`. The 2022 car film does not show 59,580 (it leaves the
course at the Nook); the 2023 onboard does.

### What is left

- Part (1), the bush form on the road face: waits for Chris's verdict on round 3 in his drive of 0.40.1.
- Hedges on junction and drive mouths (`road_mouth` tarmac at 9,380-9,548 R, 34,150-34,308 R, 59,851): the mouth's
  flare runs under the hedge's end. A junction-layout matter for the `walls_on_pad` work, not the edge line.
- 9,590 R: the survey row says the clipped hedge stands on a stone-faced bank; no bank is drawn under it. Worth a look
  with the clipped-hedge work, not changed here.
- The seam growth is the existing card clumps: at 5-10 m they still read as cards. Check on the next drive.

## Round 4: hedge ends at mouths, T-098 (19 Dec 2026)

T-091 listed four hedge objects on `road_mouth` tarmac after `edge_keep`: Greeba 9,380-9,548 R (2), Kerrowmoar
34,150-34,308 R (1) and Governor's Bridge, 59,851 L (1). Switch: `scenery.hedges_r4.mouth_cut` (code `pipeline/hedges_r4.py`
`cut_pieces`, hooked at the top of `scenery._wall`; `landmarks._roundabout` records its pad). `false` draws as 0.40.2.

### The cause, place by place

- **Greeba and Kerrowmoar: not real faults on the lap. They come from how the sections are built** (MEASURED). A section that ends on the A1 takes the
  course beyond its end as a map side road (section 9.2-9.8: "Peel Road", trunk, 1,209 m built) and lays its
  `road_mouth` tarmac back along the course itself, the full carriageway wide, 9,340-9,640. The hedges at the edge stand
  on that. On the 0.40.1 lap the same vertices lie only on `RaceSurface` (the edge-line overhang `edge_keep` fixed); the
  section 33.9-34.5 shows none at Kerrowmoar. Nothing changed for them.
- **Governor's Bridge, 59,845-59,853 L: real** (lap 0.40.1: 7 vertices, 19.4 m off the line; section 59.4-60.0: 65). A
  mapped hedge round the roundabout's far side, and a piece on the island's rim, stood on the landmark roundabout's
  junction pad (`pad_m` 13.5) beyond its `clear_radius_m` (8), which only removes faces near the island. SEEN 2023
  onboard 1240.5-1242.0 s: open tarmac to the boards and the low wall on the far side, no hedge on the junction.

### The rule (general, not a hand patch)

A hedge's line (and the bank drawn under it) is cut where it crosses a side road piece, a junction layout's pad or a
roundabout landmark's pad (plus the hedge's half-width there) **more than 4 m past the course's edge**. Nearer the course,
the mouth rows and `junction_fixes` still decide where an edge stops, so a film's hedge running into a bellmouth stays.
Pieces under 1 m are dropped. Only lines that are cut change; the tarmac test has no side effects (an early version
called `on_side_road`, which runs `junctions()` early and changed trees and race pads elsewhere: removed).

### Measurements (section builds; before = switch off = base)

| Section | walls_on_pad Hedges, before -> after | all kinds | pad_on_road | scenery faces |
| --- | --- | --- | --- | --- |
| 9.2-9.8 (Greeba) | 2 -> 2 (the section's own artifact) | 7 -> 7 | 0 -> 0 | 106,568 = (scenery.obj byte-identical) |
| 33.9-34.5 (Kerrowmoar) | 0 -> 0 | 0 -> 0 | 0 -> 0 | 97,463 = (byte-identical) |
| 59.4-60.0 (Governor's) | 2 -> 1 | 5 -> 2 | 1 -> 1 (59,570, earlier) | 141,665 -> 141,185 |

Switch off on 59.4-60.0: `scenery.obj` and `track.obj` byte-identical to the base. On: 2 lines cut, 23.5 m of hedge
removed. The one left (59,993 L, 4 vertices, 0.30 m) is at the section's end; on the lap it is below.

Sheets (private): `work/hedge_ends_t098/s_59850_nook.jpg` (film | plan before | plan after), `s_59842_render.jpg` (from
the course the cut hedge was already behind the race boards: no visible change at eye height), 
`s_9460_greeba_section_artifact.jpg`, `s_9590_bank.jpg`.

### 9,590 R: the bank under the clipped hedge, not drawn

The survey row (2022 car, 603.9-616.4 s) says "clipped hedge on a stone-faced bank". The frames (2022 car 607.5 and
608.7 s, 2023 onboard 198.8 s, full resolution) show a darker band of low ivy-like growth, about 0.5-0.8 m, at the
hedge's foot, a little forward of the clipped face. No stone shows in either film. The film does not confirm a stone face, so
nothing is drawn. If a bank is wanted, it is an ivy or turf bank, to be checked on a drive or a Street View screenshot.

### What is left

- The 0.40.1 lap has hedges on mouth tarmac **at the course's edge**, 1.5-3.5 m past it, which this rule leaves alone:
  563-737 R, 1,661 L, 4,921 R, 7,940 L, 12,235-12,243 R, 12,940 L, 13,435 L, 14,298-14,306 L, 24,755, 25,303 R,
  29,098 L, 38,921-38,931 R, 41,001 L, 56,392 L, 59,985-59,999 L (the last where `junction_fixes` keeps the film's ivy
  hedge to 60,000 but the Glencrutchery Road piece still runs under it). These need a check on the next lap build (some may already be fixed in 0.40.2), then a fix per
  mouth: the bellmouth's flare, or the hedge's end.
- Section builds that end on a main road lay that road back along the course; `walls_on_pad` on such a section
  lists hedges that the lap does not have. Worth a fix in the section builder (or ignore the last ~300 m).

## Hedges at mouths at the course's edge, T-099 (19 Dec 2026)

The 0.40.2 lap (`tools/walls_on_pad.py --kinds Hedges`) had 15 hedge objects on side-way mouth tarmac 1.5-3.5 m past
the course's edge, where `hedges_r4.mouth_cut` (over 4 m back) leaves them. Switch: `scenery.hedge_mouths_t099`
(entries in `scenery.junction_fixes` carrying it). `false` = the map's mouths, as 0.40.3.

### What draws them (MEASURED: section builds with every hedge `_wall` call logged, matched to the flagged vertices)

The mouth rows (`junctions()`) stop a film hedge where the map's way meets the edge, but a way that leaves the course
at a slant lays the first metres of its ribbon (`road_mouth`, 8 m) beyond those rows, under the hedge. Not a flare that
is too wide: a mouth trim (`mouth_from_m` / `mouth_to_m`) only narrows the rows and would not move the ribbon. Where the
films show no opening, `drop: true` removes the mouth and ribbon and the hedge runs on.

- Film survey hedges (`_survey_edges`): 38,926 R, 7,946 L, 25,307 R, 56,402 L, 14,304 L, 12,244 R, 1,662 L, 4,924 R.
- Front garden hedges (`_front_garden_walls`, the hand pieces' planting and wall-top hedges): 563-567 R, 670-672 R,
  736-737 L. The garden walls stand on the same tarmac (`walls_on_pad` all kinds).

### Changed (proven on section builds)

| Place | What the films show (SEEN) | Cause | Change | Hedge vertices on tarmac, section off -> on |
| --- | --- | --- | --- | --- |
| 38,914 R Barrule Park, Ramsey | 2022 car 2228.2-2229.2 s: post-and-rail fence, grit bin, clipped hedge at the kerb, ONE mouth ahead with give-way triangles and hatched island (row 38,925); 2023 798.3-799.6 s: TT Shop banner on the kerb, tall clipped hedge behind, 38,897-38,943, one opening 38,945 | The map's north arm (25 m before the south arm) ran its ribbon beside the course under the hedge | Dropped; the south arm 38,939 is the junction. ESTIMATED: which arm the films' mouth is (films 20 m apart) | 184 -> 0 (section 38.4-39.6; section mouth 38,919) |
| 7,937 L track, Crosby-Highlander | 2023 169.8-170.1 s, 2022 car 518.4-519.7 s (frames 7,920, 7,932, 7,942): tall hedge and ivy bank unbroken; rows 2023, car, Harrison all continuous | Track mouth and ribbon under the hedge | Dropped | 50 -> 0 (section 7.5-8.5; mouth 7,943) |
| 25,300 R track, Ballaugh-Ballacrye | 2023 523.9-524.1 s, 2022 car 1467.7-1468.2 s (frames 25,285, 25,295): dense hedge bank and trees at the kerb; the opening is the gravel apron from about 25,313-25,329 (rows open_grass) | Track mouth 13-29 m before the apron | Dropped (the apron stays as the survey draws it). ESTIMATED: that the apron is the track's | 26 -> 0; all kinds 3 -> 0 (section 24.9-25.9; mouth 25,304) |
| 56,438 L service, Hillberry approach | 2023 1163.7-1163.9 s, 2022 car 3057.6-3058.2 s (frames 56,375, 56,388): the thick hedge on its grass bank unbroken; no opening row | The way runs back beside the course 1-3 m past the edge (its nearest point: lap 56,438, section 56,398) | Dropped (`at_m` 56,418, `near_tol_m` 22) | 24 -> 0; all kinds 3 -> 0 (section 55.9-56.9) |

Checks, sections switch off (= base) -> on: `walls_on_pad --kinds Hedges` 2 -> 1 (Ramsey; the one left is 39,410 R in
the section's last 300 m), 1 -> 0, 1 -> 0, 1 -> 0; all kinds 12 -> 11, 5 -> 4, 3 -> 0, 3 -> 0; `lone_piers` unchanged
(1, 2, 0, 2 gates, all with a film gate within 25 m); `pad_on_road` 0 = 0; scenery faces 288,255 -> 286,353,
163,415 -> 162,925, 140,804 -> 139,511, 70,428 -> 70,339. Switch off: `scenery.obj` and `track.obj` byte-identical to the
base in all four sections. All four are proven on a section (each section met its mouth); the lap's mouths are within
`near_tol_m` of the entries (tested).

Sheets (private; film frames | render off | render on): `work/hedge_mouths_t099/sheet_38914R.jpg`, `sheet_7937L.jpg`,
`sheet_25300R.jpg`, `sheet_56418L.jpg`. Plans of the 0.40.2 lap: `work/hedge_mouths_t099/plan/`.

### Left over (worst first)

- **563-737 R and L, Bray Hill / St Ninian's (178 vertices):** front garden pieces (hand runs 553-589, 654-672, 690-737
  L) cross the map mouths of High View Road (565 R), Inner Circle (672 R) and Hildesley Road (737 L); the walls stand on
  the tarmac too. The films put High View Road about 20 m later than the map (2022 car opening 588 R; 2023 "wide drive"
  594 R; 2022 car and 2023 frames at 555 show the wall running on to a sign about 30-40 m ahead); Harrison has 565. A
  real road cannot be dropped and `junction_fixes` cannot move a mouth: needs the pieces cut at the map's mouths, or
  the mouth moved (new code). Not changed.
- **14,298-14,306 L (94):** track mouth 14,309 L; 2022 car sees the mouth from 14,311 and a lay-by at 14,327; 2023 and
  Harrison rows run on. Ambiguous which opening is the track: left.
- **12,235-12,243 R (82 on the lap, 15 in the section):** service 12,247 R at Ballacraine; Harrison's metal field gate
  at about 12,223-12,236 may be its opening, 11-24 m early. Left for the Ballacraine layout (T-009 lane).
- **13,435-13,439 L (46):** track 13,432 L is real (2022 car opening 13,428 high, mouth 13,413-13,463); the 2023 hedge
  bank row ends at 13,438, the car's bank at 13,413. Fix: end the 2023 row at about 13,425 (survey row) - lap-only (the
  section does not show it: map stations 4 m off).
- **1,661-1,663 L (19), 4,921 R (16):** Alexander Drive and Ballafreer Lane are real; the films end the hedge at the
  mouth (2023 1,663, car 1,666; car Ballafreer 4,912-4,918). The slanted ribbon clips the hedge's last 1-2 m: small.
- **12,940 L, 24,755 L, 29,098 L (3-5 vertices each), 41,001 L (13):** under 1 m above the tarmac, the ribbon's corner
  under the hedge's end. Left.
- **59,985-59,999 L (146 on the lap):** Governor's, the Glencrutchery Road piece under the `junction_fixes` ivy hedge to
  60,000; a junction layout matter. Not touched.
- A general rule (no hedge on a side way's own ribbon at any depth) would clear the rest; T-098 left the near band to the
  mouth rows by design, so it is a decision for the coordinator.

### Front-garden walls at the mouths, T-099 part 2 (19 Dec 2026)

The front-garden walls (`scenery.front_garden_walls`, `Scenery._front_garden_walls`: hand pieces read off the films, each
a low wall with piers, gates and a planting row or a clipped hedge on top) are described here because their hedges were
the worst of the T-099 list. Switch: `scenery.garden_walls_stop_at_mouths` (on). `false` = as 0.40.4.

**Rule** (`Scenery._garden_piece_mouths`): a piece, its planting and its top hedge do not cross a side road's mouth. Along
each piece every 0.25 m, a point is blocked when its station is in a mouth's rows on that side (`junctions()`: the kerb
drops and the verge is paved) or the wall's centre or either face lies on a side road's or pad's tarmac
(`_on_junction_tarmac`: a slanted way's ribbon reaches past its rows). Blocked runs, widened by 0.3 m, are cut out of the
piece's lengths; a pier stands at each cut end (the corner); gates and piers inside a mouth go. A piece that meets no
mouth is drawn exactly as before. ESTIMATED: the corner is at the mouth row's end (bellmouth by class, +-3 m), not a
measured kerb radius.

**Where the mouths are** (`docs/junctions/bray-hill-side-roads.md`): by spacing in time from the crossroads both films
show plainly (672 and 803 m), the 2023 onboard puts High View Road at 564-571 and the 2022 car film at 572-579; the map
has 565. The first session's "588 / 594" were frame labels from interpolated alignments, and the 2023 "wide drive 594"
is a forecourt after the road (2023 25.2-25.6 s, car 59-60 s). The map's mouths stand; none moved.

| Road | Films' opening, abeam (SEEN) | Map | Cause of walls on tarmac | Change | Vertices on tarmac, section off -> on |
| --- | --- | --- | --- | --- | --- |
| High View Road 565 R | 2023 24.7 s; car 55.2 s (564-579 by spacing) | 565, 13 m mouth | Hand piece 553-589 R (concrete 1.0 m, planting) ran across | Cut 558.7-571.3 (the mouth rows 559-571, +0.3 m); piers at both corners | concrete 178 and hedge 176 (one object each over 563-737 R) -> 0 |
| Inner Circle 672 R | 2023 26.45 s; car 62.7 s (the reference) | 672 | Piece 654-672 R (concrete, top hedge) ended in the mouth | Ends at the mouth's near corner | (in the above) -> 0 |
| Hildesley Road 737 L | 2023 27.45 s; car 67.2 s (730-737) | 737 | Piece 690-737 L (stone_manx 1.0 m, planting) ended in the mouth | Ends at the near corner | stone 94 -> 0 |
| High View Road 803 R | 2023 28.6 s; car 72.5 s (the reference) | 803 | Piece 773-803 R (render_dark_grey 0.8 m) ended in the mouth | Ends at the near corner | render 102 -> 0 |

Section b099a (lap 0.0-1.3 km, map stations = lap stations here), switch off -> on: `walls_on_pad` all kinds 12 -> 8
objects (the four garden walls gone; the 8 left are the section's own: its start and pit strip 22-40 L, St Ninian's
406-407, a building at 963 L, and 1,180-1,198 in the last 300 m); `--kinds Hedges` 1 -> 0; `lone_piers --all` piers
20 -> 20, not joined 0 -> 0, film piers 2 -> 2; `pad_on_road` 1 -> 1 (unchanged); `alpha_cost` 600: 68,768 -> 68,278
triangles, 700: 77,802 -> 77,332 (alpha 0.448 = 0.448, 0.967 -> 0.973); scenery faces 216,544 -> 216,121 (-423). Stats:
`garden_walls_mouth_cuts` 4, `garden_walls_mouth_metres` 32.8. Switch off: `scenery.obj` and `track.obj` byte-identical
to the base section. Sheets (private): `work/bray_hill_mouths_t099/sheet_*.jpg`.

Left over: corner returns round the kerb radius into the side road (SEEN at High View Road and Hildesley Road) are not
built, only a pier at the cut end; the survey's own rows were not touched (none stood on these mouths).

## Round 4, second part: the bush form, T-091 part 1 (19 Dec 2026)

Chris, driving 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". Switch:
`scenery.hedges_r4.bush_form` (code `pipeline/hedge_bushes.py`, one call from `scenery._wall`). `false` = the road face as
0.40.4.

### What the films show (SEEN; 2022 car film and 2023 onboard frames in `work/hedges_r4_t091/films`, `work/hedges_r3_t063/films`)

- 18,470 R (Handley's): a hedge on its bank with a soft, billowing outline, masses about 1-3 m, dark gaps, ferns and
  long grass hiding the foot, hawthorn in blossom (2023).
- 33,300 R: a tall grass and stone bank with growth on top (2023); L a tall, dark, deep hedge and conifers (2022 car).
- 9,590 R: a long, tall, clipped hedge; flat face but darker at the foot (a low band of ivy-like growth), an uneven top.
- 59,580 L: a sod bank under ferns and shrubs, no hedge (the bush form does not touch it; render unchanged).

### What makes the model read as blocky (section renders at driver's eye height, 0.9 m; offline renderer)

1. **18,500 R:** the road face is four level rows (foot, bulge 0.45, shoulder 0.78, top edge) and a crown, 2 m apart;
   each quad is a flat plane, so the rows read as level creases and the shoulder-to-top quads, tilted up, as pale flat
   bevels on every mass. Shape and normals: the smoothed normals (normals.py, crease 100) follow the 2 m wedges of
   rounds 2-3 (masses 0.35 m out, hollows up to 0.5 m in), so each mass is lit facet by facet. The grey-green
   triangles at the foot are **not** shading: they are the turfed bank of `manx_banks` in the gaps between hedge
   pieces (and under the hanging foot), in its shaded tint.
2. **33,300:** the same facets and pale bevels on the right; on the left the dark V and zig-zag patches on the face are
   the offline renderer's shadows of tree crown cards and the top fringe (they are in every render, before and after).
3. **9,590 R:** a smooth slab (correct for a clipped hedge) whose leaves are drawn large with bright yellow mottles and
   one brightness from foot to top; the film is darker at the foot. Texture scale and vertex colour, not shape.
4. **59,580 L:** a sod bank, not a hedge (round 4 first part); nothing here.

So the dark triangles at the foot are geometry (the bank), not a shading fault; the "blocky" read is mostly the
facets being lit one by one plus the large, flat-lit leaf scale.

### What changed (form `rows`, the default)

Vertex normals, colours, UVs and the foot's height only, on the road face and road-side crown of film-styled hedges
(uncut and clipped): the same faces, the same plan positions, no alpha.

- **Smooth, up-biased shading normals:** one per point and row, shared by the quads that meet there, blended from the
  surface's own normal (geo 0.35), the face's outward direction (face 0.45) and up (up 0.25, more toward the top). The
  facets and level creases no longer show in the light; the mass reads as one leafy volume lit from above.
- **Darker foot:** vertex colour x0.72 at the foot and x0.9 at the low bulge (a foot-to-top gradient over the existing
  hedge_depth shading).
- **Smaller leaves:** the face's UVs x1.4 (the leaf texture itself unchanged; `textures.py` not touched).
- **Foot filled:** on a hedge hanging over its bank every point of the foot hangs as low as its lowest neighbour (same
  plan). It did not remove the grey triangles at 18,500 (they are the bank's gaps, cause 1).

Of the coordinator's four points from another title's hedges: (1) finer leaf scale, used (UV, not contrast); (2) leaf
cards breaking the silhouette, not used (it costs alpha; the existing top fringe `hedge_edge` stays as it is); (3) the
vertical gradient, used (dark foot); smoothed, up-biased normals, used; (4) a foot hidden by verge growth, not done here:
the foot at 18,500 needs it (the bank-gap triangles), which is verge planting (T-012) or the `manx_banks` gap form.

**Tried first and not used** (`form: lattice`, kept behind the key): a staggered lattice of bush centres about 1 m apart
(lower ones at the midpoints, upper ones at the survey points on the old outline, gaps at the top edge), each triangle
lit from its nearest bush's centre 0.55 m inside the hedge; the same 8 triangles a segment. Offline it read worse
(`work/hedge_bushes_t091/r/on1_33300.png`): a sawtooth top and every triangle visible as a lit or dark facet, because
the normals change at each bush's edge. A rounded bush needs more than one vertex per metre, which the 2 % limit does not
allow on the 2 m hedge rows.

### Measurements (section builds h091a 32.6-34.0, h091b 18.2-19.0, h091c 9.2-10.0, h091d 59.3-59.95 km; off then on)

| | Off (= 0.40.4) | On |
| --- | --- | --- |
| `Hedges` triangles, draw budget (rf2_files) | 25,870 / 10,080 / 12,046 / 19,256 | the same |
| `alpha_cost` 32,850 (worst view): Hedges tris, alpha % | 20,738, 14.892 | the same |
| 33,300 | 12,648, 5.629 | the same |
| 18,500 | 7,692, 2.834 | the same |
| 9,590 | 9,862, 3.543 | the same |
| 59,580 / 59,700 | 19,256, 13.978 / 11,116, 16.004 | the same |
| Hedge vertices more than 0.10 m inside the edge line, roads under 7.5 m | 0 (worst 0.05 m) | 0 (worst 0.05 m) |
| Hedge plan footprint (the outline collision.py builds from; `collision.footprint` of every Hedges object) | 4,791.1 / 2,509.7 / 1,965.1 / 3,919.1 m2 | the same; difference 0.00 m2, Hausdorff 0.000 m |

Hedges have one level today (`near_detail.hedges` off; `performance.lod` Hedges has no LOD1 faces), so the form is in
that one level at no cost. Switch off: `scenery.obj`, `track.obj` and `lod1.obj` byte-identical to the base build in all
four sections. `collision.py` does not run on a section; the plan footprint above is what it reads, and it is unchanged.
A first try that also moved the foot out to its neighbours grew it by 1-2 cm slivers (1.5-3.5 m2 a section), so the foot
now only drops.

Sheets (private; films | off | on, three screens; 18,500 also a close view): `work/hedge_bushes_t091/sheet_9590.jpg`,
`sheet_18500.jpg`, `sheet_33300.jpg`, `sheet_59580.jpg`; renders in `work/hedge_bushes_t091/r/`.

### What is left (ESTIMATED until driven)

- The change is modest offline: the faces at 18,500 and 33,300 read smoother and finer, the pale bevels and creases
  weaker, but the outline of each 2-6 m mass (round 3's wedges) still shows as straight lines on the skyline, and 9,590 is
  still a slab with finer leaves. The offline renderer shades harder than rFactor 2 and draws the trees' card shadows;
  the normals and vertex colour must be judged in the game.
- A rounded silhouette needs either a 1 m road face (about +7 % hedge triangles at Governor's, measured in round 3) or a
  fringe of small leaf cards on the top edge (alpha). Both are over the 2 % limit as drawn here: Chris's choice.
- The grey-green triangles at the foot of banked hedges (18,500 R) are the bank's gaps between hedge pieces: hide them
  with verge growth (T-012) or soften the gaps in `manx_banks`.
- The lap build must show: `Hedges` triangles and alpha at the five standard places as 0.40.4; `walls_on_pad --kinds
  Hedges` unchanged; the collision report's hedge triangles unchanged; and on the drive, faces at 5-40 m.

## Round 4, third part: rounded skyline, foot fixes, T-091 part 3 (19 Dec 2026)

Chris after driving 0.40.x: "Hedges generally look too blocky and underdeveloped, especially Vs road". Three switches,
all on, under `scenery.hedges_r4` (each `false` = exactly 0.40.8; proved byte-identical below).

### What changed

- **`skyline`** (`pipeline/hedge_bushes.py` `skyline_bump`, `_draw_sky`): on uncut hedges (not `clipped`, not said
  clipped in the survey) the crown ridge gets a point every 1.0 m, raised and lowered by a union of rounded domes 1.5-2.8 m
  apart (one dome per bush, its own seed per hedge). The domes' moving mean over 6 m is subtracted, so the mean top of
  every 10 m cell stays the surveyed height (test: within 0.03 m), and they fade to nothing over 1.2 m at each end.
  Amplitude 20 % of the height, 0.15-0.6 m; with the crests at 0.7-1.0 of it, a 2.4 m hedge rises and falls about
  0.2 m from bush to bush, with an occasional notch to 0.4 m (subtle by design: larger swings lifted the film check's p90). The top edge on the road side stays at the 2 m survey points and follows the
  domes at 0.8 of their height; dips are pulled 0.12 m in and darkened 20 %, normals follow the domes. The far side,
  which the driver only sees from behind, becomes one slope from the ridge to the far foot, and the end caps two quads.
  That saving pays for the fine ridge: Hedges triangles go **down** 2-6 % (table). The fringe cards (`hedge_edge`)
  follow the same domes, so no new alpha. ESTIMATED: spacing and amplitude from the 2022 car film and 2023 onboard
  (separate crowns of hawthorn, gorse and ash 1.5-3 m across rise and fall 0.2-0.6 m along banked hedges, e.g. car film
  at 18,500 R and 33,300 R); `top_fine: true` would also put the top edge on the 1 m points (+10 % triangles, not used).
- **`foot_ground`** (`hedge_bushes.foot_filled`): the "face must not raise a top" defect. On 0.40.5 bush_form filled the
  foot from its neighbours' absolute heights, so on a slope the foot sank 0.04-0.17 m below its own ground (MEASURED at
  1,800 L: third-lowest foot -0.29 -> -0.44 m). The film check measures height = top - foot, so the hedge read taller
  although no top moved (p90 and max of the tops unchanged). Now each neighbour's drop below its own ground is used.
- **`foot_clear`** (`hedges_r4.bank_floor`, the bank profile kept by `scenery._wall`): the flat grey-green panel low in
  the face at 18,500 R. MEASURED at 18,504 R: the hedge foot stood 5.49 m out at +0.20 m while the bank's surface there is
  about +0.5 m, so the foot was buried in the bank and the bank's plain face showed through as a panel about 1.1 m tall.
  The foot is now lifted to the bank surface + 0.04 m wherever it would be inside the bank (the bulge row with it, kept
  under the shoulder). The panel is down to a sloped band of about 0.5 m, the bank's own face below the hedge.

### Proofs (section builds hs_a 18.2-18.8, hs_b 32.9-33.6, hs_c 11.9-12.6, hs_d 58.5-59.2, hs_e 36.3-37.0, hs_f 1.6-4.2, hs_g 59.5-60.3, hs_h 32.6-34.0, hs_i 9.2-10.0, hs_j 59.3-59.95 km)

- Switches off: `scenery.obj`, `track.obj` and `lod1.obj` byte-identical to the 0.40.8 code on hs_a-hs_g (the whole
  folder on hs_a and hs_e).
- On: `track.obj` (RaceSurface, paint, line) byte-identical to the reference on all ten.
- Hedge vertices more than 0.1 m inside the edge line where the road is under 7.5 m: 0 on all ten (worst +0.05 m), the
  test extended to the new rows (`tests/test_t091_skyline.py`).
- Hedge plan footprint (`collision.footprint` of every Hedges object): never grows more than 0.02 m2 a section; it
  shrinks 0.2-1.8 m2 (the merged far slope).

### Measurements (off = 0.40.8 -> on)

| Section | Hedges triangles | Worst view in the section: station, all triangles; Hedges |
| --- | --- | --- |
| hs_a | 5,624 -> 5,468 | 18,450: 125,266 -> 125,170; 4,056 -> 3,960 |
| hs_b | 6,592 -> 6,472 | 33,150: 247,918 -> 247,798 |
| hs_c | 10,964 -> 10,634 | 11,900: 250,202 -> 249,872 |
| hs_d | 12,428 -> 12,122 | 58,500: 227,924 -> 227,618 |
| hs_e | 12,642 -> 12,402 | 36,300: 277,499 -> 277,259 |
| hs_f | 29,578 -> 28,824 | 1,600: 604,022 -> 603,708; 7,736 -> 7,422 |
| hs_g | 10,966 -> 10,682 | 59,750: 447,171 -> 446,887 |
| hs_h | 21,010 -> 20,396 | 32,850: 325,789 -> 325,211 |
| hs_i | 11,486 -> 10,830 | 9,200: 251,824 -> 251,168 |
| hs_j | 18,196 -> 17,732 | 59,300: 326,565 -> 326,101 |

Shrubs unchanged everywhere. `alpha_cost` at the standard places, all kinds, off -> on: 32,850 14.918 -> 14.917;
33,300 5.642 -> 5.642; 18,500 2.759 -> 2.758; 9,590 3.532 -> 3.532; 59,580 13.995 -> 13.995; 59,700 15.977 -> 15.977.

The six banks raised in 0.40.5 (film check `--heights-only`, height in m; bf0 = bush_form off):

| Cell | Survey/frame | bf0 | 0.40.8 | On |
| --- | --- | --- | --- | --- |
| 36,660 R | 3.97 target band | 3.89 within | 3.91 above | 3.90 within |
| 1,820 L | | 2.62 | 2.76 | 2.77 within |
| 2,920 L | | 3.50 above | 3.54 above | 3.57 above |
| 2,980 L | | 2.24 | 2.31 | 2.17 below |
| 3,900 L | 3.0 (frame) | 3.49 | 3.54 | 3.66 above |
| 59,990 R | | n/a | 1.81 | 1.76 within |

The feet are back where bf0 had them (1,820 L and 3,900 L third-lowest foot -0.29 m; 3,920-3,960 L back to bf0's 2.95 and
3.17). What is left in the table is the film check's top, a 90th percentile of the hedge's vertices: the fine ridge
changes how many vertices sit near the top, so p90 moves +-0.1-0.15 in single cells while the hedge's maximum falls
(1,820 L 2.96 -> 2.91 m) and the mean change per cell is -0.004 to -0.022 m over 661 cells. 2,920 L and 3,900 L were
already 0.45-0.5 m over in bf0: their survey height is a data question, not this change. Height misses: 1.6-4.2 km 10 -> 8
(3,380 L, 3,990 L, 4,000 L gone; 3,900 L new), 59.5-60.3 km 3 -> 3, 36.3-37.0 km unchanged.

### Sheets (private; films | off | on, at 0.9 m, centre and side screen): `work/hedge_skyline/sheets/`

- `s_18500R.jpg`: the far top now rises and falls in rounded humps; close to the car little change; the panel is reduced
  to a low band. It still reads as a mass beside the film's row of separate trees.
- `s_33300R.jpg`: the near hedge's skyline shows rounded crowns with notches; the faces are still 2-6 m faceted masses.
- `s_36660R.jpg`, `s_1820L.jpg`, `s_2920L.jpg`, `s_32850R.jpg`: the top is above the frame or far off; no visible change.
- `s_9590R.jpg`: clipped hedge, deliberately untouched. `s_59580L.jpg`: the near left is a grass bank, not a hedge, so
  no change (the 2022 car frame there is mistimed, at Governor's).
- `s_58870L.jpg`, `s_12235R.jpg`: the height questions below.

### Two heights for the data owner (SEEN; not changed here, survey data is being re-placed)

- **Signpost Corner 58,870 L:** 2022 car film 3,183.2 s (about 58,800) shows a tall clipped hedge on the left ending
  before the junction; 3,185.8 s (58,840) and 3,187.7 s (58,870) show a grass bank of about 1 m with daffodils and a short
  stone-faced piece, no hedge. The model draws a 3-4 m hedge bank there. Suggest: end the tall hedge at about 58,820 and
  a 1 m grass bank 58,830-58,880 L.
- **Ballacraine 12,235 R:** 2022 car film 755.2-757.8 s shows a low clipped hedge of 0.8-1.0 m on a red-kerbed bed in
  front of the white cottage; the model shows a rounded mass of about 2 m. Suggest 1.0 m, clipped.
- The 2023 onboard frames at both places are misaligned (the alignment is being redone): the car film is the witness.

### What is left (ESTIMATED until driven)

- The faces are still faceted masses 2-6 m long; the skyline is rounder only where the top is in view (from 15 m on).
  The next step for the face is more points in the face itself, now affordable from the triangles the far side saved.
- `far_merge: false` with the skyline on is not a supported combination (the old far face would not meet the new ridge).
- The lap build must show: Hedges triangles not up in any view; alpha at the five places as 0.40.8; height misses not up;
  `walls_on_pad --kinds Hedges` and the collision report's hedge triangles unchanged or down.

## Round 4, fourth part: what makes them blocky, measured; brighter bushes, wandering rows (T-091, 19 Dec 2026)

Chris after driving 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". Three parts of
geometry each called their result "modest" or "subtle", so this part first measured what differs. Frames and sheets are
private in `work/hedge_face/` (`films/`, `sheets/`, scripts `lum.py`, `sheet.py`, `measure.py`); nothing from them is
committed.

### The look study (SEEN, MEASURED)

Places: 33,300 R, 18,500 R, the narrow wooded stretch 9,050-9,200 R, 26,750 L and the clipped garden privet at 975 L
(Bray Hill). Frames: 2023 onboard (675.6, 387.8, 186.6-189.6, 549.7, 31.5 s), 2022 car film (1,904.1, 1,094.0, 578.1-585.9,
1,553.4, 92.4 s), 2025 360 lap (yaw 39 ahead and the side, 2,186.6, 1,342.3, 827.7, 1,799.8, 292.1 s; times interpolated
from the T-108 anchors, ESTIMATED +-1 s). Beside them: Chris's own game stills of 0.39.1 (`out/capture/drive_20261218_2056`,
c005_023 at 3,137 m and c017_005 at 18,452 m) and offline renders of section builds of this branch's base (= lap 0.40.11)
at 0.9 m on the road's heading. The measure: the mean luma of a box on the hedge face over that of a box of road in the
same frame (exposure cancels), the spread p90/p10, and the spread of a blurred copy (bush scale).

| | hedge / road | p90 / p10 | bush-scale spread |
| --- | --- | --- | --- |
| Films, 9 frames at the five places | 0.44-0.85 (median 0.66); 0.22 once (2023, 33,300 R in deep shade) | 2.1-4.1 | 0.19-0.51 |
| Clipped privet 975 L (360 lap) | 0.44 | 2.1 | 0.29 |
| Game, 0.39.1 (3,137 L, 3,137 R, 18,452 R) | 0.27-0.30; same frames: tree crowns 0.78, sunlit verge 0.62 | 2.2-3.5 | 0.23-0.43 |
| Offline renders, 0.40.11 (33,300 R, 18,500 R) | 0.24-0.26 | 1.9-2.0 | 0.15-0.16 |

The differences, ranked by how much each makes the hedge read as a block from the driver's eye at speed:

1. **Value: the hedge is the darkest thing on screen.** In the game the face is about 0.28 of the road where the films
   give 0.44-0.85; the game's own tree crowns are 0.78 and its verge 0.62 in the same frames. A dark, even mass reads as a
   solid; the films' hedges are lit leaves. (SEEN in the game, not only offline; the offline renderer agrees, 0.24-0.26.)
2. **Light and shade bush by bush:** the films show lit crowns and dark hollows and joins 1.5-4 m apart, warmer and
   bluer greens from plant to plant (hue spread 0.02-0.06 against 0.01-0.02 in the game). The model's light is either
   leaf-scale (the texture) or row-scale (foot dark, top lit), nothing in between.
3. **Long straight creases and facets:** the face's rows (foot, bulge 0.45, shoulder 0.78, top edge) are level, so the
   folds between them run as straight lines the length of the hedge (game still 18,452 R; renders 33,300 R, 9,050 R).
4. **The ragged top:** grass, bramble and thorn tips against the sky (2023, 33,300 R and 18,500 R). The model's top is the
   fringe strip and round 3's breakers; tried here as tip cards and not kept (below).
5. **Texture scale:** at 4 m the game shows single leaves 8-15 cm across; in the films at speed no leaf resolves. Second
   order next to 1 and 2, and the leaf masses of `hedge_face_v3` shrink with it: not changed.
6. **Face relief** (bushes standing in and out): present since round 3; at 1 m it would cost 15-33 % of hedge triangles
   (a new row of points), more than part 3 saved; the cheap half of it is 3.
7. **The foot:** a stone face under some banks (33,300 R, 2023), long grass over it elsewhere: data and verge growth (T-012).
8. Clipped against uncut: already drawn apart (clipped slabs, square ends); the privet at 975 L reads right in shape.

### What changed (each on, each with its own switch)

| Switch | What it does | false |
| --- | --- | --- |
| `scenery.hedges_r4.bush_light` (`pipeline/hedge_bushes.py` `tone`, `tone_field`) | Each bush its own value (+-0.4, about 2-4 m apart, the joins darker) and hue (+-0.10 along warm / blue-green, 4-9 m); each row lifted toward the leaf texture's own colour (foot 0, bulge 0.1, shoulder 0.25, top edge 0.35, crown 0.4, more on lighter bushes); the road face's and top's shading normals turned toward the sky (up 0.65, face 0.4, geo 0.3, were 0.25, 0.45, 0.35); the fringe toned with the crown. Clipped hedges: value and hue x0.3, lift and normals in full. Vertex colours and normals only | the face's colours and normals as lap 0.40.11 |
| `scenery.hedges_r4.row_wander` (`draw_rows`) | The bulge and shoulder rows of an uncut hedge's road face rise and fall by up to 9 % of the height, smoothly over 1.4-2.8 m, so the creases are not level lines. Heights only: the plan, the top and the crown as they were | the rows as lap 0.40.11 |
| `config/materials.yaml` `texture_budget.hedge_face_v4` | The hedge albedo x1.45 in linear light ([62, 76, 44] -> [74, 91, 53]) and the fringe's leaf grade 0.085 -> 0.123 with it. A hedge entry of materials.yaml, needed: the vertex colours were already 0.85-1.0 on the upper face (p90 0.96), so they cannot lift the value much | the 0.40.11 maps |

**Tried and not kept: `ragged_top`**, a single card of grass, bramble or hawthorn from the shrub atlas every 1.6-3.2 m on
the road side of the crown, 0.35-0.65 m and then 0.6-1.0 m tall. Offline at 18,500 R the grass hardly showed above the
fringe and the hawthorn cards read as dark stickers on the crown (as round 2 found for single top bushes). Its alpha was
about +15 % of the fringe's. Removed from the code.

### Proofs (section builds hf_h 32.6-34.0, hf_a 18.2-18.8, hf_i 8.8-10.0, hf_j 59.3-59.95, hf_k 26.4-27.1, hf_g 0.7-1.4 km)

- Both scenery switches false: `scenery.obj`, `track.obj`, `lod1.obj` byte-identical to the base (= 0.40.11 code) on all six.
- On: `track.obj` (RaceSurface, paint, line) byte-identical to the base on all six.
- `Hedges` and `Shrubs` triangles, every section's worst 180-degree view (station, triangles, Hedges, Shrubs): unchanged
  on all six (e.g. hf_h 21,080 / 38,034; worst view 32,850: 321,531).
- `alpha_cost` at the standard places, all kinds: unchanged to the third decimal (32,850 14.915; 33,300 5.856;
  18,500 2.457; 9,590 3.727; 59,580 13.995; 59,700 15.977).
- Hedge plan footprint (`collision.footprint` of every Hedges object): no new area on any section (hf_h 3,815.5 -> 3,815.4 m2).
- Hedge vertices more than 0.1 m inside the edge line where the road is under 7.5 m: 0 on all six (worst +0.05 m).
- Film check heights: every cell's built height identical (max change 0.000 m over 838 cells); misses 6 = 6.
- Texture memory: the same map sizes (+0 MB).

### Measured result (offline, hedge face luma / road luma; the same boxes before and after)

| Place | Before | After | Mean sRGB |
| --- | --- | --- | --- |
| 33,300 R (in the hedge's shade) | 0.24 | 0.30 | 39 -> 50 |
| 18,500 R (shade) | 0.25 | 0.34 | 42 -> 56 |
| 32,850 R | | | 34 -> 48 |
| 9,050 R | 0.35 | 0.41 | 55 -> 64 |
| 26,750 | | | 45 -> 51 |
| 9,590 R (clipped, sunlit) | 0.65 | 0.73 | 102 -> 115 |

At 33,300 and 18,500 the vertex colours and normals alone (old maps) gave 0.24 -> 0.28 and 0.26 -> 0.30; the albedo the
rest. The bush-scale spread measured the same before and after (0.13-0.18): the bushes' tones show in the renders as
patches along the face (9,050 R) but are small next to the light's own gradient across a face in shade.

### Sheets (private; films | before | after, centre and side screen at 0.9 m): `work/hedge_face/sheets/`

`s_33300R.jpg`, `s_18500R.jpg`, `s_9050R.jpg`, `s_26750L.jpg`, `s_9590R.jpg`, `s_975L.jpg`. Honest reading: lighter and a
little less even everywhere, the creases at 9,050 R and 33,300 R now wave instead of running level; **still a faceted
mass, not yet a hedge bank of separate plants**, at 33,300 R, 18,500 R and 9,050 R. 975 L and 9,590 R (clipped): a
brighter slab, the right shape.

### What the game may show differently, and what is left (ESTIMATED until driven)

- The offline renderer has its own sun and sky. The game lights foliage cards brighter than an opaque face; the up-turned
  normals should gain more in the game's sky light than offline. Sunlit hedges (9,200 R, 9,590 R) were already yellow-
  green offline and are brighter now: check for lime on the drive. If too bright: `hedge_face_v4` off keeps the rest.
- Still to do, in order: (a) the face's facets, which need bushes with their own form in the geometry and more than 2 m
  points (+15-33 % hedge triangles as measured above: Chris's or the coordinator's call against the fps budget);
  (b) a ragged top that does not read as stickers: a fringe texture with grass and thorn tips drawn in it (no new cards);
  (c) the stone face and grass at the foot (33,300 R) as data and verge growth.
- The lap build must show: Hedges and Shrubs triangles and alpha at the standard places as 0.40.11; height misses not up;
  `walls_on_pad --kinds Hedges` unchanged; and the drive, hedge brightness against the trees and verge.

## Round 4, fifth part: bushes with their own shape (T-091, 19 Dec 2026)

Chris, 19 Dec: "Go ahead with the hedge bush shapes" (the fourth part's item (a)). Frames, renders and sheets are private
in `work/hedge_shapes/` (`films/`, `sheets/`, scripts `sheet.py`, `measure.py`, `fpdiff.py`, `hview.py`, `section.py`);
nothing from them is committed. Section builds of this branch's base (= lap 0.40.12 code): hs_h 32.6-34.0, hs_a
18.2-18.8, hs_i 8.8-10.0, hs_k 26.4-27.1, hs_b 1.85-3.3, hs_j 59.3-59.95, hs_g 0.7-1.4, hs_d 31.3-33.4 km (the densest
hedge view of the lap).

### What makes ours a mass and theirs a row of plants (SEEN, MEASURED)

Films (2023 onboard, 2022 car film, 2025 360 lap) beside offline renders at 33,300 R, 18,500 R, 9,050 R, 26,750 L and
3,137 L and R, and cross-sections of the built hedge (`section.py`):

1. **The plants part at their crowns.** In the films a hedge breaks every 1.5-4 m into plants with dark gaps between
   them, widest at the top (18,500 R: sky between hawthorn crowns, stems below; 33,300 R: leaf clusters with deep shade
   between), merging toward the foot and the bank. Ours was one surface: every 2 m point two or three flat quads, and
   round 3's masses spanning several points, so planes 4-10 m long ran on across several bushes (render 33,300 R).
2. **The tent ridge.** MEASURED at 18,500 R: top edge 2.82 m, ridge 3.20 m, 0.53 m further in. From the eye at 0.9 m
   and 4-5 m away that crown slope is in view and lit from above: a light band over the darker face, split from it by
   one long crease (the top-edge row) and topped by the fringe card. The films have no such two-tone band: each crown is
   lit on its own top and shaded under it.
3. **The shoulder crease** (0.78 of the height) ran level-ish the length of the hedge (row_wander only waved it).
4. **The top** is the fringe card on the centre line, continuous; in the films separate crowns against the sky.
5. Seen along the hedge (the rider's view), any notch in the face is mostly hidden behind the bush in front: what shows
   is each bush's near flank, its outline at the top and its shadow on the verge.

### What changed: `scenery.hedges_r4.bush_shapes` (`pipeline/hedge_bushes.py` `bush_joins`, `_draw_shaped`)

On every uncut hedge drawn with the skyline (clipped hedges stay slabs; far hedges untouched):

- The shoulder and top-edge rows at the skyline's 1 m points (were 2 m); the foot and the bulge keep their 2 m points
  (`fine_bulge: false`; true puts the bulge at 1 m too, +2 triangles per 2 m).
- The joins between bushes are the skyline's dips, 2-4 points apart (`width_n`), so each notch runs down from a dip of
  the top. Each bush is round in plan from join to join; at a join the face is drawn in `depth_m` 0.35-0.6 m toward the
  hedge's middle (at most `depth_share` 0.8 of the road-side half-width, never within `clear_m` 0.12 m of the crown):
  the full depth at the top edge, 0.6 of it at the shoulder, none at the bulge (`rows`), as plants part at their crowns.
  Some bushes stand back as a whole (up to `setback_m` 0.12 m).
- The shoulder and top edge lower toward each join (`arc` 0.12 and 0.18 of the face's height), so the creases under the
  crown's slope are rows of humps; the ridge, the hedge's height, is not touched.
- Shading: each face's normals bend along the hedge across its bush (`bend` foot 0.2, bulge 0.4, shoulder 0.8, top edge
  1.2, crown 1.0) and split at the joins (two faces meeting at a join carry different normals), so each bush is lit on
  one side and shaded on the other; vertex colour darker toward the joins (`join_dark` 0.1, 0.25, 0.5, 0.6, 0.55 by row).
- Every point is the old face's point at that station drawn in, never out. `false` = the face as lap 0.40.12.

Tried first and not kept (sheets `t1`-`t4` in `work/hedge_shapes/sheets/`): the notch full depth from the foot up with
the bulge at 1 m (+6 triangles per 2 m, +33 % hedge triangles on hs_h): the lower face read as dark stone blocks, the
top unchanged, the inverse of the films; then the notch moved up (rows 0, 0.8, 1.0): faint vertical bands only, the
crease under the crown still one line; the arcs on the shoulder alone hardly showed. The top-edge arcs and the dark
crown at the joins are what made the bushes read at 10-40 m.

**Not done: the ragged top (item 2).** Grass and thorn tips belong in the fringe texture (`pipeline/leafart.py`
`fringe`), which is outside the edge lane's files, and `texture_budget` has no key for it. Without new cards the fringe
can only be re-graded. Left for a session that may change `leafart.fringe`; the fringe also still runs on unbroken over
the joins (its points are 2 m apart), which keeps a continuous band along the top.

### Proofs (eight section builds)

- `bush_shapes` false: `scenery.obj`, `track.obj`, `lod1.obj` byte-identical to the base on all eight.
- On: `track.obj` (RaceSurface, paint, line) and `lod1.obj` byte-identical to the base on all eight.
- Collision footprint (`collision.footprint` of every Hedges object, grown 0.05 m): smaller on every section (hs_h
  3,815.4 -> 3,732.9 m2, hs_d 6,409.4 -> 6,249.2); the 0.19-0.68 m2 of area the base has not (78-301 slivers a section,
  `fpdiff.py`) lies nowhere nearer the road than the old outline there: 0.0000 m2 on all eight.
- Hedge vertices more than 0.1 m inside the edge line where the road is under 7.5 m: 0 on all eight (worst +0.05 m,
  as before).
- Film check heights (`tools/film_check.py --heights-only`, 1,064 cells on seven sections): 82 cells changed, 70 down,
  12 up, mean -0.04 m, max -0.25 m (26,730 L, a 3.6 m hedge), none by more than the skyline's own amplitude there
  (0.2 x the height, 0.15-0.6 m); misses 12 = 12.
- Alpha cover (`tools/alpha_cost.py`): unchanged to the third decimal at 32,850 (14.915), 33,300 (5.856), 18,500
  (2.457), 9,590 (3.727), 59,580 (13.995), 59,700 (15.977).
- Objects: the same on every section (Hedges 3-9 a section, all objects 263-770 unchanged). Textures: none changed.

### Cost (MEASURED on the sections; the lap ESTIMATED from them)

| Section | Hedges triangles | Worst 180-degree view (station: triangles, Hedges) |
| --- | --- | --- |
| hs_h 32.6-34.0 | 21,080 -> 25,752 (+22.2 %) | 32,850: 321,949 -> 326,057; 19,068 -> 23,176 |
| hs_a 18.2-18.8 | 5,404 -> 6,880 (+27.3 %) | 18,450: 123,194 -> 124,290 |
| hs_i 8.8-10.0 | 14,386 -> 16,478 (+14.5 %) | 9,050: 325,669 -> 327,505 |
| hs_k 26.4-27.1 | 8,416 -> 10,500 (+24.8 %) | 26,650: 228,194 -> 229,886 |
| hs_b 1.85-3.3 | 7,848 -> 9,948 (+26.8 %) | 2,100: 421,145 -> 423,189 |
| hs_j 59.3-59.95 | 17,810 -> 22,666 (+27.3 %) | 59,300: 325,153 -> 330,009 |
| hs_g 0.7-1.4 | 7,072 -> 8,612 (+21.8 %) | 700: 346,128 -> 347,668 |
| hs_d 31.3-33.4 | 36,178 -> 44,122 (+22.0 %) | 32,300: 476,721 -> 484,201; Hedges 34,196 -> 41,676 |

- 1.86 triangles per metre of uncut skyline hedge (18,820 over 10,132 m on seven sections). The lap has 56,470 m of it
  (lap 0.40.11 build stats): +105,000, near hedge triangles 476,372 -> about 581,000 (+22 %). Far hedges 128,188, as
  they were.
- The densest hedge view of the lap is 32,300 m (lap 0.40.11: 38,062 hedge triangles; the 30-35 km block's worst
  view, 32,250 m, 573,801 triangles): about +8,400 there, so that view about 582,000.
- 2,000-2,500 m (the one stretch under the fps floor): nothing beyond the rule every hedge gets. On hs_b the view at
  2,000 gains 1,252 hedge triangles (4,812 -> 6,064), the 2.0-2.5 km maximum 2,044 (2,100 m: 7,392 -> 9,436). On the
  lap the 2,000 m view holds 14,958 hedge triangles of 1,030,439: about +3,300 to +4,000, so about 1,034,000 (69 % of
  the 1.5 M budget). Objects unchanged.

### Sheets (private; films above, base and on below, centre and side screen at 0.9 m): `work/hedge_shapes/sheets/`

`s_33300R.jpg`, `s_18500R.jpg`, `s_9050R.jpg`, `s_26750L.jpg`, `s_3137L.jpg`, `s_3137R.jpg`. Honest reading:

- 33,300 R: from 10 m on, the face reads as a row of rounded bushes with dark joins, and the hedge's shadow on the road
  is scalloped; within 5 m the near flanks are large panels, still faceted.
- 18,500 R: vertical light and dark bands and humps under the crown's slope; the lit crown slope and the fringe above
  it still a continuous band, so the hedge still reads as one tall mass, not the films' separate hawthorns.
- 9,050 R: little change near (the lit crown and fringe dominate); a little lumpier down the road.
- 26,750 L: the left hedge is not a skyline hedge and does not change. The right-hand hedge down the road changes
  most of all the places: a row of separate lumps where the base drew one slab with a level crease.
- 3,137 L: the upper face breaks into bushes with dark gaps; a pale triangular facet low in the face (in the base too)
  is larger. 3,137 R: the garden hedge is clipped and does not change.

So: a row of plants at 10-40 m on the uncut hedges; still a mass up close and wherever the lit crown slope and fringe
dominate. **What more would buy (ESTIMATED):** the fringe broken at the joins (it runs on the centre line at 2 m points;
1 m points that sink at the joins would cost about +4 Shrubs triangles per 2 m, no alpha); the crown's slope drawn in
at the joins too (moves the ridge: film-check heights to re-prove); the bulge at 1 m (`fine_bulge`, +2 per 2 m, about
+33 % in all with the rest).

### What the lap build must show

Hedges triangles about 581,000 near (+22 %), far 128,188; objects as 0.40.12; alpha at the standard places as
0.40.12; height misses not up; `walls_on_pad --kinds Hedges` unchanged; the worst view (2,000 m) about 1,034,000. In
the drive: the hedges at 18,450 R, 33,300 R and 3,137 at speed, whether they read as rows of bushes or as stone
blocks; the dark joins not too dark in the game's light (`join_dark` lower if so); lime or pale facets on sunlit hedges.

## Round 4, sixth part: the lower face without panels (T-091, 19 Dec 2026)

Chris after 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". After the fifth part the
hedge read as a row of bushes from 10-40 m, but within 5-15 m of the eye (0.9 m) its lower face still read as a row of
flat upright panels with hard vertical joins, a grey sheen and a straight shelf over them. Switch:
`scenery.hedges_r4.lower_face` (code `pipeline/hedge_bushes.py` `_lower_rows`, the sprays in `scenery._wall`).
`false` = the lower face and sprays as the base of this part (commit 9cc5e48, lap 0.40.16's base). Work files, renders and
sheets are private in `work/hedge_face2/` (scripts `view.py`, `meas.py`, `kinds.py`, `sheet.py`); nothing from them is committed.

### What the films show (SEEN)

- 33,300 R, 2023 onboard 675.6 s: the hedge stands at the road's edge; its lower face is one dense leafy surface (ivy,
  bramble, broad leaves of several sizes) down to the ground, darker toward the foot with deep shade pockets, no vertical
  joins; the foot meets the tarmac in an uneven strip of dark litter and grass. The 2022 car film (1,904.1 s) shows the
  same side as a tall dark ivy-clad bank and hedge.
- 18,500 R, 2023 onboard 387.8 s: a grass and fern bank about 0.6-1 m in front; above it hawthorn in blossom whose lower
  part is dark recesses with stems showing; ferns and tall grass break the line where bank and hedge meet.
- 9,050 R, 2023 onboard 186.5 s and 2022 car film 578.1 s: a wooded stretch; the right-hand growth is a continuous leafy
  wall to the ground in dappled light, again with no joins.
- In none of the frames is there a level line across the face or a vertical seam every few metres.

### What made the panels (MEASURED: close renders at 0.9 m aimed 0.7 m up the face 3, 6 and 12 m ahead; one cause off at a time)

The measure (`meas.py`): the hedge's own pixels (object kind from a ray-cast grid) 0.15-1.3 m above the road, 3-20 m
from the eye. *uni*: share of the face within 10 % of its median tone (blurred to bush scale); *sat*: mean saturation;
*vedge*: straight vertical edges, runs of a strong near-vertical tone edge 30 px or more on a 1600 x 900 view, count.

1. **Kinds.** At 33,300 R and 18,500 R the leafy upper hedge is not the hedge body: it is the sprays (`hedge_edge`
   cards, one per 2 m, leaning out of the face from a quarter of the height to the top). The `Hedges` body shows only
   below them, and that is the panel band.
2. **The foot-to-bulge quad** was one flat plane 2 m wide and 1-1.6 m tall (33,300 R: foot -0.15 m at 3.79 m from the
   centre line, bulge 1.50 m at 3.77 m: upright).
3. **Seams at the 2 m points:** the fifth part bent and darkened each corner by the bush of the polygon it lay in, so two
   quads meeting at a 2 m point carried different normals and tones. `bush_shapes` off at 33,300 R, 6 m: straight
   vertical edges (runs of 15 px) 433 -> 109 px, tone step p90 between 0.25 m bins 13.9 -> 7.5 %. `--faceted` (no
   smoothing at all) gave 133 px: the seams were the shading, not the shape.
4. **Sky sheen:** the face's shading normals leaned to the sky (`bush_light` up 0.65), so at the grazing angle the
   driver sees each plane mirrored the sky as one even grey sheen, strongest in sun (shadows off: tone step p90 18 %,
   vedge 860 px), over a foot darkened in vertex colour (x0.72); without vertex colour the face read leafy and even
   (render `x_novcol`): the darkened diffuse let the sheen dominate. Saturation 0.36 against 0.45-0.50 after.
5. **The shelf:** the fringe strip's lowest 0.38 is solid, so each spray's lower edge was a straight line across 2 m
   at a quarter of the height (the line over the panels in every sheet).
6. Not causes: `row_wander` off changed nothing measurable (uni 0.334 -> 0.331);
   `bush_light` off made the face darker but no less panelled (vedge 415 px); the leaf texture's scale and mip were the
   same above and below the shelf.
7. **The dark tents at the foot of a hedge on a sod bank** (33,300 R): `foot_clear` lifts each foot point lying over the
   bank to its surface (0.50 m) and leaves those in front of the bank's toe on the ground (-0.12 m), 2 m apart, so the
   bank's turfed face shows between as dark triangles. Tried: one continuous wandering line at the highest neighbour's
   level (`bank_line`, removed): the bank then showed as a long continuous dark band at 33,300 R and 18,500 R, worse.
   Left as it was.

### What changed (`lower_face`, on)

- The bulge row at the skyline's 1 m points (+2 triangles per 2 m), each point drawn **in** by a smooth relief (0 to
  0.22 m over 0.8-1.8 m; the joins folded in by 0.3 of the notch's depth; dark hollows on about a fifth of the face,
  0.08 m deeper and 40 % darker), its height wandering by 5 % of the face. Never toward the road: every point is the old
  point at its station drawn in.
- One normal and one colour per point below the shoulder (no seam): the real surface (0.45), out (1.0) and up 0.0 at the
  foot, 0.25 at the bulge (were 0.65 of up); the bend across each bush is sin-shaped, nothing at the joins.
- Colour: the bush's tone x 1.6 (foot) and 1.45 (bulge) to keep the face as bright as before without the sheen, join
  darkening by the point's own bush, darker in the drawn-in hollows, blots of +-12 % over 0.6-1.4 m.
- The sprays in two parts: the lower with the strip upside down (its tips at the lower edge, solid at 0.4 of the
  spray's height), the lower edge wandering by +-7 % of the height point by point; the back faces, which look into the
  hedge and are never seen from the course, dropped, so the sprays' triangles and alpha area stay as they were.
- ESTIMATED: every number. Clipped hedges (9,590 R, garden hedges) and hedges without the fifth part's shapes are not touched.

### Measured result (close views, before -> after)

| Place, view | uni | sat | vedge runs (30 px) | hedge / road luma |
| --- | --- | --- | --- | --- |
| 33,300 R, 3 m | 0.326 -> 0.256 | 0.378 -> 0.495 | 0 -> 0 | 0.36 -> 0.34 |
| 33,300 R, 6 m | 0.334 -> 0.292 | 0.358 -> 0.454 | 15 -> 0 | 0.32 -> 0.29 |
| 33,300 R, 12 m | 0.346 -> 0.295 | 0.318 -> 0.425 | 11 -> 0 | 0.29 -> 0.27 |
| 18,500 R, 6 m | 0.407 -> 0.318 | 0.366 -> 0.466 | 5 -> 0 | 0.28 -> 0.31 |
| 18,500 R, 12 m | 0.396 -> 0.315 | 0.345 -> 0.444 | 5 -> 0 | 0.28 -> 0.31 |
| 9,050 R, 6 m | 0.344 -> 0.291 | 0.333 -> 0.450 | 6 -> 0 | 0.44 -> 0.47 |
| 9,050 R, 12 m | 0.401 -> 0.273 | 0.329 -> 0.438 | 6 -> 0 | 0.41 -> 0.45 |

The tone step between 0.25 m bins along the hedge rose at 18,500 R (p90 11 -> 17 %): that is the hollows and blots, a
gradual change, not a seam (no straight vertical edge is left). Brightness: the films' faces are 0.44-0.85 of the road
(0.22 in deep shade at 33,300 R); ours stays 0.27-0.47, about where it was.

### Proofs (section builds f2_h 32.6-34.0, f2_a 18.2-18.8, f2_i 8.8-10.0, f2_j 59.3-59.95, f2_k 26.4-27.1, f2_b 1.85-3.3, f2_c 13.2-14.1 km)

- `lower_face` false: `scenery.obj`, `track.obj`, `lod1.obj` byte-identical to the base on all seven.
- On: `track.obj` and `lod1.obj` byte-identical to the base on all seven (the road untouched).
- Hedge vertices more than 0.1 m inside the edge line where the road is under 7.5 m: 0 on all seven (worst +0.05 m, as before).
- Collision footprint (`collision.footprint` of every Hedges object): smaller on all seven (f2_h 3,732.9 -> 3,668.7 m2);
  the 1.6-7.4 m2 a section that the base has not (filled pockets 0.4 m and more behind the face) lie nowhere nearer the
  road than the old outline: 0.0000 m2 (`fpdiff.py`, f2_h and f2_a).
- Objects: the same on every section. Textures: none changed.
- Film check heights (`--heights-only`, 1,107 cells): the hedges' tops are not moved (max vertex height per cell the same,
  e.g. 13,850 L 2.72 m both), but the check's top is a 90th percentile of the vertices and the fine bulge adds vertices low
  on the face: 254 cells read differently, mean -0.009 m, 90 % within -0.06 to +0.01 m, worst -0.32 m (13,870 L);
  misses 19 -> 18.

| Section | Hedges triangles | Worst view (station: all triangles; Hedges) |
| --- | --- | --- |
| f2_h | 25,752 -> 28,088 (+9.1 %) | 32,850: 326,057 -> 328,199; 23,176 -> 25,230 |
| f2_a | 6,880 -> 7,618 (+10.7 %) | 18,450: 125,712 -> 126,260 |
| f2_i | 16,478 -> 17,524 (+6.3 %) | 9,050: 328,067 -> 328,985 |
| f2_j | 21,892 -> 24,216 (+10.6 %) | 59,300: 331,043 -> 333,367 |
| f2_k | 10,500 -> 11,542 (+9.9 %) | 26,650: 230,354 -> 231,202 |
| f2_b | 9,788 -> 10,826 (+10.6 %) | 2,100: 424,041 -> 425,051 |
| f2_c | 7,486 -> 8,006 (+6.9 %) | 13,450: 310,633 -> 310,913 |

Shrubs triangles: within +0.7 % (f2_h +262, the split sprays' mesh; others 0 to +-8). 0.93 hedge triangles per metre of
shaped hedge (9,044 over 9,746 m): on the lap's 56,470 m about +52,400, near hedge triangles 582,168 -> about 634,600
(+9.0 %). The 2,000 m view: +614 in the section, about +1,600-2,000 on the lap (about 1,036,000 of 1.5 M).

`alpha_cost`, all kinds, base -> on: 32,850 14.915 -> 14.989 (+0.074, the sprays); 33,300 5.942 -> 5.938; 18,500
2.796 -> 2.795; 9,050 9.853 -> 9.857; 9,590 3.752 -> 3.750; 26,750 8.570 -> 8.567; 3,137 3.919 -> 3.915; 59,480
6.550 = ; 59,580 14.032 -> 14.031; 59,610 15.591 -> 15.590; 59,700 16.141 -> 16.136; 59,850 16.519 -> 16.516; 2,000,
2,250, 2,500 unchanged (10.369, 9.684, 8.583); 13,500, 13,700 unchanged, 13,850 12.458 -> 12.451.

### Sheets (private; films above, before and after below, then the close view at 6 m): `work/hedge_face2/sheets/`

Honest reading (offline renderer; the game's IBL to be judged on the drive):

- `s_33300R.jpg`: the panels, their grey sheen and the shelf are gone at 3-15 m; the lower face is one leafy surface that
  folds in and out, closer to the 2023 frame. Dark turf triangles of the sod bank still show at the foot (cause 7).
- `s_18500R.jpg`: the grey band under the shelf is now a leafy face with darker hollows; the inverted spray tips show
  as a faint horizontal row of hanging leaves at about a third of the height (less after the wander, still visible at 3 m).
- `s_9050R.jpg`: the dark flat band with vertical seams is gone; the face is a lighter, even leafy wall in dappled light,
  a little yellow-green in sun (watch for lime on the drive).
- `s_9590R.jpg`: clipped hedge, unchanged (lime check: the same as before).
- `s_3137L.jpg`, `s_26750L.jpg`: small changes on the uncut hedges; the garden and left hedges are not shaped hedges.
- `s_59480L.jpg`: the hedge stands on a stone-faced bank, its face above the eye; almost no change. The masses on top
  still read as blocks: not this part's lower face.

### What is left (ESTIMATED until driven)

- The foot of a hedge on a sod bank at the kerb (33,300 R): the bank's turf triangles. The next lever is the bank's own
  face (growth cards over its top line, or its texture), not the hedge.
- Up close (3 m) the face is still one textured surface with relief of 0.1-0.3 m; the films show depth of a metre and
  stems. The next lever would be a few sparse stem-and-shadow cards in the lowest metre (alpha, about +0.1-0.2 screens
  at 33,300 R by estimate) or a hedge face texture with dark holes in its lower band (texture build, `textures.py`).
- The inverted spray tips at about a third of the height: a fringe texture with a ragged lower edge of its own
  (`leafart.fringe`) would remove the row; it needs a texture build.
- The lap build must show: near hedge triangles about 634,600 (+9 %), far as 0.40.16; objects unchanged; alpha at the
  stations above unchanged within 0.1; `walls_on_pad --kinds Hedges` unchanged; the film check's height misses not up.

## Hedges behind the race barriers; the Conker Fields' and Bishopscourt's edges (T-049, 19 Dec 2026)

Branch `hedges-barriers`. Four switches in `config/course.yaml` `scenery`, each false = lap 0.40.16:
`hedges_behind_barriers`, `conker_edges_t049`, `bishopscourt_edges_t049`, and `newer_film_keeps_look`.

### Hedges, fringes and shrubs inside the race barriers (`hedges_behind_barriers`)

**Diagnosis.** `scenery.py` draws hedges, their leafy fringes (`hedge_edge`) and the hedge and verge shrubs before the
dressing draws the race barriers. T-042's guard (`clear_barrier_faces`, `keep_barriers_clear.solid: setback`) bends a
hedge's mass back only to 0.03 m behind a barrier's *road face*, so the hedge stood inside the barrier's depth, and a
face whose top corners stood above the barrier, in front of it, was left where it was: the face then ran through the
barrier's top and face (the "holed" air fence). Slice 4's footprint test, made a tool here
(`tools/hedge_barrier_check.py`, from `work/race_dressing_4/intrude.py`): every Shrubs and Hedges corner inside an air
fence's, bale's, block's or printed board's plan footprint, below its top.

**The films.** SEEN 2023 onboard 1,241.0 s (Governor's Dip: the Arai boards in front of the bushes), 192.6-193.2 s
(Greeba Castle 9,325-9,350 R: the blue air fence against the bank, the growth behind and over it), 815.8 s and 829.1 s
(the red boards before Ramsey with the bank's growth leaning over them), 827.7 s (39,835 R: the air fence against the
rock and ferns): the barrier always stands in front, the hedge behind it, its top over it.

**The cure.** After T-042's guard (same call, LOD0 and LOD1), every Hedges and Shrubs corner inside a barrier's
footprint, or up to `front_m` (0.6 m) road-side of it, and no higher than `full_m` (0.3 m) above the barrier's top, is
moved along the road's normal, away from the road, to `gap_m` (0.05 m) beyond the footprint's back edge; from `full_m`
to `full_m + taper_m` (0.6 m) over the top a falling share, so the hedge's top leans over the barrier with no step.
Corners are moved, never cut: no hole, no cut face, no triangle added or removed. A corner whose way out is longer than
`max_push_m` (1.5 m: a barrier across the road's line) stays and is counted. `build/<section>/barrier_footprint.csv`.
ESTIMATED: the margins.

**Section builds** (base `grip-and-events` ae27f7b; inside = corners in footprints, `tools/hedge_barrier_check.py`):

| Section | Before: inside (Hedges_hedge / Shrubs_hedge_edge / veg_shrubs) | After | Moved | Max move |
| --- | --- | --- | --- | --- |
| Governor's 59.3-59.99 | 76 (34 / 2 / 40) | 0 | 214 | 0.6 m |
| Greeba 9.2-9.8 | 159 (38 / 57 / 64) | 0 | 850 | 0.8 m |
| Milntown 36.3-37.0 | 56 (12 / 0 / 44) | 0 | 162 | 0.85 m |
| Ramsey approach 39.2-40.0 | 455 (55 / 4 / 396) | 2 (veg_shrubs, 39,860 R, 1.3 m under the fence's top, hidden in it) | 1,763 | 1.2 m |
| Conker Fields 35.3-36.6 | 2 (0 / 2 / 0) | 0 | 2 | 0.2 m |

- Faces and triangles unchanged in every section (only corners move): no hedge triangle, card or alpha added.
- Collision: Hedges collide (CollTarget). Their nearest corner to the road per 1 m bin moved outward only, never toward
  the road (Governor's 7 bins up to 0.25 m, Milntown 1 bin 0.10 m, Greeba 32 bins up to 0.64 m, 39.2-40.0 25 bins up to
  0.27 m), always behind the barrier, which carries its own collision (`collision.py` SOLID RaceDay).
- Switch off: the section builds byte-identical to the base (all OBJ, CSV, rf2 files; only `build_info.yaml` and the
  preview differ). On: only `scenery.obj` differs; `track.obj` (RaceSurface) identical.
- Governor's holed fence (59,860-59,875 L in lap 0.40.15's render): it was the Nook island's air fence and its clipped
  shrubs; slice 4 (merged for 0.40.16) clipped that fence (`slice4_clip`) and keeps the island's shrubs out. In the
  base section build there is no air fence there and the footprint test finds nothing at 59,796-59,880.
- Milntown 36,615-36,656 L (the hedge under a metre from the edge): the hedge's face stood only 0.1 m into the fence;
  it goes 0.1 m back, the fringe with it. The 2023 frame at 742.4 s shows no barrier on the left at 36,600-36,630 (the
  hedge to the kerb): whether the fence stands there is the dressing's question, listed for it.

### The Conker Fields (`conker_edges_t049`)

`survey_edge_fixes` (the 2023 rows, rank 5, outranked the 2022 car film's):

- 35,679-36,016 R: `sod_bank` 0.9 m, a hedge's growth on its top to 1.2 m (`top: 1G~1.2~@0.9@`) and post-and-wire on
  it, faced in stone and ivy (the fix's note, read by `verdure.traits`). SEEN car film 2,022.4-2,036.8 s (April: the
  low dark stone and ivy faced bank, timber posts and wire on top), 2023 725.0-730.2 s (June: the same bank under thick
  leafy growth to about 1.2 m, posts on top, spectators behind). A first try without the top growth (bare bank with
  sparse cards) read too bare against June; this one reads as both films' bank. Was a 1.5 m clipped hedge.
- 35,720-35,795 L: `railings`, dark (`trim_black`), 3.6 m out (1.1 m behind the avenue's trunks at 2.5-2.6 m). SEEN 2023
  725.7 s, car 2,024.4 s.
- 35,797-36,061 L: `fence_timber` open post-and-rail (`rp`), 3.0 m out, in the great trunks' line. SEEN car
  2,028.9-2,036.8 s (brown posts and rails, cattle behind); the 2023 frames at 727.4-730.2 s show a low fence there too.
- ESTIMATED: ends +-6 m, set-backs, heights. The railings are drawn with rails only (no dog bars).
- Section 35.3-36.6: Walls +2,972 faces, Hedges -1,068, Shrubs +2,728, Trees -225 (the canopy trees on the old hedge),
  RaceDay pieces placed against the new edge (same faces). RaceSurface identical; switch off byte-identical.

### Bishopscourt (`bishopscourt_edges_t049`, `newer_film_keeps_look`)

- **The brown slab, 25,180-25,198 L.** What drew it: `_survey_edges`' newer-film pass. Harrison's row (2025, med)
  "timber post-and-rail fence on grass verge" (426.8 s) takes the cell from the 2023 row's open lawn (fences come and
  go), but the pass wrote the cell with no look of its own (`""` for the top flags), so `fence_timber` fell through to
  the solid close-board panel, 1.15 m. Lap-wide fix (`newer_film_keeps_look`): the newer row keeps its own fence look
  (open post-and-rail, pickets, white, hedge behind) and railing paint. Up to 13 Harrison rows (615 m) can be affected:
  railings at 56-71 R, 1,101-1,133 R, 2,872-2,921 R, 14,326-14,370 R, 23,140-23,155 R, 27,485-27,525 L, 32,398-32,434
  L, 37,384-37,442 L, 37,984-38,063 R, 38,011-38,056 L, 38,470-38,553 R; timber rails at 20,762-20,861 R and here
  (only where they win a fence cell; the build's `newer_film_look_cells` counts them: 3 in this section).
- **Fixes:** 25,176-25,194 L open post-and-rail on the grass (2 m); 25,194-25,313 L a low mortared slate rubble wall
  0.9 m with a flat slab coping (`top: @0.9@`, the coping from the fix's words); 25,343-25,365.7 R and 25,368.3-25,386 R a
  low stone wall of 1.0 m behind a grass strip, on the glen gate piers' line (T-112, 25,367 R, 1.6 m out, 1.4 m apart),
  stopping at each pier; the 2023 "gravel apron" opening (25,342-25,388 R) dropped (`survey_opening_drops`).
  SEEN car film 1,461.9-1,472.0 s, 2023 onboard 522.0-525.1 s (the frames listed in the config). ESTIMATED: ends +-5 m,
  heights, the right wall's line.
- Section 24.9-25.9: the slab gone (an open fence at 5.7 m); the left wall drawn about 0.3 m lower than before (1.10 m
  including its footing, was 1.40 m); the right side a wall where the apron was. The piers themselves are T-112's,
  merged after this branch's base: not in this section build.

### Left, listed

- The fence at 25,107-25,176 L (the 2023 row, 3-5 m out) and the fixed fence at 25,176-25,194 (2 m) meet with a 2 m jog
  at 25,176; the car film (1,461.9 s) has one line about 2-3 m out. Moving the 2023 row's fence would be a fix of its own.
- 25,313-25,362 L: the 2023 row's wall (mid class) runs on past the fixed stretch; the car film calls it the same slate
  wall. Not in the brief; the next look at Bishopscourt should read it.
- The Conker Fields' right bank hides the post-and-wire on its top under the growth at the rider's eye; the films show
  the posts' tops above it.
- Shrub cards (`veg_shrubs`) of the verge standing in front of a barrier's face are T-042's (cut when in front); one is
  visible at Milntown 36,630 L at the fence's foot in both base and new renders.

## T-049 round 2: the Conker Fields' right bank made neat; Bishopscourt's leftovers (20 Dec 2026)

The coordinator's reading of lap 0.40.17 at 35,679-36,016 R: the bank carried a row of dark, narrow, upright cards and
a ragged top well above the rider's eye. SEEN 2023 onboard 726-730 s: a neat, bright, leafy top at about 1.2 m, the fence
posts' tops standing clear above it. SEEN April car film 2,022-2,037 s: a low dark bank with the posts on top.

**What drew the dark cards** (measured on a section build of 2a6b782, 35,700-35,990 R): the sod bank's own growth in
`_wall`. That was `bank_face_growth` (face clumps), hedges round 4's `bank_seam` clumps and the bank-top clumps, about
400-500 `veg_shrubs` vertices per 10 m. The fix's note ("ivy and bushes") gave them bramble and scrub looks. On top
stood a 1.3 m ragged hedge (the `G` top ignored `~1.2~`). The top of the leaves was 2.1-2.4 m and the fringe 2.4-2.9 m
above the road. The post-and-wire fence was 1.8 m, hidden in the growth.

**Change** (switch `scenery.conker_bank_neat_t049`, ON; `enabled: false` = as lap 0.40.17, byte-identical, proved on
a section build). The fix's top gains `N`. A bank with `N` is drawn as follows:

- **Loose cards.** The bank's `veg_shrubs` cards (face, seam, top) and the hedge's top bushes and foot clumps go to a
  throwaway mesh (`_NeatLayer`), so the random numbers run on. The hedge grows no trees. `_shrubs` puts no gorse clumps
  on the bank.
- **Stone face.** The stone face runs the whole length, up to `stone_share` (0.8) of the bank's height.
- **Ivy.** Ivy patches (the ivy face's leaf look) cover `ivy_share` (0.85) of the face's length, up to `ivy_top_share`
  (0.8) of the height. Each patch's ends come down over `taper_m` (1.5 m), so there are no square block ends.
- **The hedge on top** is clipped, its total to the top's `~1.2~` with its fringe (`fringe_m` 0.05) inside that.
- **The wire fence's posts** have their tops at `post_top_m` (1.55 m) above the ground at the fence line.

ESTIMATED: every number.

**Measured** (98th percentile above the road per 10 m, 35,700-35,990 R):

| | 0.40.16 (clipped hedge) | 0.40.17 | round 2 |
| --- | --- | --- | --- |
| hedge body | 0.9-1.3 | 1.9-2.7 | 1.1-1.2 |
| fringe card (its cover ends about 0.05 m above the body; the card's clear top higher) | 1.2-1.6 | 2.4-3.1 | 1.3-1.4 |
| stone face | none | 0.3-0.5 | 0.6-0.7 |
| fence posts | none | 1.6-1.8 (hidden) | 1.4-1.5 (clear) |
| `veg_shrubs` vertices within 7 m, per 10 m | 0-230 | 340-520 | 0-48 |

**What is left on the bank:**

- A few cards remain on the bank, 0-6 per 10 m, up to 1.9 m once at 35,790. They are `dressing.py`'s woodland edge scrub
  (the objects lane's file, not touched here) and `_clump`s of the base.
- The worst view at 35,550 drops 7,400 triangles. RaceSurface (track.obj) is identical.

**Renders** at 0.9 m eye, rows 0.40.16 / 0.40.17 / round 2 over the 2023 and car frames:
`work/hedges_barriers/sheets/ck2_35752.jpg` and `ck2_35960.jpg`.

**Reading.** It is neat and low, the posts show above it, and no dark upright cards are left. It reads better than
0.40.17 and closer to both films than 0.40.16's hedge in height and fence. Two faults remain:

- The ivy is a darker green than the top, with a visible step between them.
- Where the ivy breaks, the stone face reads as a dressed wall rather than the films' mossy stone.

**Bishopscourt round 2** (switch `scenery.bishopscourt_edges_r2_t049`, ON; false = as lap 0.40.17, byte-identical):

- **25,107-25,176 L.** The post-and-rail now stands on the line it keeps from 25,176. The source is the car film
  1,458.5-1,463.3 s (high, set-back 2), with Harrison 426.8 s also at 2. The 2023 row's "3-5" had drawn it 2 m back,
  giving the 2 m jog at 25,176. The step is now at about 25,105, where the cottage's white pickets (set-back 1) end.
- **25,313-25,362 L.** The low slab-coped wall runs on to the drive's piers at the same 0.9 m (wall with footing
  about 1.05 m above the road, was 1.3). SEEN car 1,469.5-1,470.9 s and 2023 524.5-524.9 s: the same low wall. Only
  Harrison (med) calls it 1.5 m.
- **The piers** (T-112, from the merged base) were checked at 25,350. The left wall ends at the left drive's pier. The
  right wall meets the glen's right pier with no gap or overlap visible at the rider's eye.
- **What the change touches.** VergeL's field, kerb and pavement follow the moved edge, so track.obj changes there,
  but the RaceSurface objects are identical.
- **Sheets:** `work/hedges_barriers/sheets/bp2_25150.jpg`, `bp2_25350.jpg` (and `bpL_25320.jpg`, the base).

## Round 5: the band at Kerrowmoar, the hole at the foot, clipped garden hedges, the Conker Fields' tone (T-091, 20 Dec 2026)

Four follow-ups, each its own switch in `scenery.hedges_r5` (config/course.yaml, the block at the end of `scenery:`),
all ON. `enabled: false` on the block or on a part draws it as lap 0.40.20 did. Code: `pipeline/hedges_r5.py`, hooks in
`pipeline/scenery.py`. Section builds only (32.6-34.0, 33.1-33.5, 35.5-36.2, 13.2-14.1, 59.3-59.95, 8.8-10.0 km); no lap
build, no export, no game run.

**1. The band at 33,300 R (`spray_tone`).** MEASURED on a section build of 33.1-33.5 km, one cause hidden at a time:
hiding the top fringe strip leaves the band, hiding the leaning sprays (`hedge_edge` cards from a quarter of the height
to the top, 0.35 m out) removes it. Round 3 blamed the strip; that was wrong (both share the `hedge_edge` material). The
sprays carried no vertex colour (white) and flat normals tilted to the sky, while the shaped face under them carries the
bush tone of its row, and bush_shapes draws the face in at every join, so the sprays' upper half stood out as a lighter,
scalloped layer. Now each spray corner takes the face's colour at its row (foot, shoulder, top edge) times `gain`
[1.0, 1.0, 1.1] and a normal out of the face turned up by `up` [0.1, 0.2, 0.6]. Tried and rejected: gain 1.45/1.2/1.0
(brighter band), gain 0.8 (dark edge), flat normals (band stays). Vertex colours and normals only.

**2. The hole at the foot, 33,300-33,320 R (`foot_on_bank`).** MEASURED at 33,304 R: the shaped hedge's road foot hung
0.50 m up at 3.99 m from the centre line, its neighbours on the ground. Cause: `hedges_r4.foot_clear` lifts a foot point
over the bank to the bank's surface, read from the bank's profile before `banks_r2.hedge_bank_clear` set the bank's
road-face rings back 0.36 m under the hedge, so the surface was no longer there. Now the foot reads the set-back profile.
After: the three worst points 0.41→0.15, 0.46→0.22, 0.79→0.44 m. Foot points changed (lowered >5 cm), per section:
r5_h 258 (of 263 lifted), r5_k 143, r5_c 35, r5_j 253, r5_i 134; set-back bank runs 1,079 / 784 / 177 / 1,493 / 507 m.
Lap-wide ESTIMATED: every place where a shaped hedge stands on a set-back sod bank (some thousands of points).

**3. Clipped garden hedges (`clipped_material`).** Hedges the survey or films call clipped, in runs of 20 m or more,
draw their body in `hedge_clipped`: the same textures, shader and spec as `hedge`, without the 128 m bush-mass macro
(config/materials.yaml block `hedge_clipped_t091`, after `photo_shrubs`). +1 albedo, `smc_hedge_clipped_Alb` 4096,
22.4 MB; normal, AO and roughness shared. Collision: `hedge_clipped` is in `soft_hedges` and maps to surface `hedge`
only (config/surfaces.yaml), geometry identical, so collision is not stronger. Run lengths per section: r5_h 233.5 m,
r5_k 676.1 m, r5_c 421.0 m, r5_j 0, r5_i 387.2 m.

**4. The Conker Fields' right bank (`conker_tone`).** SEEN 2023 onboard 726.0-729.7 s: one continuous leafy face, no
clear ivy-and-top difference; SEEN car film 2,025-2,035 s: a low, dark bank. The ivy keeps its tint (`ivy_tint` 1.0)
and the bank's stone goes darker and mossier (`stone_tint` [0.6, 0.66, 0.54]); screen luma of the stone rows at
35,960 R about 70→50. 2 stone runs, 8 ivy runs. ESTIMATED: the tint; it may now be a shade too dark and teal.

**Cost** (section builds, base 0.40.20 sources vs round 5):

- Triangles: Hedges, Shrubs and Walls face counts identical in all five sections; worst view unchanged (r5_h 328,199;
  r5_k 199,259; r5_c 311,849; r5_j 333,019; r5_i 328,403).
- Objects: worst view +3 / +3 / +3 / 0 / +4 (the `hedge_clipped` meshes). Lap ESTIMATED +100-180 objects, +2-4 per view.
- Alpha (`tools/alpha_cost.py`), unchanged everywhere: 33,300 5.938; 32,850 14.989; 13,500 14.863; 59,700 16.094;
  59,580 14.015; 35,752 2.634; 35,880 2.369; 9,590 3.750; 9,050 9.857.

**Proofs.** Block off vs base: `diff -rq` identical apart from build_info.yaml (r5_h, r5_k). On vs base: track.obj
identical in all five sections (RaceSurface unchanged); lod1.obj identical apart from r5_k (the Conker stone tint).

**Sheets** (private, `work/hedges_r5/sheets/`, before over after at 0.9 m eye):

- `r5_33300R_band.jpg`: the lighter layer is merged into the face; the dark tents at the foot are gone. Better.
- `r5_33305R_foot.jpg` (walls hidden): the gap under the hedge is smaller; at this distance a small change.
- `r5_33300L_clipped.jpg`: an even clipped face without the macro's mottle, closer to the 2022 car film; a little flat.
- `r5_35752R_conker.jpg`, `r5_35880R_conker.jpg`: little change; the ivy-top step is mostly lighting, not tone.
- `r5_35960R_conker.jpg`: the stone darker and mossier, less a dressed wall; maybe slightly too dark.
- `r5_9590_R.jpg`: the spray band on the tall hedge merged into the face. Better.
- `r5_13500_L.jpg`, `r5_13500_R.jpg`: a sod bank with no shaped hedge; no visible change (no regression).

**Left:** the top fringe strip is unchanged (behind the crown, not the band's cause). Corner-planting clipped domes and
hedges_r2 domes stay in `hedge`. `hedge_clipped` falls in pbr group "other" for the IBL switch (texture lane's files).
The Conker ivy-to-top step is mostly light; a tone change there would not cure it.

**The next lap build must show:** 33,300 R and L, 33,320 R, 33,285-33,305 R at the foot, 9,590 R, 35,752 / 35,880 /
35,960 R; worst-view triangles unchanged, objects +2-4, alpha unchanged, `smc_hedge_clipped_Alb` +22.4 MB, and the
`hedges_r5_*` counts in build_info.yaml.

## T-128: edges drawn too tall or closed (20 Dec 2026, edge lane)

The QA of lap 0.40.20 (`docs/reviews/qa-lap-v0.40.20.md`, edge action 1) found the edge too tall or too solid at 11 of 60
stations. `pipeline/edge_heights.py`, switches in `scenery.edge_heights_t128` (each part `enabled: false` = as 0.40.21).

### What the build drew, measured

`tools/edge_height_audit.py` reads the scenery meshes of a build and writes, per 10 m cell and side, the top of every
edge object (Hedges, Walls, the hedge cards) above the road, within 7 m of its edge. On `out/backup/build_lap_v0.40.20`:
53.6 km of side-cells carry a film hedge; **33.3 km of them stand over 2 m**. Matched with the survey row that won each
cell (MEASURED: the mesh; SEEN: the row):

| Cause (lap-wide side-metres of hedge over 2 m) | m | Kind of fault |
| --- | ---: | --- |
| `hedges_r2.tall_hedges` 3.0 m from the 2023 note's words tall/dense/overgrown/tunnel/thick | 14,760 | (d) rule; mostly right (below) |
| the same rule fired by the word "trees" alone ("hedge and trees") | 3,330 | (d) generator |
| class high, no word: the survey's open-ended "over 1.5 m" drawn 2.3-2.4 m | 5,970 | (b) default |
| a height the note states | 2,370 | kept |
| a hedge over a film row of another kind (stone wall, sod bank, barrier...) | 6,830 | (c) rule/map fill, Manx forms |
| **of all the above: every other film reads the edge lower in the cell** | **8,720** (2,530 both others) | (a) contested row |

Walls are not the general fault: wall cells over 1.5 m are a few hundred metres, mostly stated heights. Three of the
QA's "too tall" walls measured lower than it judged (4,850 L 1.14 m, 21,740 L 1.51 m, 16,800 L hedge 1.08 m body): the
renders' eye is 0.9 m (a car driver's), the 2023 onboard's camera rides above the rider and the 2022 car's dash camera
about 1.3 m, so a 1 m edge hides the fields in the render and not in the films. Sampled frames (both films, private
`work/edge_heights/`): the 2023 "tall/dense hedge and trees" rows are tall in both films (11,045, 14,320, 18,650:
tunnels of 3 m and more), so the words stay; the contested cells mostly are not (18,125 L, 27,765 L, 33,125 L: clipped
hedges about 1.5 m in both films; 4,850 R: a verge, a wire fence and a field).

### The switches

- `contested` (on, 1.8 m): a class-high film hedge or hedge bank with no stated height, where every other film's row
  reads lower in at least half the run's cells, at 1.8 m +-8 % (inside the survey's high class, over 1.5 m). ESTIMATED.
- `clipped` (on, 1.9 m): class high, the note says clipped, trimmed, neat or privet and not tall, overgrown or tunnel.
- `trees_word` (on): "trees" alone no longer makes a 3.0 m hedge; the class height (2.3 m) stands; the trees are planted
  by the note's T flag as before.
- `ivy_in_places` (on, 0.2): the wall ivy curtains (hedgerow near tufts) at a fifth of their rate where the note says
  "ivy in places" (one row on the lap: Ballahutchin).
- `fixes` (on): survey_edge_fixes-form entries at the QA's stations, read off both films (below).
None of these lowers a row or frame that states a height (`@h@`, a note's metres, `data/edge_heights_film.csv`).
Lap-wide (ESTIMATED from the 0.40.20 meshes, not a lap build): 8.75 km of side-cells lowered (contested 5.66 km,
trees_word 2.52 km, clipped 0.57 km), from a mean top of 3.1 m to about 1.8-2.3 m; hedge over 2 m 33.3 km to 27.2 km.

### The stations (section builds, before/after sheets `work/edge_heights/sheets/`, private)

| Station | Cause | Fix | Reading |
| --- | --- | --- | --- |
| 16,800 Cronk-y-Voddy | R: 2023 "tall dense clipped hedge, trees overhang" drew a 3 m hedge wall over a grass bank under hawthorn and sycamore; L: the clipped hedge 1.1 m + fringe | R sod bank, scrub, the survey's trees; L clipped hedge 1.0 m | Better: R now a bank with trees, as car2022; 2023 shows the growth taller and leafier than the trees we plant |
| 4,850 Ballahutchin | R: "hedge and trees" (trees word) 3 m over a verge and wire fence; L: ivy curtains, wall 1.15 m | R wire fence behind the verge; L wall 0.9 m with the gate gap; ivy_in_places | Better; the field gate itself is not drawn (objects lane) |
| 21,740 Cronk Urleigh | R: two 2023 rows' white wall ("~2-3 m", the hoarding counted) where both films show slate rubble from 21,724; L white wall 1.5 m | R white section 21,700-21,724 at 1.3 m, slate rubble 1.0 m; L 1.4 m | Better. The white wall was not stretched by the generator: the 2023 rows put it there |
| 19,010 Handley's | 2023 "dense hedge with ferns and trees" (class high) over the drive and the bank | drive opening; grass bank with scrub and trees | Better, but a map wall about 6 m back (2.5-2.9 m above the road) now shows where the films show a timber rail |
| 34,115 | 2023 "tall green bank hedge" over the culvert parapet | hedge bank under trees; the low parapet | Better; the parapet is drawn in rubble with a cap, the films' is white-capped concrete |
| 37,171 Milntown | set-back "2" put the 1.2 m hedge at the footway | hedge 1.0 m, 4.5 m back behind the verge | Matches both films |
| 40,390 Tower Bends | class high drew a 1.9 m wall | wall 1.2 m, hedge on top to 1.8 m | Height better; the orange-brown stone and the tall slate coping remain (texture; data/wall_tops.csv SEEN) |
| 30,040 Quarry Bends | `data/edge_heights_film.csv` reads a 3.0 m ivy hedge (2023 and 2025) | none: two films agree it is tall; the flat-wall form is edge action 2 (faceted lumps) | No change |
| 13,840 | R hedge 0.4 m set at the kerb; the conifer backdrop | none here: not a height fault; backdrop is T-092 (far) | No change |
| 32,080 | 2023 "dense hedge and conifers" class high, Harrison low at 32,060-32,090 | the contested rule | Not checked on a sheet |
| 53,469 | the Mountain wall on the bank top where 2023 puts it 4-8 m back | none: the far lane's Mountain verges session | No change |

Film check (`--heights-only`) on the sections: the misses it adds are where a fix overrides the survey row on purpose
(21,710 R "~2-3 m" against 1.3 m; 16,768-16,823 R hedge high now a bank). Worst views within +-3,000 triangles and one
object of the off builds (all under 300,000). `tools/hedge_barrier_check.py`: 0 inside on every section.

## T-131: hedges drawn over film rows of another kind (20 Dec 2026, edge lane)

T-128's audit left 6.8 km of side-cells where a hedge over 2 m stands over a film row of another kind. `pipeline/edge_kinds.py`,
switches in `scenery.edge_kinds_t131` (`enabled: false` on the block or a part = as lap 0.40.22).

### What drew them (MEASURED: the 0.40.20 meshes, `tools/edge_height_audit.py`; SEEN: the row that won each cell)

Replicated as 7.07 km (`work/edge_kinds/split.py`, private: the winning row per 10 m cell by the survey's film ranks):

| Cause | m | Reading |
| --- | ---: | --- |
| the winning wall row's own note puts a hedge on or above it (flag `h`) | 3,270 | mostly right (frames below) |
| the winning sod-bank row's note names a hedge on it (flag `G`, a 1.3 m hedge on the bank) | 1,950 | mostly right |
| the note puts a hedge behind the fence or railings (flag `H`) | 200 | right |
| a 2023 race barrier with another film's hedge behind it (`edge_behind_barriers`, T-049) | 850 + 70 | kept: the barrier is race week, the hedge stands behind it |
| single cells where the next row's hedge run reaches over (alignment), and T-128's own fixes' cells | ~580 | not a kind fault |
| a mapped hedge 3-5 m back | 70 | left |
| not explained | 100 | left |

So the map, the rules and the Manx forms draw almost none of it: the note of the film row that won the cell does. Frames of
both films (private `work/edge_kinds/f`) bear most notes out: 39,900 R (a steep bank with gorse, ferns and trees on top,
2023 829.7 s, car2022 2,288.2 s), 12,750 R, 19,220 R, 21,140 R, 25,740 R, 36,440 R, 6,900 R, 15,620 L, 13,850 L. Where they
do not, every other film's row in the cell reads the same wall or bank bare: of the 5.4 km of note-driven cells over 2 m,
1.1 km have another film reading the cell and none naming growth.

### The switch: `contested_top` (on)

A hedge on or above a wall (`h`), on a sod bank (`G`) or behind a fence (`H`) that only the winning row's note puts there,
where in at least half the run's cells every other film that reads the edge reads it bare (a wall, bank, fence or open
ground, no hedge, shrub, tree, gorse ... in its note), is drawn as a low growth: 0.4 m over the wall's top, a 0.55 m hedge on
the bank, a 1.2 m hedge behind the fence (ESTIMATED), not the class's 1.6-2.5 m total. Not where the note states the hedge's
height or calls it tall, dense, high, thick, overgrown or a tunnel, nor a frame height (`~x~`, `@x@`), nor a reviewer's fix.
Lap-wide ESTIMATED from the survey rows: about 0.9 km of runs (0.56 km on walls, 0.25 km on banks, 0.07 km behind fences);
section builds: 73 m (36.95-37.55), 83 m (31.85-32.45), 90 m (16.0-17.3), 120 m (40.25-40.85), 29 m (34.85-35.45),
50 m (12.45-13.05).

`fixes` (on): Handley's 19,004-19,045 R, the bank with a timber post-and-rail along its top (SEEN 2023 397.0 s, car2022
1,120.0 s; ESTIMATED its ends).

### The places (section builds ek_a-ek_k, sheets `work/edge_kinds/sheets/`, private; renders at eye 0.9 and 1.2 m)

| Station | Films | Change | Reading |
| --- | --- | --- | --- |
| 37,275 R | slate wall ~1 m, lawns, odd clipped shrubs (2023 754.6 s, car2022 2,106.7 s) | low top | Better: the houses and lawns show over the wall; the wall itself reads taller than the films' |
| 32,150 R | low house walls, small shrubs (645.7 s, 1,837.7 s) | low top | Better |
| 16,350 L | grass bank with growth about 1.5 m, fields (350.7 s, 986.6 s) | low top | Better: a low bank, the note's wire fence now shows behind |
| 40,610 R | tall dry-stone wall; June a leafy top, April bare (849.7 s, 2,331.4 s) | low top | Matches April; June shows a little more growth on top than drawn |
| 35,170 R | ~1.2 m wall, shrubs and trees behind (714.8 s, 1,996.8 s) | low top (29 m) | About right; the trees behind stay |
| 58,730 R | slate wall with a grass top to ~58,770, car2022 "hedge ~1.5 m on the wall" after | none (not contested over the run) | Kept: the hedge is real for most of the run |
| 39,900 R | tall bank, gorse, trees | none | Kept, right |
| 12,750 R | bank, hedge and trees | none | Kept, right |
| 6,900 R | ~1 m wall, tall hedge | none | Kept, right |
| 19,220 R | bank with gorse and hedge | none | Kept, right |
| 19,010 R Handley's | grass bank, timber rail on top | rail added | Better, but the cream wall along the drive about 6 m back stays: not drawn by `_wall`, the mapped barriers or the side-road rule; its source was not found (brief below) |

Film check (`--heights-only`) on every section: 0 misses off and on. `tools/hedge_barrier_check.py`: 0 inside on all eleven.
Worst views: within 450 triangles of the off builds, objects equal (highest 301,178 at 34.85-35.45 km).

### Left (briefs)

- Handley's 19,000-19,040 R: a cream/rendered wall (Walls `wall_house`, top 2.5-3.0 m over the road, 6 m back) along the
  drive. Not from `_wall`; probably a landmark or building pad wall (`landmark_models.low_wall` / `landmarks.awall`). The
  films show a grass bank and the drive. Objects lane, or the next edge session with a tracer.
- The flat hedge-wall form (QA edge action 2; 30,040 R and the "faceted lumps"): at 30,040 R the model draws a 3 m flat
  vertical face at the kerb where both films show a grass verge, then a wooded bank set back. Not quick: it needs the
  hedge's face set back and leaned on banks the films call wooded or ivy-clad, and broken by tree trunks; its own task.
- 32,080: sheet made (`work/edge_kinds/sheets/32080.jpg`); not judged in detail.

## T-133: faceted lumps and flat hedge walls (20 Dec 2026, edge lane)

Chris after 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". QA of 0.40.20 (edge action 2)
and 0.40.21: hedge tops and banks drawn as big faceted humps at 21 stations, and a 3 m flat green face at the kerb at
30,040 R (Quarry Bends). `pipeline/hedge_forms.py`, hooks in `scenery.py`, `hedge_bushes.py` and one in `build_track.py`
(the relief pass, after the normals are smoothed). Switches in `scenery.hedge_forms_t133` (`enabled: false` on the block
or a part = as lap 0.40.23).

### What drew them (MEASURED: section builds with a debug colour per crown row, `HF_DEBUG`, removed; lap 0.40.21 build_info)

| Form | Drawn by | Lap metres (0.40.21) | Why faceted |
| --- | --- | ---: | --- |
| pale pyramids on a hedge's top (33,300 R, 10,640 L, 3,750 R, 56,300 L's hedge) | the crown strip T to C of `hedges_r4.skyline` + `bush_shapes` (`hedge_bushes._draw_sky` / `_draw_shaped`) | 56,464 (548,074 triangles) | the top edge stood up to 0.9 m under the ridge (0.97 h, lowered 0.18 h toward each join, notches 0.35-0.6 m deep along a circle, vertical at the join), points 1 m apart: the crown's road-side slope rose over the face as bare, sky-lit planes; the skyline a hard max of domes, a V at every join |
| crowns 2.5-5.5 m long, up to 0.26 h proud | `scenery.hedge_billow` on the body | 55,739 | a hard max of half-circles sampled at the hedge's 2 m points: a crown 0.9 m proud was a bare pyramid of the body |
| a smooth green mound (56,300 L, near) | a sod bank's short piece (`Walls`, bank with grass-verge top, rounded ends over 1.4 m, rows 2 m apart) | (Manx forms: solid 37,900, gorse 9,549, default 12,892, tall gorse 2,036) | each 2 x 1 m plane lit evenly by one smooth normal per corner |
| the round dome right of the road at 56,300 | `MoorTall` (`moorart.mound`), far lane | | brief below |
| the flat 3 m face at the kerb, 30,040 R | `data/edge_heights_film.csv` row 29,923-30,118 R (2023, hedge_bank 3.0 m, set-back 0) won the cells over car2022 ("steep wooded bank ... rising from a 2 m grass verge", set-back 2) and Harrison (set-back 1) | 195 | data: the set-back of the winning row |

### The switches (all on)

| Part | What it does | Cost |
| --- | --- | --- |
| `round_crowns` | skyline domes meet in a smooth max (`soft_k` 0.35); notches 0.3 as deep and a parabola (`notch_pow` 2), not a circle; the crown lowered toward the joins (`dome_arc` 0.25) and the top edge kept within `flat_crown_m` 0.12 under it; the crown's road-side slope takes the face's normal and colour (`crown_as_face` 0.8) | none (no vertex) |
| `billow` | `hedge_billow`'s crowns meet in a smooth max; the body carries 0.45 of the rise, the leafy fringe card up to 0.25 m more | none |
| `crown_sprays` | one `hedge_edge` card per 2 m point at the top edge of a shaggy, uncut hedge (where the face sprays are), foot 0.35 m under the edge, tips 0.15 m out and 0.35 m (+-0.15) up: the outline is leaves | 2 triangles per 2 m; lap ESTIMATED 56,000 triangles (26,644 face-spray points x 2.1) |
| `fringe_trim` | the top fringe card's foot, sunk 0.4-0.72 m into the hedge under its crown, is cut 0.1 m under the crown (hidden, but drawn and alpha-tested) | pays for `crown_sprays`' overdraw |
| `wooded_banks` | config entries: Quarry Bends 29,975-30,115 R set back 1.5 m behind a grass verge, with traits "-\|-\|grass\|0\|\|1" (grass at the foot, trees over it). Not the notes' "ragged" style: its peaks stood 0.6-0.7 m over the frame's 3.0 m (2 new height misses) | the verge's long grass: +0.5 screens at 30,043 (NearTufts) |
| `relief` | post-pass: every corner of an uncut hedge's faces (1.0) and a sod bank's face and top (0.6; grass-verge tops 0.45; moor banks 0) gets its normal tilted by a 3-D noise of its position (1.3 and 0.55 m), its colour darkened in the hollows and lifted on the lumps; same point, same tilt in every object and LOD | none |

SEEN: the films at the stations below. ESTIMATED: every size and amplitude.

### Measured (section builds hf_* off / on_* on, `tools/alpha_cost.py`, `tools/view_budget.py`)

| Station | Triangles off / on | Leaf overdraw (screens) off / on |
| --- | --- | --- |
| 2,000 (the lap's worst view) | 166,042 / 166,384 | 11.798 / 11.799 |
| 13,500 | 166,802 / 166,820 | 14.649 / 14.648 |
| 59,700 | 175,138 / 176,726 | 16.094 / 16.152 (+0.36 %) |
| 33,304 | 113,436 / 113,666 | 5.797 / 5.768 |
| 56,305 | 32,058 / 32,480 | 2.166 / 2.173 |
| 10,644 | 116,846 / 117,588 | 3.641 / 3.611 |
| 30,043 | 145,290 / 147,608 | 4.628 / 5.123 (the wooded bank's verge grass) |
| 3,752 | 144,904 / 145,738 | 3.124 / 3.132 |
| 19,013 | 103,732 / 104,192 | 4.913 / 4.938 |
| 32,954 | 251,610 / 253,206 | 10.448 / 10.442 |
| 58,365 | 77,966 / 78,514 | 1.589 / 1.534 |

Objects: equal at every station. Worst view of the 1.8-2.6 km section: 362,902 to 363,244 triangles (+342); against the
lap's 1,036,303 at 2,000 m that is about +0.1 % (ESTIMATED from the Shrubs reach). `film_check --heights-only`: no new miss
on any of the eleven sections (the same 0-3 misses off and on). `hedge_barrier_check`: 0 inside on all eleven.

### The stations (sheets `work/hedge_forms/sheets/<lap m>.jpg`, private: the 2023 and car2022 frames, then before and after at eye 1.2 and 0.9 m)

| Station | Reading |
| --- | --- |
| 33,300 R | Better: the pale pyramids on the crown are gone; the top is a leafy, ragged outline. Still one dark mass with a soft blurred band half way up (the face sprays' mip), less leaf detail than the films |
| 3,750 R | Better: pale domes gone, leafy layered top. A few spray "shelves" read as ledges |
| 10,640 L | Top better (pyramids gone). The body still shows big dark flat flanks: still blocky at 0.9 m |
| 56,300 L | The hedge's run better; its nearest end still a faceted block. The near sod-bank mound is unchanged in form (relief mottles it): the films show a stone-faced bank (T-136). The dome on the right is MoorTall (far lane) |
| 30,040 R | Better: a grass verge with long grass, then the bank set back with a leafy top. Still a hedge wall, not the films' slope with trunks; the left side's clipped hedge blocks are unchanged |
| 19,010 L | Still blocky: a map/rule hedge (the survey reads the edge "unclear"), not shaggy, so no crown sprays; its bush bulges show as big lit planes |
| 32,950 | Left a little leafier on top; right a tall clipped wall, about as before (films: tall dense hedge, leafier face) |
| 58,360 L | Unchanged: a flat clipped slab. The car2022 row calls it "tall clipped conifer hedge"; the 2023 frame shows it untrimmed over a grass bank (a data question, not the form) |

### Tried and not kept

- Normals bent alone (no geometry change): pyramids stayed, only darker.
- A finer skyline step (0.5 m): +80 % skyline triangles, the facets smaller but still there.
- Capping the crown under the fringe (`under_fringe_m` >= 0): flattened the crowns into boxes.
- The skyline's body share (`round_crowns.body_share` < 1): no visible effect.
- Crown sprays laid over the crown (foot 0.15 in, up 0.9): pale flat slabs. Edge mode kept.

### Left (briefs)

- Non-shaggy uncut hedges (19,010 L, 10,640 L body): the bush bulges of `bush_shapes` still read as large planes. Next:
  crown sprays (or face sprays) on these too, if the overdraw allows, or shallower bulges where the hedge is not said shaggy.
- Clipped flat slabs where a film shows the hedge untrimmed (58,360 L): the winning row's word "clipped"; check both films
  and append a fix row (data rows are append-only).
- Far lane: `MoorTall` mounds (`moorart.mound`, 56,300 R) are faceted domes.
- T-136: 56,300 L is a stone-faced bank drawn as a sod-bank mound.
- The soft blurred band half way up shaggy hedges (33,300 R): the face sprays' texture at a distance (mip), not the form.

## T-136: edges too open (20 Dec 2026, edge lane)

The QA of lap 0.40.21 (`docs/reviews/qa-lap-v0.40.21.md`, edge action 2) found lawn or park trees where both films show
a hedge, a hedge bank or scrub, hedges drawn over other kinds, and walls or fences where the films show a hedge.
Switch `scenery.edges_open_t136` (all parts on; `enabled: false` on the block or a part = as lap 0.40.23); code
`pipeline/edges_open.py`, the hook `Scenery.level_verges` called from `pipeline/build_track.py` after `kerb_raise`.

### Why film rows such as Doran's Bend 13,188-13,254 R were not seen (lap-wide)

MEASURED (`tools/edge_height_audit.py` on lap 0.40.22 against the winning survey row per 10 m cell; private census in
`work/edges_open/`): the rows were drawn, but sunk. The corridor ground holds within 0.3 m of the road for
`corridor.shoulder_m` (2 m) past the edge and may then fall at `elevation.max_bank_slope` (1 in 2); the 30 m elevation
grid has the land beside the road 1-4 m lower in glens and on the outsides of bends. An edge the films put behind a verge
(set-back 2 or 3-5) stands 3-6 m out, down that fall. At Doran's Bend the hedge bank's foot was 1.2 m under the road and
its top 0.2-0.3 m over it, hidden behind the verge's brow: the rider saw lawn. Lap 0.40.22: 1.7 km of side-cells with a
film hedge, hedge bank or sod bank set back stood with the foot more than 0.7 m down (hedge 1.37 km, sod bank 0.22,
hedge bank 0.12), and set-back walls the same (Laurel Bank 14,135-14,210 R: a 1.2 m slate wall 0.3 m over the road).
SEEN, the verge in front of such edges is level with the road: Doran's Bend (2023 271.2 s, car 811.1 s), 12,760 L (2023
262.5 s, car 786.8 s), Laurel Bank R (2023 287.5 and 295.8 s; car 846.1 and 862.8 s), Quarry Bends 29,930-30,140 L
(2023 610.9 s, car 1722.2 s).

Fix, `level_verge`: where the winning row of a cell (survey rank, then the fixes and frame rows, as `_survey_edges` takes
them) is a hedge, hedge bank, sod bank or wall set back 2 m or more and its note does not say the ground falls (fall,
drops, below the road, ditch, dip, embankment ...), the corridor ground out to the edge's back + 0.6 m (and the next
corridor column) is held no lower than 0.15 m under the road's edge, faded over 10 m along the road. Only raises; not in
junction mouths, the pit strip or on the open moor's cut banks (`cut_slope_banks`). The land behind the edge falls as
before. ESTIMATED: drop_m, pad_m, fade_m.

Metres (side-metres of road where the ground was lifted more than 0.25 m before a set-back film edge):
- Lap-wide, ESTIMATED upper bound (`work/edges_open/lapheld.py`, private: the lap's corridor profile with no junction,
  pit or moor-bank skip): 6.6 km of road side; by the winning kind hedge 4.0 km, hedge bank 0.65, sod bank 0.27, walls
  1.68 (stone 1.33). Largest lift 3.5 m (the yard at 3,370 R, Laurel Bank 14,170 R; both films show those yards level
  with the road).
- MEASURED on the section builds (the build's own count, skips applied): 10.7-14.4 km 1,400 m; 2.7-6.3 km 865;
  1.6-2.6 km 425; 29.7-31.7 km 639; 33.2-35.8 km 589; 57.8-58.3 km 90; 40.3-40.8 km 40; 14.9-16.35 km 32; 0-0.6 km 6;
  none on the Mountain sections (41, 48, 51, 55 km: cut banks skipped) or at 18.1, 21.0 km. About 4.1 km over 25 km of
  sections.
- Edge tops at the worst places (`tools/edge_height_audit.py`, section builds off -> on): Doran's Bend 13,190-13,250 R
  hedge 0.2-0.3 -> 1.0-1.1 m over the road (bank -0.7 -> +0.1); Laurel Bank 13,800-13,920 R clipped hedge 0.4 -> 1.1;
  14,130-14,200 R slate wall 0.3 -> 0.9-1.0 (hedge behind -1.0..0.3 -> 0.5-1.1); 12,720-12,800 L 0.3-0.5 -> 0.9-1.1;
  Quarry Bends 29,930-30,130 L 0.3 -> 0.9-1.0; 31,440-31,510 R 0.4-0.6 -> 0.8-1.3.

### The QA's places (both films' frames: `work/edges_open/f`, private; sheets `work/edges_open/sheets/<lap m>.jpg`)

Sections built with `edges_open_t136.enabled: false` (off: lap 0.40.23's config) and on; renders at eye 1.2 m.
"Fix" names the part of `edges_open_t136`. SEEN = in both films' frames at the times given; ESTIMATED = heights read with
the rider or car for scale, and the ends (+-10 m).

| Place | Films (2023 onboard s; 2022 car s) | Drawn before | Drawn now | Fix, and the QA |
| --- | --- | --- | --- | --- |
| 13,190-13,250 R Doran's | verge level, hedge bank with trees (271.2; 811.1) | hedge top 0.2-0.3 m, foot -1.2 | 1.0-1.1 m, verge level | level_verge; QA right |
| 14,229-14,272 R | clipped hedge ~1.5 m at the pavement (297.0-297.3; 866.6-866.9) | an open brown rail fence 0.7-0.9 m (the 2023 "paling fence" row) | clipped hedge 1.4 m | fixes; QA right |
| 14,130-14,200 R | wide tarmac verge, slate wall ~1.2 m (295.0-295.8; 862.8) | wall 0.3 m over the road | 0.9-1.0 m | level_verge |
| 31,387-31,518 R | hedge ~1.5 m behind the verge (632.9-634.5; 1797.5-1800.9) | 0.4-0.6 m | 0.8-1.3 m | fixes + level_verge; QA right |
| 3,056-3,239 L | narrow verge, steep bank with hedge and trees (88.3-91.1; 223.1-233.9) | hedge bank 3.4-4.0 m set back 4 m behind a flat verge | set back 2 m, 2.6-3.1 m (the 2023 row's ~2.5 m) | fixes; QA right |
| 21,353-21,443 L | hedge with ivy-clad trees (445.6-446.0; 1239.4-1242.4) | grass bank 0.3 m (2023 med row "rough grass/bracken bank") | hedge bank 1.7-2.5 m with trees | fixes; QA right |
| 12,070 L | low bank, open golden field, spectators (242.7-243.8); bank with ivy-clad trees, no hedge (733.6-745.2) | low bank, trees | unchanged | QA wrong: a hedge was tried on the section and taken out |
| 250 R | the hedge ends at the white drive pier (258), then the slate wall (19.0-19.3; 31.2-32.7) | as the films | unchanged | QA wrong: the lawn is the drive; a hedge tried and taken out (film_check: a new miss at 260 R) |
| 7,121 R | tall hedge on a bank to ~7,135, then the castellated house's wall (157.4-158.5; 467.0-471.9) | hedge 2.5-3.5 m to 7,130, wall 1.1 m | unchanged | QA wrong (or its frame was past 7,130) |
| 1,105 L | tall dense hedge (34.1; 100.9) | hedge 2.1-2.5 m on a bank | unchanged | the form is T-140 |
| 15,184-15,243 R | mossy dry-stone wall ~0.9 m (319.2-319.7, shaded; 908.8-919.1) | clipped hedge 1.1-1.2 m | stone wall 0.7-0.8 m | fixes; QA right |
| 16,229-16,305 R | rough grass bank with gorse and a hawthorn (348.5-349.9; 978.4-983.4) | clipped hedge 1.1-1.3 m on a 0.4 m bank | grass bank 0.8-1.0 m with gorse, low bank to the farm lane | fixes; QA right |
| 17,154-17,180 R | low stone garden walls, white houses (364.0-364.4; 1025.7-1026.1) | hedge 2.0-2.3 m | stone wall 0.8 m (ESTIMATED: not built; sections over 16.4-17.2 km crash) | fixes; QA right |
| 35,587-35,679 R | untrimmed hedge ~2 m (723.0-723.9; 2014.6-2020.0) | clipped 0.9-1.1 m | 1.3-2.2 m | fixes; QA right |
| 11,074-11,134 L | clipped hedge, shrubs, a red-leaved shrub; a low wall 11,100-11,119 (227.6-229.6; 688.3-693.6) | slate wall 1.1 m (the 2023 rows here are the right side's wall and barns) | hedge 1.5-1.6 m, low wall 0.5 m with shrubs | fixes; QA right |
| 33,520-33,535 R | tall clipped hedge from ~33,520 (680.8-681.8; 1915.6-1918.7) | white wall 2.4 m | hedge 2.8-2.9 m | fixes; 33,507-33,520 keeps the 2023 row's 2.5 m wall (film_check) |
| 34,601-34,641 L | hedge on a low stone base, fence beyond (700.5-700.9; 1969.2-1970.7) | wall 1.1 m under hedge 2.0-2.2 | base 0.5 m, hedge 2.1-2.3 | fixes; QA right |
| 6,060-6,114 R | hedge over a low stone base either side of the five-bar gate (141.3-143.3; 388.4-393.4) | close-board fence 1.1-1.5 m | hedge 1.8-2.4 m over a 0.5 m base; the gate's boards stay | fixes; QA right |
| 41,578-41,680 L | bank with a continuous belt of flowering gorse (876.3-876.8; 2380.1-2382.2) | bank 0.5-0.7 m, two clumps | bank 1.0-1.4 m, scattered gorse | fixes; the continuous belt is not reached (left) |
| 58,004-58,143 L | grass bank 1-1.5 m, long grass, hawthorn (1190.9; 3128.8) | bank 0.4 m, park trees | bank 0.9 m with scrub; 19 park trees dropped | fixes + open_runs |
| 58,010-58,100 R | grass and scrub bank behind the footway, wind-bent trees (1190.7; 3128.8) | nothing | bank 0.7-0.9 m with scrub | fixes |
| 18,265 L | wide rough verge, scattered thorn and gorse, open to the sea (380.1; 1074.2) | mown verge, field tree rows 30-150 m out | 3 canopy trees dropped, the rest unchanged | open_runs; left (below) |
| 55,840 R | untrimmed hedge bank, wind-bent hawthorns 3-5 m (1154.7-1155.5; 3028.5) | big broadleaves | unchanged | left (below) |
| 40,680 L | low slate wall with scrub and gorse, clipped sod hedge (849.5-851.2; 2330.8-2335.5) | slim conifers behind the wall | unchanged | left (below) |
| 55,010, 46,794, 47,812, 51,925 | heather and gorse banks (55,010: 1132.0-1135.5; 2976.3-2985.0) | moor cut banks with patchy, ridged faces | unchanged | left (below) |

Not changed by T-128 or T-131: the audit of lap 0.40.21 against 0.40.22 shows no cell at these places went from drawn to
nothing; four cells were lowered by T-128's lap-wide rules (7,100 R 3.7 -> 2.5 m, 12,000 L 3.3 -> 1.7, 17,160-17,170 R
4.1 -> 2.3, 11,070 L 2.8 -> 1.9), none of them a place the QA called open. Ballahutchin 4,850 stays open.

### Fence gaps (lap 0.40.22 `chk_fence_runs`)

- 51,434-51,484 L: both films show the moor fence running on along the bank top behind the gravel lay-by (2023
  1064.5-1064.9 s; car 2822.3-2823.4 s). A fence fix (set back 5+) and `fence_through` (the lay-by and car-park openings
  no longer cut a 5+ m wire fence there): `tools/fence_runs.py` on the 51.1-51.7 km section, open gap 52 m -> 0.
- 48,830-48,834 R: a fence fix closes it; open gap 8 m -> 0 (48.5-49.0 km section). ESTIMATED: the fence runs on (the
  Graham Memorial hut stands nearer the road, 2023 1010.4 s).

### Checks (section builds, off -> on)

- `film_check --heights-only` on 16 sections: equal on 13; 2.7-6.3 km 8 -> 6 misses, of which one moves 10 m (2,990 ->
  3,000 L, the 2023 row's "~2.5 m" hedgerow drawn 3.2 m on the level verge); 51.1-51.7 km 1 -> 0. The two fixes that made
  a new miss (250 R hedge, 33,507-33,520 R white wall at 1.3 m) were taken out; those two sections were not rebuilt
  after (the fixes' cells return to lap 0.40.23's rows).
- `hedge_barrier_check`: 0 inside on every section (14.9-16.35 km: the same 8 vertices in 3 clusters off and on).
- `fence_runs`: above; no doubles added.
- Budgets (`tools/alpha_cost.py`, eye at the station; `tools/view_budget.py`, worst 180-degree view of the section):

| Station | Triangles off / on | Leaf overdraw (screens) off / on |
| --- | --- | --- |
| 2,000 (the lap's worst view) | 223,054 / 223,054 | 11.667 / 11.684 |
| 13,500 | 165,808 / 166,208 | 14.369 / 14.363 |
| 59,700 | 213,190 / 213,190 | 16.878 / 16.878 |
| 11,100 L (hedge added) | 370,170 / 372,694 | 2.738 / 3.379 |
| 13,210 R | 248,950 / 249,726 | 7.676 / 7.585 |
| 14,240 R | 127,040 / 127,724 | 5.607 / 5.663 |
| 21,375 L | 119,142 / 123,230 | 3.545 / 4.631 |
| 35,642 R | 77,750 / 78,598 | 3.845 / 4.092 |

  Worst view of each section: 1.6-2.6 km 450,218 -> 449,772 triangles; 10.7-14.4 km 662,795 -> 665,818 (+0.5 %), objects
  429 -> 430; 59.3-60.1 km equal. Overdraw rises only where a hedge now stands (21,375 L +1.1 screens, from a low bank).

### Left (briefs)

- 55,840 R: the big broadleaves are the survey's own tree row 55,795-55,963 R (2023 high, "hawthorn and hedge trees on
  right bank"), drawn 7-12 m by `_survey_trees`; both films show wind-bent hawthorns of 3-5 m. Edge lane: a height and
  shape for hawthorn rows on exposed stretches (Creg to Brandish).
- 40,680 L: the slim conifers behind the wall are not canopy trees, hedgerow emergents or note trees (open_runs dropped
  none there); their generator is not found yet.
- 18,265 L: the mown look and the field tree rows 30-150 m out; the verge's ground (rough grass, gorse) is not drawn.
- 41,617 L, 55,010: a continuous gorse belt along a bank top (the "S" growth gives scattered clumps). 55,010's banks
  are moor cut slopes (`_cut_slope`), which take no edge fix.
- Far lane: the patchy, ridged faces of the moor cut banks at 46,794, 47,812, 51,925 and 55,010 are the moor's colour
  drifts carried over `moor_bank` (it uses the terrain's own material so the drifts run on over the bank).
- 17,154-17,180 R is not verified on a build (no section can cover 16.4-17.2 km): check on the next lap build.
- 56,300 L (from T-133): a stone-faced bank drawn as a sod-bank mound: not looked at.

## T-140: hedge bodies (20 Dec 2026, edge lane; section builds and offline renders, no lap build, no game run)

Chris after 0.39.1: "hedges generally look too blocky and underdeveloped, especially Vs road"; the QA of 0.40.21
repeated it at 12 of 60 stations. Switch `scenery.hedge_bodies_t140` (each part on; `enabled: false` on the block or a
part = as lap 0.40.23). Code `pipeline/hedge_bodies.py`, hooks in `pipeline/hedge_bushes.py` (`_draw_shaped`,
`draw_rows`) and `pipeline/scenery.py` (`_wall`'s end caps, the fix lists). Tests `tests/test_t140_hedge_bodies.py`.
Sheets (private): `work/hedge_bodies/sheets/` (2023 onboard and 2022 car frames over before/after renders at eye 1.2 and
0.9 m). The wall faults of the same task are in `docs/stone-walls.md` "T-140".

### What drew the flat planes (MEASURED, section builds of 0.40.23's code, renders with the sprays hidden)

- **A shaped hedge** (`_draw_shaped`) is four rows of points 1 m apart (bulge, shoulder, top edge, ridge) over a foot
  every 2 m: the foot-to-bulge band is one plane 2 m wide and 0.45 of the height tall; the bush shapes move the light
  only at their corners (10,640 L, 33,300 R). The sprays (`Shrubs`/`hedge_edge`) cover about half of the face.
- **A clipped hedge** (`draw_rows` without the skyline: every hedge the film notes call clipped or trimmed) is four
  straight quads a 2 m segment: ruler-flat faces and tops (5,190 L, 10,145 R, 25,475 L, 28,512 L, 57,025 R).
- **Hedge ends** were closed by one flat quad, full height. The "box" at 19,010 L was a clipped hedge's cut end: the
  2023 row 19,028-19,133 L ("tall clipped hedge 2-2.5 m with trees overhead") started 1.1 m above the 19,003-19,028
  bushes. SEEN 2023 396.6-397.4 s and car 1116.3-1123.9 s: one ragged hawthorn and blackthorn hedge under ivy-clad ash
  trees, no step.
- **The pale slashes at 32,950 R** are sun flecks through the tree canopy's shadow (`TreeDapple`, `TreeShadow`) on the
  sprays and the body: they vanish with `--shadows off`. Not a hedge form; left to the trees and platform lanes.

### What changed

| Part | What | Cost |
| --- | --- | --- |
| `lumps` | every bulge, shoulder and top-edge point of a shaped hedge drawn in (never out) by 3-D value noise at 2.4 and 1.2 m, 0.08-0.22 m deep (0.06 of the height); the top edge and ridge rise and fall 0.06-0.18 m; the shading normals turn with the moved surface (geo_k 0.4); the pockets darker (ao 0.25) | none |
| `ends` | a shaped hedge's last 1.8 m drawn in (0.55 of the room) and lowered (0.3 of its height); every end, shaped or clipped, closed by a low dome of four faces round a point 0.2 of the end's height out along the hedge and 0.15 down, lit round | +2 triangles an end |
| `clipped` | a clipped hedge's bulge, shoulder and top-edge points drawn in by up to 0.12 m (3.0 and 1.2 m noise; the lower rows follow the top so the face moves as one sheet), the top edge wandering 0.08 m, the pockets darker (ao 0.35), normals from the moved face | none |
| `fixes` | 19,003-19,133 L: one overgrown hedge, high, with ash trees (the films above); the survey row's "clipped" no longer applies there | none |

The plan outline (and the collision built from it) never grows: every point moves in toward the hedge's middle (tests).
Tried and dropped: a low row up the foot-to-bulge band (the fan from the 2 m foot creased the lower face into slanted,
rock-like facets at 10,640 L) and lumps at 1.4/0.6 m with geo_k 1.0 and ao 0.45 (dark angular pockets).

### Measured

Section builds, the same config with the block off (before) and on (after):

| Station | Hedges objects | Hedges triangles | All triangles in view | Leaf overdraw (screens) |
| --- | --- | --- | --- | --- |
| 2,000 | 4 = 4 | 3,912 -> 3,960 | 195,818 -> 195,866 | 11.848 = 11.848 |
| 13,500 | 3 = 3 | 1,334 -> 1,346 | 171,918 -> 171,930 | 14.636 = 14.636 |
| 59,700 | 2 = 2 | 16,602 -> 16,678 | 174,544 -> 174,620 | 15.965 = 15.965 |

`tools/view_budget.py`: 1.75-2.6 km 331 objects both, worst 180-degree view 390,846 -> 390,886 triangles; 59.25-59.95 km
316 objects both, 354,629 -> 354,809. Hedge tops (`tools/edge_height_audit.py`, 10 m cells): mean change -0.01 m at
9.85-10.9, 18.7-19.5 and 32.6-33.7 km, 95th percentile 0.14-0.17 m, except 19,010-19,100 L (the fix: 1.0-2.5 m ->
1.7-2.7 m, the films' 2-2.5 m) and run ends lowered by the ends part (32,600-32,650: 0.4-0.5 m).

### How it reads now (sheets, honest)

- 19,010 L: the box is gone; one ragged hedge under the trees, as both films. Still too even and too bright a green
  against the 2023 film's dark shade.
- 10,640 L (the tall hedge before the clipped one on the right): the lower face is more mottled and less regular; the
  crowns' flat lids (seen with the sprays hidden) are unchanged, mostly covered by the sprays. Still reads smoother and
  more uniform than the films' dark, deep conifer-like hedge.
- Clipped hedges (5,190 L and the others): the change is too small to see from the road at speed; they still read as
  ruler-flat slabs. Both films call 5,190 L "tall clipped hedge on a bank", so it stays clipped; what reads wrong now is
  its tone (one even dark green, no light and shade) more than its form.
- 33,300 R and 32,950 R: little change; the films show a wild, grassy, overgrown hedge bank, the model a dark smooth
  face. The pale slashes at 32,950 R are the canopy shadow's sun flecks (above).
- 56,300 L, 58,360 L, 3,750 R, 1,105, 36,661: no visible change. At 56,300 L the hedge 11 m off (behind the sod bank
  the films show) keeps its faceted end; the others are walls, sod banks, shrubs and trees in view.
- 22,300: the big hedge end on the right is a little rounder; the long hedge on the left is still one ruler-flat clipped
  slab, where both films (2023 465.6 s, car 2022) show a wild, overgrown hedge on both sides. A data question (the
  survey calls it clipped), not changed here.
- 25,475 L: no visible change; the pale shapes on the bank are the canopy shadow's sun flecks, as at 32,950 R.
- 57,025 R: no visible change; the model draws a long, even hedge where both films (2023 1173.1 s, car 2022 3084.2 s)
  show a rough grass bank with gorse and no hedge. A data question, not changed here.
- Honest summary: the box at 19,010 L is the only change a driver will notice. The lumps and clipped wander are
  real (measured above) but small against the texture and the sprays; the acceptance line "no flat plane wider than
  about 1.5 m on uncut hedge" is not met where the survey calls a wild hedge clipped (22,300 L, 57,025 R).

### What is left

- Tone and light of clipped hedges (a light-and-shade field along the face, or a second leaf tone), and a rougher,
  grassier look for wild hedge banks (33,300 R, 32,950 R): material work, not geometry.
- The crowns' flat lids under the sprays (10,640 L).
- The canopy shadow's sun flecks on hedges (32,950 R): trees or platform lane.
- Survey rows that call a hedge clipped where a later film shows it overgrown or absent: fixed only at 19,010 L; seen
  also at 22,300 L (wild in both films) and 57,025 R (no hedge in either film), the rest of the lap not checked.
