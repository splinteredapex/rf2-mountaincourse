# Signpost Corner: junction plan (T-036)

**Record, 18 Dec 2026.** A three-arm painted mini-roundabout (map node 283523945, on our line at 58,900.8 m, 1.5 m
left). The course comes south-east down Hillberry Road (A18) from Cronk-ny-Mona and turns right about 75 degrees into
Bemahague Road (A18) towards the Bedstead; Hillberry Road runs on straight ahead as the A39 to Onchan. Layout
`Signpost Corner` in `data/junction_layouts.yaml`, behind the switch `scenery.junction_layouts` (false restores the
map's ribbon, as 0.36.0). Method: `docs/junction-layouts.md`. The houses and the shield blocks of the corner:
`docs/landmarks/signpost-to-governors.md`.

![Plan](signpost-plan.png)

Plan drawing from the section build (north up, metres from the map node; dark grey the course, light grey the pad,
orange the corner fillets, white the painted disc, green the A39's island, pale blue the approach island lifted for
racing, brown the wall). Lines from OpenStreetMap, (c) OpenStreetMap contributors, ODbL.

Sources: SEEN = 2022 car film (open roads, April 2022) 3,185.8-3,193 s, 2023 onboard (race day) 1,207-1,214 s
(frames at 58,840-58,940 m in `work/junction_briefs/signpost/frames`, private), geograph photos of 2014 ("Wall at
Signpost Corner", "Signpost Corner TT Lap 47"; reference only, nothing copied). MAP = OpenStreetMap extract of
17 Dec 2026 and the Overture segments beyond it. ESTIMATED = rule or judgement.

## What was wrong in 0.36.0

Chris, 17 Dec: the junctions "feel like corners on a race track"; his still `c035_004` at Signpost shows a plain T.
In the section build of 0.37.0's code (58.30-59.35 km):

- The A39 was the map's ribbon on the ground model with a 21 m rule bellmouth: no kerbs, no island, no give-way line
  of its own, no centre line; it climbed away from the mouth.
- Stone wall returns stood at both corners of the mouth, and a rule stone wall 1.1 m high 0.8 m behind each kerb ran
  up the A39, where the films show grass verges and a low wall set back in the grass triangle.
- The rule bellmouth paved a fan of the course's verge north of the mouth, beyond any kerb.
- On the left a green-roofed stone barn (58,891 m, rule) and a two-storey white house (58,931 m, rule) where the 2022
  car film shows bungalows with brown roofs.
- The course's own paint (give-way line and triangle, disc, hatch, ghost island, painted kerb) was right and is kept.

## The arm

| Arm | Width | Modelled | Level at the course edge | At 60 m | Steepest | Give way | Verges | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hillberry Road A39 (straight on, south-east) | 7.0 m ESTIMATED (two lanes SEEN 2022 3,189.0 s) | 297 m | 129.69 | 129.33 (0.36 m down) | 1.7 % | 6 m out across the approach half (south), from the island (SEEN 2022 3,189.0 s; place ESTIMATED) | grass both sides, kerbed (SEEN 2022 3,189.0 s, photo 2014) | line MAP way 38501876 and Overture segments, moved 2 m north from 40 m out (below) |

The A39's line: the map's own south footway (1196822896) and hedge (1496058460) lie 2.2-4.6 m south of the mapped
centre line, inside or at the kerb of a 7 m road, where the film and the photo show a grass verge and then the
footway. The line is moved 2.0 m north, eased in over the first 40 m from the node (ESTIMATED). Hold 30 m, then the
ground no steeper than 3.5 % (SEEN 2022 3,188.3-3,189.3 s, level, then falling gently away).

## Islands, corners, walls, furniture, signs

| Item | Value | Source |
| --- | --- | --- |
| Disc | 58,905 m on the line, 3.0 m: where 0.36.0 painted it, now owned by the layout | paint survey 58,898-58,907 (SEEN 2022 3,189.6 s, 2023 1,211.3 s); MAP node 58,900.8, 1.5 m left; size ESTIMATED (the brief reads about 4 m) |
| Approach splitter island (58,881-58,889 on the line) | recorded, not drawn (lifted for racing) | SEEN 2022 3,187.1-3,189.0 s (kerbed, lit yellow keep-left bollard), photo 2014; SEEN 2023 1,208.3-1,210.3 s gone (only the hatch); place ESTIMATED |
| A39 splitter island | kerbed, paved top, 0.12 m kerb, 1.2 by 5 m, 6.6-11.6 m along the A39; a white bollard at its nose | SEEN 2022 3,188.3-3,189.0 s (photo 2014: then a yellow keep-left bollard); size and place ESTIMATED; race day hidden behind a barrier block in the 2023 onboard (kept: off the course) |
| Corner Hillberry Road / A39 (north) | 40 m, the kerb flowing on from Hillberry Road into the A39 | SEEN 2022 3,186.4-3,189.0 s; radius ESTIMATED |
| Corner A39 / Bemahague Road (south) | 8 m round the grass triangle | SEEN 2022 3,189.9-3,190.8 s, photo 2014; MAP footway corner and dropped-kerb crossing 2 m beyond our edge at 58,911; radius ESTIMATED |
| Grass triangle dry-stone wall | 21 m, 0.8 m high, 0.5 m thick, 1 m in front of the mapped hedge, 16-35 m along the A39 | SEEN photo 2014, 2022 3,189.0-3,189.9 s; line and size ESTIMATED |
| Rule boundaries along the A39 | none (`side_boundaries: none`) | SEEN 2022 3,188.3-3,189.9 s: grass verges, no wall or hedge at the kerb |
| Lamp column | galvanised column with an arm, A39 north verge 18 m out | SEEN 2022 3,189.0 s; place ESTIMATED |
| Grit bin | yellow, by the A39's south kerb 16 m out | SEEN 2022 3,189.0 s; place ESTIMATED |
| A39 pelican crossing | studs and stop lines at 145.3 m, a signal pole each side (heads green: the road closed, a pelican rests on green) | MAP crossing 9891765821 and signal 11105020342; pole places and aspects ESTIMATED |
| Mini-roundabout sign (diagram 611.1) | blue disc 600 mm on a post, 58,893 m left (`data/signs_manual.csv`, switch `junction_signs`) | SEEN 2022 3,185.8 s, 2023 1,210.3 s; station +-5 m ESTIMATED |
| Houses on the left, 58,861-58,940 m | bungalows, white and cream render, brown tile (`data/roadside_survey.csv` row): the rule's barn and two-storey house become bungalows | SEEN 2022 3,187.1-3,189.3 s, 2023 1,209.4-1,210.3 s |

## New in the junction system (T-036)

- `furniture: [{at, arm | station_m, s_m, side, out_m, kind}]`: lamp (`style`), grit_bin, litter_bin, bollard, placed
  as the signal poles are; switch `scenery.junction_layouts.furniture` (false: none drawn).
- `mouth_rows: layout`: the course's mouth comes from the pad only (the map piece's rule bellmouth is not also marked),
  and the course's verge is paved only where the pad lies. Default off (the other layouts as before).
- `side_boundaries: none`: no rule wall, hedge or bank along the arms the layout replaces; its own `walls` instead.
  Default `rule`.
- `junction_signs` (scenery switch): hand-placed junction signs in `data/signs_manual.csv` (false: not drawn).

## Course paint

Not changed. The A39's give-way line is now drawn across the A39 itself by the layout (in place of the survey's
side-road line along the course's edge); reasons in `docs/windows-findings.md`, 18 Dec, Signpost Corner.

## Budget

Section build 58.30-59.35 km, per 180-degree view every 50 m (`tools/view_budget.py`): before max 261 objects and
314,830 triangles; after max 264 objects and 318,362 triangles (+3 objects, +3,532 triangles). The whole section:
430 to 442 objects, 382,119 to 383,016 triangles.

## Acceptance (T-036)

| Item | State | Evidence |
| --- | --- | --- |
| Reads as the real junction at walking pace: kerbs, islands, arms on level, signs, markings, corners | mostly | the A39 level and kerbed with its island, bollard, give-way line and centre line; the 611.1 sign; grass verges and the low wall; bungalows on the left. Open items below |
| Side by side with films from three points on the approach | done | `work/signpost_t036/final_films.jpg` (58,840, 58,870, 58,890, 58,905 m; 2022 car film, 2023 onboard, render aimed as the car film), private |
| Overhead beside the map plan | done | `work/signpost_t036/final_overhead.jpg` (map plan, the base build, the layout), private |
| Within budget, one switch | met | above; `scenery.junction_layouts` (plus `furniture` and `junction_signs`) |
| Chris's drive | open | |

## Open

- Chris's drive. The approach splitter island and its keep-left bollard are recorded as lifted for racing on one race
  film (2023); if Chris's open-roads memory or another race film shows it standing, it would be a raised island in
  the course's opposing half (his word needed: it narrows the road he races on).
- The disc's size (3.0 m kept; the 2022 frame suggests about 4 m) and its arrows: course paint, left as surveyed.
- The south footway behind the A39's verge (MAP) is not drawn; the north verge has no garden walls or hedges.
- A dark brown block (the survey's "dry grass bank", 58,885-58,906 m left, 2023 1,209.4 s) stands on the bank north of
  the mouth in the offline renders (also before T-036; edge lane).
- Two-storey houses on the right beyond the corner (58,968-58,995 m, rule and Harrison-film villas) where the films
  show bungalows and trees: not checked here (objects lane).
- The bus stop on the A39 at 85 m (MAP) and the red dog bin of the 2014 photo are not drawn.
