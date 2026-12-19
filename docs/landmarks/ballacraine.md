# Ballacraine: the former hotel, the white cottage and the walled terrace (about 12,200-12,310 m)

Review, research and remodel, 15 Dec 2026 (landmark pass C). Switch: `scenery.remodel_ballacraine` in
`config/course.yaml`. True gives this remodel. False gives the 0.30.0 hotel and cottage, which are kept under
`switch: "!remodel_ballacraine"`. Off, the new terrace entry is dropped and the 12,303 L outline goes back to the
film rule. The stone house and outbuilding on the left (12,250-12,260) are untouched.

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = my judgement or a size scaled by eye.

## Where

- The former Ballacraine Hotel is on the left at the corner, placed at 12,283 m: its front block on the road.
  Its back range is at 12,289 m.
- The white cottage is on the right before the corner, at 12,210 m.
- The walled terrace is on the left right after the hotel: map outline f01abc5c, 45-75 m2, at 12,296-12,310 m.
- 2023 onboard: 248.8-251.0 s, best at 249.3, 249.8 and 250.4 s.

## Faults in 0.30.0 (renders `before/b_12200`, `b_12240`, `b_12262`, `b_12255_…`, `b_12205_…`)

1. **The hotel**:
   - its side wall on the road showed a column of windows, where the film shows that wall blank (SEEN, 249.8 s);
   - the whole outline was one tall block. The film shows a lower back range behind the front block (SEEN, 250.4 s).
2. **The white cottage**: window frames and eaves board in pillar-box red (`sign_red`). The film shows maroon, about
   (110, 40, 50) in sun (SEEN, 249.3 s).
3. **The 12,303 L outline**: drawn as a white three-storey Georgian house, copied from the hotel's own frame by the
   film rule. The film shows a dark stone wall about 3 m high with a dark slatted screen on top (SEEN, 250.4-250.6 s).

## Research (sources)

- 2023 onboard 248.8-251.0 s:
  - `crop_balla_hotel.png`: the hotel front, its blank side and the back range;
  - `crop_balla_side.png` and `crop_balla_side2.png`: the walled terrace and its screen;
  - `crop_balla_cottage.png`: the cottage's maroon frames and eaves board;
  - `crop_balla_left.png`.
- No usable free photograph of the corner from the road side was found (Geograph searched; Mapillary not used). The
  remodel rests on the film.

## What was remodelled (`config/landmarks.yaml`, `pipeline/landmarks.py`, `pipeline/styles.py`)

- **The hotel** keeps its 0.30.0 model for the front block. `side_bays: 0` leaves the road wall blank. A new
  `split` option, `from_bearing_deg: 180`, cuts the outline across the axis facing that bearing (cut at 8.4 m):
  - the front block keeps the `georgian` model;
  - the back range is a plain two-storey block (3.2 m storeys) in lilac-grey render under a flat lead roof.
- **The white cottage**: frames and eaves board in the new look `render_maroon` (0.42, 0.14, 0.17; `pipeline/styles.py`,
  family `bld_render`), with timber sashes. The section render measures it at (107, 35, 41), against the film's
  (110, 40, 50).
- **The walled terrace** is a new `blocks` entry on the 12,303 L outline: a 3.0 m stone wall (`stone_manx`) round a
  flat terrace, with a 1.15 m steel-grey parapet standing in for the slatted screen.

ESTIMATED:
- the cut at 8.4 m;
- the back range's height and colour;
- the maroon's value;
- the wall height (3.0 m) and the screen's height and colour.

## Renders and sheet

All under `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/`:

- Before:
  - `outC/before/b_12200.png`, `b_12240.png`, `b_12262.png`;
  - the hotel from 12,255 m: `b_12255_camat=8351037370height16lookat.png`;
  - the cottage: `b_12205_camat=8312837680height16lookat.png`.
- After:
  - `outC/after/a_12200_…`, `a_12240_…`, `a_12262_hideNearTuftsCrowdsSpectators.png`;
  - the hotel: `a_12255_camat=508204height16lookat=650.png`;
  - the cottage: `a_12205_camat=111505height16lookat=513.png`.
- Film: `outC/film/crop_balla_hotel.png`, `crop_balla_side.png`, `crop_balla_side2.png`, `crop_balla_cottage.png`,
  `sheet_balla23.jpg`.
- Sheet (film | before | after): `outC/sheet_ballacraine.jpg`.

## Measured cost

Section lmc_bc (12.00-12.50 km). Section builds `lmc_*` (on: switch true; off: switch false; the same km range), `tools/view_budget.py` at a 25 m step. No new textures: the new panels go into the existing `bld_brand` atlas, which stays 2048 x 2048; the new looks are vertex tints of existing families. The lap's worst view in v0.30.0 was 1,244,715 triangles and 891 objects (budgets 1.5 M and 1,200).

- Whole section: 282 objects, 626,439 triangles against 282 and 626,801 off: -362 triangles, no new objects.
- Worst 180-degree view (12,050 m): 378,222 triangles against 378,584 (-362); 215 objects either way.

## Pass E (15 Dec): details

`scenery.ballacraine_details`:
- A black lantern on a short arm right of the hotel door (`front_boxes`, new in the `inn` model). SEEN 249.8 s.
- The cottage's climbing plant: a dark green mass beside the door and a lower one over it (door_green boxes, not
  foliage). SEEN 249.0-249.3 s. Mostly hidden behind the survey hedge in the build.
- The terrace's screen drawn as six dark slats (felt_dark) with gaps instead of a solid steel-grey parapet.
  SEEN 250.4-250.6 s. ESTIMATED: sizes, the board count.
- Cost (e_bc on vs off): +328 triangles, +1 object.
- Sheet: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksE/cmp_bc.jpg`.

## Open items

- The hedge in front of the cottage stands taller in the build than the film's clipped hedge on a low red wall.
