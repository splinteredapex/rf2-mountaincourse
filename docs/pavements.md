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

## Part 3: two more witnesses, the 360 lap and the map's sidewalk tags (19 Dec 2026, T-011 with T-107 item 1)

**Sources.** (1) The survey as part 2 left it (`data/ground_strip_survey.csv`: car2022 and the 2023 onboard merged; `high`
= both films agree). (2) The April 2025 360-degree lap (`data/ground_strip_lap360_2025.csv`, `docs/film-lap360-2025.md`
section 3; SEEN, read blind every 10 m on both sides; footway-or-not error 8 % on a blind re-read; stations good to about
10-20 m between anchors, 40-50 m mid-gap on the Mountain; Ramsey 38,144-38,550 and the last 196 m not filmed). (3) The
course's own OpenStreetMap `sidewalk` tags per side, `data/map_sidewalk_tags.csv` (209 runs, one per way and side, with
the way id: L yes 11.9 km, separate 6.6 km, no 24.3 km; R yes 1.4 km, separate 24.2 km, no 20.9 km). Extracted once from
`work/refpack/osm/iom.osm.pbf` (17 Dec) by a private script (`work/pavements3/extract_sidewalk.py`, osmium, outside
the venv): every road way with at least 80 % of its length within 4 m of the 0.40.7 lap line; left and right from the way's
direction against the course (as `work/map_audit_t107/sidewalk.py`); `sidewalk:left/right/both` before `sidewalk`;
`separate` = a footway drawn as its own line, counted as a footway. Stations are the way's ends on the lap line (to 1 m).
Data (c) OpenStreetMap contributors, ODbL (credited in docs/data-sources.md). The pipeline reads only the CSV.

**The rule** (`ground_strip.combine`, per corridor row and side; switch `pavements_film.witnesses`):
1. Each source votes *footway* (a footway at least `min_width_m`; a survey forecourt row paved as before), *no footway*
   (verge, wall at the tarmac, hard shoulder, a strip under `min_width_m`, map `no`) or nothing (unclear, no row, a
   forecourt below `forecourt_min_confidence`; every 360 forecourt row: one frame's apron is not a footway, the lap 0.40.6
   lesson).
2. Two agreeing sources, at least one of them a film (survey or 360 lap), decide.
3. A `high` (two-film) survey row stands unless BOTH the 360 lap (at `override_min_confidence` med or better, outside its
   end window) and the map tag contradict it. Every such run is listed below.
4. Within `end_margin_m` (20 m) of a 360 row's own footway end the 360 lap does not vote alone: it agrees with the map tag
   where the map speaks, else says nothing. So a 360 row never moves a run end by more than 20 m; the map's way end or the
   survey's row end sets it.
5. One source alone, or a split: the 0.40.8 code (the survey row, or the map rule).
6. Width: a footway the build already drew from the survey keeps the survey's width. A new one takes the 360 lap's (the
   nearest 360 footway row's inside its end window; 1.2 m if none), clamped to `min_width_m`..`max_width_m`, widened to
   the wall or hedge at its back as the survey's rows are (at most `widen_to_edge_max_m`), and then **narrowed to stand in
   front of the roadside survey's wall, hedge or bank** (setback less 0.15 m; not drawn under `draw_min_m` 0.7 m:
   `no_room_before_edge`). A new footway never pushes a surveyed edge back, so the film check cannot lose an agreeing
   row because a wall moved (the 0.40.6 fault). The road's own built-up test (wear layer, `road_age`) keeps 0.40.8's
   pavements (`Scenery.pav_area_road`): RaceSurface identical vertex for vertex and material for material.

Sub-switches: `contested_strip` (below) and `narrow_strips` (below). `witnesses.enabled: false` with both off = exactly
lap 0.40.8 (tested; byte-identical section builds). The build reports `ground_strip_witnesses` in `build_info.yaml`
(metres per side by reason: agree, added, removed, two_film_overridden, contested_strip, narrow_strip,
no_room_before_edge, added_drawn_m). Lap-wide without a build: `python tools/ground_strip_report.py --maprule <maprule.csv>`.

**The contested class** (`contested_strip`, on; Chris, 19 Dec about 14:00: "Keep the narrow kerbed strip as a footway"): the 1.0-1.3 m tarmac strip
behind a low or painted kerb in the country (SEEN 360 lap 26,750 L, 33,700 L, 11,750 R; also 13,385 R, sheet below). A
footway the witnesses add at a read width up to `max_width_m` 1.3 m is drawn as a narrow kerbed footway at that width.
`false` = those rows as 0.40.8 (grass, or a lone painted kerbstone where T-109 raised one); wider additions stay.
It is most of what part 3 adds (lap: L 3.5 km, R 8.8 km of 5.2 / 10.1 km added).

**Narrow strips** (`narrow_strips`, on; "What is left" item 2): a kerbed (raised) tarmac, flags or mixed strip 0.5-0.8 m
that a film reads, where no film reads verge or a wall at the tarmac, is drawn as a kerb and a hard strip at its width (at
least 0.6 m: the pavement column may now come 0.1 m clear of the 0.5 m column, not 0.2 m; no new row or triangle), fitted
in front of a surveyed edge as above. Small: most of the survey's 0.6-0.7 m strips are now footways by rule 3 (the 360
lap and the map read 1.2-1.3 m there), or have the hedge at the tarmac in the roadside survey. Lap: L 76 m, R 235 m.

**Lap estimate** (`tools/ground_strip_report.py` on a 1 m grid with the part 2 map-rule metres, junction mouths not
dropped; COMPUTED):

| Side | Drawn 0.40.8 | Part 3 | Added | Removed | By |
| --- | --- | --- | --- | --- | --- |
| L | 14.32 km | 18.00 km | 5.21 km | 1.53 km | added: 360 lap + map (contested 3.5 km, wider 0.8 km), two-film overrides 1.15 km; removed: survey + 360 lap both "none" over a map-rule pavement |
| R | 13.05 km | 22.18 km | 10.14 km | 1.01 km | added: 360 lap + map (contested 8.8 km, wider 1.7 km); removed as L |

The lap build drops the junction mouths (0.40.7: 0.93 of these figures), so it should show about **L 16.7 km, R 20.6 km,
37.3 km in all (0.40.7: 25.4 km)**. Not drawn for want of room before a surveyed edge: L 1.41 km, R 0.22 km (longest
25,820-26,230 L, 28,600-28,890 L, 25,476-25,710 L: both films read a 0.6 m kerbed strip with the hedge or bank at it, the
360 lap 1.2 m, the roadside survey's set-back is `0`).

**Two-film rows overridden** (both the 360 lap and the map tag against them; lap stations, ESTIMATED to the rows):
- No footway to footway, L: 25,710-25,718; 26,628-26,880; 27,960-27,990; 28,070-28,120; 28,200-28,240; 28,320-28,485;
  29,190-29,270; 32,760-32,990; 33,265-33,270; 33,480-33,490; 33,930-33,960; 34,030-34,065; 34,919-35,038;
  36,608-36,690. Nearly all are the survey's "raised kerb with a very narrow strip" (0.6-0.7 m, both films) where the 360
  lap reads 1.2-1.3 m (the contested class; drawn at the 360 width, fitted to the edge).
- R: 2,830-2,880; 7,970-8,040; 8,440-8,470; 11,180-11,390 (survey: 0.6 m grass strip, flush; 360: painted kerb, patchy
  tarmac 1.0 m); 32,270-32,310; 39,070-39,120.
- Footway to no footway: L 9,200-9,215 (a high forecourt row; the 360 lap and the map: a side-road mouth, no footway);
  R 27,480-27,500.

**Proof** (eight section builds, base = commit 25dc6f8's code and data, on = part 3, off = part 3 with the three switches
false; frames under `work/pavements3/sheets/`, not committed):

| Section (map km) | Pavement L / R before | after | Triangles before to after | Objects | Film check (accuracy_check) |
| --- | --- | --- | --- | --- | --- |
| p3a 4.4-5.8 | 38 / 124 m | 43 / 1,152 | 413,449 to 414,841 (+0.3 %) | 386 to 400 | 94.3 % both; none lost |
| p3b 13.0-14.2 | 59 / 76 | 0 / 1,069 | 435,533 to 429,722 (-1.3 %) | 367 to 370 | 94.6 % both; none lost (one far became missing) |
| p3c 14.5-15.4 | 34 / 35 | 0 / 794 | 336,322 to 334,809 (-0.4 %) | 249 to 252 | 90.1 % both; none lost |
| p3d 16.3-17.1 | 146 / 109 | 0 / 676 | 188,252 to 187,783 (-0.2 %) | 291 to 288 | 92.0 % both; none lost |
| p3e 19.1-20.4 | 26 / 56 | 0 / 790 | 371,636 to 369,268 (-0.6 %) | 406 to 416 | 93.9 % both; none lost (one far became missing) |
| p3f 26.5-27.0 | 162 / 34 | 377 / 0 | 186,964 to 181,695 (-2.8 %) | 155 to 152 | 85.3 % both; none lost |
| p3g 33.5-34.0 | 53 / 71 | 365 / 0 | 249,633 to 243,765 (-2.4 %) | 151 to 143 | 84.3 % both; none lost |
| p3h 22.8-24.0 (Kirk Michael) | 977 / 897 | 954 / 923 | 431,676 to 430,984 (-0.2 %) | 380 to 376 | 86.7 % both; none lost |

- **RaceSurface:** the same triangles, UVs and materials before and after on all eight (first try: the wear layer read
  the new footways as built-up and put the patched overlay on 1.1 km of p3a; fixed with `pav_area_road`).
- **Switches off = before:** byte-identical (every OBJ, MTL, SCN, GDB, AIW and CSV) on p3a, p3f, p3h with the final code,
  and on p3a-p3d with the first revision.
- **Walls, hedges, banks:** `walls_pushed_off_pavement` unchanged (0 on seven, 1 on p3h); no film-check row lost. Where a
  map-rule pavement (2 m) became a film footway of 0.85-1.2 m, a wall the rule had pushed to 2.15 m stands at its surveyed
  set-back again (e.g. 22,800-22,890 R).
- **Raised kerbs (T-109), both switches on:** a lone kerbstone becomes the pavement's own painted kerb where a footway is
  added (p3a lone 84 to 0 m, pavement kerb 0 to 84; p3b 649 to 92 lone, 36 to 593; p3c 281 to 26, 25 to 280; p3e 264 to
  134, 0 to 130; p3f 169 to 27, 162 to 304; Kirk Michael 3 to 0, 873 to 876). `kerbstones.lone_mask` excludes every
  pavement row, so no stone stands inside a pavement and no flat band is left (renders: sheet_p3f_26750L, p3h_23300L).
- `pad_on_road`, `walls_on_pad`, `feet_on_pad`: the same before and after on all eight (0; 2/4/2/0/4/0/0/7 objects on the
  tarmac, all pre-existing at section ends or race-day huts; the same feet lines).
- Sheets (360 lap view, 2023 onboard frame, before and after renders): `sheet_p3a_5200R`, `p3b_13400R` (the green strip
  to the wall is now the grey footway both films show), `p3c_14900R`, `p3d_16800R`, `p3e_19600R`, `p3f_26750L` (the lone
  painted kerb with grass behind becomes the kerbed tarmac strip the 360 lap shows), `p3g_33700L`, `p3h_22850R`,
  `p3h_23300L`.

## What is left

1. **One film only**: rows where the survey alone speaks and the 360 lap and the map split (rule 5) keep the 0.40.8 code;
   `tools/ground_strip_report.py --runs` lists every run by reason.
2. **No room before a surveyed edge** (L 1.41 km, R 0.22 km): both films read a 0.6 m kerbed strip and the 360 lap 1.2 m,
   with the roadside survey's hedge or bank at set-back `0` (25,476-26,230 L, 28,600-28,890 L and shorter). Needs the
   roadside survey's set-back checked there (`survey_edge_fixes`), then they draw by themselves.
3. **Narrowed by the fit rule:** new footways drawn at 0.85 m in front of a set-back `1` wall where the films show more
   (Kirk Michael 22,800-22,890 R: about 1.5 m in both films). The same set-back check would widen them.
4. **1,330 m where the roadside survey's wall stands more than 1 m behind the film's footway** (part 1 count): not
   re-checked.
5. **Footways set back behind a grass strip** (`behind=verge`, e.g. 6,300-6,430 L): not drawn (the map rule's 2 m pavement
   there is now removed by two films; the real footway behind the grass needs a second raised band).
6. **Width on the right** is read across the road in both the car film and the 360 lap (+-0.5 m on med rows).
7. **Look:** the pavement and kerb render paler than the films' footway (materials lane).
8. **Douglas** was read but not built or rendered as a section.
