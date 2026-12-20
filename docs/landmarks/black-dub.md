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

## Round 3 (T-094, 19 Dec 2026)

From review-v0.40.0 point 12: the film's grey sheeted building with its own board was drawn as a dark stepped stand.
Switch: `scenery.black_dub_sheeted` (needs `black_dub_house`). False gives 0.40.1.

**What drew the stand.** Not a race-day survey row: the landmark "Glen Helen approach spectator stand (right)" (`type:
stand`, five rows, a tall black back 2.6 m over the top row, at 14,505 R), hand-set from the 2023 onboard. The stand
model is drawn whatever `race_day` says. The survey row behind it is `data/raceday_survey.csv` 14,508-14,540 R "raised
timber terrace holding the crowd; not clearly tiered" (2023 onboard 303.6-304.4 s).

**What the films show.** SEEN 2022 car film 879.3-881.0 s (frame at 14,470): set back before the house, a two-storey
block wrapped in grey sheeting on scaffolding, its top about level with the house's ridge, a shallow roof, a black
"theblackdub" board high on the face towards the approach; no stand (not a race day). SEEN 2023 onboard 303.6-304.4 s:
a low raised terrace full of spectators behind black boards, the grey sheeted block standing over it.

**What was built.**

- The sheeted building as `model: blocks` on its map outline (e0f05c3a), which squares up on a 339 deg front: a 24.7 x
  6.8 m range (eave 5.8 m) and a back wing (eave 5.4 m), `cladding_grey` walls, a shallow `metal_grey` roof, the
  existing `black_dub_name` panel (0.6 m high) on the face the riders approach.
- The stand kept (the hand-set row is not lost) and redrawn as the 2023 film shows it: a 22 m low terrace, two 0.4 m
  steps, a 1.0 m timber rail for a back (new stand option `back_h`, default 2.6 m as before), no roof, ending before the
  house's forecourt. The 0.40.1 stand stays under `!black_dub_sheeted`.

ESTIMATED: the heights, the sheeting as `cladding_grey` (no sheet texture), the board's size and place, the terrace's
length, steps and rail, `timber_dark` for its timber.

**Cost.** Section b3b (14.25-14.85 km), switch off against on: 211,869 -> 211,649 triangles (-220); the worst view
(14,500 m) 178,231 -> 178,154 triangles, 128 objects either way. `walls_on_pad` 9 -> 9; no piers either way. No new texture.

**Sheets** (private): `work/buildings_r3_t094/black_dub/sheet_black_dub_14470.jpg` (2022 car film) and
`sheet_black_dub_14500.jpg` (2023 onboard), each film | 0.40.1 | round 3.

**Left.** The low white wall and the mesh fence before the sheeted building; the scaffold's texture; the block reads a
little taller and nearer than in the 14,470 frame.
