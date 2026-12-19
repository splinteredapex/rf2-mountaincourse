# Creg-ny-Baa (station about 55,420-55,460 L)

Written 15 Dec 2026 (landmarks review A, Opus). This is an independent review, research and corrections to the 13 Dec
rebuild (`model: wings`), which was already close.

**Words:**
- **SEEN:** in a film frame, a map footprint or a build file.
- **ESTIMATED:** judgement.

**Before:** build 0.30.0, `config/landmarks.yaml` "Creg-ny-Baa" (`model: wings`).
**After:** its `remodel:` block, `model: blocks` with `base: wings`: the same wings, corrected, plus the parts the
wings cannot draw.
**Switch:** `remodel: {enabled: false}` gives the 0.30 model back.

## Sources

- **Films (primary):**
  - The 2023 onboard: 1140.9, 1142.4, 1143.7, 1144.2, 1145.05, 1145.6, 1146.3 and 1147.8 s.
  - The 2025 Harrison onboard: 942.5-944.4 s, wet and in a different sun, shapes only.
- **Map:** Overture/OSM `cab9be55`, 319 m2, front 22.2 m facing west.
- **Photographs already in the notes:** for shape and colour only.
  - Geograph 4876288 (23 Mar 2016) and 5770934 (14 Apr 2018).
  - Commons "IOM Creg-ny-Baa pub" (17 Jun 2007) and "Creg Ny Baa IMG 0071" (18 Apr 2015).
  - CAMRA (23 Jun 2020).
- **Web (text):**
  - CAMRA WhatPub "Creg-ny-Baa, Onchan" (https://camra.org.uk/pubs/creg-ny-baa-onchan-176062): earlier names Eating
    House and Keppel Gate Hotel; a former Castletown Brewery house.
  - gef.im, "Landmark Manx pub owners celebrate 18 years in charge"
    (https://gef.im/news/community/landmark-manx-pub-owners-celebrate-18-years-in-charge-52285/): established in 1885
    as the Keppel Gate Inn / Keppel Hotel; under the same owners since January 2007.
  - Visit Isle of Man, "The Famous Creg-ny-Baa" (https://www.visitisleofman.com/food-and-drink/the-famous-creg-ny-baa-p1338801).

## What the film shows (SEEN, 2023 onboard)

- **The three-part front:**
  - the uphill gabled wing, with CREG-NY-BAA over THE RESTAURANT;
  - the lower middle range;
  - the downhill wing's raised coped gable, with CREG-NY-BAA over THE DINING ROOM and a three-pot stack on its apex.
  These are as the 13 Dec rebuild drew them. The film confirms the layout and order (stand, race box, pub).
- **Colour:** a **warm off-white**.
  - The sunlit uphill gable reads 238, 232, 220 and 253, 251, 238 (1145.05 s): B/R 0.92-0.94, G/R 0.97-0.99.
  - `render_cream` (0.91, 0.88, 0.79; B/R 0.87) reads as yellow in the renders, beside a white house.
- **The uphill stack** stands at the gable's **uphill corner**, its top above the apex (1145.05 s, left edge).
- **The ground-floor bay** under the uphill gable spans about three quarters of the gable's width. It carries the
  white-balustraded balcony, where people stand in race week.
- **The downhill coped gable** has **stone kneelers** (shoulders) at its feet.
- **In race week:**
  - Monster Energy banners along the loggia balustrade, with people on the loggia roof;
  - the barrier boards;
  - big Monster boards on the bank opposite.
  The boards follow the house-brand rule (Chris, 14 Dec card) and are not changed here.

## Faults in 0.30.0 (renders 55,300, 55,380, 55,430)

1. **The walls read yellow-cream** (`render_cream`); the film is a warm off-white.
2. **The uphill stack** is set 2 m back and 0.6 m below the ridge. In the film it stands at the corner, above the apex.
3. **The bay is narrow:** 3.8 m of a 6.7 m gable, against about 5 m in the film.
4. **No kneelers** on the downhill gable.
5. **Placing (not changed):** at the film's station labels the pub stands about 30-50 m further on than in the build.
   The footprint is the map's, so the film's alignment is taken to lag here, as landmarks-top20 found (20-30 m). It is
   noted for the alignment work, not moved.

## Remodel (`base: wings` + corrections, ON)

- The walls and the back range are `render_warm_white` (0.93, 0.91, 0.85): a new family-only look in
  `pipeline/styles.py`, under the render family's brightest look per channel.
- The uphill stack moves to 0.06 of the wing, 1.2 m back, its top 0.5 m above the ridge.
- The bay is 5.0 x 1.8 m (was 3.8 x 1.5).
- Kneelers: stone boxes 0.55 x 0.6 x 0.5 m at the feet of the downhill gable.
- Everything else is as the 13 Dec rebuild drew it: the lettering images, the loggia, the benches.

**ESTIMATED:**
- the off-white's albedo (from the film's sunlit samples; the offline render grades saturation x1.5);
- the stack's place and height;
- the bay's width;
- the kneelers' size.

## Cost

Measured 15 Dec with section builds of the same code with the remodel on and off (`remodel.enabled`), `tools/view_budget.py <section> --step 25` (triangles as it counts them, 180-degree views every 25 m):

| | off (today) | on (remodel) |
|---|---|---|
| section lmA_creg (map 55,050-55,750), whole build | 338 objects, 382,983 triangles | 338 objects, 383,037 |
| of which BldBack / Roofs | 1,500 / 373 | 1,544 / 383 |
| worst view (55,075) | 237 objects, 328,024 triangles | 237, 328,078 |

The remodel costs 54 triangles and no objects.

No new texture or panel. Renders (not committed, Windows scratch folder `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksA`): before `before/r_55300.png, r_55380.png, r_55430.png`, after `final/creg_55383.png, creg_55433.png`, film crops `film/`.

## T-085: the pub's front, the Back Road and the buildings before it (19 Dec 2026)

Chris, drive of 0.39.1 (18 Dec): "Reviews stone walls in front of Creg My Baa, the creg ny baa backroad junction and the
other building showing in the left hand side just before the creg". Three parts, one switch each in `config/course.yaml`
`scenery` (default on; false restores 0.39.1 exactly: the section's `scenery.obj` and `track.obj` with all three off are
byte-identical to the build without them). The Back Road junction, the films' stations here and the checks:
`docs/junctions/creg-ny-baa-back-road.md`.

1. **`creg_pub_front`: the forecourt open.** OSM walls 908204540 and 908204541 lie on the planter line 12-17 m in front
   of the pub and were drawn as dark rubble walls. SEEN 2022 car film 3,003.9-3,006.5 s: timber planters with "The Creg"
   boards and black benches on open tarmac, no wall. Now: the two walls not drawn (`mapped_barriers_as`, whose entries
   now take a `switch`; `pipeline/scenery.py`), the survey's bank off the forecourt (`survey_edge_fixes` 55,428-55,453 L),
   and the forecourt as ground tarmac (`config/landmarks.yaml` "Creg-ny-Baa, forecourt", lap 55,429-55,461, 0-14 m).
   ESTIMATED: the forecourt's extent. Not modelled: the planters, boards and benches.
2. **`creg_back_road_layout`: the B12 as a junction layout** (`data/junction_layouts.yaml`): the wide mouth, the
   apron, the low curved rubble wall on the north corner, the stop line and the centre line.
3. **`creg_race_box_stand`: the buildings on the left before the Creg.** What Chris saw as "the other building" was a
   white rule house on the stepped stand's footprint (`7b847b3f`, 104 m2) and the race box drawn as a pale cabin 7 m from
   the edge. SEEN 2022 car film 3,001.5-3,004.4 s: the race box is a two-storey building on the B12's corner (footprint
   `83273117`), brown-grey render with wide upper windows, a teal-green fascia and green rails round a roof deck; before
   it a long low stepped stand with a rail along the top; the pub's back range under grey slate. Now: "Creg-ny-Baa race
   box" (blocks: body 5.2 m to the eaves, upper shop windows, green fascia and slatted parapet, a lower gabled back),
   "Creg-ny-Baa stepped stand" (five steps 0.6-2.4 m and a steel rail), "Creg-ny-Baa back range" (white render, slate);
   the old cabin "Race box, Creg-ny-Baa" carries `switch: "!creg_race_box_stand"`. ESTIMATED: heights, step depth,
   colours (from the film's sunlit samples against the pub's wall).

Cost (section `cnb085`, 54.9-55.8 km, `tools/view_budget.py --step 25`): the worst 180-degree view goes from 168 objects
and 160,861 triangles to 165 and 159,761; the section from 230 objects and 223,736 triangles to 226 and 221,180. No new
texture. Sheets (film | before | after): `work/creg_ny_baa_t085/` (private).
