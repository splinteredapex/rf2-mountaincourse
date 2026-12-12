# rf2-mountaincourse

A data-driven build of the Snaefell Mountain Course (Isle of Man) for rFactor 2.

The track is **generated from data by script**, not modelled by hand. When better data
arrives, the build is re-run and everything follows the road.

**State, 8 Dec 2026:** the full 60.8 km lap loads and drives in rFactor 2 with AI (build v12,
234 fps median on three 1440p screens). Heights come from four recorded laps; scenery, signs, road
paint, sound and crowds are generated. `docs/handoff.md` is the current to-do list and
`docs/windows-findings.md` the record of every test in the game.

## Run it

The full command chain, its inputs and run times are in `docs/handoff.md`, "Rebuild `build/lap` from
a clean checkout". The recorded heights and partner logos are private and not in this repository;
without them the build uses the 30 m open elevation and placeholder boards.

`pilot` in place of `lap` builds the 5 km Union Mills test section.

## The full lap

- One closed loop, built in one pass and written as 5 km sectors (`s01` to `s13`) so files stay a
  workable size. All sectors share one origin (the centre of the lap) and fit together exactly.
- The start line is at the Grandstand with a pit strip on the driver's left.
- Logged drives replace the open elevation wherever `data/road_profile.csv` covers the road, and
  fade back to it over 200 m at each end. Add a run, re-run the three commands, and that stretch
  of road, its verges and the terrain beside it follow.
- Turning the meshes into game files and one install file happens on Windows:
  [docs/windows-toolchain.md](docs/windows-toolchain.md).

### Adding logged drives

```
python pipeline/import_drive.py run_YYYYMMDD_HHMMSS.zip   # once per run shared from the logger app
python pipeline/fuse_drives.py                            # all runs -> data/road_profile.csv and .png
python pipeline/build_track.py pilot                      # uses the drive profile where it exists
```

Runs can be partial, overlapping and in either direction; they are stitched and averaged.
See `docs/capture-guide.md` for how to drive them. `pytest` checks the fusion against simulated runs.

The traced lap is 60.80 km against the official 60.72 km (+0.13 %).

All settings (road width, mesh density, section limits) are in `config/course.yaml`.
Getting the pilot into the game by hand is described in `docs/windows-steps.md`.

## Point-to-point tracks from your own drives

Any logged road can be built as a point-to-point track: the drive picks the roads and gives the
hills, the map gives the line. Courses like this live in `private/` (git-ignored) because they
start and end at real places. See [docs/point-to-point.md](docs/point-to-point.md).

Every script takes `--config <course.yaml>` (default `config/course.yaml`).

A `scenery:` block in the config adds an automatic scenery layer from OpenStreetMap: buildings,
ground types, pavements, walls, hedges, trees, side roads and street furniture. See [docs/scenery.md](docs/scenery.md).

## Recording the course from a car

`android-logger/` is an Android app that logs GNSS (phone, or an RTK receiver), motion sensors and
marked points while you drive. Install and driving steps: [android-logger/README.md](android-logger/README.md).
Import a run with `python pipeline/import_drive.py <run>.zip`.

## What v1 is and is not

- Layout, lap length and corner radii come from map data and are accurate to a few metres.
- Heights come from 30 m data that includes treetops and roofs, so the road profile is heavily
  smoothed. Hills are right; crests, dips, bumps and camber are **not real yet**.
- Road width is a placeholder by road class (7.3 m on the A roads). Crossfall is a constant 2.5 % crown.
- The route takes the old-road dip at Governor's Bridge, as the races do.
- Scenery is automatic from map data: plain-coloured blocks, no textures yet.
- No AI line, terrain data file or game meshes yet. See docs/windows-toolchain.md.

## Rules of the build

1. Every object is positioned by station (distance along the road) and offset (sideways).
   Nothing uses fixed world coordinates.
2. Hand-made assets live in their own folder and are never overwritten by a rebuild.
3. Generated files (`build/`) and downloaded data (`data/raw/`) are not committed.

## Naming and licences

The mod is named "Snaefell Mountain Course". It does not use the TT name, logos or event branding.

- Roads: OpenStreetMap contributors via Overture Maps, ODbL 1.0.
- Trees and hedges: Meta and World Resources Institute, High Resolution Canopy Height Maps, CC BY 4.0.
- Elevation: Copernicus DEM GLO-30. (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH
  2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved.
