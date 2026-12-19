# Bray Hill top: St Ninian's crossroads (about 250-400 m)

Review and remodel, 15 Dec 2026 (landmark pass G). Switch: `scenery.bray_churches` (true = this remodel, false =
the old St Ninian's and St Andrew's entries, as staging-0.34).

Sources: 2023 onboard 19.6-20.4 s (frames `bh_19.6.jpg`, `bh_20.2.jpg`, crops `z_ch_*.jpg` in the pass G scratch);
the map footprints (OSM). No web photos were used.

## Faults in 0.32.0 (render `v32_church.png`)

1. **St Andrew's** (the mapped building at the road on the left, 13.6 m deep) was drawn as a stone church. The film
   shows a one-storey, flat-roofed, cream-rendered hall right behind the wall, the crowd sitting on the wall in front.
2. **St Ninian's Church** was drawn with a spire and a small warm stone tower. The film shows a massive dark grey
   stone tower with a louvred belfry standing behind the hall.

## Change (switch `bray_churches`)

- The old entries carry `switch: "!bray_churches"`. New entries in `config/landmarks.yaml`:
  - "St Andrew's hall, Bray Hill (pass G)": detached, `render_cream`, `felt_dark` flat roof, one storey of 3.6 m.
  - "St Ninian's Church (top of Bray Hill), pass G": `stone_manx`, tower 27 m high and 7 m square, nave pitch 45.
- SEEN: the hall's form and colour, the tower's mass, colour and belfry. ESTIMATED: tower height and size; the nave
  (out of sight behind the hall).
- Cost: objects unchanged, -78 triangles.
- Sheet: `sheet_bray.jpg`.

## Villas typed from the film (switch `bray_villas`, on)

- SEEN (2023 onboard 24.4-35.4 s): fifteen houses between 1,000 and 1,185 m typed in config/course.yaml
  (scenery.forms_v031.types), and a range for 560-1,240 m that weights pebbledash and white render under grey and
  brown tile and slate, red tile rare. The cream villa at 1,004 m R now has a slate roof (was red tile).
  ESTIMATED: storeys where the film shows only the upper floor, and the weights in the range.
- Cost: none (types and materials only).
- Sheet: `startnook/after/sheet_bray.jpg`.

## Open

- At 1,180 m L a three-storey Manx stone terrace remains where the film shows rendered semis.
