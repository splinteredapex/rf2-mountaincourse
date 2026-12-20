# The Raven, Ballaugh Bridge (station about 27,530 R)

Written 15 Dec 2026 (landmarks review A, Opus). This is an independent review, research and remodel of the pub
the riders land beside after the Ballaugh Bridge jump.

**Words:**
- **SEEN:** in a film frame, a map footprint or a file of the build.
- **ESTIMATED:** judgement.

**Before:** build 0.30.0, `config/landmarks.yaml` "The Raven, Ballaugh" (`model: inn`).
**After:** the same entry's `remodel:` block, `model: blocks` (`pipeline/landmark_pubs.py`).
**Switch:** `remodel: {enabled: false}` gives the 0.30 model back.

## Sources

- **Films (primary):**
  - The 2023 onboard (`work/video_2023/tt2023_raw.mp4`), frames at 563.8, 564.5, 564.6, 565.2, 565.72 and 566.1 s
    (the bridge to the pub's front).
  - The 2025 Harrison onboard (`work/video_harrison/harrison_raw.mp4`), 460.1-461.7 s. The camera is low behind the
    screen, so it is only good for the shapes.
- **Map:** OpenStreetMap through Overture (ODbL), footprint `54b8559b`, 235 m2.
- **Photographs already in the notes:** these were read for shape, size and colour only. None is kept or committed.
  - Geograph 4615419 (6 Aug 2015) and 6279988 (27 Sep 2019), CC BY-SA 2.0.
  - CAMRA WhatPub (19 Jan 2021).
- **Web (text):**
  - CAMRA WhatPub "Raven, Ballaugh" (https://camra.org.uk/pubs/raven-ballaugh-175982): a village-centre pub on the
    course at Ballaugh Bridge, and an Okell's house (its house beer Raven's Claw).
  - Okell's (https://okells.co.uk/pub/the-raven/): Ballaugh Bridge, IM7 5EG.
  - No text record of the building's date was found. "Formerly the Ballaugh Railway Hotel" is from the earlier notes
    and is not confirmed here.

## What the films show (SEEN, 2023 onboard)

- **The west wall, 564.6-565.7 s.** This is the wall the riders face as they land.
  - It is pale grey-white roughcast, two storeys, with a black plinth.
  - Its top is **flat**: a parapet, not a gable.
  - **Two tall rendered stacks** stand on it:
    - one about 2.5 m from the road corner;
    - one about 7 m from it, the taller of the two.
  - The parapet steps down at the back, where a **lower range with a grey slate roof** continues behind (565.2 s).
  - **THE over RAVEN** is in black serif capitals near the road corner, at first-floor height and above.
  - **Two white first-floor sashes** sit beyond the lettering.
  - A small black notice board is at ground level towards the back.
  - A lamp bracket and a camera sit on the corner.
- **The front (north, along the road), 566.1 s:**
  - pale grey roughcast;
  - white two-over-two sashes, a black plinth, planters, and a door with notice boards;
  - a moulded band under the parapet.
- **Race week:** Metzeler banners on the barrier at the pub's foot, and spectators behind yellow barriers. The boards
  follow the project's house-brand rule (`docs/landmarks-top20-decisions.md`) and are not changed here.
- **Colour:** the sunlit west wall reads 220-232, 213-225, 206-219 (earlier notes). This is `render_grey_white`, kept.

## Faults in 0.30.0 (renders 27,420, 27,480, 27,520)

1. **No chimney stacks show.** The `inn` model puts its stacks on a hidden ridge behind the parapet. The film's two
   tall stacks on the west wall, the Raven's silhouette from the bridge, are missing.
2. **The west wall is blank.** `blank_bearing_deg: [276]` removed every window from it, but the film shows two
   first-floor sashes.
3. **THE / RAVEN is thin 5 x 7 block lettering**, not serif capitals.
4. **The wall reads as one tall box.** The parapet and the cornice are drawn all round a single 235 m2 footprint, so
   the back range (lower, under slate) is drawn at full height. From the bridge the pub is a big plain slab
   (render 27,520: a featureless wall filling the right of the frame).
5. **No porch.** The notes give a flat-roofed porch with a black door; none was modelled.

## Remodel (`model: blocks`, ON)

**Frame:** u runs along the road from the bridge end; v runs back from the road. In the map footprint:
- the front block is u 0-14.7, v 0-9.4;
- the back range is u 5.5-14.1, v 9.4-20.8;
- a small east part is u 14.7-16.3, v 5.6-10.8.

**The front block:**
- Eaves 6.3 m, a 0.8 m parapet with coping all round, and a 9-degree roof hidden behind it.
- A moulded band at 5.95 m on the front and the west wall.
- The front: five first-floor sashes, four ground-floor sashes, and THE RAVEN (`raven_front`) between the floors.
- The west wall: two first-floor sashes at v 4.0 and 5.9, and THE / RAVEN (`raven_west`, serif capitals in our own
  drawing) near the road corner. The notice board is a dark box.
- Stacks:
  - two on the west wall (v 2.4 and 6.8, tops 8.7 and 9.0 m);
  - one on the east wall.
- The porch: a box 2.2 x 1.2 x 2.9 m with a black door and a black flat-roof fascia, at u 10.2.
- **The back range:** eaves 4.3 m under a 32-degree slate roof, its long slope seen from the bridge.
- **The east part:** grey pebbledash, flat, 2.8 m.

**Lettering:** `config/branding.yaml` `raven_west` and `raven_front`, Palatino Bold, black. The panels are rendered by
`pipeline/branding.py` into `assets/branding/panels/` (committed); the build packs them into the `bld_brand` atlas.

**ESTIMATED:**
- every height;
- the front's window columns and the porch's place: the front is behind barriers, boards and crowd in both films;
- the lettering's face and size;
- the east part's look.

## Cost

Measured 15 Dec with section builds of the same code with the remodel on and off (`remodel.enabled`), `tools/view_budget.py <section> --step 25` (triangles as it counts them, 180-degree views every 25 m):

| | off (today) | on (remodel) |
|---|---|---|
| section lmA_raven (map 27,150-27,850), whole build | 368 objects, 476,295 triangles | 368 objects, 476,185 |
| of which Buildings / Roofs | 6,266 / 4,593 | 6,172 / 4,577 |
| worst view (27,350) | 275 objects, 420,333 triangles | 275, 420,235 |

The remodel is cost-neutral (110 triangles fewer, no new objects).

The lettering adds 2 panel(s) to the bld_brand atlas (assets/branding/panels/, drawn by pipeline/branding.py from config/branding.yaml); the texture step's brand atlas packs them on the next full `textures.py` run, no new material or texture file. Renders (not committed, Windows scratch folder `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksA`): before `before/r_27420.png, r_27480.png, r_27520.png`, after `final/raven_27503.png, raven_27523.png`, film crops `film/`.
