# rf2-mountaincourse

A data-driven build of the Snaefell Mountain Course (Isle of Man) for rFactor 2, made for The Sim Centre, Union Mills.

The track is **generated from data by script**, not modelled by hand. When better data arrives, the build is re-run
and everything follows the road.

**State, 17 Dec 2026:** build 0.36.0. The full 60.8 km lap loads and drives in rFactor 2 with AI and a working
race start. Heights come from recorded rides and drives; the roadside (walls, hedges, banks, buildings, signs, road
paint) is surveyed from onboard films every 10 m on each side. On the test PC (three 1440p screens) the lap averages
225 fps. The current work is getting more real-world data so the road's shape, camber and width are right
(`docs/real-world-data-plan.md`).

## Where to look

| For | Read |
| --- | --- |
| The rules of the project | `CLAUDE.md` |
| The current state | `docs/handoff.md` |
| Open work, and how sessions share it | `docs/tasks/README.md`, `python tools/tasks.py` |
| Where each section of the lap stands | `docs/sections.md` |
| Every doc, one line each | `docs/README.md` |
| Which data file, doc and generator own each topic | `docs/knowledge.md` |
| Build history | `docs/changelog.md` |
| How to build, check, export and install | `docs/build.md` |

## Layout

| Folder | Holds |
| --- | --- |
| `pipeline/` | The generators: road, scenery, landmarks, signs, paint, textures, AI line, game files |
| `tools/` | Checks and estimators: film survey and film check, view budget, offline renders, car-run analysis |
| `windows/` | Blender GMT export, ModDev install, the test bed, fps capture |
| `config/` | Settings and switches (`course.yaml` shape and scenery, `track.yaml` game settings, one file per area) |
| `data/` | Surveyed and measured inputs, keyed by station (distance along the road) and side |
| `assets/` | Our own and CC0 art |
| `tests/` | `python -m pytest -q tests` |
| `android-logger/` | The phone app that records drives ([android-logger/README.md](android-logger/README.md)) |
| `docs/` | Everything written down |

Not in this repository: recorded heights (`data/road_profile.csv`, `data/drives/`), downloaded open data
(`data/raw/`), partner logos (`private/`), film frames (`work/`), builds and captures (`build/`, `out/`). Without
the private files the build uses the 30 m open elevation and placeholder boards.

## Run it

`docs/build.md` has the full chain. In short:

```
pip install -r requirements.txt cairosvg
python pipeline/build_track.py lap        # then collision, horizon, sound, rf2_files, aiw, textures, cameras, package_files
python windows/build_mod.py --moddev      # Windows, Blender: game meshes and install (about 85 minutes)
```

`pilot` in place of `lap` builds the 5 km Union Mills test section. Every script takes `--config <course.yaml>`
(default `config/course.yaml`).

### Adding logged drives

```
python pipeline/import_drive.py run_YYYYMMDD_HHMMSS.zip   # once per run shared from the logger app
python pipeline/fuse_drives.py                            # all runs -> data/road_profile.csv
python pipeline/build_track.py lap                        # uses the drive profile where it exists
```

Runs can be partial, overlapping and in either direction; they are stitched and averaged.
See `docs/capture-guide.md` for how to drive them.

### Point-to-point tracks from your own drives

Any logged road can be built as a point-to-point track: the drive picks the roads and gives the hills, the map gives
the line. Courses like this live in `private/` (git-ignored) because they start and end at real places.
See [docs/point-to-point.md](docs/point-to-point.md).

## What is measured and what is not

- Layout, lap length and corner positions come from map data: 60.80 km traced against the official 60.72 km.
- Heights come from four shared bike rides and Chris's car runs, with a whole lap both ways; crests and dips are measured.
- 25 bends are banked as measured and 29 short bumps are built from the car's jolts (provisional). The crown, the other bends and
  most widths are **estimated**. This is the current work.
- The roadside is surveyed from films; offsets and heights of edges are mostly estimated.
- Everything is marked SEEN or ESTIMATED in the data's notes.

## Rules of the build

1. Every object is positioned by station (distance along the road) and offset (sideways).
   Nothing uses fixed world coordinates.
2. Tune only in `config/` and `data/`; generated files are never edited by hand.
3. Generated files (`build/`) and downloaded data (`data/raw/`) are not committed.

## Naming and licences

The mod is named "Snaefell Mountain Course", with no "TT" in its name. Real branding along the course (pub, shop and
venue signs, the grandstand and tower) is reproduced with permission; partner art beyond the boards in `assets/hoardings` is not in this repository.
Full source and licence register: `docs/data-sources.md`.

- Roads: OpenStreetMap contributors via Overture Maps, ODbL 1.0.
- Trees and hedges: Meta and World Resources Institute, High Resolution Canopy Height Maps, CC BY 4.0.
- Elevation: Copernicus DEM GLO-30. (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH
  2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved.
