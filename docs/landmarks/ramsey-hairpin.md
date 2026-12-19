# Ramsey Hairpin approach, the bungalows on the right (about 39,190-39,320 m)

Review, research and remodel, 15 Dec 2026 (landmark pass D). Switch: `scenery.remodel_hairpin` in `config/course.yaml`
(true = this remodel; false = 0.30.0, the rule and film-row styles).

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = judgement or a size scaled by eye.

## Where

- No house stands at the hairpin itself (wooded; see the 12 Dec note in `config/landmarks.yaml`). The houses the
  rider sees are on the approach, below the road on the right: map 42e20ec5 (191 m2, 39,195 m), 38d1b39a (311 m2,
  39,230), e7c13915 (205 m2, 39,260), 7aac7b72 (126 m2, 39,284), 4f13f65d (169 m2, 39,309, 49 m back). All 18-20 m
  beyond the edge except the last.
- 2023 onboard 806.6-808.4 s.

## Faults in 0.30.0 (renders `before/b_39180.png`, `b_39220.png`, `b_hp_high.png`)

1. Roofs grey slate or grey tile, one a magnolia house under a dark slate pyramid, one a magnolia two-storey villa.
   The film shows WHITE bungalows under DARK BROWN concrete-tile roofs, one a chalet bungalow with dormers.
2. From the road at rider height the houses are hidden in the build by a tall ivy-covered bank and trees on the right;
   the film shows a dry-stone wall low enough to see the bungalows' roofs and white walls over it (806.6 s). Not fixed
   here (an edge, not a landmark): see Open.

## Research (sources)

- **Film, primary:** 2023 onboard 806.6 s (a hipped white bungalow beyond the wall, the red sponsor board in front, a
  long white bungalow beyond it), 807.6 s (a steep dark brown tile roof with dormers in white frames behind the
  hedge), 808.4 s (a low brown tile roof with a timber deck rail and a palm, North Barrule beyond). Crops
  `film/c_hp0-2.jpg`, sheet `film/sheet_hp.jpg`. The film row 39,207-39,264 R: "white bungalow and red-sheeted
  building works".
- No web source was needed for colours; Geograph search pages refused automated fetches (403).

## Remodel

- Five `station_ref` + exact-area style entries (`config/landmarks.yaml`, "Ramsey Hairpin approach, ..."): white
  render, `tile_brown`, one storey; hipped for the bungalows; the chalet (e7c13915) drawn with the `inn` model as one
  storey under a 42 deg gabled roof with two dormers on the road slope.
- SEEN: white walls, brown tile roofs, one storey, dormers on one. ESTIMATED: roof shapes and pitches, the dormer
  count's slope, the fifth house (not picked out in the film; styled as its neighbours).

## Cost

Measured with `tools/view_budget.py <section> --step 25` on section builds with the switch on and off (15 Dec; section 39.0-39.6 km): the build 316,699 -> 317,194 triangles (+495, the chalet's dormers and model), objects 286 both; per view median 298,183 -> 298,678. No new texture.

## Renders and sheets (scratch, not in the repo)

`C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksD/`: `sheet_hairpin.jpg`
(film 806.6 s | before | after, the last two from 9 m up with the trees hidden, since at rider height the bank and
trees hide every house in both builds), `before/b_hp_high.png`, `after/a_hp_high.png`, `hp_look_cmp.jpg`.

## Pass E (15 Dec): edge and roofs

- **Edge 39,178-39,262 m R** (`scenery.hairpin_edge_film`, `config/course.yaml` survey_edge_fixes and
  survey_tree_fixes): the tall ivy bank became the dry-stone wall the 2023 onboard shows. 39,178-39,205 low with a
  clipped hedge to 1.2 m, 39,205-39,228 at 1.1 m, 39,228-39,262 at 1.0 m with a hedge to 1.5 m; the canopy row
  thinned to five trees (a sycamore, a cordyline, a cherry and two hawthorns) placed where the film shows trees, so the
  bungalows show over the wall. SEEN: the wall, its height against the riders, the gaps. ESTIMATED: the exact heights,
  the tree species and places.
- **Roofs** (`scenery.tile_dark_brown`): the five Hairpin bungalows and the Hillberry bungalow swap `tile_brown` for a
  new family-only look `tile_dark_brown` (0.30, 0.22, 0.19) through the entry's `looks_when`. The film's roofs sample
  about 135, 125, 122 (Hairpin) and 145, 124, 98 (Hillberry); `tile_brown` drew about 160, 144, 107. ESTIMATED value.
  The lap's other `tile_brown` roofs are unchanged.
- Cost (section e_hp on vs off): -200 triangles in the build, objects unchanged; worst view +142 triangles.
- Sheet: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksE/cmp_hp.jpg` (off left, on right, at 39,175, 39,200 and 39,240).

## Open

- The wall's stone texture reads lighter than the film's dark, weathered wall (lap-wide stone look, unchanged).
- The deck rail, the palm and the red sponsor board are not modelled.
