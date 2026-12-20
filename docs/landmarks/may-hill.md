# May Hill, Ramsey (about 38,400-38,480 m)

Review, research and remodel, 15 Dec 2026 (landmark pass F). The switch is `scenery.remodel_may_hill` in
`config/course.yaml`: true = this remodel, false = as staging-0.33.

Words: **SEEN** = in a film frame; **ESTIMATED** = judgement or a size scaled by eye.

## Where

- **The terrace on the right:**
  - Map footprint bc56389f: 617 m2, 61 x 10.1 m.
  - Its front faces 47°, about 11 m right of the centre line.
  - It runs from built station 38,418 to 38,479.
- **The detached house opposite:** map 2275337f, 329 m2, about 9 m left of the centre line.
- **Film:** 2023 onboard, 784-787 s.

## Faults in staging-0.33 (renders `b_mh_38403.png`, `b_mh_38440.png`)

1. **The terrace.** It was drawn as a grey Victorian terrace with sash windows behind a rubble wall with a grass top.
   - The film shows about ten houses in smooth greige-mauve render under one dark slate roof, with a small front gable
     over each house.
   - The doors are in pairs under flat felt canopies.
   - A low red-brick garden wall with square piers and dark gates runs in front.
2. **The house opposite.** It was drawn as a red-brick barn. The film shows grey roughcast two-storey houses set back
   behind a lawn, with low grey roofs.

## Research (sources)

- **2023 onboard:** 784-787 s, frames `film/f_38403.jpg` and the crop `film/z_mh_terrace.jpg`.
- **Map footprints:** OSM building outlines, `data/raw/iom_building.parquet`.
- No web source was used.

## Remodel

- **The terrace** is a new `model: blocks` entry, "May Hill, rendered terrace with front gables (right)", with
  `model_only` and the switch.
  - Five pair blocks, 12.2 x 10.1 m each.
  - Eaves 5.0 m, under a `slate_grey` gable roof at 35°.
  - Two front gables per pair, ridge running back from the road, 50°.
  - Paired white doors under a `felt_dark` canopy, with small landing windows above.
  - One stack per pair.
  - Wall `render_mauve`, frames `casement_white`.
- **The garden wall** is a `front_garden_walls` run, R 38,414-38,481, with the switch.
  - `brick_red`, 0.75 m, with piers.
  - Ten black gates, at the paired paths.
- **The house opposite** gets a style entry: `pebbledash_grey`, `slate_grey`, hipped at 22°, two storeys, with the
  switch.
- **SEEN:**
  - the render colour, the slate, the front gables, the paired doors and canopies;
  - the brick wall, its piers and gates;
  - the grey roughcast houses opposite.
- **ESTIMATED:**
  - the house count (ten);
  - eaves and gable heights;
  - window sizes and chimney places;
  - gate places, taken from the modelled doors;
  - the wall ends (±3 m);
  - the roof shape opposite.

## Cost

Measured with `tools/view_budget.py <section> --step 25`, section 38.35-38.85 km.

| Measure | Before | After | Change |
|---|---|---|---|
| Triangles in the build | 638,281 | 639,021 | +740 |
| Objects in the build | 257 | 260 | +3 |
| Triangles per view, median | 474,475 | 475,093 | +618 |
| Objects per view, median | 212 | 212 | 0 |

There is no new texture.

## Sheet (scratch, not in the repo)

`C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksF/sheet_mayhill.jpg`.

## Pass G (15 Dec 2026)

- **Greige render** (switch `may_hill_greige`): the terrace's `render_mauve` is swapped for a new family look
  `render_greige` (0.74, 0.72, 0.69; bld_render) with `looks_when`. SEEN: the film's wall in shade samples
  about (105, 104, 109), a neutral grey with hardly any mauve (2023 onboard 786.1 s, pass F frame `film/f_786.1.jpg`). ESTIMATED: the sunlit value.
  Cost: none (a vertex colour).

## Open

- The bins and the small front-garden planting are not drawn.
- The left side's council houses beyond 2275337f are still rule-styled.
