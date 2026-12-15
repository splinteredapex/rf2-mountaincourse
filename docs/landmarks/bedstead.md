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

## Open

- The film's roofs are darker brown than `tile_brown`. To use pass E's `tile_dark_brown` here, house_types needs it
  as a roof cell.
- Several houses are chalet bungalows with dormers. The range draws them two storeys.
- The roadside bank and hedge in front of the estate decide how much of it shows. They were not changed here.
