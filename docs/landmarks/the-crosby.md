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
