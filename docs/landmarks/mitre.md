# The Mitre, Kirk Michael (about 23,000-23,030 m, right)

Review, research and remodel, 15 Dec 2026 (landmark pass B). Switch: `scenery.remodel_mitre` in `config/course.yaml`
(true = this remodel; false = the 0.30.0 pub, kept in `config/landmarks.yaml` under `switch: "!remodel_mitre"`).

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = my judgement or a size scaled by eye.

## Where

- Map footprint (OpenStreetMap via Overture, "The Mitre"): 292 m2, 30 x 13.5 m, front 30 m facing west-north-west
  (bearing about 285 deg), 17 m from the right road edge at 23,015 m. The outline steps back 1.9 m over its south 5.5 m.
- The forecourt (open tarmac, 22,992-23,040 R) and the post sign (23,000 R) are separate entries.
- 2023 onboard (`work/video_2023`): 481.3-481.7 s (frames at 22,990 and 23,020 m). The 2025 onboard
  (`work/video_harrison`, 393.8-394.3 s) is too low and blurred to read the front.

## Faults in 0.30.0 (render `b_22990`, `b_23010_--ahead8`; film `video_2023_at_23020`)

1. One range under one roof the whole 30 m. The pub is three: a low single-storey wing at the south end, the two-storey
   OKELL'S range and the taller THE MITRE range with a dormer (SEEN, photograph and film).
2. THE MITRE in block letters near the south end; the film's south range carries **OKELL'S** (SEEN 2023, 481.7 s), and
   THE MITRE is on the north range (SEEN, photograph 2026).
3. One gabled porch; the pub has two flat-roofed rendered porches (SEEN 2020 photographs, 2023 film, 2026 photograph).
4. A grey pebbledash plinth; the 2026 photograph shows white render to the ground.
5. Two stacks at both gable ends; the photograph shows a stack on the south gable of each range (two, not at the north end).
6. The post sign was a two-post board with block letters; the real sign is one black post with a framed board on top
   (pale yellow, a black mitre over THE MITRE).
7. No lanterns under the eaves (SEEN, black lanterns over the upper windows, photograph 2026).

## Research (sources)

- **Film, primary:** 2023 onboard 481.0-481.7 s. SEEN: long white two-storey pub behind an open forecourt with parked
  motorbikes; OKELL'S in black serif capitals between the floors of the south range; a flat canopy over a doorway at
  that range's north end; a white stack on the south gable; a lower slate-roofed wing at the far south end; flags hung
  from the upper windows (race week, not modelled); benches; a white stair at the north end.
- **Photograph, Okell's pub page** (https://okells.co.uk/pub/the-mitre/, image uploaded April 2026; reference only,
  not copied into the repo): the front from the north-west across the car park. SEEN: pure white render, grey slate;
  south range lower than the north range; north range with a gabled dormer, three upper windows, two lower windows
  and a porch, THE MITRE in black serif capitals between the floors; south range with four upper windows and OKELL'S;
  two flat-roofed porches with dark doors; black lanterns under the eaves; white sashes; a hanging sign on one black
  post at the kerb (pale yellow board, black frame, a black mitre over THE MITRE, a small date line not legible); a low
  white wall with black railings round the beer garden to the south. Brewery and pub names may be reproduced
  (CLAUDE.md, branding exception, 13 Dec 2026).
- **Earlier sources** (already in `config/landmarks.yaml`): Geograph 4614608 (5 Aug 2015), Waymarking (12 Jun 2020),
  CAMRA (29 Jun 2020): two storeys, about seven bays, flat-roofed porches with a dark navy door, plaque "Mitre Hotel
  1789", registered building 294.
- **CAMRA** (camra.org.uk, pubs 176038): reopened under a new manager after a short closure in March 2026.
- Geograph search near Kirk Michael found no new photograph of the front.

## What was remodelled (`config/landmarks.yaml`, `pipeline/landmark_models.py`, `pipeline/landmarks.py`)

- **Footprint split** (new, generic): `split: {cuts_m: [5.5, 15.0], parts: [...]}` cuts a mapped outline across its
  long axis into ranges, each with its own style and model options, in lap order (`landmarks.split_parts`, called
  from `Scenery.build`). ESTIMATED: the cut places (5.5 m is the outline's own step; 15 m from the window counts).
- **South wing:** one storey (2.6 m), 32 deg slate roof, one window. SEEN: low wing. ESTIMATED: height, window.
- **OKELL'S range:** two storeys of 2.55 m, four bays, OKELL'S (branding panel `mitre_okells`, Palatino Bold standing
  in for the sign-writer's Roman), a flat-roofed porch with a navy door at its north end, a stack on its south gable,
  four lanterns, two benches.
- **THE MITRE range:** two storeys of 2.85 m, 37 deg roof, three bays of larger sashes, one gabled dormer, THE MITRE
  (panel `mitre_name`), a flat-roofed porch in its south third, a stack on its south gable, three lanterns, two benches.
- **Hanging sign:** one black post, a black frame, the board as the panel `mitre_sign` (pale yellow, a black mitre
  drawn by us from a polygon and two strips, THE MITRE). New `name_board` options `single_post` and `image`.
- **New `inn` options:** `porches` (flat-roofed porches with doors), `wall_lamps`, `chimney_ends` (first/last gable
  along the lap), `ground_window_w`, `upper_h_share`, `front_fence`, `arched.floor` as a list.
- Not drawn (open): the flags (race week), the beer-garden wall with railings (place not measured), the white stair at
  the north end, the date line on the sign.

## Cost (section builds `lmb_km` on and `lmb0_km` off)

See "Measured cost" at the end of this file.

## Renders

- Before: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksB/before/b_22990.png`,
  `.../before/b_23010_--ahead8.png`.
- Film: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksB/film/f23/video_2023_at_23020.jpg`
  (and `.../film/crop_mitre1.png`).
- Reference photograph: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksB/web/mitre_The-Mitre-34-768x512.jpg`.
- After: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksB/after/a_22990.png`,
  `.../after/a_23010_--ahead8.png`, `.../after/a_22995_--triple.png`, `.../after/a_23012_--triple.png`, and the
  angled views of the front `.../after/a3_22995_--ahead5--side5.png` (all three ranges, OKELL'S and THE MITRE) and
  `.../after/a3_23020_--ahead4--side5.png` (THE MITRE, the porch, the dormer).

## Measured cost

Section builds `lmb_km` (22.55-23.45 km, switch on) and `lmb0_km` (switch off); `tools/view_budget.py` at a 50 m step,
plus a count of the scenery.obj faces within 50 m of 23,015 m.

- The pub (three ranges, porches, lanterns, lettering) and the sign: +738 triangles and +3 objects within 50 m.
- Whole section: 402 objects and 534,542 triangles, against 398 and 533,684 switched off.
- Worst 180-degree view: 293 objects (+5) and 481,204 triangles (+870).
- The lap's worst view in v0.30.0 was 1,244,715 triangles and 891 objects (budgets 1.5 M and 1,200), so the change
  leaves the worst view inside the budget with room to spare. There are no new textures: the new panels go into the
  existing `bld_brand` atlas, which stays 2048 x 2048.

## Checked after the build

- All three ranges are placed (landmarks.csv: south wing 23,005 m, OKELL'S range 23,014 m, THE MITRE range 23,026 m),
  and buildings.csv keeps the whole outline.
- The angled render shows THE MITRE on the taller north range with its dormer, OKELL'S on the middle range, and two
  blue-doored porches.
