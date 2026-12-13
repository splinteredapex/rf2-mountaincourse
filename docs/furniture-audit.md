# Furniture audit: lamp posts, gates, yellow items and pole padding (13 Dec 2026)

Chris, after his 0.19.2 lap: "review the position of all lampposts, gates and yellow barriers around the course ...
review if all lampposts have padding or not. There are definitely some very randomly placed gates and barriers."

Evidence: `data/furniture_audit.csv` (one row per item of the 0.20.0 lap build, with its verdict and the film and time
that decide it). Tool: `tools/furniture_audit.py` (`audit`, `sheet`, `strip`). Sheets, strips and before/after renders
are in `out/furniture_audit/` (not committed).

## Method

1. **Inventory.** Every lamp, gate, yellow item and pole pad of the 0.20.0 lap build (`build/lap/dressing_items.csv`,
   `placements.csv`, `build_info.yaml`) and the roadside-log rows the scenery draws (`data/roadside_reference.csv`),
   with where each comes from:

   | item | generator | source |
   | --- | --- | --- |
   | street lamps (281) | `dressing.lamps` | rule: one every 32 m (town) / 40 m (village) where the map has houses, left unless only the right has a pavement |
   | street lamps (35) | `scenery._log_items` | old roadside log `lamp_post` 60,050-60,754 B, every 35 m both sides |
   | street lamps (5) | `scenery.FURNITURE` | OSM `street_lamp` points |
   | lamp columns under pads (23) | `dressing.film_padding` | race-day survey pad rows that say "lamp" |
   | field gates (144) | `dressing.field_gates` | the end of every mapped track/service road; 131 gated by a 70 % rule, 13 at a mapped gate |
   | field gates and drive pillars (183) | `scenery._gateposts` | film survey openings (`field_gate`, `drive`) |
   | garden gates and drives (9) | `dressing.front_boundaries` | rule, random per house frontage |
   | yellow posts (37) | `scenery._log_items` | 2008 circuit guide row, 54,000-54,220 R, every 6 m |
   | yellow grit bins (21) | `dressing.small` | rule: 45 % of public junction mouths on a grade, 80 % on the Mountain |
   | yellow crowd panels across mouths (34 mouths) | `scenery._gap_barriers` | rule, but only where the race-day films show panels (`gap_barriers_film_decides`) |
   | yellow crowd panels, film (155 runs) | `dressing.survey_barriers` | race-day survey (SEEN) |
   | yellow kerb panels at viewing spots | `crowds.spot_fence` | rule (now logged as `kerb_barrier_yellow`) |
   | pole pads (45 on rule poles, 91 film) | `dressing.poles`, `lamps`, `film_padding` | race-day survey pad rows within 25 m / at their station |

2. **Validation.** Each item against the film rows at its true station and side: `data/roadside_survey.csv` (lamps,
   openings, grit bins, edges: both films read every 20 m), `data/raceday_survey.csv` (pads, yellow barriers). Then by
   eye: strips of the 2023 film every 60 m through every built-up stretch (0-4.6 km, 5.6-7.9, 12.1-12.6, 22.7-24.1,
   27.1-27.9, 30.7-32.8, 36.7-39.5, 57.6-60.7 km; frames cut by true station, `film_survey.frame_at`), and three-frame
   sheets from both films at the worst offenders. A rule item is `remove` when both films read that side there and show
   nothing of the kind within 30 m (35 m for gates); `unverified` where no film reads the side.

## Counts (0.20.0 lap build)

| class | kept | moved / retyped | removed | added | notes |
| --- | --- | --- | --- | --- | --- |
| street lamps (rule) | 10 | 28 wrong side | 241 | | 2 unverified |
| street lamps (log, OSM, pad columns) | 52 | | 22 | | |
| street lamps the films show, none built | | | | 80 | Douglas 0-4.6 km 24, Glen Vine 3, Crosby 8, Kirk Michael 10, Ramsey 17, Signpost to Governor's 13 |
| field gates, dressing rule / map track | 25 | | 106 + 13 map | | 1,716 is a five-bar gate across a suburban drive |
| film gates and drive pillars | 183 | | 6 doubles | | both films' sighting of one opening, 5-25 m apart |
| garden gates / drive gaps (rule) | 7 | | 2 | | a drive gap is kept where a film opening is within 20 m |
| yellow posts (2008 guide) | | 37 retyped | 37 | 5 white marker posts | |
| yellow grit bins | | | 21 | | the films show 1 grit bin (orange, 13,820 R) |
| yellow panels across mouths | 34 | | | | all where the race-day film shows panels within 10 m |
| pads on rule poles | 19 | 11 moved | 15 | | |
| film pads | 81 | 10 retyped | | | 8.5 m timber poles with a cross-arm under the Quarterbridge Road Motul pads |

After (section builds of the eight places, before -> after; full-lap counts below): street lamps
86 -> 135, of which on a film row or pad 82 and filled in a seen run 53; lamp pads 0 -> 52 (30 seen, 22 by the run's rule); field
gates 28 -> 3; grit bins 13 -> 0; yellow posts 37 -> 0 (5 white marker posts); scenery faces -0.4 % (lamp columns are
40-80 triangles; 107 gates of 120 and 37 posts went).

After, full lap (this branch's lap build, audited the same way; `out/furniture_audit/audit_after.csv`):

| class | before (0.20.0) | after |
| --- | --- | --- |
| street lamps on a film row or in a seen run (`keep`) | 62 | 184 |
| lamps the films show with none built (`missing`) | 80 | 6 |
| lamps where the films show none / on the wrong side | 257 / 28 | 1 / 1 |
| lamp pads (film height, on a lamp column) | 0 | 42 kept, 5 within 25 m of the film's pad, 6 by a run's rule where the film shows none |
| pads on rule poles kept / moved / removed | 19 / 11 / 15 | 9 / 2 / 6 |
| rule field gates kept / removed | 92 / 121 | 84 / 2 (both a second film's sighting of one opening; `gate_dedupe_m` draws one) |
| yellow grit bins | 21 (all `remove`) | 1 (`unverified`, no film reads that side) |
| yellow posts | 37 | 0 |

Budget (`tools/view_budget.py lap --step 200` on this build): 688 objects and 836,372 triangles in the busiest 180-degree
view (2,000 m), against 1,200 and 1.5 M. The furniture changes take faces off in every section built (-0.4 %).

Left for a later pass: `crowds.spot_fence` yellow kerb panels at published viewing spots (30 logged, 23 where the
race-day films show no yellow barrier, e.g. 2,020 L, 2,832 L, 3,763 L): not changed here, as the race-day and marshal
work owns the viewing spots.

## The worst offenders

1. **Field gates in walls and across drives** (`dressing.field_gates`). A five-bar farm gate wherever a mapped track or
   service road ends near the course, 70 % by rule, with no look at the films: 1,716 L/R (Bray Hill: a galvanised farm
   gate across "tarmac drive with parked car", 2023 film 45.8 s), 10,550 L (Greeba: unbroken low stone wall and field,
   2023 film 216.2-217.0 s), 311 L and 385 L (Glencrutchery Road), 2,826 R, 4,483 R, 13,393 L. 106 of 131.
2. **Yellow posts every 6 m before Keppel Gate** (54,000-54,220 R, 37 posts from the 2008 circuit guide). The 2023 film
   (1112.9-1115.5 s) and the 2025 film (919.6-921.9 s) show white marker posts with a black band and reflector about
   every 45 m.
3. **Yellow grit bins at junctions** (21, rule). The films log one grit bin on the lap (13,820 R, orange, on the wall).
   Nine stood in the first 2 km.
4. **Lamps on the wrong side and in empty villages** (`dressing.lamps`). From the Grandstand to Crosby the columns stand
   on the right (2023 film 11-164 s, every strip); the rule put 62 of 64 on the left. Sulby and Rhencullen have no
   columns in the films (Sulby 2023 film 631-650 s) but had 51 by rule.
5. **Timber telegraph poles in Motul pads on Quarterbridge Road** (2,052-2,273 R, `film_padding`). The pad rows say
   "red pad round pole"; the frames (2023 film 61.1-67.5 s) show galvanised lamp columns at the kerb, padded 2 m high.
   Drawn as 8.5 m wooden poles with a cross-arm.

Also: the old log's Glencrutchery Road lamps every 35 m on both sides (42 in the lap count; the film shows about 11,
mostly on the right, blue curved columns, 2023 film 1255-1266 s); film pads moved up to 25 m onto a rule pole (11).

## Padding: what the films show

| place | columns | padding (SEEN) |
| --- | --- | --- |
| Glencrutchery Road, top of Bray Hill (0-760) | galvanised, back of the pavement, right | none |
| Bray Hill (780-960) | blue-painted, right | none |
| Bray Hill bottom to Ballaquayle (980-1,400) | galvanised at the kerb, right (a few left) | every kerb column: orange-red, white vertical MOTUL lettering, about 2 m tall (2023 32-38.6 s) |
| Quarterbridge Road (1,660-2,380) | galvanised at the kerb, right | red MOTUL, about 2 m, some with a blue foot wrap (2023 44-68 s; 2025 53.5 s "every 30-50 m") |
| Braddan (2,440-2,850) | right, behind the verge | none |
| Union Mills approach (3,380-3,740) | green, right, at the kerb | black with a green logo (2023 95-100 s) |
| Union Mills village (3,760-4,460) | green, right | only where seen (4,330 R black) |
| Ballagarey, Glen Vine (5,760-6,600) | lanterns on timber poles, right | traffic-light poles red or white (5,969-6,451); poles behind the verge bare |
| Crosby (7,200-7,560) | galvanised, right, back of pavement | one red pad (7,261 R) |
| Kirk Michael, Ballaugh | columns both sides (Kirk Michael), lanterns on poles (Ballaugh) | bare (2023 472-571 s) |
| Ramsey (37,1-39,0 km) | green on Lezayre Road, teal heritage on Parliament Street to May Hill, both sides | red pads at May Hill (38,941-38,983 L) |
| Signpost to Governor's (58,9-59,9 km) | tall columns on the banks | bare (on the bank, behind the verge) |
| Glencrutchery Road end (60,1-60,7 km) | blue curved columns, mostly right | one blue wrap, low confidence (60,083 R) |

Rule for columns the survey did not log (`lamps.film_runs[].pad`): padded only in the three runs where every kerb column
in the frames is padded (Bray Hill bottom, Quarterbridge Road: red; Union Mills approach: black), 2 m high; bare
everywhere else. The films show columns behind a pavement or verge bare all round the lap.

## The fixes (each switchable)

- `dressing.lamps.mode: film` (rule = 0.20.0): lamps at every film lamp row and lamp pad, plus `film_runs` (12 seen runs,
  filled at their spacing); style and colour from the run or the notes (blue, green, teal heritage, lantern on a timber
  pole: new `street_furniture.lamp_head` style `pole` and `look`). A film pad within 10 m wraps the lamp at the film's
  height (`pad_height_m`: high 2.0 m, mid 1.2, low 0.6; `bale_wrap(cap=)`), else the run's pad, else bare.
  `film_padding` wraps our lamp within 20 m instead of standing a second column or a timber pole beside it.
- `dressing.poles.pad_reach_cells: 1` (2 = before): a film pad wraps a rule pole only within about 15 m.
- `dressing.field_gates.film_check` (`film_match_m: 35`, `skip_if_film_gate`): a gate only where the film shows a field
  gate, a lane, or a drive whose note names a gate; none where the film's own gate is drawn; look from the notes.
- `scenery.gate_dedupe_m: 25` (`config/course.yaml`): one gate or pillar pair per opening both films logged; gate and
  pillar looks from the notes (white, timber, metal; stone or render) instead of by index.
- `dressing.front_boundaries.film_check`, `dressing.small.grit_bins.film_check`: no rule gate, drive gap or grit bin where
  the films read the side and show none.
- `scenery.log_skip_features: [lamp_post, posts_yellow]` and a `marker_posts` row (53,990-54,230 R, every 45 m).
- `crowds.spot_fence` logs its yellow kerb panels (`kerb_barrier_yellow`) for this audit.

Not changed: the yellow panels across mouths (film-led already), the race-day survey's yellow crowd barriers, telegraph
pole positions (a rule on the left; the films show many on the right, e.g. Glen Vine: worth a pole pass), the edges and
gaps the hedge and wall passes own (the second film's gap at a doubled opening stays).

## Still to do

- The survey logged lamps only where the surveyor noticed them: Kirk Michael, Ballaugh and Ramsey Lezayre Road may
  have a few more columns than the 80 rows show. A per-side lamp pass at 10 m station spacing (as the edge survey) would
  settle it.
- Sponsor print on pads (MOTUL, Monster) is not drawn: plain colour only (partner logos stay private).
- Telegraph poles by rule stand on the left from the Grandstand to Crosby; the films show the Glen Vine and Crosby
  poles on the right.
