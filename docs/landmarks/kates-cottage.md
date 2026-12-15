# Kate's Cottage (about 54,600 m, right)

Review, research and remodel, 15 Dec 2026 (landmark pass D). Switch: `scenery.remodel_kates` in `config/course.yaml`
(true = this remodel; false = the 0.30.0 cottage and the "uphill end" block, kept under `switch: "!remodel_kates"`).

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = judgement or a size scaled by eye.

## Where

- Map point "Kate's Cottage"; the house footprint (map 1167dd86) is 16.2 x 6.0 m with two small projections on its
  south side; its long axis runs west-south-west away from the road and its east gable stands at the road edge.
- A second mapped outline (map 7a7f4156, 45 m2) lies just north of the house.
- 2023 onboard 1126.9-1127.4 s: the rider, coming down from Keppel Gate, sees the house's north side and road gable.

## Faults in 0.30.0 (renders `before/b_54560.png`, `b_54590.png`)

1. The house was the generic `cottage` model: two storeys the full 16 m, a porch on the road side. The film shows a
   two-storey house of about 10 m with a LOWER single-storey range (the former cattle store) on its west gable.
2. The 45 m2 outline north of it was drawn as a second plain two-storey white block, standing where the film shows the
   yard, a grey field gate and dry-stone walls; it hid the house's north wall from the approach.
3. The north wall had a regular grid of sash windows; the film shows it almost blind: one small first-floor window,
   two roof lights and a vent pipe in the slope above.

## Research (sources)

- **Film, primary:** 2023 onboard 1126.9-1127.4 s (crops `film/c_kate1-3.jpg`). SEEN: white render to the ground;
  the road gable plain with a rendered stack and buff pots on the apex; the north wall with one small upper window;
  two roof lights and a vent pipe in the north slope; a second stack with red pots on the far gable; the lower
  single-storey range under its own slate roof with a small window and a door; a grey five-bar steel field gate in
  front of the north wall with a black-and-white post at its far end; dry-stone walls, a green marshals' container
  beyond.
- **Isle of Man Protected Buildings Register, RB 117** (via Wikipedia "Kate's Cottage"): two-storey, three bays (the
  south front), white render, slate, porch, a single-storey former cattle store on the west gable. Wikipedia also
  notes the name may be a misprint for "Tate's Cottage" and the sale in 1994. The gov.im register PDF did not fetch.

## Remodel

- `model: blocks` (`pipeline/landmark_pubs.py`), frame front = the road gable (bearing 61 deg): the house (u 0-6,
  v 0-10, eaves 5.0 m, 38 deg slate), the cattle store (v 10-16.2, eaves 2.7 m, 35 deg), the porch and an outshot on
  the south side, both stacks, the small north window, the store's window and door, the south front's three bays.
- New in the blocks builder (both general): `rooflights` (flush panes on a gable slope) and `gates` (a five-bar steel
  field gate between two plan points, optional banded post). Kate's has two roof lights, a vent pipe (a box) and the
  gate 2.3 m north of the wall with its black-and-white post.
- The 45 m2 outline north of the house is drawn as nothing while the switch is on (an entry with `model_only` and no
  model).
- SEEN: every element above. ESTIMATED: the split of the outline (house 10 m, store 6.2 m), heights and pitches, the
  south front's windows (not seen from the road), the gate's place, that the north outline is a yard or a lost shed.

## Cost

Measured with `tools/view_budget.py <section> --step 25` on section builds with the switch on and off (15 Dec; section 54.3-54.9 km): the build 233,920 -> 233,737 triangles (-183: the second block is gone), objects 283 both; per view median 195,974 -> 195,791. No new texture.

## Renders and sheets (scratch, not in the repo)

`C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksD/`: `sheet_kates.jpg`
(film 1127.0 s | before | after), `before/b_54560.png`, `b_54590.png`, `after/a_54560.png`, `a_54590.png`.

## Pass E (15 Dec): buff pots

- `scenery.kates_buff_pots`: the road-gable stack's pots are `pot_buff` (the chimney helper takes `pot_look`), as the
  film shows; the far stack keeps terracotta. Cost: none (a look change).
- Sheet: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksE/cmp_kt.jpg`.

## Open

- The section render's horizon is the section's terrain edge (no sea); the full build shows the sea as before.
