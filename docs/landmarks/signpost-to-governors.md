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

## The Nook and Governor's Bridge: film re-fit (data)

- Two checked anchors added to data/film_anchors.csv (2023 1227.6 s = 59,487 m, the drive and house abeam on the
  right; 1229.6 s = 59,527 m, the Nook turn-in at the closed old road mouth). The 2023 roadside and race-day survey
  rows between 1219.6 and 1240.8 s were re-placed through the checked alignment: junction rows against the map went
  from median 36 m / worst 72 m to median 8 m / worst 16 m. The 59,422 R opening drop is off (the estate road now
  lands at 59,477 R), and the Nook barrier clip moved to 59,513-59,532 L.
- Governor's Bridge reviewed against the re-fitted pairs: the dip, the high stone wall and bank on the right and the
  hoardings match. The boards print house slots where the film shows Arai (sponsors not reproduced, Chris 14 Dec).
- Sheets: `startnook/after/nk_sheet.jpg`, `gv_sheet.jpg`, `gh_sheet.jpg`.

## Open

- The whitewashed wall end and pillar at the hairpin nose (film 1242.7 s) are faint in the render.
- Yellow barriers at 59,553-59,585 L come from a 2025 row; the 2023 film shows grass and a cone there.
- The 2023 alignment runs slightly backwards between 1240.8 s (59,847) and 1242.4 s (59,860).
