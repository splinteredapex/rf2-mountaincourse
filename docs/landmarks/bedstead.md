# Bedstead, the estate on the right (about 59,160-59,335 m)

Review, research and remodel, 15 Dec 2026 (landmark pass F). The switch is `scenery.bedstead_estate` in
`config/course.yaml`: true = this remodel, false = as staging-0.33.

Words: **SEEN** = in a film frame; **ESTIMATED** = judgement.

## Faults in staging-0.33 (renders `b_bd_59200.png`, `b_bd_59240.png`)

- The estate was drawn as Georgian sash houses in cream and magnolia, under slate and orange-red tile.
- The film shows modern (1980s-2000s) detached houses and chalet bungalows:
  - brown concrete-tile roofs;
  - bay gables to the road, several with mock-Tudor black-and-white timbering;
  - walls in white and buff render and in red brick.

## Research (sources)

- **2023 onboard:** 1220.8-1222.7 s. The crops `film/z_bed_1221.6.jpg` and `film/z_bed_1222.6.jpg` are in the pass F
  scratch.

## Remodel

- **A dict range** in `house_types.semi_1930s.forms_v031.ranges`:
  - from 59,160 to 59,335 m, right side, `switch: bedstead_estate`;
  - bay gables on, semis drawn as detached houses;
  - walls: `render_white`, `pebbledash_buff`, `brick_red`, `render_cream`;
  - roofs: `tile_brown`. The range also lists `tile_dark_brown` at weight 1, but that look is family-only and not a
    house atlas cell, so `_pick` drops it and every roof is `tile_brown`.
- **Seven typed houses**, all with the switch:

  | Station (R) | Mock-Tudor | Wall |
  |---|---|---|
  | 59,187 | yes | white |
  | 59,206 | yes | white |
  | 59,227 | yes | buff pebbledash |
  | 59,240 | no | red brick |
  | 59,255 | yes | cream |
  | 59,270 | no | red brick |
  | 59,292 | no | white |

- **Generator support** in `pipeline/house_types.py`:
  - `_sw_on`;
  - `zone_1930s(c, where, sw)` honours a range's `switch`;
  - `apply_1930s` skips a type whose switch is off.
- **SEEN:** the brown tiles, the bay gables, the Tudor timbering, the wall colours and the brick.
- **ESTIMATED:** which house is which (by station, ±10 m) and the palette weights.

## Cost

Measured with `tools/view_budget.py <section> --step 25`, section 58.7-59.35 km.

| Measure | Before | After |
|---|---|---|
| Triangles in the build | 340,899 | 341,172 (+273) |
| Objects in the build | 352 | 352 |
| Triangles per view, median | 308,747 | 309,368 |

There is no new texture.

## Sheet (scratch, not in the repo)

`C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksF/sheet_bedstead.jpg`.

## Pass G (15 Dec 2026)

- **Dark brown roofs** (switch `bedstead_dark_tile`). The pass F weights named `tile_dark_brown`, but house_types
  dropped it without a word, so the roofs fell back to `tile_brown`. Now a weight whose look is unknown, or is a
  textured-family look while `house_family_looks` is off, is dropped with a warning in the build log, and
  `house_family_looks` (on) lets the family looks (tile_dark_brown, render_greige, ...) be used in the weights.
  The range and the typed houses swap `tile_brown` for `tile_dark_brown` with `looks_when`; where a film note's roof
  wins ("red-brown tiles"), the type's swap applies to the note's look too. SEEN: the dark brown roofs (2023 onboard
  1220.3-1220.9 s). Offline the roofs read only about 15% darker (the renderer shows the vertex tint weakly): check in the
  game.
- **Chalet bungalows** (switch `bedstead_chalets`, with `bedstead_estate`). Two of the right-hand houses
  (59,255 R mock-Tudor, white; 59,270 R brick) are drawn as chalet bungalows: one and a half storeys, a steep gabled
  roof (40-42 degrees), dormers that skip the single bay. SEEN: the dormers and the low eaves (2023 onboard
  1220.3-1220.9 s). ESTIMATED: which mapped house each is (section builds place the stations up to 10 m off, so a
  chalet can land on the neighbour), pitch and dormer size.
- Cost: -1.3 k triangles in the section (the chalets are smaller than the two-storey houses they replace); objects
  unchanged.
- Sheet: `sheet_bedstead.jpg` (pass G scratch).

## Open

- The roadside bank and hedge in front of the estate decide how much of it shows. They were not changed.
- Check the dark brown in the game; if it still reads light, deepen `tile_dark_brown`'s tint (styles.FAMILY_ONLY).
