# Bray Hill's side roads, 540-810 m (T-099, 19 Dec 2026)

The top of Bray Hill, seconds into every lap: from St Ninian's crossroads (404 m) down to the Malvern Road / High View
Road crossroads (803 m). Five mapped mouths; none has a junction layout (`data/junction_layouts.yaml`): each is the map's
way with the rule bellmouth by class. Lap stations; near the start the section build's map stations are the same (0.40.3
`junctions.csv`, section b099a).

## Where the mouths are

The films' frame stations here come from interpolated alignments (the 2023 film's standing-start curve, the car film's
straight line from 404 m at 40.6 s to 803 m at 72.7 s), so a station read off a frame label can be 20 m out. The mouths
were placed instead by their spacing in time from a mouth both films show plainly at a checked place: the crossroads at
672 m (Lancaster Road L, Inner Circle R) and the crossroads at 803 m (car film anchor, checked).

| Road | Map | 2023 onboard (abeam) | 2022 car film (abeam) | Placed by spacing | Kept |
| --- | --- | --- | --- | --- | --- |
| High View Road, R | 565 | 24.7 s (kerb radius, barriers, marshal) | 55.2 s (give-way lines, direction sign) | 2023: 1.75 s before 672 at 58-62 m/s = 564-571; car: 7.5 s before 672 at 12.4-13.4 m/s (its average 404-672 and 672-803) = 572-579 | 565 (map) |
| Inner Circle, R / Lancaster Road, L | 672 | 26.45 s (give-way both sides, barriers) | 62.7 s (LANCASTER ROAD sign, give-way lines) | the reference | 672 |
| Hildesley Road, L | 737 | 27.45 s (kerb radius, barriers) | 67.2 s (give-way lines on the left) | 2023: 1.0 s after 672 = 730-737; car: 4.5 s after 672 at 13.4 m/s = 732 | 737 |
| Malvern Road, L / High View Road, R | 803 | 28.6 s | 72.5-72.7 s (checked anchor) | the reference | 803 |

SEEN: the order of the openings and that each is a road (give-way markings, kerb radii, barriers across it on race
day). ESTIMATED: each mouth's station from the spacing, +-8 m (the bike's and the car's speeds between the anchors).

**The 20 m disagreement about High View Road** (first T-099 session: 2022 car "opening 588 R", 2023 "wide drive 594 R"):
both readings were frame labels from the interpolated alignments, not fixed objects. The 2023 "wide drive at 594" is a
separate opening: a house's paved forecourt with parked cars on the right AFTER High View Road (2023 25.2-25.6 s, car
film 59-60 s), drawn as the gate 591-598 in the St Ninian's hand piece. By spacing the films put High View Road at
564-579 against the map's 565: the map's mouth stands. Not moved.

If a lap drive or a measured run shows it is later after all, moving it needs new code: `junction_fixes` can drop or
trim a mouth (`drop`, `mouth_from_m` / `mouth_to_m`) but not move one; a `shift_m` key would have to translate the way's
first metres (its `d` points in `Scenery.junctions()`) along the course before the mouth rows and ribbon are laid.

## What stands at the corners (SEEN, 2023 24.4-24.8 s, 26.2-26.6 s, 27.2-27.6 s; car 53-56 s, 62-63.5 s)

- **High View Road, before:** the tall (about 1 m) grey rendered garden wall with flowers spilling over runs to the
  corner and turns into the side road with the kerb radius; a direction sign at the corner (car 54.0-54.5 s).
  **After:** a low wall with a clipped hedge on it, then the forecourt.
- **Inner Circle:** clipped hedges on low walls up to both corners; Lancaster Road opposite, its corner walls low with
  a street-name plate (car 62.0 s).
- **Hildesley Road:** dark rubble garden walls to the corner, a gate pier at the corner (2023 27.4 s), barriers across.
- **803 crossroads:** low walls and hedges to the corners on both sides.
- Give-way lines (double dashed) across each side road's mouth, set back a few metres (car 54.5-55.0 s, 62.4 s).

## Changed: the garden walls stop at the mouths

`scenery.garden_walls_stop_at_mouths` (on; `false` = as 0.40.4): the hand pieces of `scenery.front_garden_walls` no
longer cross a mouth's tarmac. Rule and numbers: `docs/hedges.md` "Front-garden walls at the mouths, T-099 part 2".

## Left over

- The corners are piers at the mouth rows' ends, not walls returning round the kerb radius into the side road (SEEN at
  High View Road and Hildesley Road). A return would be a short piece along the side road's edge: a few dozen triangles
  each, not built.
- Give-way markings on these mouths are the side road builder's (not checked here).
- Mouth widths are the rule's by class (13 m); none measured.
