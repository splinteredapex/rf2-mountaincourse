# Sulby Bridge (about 32,250-32,300 m)

Review and remodel, 15 Dec 2026 (landmark pass G). Switch: `scenery.sulby_bridge_v2` in `config/course.yaml`
(true = this remodel, false = as staging-0.34).

Words: **SEEN** = in a film frame; **ESTIMATED** = judgement or a size scaled by eye. Sources: the onboard films only
(Harrison onboard 649.3-651.1 s, frames `sb_649.8.jpg`, `sb_650.2.jpg` and crops `z_sb_wall*.jpg` in the pass G
scratch; 2023 onboard for the approach). No web photos were used.

## Faults in 0.32.0 / staging-0.34 (renders `v32_32250.png`, `v32_32275.png`)

1. **The right parapet** was a grey rubble wall with a SENA advertising board on it (and a Splintered Apex board
   further on). The film shows a red-brown sandstone parapet of coursed rubble, about 1.3 m high, with a pale
   slab coping, a black-and-white painted kerb at its foot and no boards on it (shade samples about (74-80, 71-74,
   74-75); coping about (108, 101, 99)).
2. The RL360 boards before the bridge stand on the grass (32,212-32,246 R in the survey) and the left side's
   red-painted boards are right; the build prints its own board artwork there (the print rule), unchanged.

## Change (switch `sulby_bridge_v2`)

- A bridge style in `config/landmarks.yaml` (station 32,271, runs R 32,251-32,300): look `stone_red_rubble`
  (new family look, bld_stone, 0.47/0.39/0.37), 1.3 m high, 0.5 m thick, no piers, a coping slab
  (`stone_red_coping`, 0.15 m, overhang 0.06 m; new `coping` option of map bridge styles in pipeline/landmarks.py),
  black-and-white kerb paint on the right, no adverts.
- A `survey_edge_fixes` row (32,253-32,300 R, pavement only) stops the generic wall being drawn over the parapet.
- SEEN: colour, coursing, coping, kerb paint, no boards. ESTIMATED: height (scaled from the rider), coping size,
  the parapet's exact ends.
- Cost: +1 object, +7 k triangles in the 1.15 km section (the coped parapet and the lowland earth below).
- Sheet: `sheet_sulby.jpg` (pass G scratch).

## Reviewed, not changed

- The dark stone house with white bays on the approach (about 32,150 R) is drawn as a stone house set back; close
  enough at speed.

## Open

- The left parapet (behind the RL360 boards) was not remodelled.
