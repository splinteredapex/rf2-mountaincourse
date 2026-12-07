# Point-to-point tracks from your own drives

Any road you have logged with the phone app can become an rFactor 2 point-to-point track.
The drive picks the roads and supplies the hills; the map supplies the line.

| From | Used for | Why |
| --- | --- | --- |
| OpenStreetMap (via Overture) | road line, junctions | phone GPS is only good to 4 to 10 m sideways |
| Your drive | which roads; height profile | barometer + GPS gives the hill shape to about ±0.5 m |
| Defaults | width by road class, 2.5 % crossfall | a phone cannot measure them |

## Privacy

Drives start and end at real places (home, work). Keep the course in `private/<name>/`,
which git ignores: config, imported drives, centreline and build all live there. Trim the ends
with `start_km` / `end_km` (negative = counted back from the end). Never commit or publish them.

## Steps

```bash
python pipeline/fetch_data.py                                   # once: roads + elevation
mkdir -p private/my-road && cp config/examples/point-to-point.yaml private/my-road/course.yaml
python pipeline/import_drive.py run.zip --out private/my-road/data/drives
# set route.from_drive.run in the config to the run's name, then:
python pipeline/route_from_drive.py --config private/my-road/course.yaml
python pipeline/fuse_drives.py      --config private/my-road/course.yaml
python pipeline/build_track.py oneway     --config private/my-road/course.yaml
python pipeline/build_track.py oneway_rev --config private/my-road/course.yaml
```

`route_from_drive.py` reports how far the drive sits from the traced line. Median 2 to 4 m is
normal phone GPS; a worst case over 15 m means it took a different road from the drive.

## Adding more drives

Import each new run into the same `data/drives/` and re-run `fuse_drives.py` and `build_track.py`.
Runs may go either way and may be partial. With 3 to 4 passes, lower `drives.final_smooth_m`
from 20 to about 6 to keep the short bumps; raise `elevation.min_passes` to 2.

## What the build does for town roads

- **Junction corners:** the map draws them as sharp vertices. `road.min_radius_m` opens them
  into a drivable arc on the inside line.
- **Mini roundabouts** mapped as tiny rings are crossed straight (`mini_roundabout_m`).
- **Tight bends:** the ground strip beside the road is narrowed on the inside so it never folds over.
- **Far terrain:** any 30 m cell the road crosses is dropped below the road and verge, so it never
  pokes through the surface.
- `scn_instances.txt` in each build lists an SCN Instance block for every mesh, ready to paste.
