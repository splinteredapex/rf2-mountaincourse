# Pavements: the ground strip between the road edge and the wall or hedge (T-011)

Living doc. Switch: `scenery.pavements_film` (config/course.yaml). Data: `data/ground_strip_survey.csv`.
Code: `pipeline/ground_strip.py`, `Scenery.pavements()` / `kerb_raise` / `face_material` / `pw_at` (pipeline/scenery.py),
the corridor column move in `pipeline/build_track.py`. Tests: `tests/test_t011_pavements.py`.

## Why (Chris, 19 Dec 2026)

"We seem to have an issue with pedestrian pavements rendering as flat green patches between the kerbs and hedges in lots
of places. Are we having trouble detecting these from the footage?"

**Answer: the films were never asked.** Up to 0.40.4, `Scenery.pavements()` decided from the map alone: mapped sidewalks
and buildings within 20 m, over a 100 m window. A built-up side was copied to the other side at 0.7 weight, and every
pavement was 2.0 m wide (18.37 km of side in the 0.40.x lap). Everything else between the road edge and the wall or hedge
was drawn as grass. The roadside film survey (`data/roadside_survey.csv`) records the edge element (wall, hedge, bank) every
10 m per side, but not the ground in front of it. It has only 150 `pavement_only` rows, plus 478 rows whose notes happen to
name a pavement.

## Diagnosis (COMPUTED: four section builds, 0.40.4 rule against the film rows)

These are section builds, switch off and switch on. The map-rule metres are on the build's own rows (2 m steps). Film rows
cover every metre of each section.

| Section | Side | Map rule drew | Film shows (>= 0.8 m) | (a) film footway the map missed | (b) map pavement the film does not show |
| --- | --- | --- | --- | --- | --- |
| Lezayre Road 36.6-37.6 km | L | 381 m | 893 m | 552 m | 40 m |
| | R | 463 m | 0 m | 0 | 463 m |
| Kirk Michael 22.8-24.0 km | L | 1,106 m | 1,000 m | 35 m | 141 m |
| | R | 916 m | 780 m | 87 m | 223 m |
| Union Mills to Glen Vine 4.0-6.8 km | L | 1,391 m | 280 m | 30 m | 1,071 m |
| | R | 1,212 m | 900 m | 115 m | 420 m |
| Sulby 30.5-32.5 km | L | 621 m | 1,608 m | 1,227 m | 240 m |
| | R | 975 m | 212 m | 3 m | 766 m |
| **Total, 7.0 km of road** | | **7,065 m** | **5,673 m** | **2,049 m** | **3,364 m** |

- **(a) No pavement where the film shows one: 2,049 m in 14 km of side.** This is Chris's "flat green patch": grass from
  the kerb line to the wall or hedge where there is really a tarmac footway, often at the foot of a hedge or a field wall.
  The map has no sidewalk there and no buildings near enough. Worst on the left of Sulby (1.2 km) and Lezayre Road
  (0.55 km). Sheets 36850 and 31100.
- **(b) Pavement where the film shows grass or a wall at the tarmac: 3,364 m.** This comes from the 0.7 copy to the
  other side (Lezayre Road R, Sulby R) and from the window running past the village ends (Glen Vine L).
- **(c) Width.** The films' footways are narrower than 2.0 m: 12.4 km of the 17.3 km seen are under 1.5 m (median 1.1 m,
  length-weighted mean 1.25 m). Under the map rule, the walls stood 2.15 m out on every pavement. Where a wall or hedge
  stands at the footway's back, the 0.40.4 build had no green strip, because the wall was pushed out to the pavement. The
  strip of green was fault (a).
  - 1,330 m of film footway with a boundary behind it have that boundary more than 1 m further back in the roadside
    survey (set-back 3-5). There a grass strip stays (see "What is left").
- **(d) Material.** This is not the cause. The pavement top is `pavement` (grey tarmac, colour 104, 103, 100, vertex tint
  0.62 grey; config/materials.yaml, scenery.py vertex colours). In the offline renders the pavement and kerb read paler
  than the films' footway (ESTIMATED from sheets 23300 and 36850); a look task for the materials lane, not done here.
- **(e) Junction mouths and drives.** Unchanged: `pav[self.junctions()] = False` still drops the kerb across every
  mapped mouth, after the film rows are applied. Drives under 20 m are part of the film's footway run (dropped kerb).

## The survey (SEEN)

The source is the 2022 road-car film (`video_car2022`, April, low camera behind the windscreen, slow): the best of the
three for the ground. Sheets are `work/video_car2022/survey/sheets/sheet_NNNNN.jpg`, 12 frames 10 m apart. Seven readers
covered both sides, every 10 m, from 0 to 39,600 m and from 55,080 to 59,520 m, all sheets read in order. The film leaves
the course at 59,535 m. One row is written per run of the same thing on one side, and each side tiles its range with no
gap. The other two films were not used yet. Their ground reads are listed under "What is left".

**Placement: film time, not the sheet label.** The sheets were cut on 15 Dec, and their labels are stale where anchors
were added since. Against the current `Alignment` (tools/film_survey.py), the labels are right to within 10 m nearly
everywhere, but up to 335 m out from 34.0 to 37.9 km, and up to 73 m out at 52-53.5 km (not surveyed). Every row's
boundaries were re-placed from the label's film time through the current alignment, which is the rule in
docs/film-survey.md. 150 rows moved by more than 5 m; their notes say so ("sheet label ... re-placed by film time").
`frames_true.csv` in that folder is stale in the same places. Use `film_survey.frame_at`, not the file name, to find a
frame.

`data/ground_strip_survey.csv` has these columns:

| Column | Meaning |
| --- | --- |
| `station_from_m`, `station_to_m` | Lap stations, from film time (above) |
| `side` | `L` or `R`, race direction |
| `strip` | `pavement`, `verge` (grass or earth), `none` (wall, hedge, bank or building at the tarmac), `hard_shoulder`, `forecourt`, `unclear` |
| `width_m` | From the carriageway edge to the boundary, or to where the strip ends. Judged against the 3 m lane (ESTIMATED to about 0.3 m) |
| `kerb` | `raised`, `flush`, `none` |
| `surface` | `tarmac`, `flags`, `gravel`, `grass`, `mixed` |
| `behind` | What stands at the back of the strip: `wall`, `hedge`, `bank`, `building`, `fence`, `verge` (grass behind the footway; width in notes), `open`, `unclear` |
| `film`, `t_from_s`, `t_to_s` | The film and its times (from the frame labels, interpolated within a run) |
| `confidence` | `high`, `med`, `low` |
| `status` | `SEEN` (every row so far) or `ESTIMATED` (a rule) |
| `notes` | Short and factual |

| Side | Read from the film | Unclear | Pavement seen | Drawn (>= 0.8 m) | Kerbed edge strip < 0.8 m (drawn as verge) |
| --- | --- | --- | --- | --- | --- |
| L | 43.5 km (71.6 % of the lap) | 0.54 km | 12.8 km | 10.5 km | 2.3 km |
| R | 43.5 km (71.6 %) | 0.52 km | 7.3 km | 6.7 km | 0.6 km |

Confidence by length is L high 11.3 km, med 25.8 km, low 7.0 km, and R high 5.8 km, med 32.1 km, low 6.1 km. The right
side is read across the road and is weaker.

Spot checks against the frames:
- 36,840-36,950 L: footway with a grass strip behind. Right.
- 26,640-26,750 L: logged as "pavement 0.6-0.7 m". It is a kerbed edge strip, not a footway, hence `min_width_m`.
- 31,000-31,070 R: a daffodil verge. Right.
- 31,090-31,180 R: the school frontage in front of Sulby church. Logged as verge, low confidence, but the film shows a
  kerbed paved frontage. **This one is wrong.**

## The rule (switch `scenery.pavements_film.enabled: true`; false = the map rule alone, as 0.40.4)

1. A film row `pavement` at least `min_width_m` (0.8 m) wide: a pavement is drawn at the film's width (raised kerb
   0.12 m, `pavement` material).
   - If `behind` is a wall, hedge, building, fence or bank, the pavement runs on up to the edge the roadside survey stands
     there, less 0.15 m. This applies only if that is at most `widen_to_edge_max_m` (1.0 m) wider, so there is no green
     strip in front of the wall. The wall itself keeps its place.
   - Where the film's footway is wider than the wall's set-back, the existing `walls_behind_pavement` rule stands the wall
     at its back, as before (now at the film's width + 0.15 m, not 2.15 m).
2. A film row `verge`, `none`, `hard_shoulder` or `forecourt`, or a pavement narrower than 0.8 m: no pavement.
3. No film row, or `unclear`: the map rule as before (ESTIMATED).
4. The pit strip and the junction mouths drop the pavement as before. Junction layouts (`data/junction_layouts.yaml`)
   draw their own footways and are untouched.

**Geometry.** The corridor column at 2.0 m (`corridor.offsets_m`) moves, per row, to the film's width where the film
shows a pavement (`ground_strip.pavement_columns`, clipped to 0.7-4.5 m). This adds no row and no triangle. The kerb face,
the 0.05 m column and the kerb height are unchanged. The step between road and kerb is the same 0.12 m kerb as every map
pavement had, and there is no new step on the pavement or behind it (the 2 m to 5 m slope back to the ground is the same
shape, starting at the film's width).

**Other users of the width** (`Scenery.pw_at`): walls pushed off the pavement, the film edges' foot, paths, gate piers,
furniture and benches behind a pavement. `crowds.py` and `dressing.py` still use the fixed 2.0 m (race-day life is off;
dressing sits at most 0.8 m further back than the footway).

## Proof and cost

- **Switch off = 0.40.4.** Sections p011a and p011b were built from the unchanged code (`git stash`) and with the switch
  off. All OBJ and MTL files (and, for p011a, every file in `lod1/`) are byte-identical. `build_info.yaml` differs only in the section name and the
  dirty flag.
- **Cost** (section OBJs, triangles and objects, off to on):

  | Section | Triangles | Objects |
  | --- | --- | --- |
  | a | 453,160 to 443,306 (-2.2 %) | 370 to 350 |
  | b | 440,292 to 445,767 (+1.2 %) | 417 to 412 |
  | c | 818,648 to 840,931 (+2.7 %) | 940 to 916 |
  | d | 759,219 to 735,750 (-3.1 %) | 713 to 701 |

  The pavement itself adds no triangle. The changes are verge planting coming back where a map pavement went (c), and
  planting gone where a film pavement came (a, d). There are fewer objects everywhere.
- **Checks** (`walls_on_pad`, `pad_on_road`, `feet_on_pad`) on p011b: identical off and on (7 pre-existing objects at
  24,000 L, the section's end; 0 on pads).
- Sheets (film frame by `frame_at`, 0.40.4 render, switch-on render): `work/pavements_t011/sheet_36850.jpg`, `_37400`,
  `_23300`, `_23700`, `_31100`, `_32400`, `_4600`, `_6300` (not committed).

## Film coverage of the ground strip (lap, part 1; part 2 below)

- **Each side:** 71.6 % from the film (0-39,600 and 55,080-59,520), 0.9 % unclear (the map rule), 27.5 % no film row (the
  map rule).
- **The Mountain, 39.6-55.1 km:** the map rule draws almost nothing there, as there are no footways.
- **Douglas, 59,520-60,792:** not surveyed (the car film leaves the course).

The lap build should report `ground_strip` in `build_info.yaml` (film metres, film pavement, map-rule metres, and what the
film adds and removes, per side).

## Part 2: a second film (19 Dec 2026)

**Method.** The map rule (0.40.4) was recomputed per lap metre from the lap centreline (`Scenery.pavements()` on
`build/lap/centreline.csv`, junction mouths not dropped; within 2-6 % of the part 1 section numbers). Against it, every
stretch of 10 m or more where the film rows and the map disagree, plus every low-confidence and unclear row, per side:

| Side | Film adds a footway the map lacks | Film removes a map pavement | Unclear | Low confidence | Union to check |
| --- | --- | --- | --- | --- | --- |
| L | 46 runs, 6,158 m | 52 runs, 4,326 m | 540 m | 6,421 m | 100 stretches, 15,065 m |
| R | 24 runs, 1,643 m | 59 runs, 4,833 m | 520 m | 5,603 m | 82 stretches, 10,730 m |

List: `work/pavements_t011/part2/disagreements_before.csv` (not committed). 388 checkpoints were placed in these
stretches (one per 100 m, at least one per stretch), plus Quarterbridge 1,890-2,010 R and 2,400-2,560 R every 30 m,
38,205 L, and Douglas 59,530-60,770 every 40 m on both sides. For each, the full frames of the three films were cut at
the film time where the vehicle is 15 m before the station (`film_survey.Alignment.time_at`, not sheet labels), cropped
to that side of the frame and stacked (`work/pavements_t011/part2/cp/`). Four reader agents read the 2023 onboard and
Harrison 2025 panels blind (without the first survey's row), with a `place` call that ties each panel to fixed things the
films share. Harrison 2025 is a sidecar: its fairing and banking hide the ground strip in 56-62 % of its panels, so
**the second film is in practice the 2023 onboard**, with Harrison as a third where it sees.

**Spot check of the readers.** I re-read 30 of the 388 (one in ten or more, all four groups) from fresh full-resolution
2023 frames: 28 right, 2 wrong (**7 %**). Both were the same thing: a flush hard margin of about 1 m outside the edge
line, called a footway (26,679 L, 33,395 L). The merge therefore counts a 2023 "pavement" of 1.0 m or less without a
seen raised kerb as not a footway.

**What the first survey had wrong** (car2022, on the contested stretches only, so this is the worst case, not the lap):
L 3,008 m of 12,643 m checked (**24 %**), R 3,412 m of 8,272 m (**41 %**); also 310 m L and 440 m R it could not read.
The commonest fault on the right is a footway missed across the road: verge to pavement 1,412 m, none to pavement 956 m
(R). On the left, a pavement called where 2023 shows verge (582 m) or a wall at the tarmac (140 m), and walls at the
tarmac where 2023 shows a footway (575 m). Readers note that the 2023 film runs 15-80 m behind car2022 at
Quarterbridge, Union Mills and 9.1-14.5 km; mid-run checkpoints are robust to this, run ends are not.

**Merge rule** (`data/ground_strip_survey.csv`; every changed row says so in `notes`):
- A row is split at the midpoints between its checkpoints; each piece takes its checkpoint's verdict.
- Second film agrees: confidence `high`, note "2nd film agrees (film, time, station)".
- Second film differs: the later film is preferred; the row takes its strip, width, kerb and behind, film and time;
  confidence `high` if Harrison agrees with 2023, else `med`; the note keeps the car2022 reading.
- No second film: `high` capped at `med` (97 rows): one film is `med` at most.
- Douglas 59,520-60,792: new rows from 2023 (Harrison where 2023 cannot see), `med`, `high` where both agree;
  race-day wraps that hide the ground are `unclear` (the map rule).
- By hand: Sulby school 31,105-31,178 R is a kerbed 1.5 m footway to the low wall and railings (car2022 1779.6 s,
  2023 629.2 and 629.8 s, high), the verge ending at 31,105; Quarterbridge 1,890-1,950 R is a 1.8 m footway to the
  sandstone wall (2023 53.3 s; the reader's 0.5 m at 51.9 s was 40-80 m behind).

**Result.** 175 row pieces confirmed (L 9,635 m, R 4,860 m), 118 changed (L 3,318 m, R 3,852 m), Douglas added (L 1,192 m,
R 1,110 m). 939 rows became 1,046. Every `high` row now names its second film (tested).

| Side | Two films agree (high) | One film | Unclear | Row taken from the second film |
| --- | --- | --- | --- | --- |
| L | 11.1 km | 33.9 km | 0.31 km | 4.6 km |
| R | 6.8 km | 38.3 km | 0.24 km | 5.1 km |

Footway at least 0.8 m: L 11.8 km, R 10.5 km (R was 6.7 km). Kerbed strips under 0.8 m: L 1.6 km, R 0.3 km.

**Rule change: `pavements_film.forecourt_paving: true`.** A `forecourt` row at least `min_width_m` wide (an open paved
apron in front of a shop, pub or house: L 853 m, R 904 m) is now drawn as a paved strip at its width (to `max_width_m`),
not as grass. `false` = no pavement, as the first slice.

**Proof and cost** (sections p2a Sulby 30.5-32.5 km, p2b Quarterbridge-Braddan 1.2-3.0 km, p2c Ramsey 37.6-39.0 km):
- Switch off = the map rule: p2a built from the base commit's code and data (7860d53) and from part 2 with
  `pavements_film.enabled: false`: every OBJ and MTL is byte-identical.
- Triangles and objects, off to on: p2a 763,822 to 736,598 (-3.6 %), 714 to 713; p2b 758,485 to 774,278 (+2.1 %),
  653 to 644; p2c 777,055 to 758,841 (-2.3 %), 511 to 515. No new geometry kind, no alpha-tested geometry; the changes
  are verge planting where a pavement comes or goes, as in part 1.
- `walls_on_pad`, `pad_on_road`, `feet_on_pad`: the same off and on (p2a 7 and 0, p2b 6 and 2, p2c 18 off, 17 on).
- Sheets (not committed): `work/pavements_t011/part2/sheet_1930R.jpg` (Quarterbridge: the green strip to the wall
  is now a grey footway), `_2480R`, `_1465L`, `_31140R` (Sulby school), `_31800L`, `_32100R`, `_38215L` (Parliament Square:
  the corner sits on the junction layout's pad, which draws its own ground; no visible change), `_38870R`, and for
  Douglas the film frames only, `_60130R_films_only`, `_60330R_films_only` (no Douglas section was built).

**`remove_min_confidence`.** Metres of map pavement that film rows would remove (lap, both sides), and how many of those
a second film read:

| Setting | Removes | Second film read |
| --- | --- | --- |
| high | 3,114 m (L 1,936, R 1,178) | 3,114 m (all) |
| med | 6,769 m | 4,131 m |
| low | 7,584 m | 4,131 m |

Proposal: **keep `high`**. Since part 2, `high` means two films agree, so it now removes 3.1 km of wrong map pavement
(it removed 0.75 km before), all confirmed. `med` would add 3.7 km, of which 2.6 km rests on the car film alone, the reading
that was wrong 24-41 % of the time on contested stretches.

## What is left

1. **One film only**: L 33.9 km, R 38.3 km of rows still rest on the car film (mostly where it agrees with the map, so the
   drawing does not depend on them). The next pass is the same method on the rows that remove or add a pavement at `med`.
2. **Kerbed edge strips under 0.8 m** (L 1.6 km, R 0.3 km): still grass to the tarmac. Drawing a kerb and a 0.3-0.7 m hard
   strip needs a corridor column inside 0.7 m (`ground_strip.pavement_columns` clips the pavement column to 0.7 m and up,
   just outside the 0.5 m column): either let the 0.5 m column carry the strip's edge on those rows or add a sub-switch
   that raises the 0.05-0.5 m band; not done.
3. **1,330 m where the roadside survey's wall stands more than 1 m behind the film's footway** (part 1 count): not
   re-checked per stretch; `survey_edge_fixes` entries not written.
4. **Footways set back behind a grass strip** (`behind=verge` with grass first, e.g. 6,300-6,430 L): not drawn; it needs
   a second raised band beyond the 2 m column (the corridor has 2.0 and 5.0 m columns only).
5. **Run ends**: the 2023 film runs 15-80 m behind car2022 in places (Quarterbridge, Union Mills, 9.1-14.5 km), so a row
   boundary may be a few tens of metres off; mid-run verdicts stand.
6. **Look:** the pavement and kerb render paler than the films' footway (materials lane).
7. **Douglas** was read but not built or rendered as a section (59.5-60.8 km needs a section ending at the lap's end).
