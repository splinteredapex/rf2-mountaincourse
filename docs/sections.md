# Sections: where each stretch of the lap stands

**Generated** 2026-12-18 by `tools/section_report.py`; do not edit. Sections and Chris's verdicts are in `data/sections.csv`.

Film check: v0.39.1. Frame rate: drive_20261218_2056_20261218_2056.

| Section | km | Edges agree % | Runs wrong | Bends banked / held | Short bumps | Film width rows | Lowest 1 % fps | Chris's verdict | Open tasks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1A Grandstand to Braddan Bridge | 0.0-2.8 | 94.5 | 2 | 0 / 0 | 1 | 3 | 99 | road texture and worn paint good; fix Jubilee Oak wall, trees as slats, hedges blocky, fps 2.0-2.5 km (99) (0.39.1) | T-002, T-011, T-019, T-033, T-034, T-044, T-048, T-055, T-056, T-057, T-087 |
| 1B Union Mills to Crosby | 2.8-7.8 | 97.1 | 1 | 0 / 3 | 5 | 4 | 134 | fix 40 mph signs at Union Mills, the Crosby pub, far scenery popping after Ballagarey, the Greeba bend sign (0.39.1) | T-007, T-011, T-019, T-042, T-086 |
| 1C Highlander to Ballacraine | 7.8-12.3 | 96.1 | 1 | 2 / 2 | 2 | 6 | 116 | fix barriers sunk at Ballacraine, stray gate piers, brown gates (0.39.1) | T-003, T-007, T-009, T-011, T-042, T-082 |
| 2A Ballaspur to Creg Willey's | 12.3-16.1 | 96.3 | 2 | 2 / 4 | 0 | 14 | 112 | fix Black Dub branding (still), shrubs popping in; 13-14 km fps now passes (112) (0.39.1) | T-002, T-003, T-007, T-042, T-045, T-046, T-056, T-057 |
| 2B Cronk-y-Voddy to Westwood | 16.1-22.7 | 98.2 | 0 | 1 / 4 | 2 | 0 | 120 | fix the 50 mph signs at Cronk-y-Voddy (0.39.1) | T-003 |
| 2C Kirk Michael to Ballaugh Bridge | 22.7-27.5 | 95.7 | 1 | 0 / 0 | 1 | 0 | 128 | sea colour and horizon brilliant into Kirk Michael (0.39.1) | T-011, T-042 |
| 3A Ballacrye to Sulby Bridge | 27.5-32.3 | 96.7 | 3 | 0 / 3 | 3 | 0 | 127 | fix lone speed limit signs, hedges (0.39.1) | T-011 |
| 3B Ginger Hall to Ramsey | 32.3-38.5 | 96.7 | 2 | 1 / 1 | 4 | 0 | 111 | fix the bump leaving Parliament Square, the petrol station, Ramsey school, the famous house before Ramsey (0.39.1) | T-003, T-007, T-011, T-035, T-042, T-047, T-054, T-056, T-057, T-068, T-080, T-086 |
| 4A Ramsey Hairpin to Guthrie's | 38.5-44.0 | 98.3 | 1 | 5 / 7 | 4 | 0 | 118 | fix the Gooseneck's see-through inside, Mountain signs, shrubs off the Mountain (0.39.1) | T-003, T-029, T-052, T-077, T-084 |
| 4B Mountain Mile to the Bungalow | 44.0-50.0 | 99.0 | 2 | 6 / 5 | 4 | 0 | 171 | fix marker posts on the right, doubled wire fences and gaps, the Black Hut gate, shrubs off the Mountain (0.39.1) | T-003, T-029, T-052, T-084 |
| 4C Hailwood's Height to Creg-ny-Baa | 50.0-55.6 | 99.4 | 1 | 3 / 2 | 1 | 0 | 153 | fix buildings floating on the sea from Kate's Cottage, Creg-ny-Baa walls and back road (0.39.1) | T-003, T-029, T-052, T-084, T-085 |
| 4D Brandish to the Grandstand | 55.6-60.8 | 96.5 | 4 | 5 / 2 | 2 | 0 | 128 | fix Johnny Watterson's junction, Signpost give-way markings (0.39.1) | T-003, T-011, T-019, T-028, T-036, T-037, T-057, T-066, T-081 |

## Reading it

- **Edges agree** says the *kind* of edge (wall, hedge, bank, open) is what the film shows. It does not judge how the edge looks: a flat, badly coloured bank still agrees. So a high figure is "checked", not "validated".
- **Runs wrong**: stretches of 30 m or more whose edge does not agree.
- **Bends held**: banking measured but not good enough to build (`docs/car-run-20261216.md`).
- **Film width rows**: the 2011 roof-camera widths (`data/road_width.csv`). None means the width there is a class width or a film-majority stretch (`road.width_sections`), ESTIMATED.
- **Lowest 1 % fps**: the worst 500 m on the test PC; the floor is 110 (`docs/fps-run.md`).
- **Open tasks** lists only tasks tied to the section; lap-wide ones are on the board (`python tools/tasks.py`).
