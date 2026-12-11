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

## After the survey

`python tools/film_survey.py merge` re-places every row: junction mouths seen in the film are matched in order to
the junctions of `build/lap/junctions.csv`, giving an anchor every 150 m or so. `coverage` reports the share of 10 m
cells with an edge per side and film. The generator then places edges from the survey first, then the map, then a
rule (marked estimated), and every build reports which.
