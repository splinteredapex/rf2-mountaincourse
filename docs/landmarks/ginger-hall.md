# Ginger Hall, Sulby (station about 32,490-32,520 R)

Written 15 Dec 2026 (landmarks review A, Opus). This is an independent review, research and remodel of the hotel on
the outside of the left-hander, and of the white wing before it.

**Words:**
- **SEEN:** in a film frame, a map footprint or a build file.
- **ESTIMATED:** judgement.

**Before:** build 0.30.0, the entries "Ginger Hall" (`model: inn`) and "Ginger Hall, stone wing before the hotel
(right)" (a style: one-storey stone, flat roof).
**After:** each entry's `remodel:` block (`model: blocks`).
**Switch:** `enabled: false` on either `remodel:` gives that part's 0.30 model back.

## Sources

- **Films (primary):** the 2023 onboard by film time:
  - 654.45, 655.43, 655.6 and 656.2 s (the approach);
  - 656.57, 656.6, 656.75 and 656.9 s (abreast of the wing);
  - 657.05, 657.2 and 657.5 s (the front and the canted corner).
  The 2025 Harrison onboard at 536.2-538.2 s (shapes only).
- **Map:** Overture/OSM footprints:
  - the hotel, `d177fb68`, 295 m2;
  - the wing, `a9551a17`, 22.4 x 6.4 m, its short end at the road.
- **Photographs already in the notes:** for shape and colour only.
  - Chris's landmark photo set (8 Dec 2026).
  - CAMRA; gef.im (29 Nov 2023); Wikimedia Commons (15 Feb 2015).
- **Web (text):**
  - Wikipedia, "Ginger Hall" (https://en.wikipedia.org/wiki/Ginger_Hall): the hotel at the corner on the course.
  - CAMRA WhatPub "Ginger Hall, Sulby" (https://camra.org.uk/pubs/ginger-hall-sulby-175761).
  - Manx Scenes (https://manxscenes.com/?p=3558).
  - iomtoday, "Cheers to change at the Ginger Hall" (https://www.iomtoday.co.im/news/cheers-to-change-at-the-ginger-hall-633204).
  - Together these say:
    - the first building (1790s, the "Scottish Tavern") was lost to fire in 1888 and rebuilt;
    - the name comes from the ginger beer once brewed there;
    - it was recognisable by its old colour (pink/peach) and has been repainted white.
  - The dates conflict between sources (Wikipedia says mid-19th century). They do not change the model.

## What the film shows (SEEN, 2023 onboard)

- **On the approach (655.6-656.6 s):**
  - The hotel's **gable faces the approaching riders**: tall and white, with two small attic lights near the apex.
  - In front of it and lower, a white range with a grey roof.
  - A dark Manx-stone building with a slate roof behind that.
  - Race-week scaffold staging with spectators, and a Carole Nash banner along the kerb.
- **Abreast of the wing (656.75 s):** the wing's white face towards the road carries **"Ginger Hall" in blackletter
  over RESTAURANT in Roman capitals**, flat-topped. Between it and the hotel, TAKE-AWAY in dark capitals on a white
  wall facing the riders.
- **The front along the road (656.9-657.05 s):**
  - A recessed range, then a range stepped forward whose far corner is **canted**.
  - Round-headed ground-floor windows and door under **black hood moulds**.
  - A black string course at first-floor level.
  - **Black heads over the first-floor windows**.
  - "Ginger Hall" on the forward range and **"Hotel" on the canted corner**, in black blackletter.
  - A black plinth.
  - **One very tall white stack** at the far end.
- **The map** confirms the plan:
  - the recessed range runs u 0-9.8 at v 2.8;
  - the forward range runs u 9.8-16.5 at v 0;
  - the far corner is cut over u 14-16.2, v 0-1.3: the cant.

## Faults in 0.30.0 (renders 32,420, 32,470, 32,510)

1. **A plain white hipped box** with a black band.
   - No gable to the approach (the film's first view of the hotel).
   - No step in the front, no canted corner.
   - A uniform row of small first-floor windows.
2. **The name is small**, on one face. The film has "Ginger Hall" on the front and "Hotel" on the cant.
3. **The wing before it is dark stone with a flat felt roof, right up to the road** (render 32,470: a stone slab under
   spectators). The film's road end of the wing is white with the RESTAURANT lettering; the stone is behind.
4. **No black heads over the first-floor windows.**
5. **The stack is at the ridge's end**, not at the far, canted end.

## Remodel (`model: blocks`, ON)

**The hotel** (u along the road from the corner reached first, v back):
- **The recessed range** (u 0-9.8, v 2.8-10.5):
  - Eaves 6.5 m, a slate gable roof whose gable faces the approach, with two attic lights and windows on both floors.
  - Round-headed windows and an arched door under black hoods (`arch_head`).
  - The black string course at 3.25 m.
  - First-floor windows with black heads (`eyebrow`).
  - TAKE-AWAY (`gh_takeaway`) on the gable wall at ground level.
- **The forward range** (u 9.8-16.5, v 0-10.5):
  - The far front corner canted 1.6 m.
  - A hipped slate roof, as the photographs show.
  - Round-headed windows under black hoods.
  - "Ginger Hall" (`gh_front`) on the front and "Hotel" (`gh_hotel`) on the cant, between the floors.
  - An arched door on the cant.
  - The tall stack (top 12.0 m) at the far end.
- **The back range** (v 10.5-20.9): eaves 5.8 m, a slate gable roof, windows on its end walls.

**The wing:**
- The road end (6 m deep): white, flat-topped behind a 0.45 m parapet, with "Ginger Hall" over RESTAURANT
  (`gh_restaurant`) and a door.
- The rest: Manx stone under a slate gable roof.
- It is kept low (eaves 3.5-3.6 m), so the hotel's gable stays in view over it, as in the film.

**Lettering:** UnifrakturMaguntia (SIL OFL; `assets/branding/SOURCES.md`) for the blackletter, Palatino for
RESTAURANT, Arial Bold for TAKE-AWAY. All are drawn by `pipeline/branding.py` (see `config/branding.yaml`).

**ESTIMATED:**
- the heights;
- the roofs: a gable to the approach, as the film shows; hipped over the cant, as the photographs show;
- the spacing of windows and arches;
- the stack's height;
- the TAKE-AWAY sign's place;
- where the wing's render gives way to stone.

## Cost

Measured 15 Dec with section builds of the same code with the remodel on and off (`remodel.enabled`), `tools/view_budget.py <section> --step 25` (triangles as it counts them, 180-degree views every 25 m):

| | off (today) | on (remodel) |
|---|---|---|
| section lmA_ginger (map 32,150-32,850), whole build | 371 objects, 609,566 triangles | 371 objects, 609,391 |
| of which Buildings / Roofs / RaceDay | 5,835 / 2,838 / 7,626 | 5,793 / 2,797 / 7,534 |
| worst view (32,225) | 274 objects, 576,182 triangles | 274, 576,007 |

The remodel (hotel and wing) is cost-neutral (175 triangles fewer, no new objects).

The lettering adds 4 panel(s) to the bld_brand atlas (assets/branding/panels/, drawn by pipeline/branding.py from config/branding.yaml); the texture step's brand atlas packs them on the next full `textures.py` run, no new material or texture file. Renders (not committed, Windows scratch folder `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksA`): before `before/r_32420.png, r_32470.png, r_32510.png`, after `final/ginger_32423.png, ginger_32503.png`, film crops `film/`.
