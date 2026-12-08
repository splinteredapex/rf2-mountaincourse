# Trackside dressing (v12)

`pipeline/dressing.py`, knobs in `config/dressing.yaml`, models in `pipeline/street_furniture.py`.
It runs inside the scenery build after the mapped walls, canopy hedges and film-logged items, so it only
fills what is still empty. `build/lap/dressing_items.csv` lists every item: kind, station, side, source.

Source column: **map** = OpenStreetMap / Overture point or line; **rule** = placed by a rule
(ESTIMATED: right kind of thing for the place, not a surveyed position).

| Item | Source | Rule |
| --- | --- | --- |
| Telegraph poles + 2 overhead wires | rule; map poles within 60 m too | every ~58 m on one side of rural and village road, behind the boundary; none in towns or on the open Mountain; side per stretch in the config |
| Street lamps | rule | towns every 32 m (staggered both sides), villages 40 m; style by stretch: column (Douglas), swan-neck concrete (villages), heritage black (Ramsey), post-top (Mountain approaches) |
| Front garden walls, hedges | rule | where houses face the road within 28 m and the map has no boundary; render / stone / hedge by stretch; a driveway with pillars or a garden gate per house |
| Field gates | map track + rule | at the mouth of every mapped farm track or service road outside towns, 5 m in (70 % gated), or at the mapped gate on it |
| Grit bins, bollards | rule | grit bins at public junctions on hills and on the Mountain; bollard pairs at some town junction corners |
| Benches, bins, bollards | map | OSM points within 25 m |
| Bus stops | map | OSM stops get a flag and timetable case; benches / bins at some (rule) |
| Petrol forecourts | map place | Overture gas_station places within 45 m: canopy, two pump islands, plain fascia (no brand) |
| Pub / shop fascias | map | lettering strokes on the fascia (no real names) |
| Marshal posts | rule | at every named corner in data/pace_notes.csv, outside of the bend, unless one is logged within 250 m |
| TV towers | rule | 14 corners listed in the config, outside of the bend, 9 m back |
| Spectator enclosures | rule | 13 corners: grass bank, crowd barriers, gazebos, 70 m long |
| Padding | rule | bales round poles and lamps within 3-4 m of the road; bales along the outside wall of corners tighter than 45 m |
| Woodland depth | canopy data | crowns from the canopy-height map 120-150 m from the road (beyond that: far woodland blocks with the horizon terrain) as crossed cards (TreesFar); bracken and saplings under dense canopy within 60 m; scrub along wood edges |
| Buildings out of reach | map | buildings more than 12 m from the road edge are `BldBack`: visual only, no collision |

Performance: new kinds in `config/track.yaml` `performance`: Poles (solid, 700 m), Wires (250 m, High),
Spectators (700 m, Medium), TreesFar (2,600 m, High), BldBack (2,000 m). So Medium stays light.
