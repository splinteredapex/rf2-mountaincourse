# The Railway Inn, Union Mills (about 4,054-4,060 m, left)

Review, research and remodel, 15 Dec 2026 (landmark pass C). Switch: `scenery.remodel_railway_inn` in
`config/course.yaml`. True gives this remodel. False gives the 0.30.0 inn (the `inn` builder), which is kept in
`config/landmarks.yaml` under `switch: "!remodel_railway_inn"`. Kaneens and the Spar next door are untouched.

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = my judgement or a size scaled by eye.

## Where

- Map outline "Railway Inn", 142 m2, on the left on the inside of the bend. The section build places it at 4,056 m.
- The front range is 10.4 m along the road and faces about 27 deg. There is a 4.1 m annex at the near end (the
  end the riders reach first). The rear wing behind the right half steps down twice.
- 2023 onboard (`work/video_2023`): 106.6-107.8 s, best at 107.0 and 107.25 s.

## Faults in 0.30.0 (renders `before/b_04005`, `b_04030_side`, `b_04040`, `b3_4030_…`)

1. One tall, deep block under one roof over the whole 142 m2 outline, so the near gable reads massive. The real inn
   is a 10.4 m front range with a low annex at the near end and a lower rear wing (map outline; SEEN in the photograph).
2. Sash windows on both floors. The ground floor has two three-light windows with black window boxes either side of
   the door (SEEN, photograph 2009; still the same in the 2023 film).
3. The fascia was plain lettering on a black band. The real board has RAILWAY INN in cream serif capitals, a
   fleur-de-lys and "The Prince of Wales" at its left end, and grapes and "The Grapes" at its right (SEEN, photograph).
4. No hanging baskets and no window boxes (SEEN in both).
5. Stacks in grey stone. They are rendered, dark grey in 2009, with buff pots (SEEN).
6. No race-day deck at the near end. In 2023 an orange-brown slatted deck with spectators stands on the annex at
   about first-floor height (SEEN, film 107.25 s).

## Research (sources; photographs are reference only, not in the repo)

- 2023 onboard 106.6-107.8 s (crop `film/crop_railway_10725.png`):
  - cream render on a black plinth;
  - three white sashes upstairs;
  - the black fascia over the middle of the front;
  - hanging baskets;
  - a stack on each gable with two pots;
  - the slatted deck at the near end.
- Wikimedia Commons, "Railway Inn - Union Mills - Isle of Man - kingsley - 21-APR-09" (21 Apr 2009, CC BY-SA). It
  shows the board's emblems and lettering, the three-light windows and window boxes, and the dark rendered stacks.
- Geograph "Main Road, Union Mills" and "The A1 at Union Mills" (CC BY-SA 2.0): the inn's place in the street and
  its rear wing.
- CAMRA WhatPub (survey of 24 Jan 2026): the inn is open.

## What was remodelled (`config/landmarks.yaml`, `config/branding.yaml`, `pipeline/styles.py`)

The inn uses the `blocks` model (`pipeline/landmark_pubs.py`), with u along the front from the annex end and v back
from the front:

- **Front range** u 4.1-14.6, 6.2 m deep:
  - eaves 5.4 m, cream render on a 0.5 m black plinth;
  - a slate gable roof at 38 deg;
  - three white sashes upstairs with dark sills;
  - two white three-light windows with black window boxes and a dark door downstairs;
  - the fascia board;
  - a small window high in the near gable;
  - a dark grey rendered stack with two pots on each gable.
- **Rear wing**: u 7.3-14.6 to v 9.2 under a cross gable, then a lean-to out to v 11.9.
- **Annex**: u 0-4.1, a flat-roofed single storey (2.8 m) carrying a 1.0 m slatted deck screen in the new look
  `timber_deck` (orange-brown, `pipeline/styles.py`, family `bld_timber`).
- **Hanging baskets**: four small green boxes at 1.95 m.
- **Branding panel** `railway_fascia` (6.6 x 0.55 m, drawn by our code from the photograph): a black board with
  RAILWAY INN in cream serif capitals, a fleur-de-lys and "The Prince of Wales" at its left end, grapes and "The Grapes"
  at its right. Real pub branding is allowed under Chris's rule of 13 Dec 2026; source: the 2009 photograph and the
  2023 film.

ESTIMATED:
- the heights (eaves 5.4 m), the pitch and the rear wing's heights;
- the annex taken as one flat-roofed storey carrying the deck;
- the fascia's size and the drawing of its emblems;
- the baskets' sizes.

## Renders and sheet

All under `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/`:

- Before: `outC/before/b_04005.png`, `b_04030_side.png`, `b_04040.png`, `b3_4030_camat=14817779lookat=151677744.png`.
- After: `outC/after/a_4005.png`, `a_4030_ahead10side3.png`, `a3_4030_camat=996809lookat=6467594lens.png` (before the
  deck look change), and the final `a5_4035_camat=930835height16lookat=634.png` (fascia readable) and `a5_4075_…`.
- Film: `outC/film/crop_railway_10700.png`, `crop_railway_10725.png`, `video_2023_t0107.00.jpg`, `t0107.25.jpg`.
- Reference photographs: `landmarksC/um_Railway_Inn_-_Union_Mills_-_Isle_of_Man_.jpg`,
  `landmarksC/um_Main_Road__Union_Mills_-_geograph.org.uk.jpg`, `landmarksC/um_The_A1_at_Union_Mills_-_geograph.org.uk_.jpg`.
- Sheet (film | before | after): `outC/sheet_railway.jpg`.

## Measured cost

Section lmc_um (3.88-4.45 km). Section builds `lmc_*` (on: switch true; off: switch false; the same km range), `tools/view_budget.py` at a 25 m step. No new textures: the new panels go into the existing `bld_brand` atlas, which stays 2048 x 2048; the new looks are vertex tints of existing families. The lap's worst view in v0.30.0 was 1,244,715 triangles and 891 objects (budgets 1.5 M and 1,200).

- Whole section: 334 objects, 516,605 triangles against 333 and 516,895 off: -290 triangles, +1 object (the deck's new timber look is a separate material object).
- Worst 180-degree view (4,100 m): 435,162 triangles against 435,510 (-348); 262 objects against 261.

## Pass E (15 Dec): the deck

- **Colour, a lap-wide fix** (`pipeline/styles.py`, not switched): `timber_deck` was the brightest look of the
  `bld_timber` family, which raised the family colour, so the deck drew dark and **every `timber_dark` face on the
  lap drew darker** (tint 0.58, 0.80, 0.95). It now belongs to `bld_render` at (0.60, 0.36, 0.25); `timber_dark`'s
  tint is back to 1. The film's boards sample about 150, 110, 95 beside the cream wall's 156, 147, 138.
- **Slats and race days** (`scenery.railway_deck`): the screen is six orange-brown horizontal boards with gaps, 1.2 m
  high (parapet `slats`, new in `pipeline/landmark_pubs.py`), drawn only while `scenery.race_day` is on; off race day
  the annex has a plain flat roof. SEEN: the 2023 race-week onboard (107.25 s) shows the deck full of spectators;
  the 2009 photograph shows no deck. ESTIMATED: that it is a race-week structure, the board count and height.
- Cost (e_um on vs off): +224 triangles, objects unchanged.
- Sheet: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksE/cmp_um.jpg`.

## Open items

- Section renders borrow the 0.30.0 textures, so the panel is drawn from a scratch overlay atlas
  (`--tex-overlay`). Check the fascia in the game after the next full texture build.
- The deck's spectators come from the crowd generator, not from this entry.
- The rear wing is seen only in the photographs (not from the road); its heights are estimated.
