# Bishopscourt, 25,200-25,370 m (T-112)

Chris, drive of 0.39.1 (18 Dec 2026): "famous house missing on way to Ramsey". On 19 Dec he added: "the famous
house/estate i was referring to was at Bishopscourt Glen". Bishopscourt was the bishops' palace from about 1230 to
1979. It stands on the **left** between Kirk Michael and Ballaugh, 35 m back across its lawn. The glen and
Bishopscourt Farm are opposite, on the right.

Before T-112 the lap drew the mapped outline as a generic warm-stone "church" block with a tower. Its tower was
ESTIMATED, and it stood behind a screen of generic trees, so nothing read as the house.

**SEEN** = read in a film frame. **ESTIMATED** = judged or worked out. Stations are lap stations: a section build's
map stations are about 3 m higher here. Frames, renders and sheets are private, in `work/bishopscourt/`.

## What the films show

| Film | Time | What it shows |
| --- | --- | --- |
| 2025 360 lap (`video_lap360_2025`, April), yaw -45 (abeam) and -10 (ahead-left) | 1,722-1,728 s | **The house in plain view** beyond the low wall, across a lawn with a box knot garden. It is pale, big and castellated, wrapped in scaffolding and white sheeting. Its tallest block stands next to the chapel. **The chapel** is at its far end: dark grey rubble with pale dressings and a steep slate roof. A gable faces the road with a tall two-light pointed window. Pointed windows and buttresses run along its side. A red post box is in the wall where the wall starts (1,724 s). At 1,731 s the house drive has stone piers and curved walls. At 1,732-1,733 s a grey stone two-storey house stands behind the hedge (25,367 L, map 51 m2) |
| 2016 Higgins onboard (`video_higgins`, before the scaffolding) | 573.9-574.2 s | Through the left of the windscreen: **pale grey rendered walls with white-framed sash windows** in rows over two to three floors |
| 2023 onboard (`video_2023`, June) | 522.3-523.5 s | The same scaffolded house beyond the lawn, seen over the wall from about 25,180 to 25,260. A grey stone Gothic wall with mullioned pointed windows appears at 523.5 s. A copper beech stands over the warning sign at 25,240 L (523.2 s) |
| Harrison 2025 (`video_harrison`) | 427.5-427.7 s | The scaffolded house behind the wall |
| 2022 car film (`video_car2022`, April) | 1,463-1,469 s | The camera looks ahead, so the house is not in frame. It shows the wall starting at a pier at about 25,200 L and the huge gnarled, low-branched tree just behind the wall at 25,215-25,230 L (1,464.3-1,465.0 s) |
| 2022 car film | 1,470.8-1,471.8 s | **The glen gate piers at about 25,367 R**: two square cream rendered piers with pyramid caps and a dark plaque on each face. They stand close together in the line of the low wall, with a sign on a post behind. This is the anchor "stone gate piers on the right abeam" (1,471.9 s = 25,370) |

Every film from 2023 to 2025 shows the house in scaffolding. It is not drawn: it is temporary (the "modern look, not
pinned to one year" rule). The 2016 film is the only one with the walls bare.

**Published** (to know what was in the frames; nothing copied):

- gatehouse-gazetteer, Wikipedia and Historic Houses: the medieval tower (King Orry's Tower, 11.0 x 9.3 m, three
  storeys) is the house's core;
- the house was rebuilt in a castellated style from 1698, and its battlements were restored about 1814;
- the Victorian Gothic chapel of St Nicholas (1858) is east of the tower;
- the house is "on the left of the Main Road to Ramsey", and the farm and glen are opposite;
- the arboretum has ancient sweet chestnuts and a large yew.

## Where it is (map)

Overture outline 49d4e8a0, 591 m2, at 25,238-25,282 L. Its front is 35 m beyond the left edge (39-46 m from the
centre line). Its walls run 63.5 / 153.5 degrees, about 16 degrees off the road. The frame used is u along the front
from the south-west corner and v back from the front. Its corners (u, v):

| Part (ESTIMATED from the outline) | u | v |
| --- | --- | --- |
| South-west wing | 0-5.7 | 1.9-17.2 |
| Front range (nearest the road) | 5-13.7 | 0-15 |
| Tower: the 10 x 10.8 m square next to the chapel, which fits the published 11.0 x 9.3 m | 13.7-23.7 | 3.5-14.3 |
| Back ranges | 11.8-23.7 | 14.3-24.5 |
| Chapel, with the outline's rounded north-east corner as its east end | 23.7-39.7 | 10.7-26.3 |

The west range behind is a separate outline, 2c1de129 (565 m2, 60-94 m from the centre line). The lap had drawn it
as a cream semi with a brown tile roof.

## What is built (each part behind its own switch, all on)

| Part | Switch (`config/course.yaml` scenery) | `false` restores | What |
| --- | --- | --- | --- |
| The house and chapel | `bishopscourt_t112` | The generic warm-stone block with a tower of lap 0.40.16 (the old entry carries `switch: "!bishopscourt_t112"`) | `model: blocks` on the mapped outline (`config/landmarks.yaml` "Bishopscourt, T-112"). The house is in `render_grey_beige` with white sashes (`sash_white`) and crenellated parapets with stone coping: the south-west wing (2 storeys, 7.6 m), the front range (3 storeys, 10.5 m), the tower (14.5 m, the tallest), and a hipped slate back range with stacks. The chapel is in `stone_manx` under steep (50 degree) dark slate: a nave along the house, a gabled transept to the road with a tall two-light traceried lancet, a short transept behind, a canted east end, pointed windows in `sill_stone` surrounds, and five buttresses. The west range is restyled in the same pale grey render under a hipped slate roof (2 storeys) |
| The lawn and its trees | `bishopscourt_grounds_t112` | The generic trees of lap 0.40.16 | Generic trees within 2-34 m of the left edge over 25,228-25,300 are cleared (`type: clear`), so the house is in view over the wall as in the films. Three trees are placed one by one: an oak at 25,222 L, 4.5 m (for the gnarled tree; the scenery has no sweet chestnut), a copper beech at 25,244 L, 4.0 m, and a beech at 25,262 L, 6.0 m (`own_kind: true`) |
| The glen gate piers | `bishopscourt_glen_gate_t112` | No piers, as lap 0.40.16 | `type: gate` at 25,367 R: two cream (`render_cream`) piers 0.6 m square, 1.6 m to the cap's foot, with pyramid caps, 1.4 m apart and 1.6 m beyond the edge, and a black plaque on each road face. New `estate_gate` options (`pipeline/landmark_models.py`): `bellmouth: false` (no curved walls of their own, as they stand in the road's wall line), `gate: false` (no leaves), `finial: false`, `plaque: {look, w, h, z}`. All of them default to the Milntown gate as it was |

ESTIMATED:

- every height, and which part of the outline is the tower;
- the crenellations: published, and the scaffold top is flat in every film since 2023;
- the window counts and sizes;
- the chapel's plan (the films show a gable bay then pointed windows along the side);
- the buttresses, the species, the tree stations (+-6 m), the pier sizes and the plaque.

## Checks (section build 24.9-25.9 km, 19 Dec 2026)

- **RaceSurface unchanged.** `track.obj` and `lod1.obj` are byte-identical to the base.
- **Switches off.** With all three switches off, every file of the section build, including `rf2/`, is byte-identical
  to the base. The one exception is `build_info.yaml`'s `git_dirty` flag.
- **Cost:**
  - section scenery: 366,842 to 363,243 triangles (-3,599). The house adds about 2,200 (BldBack +2,032, Roofs +109,
    Walls +88, 84 of them the piers); the cleared lawn trees take off about 5,800;
  - worst 180-degree view (`draw_budget.csv`, 25-25.9 km): 279,554 to 276,749 triangles, 146 to 147 objects (+1,
    `Walls_001_bld_render`, the piers).
- **Alpha overdraw** (`tools/alpha_cost.py`, three screens):

  | Station (map) | Before | After | Change |
  | --- | --- | --- | --- |
  | 25,193 | 11.56 | 9.92 | -1.63 |
  | 25,238 | 12.09 | 10.42 | -1.67 |
  | 25,273 | 12.63 | 12.01 | -0.62 |

- **Collision.** The house is 35 m beyond the edge, out of reach. The glen piers are solid (`Walls`, collide), 1.6 m
  beyond the right edge, as the real ones are.
- **Sheets** (base, T-112, 2023 onboard, 2022 car film, 2025 360 lap ahead-left, at the same lap station), in
  `work/bishopscourt/sheets/`: `compare_25190.jpg`, `compare_25210.jpg`, `compare_25235.jpg`, `compare_25350.jpg`.

## Left, and why

- **The roadside wall, 25,194-25,313 L, is too tall.** At the 0.9 m eye it hides the lawn. The 360 lap and the 2023
  onboard show a low rubble wall, about 0.8-1.0 m over the footway, with a flat slab coping. The lawn and the knot
  garden are in view over it. This is the edge lane's (`scenery.py`, survey rows).
- **The brown slab at about 25,170-25,200 L** (in the base as well) stands where the films show a timber post-and-rail
  fence on the grass under the trees (2022 1,462 s; 360 lap 1,720-1,722 s). It is the edge lane's.
- **The right side at the glen piers, 25,343-25,386 R,** is drawn as an open gravel forecourt, so the piers stand
  alone. The 2022 film shows a grass strip and a low stone wall with the piers in its line. The yard mouth with the
  lorries comes after them (25,386-25,421 R). This is the edge lane's.
- **The post box** at the wall's start is drawn free-standing on the grass. The 360 lap (1,724 s) shows it set in a pier
  at the head of the wall, at about 25,200 L. This is street furniture: a later objects-lane pass.
- **The box knot garden** on the lawn is not drawn. It is low and hidden by the wall from a car's eye.
- **The scaffolding** of 2023-2025 is not drawn.
- **What would settle the rest:** a photo of the house front without scaffolding (2016-2022), showing the battlements,
  the window rows and the tower's height; and one of the chapel's road side.

## Brief for the edge lane (`scenery.py` and survey rows, not touched here)

- **25,194-25,313 L:** the wall is a low mortared slate-rubble wall, about 0.9 m above the footway, with a flat slab
  coping. Lawn and trees are behind it. Sources: 2022 car film 1,463-1,469 s, 2025 360 lap 1,724-1,730 s. It is now
  drawn about 1.3 m.
- **25,170-25,200 L:** a timber post-and-rail fence on the grass verge (2022 car film 1,462 s, Harrison 426.8 s, 360 lap
  1,720-1,722 s). There is no solid brown slab.
- **25,343-25,386 R:** a 1 m grass strip, then a low stone wall (about 1 m) with the two glen piers in its line at
  25,367. The open gravel apron starts at the yard mouth, 25,386. Source: 2022 car film 1,470.8-1,472.0 s.

## T-117 (20 Dec 2026): the post box and the glen piers, read again

- **The post box, about 25,200 L: left, brief below.** It is drawn from the map point (`placements.csv` post_box
  25,205, 8.1 m left) by `pipeline/scenery.py`'s furniture pass. That is the edge lane's file, not touched here. The
  section render shows it standing on the lawn behind the wall. The films show the capped stone pier at the wall's head
  (360 lap 1,722.5-1,723.4 s, 2022 car film 1,462.5 s, 2023 onboard 522.35 s). At their resolution the box in the pier
  cannot be made out beyond the 360 lap's red patch (1,724 s). ESTIMATED: the box is set in the pier's road face.
- **The stone pier beside the cream glen piers, 25,350 R: already gone.** The current base (lap 0.40.20's code) draws the
  low wall running into the cream piers with no stone pier beside them (section render at 25,350). This matches the
  2022 car film 1,470.5 s and the 2023 onboard 524.9 s. Lap 0.40.17 still had it. No change.

### Brief for the `scenery.py` owner

- Skip the map post box at 25,205 L. Draw a red box set in the road face of the wall-head pier at about 25,194 L, 0.5 m
  up, flush with the stone. Sources: as above.

## T-122 (20 Dec 2026): the post box and the grey rails, done

- **The post box:** `scenery.fences_t122.post_box` (on). The map box at 25,205 L is no longer drawn on the lawn. A capped
  stone pier (0.6 m, the wall's height + 0.3 m) stands at the wall's head, 25,194 L, its road face flush with the wall's,
  and a red wall box is set in that face 0.5 m up. ESTIMATED as T-117 said: only a red patch is seen in the films.
- **The post-and-rail, 25,090-25,200 L:** `scenery.fences_t122.rail_grey` (on) draws it in the atlas grey `ballast` in place
  of orange-brown `pole_wood` (SEEN car film 1,460.3-1,461.3 s, 2023 onboard 521.4-521.9 s: weathered grey rails). It still
  reads as flat colour; a grained grey-timber look is for the objects or platform lane. `docs/fences.md`.

