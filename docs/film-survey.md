# Film survey: what stands beside the road, every 10 m, per side

Project rule (CLAUDE.md, Chris 11 Dec 2026): the onboard films are the primary source for everything the rider sees
beside the road. This survey reads two modern onboard laps, every 20 m of lap, and logs each side continuously.
Tool: `tools/film_survey.py` (place, frames, sheets, merge, coverage). Frames and sheets stay in `work/`; only the
rows are committed (`data/roadside_survey.csv`). The rows are our own descriptions; nothing from the films is copied
into the track.

Films: 2023 onboard (`work/video_2023`, 2560 x 1440) and Harrison 2025 (`work/video_harrison`, 1920 x 1080). The 2016
and 2017 laps only where these two cannot see.

## Sheets

`work/<film>/survey/sheets/sheet_NNNNN.jpg`: six frames, about 20 m of lap apart (about 120 m a sheet), each labelled
with its approximate station (metres from the start line along the lap) and film time. Each frame looks ahead: the
roadside 10 to 50 m in front of the bike. Left and right are as the rider sees them (race direction).

## Looking up a place in the film: use the true station, not the file name (0.19.0)

**The frame files are named by label, not by where the bike is.** `work/<film>/survey/frames/s_NNNNN.jpg` was cut and
named by `place` (hand anchors and the AI's speed); the checked alignment (below) puts the bike a median 32 m from the
label, 90 % within 99 m, worst 216 m (2023 film, 3,040 frames; review-v0.18.0 section 5). `s_55360.jpg` is really
55,327 m and `s_23400.jpg` 23,528 m. Comparing a render at 55,360 with `s_55360.jpg` compares two different places:
that was the Creg-ny-Baa "30-40 m too late" of 0.17.0-0.18.0, and the placing was right.

    python tools/film_survey.py frame video_2023 55360 52140              # film time and the nearest frame on disk
    python tools/film_survey.py frame video_2023 55360 --grab out/look    # also cut the exact frame at that time
    python tools/film_survey.py frame video_2023 --index                  # work/video_2023/survey/frames_true.csv

`frame` goes station -> film time through `Alignment.time_at` (the same alignment `merge`, the survey rows and
`tools/film_check.py` use), then returns the nearest frame by film time and where the bike really is in it (often
5-10 m off, frames are 20 m of label apart); `--grab` cuts the frame at exactly that time from the film (960 x 540, as
the survey frames). From Python: `film_survey.frame_at(film, station)` and `film_survey.grab(film, t, path)`. The index
lists every frame's label, film time, true station and label error, for picking frames by hand. `tools/far_view.py`
already looks frames up this way; `tools/accuracy_sheet.py` and `film_check.py` go through the survey rows' times, which
are aligned. Write the film time and the true station in a data row's notes, never the frame label.

The film's lens is about twice as wide as the offline renderer's 84 degrees (curved horizon, roughly 140-150 degrees;
review-v0.18.0): things ahead look about half the size in the film, so "further off" than in a render from the same place.

## Rows (one CSV per stretch, `work/survey_out/<film>__<from>_<to>.csv`)

One row per run of the same thing on one side; a new row whenever it changes. Cover every metre of both sides of the
stretch with `edge` rows (use `unclear` when the frame cannot show it, never leave a gap).

| column | meaning |
| --- | --- |
| `station_from_m`, `station_to_m` | from the frame labels (approximate; `merge` re-places them) |
| `t_from_s`, `t_to_s` | film time, from the frame labels, interpolated between frames |
| `side` | `L` or `R` |
| `kind` | `edge`, `opening`, `building`, `furniture`, `trees`, `side_road` |
| `value` | from the lists below |
| `height` | `low` (under 0.8 m), `mid` (0.8 to 1.5 m), `high` (over 1.5 m), or empty |
| `setback` | metres from the road edge (kerb or tarmac edge) to the face: `0`, `1`, `2`, `3-5`, `5+` |
| `confidence` | `high` (clearly seen), `med`, `low` |
| `notes` | short, factual: material, colour, ivy, gaps; names on signs if readable |
| `placed` | added in `data/` only: empty, or `hand@<m>` / `kept@<m>` for a locked row that `merge` never moves (see below) |

**edge** (the boundary the rider would hit first): `stone_wall` (dry or mortared stone, bare), `rendered_wall`
(painted or rendered), `brick_wall`, `sod_bank` (Manx hedge: earth bank, grass or gorse top, stone-faced or not),
`hedge_bank` (hedge growing on a bank), `hedge`, `fence_post_wire`, `fence_timber`, `railings`, `armco`,
`barrier_temp` (race barriers, air fence, bales), `building_front` (house or shop wall at the pavement),
`garden_wall_low`, `rock_cutting`, `bridge_parapet`, `trees_no_boundary`, `open_grass`, `open_moor`,
`pavement_only` (pavement and then open space), `unclear`.

**opening** (a single point, `t_to_s` = `t_from_s`): `junction_road` (a public road), `junction_lane` (lane or track),
`drive` (private drive or farm entrance), `field_gate`, `layby`, `car_park`, `forecourt` (petrol station or shop
forecourt).

**side_road** (one row per `junction_road` or `junction_lane`, same time): `value` = what lines it as far as it can
be seen, e.g. `walls_both`, `hedges_both`, `houses_both`, `wall_L_hedge_R`, `open`; `notes` = how far it can be seen
(m) and whether it climbs, falls or bends.

**building** (beside the road, within about 30 m): `house_detached`, `house_semi`, `terrace`, `bungalow`, `cottage`,
`farm`, `shop`, `pub`, `hotel`, `cafe`, `petrol_station`, `garage_workshop`, `church`, `chapel`, `school`, `hall`,
`campsite`, `caravan_site`, `industrial`, `public_building`, `ruin`, `other`. `notes`: storeys, colour, roof.

**furniture**: `bus_shelter`, `bus_stop_flag`, `street_lamp`, `telegraph_pole`, `road_sign`, `phone_box`, `post_box`,
`bench`, `milestone`, `marshal_post`, `tv_tower`, `grit_bin`, `footbridge`, `traffic_signals`.

**trees**: `canopy_over_road`, `trees_close` (trunks within 5 m), `trees_back` (beyond 5 m), `none`.

## Race day: people, marshals, race barriers, flags, race furniture (12 Dec 2026)

`data/raceday_survey.csv`: the same sheets read a second time, for what stands there only on race days. Same columns
as `data/roadside_survey.csv`, same confidence, placed by the same alignment model in every `merge`. 24 stretches of
5 km (12 a film), every sheet read; the stretch files are `work/raceday_out/<film>__<from>_<to>.csv` and `ingest`
adds them. All rows are SEEN. Reader: `pipeline/raceday.py`. Generators: `docs/crowds.md` ("From the films").

| kind | value | notes |
| --- | --- | --- |
| `people` | `<density>@<place>`: density `none`, `few` (1-3 per 20 m), `group` (4-10), `crowd` (over 10), `unclear`; place `verge`, `pavement`, `bank_top`, `wall`, `garden`, `behind_barrier`, `grandstand`, `field`, `building`, `junction`, `hillside` | continuous on both sides; spectators only, not marshals; `setback` = front row from the road edge |
| `marshal` | `marshals` (count in notes), `post`, `hut`, `medic`, `police` | points |
| `barrier` | `none`, `red_white_blocks`, `air_fence`, `straw_bales`, `padding`, `tyre_stack`, `sheeted_fence`, `boards`, `banner`, `crowd_barrier_yellow`, `crowd_barrier_grey`, `tape`, `unclear` | continuous on both sides; `height` and `setback` as for edges |
| `flag` | `flagpole`, `bunting`, `feather_flag`, `marshal_flag` | points or runs |
| `furniture` | `tv_tower`, `camera_platform`, `scaffold`, `stand`, `van`, `cars`, `tent`, `campsite`, `portaloo`, `big_screen`, `speaker`, `footbridge`, `gantry`, `burger_van` | points or runs |

What the films are: the 2023 lap looks like a practice or evening session (people on 10.6 % of side cells); the 2025
Harrison film is a solo-machine onboard (a Honda Fireblade; corrected 19 Dec 2026, it was called a sidecar here) that banks hard, so the outside of each bend is often out of frame (`unclear`) and
its screen reflects the fairing (red, white and blue patches the surveyors ignored). Things seen ahead are placed
10 to 40 m beyond the frame label, so a row's station is good to about 20 m. Blue sheeted padding is logged as
`air_fence` at medium confidence where it could be sheeted bales.

`python tools/raceday_check.py build/lap` scores a build against these rows from its meshes (people present or
absent; barriers by class), per sector.

## After the survey

`python tools/film_survey.py ingest` adds new stretches' rows to `data/roadside_survey.csv` (and paint rows to
`data/road_paint_survey.csv`, race-day rows to `data/raceday_survey.csv`) and runs `merge`. Each stretch file is read
once (see "The committed survey is the source", below); `ingest --dry-run` shows what it would take. `coverage` reports the share of 10 m cells with an edge per side and
film. The generator then places edges from the survey first, then the map, then a rule (marked estimated), and every
build reports which.

## Alignment: where along the lap a row stands (12 Dec 2026)

A row's station comes from its film time, by one model per film, the same for both survey files. Nothing else moves
a row: no windows, no per-sector passes, no editing of stations in the two survey files.

**The model** (`tools/film_survey.py`, class `Alignment`): `station(t) = baseline(t) + correction(t)`.

- `data/film_alignment.csv` (film, video_s, label_m, station_m) is the **baseline**: the film time to station curve as
  it stood on 12 Dec, after the four accuracy passes, frozen. One knot per frame label (every 20 m; `label_m` is the
  station printed on the survey sheets, which the paint rows use), straight lines between. ESTIMATED between anchors
  (a speed model, then the sectors' shifts). It is only rebuilt (`baseline <film>`) to take in a newly surveyed film.
- `data/film_anchors.csv` (film, video_s, station_m, source, evidence) holds the **anchors**: at this film time the
  bike is at this station. Each anchor's difference from the baseline is spread in a straight line to the next
  anchor either side, so the curve passes through every anchor and a new anchor moves only the rows between its two
  neighbours. `source`: `checked` (seen in a frame against a mapped junction, building or bridge), `junction` (a
  junction row that stands on a mapped mouth, held as placed or matched in order; not seen in a frame), `carried`
  (2025 film: a shift read from the 2023 film and laid on this film's rows), `estimated`, and `candidate`
  (recorded, not applied).
- `merge` re-places every row of the three files from its film time (except locked rows, below) (paint rows: frame label, then film time, then
  station; give-way rows then snap to the nearest mapped mouth on their side within 40 m), prints how far rows
  moved per sector, and runs the check below. Run twice it moves nothing. If an anchor would make the film run
  backwards, `merge` stops and names the anchors near it.
- Two side files keep hand-placed rows where they are: `data/survey_additions.csv` and
  `data/paint_survey_additions.csv`. Rows of the survey files themselves whose stations were set by hand are locked
  (column `placed`, see "The committed survey is the source" below).
- `data/paint_survey_holds.csv` (film, video_s, station_m, hold_m, reason): metres by which paint rows are kept away
  from where the film's timing puts them. Empty since 12 Dec: the holds for sectors 2 and 3 (paint rows up to 185 m
  from the film's place, because those sectors moved only the roadside rows) were released, so the paint follows
  the anchors (docs/windows-findings.md, "For the Python pipeline"). Add a row only for paint that is known to
  stand apart from the film, with the reason.

**To add an anchor**: find the film time at which the bike is alongside something the map places (a junction mouth
of `build/lap/junctions.csv`, a mapped building, a bridge of `build/lap/landmarks.csv`), preferably with the other
film's frame at that station beside it; add one row to `data/film_anchors.csv` with the film, the time, the mapped
station, `checked` and what the frame shows; run `python tools/film_survey.py merge`; commit the anchors and both
survey files together. `merge --dry-run` shows what would move without writing.

**A scoped anchor without `merge`** (0.35.1, Laurel Bank cottage, video_2023 288.75 s = 13,902; history: since 15 Dec
a plain `merge` does this, see the next section): while the stretch files in `work/` and the committed survey
disagreed (about 150 rows), `merge` would have moved rows far from the anchor. The
anchor was added and only the 2023 rows between its neighbours (269.2 and 294.0 s) were re-placed by the new curve
(69 roadside, 28 race-day rows), with the hand-placed things that stood beside them moved by the same amount
(`data/sign_audit.csv` chevron and 50 terminal, `config/dressing.yaml` sign_pads own_pole 13,509 -> 13,476 R). Three
rows of `data/paint_survey_holds.csv` keep the paint where it was until a paint check (road paint untouched).

**Moving what is keyed to the rows** (T-108, 19 Dec 2026, `docs/film-anchors-applied.md`): an anchor change moves the survey rows, and with them every entry elsewhere that copied a row's station (kerb forms, ground strips, wall tops, edge heights, race-dressing audit, sign backs, config windows and keys). `python tools/film_rekey.py data --dry-run` and `config --dry-run` show what follows; without `--dry-run` they write and keep a ledger (`data/film_rekey_t108.csv`) that `undo` reverses; `prove --base <rev>` checks that each config window selects the same rows as before. Before the next anchor change, copy `data/film_anchors.csv` to a `*_before_*` file and point `BEFORE` and `LEDGER` in the tool at new names. Sign audit rows are drawn at their `map_station_m` and are not moved.

## The committed survey is the source: locked rows and the ingest ledger (15 Dec 2026)

Before 15 Dec about 150 rows of the three survey files stood where a person or a fix had put them, not where the
film's time puts them, and a plain `merge` would have moved them back (up to 212 m); `ingest` would also have re-added
18 rows that had been corrected in `data/` from their old stretch files in `work/`. The 0.35 car2022 merge had to
restore them by hand. Two rules now make the committed files the only source:

- **Locked rows.** The last column of all three files, `placed`: empty = `merge` places the row from its film time;
  `hand@<m>` = its stations were set by a person or a fix; `kept@<m>` = locked as it stood on 15 Dec, off the film's
  placement with no note saying why. `merge` never moves a locked row. `<m>` is where the film put the row's start
  when it was locked: when an anchor later moves the film under a locked row, `merge` names it ("the film's
  placement under them has moved ... film 11367 -> 11412"): look at it, and release it if the film is now right.
- **The ingest ledger** `data/survey_ingested.csv` (file, sha256, rows, taken, date): `ingest` reads each stretch file
  of `work/survey_out`, `work/raceday_out` and `work/paint_out` once and records it; a recorded file is never read
  again, so a row corrected in `data/` cannot come back from its stretch file. A recorded file that has changed since
  is named and skipped; `ingest --reingest <name>` takes the rows of it that the data lacks (by film, times, side and
  kind), on purpose. `ingest --mark-done` records the files already in the data without reading them (done on 15 Dec
  for the 67 stretch files then in `work/`).

Commands:

    python tools/film_survey.py merge --dry-run --list 20         # what would move (0 rows on 15 Dec), named
    python tools/film_survey.py lock --dry-run --list 50          # rows off the film's placement, to lock
    python tools/film_survey.py lock --tag auto                   # lock them: hand if the note says so, else kept
    python tools/film_survey.py unlock video_harrison --from 184 --to 209 [--file raceday]   # release; then merge
    python tools/film_survey.py ingest --dry-run                  # new stretch files and their new rows

**When you move a row by hand**: edit its stations, then run `lock` (it marks every row that differs from the film's
placement by more than 1 m; `--tag hand` by default) before changing any anchor. `lock` refuses to mark more than 300
rows at once (`--max`): that many means an anchor or the baseline changed and was not yet merged, not hand edits.
Rather than moving a row by hand, prefer an anchor: it moves every row of the stretch alike.

**Locked on 15 Dec** (staging-0.36, `lock --tag auto`, then one `merge` that moved 81 film rows by exactly 1 m,
the rounding left by 0.35.1's scoped Laurel Bank re-place; a `merge --dry-run` now moves 0 rows): roadside 24
(19 hand, 5 kept), paint 50 (4 hand, 46 kept), race day 80 (11 hand, 69 kept). Kept rows to look at, where the
film's placement now differs most: the 2025 film's race-day rows from the Hawthorn to Ballacraine (184-208 s, 69-212 m
ahead of the film; they predate the 12 Dec km 12 anchors and look stale); the 2023 film's race-day and paint rows
from Keppel Gate to Creg-ny-Baa and the Nook (1,119-1,238 s, up to 56 m; the roadside rows there follow the anchors,
the paint was kept by the road-paint rule). Release them with `unlock` in a build that checks them against the films.
A proof run with a scratch anchor (video_harrison 195 s, +60 m) re-placed the 22 film rows between its neighbours,
moved no locked row and named the 7 kept race-day rows under it. Tests: `tests/test_film_survey_locks.py`.

**Kept rows settled** (15 Dec, `docs/survey-kept-audit.md`): each of the 120 was checked against its film frame,
the anchors and the map. 116 released (the film's placement is right: they predated the km-12, Kate's Cottage, Nook
and Guthrie's anchors), 3 made `hand` (they abut a hand fix), 1 fixed by hand (Greeba Bridge: a stop line on the
Mill Road mouth, 10,578). One `merge` moved the 116 (2025 film at the Hawthorn-Ballacraine up to 212 m back; 2023
film Keppel-Creg and the Nook paint and race-day rows 1-72 m on; every paint move listed there); `merge --dry-run`
then moves 0. No `kept` row is left: 38 rows locked, all `hand`.

**The check** (`pipeline/survey_alignment.py`; in every `merge`, in `film_survey.py check`, and in every build from
`Scenery.build`): each film's `junction_road` rows against the mapped mouths on their side, and its `building` rows
against the mapped footprints on their side (0 where they overlap, otherwise the gap along the road); med and high
confidence rows only. It prints, per film, the median, 90th percentile and worst offset and every row over 40 m, and
writes `build/<section>/survey_alignment.csv` (per film and kilometre: rows, median, worst, where, the same for
junctions and buildings alone, unmatched rows, status). A kilometre whose median over three rows or more is above
`scenery.survey_alignment.fail_m` (40 m) FAILS: `merge` exits with an error and the build stops
(`strict: false` only logs it). A single row over 40 m is a warning: a row to look at, or a thing the map has
elsewhere.

In a town the nearest mouth or footprint is never far, so rows 90 m out can each read as 10 m. The check therefore
also slides each kilometre's rows along the road (up to 200 m either way): if they would fit the map clearly better
somewhere else, it says so ("the 9 rows fit the map better 70 m further on") and the csv carries it as `drift_m`.
That is a warning, and a FAIL when the slide is over 40 m, saves 10 m of mean offset and rests on twelve rows or
more. Run on the survey as it stood before the accuracy passes it names kilometres 5, 7, 10, 22, 23, 24 and 37, which
the sectors then corrected by hand. It cannot see a stretch with no mapped building or road junction (Barregarrow,
the Mountain), nor the last 20 m; that is what checked anchors are for.

State on 12 Dec: 2023 film 127 anchors (103 checked), junction rows a median 5 m from the map; 2025 film 56 anchors
(23 checked, 24 carried), junction rows a median 9 m. Not checked in the 2025 film: Greeba Castle to Greeba Bridge,
Sulby to Ramsey (carried shifts), the Mountain between its footbridges. Open warnings: 2023 film, 9.2-9.9 km (the
rows fit the map better 70 m further on; sector 1 noted the placement between its anchors at 8.0 and 10.6 km as
unchecked); 2025 film, Crosby (8 rows, weak).
