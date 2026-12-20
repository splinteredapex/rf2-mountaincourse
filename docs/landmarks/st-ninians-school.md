# St Ninian's High School, Bray Hill (about 424-519 m, left)

T-044, 19 Dec 2026. Chris, after 0.36.0: "St Ninian's school building needs making more realistic." Switch:
`scenery.st_ninians_r2` in `config/course.yaml`. False gives 0.40.3 (one three-storey buff box of small windows with a
flat roof, the `inn` model).

Words: **SEEN** = in a film frame; **ESTIMATED** = a rule or a guess.

## Where

On the left at the St Ninian's crossroads (signals 404 m), the first big building of every lap. One map outline of
6,142 m2: its road front 61 m long from 458 to 519 m, about 3.4 m behind the road edge; its face to the crossroads
43 m long, running back from 444 m at the road to 424 m, 46 m off the centre line; courtyard ranges behind.

## What the films show

- SEEN, 2022 car film 39.8-49.1 s (pre-TT, overcast; full-size frames): **two tall storeys**, not three, of big white
  multi-pane windows in regular bays, brown brick with paler quoin strips, **blue downpipes** between the bays and a
  **blue fascia** under a **hipped slate roof** (42.7 s from the crossroads); at the end (49.1 s) a cream flat-roofed
  two-storey block with a glazed stair bay.
- SEEN, 2023 onboard 21.8 s: on the face to the crossroads a **curved (segmental) gable** rises over the entrance,
  stone-edged, a door in a stone surround and a three-light window over it, the hipped roofs either side; 22.5 s the
  road front, two storeys of tall windows (ground floor sill about 1.2 m), brick piers between the window pairs, blue
  downpipes; the boundary a dark coursed-slate wall with a coping, square slate piers and blue railings on it.
  Wall sampled in shade 86, 75, 73 and 99, 88, 83 (ratio about 1 : 0.88 : 0.84).
- Harrison 2025 (24.9-26.2 s) corroborates the front. 2012 photo (Geograph, CC BY-SA 2.0, reference only): red brick,
  tall white windows behind railings; where it differs from the films, the films win.

## What was built (`config/landmarks.yaml`, "St Ninian's High School (left, T-044)")

`model: outline` (`pipeline/landmark_fronts.py`) on the map outline, so the walls follow the footprint, the face to the
crossroads included:

- eave 8.0 m, `brick_school` walls (its ratio 1 : 0.86 : 0.80 is the films' sampled brick), a dark brick plinth;
- the two faces a driver sees (road front and crossroads face, `front_near`) in 4.0 m bays: ground floor windows
  2.3 x 2.5 m at 1.2 m, upper 2.3 x 2.35 m at 4.75 m, white frames, `casement_white`;
- blue (`sign_blue`) downpipes between the bays (new `strips` option of the outline model) and a blue fascia band;
- the hipped slate roof as a 3.5 m slope rising 2.4 m all round (`mansard`, slate top);
- the entrance bay on the crossroads face: 9 m wide, 0.8 m proud, a low gable (pitch 18) coped in stone over a stone
  band, a round-headed window and a door in stone.

The boundary (slate wall, piers, blue railings) is the edge survey's own and is unchanged.

ESTIMATED: heights, window sizes and the bay, the roof's slope, the gable drawn as a low pediment (the real one is a
curve), its width; the brick colour by ratio (it reads mauve in the offline render with the 0.40.1 textures, tan in
the 2023 sun).

## Not built (left over)

- The cream flat-roofed two-storey block past the brick range (about 505-540 m): not in the map outline.
- The paler brick quoin strips and the brick piers between window pairs; the stepped parapet tops at the bay breaks.
- The school's name: no film shows it legibly.

## Check in the game

From the start straight past the crossroads: the long two-storey brick school of big white windows with blue
downpipes and fascia under a slate roof, the entrance gable facing the crossroads, not a three-storey box of small
windows.

## Cost

Section n044a (0.0-0.9 km), switch off against on, `tools/view_budget.py --step 25`: 392,475 -> 389,585 triangles for
the section (-2,890: the outline is cheaper than the `inn` box's three rows of 15 bays all round); worst view
354,437 -> 351,547; objects median 182 -> 183, max 215 unchanged. No new texture or look.
Switch off gives the same `scenery.obj`, `buildings.csv`, `landmarks.csv` and `objects.csv` as before the change.

Sheet (private): `work/st_ninians_t044/sheet_t044.jpg`.
