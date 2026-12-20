# Bray Hill: the EVF filling station at St Ninian's crossroads (395-425 R)

T-117, 20 Dec 2026 (objects lane). Switch `scenery.bray_evf_t117` in `config/course.yaml`; `false` = the film canopy
and the white shop of `film_buildings`, as lap 0.40.20.

## What the films show

- **SEEN, both films:** the 2022 car film 39.5-42.5 s (April) and the 2023 onboard 21.4-21.8 s (June).
- **The canopy:** flat, on the mapped canopy outline (map roof, 17.4 x 8.4 m), with a deep red fascia (orange-red in the
  2023 sun) and a white EVF badge.
- **The price totem:** orange EVF, at the canopy's approach corner by the road, about 1 m beyond the canopy's end.
- **The shop:** a two-storey red-brown brick building under a dark hipped roof. It has a red fascia over a glazed front.
  The shop's own lettering is readable in one film only, so it is not drawn: the colours only.
- **The forecourt:** paved from the kerb to the shop. A low brick wall stands at its kerb.

## What is built

All three are landmarks in `config/landmarks.yaml`, each behind the switch:
- "Bray Hill, EVF filling station canopy (right)": `model: forecourt`, brand `evf`, with the totem at the start corner.
  `brand_opts.totem_out_m: 1.0` is new in `street_furniture._petrol_brand`; the default of 2.5 m keeps every other
  station as before.
  - `claims_petrol_rows: true` tells `film_buildings` that the film's `petrol_station` rows within 160 m on that side
    belong to the landmark. Without it they fell through to the nearest map outlines and restyled the semis at
    422-470 R.
- "Bray Hill, EVF filling station shop (right)": `style` brick_red, tile_grey hipped, two storeys, red fascia over a
  shopfront.
- "Bray Hill, EVF filling station forecourt ground (right)": hardstanding, 0.5-14 m from the edge, 395-425.

ESTIMATED: the stations (+-5 m), the canopy's height (4.3 m), the forecourt's depth, the totem's offset.

## Cost (section build 0.25-0.75 km, on against lap 0.40.20's code)

- Triangles: +218 (286,185 to 286,403 in `scenery.obj`).
- Objects: +3 (179 to 182). Added: the forecourt hardstanding and the brand, brick and concrete groups of the
  buildings. Removed: the old brand group in the walls.
- `track.obj`: the RaceSurface groups are byte for byte the same. The verge group under the forecourt changes from field
  to hardstanding.

## Still wrong (other lanes)

- **Edge lane:** 390-430 R, the low brick wall at the forecourt's kerb. A stone wall is drawn there now.
- The shopfront frame reads heavy and red. The film shows glazing under a red fascia. This is the generic shopfront
  model and is left as it is.
- Sheet: `work/objects_fixes/sheets/sheet_bray_400.jpg` (private).

## T-122 (20 Dec 2026): the brick wall, tried and left off

`scenery.fences_t122.bray_wall` (off). SEEN car film 39.5-42.5 s: the tall slate wall ends at the crossroads' right arm;
across it, at the forecourt's corner by the totem, a low red-brick wall of about 0.7 m runs along the kerb. A fix entry
(brick wall, 386-400 R, 0.7 m) drew only a short brick stub behind the race boards: the low stone piece in front of the
pumps by the totem is not a survey edge and stays. Our map has no right arm there, so the slate wall and the forecourt
meet. For the objects lane: find what draws that stone piece (a map wall or the landmark's ground), and the right arm.

