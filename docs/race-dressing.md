# Race-week dressing (T-105, 19 Dec 2026)

Chris, 19 Dec 2026: "let's add race-week dressing everywhere films confirm it exists. The only thing I don't want at the
moment are crowds, campsites and cars etc. but we should add barriers, marshall huts, tyre walls, and bales (not an
exhaustive list) wherever we're confident they exist". Marshal figures, flags on poles and bunting: "None of them yet".
Research behind it: `docs/race-dressing-audit.md` and `data/race_dressing_audit.csv` (471 film rows).

## Switches (`config/dressing.yaml`, `race_day`)

| Switch | Draws | false restores |
| --- | --- | --- |
| `life` (stays **false**) | people, marshal figures, tents, gazebos, toilets, vans, car parks, campsites, and the rule-placed kinds `marshal_posts_at_corners`, `tv_towers`, `enclosures` (ESTIMATED: no film row) | (true = as 0.35.1) |
| `fixed.marshal_posts` | film marshal posts: the board on two posts, red flag box, bench; no figure; a post within 15 m of a scaffold row is that platform's board | none, as 0.40.5 |
| `fixed.marshal_huts` | film huts: timber, sentry box, steel site cabin, caravan, stone shelter; not where a landmark hut stands (45 m, 90 m for stone or permanent ones) nor a gazebo | as 0.40.5 |
| `fixed.scaffold_platforms` | film `scaffold` rows (marshal and viewing platforms) | as 0.40.5 |
| `fixed.tv_towers` | film `tv_tower` / `camera_platform` rows | as 0.40.5 |
| `audit.bale_groups`, `.scaffold`, `.huts`, `.post_boards`, `.flag_panels` | audit rows of med or high confidence that nothing else draws (`covered = no`), at the row's station and side; `audit.skip` drops the Mountain Box rows (drawn by `round_bales`) | not drawn, as 0.40.5 |
| `pieces` | single pieces placed from one frame (the Raven's padding, Ballacraine's bales) | not drawn, as 0.40.5 |
| `mouth_fixes.t105` | the four mouths (below) | as 0.40.5 |
| `models.tyre_stack` | stacked 12-sided tyres with shoulders, bead hole and strap, side by side as a wall | one 8-sided drum |
| `models.scaffold_platform` | standards, ledgers, braces, deck, guard rails, toe boards, ladder, board from the notes | the 3.2 m camera tower |
| `models.post_colour` | the post board in the colour the notes give | white board |
| `models.hut_from_notes` | a "container" or "cabin" row is the steel site cabin | the timber hut |
| `models.bale` | each bale a little different, flattened foot, domed ends | the regular 16-sided drum |
| `models.air_fence` | rounder, fuller section, smooth normals | the faceted pillow |
| `models.pole_pad` | 12 smooth sides | 6 flat sides |
| `models.island_bales` | Governor's island bale ring kept (it was cleared from 0.33 on: its material was not in the island's keep list) | as 0.40.5 (no ring) |

Every piece is RaceDay (solid, with collision). No new material, no alpha-tested material.

## The four mouths (review-v0.40.4)

| Mouth | Film (SEEN) | Now drawn |
| --- | --- | --- |
| Ballacraine, St John's arm (A1/A3) | 2023 onboard 249.3 s: yellow across the arm, black wrapped bales on end at its far end, navy boards on the right | yellow as before; the "tyre stack" row dropped; 4 bales on end at 12,275 L (`pieces`). Count and offset ESTIMATED |
| Ballaugh Bridge, Raven's corner | 2023 565.2 s, Harrison 461.8 s: yellow across the mouth to the pub corner, blue METZELER padding two tiers high on the corner | yellow ends at 27,536; blue padded run across the corner at 27,540 R (`pieces`); Harrison's board row dropped. Lettering: slice 2 (`models.lettering`) |
| Sulby | 2023 626.4 s: yellow barriers as drawn | unchanged (render matches) |
| The Bungalow, 49,640-49,670 R | 2023 1027.4-1028.9 s: segmented blue water-filled blocks and black bales across the car park mouth only; grass wedge open after | blue run ends at 49,625 (was 49,661). Slice 2: blue water-filled blocks (`models.water_blocks`) |

## Section-build evidence (19 Dec)

12 section builds before (`b_`) and after (`a_`): Quarterbridge 1.60-2.30, Ballacraine 11.90-12.70, Glen Helen
13.85-14.75, Ballaugh 27.20-27.90, lay-by 29.50-29.95, Sulby 30.55-31.20, Gooseneck 40.60-41.40, Mountain Box
45.95-46.45, Verandah 47.55-48.30, Bungalow 49.30-50.00, Creg 55.15-55.75, Governor's 59.45-59.98 km.

- RaceSurface, PitLane and SideRoads objects identical in all 12 (name, triangles, material, position).
- All new switches false (6 sections): scenery.obj, track.obj, lod1.obj, objects.csv, dressing_items.csv and the .scn
  byte-identical to before.
- People, vehicles, tents, toilets, campsites, flags, bunting: 0 before, 0 after in every section.
- RaceDay cost, objects / triangles added: Ballacraine +2 / +1,984, Ballaugh +2 / +200, Bungalow +3 / +178,
  Gooseneck +1 / +2,596, Governor's +1 / +2,260, Creg +3 / +932, Quarterbridge 0 / +324, Glen Helen +1 / +660,
  Sulby 0 / 0, lay-by 0 / +1,524, Mountain Box 0 / +20, Verandah +3 / +706. Total +16 objects, +11,384 triangles.
- `walls_on_pad`, `feet_on_pad`, `pad_on_road` unchanged except two RaceDay pieces now on side-road pads, both on
  mouths the film shows closed: Ballacraine's bales (12,273-12,277 L, behind the yellow closure, in the arm's mouth
  pad) and Governor's bale ring (on the island's kerb, inside the island; `walls_on_pad` reads it against the road below
  as the yellow barrier there already was). Neither is on RaceSurface (checked triangle by triangle).

Film-beside-render sheets: `work/race_dressing_t105/t105_session/sheet_*.jpg` (private), 15 views. Good matches:
Gooseneck (tyre wall and scaffold tower where the film has them), Ballacraine, Raven, Bungalow mouth, Sulby,
Bungalow far sentry box (dark, as the film). Weak: Governor's (the ring reads as glossy drums, the film's as soft
sacks), the Bungalow bales (the glossy material renders like chrome offline), Glen Helen, Creg and the lay-by (the new
piece is outside the film's frame), Verandah (scaffold without the film's red board), Ballaspur (the scaffold is behind
the bank in our view).

## Slice 2 (19 Dec)

Second witness: the TT-fortnight 2025 Mountain drive (Ramsey Hairpin to the Creg; rows in
`data/race_dressing_mountain2025.csv`, notes in `docs/film-mountain2025-hickman2023.md`). A 2025 row counts as
film-confirmed when it is high confidence, or medium and it confirms a 2023 audit row. Its station error (+-5-15 m on
the Mountain, +-20-50 m elsewhere) widens the dedupe reach, so a 2025 row never doubles a piece already drawn.

| Switch (`config/dressing.yaml`, `race_day`) | Draws | false restores |
| --- | --- | --- |
| `models.island_sacks` | Governor's island ring as soft black sacks slumped against each other (2023 1241.4 s) | the round bales, as 0.40.7 |
| `models.bale_rows` | a `round_bales` row's `film` block (count, place, on end): the Gooseneck's six bales on end at the wall end (2023 860.1 s at full size, 2025 Mountain drive), the Mountain Box's four on end before the hut (2023 959.5 s) and one lying past it (960.6 s) | the rows as 0.40.7 (the Gooseneck as slice 1's tyre stacks) |
| `models.water_blocks` | segmented water-filled blocks, flat-topped, 0.8 m, closed ends, filler cap; blue at the Bungalow mouth (2023 1027.4-1028.9 s) with two black bales at its near end; red and white alternating at Keppel (54,315-54,400 R), the Mountain Mile (43,667 L) and every `red_white_blocks` row whose notes say plastic or water-filled; orange at Kirk Michael's forecourt | the padded air-fence run and the 2.7 m foam modules |
| `models.lettering` | the Raven's padding with white METZELER in two tiers, our own block letters (2023 565.2 s) | plain blue |
| `models.ring_boards_ground` | Governor's ring boards only where the ground under both ends is within 0.3 m of the island's level | every segment at the island's height (a board stood up to 1.9 m above falling ground at 59,848-59,852: the "tall blue board on end") |
| `survey_barriers.film_row_first` | a film row's set-back is measured from the kerb, footway and all: not pushed behind a pavement | pushed behind the pavement, as 0.40.7 |
| `audit.mountain2025` | 2025 Mountain rows (sentry boxes as huts, bale groups, scaffolds, flag panels) that nothing else draws | not drawn |
| `mouth_fixes.t105_2` | the Gooseneck's survey tyre row dropped (it is the bales); Keppel's blocks typed water-filled; Crosby (below) | as 0.40.7 |

The black bale material (`config/materials.yaml` `bale_wrap_gloss`, platform lane, edited with the coordinator's
leave) is now matte: colour [28, 29, 30], reflect 0.02, spec [0.16, 8]; PBR roughness [0.55, 0.70]. It is **not
switchable**; the old values (colour [22, 23, 24], reflect 0.10, spec [0.45, 12]; roughness [0.15, 0.25]) are in its
comment. Every black wrapped bale uses it (Nook, `round_bales`, survey bales, the island ring, the new pieces).

Decisions on the coordinator's additions:

- **Gooseneck:** bales, not tyres. The 2023 frame at full size shows black wrapped round bales on end, five in front and
  one behind; the 2025 drive agrees. Slice 1's tyre stacks were a misreading. The scaffold tower stays.
- **Guthrie's white tops (43,020-43,075):** whitewashed coping, not bales: nothing drawn (an edge-lane matter). The black
  bales at the parapet ends (42,966 L, 43,035 R) are confirmed by 2023 904.7 s and by 2025, and stay.
- **The Bungalow:** the 2023 blue water-filled blocks, not 2025's yellow barriers with blue sheeting: the 2023 frames
  (1027.4-1028.9 s) are sharper and nearer.
- **Ramsey Hairpin red air fence:** already drawn by the survey. **Windy blue air fence:** surveyed at 52,279-52,349 L
  against 2025's 52,196-52,291; left as surveyed (the 2025 station error there is +-20-50 m).
- **Governor's board:** the "tall blue board on end" at 59,848-59,852 was a ring-board segment stood at the island's
  height over ground falling away by up to 1.9 m. `ring_boards_ground` leaves those segments out (9 dropped). The
  film's low Arai boards along the far edge stay.
- **Pavement side effect:** the pavement push was not what removed the barriers. In the section builds `film_row_first`
  changes 8-216 m of set-back per section but brings back none of the three: 31,650 L is a 10 m cell claimed by the
  higher-ranked row 31,656-31,693 L (drawn from 31,660); 55,370 L has the 2025 grey rail at 55,365-55,406 L; at
  57,780 L the Hillberry hoarding run stands where the 2023 row's red banner and yellow barriers are. Crosby 7,530 L
  was real: the row "across side road mouth" ran along the verge; it is moved onto the Old Church Road mouth
  (7,514-7,524 L), and the right-hand "3-4 panels at junction and pavement" (drawn 26 m along the bus-shelter verge)
  cut to 7,516-7,526 R at the service road mouth (`mouth_fixes.t105_2`, ends ESTIMATED +-3 m).

### Section-build evidence (slice 2)

Fourteen section builds, slice 2 off (`p_`, the HEAD code) and on (`s_`); four more (`n_` off, `q_` on) at Sulby,
Hillberry, Crosby and the Creg with the section's pit strip moved away (the section harness puts a pit strip at +40 to
+160 m, which hid the barriers at exactly those places in the first builds).

- All slice-2 switches false: scenery.obj, track.obj, lod1.obj, objects.csv, dressing_items.csv and the .scn
  byte-identical to HEAD in all nine sections compared (Ballaugh, Bungalow, Governor's, Mountain Box, Gooseneck, Kirk
  Michael, Mountain Mile, Verandah, Ballacraine).
- RaceSurface, PitLane and SideRoads objects identical, on against off, in every section.
- RaceDay objects / triangles, off to on: Ballaugh 24 / 9,290 to 24 / 9,482; Bungalow 17 / 4,194 to 22 / 4,376;
  Governor's 27 / 7,090 to 27 / 7,088; Mountain Box 10 / 2,230 to 11 / 2,266; Gooseneck 14 / 6,596 to 17 / 5,688;
  Kirk Michael 12 / 4,354 to 12 / 4,468; Mountain Mile 12 / 3,872 to 13 / 4,580; Verandah 13 / 2,548 to 15 / 2,608;
  Ballacraine 21 / 7,420 to 20 / 7,372; Keppel 9 / 2,186 to 9 / 2,894; Sulby 11 / 8,410 to 11 / 8,962; Crosby
  13 / 8,150 to 13 / 7,230; Creg and Hillberry unchanged. About +11 objects and +2,900 triangles over these sections.
- No RaceDay vertex inside a RaceSurface triangle (checked in ten sections). `walls_on_pad` / `feet_on_pad` as before
  except: Governor's board now off the pad's edge; Crosby's right-hand panels across the service road mouth pad (the
  film shows that mouth closed), as the off build already had one there.
- People, figures, vehicles, tents, toilets, flags on poles, bunting: 0 before, 0 after.

Sheets (render beside film, `work/race_dressing_t105/t105_session/sheet_s2_*.jpg`, private): good: Raven lettering,
Bungalow blocks, Governor's sacks, Gooseneck bales, Mountain Box, Mountain Mile blocks, Kirk Michael, Crosby,
Governor's board gone. Weak: the Bungalow's near-end bales lie on their sides (the frame is not clear enough to stand
them); Keppel's blocks are at the far end of the row and barely in the frame (station error +-20-50 m); the Mountain
Mile blocks are a single height where the film's have a lower step; the METZELER letters are thinner than the
printed logo, and the tyre logo is not drawn; the matte bales read grey in the offline renderer's sunlight.

## Left (not drawn), listed

- **Leak (edge lane):** `data/roadside_reference.csv` draws 14 posts and 10 huts gated by `scenery.race_day`, not by
  `life` or `fixed` (`pipeline/scenery.py`, not this lane's file).
- Stands from the survey (scaffold grandstands 24,148-24,256 L, Braddan churchyard, Bray Hill 600-650 L, Halfway House
  8,135): no stand model good enough; enclosures stay off.
- Mouth closures and padding-at-object rows the audit lists as not drawn: not yet.
- Sentry box 59,805 L before Governor's and bales 49,605 R at the Bungalow: no room clear of the pads.
- The 2025 Bungalow's yellow barriers with blue sheeting (the 2023 blocks are drawn); Guthrie's coping band (edge lane);
  the Bedstead footbridge (59,150); the Windy air fence's 2025 start (52,196).
- Sulby 31,647-31,660 L (yellow across the wide tarmac mouth): its cells go to the next row; a cell-share fix is for
  the survey code's owner.
- Rule kinds stay off with `life` (ESTIMATED, no film row): `marshal_posts_at_corners`, the `tv_towers` list,
  `enclosures`.
