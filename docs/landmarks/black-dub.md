# The Black Dub, about 14,520-14,580 m, right

Built 18 Dec 2026 (T-045) after Chris's drives of 0.36.0 ("too generic") and 0.39.1 ("Still no branding at Black Dub
building in Glen Helen"). Switch: `scenery.black_dub_house` in `config/course.yaml` (true = this; false = the three plain
grey single-storey blocks of 0.39.1, kept in `config/landmarks.yaml` under `switch: "!black_dub_house"`).

Words: **SEEN** = in a film frame; **MAP** = Overture / OpenStreetMap footprints (ODbL); **ESTIMATED** = scaled by eye.

## What the films show

- 2022 car film (`work/video_car2022`) 879.3-884.9 s, frames at 14,470, 14,500, 14,530 and 14,560 m; 2023 onboard
  (`work/video_2023`) 303.4-304.4 s, frames at 14,500 and 14,540 m.
- **SEEN:** on the outside of the left-hand bend a white rendered two-storey house whose front faces the approaching
  traffic, slate roof with the ridge across the road's direction, a white stack on each gable, three windows upstairs, a
  window either side of the door, a dark grey pitched porch over the door, and a black board with "theblackdub" in white
  lower-case letters (a small white square with an "f" before it) at the left of the front. Open tarmac from the road to
  the door (cones on it in 2022). Beyond the house, along the road, a long low white building with a blank wall to the
  road and a slate roof with rooflights. Before the house, set back, a two-storey building wrapped in grey sheeting on
  scaffolding in both films; in the 2023 race film a scaffold stand full of spectators stands in front of it.

## What is built

- **MAP:** footprint c619c41b (201 m2): 24.1 m along the road 2 m from its edge; its first 7.8 m is 10.8 m deep (the
  house), the rest 6.3 m (the long low building). Footprint c9634af9 (70 m2) carries the low building on. Footprint
  e0f05c3a (221 m2), 13 m from the edge, is the sheeted building.
- The house: `model: blocks`, eave 4.5 m, gable roof with the ridge along the front that faces the approach, the name
  board (`config/branding.yaml` panel `black_dub_name`, 2.8 x 0.45 m, drawn by us), porch, white stacks without pots.
- The long low building: eave 3.0 m, blank white wall, slate gable roof with three rooflights.
- The forecourt: tarmac from the road edge to 15 m back over 14,527-14,546 m, and the survey's sod bank (2025 onboard
  row 14,518-14,681 R) taken off the front (`survey_edge_fixes`, same switch).
- The sheeted building: a plain grey two-storey block.
- **ESTIMATED:** every height, the openings' sizes and places, the porch, the board's size and letter face (Arial Bold).

## Checked

Section build 14.25-14.85 km, offline renders at 14,500 and 14,530 beside the 2022 car film's frames
(`work/black_dub_t045/t045_14500_14530.jpg`, private). Not yet seen in a lap build or in the game.

## Left

- A white rendered pier stands alone at the forecourt's mouth (about 14,541 m, 3.5 m right): stray piers are T-083.
- The race hoarding of the 2023 film (rows 14,525-14,551 R) runs across the front of the door.
- The film's house looks wider than the map's 10.8 m: the footprint was kept.
- The low white wall on the forecourt's far side and the scaffold sheeting are not modelled.
