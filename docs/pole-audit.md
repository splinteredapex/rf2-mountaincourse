# Pole audit: telegraph and power poles and their wires (14 Dec 2026)

Review of 0.21.0 (summary 3, plan item 4): "489 telegraph poles and 29 power poles are still placed by rule", on the
left from the Grandstand to Crosby, where the films show them on the right, and in mid-view at Crosby, Cronk-y-Voddy
and Rhencullen, where the films show none. The furniture audit (`docs/furniture-audit.md`) left poles out.

Evidence: `data/pole_audit.csv` (one row per pole of the 0.21.0 lap build, plus one per pole the films show and the
build lacks, with its verdict and the film evidence). Tool: `tools/pole_audit.py` (`osm`, `inventory`, `audit`,
`strip`, `sheet`). Strips, sheets and before/after renders are in `out/pole_audit/` in the main checkout (not committed).

## Method

1. **Inventory.** Every pole of the 0.21.0 lap build (`out/backup/build_lap_v0.21.0`: `dressing_items.csv`,
   `placements.csv`, `build_info.yaml`, and the roadside-log rows the scenery draws):

   | poles | generator | source |
   | --- | --- | --- |
   | 489 telegraph poles | `dressing.poles` | rule: one every 58 m (+-6), on the left 0-16.3 km, 22.8-28 km and 37-41.3 km and 55.3-60.3 km, on the right 16.3-22.8 and 28-37 km; not in towns or on the Mountain; 8.5 m timber with a 1.4 m cross-arm; two wires between neighbours |
   | 29 power poles | `dressing.poles` (`map_lines`) | OSM `power_pole` / `utility_pole` points 2-60 m off the road, wires to the nearest within 90 m |
   | 5 power poles | `scenery.FURNITURE` | the same OSM points within 15 m of the edge: drawn a second time on top of the dressing's |
   | 47 telegraph poles | `scenery._log_items` | old roadside log (`data/roadside_reference.csv`): 5,700-5,950 R and 16,300-17,350 both sides every 55 m, two single 2008-guide poles (10,700, 58,200) |
   | 21 telegraph poles under pads | `dressing.film_padding` | race-day survey pads whose notes say "pole" (SEEN) |

   The map (`tools/pole_audit.py osm`, `out/pole_audit/osm_poles.csv`): only 28 OSM poles stand within 60 m of the
   course (of 3,914 on the island), 6 mapped 11 kV lines cross it (13,021, 16,667, 19,498, 21,452, 25,020, 56,119) and
   3 cables (22,242, 37,530, 38,843).

2. **Film pass.** The survey logged poles only where the surveyor noticed them (162 `telegraph_pole` rows, 136 med or
   high). So the whole lap was read again for poles and wires, per side, from frames cut at the true station
   (`film_survey.Alignment.time_at`): the 2023 film every 100 m from 0 to 40.4 km and 55.2 to 60.7 km and every 150 m
   on the Mountain (64 pages of nine), and the 2025 film every 200 m, 50 m offset from the 2023 frames (27 pages,
   corroboration: the 2025 camera is a low cockpit view that rolls with the bike, but the wires show against the sky).
   Wires against the sky give a line away 100 m or more ahead, so a line is hard to miss at 100 m spacing; a single pole
   between frames can be, and the survey rows fill those.

3. **Verdicts** (`tools/pole_audit.py audit`): a pole is `keep` where it stands in a pole line the strips show
   (`poles.film_lines`), within 30 m of a survey pole row on its side, within 15 m of a race-day pad round a pole, or
   is a map pole at least 20 m off the road (a background line: the films show distant lines, not each pole); else
   `wrong_side` where the films show a line on the other side; else `remove` (the strip pass read every stretch). A
   pole the films show with none built within 30 m (survey rows) or within 0.6 x spacing (the lines) is `missing`.

## What the films show

Pole lines (both films where noted; `config/dressing.yaml` `poles.film_lines` has each with its film times):

| stretch | side | what (SEEN) | 0.21.0 rule |
| --- | --- | --- | --- |
| 5,560-7,060 Ballagarey, Glen Vine | R | timber poles, wires, the lanterns hang on them (2023 144.3 s) | left |
| 8,060-8,170 Crosby to the Highlander | R | poles, wire | left |
| 10,110-10,680 Ballacraine approach | L | wires, timber pole at 10,600 | left |
| 10,990-11,820 Greeba | L | concrete and timber poles every 40-50 m, red pads on race day | left |
| 17,240-17,720 Cronk-y-Voddy to Handley's | R | poles in the hedge, wire across at 17,463 | right |
| 20,110-20,250, 20,960-21,350 | L | poles and wires | right |
| 22,520-22,820 Kirk Michael approach | L | poles | left |
| 24,400-25,050, 25,430-25,560 Kirk Michael to Rhencullen | R | poles and wire | left |
| 27,340-28,720 Ballaugh | R | poles and wires through the village | left to 28,000, then right |
| 30,280-30,660 | L | timber poles | right |
| 32,400-33,620 Sulby | L | poles, stay wires, red pole bases | right |
| 34,250-35,560 Ginger Hall to Kerrowmoar | L | poles and wires | right |

About 9.5 km of the 60.7 km lap. **No pole line** beside the road (both films): the Grandstand to Braddan and Union
Mills (lamp columns only), 2.6-5.5 km, Crosby village, 8.3-10.1 km, Glen Helen and Sarah's Cottage (11.9-16.2 km), the
Cronk-y-Voddy straight (16.2-17.2 km: open fields, nothing in the sky), 17.8-20.1 km, Kirk Michael village, 25.6-27.3
km, 28.8-30.2 km, 30.8-32.3 km, Sulby Glen to Ramsey (35.6-41.3 km), the Mountain (fence posts and white marker posts
only; tram poles at the Bungalow) and Brandywell to the finish (55.2-60.7 km; one line crosses at 56,118). Wires
across the road at 6,400, 10,720, 16,667, 17,463, 21,452, 25,020, 27,400 and 56,118 (five agree with mapped 11 kV
lines). Single poles off any line come from the survey rows (37 kept, e.g. 1,720 R, 3,148 R, 4,110 R, 15,475 R).

Types (ESTIMATED from the frames, 2023 film 144.3, 230.3, 573.0, 653.6 s): low-voltage and telephone poles, timber with
a short bracket, 8 m (most lines); Ballaugh timber with a cross-arm, 9 m, three wires; Greeba concrete (survey 11,244 L
and 11,542 L). Pole types and heights are the least certain part: at 480 px the strips show the line, not the head.

## Counts (0.21.0 lap build, `data/pole_audit.csv`)

| poles | built | backed by the films (`keep`) | false: none there (`remove`) | false: wrong side | 
| --- | --- | --- | --- | --- |
| rule (`dressing.poles`) | 489 | 50 | 367 | 72 |
| roadside log | 47 | 12 | 32 | 3 |
| map (OSM; 5 drawn twice) | 34 | 22 (10 of them background, 20-60 m off) | 8 | 4 |
| under race-day pads | 21 | 21 | | |
| **all** | **591** | **105** | **407** | **79** |

**Missing**: 155 poles the films show with none built near (85 survey poles, 70 more along the seen lines).

After (`poles.mode: film`; the plan for the whole lap, `tools/pole_audit.py audit plan`, `out/pole_audit/audit_after_plan.csv`):
258 poles (205 along the 14 lines, 37 single survey poles, 16 map poles kept) against 591, all `keep`; 4 survey rows
stay unbuilt on purpose (two "pole with lamp", drawn as lamps by the lamp audit; a sign pole at 36,917; the Bungalow
tram pole). The Glen Vine lanterns (lamp run 5,760-6,600 R, `style: pole`) now hang on the line's poles instead of on
11 poles of their own.

## The fixes (each switchable)

- `dressing.poles.mode: film` (rule = 0.21.0): `pipeline/dressing.py poles_from_films`: the lines at their spacing, the
  survey's single poles at their set-back, a pole each side of every crossing, wires between neighbours (no span over
  `max_span_m` 80 m); the map's poles only 20 m or more off the road (`map_far_m`) or with a film pole within 30 m.
  Lines and crossings are SEEN; each pole's station along a line ESTIMATED (+-spacing / 2).
- Poles slide up to 12 m off the mouths of roads that really leave the course (`junc`), not off every mapped road
  within 9 m of the edge (`sc.mouth`, which refused 25 of 27 Glen Vine poles in the first section build).
- A race-day pad round a pole is that line's pole: `film_padding` draws it and the wires run to it (no second pole).
- `lamps` `style: pole` lanterns hang on a film pole within reach (`lamps_on_film_poles`).
- `scenery.log_skip_features` += `telegraph_pole` (the old log's 47 poles); `scenery.furniture_skip: [power_pole]` (the
  5 OSM poles the scenery drew on top of the dressing's).
- Pole models: `lv` (timber, bracket, 8 m), `hv` (timber, 1.4 m cross-arm, 9 m, as before), `concrete` (`poles.types`).

Frame rate: poles fall from 591 to 258 and wire spans from about 470 to about 230 on the lap (a pole is 13 faces,
a wire 8 faces per strand), all in the existing `Poles` and `Wires` instances: no new objects, no alpha (the wires
are opaque `trim_black` strips 36 mm wide).

## Before and after (section builds, `out/pole_audit/compare_*.jpg`)

Seven section builds, each built twice: before (`poles.mode: rule`, the log's poles and the scenery's OSM poles as
0.21.0) and after (this branch). Each sheet: render before, render after (`tools/render_offline.py`, default camera),
then the 2023 and 2025 films at the same true station. Poles per section, audited the same way:

| section | render(s) | before: keep / false / missing | after: keep / missing | scenery faces before -> after |
| --- | --- | --- | --- | --- |
| 4.4-6.6 km | 4,850 (fields), 6,150 (Glen Vine) | 10 / 23 / 13 | 26 / 0 | 364,840 -> 364,154 |
| 7.6-8.6 km | 8,000 (Crosby to the Highlander) | 1 / 10 / 3 | 4 / 0 | 290,710 -> 289,962 |
| 10.6-11.8 km | 11,150 (Greeba) | 21 / 2 / 4 | 26 / 3 | 229,376 -> 229,008 |
| 16.0-17.8 km | 16,450 (Cronk-y-Voddy straight), 17,350 | 10 / 34 / 10 | 18 / 0 | 250,829 -> 250,625 |
| 25.0-26.3 km | 25,900 (Rhencullen) | 1 / 15 / 4 | 6 / 0 | 189,698 -> 188,874 |
| 26.9-28.4 km | 27,800 (Ballaugh) | 10 / 10 / 12 | 24 / 0 | 268,763 -> 268,513 |
| 31.9-33.2 km | 32,600 (Sulby) | 7 / 7 / 14 | 23 / 0 | 360,136 -> 359,839 |

Faces fall in every section (-0.1 to -0.4 %); objects are flat (+-4: the `Poles` and `Wires` pieces move between
cells). Seen in the sheets: the two 8.5 m poles in mid-view on the Cronk-y-Voddy straight (16,450) are gone, as in both
films; at Glen Vine the line and its lanterns stand on the right with wires along it, as in the 2023 film (143.6 s);
Ballaugh's line runs on the right through the village. At Sulby (32,600) the line is hidden by the trees in both the
render and the films. Greeba keeps 3 poles short (no room between the buildings and the wall; `poles_no_room`).

Renderer notes (not the track): the section builds take their textures from the 0.21.0 lap build, so the road renders
near-white where its section maps are missing; the wires cast thin shadows on the road (EEVEE; in the game the wires
are in the `Wires` instance, which the shadow settings decide).

## Still to do

- Pole heads: the strips show the lines, not the heads. A close look at 2023 frames at full resolution, one per line,
  would settle cross-arm or bracket, transformer poles (Ballaugh 27,900 R: a double pole) and stay wires.
- Single poles between the 100 m frames that the survey did not log (most likely in the hedges of 18-20 km and
  25.6-27.3 km): a 20 m pass of those stretches would find them.
- Greeba: 3 line poles find no room (`poles_no_room`); move them onto the wall line if the films show them there.
- Drop wires from the poles to the houses (Glen Vine, Ballaugh) are not drawn.

## Line ends re-read at 20 m (14 Dec, review-v0.23.0 4)

Each of the 14 lines' ends was cut from the 2023 onboard every 20 m for 160 m either side (17 frames per end, at true
stations through `film_survey.Alignment`; sheets in the session scratchpad, not committed). Moved (SEEN: the first or
last pole in the frames; ESTIMATED: +-10 m):

| line | was | now | frames |
| --- | --- | --- | --- |
| Glen Vine | 5,560-7,060 R | 5,590-5,930 R, **5,985-6,090 L**, 6,100-7,020 R; crossings 5,958 and 6,100 | 5,960 lamp pole L, 6,060 blue-padded lamp pole L, 6,160/6,200 lamp poles R, none past 7,020 |
| Crosby to the Highlander | 8,060-8,170 R | 8,070-8,215 R | poles beside the camera at 8,070, 8,110, 8,150, 8,200 |
| Ballacraine approach | 10,110 L | 10,160 L | none 9,950-10,110 |
| 20.1 km | 20,110-20,250 L | 20,065-20,330 L | first at 20,050 frame, poles to the chapel junction |
| 21 km | 20,960 L | 20,985 L | first pole about 20,985 |
| Rhencullen | 24,400-25,050 R | 24,700-25,050 R | clear sky on the right 24,420-24,580; first poles 24,600-24,700 |
| Ballaugh | 27,340 R | 27,380 R | first pole beside the camera at 27,380 |
| Quarry Bends approach | 30,280-30,660 L | 30,230-30,720 L | poles beside the camera at 30,230 and 30,600; last about 30,715 |

Agree within half a spacing, or hidden by trees (unchanged): Greeba (both ends), Cronk-y-Voddy to Handley's,
21,350, Kirk Michael approach, 25,050, 25,430-25,560, 28,720, Sulby (32,400; 33,620 last seen about 33,540), Ginger
Hall to Kerrowmoar. The Glen Vine lanterns follow the poles (lamp runs split the same way). The single survey pole at
24,406 R stands behind the wide verge (setback 5+), its wires across to the left. Line poles 198 -> 196.
