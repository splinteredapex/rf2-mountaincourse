# Signpost Corner, the Bedstead, the Nook and Governor's Bridge (about 58,800-60,000 m)

Review, 15 Dec 2026 (landmark pass G). The Bedstead itself is in `bedstead.md`.

Sources: 2023 onboard 1207-1246 s (frames `sp_1209.4.jpg`, `sp_1210.2.jpg`, and the pairs `pair_59540.jpg`,
`pair_59855.jpg`, `pair_59930.jpg` in the pass G scratch). No web photos were used.

## Signpost Corner (switch `scenery.signpost_bungalows`)

- **Fault:** the left side of the corner (58,823, 58,891, 58,924 L) was drawn as two-storey houses: a magnolia one
  under red tile, a white one and a pebbledash one under slate. The film shows a row of 1960s-80s bungalows, white
  and cream with front gables under brown and grey concrete tile, on a grass bank where the crowd sits. The right
  side has a chalet bungalow with a mock-Tudor gable behind a brown timber fence.
- **Change:** a `semi_1930s` range 58,800-58,960 (both sides) with the new `as_bungalow: true` (house_types: every
  semi, villa or detached house in the range is drawn as a bungalow), walls render white/cream/pebbledash, roofs
  dark brown, brown and grey tile; a typed house at 58,926 R as a Tudor chalet bungalow (render cream, dark brown
  tile, 40 degrees).
- SEEN: bungalows on both sides, the chalet, the colours. ESTIMATED: the range ends, the weights, which mapped house
  is the chalet (a film note's "brown tiled roof" wins its roof).
- Cost: inside the Bedstead section's -1.3 k triangles (bungalows are smaller than two-storey houses).
- Sheet: `sheet_signpost.jpg`.

## Signpost Corner shield blocks (switch `signpost_shields`, on)

- SEEN (2023 onboard 1208.9-1210.3 s; 2025 1001.2 s): a run of printed blocks on the grass on the right through the
  corner, alternating pale yellow and dark brown, each with a raised three-finger hand in a shield (not the three
  legs). Drawn as our own panels `sp_shield_yellow` / `sp_shield_dark` (config/branding.yaml), laid by the new
  landmark type `block_run` (pipeline/landmark_models.py): 18 blocks of 1.25 x 1.0 x 0.6 m along 58,892-58,924 R,
  3.4 m beyond the edge. ESTIMATED: block size, gap, offset. The survey boards along the same stretch are clipped
  (config/dressing.yaml, same switch) so they do not double up.
- Cost: 18 boxes (about 216 triangles), merged into the landmark objects; two cells in the `bld_brand` atlas
  (needs the full `textures.py lap` step of the next lap build to show).
- Sheet: `startnook/after/sp_sheet.jpg`.
- T-062 (18 Dec 2026, switch `signpost_boards_on_fence`, on): SEEN 2023 onboard 1209.4-1210.2 s, the row is thin
  boards hung flat on the brown close-boarded fence behind the grass verge, not blocks on the grass. Now 16 boards
  1.25 x 1.0 x 0.10 m with 0.15 m gaps, front 3.94 m and back 4.04 m from the edge, against the fence's face (4.00-4.08 m,
  measured in the 0.39.0 lap's scenery_s12.obj from the survey row 58,872-58,930 R fence_timber). ESTIMATED: depth, gap.
  Section figures (58.70-59.05 km): scenery faces 76,317 -> 76,297, objects 134 -> 134, no new texture.
  Still not as the film (outside the objects lane): the fence is drawn as a smooth wall about 1.85 m high in the
  `fence` material (generic timber grain, no vertical boards); the film's fence is lower and visibly boarded, and the
  verge in front looks wider (fence about 5-6 m from the edge by eye, ESTIMATED). Sheet (private):
  `work/signpost_t062/sheet_t062.jpg`.

## The Nook and Governor's Bridge: film re-fit (data)

- Two checked anchors added to data/film_anchors.csv (2023 1227.6 s = 59,487 m, the drive and house abeam on the
  right; 1229.6 s = 59,527 m, the Nook turn-in at the closed old road mouth). The 2023 roadside and race-day survey
  rows between 1219.6 and 1240.8 s were re-placed through the checked alignment: junction rows against the map went
  from median 36 m / worst 72 m to median 8 m / worst 16 m. The 59,422 R opening drop is off (the estate road now
  lands at 59,477 R), and the Nook barrier clip moved to 59,513-59,532 L.
- Governor's Bridge reviewed against the re-fitted pairs: the dip, the high stone wall and bank on the right and the
  hoardings match. The boards print house slots where the film shows Arai (sponsors not reproduced, Chris 14 Dec).
- Sheets: `startnook/after/nk_sheet.jpg`, `gv_sheet.jpg`, `gh_sheet.jpg`.

## The Nook to Governor's: the course on the lane (T-037, 18 Dec)

Chris decided on a card (18 Dec) to move the course off the A18 onto the lane it really takes. Switch
`scenery.nook_lane` (config/course.yaml), on; `false` = the 0.37 course on the A18. Reason and numbers:
docs/windows-findings.md, 18 Dec (T-037).

- **The lane** (config/course.yaml `road.reroutes`): OSM "Old Bemahague Road" (way 160422203), 294.6 m from the Nook node
  (map 59,563.78) to the roundabout ring (59,853.83), up to 25.3 m west of the old line (59,638). SEEN 2023 onboard 1,229.6-
  1,240.8 s (turn right off the wide road; edge lines both sides, no centre line, the paint survey already said so);
  SEEN 2022 car film 3,226.6-3,228.5 s (the car stays on the A18 with the lane's kerbed nose on its right). ESTIMATED:
  the width 6.0 m (5.5-6.5 m from the frames), the joins, and the heights (the lane is bridged straight between the
  measured heights at its ends, 0 to 1.5 m below the A18; Chris's car laps drove the A18). Stations are kept: nothing
  beyond the span moves.
- **The A18** (data/junction_layouts.yaml "The Nook and Bemahague Road", same switch): drawn from the Nook node to where
  it meets the course again at the ring, 7.3 m, centre dashes from 10 m to 270 m (the main road's, MAP class and the
  2022 car film), kerbs both sides, a 1.8 m footway on the east side, eight lamp columns on the east side (SEEN 2022 car
  film, spacing ESTIMATED), heights from the height model plus its own logged heights (`heights: map_line`). It never
  changes the ground under the course. The strip between the roads is the ground model with the surveyed shrubs
  (rhododendrons SEEN 2023 1,230.2 s); no separate kerbed island is drawn (ESTIMATED: its kerb near the roundabout).
- **Race day** (config/dressing.yaml `race_day.mouth_fixes` and `clip`, switch nook_lane): the 2023 closure rows move on
  27 m to the A18's mouth: yellow panels along the left kerb 59,530-59,561, the wrapped block, bales and chevron block
  across the mouth at the road edge 59,564-59,577, two marshals behind them, nothing on the left past it (the 2025 row's
  panels there are clipped). SEEN: what stands; ESTIMATED: the 27 m, from where the split falls in the frames (the 2023
  anchor 1,229.6 s = 59,527 in data/film_anchors.csv looks about 25-30 m early for the split; not changed). The cones
  and red board at the split's nose (config/landmarks.yaml, 59,836 L) now stand on the A18 where it rejoins.
- **Not done**: the roundabout's other arms, the mini roundabout at 60,007 m. No recorded pass is possible on the lane: it and the dip are closed to the public (Chris, 18 Dec 2026).

## Open

- The whitewashed wall end and pillar at the hairpin nose (film 1242.7 s) are faint in the render.
- Yellow barriers at 59,553-59,585 L come from a 2025 row; the 2023 film shows grass and a cone there (with nook_lane on
  they are clipped; see above).
- The 2023 alignment runs slightly backwards between 1240.8 s (59,847) and 1242.4 s (59,860).
