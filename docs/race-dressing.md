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
| Ballaugh Bridge, Raven's corner | 2023 565.2 s, Harrison 461.8 s: yellow across the mouth to the pub corner, blue METZELER padding two tiers high on the corner | yellow ends at 27,536; blue padded run across the corner at 27,540 R (`pieces`); Harrison's board row dropped. Lettering not drawn (plain blue) |
| Sulby | 2023 626.4 s: yellow barriers as drawn | unchanged (render matches) |
| The Bungalow, 49,640-49,670 R | 2023 1027.4-1028.9 s: segmented blue water-filled blocks and black bales across the car park mouth only; grass wedge open after | blue run ends at 49,625 (was 49,661). Drawn as the blue padded run: no water-filled block model yet |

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

## Left (not drawn), listed

- **Leak (edge lane):** `data/roadside_reference.csv` draws 14 posts and 10 huts gated by `scenery.race_day`, not by
  `life` or `fixed` (`pipeline/scenery.py`, not this lane's file).
- Stands from the survey (scaffold grandstands 24,148-24,256 L, Braddan churchyard, Bray Hill 600-650 L, Halfway House
  8,135): no stand model good enough; enclosures stay off.
- Mouth closures and padding-at-object rows the audit lists as not drawn: not yet.
- The Bungalow's water-filled blocks (blue padded run instead) and the METZELER lettering at the Raven.
- Sentry box 59,805 L before Governor's and bales 49,605 R at the Bungalow: no room clear of the pads.
- Glossy bale material (`bale_wrap_gloss`, `config/materials.yaml`, platform lane): the films' wrap is duller and
  creased; the ring at Governor's reads as drums, the film's as soft sacks.
- Guthrie's white tops and the Bedstead footbridge (59,150): unresolved.
- Rule kinds stay off with `life` (ESTIMATED, no film row): `marshal_posts_at_corners`, the `tv_towers` list,
  `enclosures`.
