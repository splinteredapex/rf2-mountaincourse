# Ramsey Grammar School, Lezayre Road (about 37,675-37,790 m, right)

T-086, 19 Dec 2026. Chris, after driving 0.39.1 (18 Dec): "Ramsey school is underdeveloped". Switch:
`scenery.ramsey_school_r2` in `config/course.yaml`. False gives the rule's buildings of 0.39.1 (the hall as a white
bungalow, the school as one blank flat-roofed buff box).

Words: **SEEN** = in a film frame; **ESTIMATED** = a rule or a guess.

## Where

On the right after Schoolhouse Corner (37,656 m). Two map outlines: the old hall (155 m2, 20 m from the edge, at
37,683 m) and the school (2,812 m2, about 77 x 65 m round a courtyard, its 63 m front about 26 m from the edge).

## What Chris saw

His stills `c026_020`-`c026_021` (lap 37,692-37,768 m, private): a tall blank pale slab with a flat top behind the
hedge and the race-week sheeting, no windows, no roof.

## What the films show

2022 car film 2135.9-2141.7 s (full-size frames, lap 37,680-37,770 m), corroborated by the 2023 onboard (762-764 s):

- behind a low dark brick wall (blue race-week sheeting on it) and lawn, first the **old hall**: a tall single storey
  in dark mauve-brown brick under a big hipped slate roof, four tall round-headed windows with white glazing bars to
  the road, a stone band at the eaves, a lunette in its far end; tall brick gate piers with ball finials before it;
- then the **long range**: two storeys in brown brick, the ground floor under a projecting brown pent roof that wraps
  it, the upper floor a band of windows with pale panels under a low hipped brown roof; a flagpole before it; a second
  pair of gate piers at about 37,775 m.

## What was built (`config/landmarks.yaml`)

- The hall as blocks: eaves 5.4 m, hipped slate roof, four round-headed windows (`kind: arched`) under stone hoods to
  the road and three on the end the riders reach first, the stone band, a light in the far end.
- The long range as blocks on the school's outline: the ground floor (eaves 3.3 m) under a hipped brown roof with a
  1.2 m overhang standing for the pent roof, the upper floor set in 2.6 m with a band of 20 windows at a 3.2 m rhythm
  and a pale band under them, a low hipped brown roof; the wings and back range from the map outline (not seen).

ESTIMATED: heights, window counts and rhythm, the brick (`chimney_brick`, a brown brick, for the film's mauve-brown:
sampled 0.53/0.47/0.47 under the overcast), the wings. Not built: the gate piers and their ball finials, the
flagpole, the low dark brick wall (the edge survey's own wall stays).

## Check in the game

After Schoolhouse Corner on the right: the dark brick hall with its tall round-headed windows and big slate roof,
then the long two-storey range with its pent roof and window band, no blank slab.

## Cost

Section b086b (37.45-38.45 km, with the filling station), switch off against on, `tools/view_budget.py` at 25 m:
421,728 -> 423,104 triangles for the section (+1,376, both Ramsey switches), the worst view (37,675 m, the school)
376,250 -> 377,626; objects unchanged (331; 256 per view at most). No new texture.

Sheet (private): `work/buildings_r2_t086/school/sheet_school.jpg`.

## Round 3 (T-094, 19 Dec 2026)

From review-v0.40.0 point 21: the long range was "a bright, even red-brick block more prominent than the film's low
brown-buff range", and the corner had a white rubble wall where the film shows a dark pier and a hedge. Switch:
`scenery.ramsey_school_r3` (needs `ramsey_school_r2`). False gives 0.40.1.

**What the film shows** (2022 car film 2139.8 s, full-size frame; 2135.9 s for the corner; 2133.3-2134.6 s at lap 37,640):

- SEEN: the front of the range is one tall storey of high windows in white frames over pale panels, between brick piers,
  under the projecting pent roof; the upper floor is set back and low, barely seen over the pent roof, under a low
  hipped roof. No upper windows are seen from the road. Brick and roofs are one muted mauve-brown (sampled, overcast:
  end wall 131, 116, 111; roofs 130, 120, 121; panels 151, 149, 143).
- SEEN: before the bungalow a low dark rubble garden wall, then a low clipped hedge to the old hall's gate piers: tall,
  dark brick (73-86, 76-90, 83-100), a stone cap and a ball finial.
- The 2023 row 37,645-37,665 R "white rendered wall with railings" runs about 40 m late here: its white Edwardian house
  is the car film's 37,594-37,639.

**What was built.**

- The range (new entry; the T-086 one kept under `!ramsey_school_r3`): ground floor eave 3.6 m in the new look
  `brick_school`, 20 high windows (sill 1.45 m) over pale `render_pale_cream` panels, the pent roof in the new
  `tile_mauve`; the upper floor set in 3.8 m, eave 5.6 m, no front windows; wings in the same brick, eave 6.0 m.
- `brick_school` (0.56, 0.48, 0.45) in the buff-brick family and `tile_mauve` (0.40, 0.35, 0.35) in the tile family,
  each below its family's brightest look, so no other face changes colour. `brick_school_dark` (0.34, 0.29, 0.28) for
  the piers.
- The old hall's gate piers as boxes: two 0.8 m piers 3 m tall, a stone cap and a stepped stone ball, 4-5 m right of
  the centre line at about 37,677-37,682 (section stations).
- `survey_edge_fixes` (lap stations): 37,640-37,660 R a low stone wall, 37,660-37,692 R a clipped hedge.

ESTIMATED: heights, window and panel sizes, the albedos (from the sampled ratios), the piers' sizes and the 5 m gap,
the fixes' ends (+-5 m), the ball finial drawn as stepped stones.

**Cost.** Section b3a (37.4-38.95 km), switch off against on: 812,740 -> 812,276 triangles (-464); the worst 180-degree
view (37,650 m, full detail) 479,531 -> 478,781 triangles, 319 -> 318 objects. `lone_piers` 0 -> 0 not joined;
`walls_on_pad` 18 -> 18 objects (all at Parliament Square, none here). No new texture.

**Sheets** (private): `work/buildings_r3_t094/school/sheet_school_corner.jpg` and `sheet_school_range.jpg` (film | 0.40.1
| round 3).

**Left.** The flagpole; the low dark brick wall with race-week sheeting stays the edge survey's.
