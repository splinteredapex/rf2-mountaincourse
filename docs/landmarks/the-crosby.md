# The Crosby (about 7,676-7,710 m, right)

Review, research and remodel, 15 Dec 2026 (landmark pass C). Switch: `scenery.remodel_crosby` in
`config/course.yaml`. True gives this remodel: the pub, its post sign and the garden palisade. False gives the 0.30.0
inn, post sign and fence, which are kept in `config/landmarks.yaml` under `switch: "!remodel_crosby"`. The Co-op,
Costa and the beer-garden clearing are untouched.

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = my judgement or a size scaled by eye.

## Where

- Map outline "The Crosby": 21.5 x 21.7 m, on the right about 14 m from the edge, behind its beer garden. The
  section build places it at 7,705 m.
- The post sign stands at the roadside at about 7,676 m R.
- 2023 onboard: 165.6-166.8 s, best at 165.9 and 166.1 s.

## Faults in 0.30.0 (renders `before/b_7650`, `b_7678_ahead12side0`)

1. One hipped roof with "mock-timbered" gable looks. In 2023 the front has two plain white gables with black
   bargeboards, a dormer, and a small gabled porch carrying THE CROSBY in black letters (SEEN in the film and in
   the photograph).
2. The low range to the left (as the riders see it) was missing:
   - the single-storey glazed bay (the dining room);
   - the white stack;
   - the tall red-brick stack at its far end.

   All SEEN in the film at 165.9 s.
3. The post sign was a bright yellow board with block letters. The real one is a cream board in a dark frame, THE /
   CROSBY in dark serif capitals over a drawn motorcycle, on a tall dark post (SEEN, film 166.1 s and photograph).
4. A solid cream fence round the garden. It is a weathered grey timber palisade about 1.2 m high (SEEN).

## Research (sources; photographs are reference only, not in the repo)

- 2023 onboard 165.9-166.1 s (crops `film/crop_crosby_1659.png`, `crop_crosby_1660.png`, `crop_crosby_1661.png`):
  - the two white front gables and black bargeboards;
  - the dormer and the porch gable with THE CROSBY;
  - the low range with its glazed bay;
  - the red-brick stack;
  - the post sign;
  - the grey palisade.
- Geograph 7602970 (15 Aug 2023, David Dixon, CC BY-SA 2.0): the pub from the road, showing the same front, the
  sign and the palisade.

## What was remodelled (`config/landmarks.yaml`, `config/branding.yaml`, `pipeline/landmark_pubs.py`)

- **The pub** uses the `blocks` model, facing the road (about 215 deg):
  - the main block: eaves 5.3 m, a dark slate roof and black barge boards (new `barge` option);
  - two front gables at 50 and 48 deg, each with windows;
  - a dormer raised on the roof (new `z0` option);
  - a single-storey lean-to along the front;
  - a gabled porch with the door and the panel `crosby_name` (cut-out black letters THE / CROSBY);
  - the low range (eaves 3.4 m) with a white stack and a red-brick stack (top 9.2 m);
  - a glazed bay with a lean roof and shop-style glazing;
  - eight benches in the garden.
- **The post sign** is a `board` on a single tall dark post with the panel `crosby_sign` (1.15 x 1.55 m, drawn by our
  code: a cream board, a dark frame, THE / CROSBY in serif capitals and a drawn motorcycle). Real pub branding is
  allowed under Chris's rule of 13 Dec 2026; source: the film and Geograph 7602970.
- **The garden palisade** is a 1.2 m wall run in grey cladding (`cladding_grey`) in place of the cream fence.

Builder changes, both off by default for every other entry:
- `barge: {look, w}` draws bargeboards on gable ends;
- `z0` starts a block above the ground (a dormer).

ESTIMATED:
- every height and pitch;
- where the blocks sit inside the square map outline (taken from the film and the photograph);
- the window counts on the ground floor;
- the drawing on the sign (the motorcycle is ours, not a copy of the real art).

## Renders and sheet

All under `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/`:

- Before: `outC/before/b_7650.png`, `b_7678_ahead12side0.png`.
- After:
  - `outC/after/a_7650.png`, `a_7678_ahead12side0.png`;
  - from the road at 7,695 m: `a2_7695_camat=14014726lookat=5943248le.png`;
  - `a_7660_camat=1138615lookat=5943230len.png`, which shows the sign; it was drawn before the motorcycle was
    redrawn.
- Film: `outC/film/crop_crosby_1659.png`, `crop_crosby_1660.png`, `crop_crosby_1661.png`, `sheet_crosby23.jpg`.
- Reference photograph: `landmarksC/crosby_7602970.jpg`.
- Sheet (film | before | after): `outC/sheet_crosby.jpg`.

## Measured cost

Section lmc_cr (7.40-7.95 km). Section builds `lmc_*` (on: switch true; off: switch false; the same km range), `tools/view_budget.py` at a 25 m step. No new textures: the new panels go into the existing `bld_brand` atlas, which stays 2048 x 2048; the new looks are vertex tints of existing families. The lap's worst view in v0.30.0 was 1,244,715 triangles and 891 objects (budgets 1.5 M and 1,200).

- Whole section: 331 objects, 554,194 triangles against 331 and 554,618 off: -424 triangles, no new objects.
- Worst 180-degree view (7,550 m): 427,374 triangles against 427,798 (-424); 253 objects either way.

## Open items

- The flat-coloured cards round the pub in the section renders are crowd and tuft cards without their textures (the
  section borrows the 0.30.0 textures). They are not part of this change.
- The palisade is mostly hidden behind the race-day hoardings, as in the film.
- The sign's motorcycle is a simple silhouette; the real one is a detailed drawing.

## Round 2 (T-086, 19 Dec 2026)

Chris, after driving 0.39.1 (18 Dec): "Crosby pub needs building properly". Switch: `scenery.crosby_pub_r2` (needs
`remodel_crosby`). False gives the 15 Dec remodel above; both are kept in `config/landmarks.yaml`.

**What Chris saw** (his stills `c009_005`-`c009_007`, lap 7,665-7,702 m, private): a tall plain two-storey block with
big grey windows and the porch, set far back on a lawn, and before it the next house's tall white gable in red tile
filling the centre screen.

**What the films show.** The 2022 car film is the clearest view (full-size frames, 501.5-503.2 s, lap 7,640-7,668 m;
the 2023 onboard at 165.9-166.1 s agrees, its alignment here is about 40 m out). From the approach, far to near:

- the low range under a big **hipped** slate roof, a red-brick stack standing up its far end wall from the ground, a
  small bay with its own hipped roof, the big glazed bay (white frames, slate lean roof, deep fascia);
- a tall white stack with red pots where the ranges meet;
- the main block **low**, its eaves level with the porch's apex, under a big slate roof with a gabled dormer;
- the wide porch gable with THE CROSBY in black in its apex over the dark door;
- two front gables with black bargeboards, the farther with two windows high in the gable over a pale glazed canopy;
- a white stack at the near end; a red-leaved tree in the garden in front of the stack and the bay.

**What was wrong.**

1. The main block stood a full two storeys (eaves 5.3 m): the pub read as a tall house. SEEN: it is a storey and a
   half under a big roof.
2. The low range's roof was a plain gable hidden behind the main block; the brick stack sat in the middle of a gable.
3. **The pub stood about 24 m too far on.** The map's outline is a plain 21.5 m square. The 2022 film was calibrated
   on two frames 10 m apart (502.11 s at 7,650 m, 502.70 s at 7,660 m): the post sign (7,676 m) and the road's
   vanishing point give a lens of about 69 degrees and a camera turned 11 degrees right, and the house after the pub,
   which the map places right, then falls where the film shows it. With that camera the glazed bay is at about
   7,683-7,688 m, the brick stack about 7,691 m, the porch about 7,675 m, and in the 7,680 m frame no part of the pub
   is left in view, where the map's square would still fill the right of the frame. ESTIMATED: the move (+-5 m).
4. The house after the pub (7,724 m R) was drawn in red tile with its gable the first thing seen. SEEN 2022 film
   503.9-505.1 s: a long white two-storey house, its ridge along the road, dark slate, white stacks on both gables.

**What was built.**

- `move_to_road: {m: 0, along_m: -24, switch: crosby_pub_r2}`: the outline moved back along the road. New `along_m`
  in `pipeline/landmarks.py` (`_move_to_road`); every later step (trees, edges, dressing) sees the moved outline.
- The pub as blocks: the main block (eaves 3.9 m, 44 deg slate roof, black bargeboards), two front gables (the
  farther with two windows high in the gable and a pale canopy), the gabled dormer, the wide porch gable with the
  `crosby_name` panel, the low range under a hipped roof, the glazed bay, the small hipped bay, the white stacks and
  the red-brick stack from the ground. Six benches in the garden.
- The garden palisade from the side road's corner (7,668-7,708 m R), the garden kept clear to 26 m, a red-leaved tree
  at 7,688 m R (the tree placer draws it green: its species is swapped for a common broadleaf, an open item).
- The house after the pub as blocks: white, slate, ridge along the road, a white stack with pots on each gable, a
  lean-to behind.

**Check in the game.** From the approach (7,600-7,670 m) the pub should sit just past the side road on the right,
low and white under big dark roofs, the glazed bay and brick stack at its far end; THE CROSBY on the porch gable;
the house after it long and white with a dark roof.

**Cost.** Section b086a (7.35-8.05 km), switch off against on, `tools/view_budget.py` at 25 m: the build 340,822 ->
338,354 triangles (-2,468), the worst 180-degree view 284,732 -> 282,370 (-2,362, at 7,550 m), objects unchanged
(300; 206 per view). No new texture: the looks are existing families.

**Sheet** (private): `work/buildings_r2_t086/crosby/sheet_crosby.jpg` (film | 0.39.1 | round 2, from the film's
camera at 7,650 and 7,660 m).

## The side road's corners (T-094, 19 Dec 2026)

From review-v0.40.0 point 5: a rubble stone stub about 1.3 m high stood alone on the grass at the side road's near
corner (in 0.39.1 too), and the grey palisade had 14 vertices on the side road's tarmac at about 7,665. Switch:
`scenery.crosby_corner_r3`. False gives 0.40.1.

**What drew the stubs.** `scenery._junction_ends`: every public side road gets a short rubble wall return splayed back
along the side road at each corner of the mouth, whatever the edge beside it. Here the edge is a hedge on the near side
and the palisade on the far side, so both returns stood alone.

**What the film shows.** SEEN 2022 car film 501.5-502.7 s (frames at 7,640 and 7,650): the hedge over a low wall runs to
the near corner and stops at the kerb; the grey palisade starts at the far corner behind the kerb's curve. No stone
pieces at either corner.

**What was built.** A new list `scenery.junction_return_drops` (from_m, to_m, side, switch): no returns at the mouths
it covers; one entry, 7,645-7,685 R. The palisade from the corner starts at 7,676 (was 7,668), past the mouth's far
corner. ESTIMATED: the palisade's start (+-2 m).

**Cost.** Section b3c (7.35-8.05 km), switch off against on: 336,998 -> 336,648 triangles (-350); the worst view
(7,600 m) 276,851 -> 276,581 triangles, 180 objects either way. `walls_on_pad`: the palisade's 22 vertices on the side
road (section stations 7,668-7,669) -> none; 4 -> 3 objects on tarmac (the rest are elsewhere in the section).

**Sheet** (private): `work/buildings_r3_t094/crosby/sheet_crosby_corner.jpg` (film | 0.40.1 | round 3).

**Left.** From the 7,645 view the palisade's first metres sit behind the yellow race-day barriers.
