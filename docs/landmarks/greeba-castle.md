# Greeba Castle (about 9,440-9,465 m, right, 80-90 m from the road)

Review, research and model, 15 Dec 2026 (landmark pass C). Switch: `scenery.greeba_castle` in `config/course.yaml`.
True gives the castle and its name board. False gives the 0.30.0 state, where the map outline is drawn by the
generic building rule and there is no board.

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = my judgement or a size scaled by eye.

## Where

- The map outline (Overture 99e0c583) covers 477 m2, about 87 m right of the road on the hillside. The section build
  places it at 9,457 m.
- The name board is on the tall stone wall at the roadside. The 2023 film shows it at 194.45-194.6 s. The film survey
  puts that stretch of wall at 9,348-9,422 m R, and the board is placed at 9,405 m.
  - Note: `data/film_alignment.csv` is about 90 m off here. The survey's times are the reliable ones: they put 194.5 s
    at about 9,400 m.
- 2025 onboard (Harrison, `work/video_harrison`): 161.7-162.3 s shows the castle's pale castellated top and a turret
  above the trees.

## Faults in 0.30.0 (renders `before/b_9300`, `b_9395_ahead10side0`, `b8_9420_…`)

1. Not a landmark. The rule drew the outline as a generic grey block with a flat roof, hidden in the wood. The real
   house is a pale, castellated two-storey Victorian mansion with octagonal crenellated turrets (SEEN, Harrison
   2025 at 162.1 s; Geograph 105936).
2. The black GREEBA CASTLE board on the wall was missing (SEEN, 2023 at 194.45-194.6 s).

## Research (sources; photographs are reference only, not in the repo)

- 2025 Harrison onboard 161.7-162.3 s (crop `film/crop_gc_tower.png`): a pale castellated block and a turret above the
  trees, up the bank to the right.
- 2023 onboard 194.45-194.6 s (crops `film/crop_gcsign_s09320.png`, `crop_gcsign_t0194.45.png`): a black board with
  GREEBA / CASTLE in cream serif capitals and a small third line with an arrow pointing left.
- Geograph 105936 (14 Jan 2006, Andy Stephenson, CC BY-SA 2.0): the front from the drive. It shows:
  - pale grey render;
  - two storeys of tall sash windows with label moulds;
  - crenellated parapets;
  - octagonal corner turrets with crenels.
- Wikipedia, "Greeba Castle": built 1849 by John Robinson of Douglas; Hall Caine's home from 1896 to 1931.
- Isle of Man Today, 9 Mar 2023 (sale notice): a Victorian castellated property in about seven acres, with a
  converted stable block.

## What was modelled (`config/landmarks.yaml`, `config/branding.yaml`, `pipeline/landmark_pubs.py`)

- **The castle** uses the `blocks` model (front to the south, 180 deg), in pale grey-beige render (`render_grey_beige`):
  - **Main block A**: 16.3 x 11.9 m, eaves 7.4 m, a flat lead roof behind a crenellated parapet:
    - two storeys of sashes under stone label moulds (`sill_stone` eyebrows);
    - three octagonal crenellated turrets;
    - two stacks.
  - **Block B**: stepped back, eaves 7.0 m, crenellated, with one turret.
  - **The back ranges** C, C2, D and E follow the map outline: plainer, lower, one under a slate gable.
- **The name board** is a `board` at 9,405 m R, 0.95 x 0.62 m, 1.15 m up (just above the race-day hoarding), on the wall's face (0.24 m beyond the edge), with panel `greeba_board`
  (drawn by our code: black, GREEBA / CASTLE in cream serif capitals, an arrow and a rule for the illegible third line).

Builder changes (new options, unused by every other entry):
- `turrets: [{u, v, r, top, sides, look, crenel, cap}]` draws an octagonal prism with merlons and an optional cap;
- `parapet.crenel: {w, gap, h}` adds merlons on a parapet.

ESTIMATED:
- every height;
- the turrets' places and sizes;
- which side faces the road;
- the back ranges;
- the board's station (+-15 m) and size.

## Renders and sheet

All under `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/`:

- Before:
  - `outC/before/b_9300.png`, `b_9395_ahead10side0.png`;
  - the castle from 34 m up with the trees hidden: `b8_9420_camat=5871449434height340looka.png`. Only the old grey
    block's top edge shows in the wood.
- After:
  - `outC/after/a_9300.png`, `a_9395_ahead10side0.png`;
  - the castle from 34 m up with the trees hidden: `a8_9420_camat=38113height340lookat=147.png`;
  - the board on the wall: `a13_9397_camat=242276height16lookat=164.png` (`test_nowall.png`: the first place, hidden in the wall).
- Film: `outC/film/crop_gc_tower.png`, `crop_gc_0161.70.png` to `crop_gc_0162.30.png`, `crop_gcsign_s09320.png`,
  `sheet_greeba23.jpg`, `sheet_greebaH.jpg`.
- Reference photograph: `landmarksC/greeba_castle_105936.jpg`.
- Sheet (film | before | after): `outC/sheet_greeba.jpg`.

## Measured cost

Section lmc_gb (9.10-9.75 km). Section builds `lmc_*` (on: switch true; off: switch false; the same km range), `tools/view_budget.py` at a 25 m step. No new textures: the new panels go into the existing `bld_brand` atlas, which stays 2048 x 2048; the new looks are vertex tints of existing families. The lap's worst view in v0.30.0 was 1,244,715 triangles and 891 objects (budgets 1.5 M and 1,200).

- Whole section: 325 objects, 669,412 triangles against 325 and 667,560 off: +1,852 triangles (turrets, merlons, the back ranges and the board), no new objects.
- Worst 180-degree view (9,175 m): 399,248 triangles against 397,374 (+1,874); 239 objects against 238.

## Pass E (15 Dec): the terrace

- `scenery.greeba_terrace`: a coped stone retaining wall and terrace (block rect [11.0, 36.5, -4.5, 11.9], stone_manx,
  flat top behind a 0.6 m parapet with stone coping), and every block of the house seated on its own ground (`seat:
  own`, new in `pipeline/landmark_pubs.py`) instead of the outline's highest point, so the house reads as two
  storeys on a levelled terrace with a retaining wall of about 3 m below it, not a two-storey blank base.
  SEEN: the levelled terrace in the 2006 photograph (Geograph 105936). ESTIMATED: the terrace's extent and height.
  `false` = the staging-0.33 blocks.
- Cost (e_gb on vs off): +68 triangles, objects unchanged.
- Sheet: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksE/cmp_gb.jpg` (trees hidden, raised camera).

## Open items

- The range up the slope to the right of the castle (a separate map building) still shows tall blank walls.
- The "barn" 980def70 at 9,366 m R (timber_dark, flat) reads as a big brown wall up the bank. It may be the
  castle's converted stable block; it was left unchanged.
- The name board stands 0.24 m out and 1.15 m up (render `a13_9397_…`); check it in the game.
