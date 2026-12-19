# Sulby Glen Hotel, Sulby crossroads (station about 30,890-30,920 L)

Written 15 Dec 2026 (landmarks review A, Opus). This is an independent review, research and remodel.

**Words:**
- **SEEN:** in a film frame, a map footprint or a build file.
- **ESTIMATED:** judgement.

**Before:** build 0.30.0, `config/landmarks.yaml` "Sulby Glen Hotel" (`model: inn`).
**After:** its `remodel:` block, `model: blocks`.
**Switch:** `remodel: {enabled: false}` gives the 0.30 model back.

## The station

**The brief gave about 31,000-31,200. The hotel is at 30,890-30,920 (lap stations):**
- 0.30.0's `landmarks.csv` places the footprint's centroid at 30,912, 12.5 m left of the centre line.
- The 2023 onboard passes the hotel at 625.78-626.05 s, which the film alignment puts at about 30,885-30,915.
- The crossroads (the STOP line, the church spire ahead) is at 626.37 s, about 30,930.
- Sulby Methodist Church on the right is at 30,963.
- St Stephen's (the spire) is on the left at 31,166.
- So 31,000-31,200 is the stretch past the crossroads, not the hotel.

## Sources

- **Films (primary):** the 2023 onboard, cut by film time: 625.2, 625.4, 625.55, 625.7, 625.78, 625.85, 625.92, 626.0,
  626.05, 626.15 and 626.37 s. The 2025 Harrison onboard at 511.6-512.1 s was looked at; it is too low and blurred at
  speed for detail.
- **Map:** Overture/OSM footprint `a6b4fccb`, 333 m2. Its front is 28.8 m along the road, facing 161 degrees.
- **Photographs already in the notes:** for shape and colour only.
  - Geograph 4876983, "On Sulby Straight", Neil Theasby, 23 Mar 2016, CC BY-SA 2.0. Its page text only calls the hotel
    "imposing".
  - A Rightmove sale listing (171782375).
  - iomtoday (5 Feb 2026).
- **Web (text):**
  - iomtoday, "Hotel and pub for sale is unique opportunity on famous TT course" (7 Mar 2024,
    https://www.iomtoday.co.im/property/hotel-and-pub-for-sale-is-unique-opportunity-on-famous-tt-course-669992):
    - "thought to date back to the 1800s";
    - 11 en-suite rooms and an owner's flat on the second floor, so three storeys;
    - a customer car park, a separate beer-cellar outbuilding, and a licensed marquee.
  - Waymarking (https://www.waymarking.com/waymarks/WM10BE7_Sulby_Glen_Hotel_Sulby_Isle_of_Man): dates from 1806, a
    base for fishing on the Sulby River, three floors.

## What the film shows (SEEN, 2023 onboard)

**The order along the left of the road, 625.2-626.37 s:**
1. a pink house set back;
2. a white two-storey house;
3. a white house with canted bays up two floors;
4. a dark Manx-slate stone building with a yellow banner;
5. the hotel;
6. a white two-storey cottage with a small gabled porch and roof lights;
7. the crossroads.

**The hotel is two blocks of three storeys.**

- **The west block, 625.7-625.92 s:**
  - Walls: a warm putty-grey stucco, in shade 165-180, 157-176, 144-165, against the east block's 221, 220, 215 in
    the same light.
  - **Heavy dark grey-brown moulded cornices** at first-floor level, at second-floor level and at the eaves. They read
    about 57, 56, 51 in shade.
  - **A frieze of dark oval cartouches** between the window heads under each cornice.
  - Big single-pane first-floor windows.
  - Ground floor: large plate-glass windows in dark frames.
  - **A portico of two round cream columns** with dark capitals, carrying a balcony with a black iron railing.
  - A tall stack on the roof.
- **The east block, 625.92-626.05 s:**
  - White.
  - **Two canted bays rising through the eaves under steep gables**, with round attic lights in the gables.
  - Urns on the bays at first-floor level.
  - Sashes.
  - Thin dark bands.
- **In front:** a pavement with picnic tables, black railings at the kerb, a parasol, and a dense standing crowd in
  race week.
- **No timber veranda in 2023.** The old model's veranda (3-36 % of the front) came from older photographs.

## Faults in 0.30.0 (renders 30,800, 30,870, 30,910)

1. **One colour for both blocks, and the wrong one:** `render_cream`, which reads yellow. The film has a putty west
   block and a white east block.
2. **The "bands" are `timber_dark`.** In the render they read as brown timber cladding, and the ground floor reads as a
   wall of dark wood boards (render 30,910). The film's dressings are dark grey moulded stucco cornices that stand proud.
3. **A timber veranda that is not there** in the 2023 film.
4. **No cartouche frieze**, no plate-glass ground floor, and the portico is a small white Georgian porch, not columns
   with a railed balcony.
5. **Small white sashes everywhere.** The west block has big single panes.
6. **The roof and stacks are generic.** The `inn` stacks sit at the footprint's ridge ends.

## Remodel (`model: blocks`, ON)

**Frame:** u runs from the west end along the front; v runs back.

**The west block** (u 0-14.5, v 0-8.6):
- `render_putty` (new family-only look, `pipeline/styles.py`), eaves 9.0 m, a hipped slate roof.
- Cornices at 3.05, 6.0 and 8.6 m standing 0.28-0.4 m proud, `render_dark_grey`.
- Oval cartouches at 5.55 and 8.35 m.
- Ground floor: plate-glass windows (shop-front glazing in dark frames) at u 1.9, 5.0 and 12.5, and the door at 9.2.
- First floor: four large windows; second floor: five.
- The portico at u 9.2: two round columns, dark capitals, an entablature, and a black iron balcony rail on top.
- SULBY GLEN HOTEL on the fascia band (`sulby_name`).
- Two stacks.

**The east block** (u 14.5-28.8, v 0-7.5):
- White, eaves 9.0 m, a gabled slate roof.
- Two canted bays (`landmark_models.canted_tower`) at u 17.6 and 24.4: three storeys, gables 0.4 m over the eaves at
  48 degrees.
- Urns on the bays at first-floor level.
- Windows between and beyond the bays, a door at u 27.4.
- Two stacks.

**The back ranges:** a putty two-storey range under slate (u 2.9-21.6, v 8.6-12.8), and a flat single-storey part.

**Three picnic benches** in front of the west block.

**ESTIMATED:**
- where the west block ends;
- every height;
- the spacing of windows and cartouches;
- the portico's size;
- the stacks;
- the name's place and face (not legible in the film).

## Cost

Measured 15 Dec with section builds of the same code with the remodel on and off (`remodel.enabled`), `tools/view_budget.py <section> --step 25` (triangles as it counts them, 180-degree views every 25 m):

| | off (today) | on (remodel) |
|---|---|---|
| section lmA_sulby (map 30,550-31,250), whole build | 331 objects, 519,785 triangles | 332 objects, 520,027 |
| of which Buildings / Roofs / RaceDay (benches) | 4,507 / 2,338 / 6,658 | 4,520 / 2,429 / 6,796 |
| worst view (30,675) | 230 objects, 439,408 triangles | 231, 439,662 |

The remodel costs 242 triangles and one object (the benches); negligible against the 1.5 M budget.

The lettering adds 1 panel(s) to the bld_brand atlas (assets/branding/panels/, drawn by pipeline/branding.py from config/branding.yaml); the texture step's brand atlas packs them on the next full `textures.py` run, no new material or texture file. Renders (not committed, Windows scratch folder `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksA`): before `before/r_30800.png, r_30870.png, r_30910.png`, after `final/sulby_30873.png, sulby_30903.png`, film crops `film/`.
