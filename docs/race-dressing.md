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

## Slice 3 (19 Dec)

Every piece below ships on, behind its own switch. Each false restores lap 0.40.12 exactly: 16 section builds with
every slice-3 switch off are byte-identical to the branch before slice 3 in every game file (`scenery.obj`,
`track.obj`, `rf2/`, every csv). Only `preview.png` and `build_info.yaml` differ, and those differ between any two runs.

| Switch | Draws | SEEN |
| --- | --- | --- |
| `race_day.slice3.pieces` (list `slice3_pieces`, at the end of race_day so the ledger-pinned lines do not move) | the sentry box before Governor's, 59,806 L (dark timber, open front, on the island behind the kerb); two black wrapped bales at the far end of the Bungalow's blue blocks, 49,627 R | 2023 1,237.0-1,237.5 s; 2023 1,027.6 s |
| `race_day.slice3.runs` | Sulby's yard mouth, 31,647-31,660 L (yellow panels, `over_none`: the survey's `none` row ended inside the cell); St Ninian's air fence, 395-430 R (plain blue: the Monster print is partner art); Barregarrow's white blocks, 20,880-20,900 R | 2023 636.0-636.3 s, 22.0 s, 434.8 s |
| `race_day.slice3.mouth_closures` | the audit's `mouth_closure` rows (med or high, `covered = no`), each checked in its frame and keyed in `mouth_closures.rows`. Panels go across the nearest mapped mouth within 25 m, set back 1.5-3 m, in yellow (grey for a mesh row). Drawn: 185 R, 3,867 R, 6,445 L, 8,562 L (grey), 37,151 L. Not drawn, no mapped mouth within reach: 225 R, 3,750 L | 17.6, 102.3, 148.1, 179.0, 752.7 s |
| `race_day.slice3.object_pads` | the audit's `padding_at_object` rows no survey row has, drawn by `film_padding` as a surveyed pad: 346 L, 646 L (lamps), 15,790 L (telegraph pole), 22,970 R, 38,125 L and 38,145 R (signal posts with heads, Parliament Square), 50,447 L (sign post) | 20.6, 25.8, 337.4, 480.5, 774.9, 775.7, 1,044.6 s |
| `race_day.slice3.stands` | race-week scaffold stands, nobody on them (`street_furniture.scaffold_stand`: tube frame, ledgers, raking transoms, braces, footboards, grey seats, guard rails, a red banner where the film has one). Each sits behind the hard edge and is slid up to 10 m, then cut to 60 %, until its footprint is clear of buildings, side roads and road mouths. A road mouth inside the stretch shortens the stand to the longest clear part. Drawn in sections: 16-36 L, 236-264 L, 624-652 L, Old Braddan 2,730-2,786 L (shortened at the churchyard gate), Kirk Michael 24,148-24,174 L | 13.1, 18.4-18.9, 25.4, 81.0, 501.9 s |
| `landmarks.yaml` Governor's `rubble`, `pad3`, `stub` | the round rubble pillar, the printed padded block and the rubble stub: `docs/corner-planting.md` | 1,241.8-1,242.4 s, Harrison 1,028.3 s |

**Corrections found in the frames.**

- The audit's Black Dub run (14,687-14,706 L) is on the right in the 2023 onboard (307.0-308.0 s), where survey row
  14,665-14,716 R already draws it. No row was added.
- The "tyre stacks at 1,241.8 s" are the island's black sack ring, drawn in slice 2.
- The Windy Corner air fence starts right after the shelter in the 2023 onboard (1,079.4 s), as the survey has it
  (hut 52,269, run from 52,279). The 2025 start at 52,196 is not taken.
- The Bedstead footbridge is already a landmark (59,144, arch form).

### Section-build evidence (slice 3)

There are 16 sections: Governor's, the start, Braddan, Union Mills, Crosby, the Highlander, Black Dub, 15.6 km,
Barregarrow, Kirk Michael twice, Sulby, the Schoolhouse, Parliament Square, the Bungalow and Brandywell. Each was built
on and off.

- **Road:** RaceSurface and every Road object are byte-identical. Two sections differ in `track.obj`, and only in
  vertex shade: St Ninian's air fence and the Barregarrow blocks darken the verge at their feet (`contact_ao`), with
  0 geometry lines changed.
- **No life:** 0 triangles in any crowd, person, tent, toilet, van, car, camp, flag, bunting or sheep material, in
  every section, on and off.
- **Pads:**
  - `pad_on_road` is unchanged in every section.
  - No stand, pad, piece or run stands on tarmac.
  - The mouth closures stand across the side road's own tarmac by design: the film shows them across the mouth. The
    course road is clear. Their feet sit +0.01 to +0.07 m off the pad (minimum per closure). The median of about
    +0.17 m is the bottom rail between the feet.
  - The first stand placement put two stands on a drive (Braddan 2,768 L, Kirk Michael 24,239 L). The footprint test
    is now dense and checks for road mouths, and both rows are gone.
- **Cost per piece (triangles):**

  | Piece | Triangles |
  | --- | --- |
  | Stand | 1,750-3,900 |
  | Mouth closure | 184-736 |
  | Object pad | 34 |
  | Telegraph pad (with its pole) | 60 |
  | Signal pad (with heads) | 334 |
  | Governor's island | +450 (pillar 264, stub about 70, block and print about 140, sentry box about 60), +2 objects |
  | St Ninian's air fence | 104 |
  | Barregarrow blocks | 450 |
  | Bungalow bales | 256 |

- **Worst view (`draw_budget.csv`):** the start, at 250 m: 351,944 triangles and 161 objects, against 343,740 and 157
  before (+2.4 %, the three stands). That is 23 % of the 1.5 M budget. No new texture or material.
- **The 2,000-2,500 m band:** nothing added. The nearest new piece is the Braddan stand at about 2,730.

**Quality pass (rider's eye beside the film frame, `work/race_dressing_3/sheets/`).**

- Read well: the barrier panels, the stands (a scaffold frame like the films' tube stands), Barregarrow's white blocks,
  Governor's pillar (now a rubble drum) and its printed block.
- Fixed in this slice, the worst three: the square-looking pillar, the plain blue block without the Arai print, and the
  missing stub.
- Still primitive: the sentry box (a plain dark box), the Bungalow's bales (a smooth black cylinder lying down), and
  St Ninian's air fence (short plain blue lengths where the film has a tall printed Monster fence).

## Slice 4 (19 Dec)

Branch `race-dressing-4`. Every piece behind `race_day.slice4.<name>` in `config/dressing.yaml` (appended at the end of
`race_day`, after `bungalow_t103`, so no pinned line moved) or its own `enabled` key in `config/landmarks.yaml`; each
false = lap 0.40.15. With every switch off, five section builds (Governor's, the Bungalow, St Ninian's, Union Mills,
Kirk Michael) are byte-identical to the base in scenery, track and rf2 files.

- **Governor's** (`docs/corner-planting.md` "Governor's, T-105 slice 4"): the block against the pillar, the trunk in
  its footprint cleared, the island's large shrubs as loose mounds (within 70 m of the pillar only), the closure on the
  A18's pad height, the air fence along the island clipped (`slice4_clip`; SEEN 2023 1,237.0-1,242.8 s: none), the
  sentry box with its boarding, window, ledge and roof (`slice4.sentry_box`).
- **Bales** (`slice4.bales`): every wrapped round bale gets two wrap bands and flat ends (+256 triangles a bale);
  `slice4_bale_poses` stands each bale of a piece up, along or across, 1.45 m apart.
- **The Bungalow, placed again** (`slice4.bungalow`; the coordinator's question after T-108 slice 3's anchor
  1,028.60 s = 49,644). Read against the mapped buildings in the same frames, not the film's time: the stone hut
  (49,624-49,630, 23-28 m right), the station (49,642-49,653), the rails across the forecourt (49,644-49,652 at 16 m)
  and the yellow box. 2023 1,027.4 s: blue run near the course in front of the station, two bales, the low blue blocks
  in front of the hut and past its near end, five bales in a row, the yellow field barriers; 1,028.0 s: the pair of bales
  abeam in front of the hut; 1,028.4 s: blocks behind the yellow box to the station's corner, the rails clear. The 360
  lap 3,144-3,145.5 s (looking right) shows the same line. So the anchor's +35 m does not apply to these pieces (T-103
  placed them against the forecourt, not by film time); it would put the blocks over the rails and on the island.
  Changed: the blocks 49,596-49,625 to 49,604-49,639 (13 m beyond the edge, ending 3 m before the near rail), the near
  bales 49,592-49,595 (2) to 49,597-49,603 (5, lying), the far pair kept at 49,627 (one on end). ESTIMATED: ends +-4 m.
  Locked survey rows now known to be early, for the platform lane to re-key (T-108's anchor; values are the rows' own
  notes): the marshal at the crossing gate 49,609 L (anchor puts it at 49,644), the people rows 49,553-49,582 R,
  49,582-49,640 R and 49,645-49,706 L, the marshals 49,585 R, the barrier `none` rows 49,556-50,386 L and
  49,576-49,596 R, the yellow field barriers 49,556-49,576 R (49,588 on), the sign-pole pad 49,510-49,513 L
  (49,538-49,542). The race pieces (`bungalow_t103`, `pieces`, `slice3_pieces`) are not early: they were fitted to the
  buildings. Sheet: `work/race_dressing_4/sheets/sheet_bungalow.jpg` (2023 1,027.4 / 1,028.0 / 1,028.8 s beside lap
  49,603 / 49,624 / 49,651, before and after) and `plan_bungalow_before_after.png`.
- **St Ninian's air fence** (`slice4.air_rows`, `slice4_air_rows`): the row's why ("print not drawn") made the
  banner-board rule draw it as a 0.2-0.36 m board. Now a cushion 0.7 m deep, 1.15 m high (2023 21.2-21.6 s: about
  1.1-1.2 m, modules about 2.5-3 m; black top and blue foot with the Monster print, drawn plain blue: partner art).
  The gap at 404-411 R is the crossroads' mouth and stays.
- **Milntown** (`slice4.mouth_closures`, `slice4_mouth_closures`): yellow barriers across Glen Auldyn Road's mouth,
  17 m, 3 m in (2023 747.6-747.9 s), on the side road's floor (feet +-0.02 m).
- **Shrubs kept out of the race barriers** (`slice4.barrier_keepout`, `slice4_keepout`). Lap 0.40.14 (checked with a
  footprint test of every RaceDay air fence, bale, block and printed board against every Shrubs and Hedges vertex
  below its top): foliage inside the barriers at 57 places (50 m bins) in 9 of its 13 parts, up to 1.0 m inside;
  Governor's 59,796-59,824 L was the coordinator's holed fence (the Nook island's clipped shrubs, `Shrubs_hedge`).
  By foliage kind: 95 clusters `Shrubs_veg_shrubs`, 33 `Hedges_hedge`, 20 `Shrubs_hedge_edge`, 4 `Shrubs_hedge`.
  Now: the dressing hands every barrier footprint to the shrubs drawn after it (the junction layouts' clipped shrubs:
  smaller, or not drawn; the woodland's understorey and edge scrub: not drawn, the numbers still drawn), and padding
  runs (air, bales, water, blocks, sheet) stand `hedge_bulge_m` (0.35 m) further out from a hedge than its logged
  face. Hedges, hedge fringes and hedge shrubs are drawn by `scenery.py` before the dressing: those are the edge lane's
  (brief in the hand-over). Places: 4,125 L, 6,025-6,087 R/L, 7,692-7,713 R, 9,334-9,666 R, 12,640 L, 14,103-14,222 L,
  14,633-14,692 R, 15,836-15,853 L, 21,957-22,002 R, 24,305 L, 29,644-29,660 R, 31,865 R, 33,157-33,204 R,
  35,236 R, 36,615-36,656 L/R, 39,303-39,453 R, 39,850-39,934 R/L, 57,851 L, 59,801-59,961 L/R.
- **Left list of slice 3, read again:** the start straight's stand 66-101 L is drawn on lap 0.40.14 (`race_stand` at
  94 L); 16-36 L is a white hospitality marquee behind the wall (2023 11.6-12.4 s): a tent, life, not drawn. Halfway
  House's scaffold (8,135-8,165 L) is drawn on lap 0.40.14 (`audit_scaffold_platform` 8,150 L). Pads: 808 R and 862 L
  are blue-painted lamp column bases (2023 28.4 s), 4,708 L a white-painted wall end at a field gate (120.9 s): not
  pads; 8,175 R too small to read.
- **Marshals' huts:** the survey's `marshal hut` rows not drawn by the lap: 9,321 R (192.5 s), 18,409 R (385.9 s),
  40,035 L (834.8 s), 40,998 L (863.1 s). The single 2023 frames at those times do not show a hut clearly (passed or off
  frame); none confirmed in a second film, none added. 74 named corners have no hut or sentry box within 150 m:
  `work/race_dressing_4/hut_candidates.csv` (corner, station, 2023 time, survey notes) for the next slice.

### Section-build evidence (slice 4)

- RaceSurface identical on and off in every section; `track.obj` differs only in baked contact shade on verges and
  terrain beside the moved pieces. Life materials: 0 triangles in every section, on and off.
- Triangles added (scenery, section build): Governor's 59.3-59.95 +2,316, objects -1 (the clipped fence); the Bungalow
  48.9-50.2 +3,462 (bands on 7 bales, 3 more bales, 14 m more blocks); St Ninian's 0.10-0.95 +594 (the cushion);
  Milntown 36.6-37.2 +584; Union Mills and Kirk Michael 0. Nothing added in 2,000-2,500 m. No new texture, no alpha.
- Foliage inside barriers (the footprint test): Governor's section 226 vertices before, 64 after (the rest at the
  printed boards 59,873-59,961, hedge shrubs: edge lane); Milntown 60 before, 56 after (the air fence at
  36,615-36,656 L already stands at its least set-back: the hedge is under a metre from the edge, edge lane).
- `feet_on_pad`: Governor's closure median -0.13 m before, -0.02 m after; the Bungalow's bales +0.15 to +0.05; Milntown's
  closure +-0.02 m. `pad_on_road`, `walls_on_pad`, `lone_piers`: as the base in every section.

## Slice 5 (19-20 Dec): marshals' huts at the named corners

Branch `marshal-huts`. Switch `race_day.slice5.marshal_huts` in `config/dressing.yaml` (appended after `slice4_keepout`,
so no pinned line moved), data `data/marshal_huts.csv`, survey record `data/marshal_huts_survey.csv`; false = lap 0.40.15.
The Sky Hill outline is omitted by its own entry in `config/landmarks.yaml` (`enabled: false` = the cottage as 0.40.15).

**Survey.** The 74 named corners with no hut within 150 m (`work/race_dressing_4/hut_candidates.csv`) and the survey's
18,409 R row, each read as a sequence: nine frames from 150 m before to 50 m after in the 2023 onboard, the 2025
Harrison onboard and the April 2022 car film, and six stations of the April 2025 360 lap looking forward-left and
forward-right (`work/marshal_huts/sheets/`, private), then zoomed (`work/marshal_huts/zoom/`) on anything hut-like. Six
readers read them; one read in five was checked again by eye (16 of 75), and every hut drawn was checked in its frames.
One reader's error was corrected: the Ramsey Hairpin hut is on the right (abeam right in the 360 lap at 2,617.6 s), not
the left. The Harrison camera sits behind the screen and was little use. Result per corner: `data/marshal_huts_survey.csv`
(6 drawn, 10 already drawn, 56 none, 1 not a hut, 1 not confirmed).

The lowland course has few huts: most corners have marshals standing at a wall, hedge or gateway with chairs, a flag box
and a board, and no hut. Many hut-like things are bus shelters (Snugborough, Union Mills, Sartfell, Kirk Michael, Alpine,
Cronk-ny-Mona), garden sheds, garages or 2025 building-site containers (the Highlander).

| Hut | Kind (model) | SEEN | Permanent | Confidence |
| --- | --- | --- | --- | --- |
| Gorse Lea, 11,365 L, 3.5 m past the edge, on the verge behind the bales | brown timber hut, flat roof over-sailing its front (`timber_hut`, mono) | 360 lap 950.6-950.9 s (clear); 2023 onboard 232.8 s (about eight marshals at the bales, a dark timber shape behind them) | yes (April 2025) | med: one film clear |
| 11th Milestone, 18,350 R, 15 m back in the field behind the gate | green ribbed steel store, no window (`steel_store`) | 360 lap 1,334.0-1,334.6 s; 2023 onboard 384.2 s (a portaloo beside it); car 2022 1,084.7 s | yes | high |
| Barregarrow crossroads, 20,340 R, 12 m back in the field behind the gate | green ribbed steel store, white vent dome (`steel_store`, vent) | 360 lap 1,434.3-1,435.3 s; 2023 onboard 421.3 s | yes | high |
| Sky Hill, 36,090 L, 4 m back on the hard-standing behind the wall's end | two green steel stores side by side, a door open to the road in race week (`steel_store`, 2 units) | car 2022 2,040.8 s; 360 lap 2,324.5-2,325.0 s; 2023 onboard 731.5 s | yes | high |
| Ramsey Hairpin, 39,336 R, 3 m back on the outside, behind the bales | dark timber hut, pitched slate roof along the road, a hatch with a sill to the road (`timber_hut`, gable, hatch) | car 2022 2,256.5 s; 360 lap 2,616.8-2,617.6 s; hidden by hoardings in the 2023 onboard (810.6-811.2 s) | yes | high |

ESTIMATED on every hut: the sizes (2.2-2.4 m square, 2.2-2.4 m high; Sky Hill 4.6 m), the set-back and the station
(+-10 m). No light panel or flag board on a post was seen beside any of them.

**Corrections.**

- The survey's 18,409 R "green container" is the 18,350 R store, about 60 m early. With the switch on, `film_furniture`
  no longer draws the row (`replaces_survey_m`). Lap 0.40.15 did not draw it; the section build did, as a cabin.
- Sky Hill: the map's 49 m2 outline at 36,096 L was drawn as a pastel-green 1.5-storey cottage. Its own film look reads
  "dark green corrugated shed/barn behind the wall" (car 2022 2,041.0 s), and no film shows a house. It is omitted and
  the stores stand there.
- The survey's 9,321 R "white box" (Greeba) is white gate piers and walls with a chevron board. Its 36,611 L "blue cabin"
  (Milntown) is a portaloo, and its 26,424 L "glazed shelter" (Alpine) is a bus shelter. Its 13,672 R "orange-red
  structure" (Doran's Bend) is a race-week scaffold platform with a red board (2023 280.6-281.1 s), not drawn.

**Not confirmed or not drawn** (listed in `data/marshal_huts_survey.csv`):

- Glen Tramman, about 35,075 R, 15-25 m back: a dark green box, portaloo height, beside a portaloo in 2025. Store or
  welfare unit: low.
- Bray Hill, about 948 L: a block utility building, not a hut.
- Handley's, about 19,050 L: a lime-green box with a blue door on a private lane, 2025 only.
- Barregarrow Bottom, about 20,915 R: a low dark box among trees, 2025 only.
- Race-week platforms without a cabin: Ballagarey 5,900-5,935 R (scaffold tower, in 2023 and 2025) and Doran's Bend
  13,650 R. Not huts; for the scaffold switch.

**Already drawn, but wrong** (for the next slice):

- Hailwood's Height sentry box: drawn at 50,532 L, but car 2022 2,783.5 s and 360 3,198-3,199 s put it at about 50,570 L.
- Bedstead: the `film_scaffold` at 59,135 L is probably the footbridge's stairs.

### Section-build evidence (slice 5)

Five sections were built three ways: base (the branch's code before slice 5), switches off, and switches on. They are
Gorse Lea 11.10-11.55, the 11th Milestone 18.15-18.55, Barregarrow 20.10-20.55, Sky Hill 35.85-36.30 and Ramsey Hairpin
39.10-39.55 km.

- **Switch off:** byte-identical to the base in every game and data file of all five (`preview.png` and `build_info.yaml`
  aside).
- **Road:** RaceSurface identical on and off. `track.obj` is identical in four sections. At Sky Hill only the verge's
  vertex shade differs, where the cottage's contact shade was (0 geometry lines changed).
- **Pads:** `feet_on_pad` (RaceDay), `walls_on_pad` and `pad_on_road` give the same output on and off. No hut stands on
  a junction pad or on tarmac. Each hut's walls go 0.3 m into the ground below its lowest corner.
- **Cost, on against off (scenery):**

  | Section | Objects | Triangles | Note |
  | --- | --- | --- | --- |
  | Gorse Lea | +1 | +36 | |
  | 11th Milestone | 0 | -42 | the section's survey cabin (92) out, the store in |
  | Barregarrow | +1 | +62 | |
  | Sky Hill | -3 | -214 | stores +100, cottage out |
  | Ramsey | +2 | +44 | |

  Each hut is 36-100 triangles, in existing materials, RaceDay (solid). No new texture.
- Life materials: none added.

Sheets (render beside two films, `work/marshal_huts/sheets/cmp_*.jpg`, private), read by eye:

- **Good:** Sky Hill (wall end, gate pier, the green stores, open field beyond, as the car 2022 frame), Ramsey Hairpin
  (behind the barrier on the outside, pitched dark roof), Barregarrow and the 11th Milestone (green boxes in the field
  above the wall, as the 360 lap).
- **Fair:** Gorse Lea. The hut stands behind the modelled bank and bale. The film has the verge nearly level with the
  road, and the bank is the edge lane's. From the rider's approach its narrow end shows first, so it reads tall.
- **The 11th Milestone:** seen only from about 10 m before it. The right-hand hedge hides it from farther back, where the
  2023 frame shows a wall and an open field.

## Left (not drawn), listed

- **Leak (edge lane):** `data/roadside_reference.csv` draws 14 posts and 10 huts gated by `scenery.race_day`, not by
  `life` or `fixed` (`pipeline/scenery.py`, not this lane's file).
- Stands not drawn: Kirk Michael's second stand (24,226-24,256 L): 2023 503.0 s puts it 40-60 m back across the
  car-park field, beyond the stands' reach; the start straight's 16-36 L (a marquee: life). Enclosures stay off.
- Mouth closures 225 R (Park Avenue, 2023 18.4 s) and 3,750 L (99.9 s): no mapped mouth within 25 m; they need the
  side roads mapped (road lane) before a closure can stand across them.
- The audit's 494.5 s run (white piers) and 743.7 s run (the film has it on the other side): not drawn.
- The 2025 Bungalow's yellow barriers with blue sheeting (the 2023 blocks are drawn). Guthrie's coping band (edge lane).
- Hedges and their fringes inside air fences and bales: done in T-049 (`scenery.hedges_behind_barriers`, `docs/hedges.md`).
- Marshals' huts: slice 5 drew the five the films confirm; the rest of the 74 corners have none, or one already drawn (`data/marshal_huts_survey.csv`). Glen Tramman 35,078 R, confirmed by T-117 in two films, is drawn from `data/marshal_huts_t117.csv`.
- Rule kinds stay off with `life` (ESTIMATED, no film row): `marshal_posts_at_corners`, the `tv_towers` list,
  `enclosures`.

## T-117 (20 Dec 2026): objects follow-ups

All of these sit behind `race_day.t117.enabled` in `config/dressing.yaml`, appended at the end of `race_day` so that no
pinned line moves. The exception is Hailwood's, which is unchanged. `false` = as lap 0.40.20.

- **Glen Tramman, 35,078 R: the green store, now drawn.** A dark green, flat-topped box of about portaloo height stands
  in the field behind the fence and the red-and-white blocks, 15-25 m back.
  - SEEN: 2023 onboard 712.0 s (June); 2025 360 lap 2,272.5 s, yaw 60 (April), with a blue portaloo beside it.
  - Drawn as `steel_store` from `data/marshal_huts_t117.csv`, through `race_day.t117.extra_huts`.
  - ESTIMATED: what it is, its size (2.4 x 2.2 x 2.3 m), 20 m back, station +-10 m.
  - Cost: +2 objects (metal roof and wall groups), about +100 triangles.
  - The section render from the road does not show it clearly over the bank: check it in the next lap build.
- **Milntown, 36,586-36,604 L: the blue sheeting moved.** The 2023 onboard at 742.1 s shows the white cottage at the
  road edge (mapped 36,595 L) skirted in blue sheeting, with a portaloo at its near end. From 742.4 s to 743.1 s there are
  shrubs and hedge to the kerb, with no barrier.
  - The survey row `video_2023 L sheeted_fence 36,611-36,636` was about 20 m late. A `race_day.t117.rows` entry moves it
    to 36,586-36,604.
  - SEEN: 2023 only (the car film and the 360 lap are not race week). Ends ESTIMATED +-5 m.
- **Bedstead, 59,129 L: the film scaffold is dropped.** The survey row (Harrison 1,008.4 s, "dark metal steps and
  railed platform on the bank") is the green footbridge's ramp and stairs down the left bank. These are SEEN in the 2023
  onboard at 1,218.6 s and Harrison at 1,007.9 s, and are already drawn by the footbridge landmark.
  `race_day.t117.scaffold_not: [[59129, L, 8]]` skips the row. Cost: one scaffold fewer.
- **Hailwood's Height sentry box, 50,532 L: left as it is.** The box moves with the season:
  - in race week it stands before the direction sign, about 50,520-50,535 (2023 onboard 1,045.6-1,046.5 s);
  - in April it stands after the sign, about 50,570-50,590 (2022 car film 2,782.5-2,783.5 s; 2025 360 lap).

  Race-week dressing follows the race film, so the drawn station (`data/raceday_survey.csv` 50,526 L, 2023 1,046.0 s)
  is right.
- **The K tree and the Conker Fields, 35,700-35,940 L: the scrub cards are not the objects lane's.** The lap
  0.40.17 and 0.40.18 renders at 35,752 show tall, flat, spiky cards in the field far to the left. The films show mown
  grass under the avenue's trunks and the parkland trees, behind post-and-rail, with no scrub (2023 onboard
  724.9-729.7 s; 2022 car film 2,021.5-2,038 s).
  - A section build of 35.55-36.05 km draws none of them. Its woodland understorey and edge scrub (`dressing.py`,
    `scenery.stable_woods` on, so the same as in the lap) place nothing in that range. Leaving them out there changed
    no byte, so no change was made.
  - The cards stand beyond the section's reach, so they are far vegetation: a brief for the far lane (`horizon.py`,
    far tree cards), to be read on a lap render at 35,752.
- **The 11th Milestone, 18,340 R: the grey outbuilding is no longer drawn** (switch `scenery.milestone11_omit_t117`).
  A 10 m2 map outline 4.8 m behind the low white-topped wall was drawn as a pebble-dash outbuilding. The films show
  only the open field and the green steel store (2023 onboard 384.0-384.3 s; 2022 car film 1,084.5 s). The outline is
  left out by an `omit` landmark.
- **The Bungalow, beside the Victory Cafe (49,518 R, about 65 m right): drawn as the cafe** (switch
  `scenery.victory_annex_t117`). A building, not dressing, noted here with the rest of T-117. The map's
  "Rotor Radar Stand-by Set House" (126 m2) was drawn by the rule as a cream two-storey house with a hipped tiled roof
  on the skyline. The 2023 onboard (1,022.3 s, 1,023.5 s) shows only low dark flat-roofed blocks there. It now takes
  the Victory Cafe landmark's style. The 2022 car film is in fog there.

## T-129 (20 Dec 2026): race-week barriers at the QA's stations (QA of lap 0.40.20, objects action 2)

Behind `race_day.t129.enabled` in `config/dressing.yaml`, appended at the end of `race_day` so no pinned line moves, and
the platform item `texture_budget.items.air_fence_print_t129` in `config/materials.yaml`. `false` = as lap 0.40.21.

- **Gorse Lea, 11,458-11,539 L: the air fence ends where the 2023 film shows it.** Lap 0.40.20 drew it on to 11,594
  from the 2025 row 11,540-11,594 L (`video_harrison` 196.8-197.8 s, med). That row is a one-second sighting right after
  the same film's `none` row 10,616-11,540, which misses the fence's start at 11,458: the same fence placed about 50 m
  late. A `race_day.t129.rows` entry drops it.
  - SEEN: 2023 onboard 234.2-235.4 s, the red fence with white lettering along the left kerb, its white end panel
    passing the rider at about 11,520-11,540, then hedge and verge (236.0 s). The 2022 car film (713.0-713.8 s, not race
    week) shows the kerb barrier ending at the same place with a red-and-white end block.
- **Gorse Lea: a printed cushion, not a rust board.** The 2023 row's notes ("red with white MOTUL lettering") made the
  banner-board rule draw a 1.2 m x 0.2 m board in plain `air_fence`. `race_day.t129.air_rows` draws that row as the air
  fence cushion (`street_furniture.air_fence`, modules about 2.7 m with a strap at each join), 1.1 m high and 0.7 m deep,
  in `air_fence_print_red`: the barrier red with a row of large white block capitals at mid height, a word about every
  5 m. The capitals are our own stand-in and spell nothing: the sponsor's mark is partner art (none in the repo).
  - SEEN: colour, lettering colour and place, form (2023 234.2-234.9 s). ESTIMATED: height +-0.1 m, letter size, spacing.
  - Not drawn: the last 15 m "plain white and red sections" of the survey note.
  - Cost: one material (colour 4096 x 512, spec and normal 2048 x 256: 3.7 MB of DDS with mips, measured); collides as `air_fence`
    (`config/surfaces.yaml`). The cushion is about 28 triangles a metre against the board's 12: about +1,300 triangles.
- **Kate's Cottage, 54,680 R: the green cabin is dropped.** The 2023 row "dark green cabin or container behind the
  marshals" (med, 1,128.7 s) drew a green steel cabin beyond the wall. Neither the 2023 onboard (1,127.3-1,129.1 s) nor
  the car film (2,964.2-2,970.1 s) shows one: the marshals stand beside a round dark green bush, a white sign and a
  red-and-white post. SEEN in both films. The bush and sign are not drawn (edge lane, signs).
- **Not changed, briefed:** Churchtown's air fence drawn as concrete (35,133), Ballaspur's full red-white run (12,580),
  Greeba Castle's blue fence texture (9,650), the Creg's lower boards (55,380): see `docs/windows-findings.md`, 20 Dec, T-129.

## T-137 (20 Dec 2026): QA round 2 of lap 0.40.22, objects lane (house paint, race-week pieces, buildings)

Section builds only (no lap build, no game run). Sheets beside both films at eye 1.2 m: `work/objects_qa2/sheets/` (not in git).
Every change is behind a switch, on; `false` = as lap 0.40.22.

**Switches**

| Switch | File | What `false` restores |
| --- | --- | --- |
| `scenery.paint_t137` | `config/course.yaml` | the paint colours at full strength, every film row's colour on every building it reaches, grey tile roofs as before |
| `scenery.qa_buildings_t137` | `config/course.yaml` | the two `data/building_fronts.csv` rows, the new Barregarrow chapel, the Crosby house's grey, the Swan's grey wall |
| `scenery.gates_t137` | `config/course.yaml` | Ballahutchin's field gate at 4,854 L not drawn |
| `race_day.t137.enabled` | `config/dressing.yaml` | the rows, adds, mouth closure, bale spots and stand fix below |

**House paint (pastel fronts).** The colours come from the film survey's words ("blue", "pink", "yellow", "green" map to
`pastel_*` in `scenery._FILM_WALL`), applied to every building a row reaches, and from the rule's town terrace and
flavour picks (`styles.building_style`, `house_types` PASTELS). Lap 0.40.22: 49 of 2,213 buildings in a paint colour
(36 from 19 film rows, 13 by rule), plus about 30 terrace units in `house_types`. The tones were also stronger than the
films (pastel blue drew as a saturated sky blue). Now: the tones are toned down (`paint_t137.tones`, each under the
family's maximum and less saturated); one building per colour row keeps the colour (the one nearest the row's middle),
the others take the row's plain looks or white/cream (`paint_t137.others`, 2:1); rule paint is kept at weight 0.2.
Section counts after: Union Mills kept 4, plain 3, white/cream 7; Kirk Michael kept 4, plain 5, white/cream 4. A lap
count after is not measured (needs a lap build); ESTIMATED at about 20-25 painted buildings plus a few terrace units.
- 4,330 Union Mills: the pale blue terrace is white and cream; the one mid-blue house stays (`building_fronts` 4350-4370
  R `render_blue`, SEEN 2023 114.5 s).
- 23,400 Kirk Michael: the pink box is white (`building_fronts` 23430-23440 L, SEEN 2023 489.3 s). The mint and the
  slate blue-grey terraces stay: SEEN 2023 490.3 s.
- 38,705 May Hill: the yellow house stays (SEEN car 2022). Its shaded gable still reads greenish (lighting).
- 37,170 R: grey tile roofs drew olive-green; `tile_grey` toned to a warm grey (render 158, 150, 144).

**Race-week pieces** (each checked in the 2023 onboard and the 2022 car film first)
- Ballaugh Bridge, right: blue sheeting 27,482-27,494 (new row, SEEN 2023 563.8 s) and the banner row 27,494-27,520 drawn
  as blue sheeting, not a red advert board (SEEN both films: blue sheeted fence on the right up to the bridge). The
  approach 27,459-27,482 shows hedge and a field gate in both films, so nothing is drawn there. The parapets were
  checked: white-painted with railings on black-and-white kerbs, as already drawn; not changed.
- Ballacrye 28,518-28,530 R: scaffold tower about 3.5 m high with a white board and red band, behind the hedge (SEEN 2023
  584.8 s and the car film). Logged under `video_2023`.
- Barregarrow 20,345 R: yellow barriers across the side-road mouth (`t137.mouth_closures`, SEEN 2023 421.0-421.6 s).
- Ginger Hall: right side in the 2023 order, blue sheeting to 32,566 then red-white blocks from 32,566; left air boards end
  at 32,552. The white rails on the left were already drawn. SEEN 2023; the car film (not race week) shows the rails.
- Mountain Box 45,829 L: the blue air barrier moved onto 45,807-45,826, at the end of the stone wall, as both films
  show; the stone wall before it was already drawn. ESTIMATED: the survey's 19 m length kept.
- Mountain Box bales 46,160 R: two pairs of upright black bales with a gap between (`t137.bale_spots`), not one row.
- Ballaspur 12,580 R: the red-white run continuous from 12,588 across the drive mouth; the black bale dropped.
- Halfway House 8,130-8,150 L: the scaffold stand lowered to 2 m, 8 m wide, set back 10 m, black board
  (`t137.audit_scaffold`). The salmon front of the Halfway House is real (2023 174.6 s): not changed.

**Buildings**
- Barregarrow Chapel (`landmarks.yaml`, "Barregarrow Chapel (T-137)"): white render, slate roof at 45 degrees, a gable
  window and three side windows to the road (SEEN 2023 421 s). The old block entry is off while the switch is on.
- Crosby castellated house, 7,121-7,155: `pebbledash_grey` swapped for `render_dark_taupe` (SEEN 2023 158.5 s, car 2022).
- The Swan, 38,140: the grey panel is now the whitewashed rubble wall with a flat top, continuous with the corner wall.
- Ballahutchin 4,854 L: the galvanised field gate at the start of the left wall (SEEN 2023 123.1 s, car 2022 324.6 s).

**Cost** (ESTIMATED from the pieces; not measured on a lap build): about 10 objects and under 3,000 triangles lap-wide,
none more than 5 in one view. Lap 0.40.22's worst 180-degree view is 737 objects and 1.04 M triangles.

**Not fixed, briefed to other lanes:** the Handley's 19,000-19,040 R cream `wall_house` wall along the side lane (edge
lane); the Greeba 9,650 blue air-fence texture, too crumpled and saturated (platform, `air_fence_blue`); the Creg
55,380 board art and setback (hoardings). Left: the Crosby house's end-wall windows, the chapel's gable moulding and
annex, the 8,130 stand's form (now a low table), the May Hill yellow gable in shade.
