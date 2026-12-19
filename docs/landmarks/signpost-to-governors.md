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

## The Nook lane, what was left (T-066, 18 Dec)

Three new switches in `config/course.yaml` `scenery`, all on, each needing `nook_lane` too. Film: 2023 onboard
(`video_2023`) 1,228.6-1,240.8 s, 2022 car film 3,224.4-3,228.6 s, 2025 onboard 1,016.8-1,019.2 s. The 2023 timing here
runs about 20-25 m early (see the anchor answer below), so every station read from it is ESTIMATED +-10 m.

- **`nook_island`**: the planted island between the lane and the A18 before the roundabout (data/junction_layouts.yaml,
  `islands`, kind kerbed with a `strip`: the ground between the course's left edge and the A18 from 59,797 to 59,840 m,
  cut where the strip narrows under 0.9 m). Black-and-white raised kerb, grass top, rhododendrons and shrubs with some
  fuchsia, a keep-left bollard on its nose. SEEN 2023 1,237.6-1,238.9 s (kerb, planting, bollard). ESTIMATED: the
  outline (map geometry), planting density and kinds. The surveyed sod bank on the left 59,794-59,829 gives way to it
  (survey_edge_fix open_grass). Raised black-and-white kerbs along the lane's edges (data/roadside_reference.csv,
  `kerb_painted`): left 59,613-59,675, right 59,600-59,652, SEEN 2023 1,231.0-1,233.3 s; the flat painted band from
  the paint survey stays under them. `false` = the plain strip and the flat paint of 0.39.1.
- **`nook_fences`**: the lane's right side 59,581-59,669 (config/course.yaml `survey_edge_fixes`): a field gate opening
  at 59,581-59,586 with a steel five-bar gate (junction_layouts furniture `field_gate`), a dark-stained timber board
  fence 59,586-59,621 (top flag `D`: drawn in the dark timber cladding with a tint, as the `fence` material takes no
  colour), a low sod bank 59,621-59,639 and post-and-rail 59,639-59,669. SEEN 2023 1,230.8-1,233.3 s. The A18's east
  side gets a 1.2 m post-and-rail fence 5-110 m along the arm (junction_layouts `fences`), SEEN 2022 car film
  3,226.6-3,228.0 s. `false` = the brown board fence rows of 0.39.1, no gate, no A18 fence.
- **`nook_boards`**: the Arai boards on the right of the hairpin approach start at 59,824 (config/dressing.yaml
  `race_day.mouth_fixes`), SEEN 2023 1,238.3-1,238.6 s. Before that the right side is a low rubble wall with ivy, then
  the hedge bank (SEEN 1,235.8-1,238.0 s). 0.39.0 lost the row when its hairpin line moved; 0.39.1 brought it back.
  `false` = the boards from 59,829 as in 0.39.1.

Section build (nook, 58.90-60.30 km; section figures, not the lap): scenery faces 283,894 to 287,702 (+3.8 k), objects
464 to 465, boards 108 to 112 m, island shrubs 44, painted kerb on the island 65 m, A18 fence 108 m.

**Answers to the four station questions (not applied; the coordinator decides):**

1. The 2023 anchor 1,229.6 s = 59,527 m is about 23 m early (+-8 m). The model's split of the lane from the A18 is at
   about 59,572 m; the frames show the nose passing at 1,230.1-1,230.2 s, which the alignment puts at 59,548-59,551 m;
   the 2025 film puts the mouth's yellow panels at 59,553-59,585. Moving the anchor to about 59,550 m keeps the far end
   (1,240.8 s = 59,847 m) and gives 31.5 m/s from 1,227.6 s, a plausible braking speed. The T-037 mouth_fixes that move
   the closure rows on 27 m would then double-shift: retune them with the anchor.
2. The painted-kerb row 59,452-59,500 L (1,228.2 s) lies before the anchor; frames 1,228.4-1,229.2 s show the white
   kerb along the left below the yellow panels up to the mouth. Moving the anchor carries it on by interpolation, so no
   separate edit is recommended; if a fix is wanted, end it at the mouth's near corner (about 59,560).
3. The 2025 red-and-white blocks 59,581-59,613 L and the marshals there (1,017.2-1,018.2 s, low camera, heavy lean) are
   the mouth's closure kit seen 20-35 m late; 2023 1,230.2-1,231.4 s shows only grass and the start of the kerb there.
   They are low confidence (not drawn) and race-day life (off), so no build effect; dropping them is tidy, not needed.
4. The 13 rows of `subaru_2011_speed` in 59,550-59,850 are read only by `config/track.yaml` `ai.pace_reference`, whose
   zones do not include the Nook, so they change nothing. That car drove the A18 (open roads), not the lane: leave them,
   and never add a pace zone here.

**Not done**: the roundabout's other arms. Governor's Road east and Glencrutchery Road to the mini roundabout are drawn
as map ribbons already; the divided Governor's Road entry with its island and the A18's two-lane entry with arrows and
splitter need the roundabout drawn as a layout of its own (ring and arms), which reaches into the landmark ring and the
Nook layout: a task of its own.

## Governor's Bridge paint (T-071 third part, 19 Dec)

The white nose between the course's lane and the A18 (`markings.governors_nose`) and the A18's give-way line at the ring
(`markings.governors_a18_give_way`) are drawn, each switchable (false = the paint as driven in 0.39.1); the map's ring
pieces are no longer laid under the ring (`owns_ring_lines`). Details: `docs/junctions/governors-roundabout.md`.

## T-071 fourth part (19 Dec)

Reason first: `docs/windows-findings.md` 19 Dec 20:12. Three switches, all on; course line, heights, width, camber,
surface and course paint unchanged (every RaceSurface object hashes the same; `road_paint_items.csv` identical).

- **The pillar's clearing keeps the blue block** (`road.islands` pillar island `keep_looks`, false = lap 0.40.14): the
  2.5 m clearing of RaceDay faces had cut the 22 faces of the block's ARAI print. SEEN 2023 onboard 1,241.0-1,241.8 s,
  1,242.8 s: the block's end 0.4-0.6 m past the drum. The block itself still stands about 2.5 m from the pillar's centre
  (config/landmarks.yaml `pad3`, objects lane); its move against the drum is that lane's (numbers in T-071's log).
- **The ring has no paint of its own**: no disc, arrows or ring lines in the 2022 car film (3,247.0-3,251.5 s) or the
  2023 onboard (1,241.0-1,241.8 s): the centre is raised setts, a black-and-white kerb and red brick. Nothing drawn.
- **Governor's Road entry** (`scenery.governors_entry_seen`, false = lap 0.40.14): one row of long dashes at the ring
  (SEEN 2022 car film 3,250.5-3,252.0 s; sizes ESTIMATED as the A18's 0.9 m / 0.6 m); the splitter island paved, not
  grass (SEEN same film and 2023 1,241.4-1,241.8 s). The triangle stays ESTIMATED.
- **The A18 meets the ring** (`scenery.governors_a18_mouth`, false = lap 0.40.14): the Nook layout takes the landmark
  ring and a quiet area (`course_contact: false`) of tarmac on the A18's east side, from its node at 59,820 to the
  ring. The mapped east kerb reached the ring at 145 degrees from the course-to-island bearing with grass between; the
  films put it at about 104. A stone wall the build stands at the ring's north-east (from about 91 degrees, running
  north-west 11 m) is where the film's footway would be, so the area stops 1.9 m short of it and the kerb meets the ring
  at about 125 degrees. ESTIMATED: the kerb's line. The course's verge is paved where this tarmac meets it
  (59,836-59,847 L); the ground under the new tarmac is levelled (trees there stand up to 2.4 m higher).

## Open

- The whitewashed wall end and pillar at the hairpin nose (film 1242.7 s) are faint in the render.
- Yellow barriers at 59,553-59,585 L come from a 2025 row; the 2023 film shows grass and a cone there (with nook_lane on
  they are clipped; see above).
- The 2023 alignment runs slightly backwards between 1240.8 s (59,847) and 1242.4 s (59,860).
