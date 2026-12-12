# Paint survey: every marking on the road, continuously, from the 2023 film

Chris, 11 Dec 2026: paint can change every few metres (give-way lines, double whites, keep-clear hatching, stop lines,
double yellows), so it is surveyed continuously along the whole lap, like the roadside survey (`docs/film-survey.md`),
not sampled. Source: the 2023 onboard (`work/video_2023`), whose camera sits behind and above the rider and sees the
road surface well. The Harrison 2025 film (screen-mounted, low) is only a check where the 2023 view is blocked.

## What to read

`work/video_2023/survey/sheets/sheet_NNNNN.jpg`: six frames, 20 m of lap apart (120 m a sheet), each labelled with its
approximate station (metres from the start line along the lap) and film time. Single frames, larger:
`work/video_2023/survey/frames/s_NNNNN.jpg` (NNNNN = station). Each frame shows the road from under the bike to 40-60 m
ahead, so consecutive frames overlap and every metre of road surface is seen at least twice. Left and right are as
the rider sees them (race direction). Frames and sheets stay in `work/`; only our own rows are committed.

**Placing a marking:** a frame labelled S shows the road ahead of S. Estimate how far ahead a marking is, using the
dash rhythm as a ruler (UK sizes, `docs/road-paint.md`): lane dashes 3 m paint + 6 m gap (9 m cycle; 2 m + 4 m in
towns); warning dashes 6 m + 3 m (9 m cycle; 4 m + 2 m in towns); broken edge lines 1 m + 1 m. A marking about 30 m ahead of frame S is at S + 30. Use the frame
where the marking is nearest to the bike (closest is most accurate). Aim for +/- 10 m.

## Rows (one CSV per stretch: `work/paint_out/video_2023__<from>_<to>.csv`)

Columns: `station_from_m,station_to_m,t_from_s,t_to_s,kind,side,value,colour,confidence,notes`

One row per run of the same marking on one line position; a new row whenever it changes (a dash type change, a
double white starting or ending, an edge line stopping at a gateway). The **continuous** kinds (`centre`,
`edge`, `yellow`) must cover every metre of the stretch on each of their positions: use `unclear` when the frame
cannot show it (a vehicle, glare, dust on the lens), never leave a gap. **Point** kinds are one row each with
`station_to_m` = `station_from_m` (or a short span for a box or a hatched area).

| kind | side | value |
| --- | --- | --- |
| `centre` | `C` | `none`, `lane_dashes` (short dash, long gap), `warning_dashes` (long dash, short gap), `double_solid`, `solid_L_broken_R` / `broken_L_solid_R` (a double line, solid on the left or right of the pair as the rider sees it), `hatch` (central hatched area between two lines; notes: border solid or broken, width), `lane_line` (between two lanes going the same way), `worn`, `unclear` |
| `edge` | `L`, `R` | `none`, `solid`, `broken` (edge-of-carriageway dashes, e.g. across a gateway or a layby), `worn`, `unclear` |
| `yellow` | `L`, `R` | `none`, `single`, `double`, `zigzag` (school/zebra keep-clear), `unclear` |
| `give_way` | `L`, `R`, `C` | a side road's mouth: `give_way_line` (double broken line across the mouth), `stop_line` (single solid line, usually with STOP), `none` (mouth with no line); notes: what the side road is, triangle yes/no. `C` = across the course itself (Quarterbridge, Signpost...) |
| `crossing` | `C` | `zebra`, `signal_stop_line` (traffic signals), `pelican_zigzag` |
| `hatch` | `L`, `R`, `C` | `ghost_island` (hatched area shielding a right turn), `chevron` (solid-bordered chevrons), `keep_clear_hatch`, `edge_hatch` (hatched area along one edge); notes: length, border |
| `box` | `C` | `yellow_box` (criss-cross box junction), `keep_clear_word` |
| `word` | `L`, `R`, `C` | text in `notes` exactly as painted: `SLOW`, `STOP`, `KEEP LEFT`, `LOOK RIGHT`, `BUS STOP`, `KEEP CLEAR`, a speed number in a roundel |
| `arrow` | `L`, `R`, `C` | `deflection` (bend-ahead or merge arrows on the centre line), `turn_left`, `turn_right`, `ahead`, `ahead_left`... |
| `bay` | `L`, `R` | `bus_stop` (yellow box with BUS STOP), `parking` (white parking bay lines), `loading`, `taxi` |
| `surface` | `L`, `R`, `C`, `B` | coloured or textured road surface: `red`, `buff`, `green`, `grey_antiskid`, `patch` (darker repair patch, if big), `cobbles`; span covers its length |
| `studs` | `C`, `L`, `R` | `cats_eyes` (reflective road studs visible) |
| `race` | `L`, `R`, `C` | race-only paint: `start_line`, `grid_box`, `pit_lane_line`, `painted_kerb` (kerb striping), `white_line_marker` (braking or apex marks), `sponsor_paint` (describe the shape only; never copy a logo) |
| `other` | any | anything else, described in notes |

`colour`: `white`, `yellow`, `red`, `green`, `blue`, `buff`, `black` (only for paint, not tarmac). `confidence`:
`high` (clearly seen), `med`, `low`. `notes`: short and factual (worn, fresh, faded, dash length if unusual).

## After the survey

1. `merge`: rows are placed by the same alignment model as the roadside survey (`tools/film_survey.py merge`,
   docs/film-survey.md "Alignment": frame label, film time, station), and give-way rows snap to the junction mouths
   of `build/lap/junctions.csv`. `data/paint_survey_holds.csv` can keep a stretch of paint away from the film's
   place (empty since 12 Dec: the paint follows the anchors).
2. Compare with the current paint (`data/road_markings.csv`, `build/lap/road_paint_items.csv`):
   right, wrong kind, wrong place, missing, extra. Written to `docs/reviews/road-paint-review.md`.
3. The survey becomes the paint source: `pipeline/markings.py` draws from it first, then the map, then rules,
   marked estimated, and every build reports paint coverage by source.
