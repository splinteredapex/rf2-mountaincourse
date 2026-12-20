# What the project knows: sources of truth by topic

Read this before modelling or researching anything, so nothing is done twice. It says, for each topic, which data
file is the truth, which doc explains it and which generator reads it. Keep it current: add or fix a row when a data
file, doc or generator is added.

Rewritten 15 Dec 2026 (framework review) from the 8 Dec version; the file and generator names were checked against
the repository that day. Related pages: `CLAUDE.md` (rules), `docs/handoff.md` (state), `docs/tasks/` (open work), `docs/README.md` (index of
every doc), `docs/decisions.md` (Chris's decisions), `docs/real-world-data-plan.md` (what data to get next).

## The road

| Topic | Data (truth) | Docs | Generator or tool |
| --- | --- | --- | --- |
| Course line, stations | `data/course_centreline.csv`; bend eases `config/course.yaml` `road.smooth_kinks`; spans where the course leaves the map line for a road of its own `road.reroutes` (T-037, the Nook lane); `data/centreline_v1.csv` is the first trace that older tables are keyed to | `docs/track-settings.md` "Corner positions", `docs/reviews/road-shape-v16s.md`, `docs/flow-check.md` | `route.py`, `restation.py`, `build_track.py` |
| Heights | `data/road_profile.csv` (PRIVATE: four shared rides and Chris's car runs; not in git), `data/car_profile_*.csv`, `data/road_curvature_measured.csv` (crests and dips from the car's accelerometer, `drives.shape`), `config/course.yaml` `drives` and `elevation` | `docs/car-run-20261216.md`, `docs/car-run-20261213.md`, `docs/capture-guide.md`, `docs/data-sources.md` "Shared rides" | `import_drive.py`, `import_gpx.py`, `fuse_drives.py`; checks `tools/check_heights.py`, `tools/car_run_*.py` |
| Bumps, crests, jumps | `data/road_events.csv` (films, commentary), `data/pace_events.csv` (guides), `data/measured_events_20261216.csv` (replaces the guessed crests where the road is measured, `elevation.measured_events`), `data/measured_bump_shapes.csv` (short bumps with their own size, `elevation.measured_bumps`, `tools/car_run_bumps.py`), `data/measured_bumps_*.csv` (jolts: places only); knob `elevation.event_g_scale` | `docs/pace-notes.md`, `docs/car-run-20261213.md` 3c | `build_track.py` |
| Crossfall, camber, banking | `data/crossfall.csv` (per map station, `status` use/held; rebuilt by `tools/crossfall_table.py` from `data/crossfall_measured_*.csv`), `config/course.yaml` `road.crossfall` (2.5 % crown, ESTIMATED) and the `road.crossfall_*` switches, `config/track.yaml` `camber` (adverse guide rows, ESTIMATED) and `camber.banking`. Since 17 Dec 25 bends are banked as measured (`data/crossfall_bends_20261216.csv`, `road.crossfall_bends`, `docs/car-run-20261216.md`). No per-10 m row acts (Bray Hill bottom, 1,815 m and the Braddan approach held: a restart, the Selborne tail, a lane artefact; body roll not pinned); the road is the crown and the guides, the guides' tilt rate-limited to 0.15 %/m (`road.guide_tilt_rate_limit`) | `docs/crossfall.md` (gates, results, how to add a run); `docs/reviews/road-shape-v16s.md` 2 | `build_track.py`, `road_crossfall.py`, `aiw.py`; measured by `tools/car_run_crossfall.py` |
| Width | `config/course.yaml` `road.width_sections`, `data/road_width.csv` (27 roof-camera rows) | `docs/reviews/road-shape-v16s.md` 3, `docs/film-2016-higgins.md`, `docs/film-2023-2017.md` | `build_track.py`, `video_measure.py` |
| Corner names and pace notes | `data/pace_notes.csv`, `data/corner_names_film.csv`, `data/corner_notes.csv` | `docs/pace-notes.md`, `docs/track-settings.md` | `course_notes.py` |
| Road paint | `data/road_paint_survey.csv` (continuous, from the films), `data/paint_survey_additions.csv`, `data/paint_survey_holds.csv`, `data/road_markings.csv`, `data/give_way_width.csv` | `docs/road-paint.md`, `docs/paint-survey.md`, `docs/film-2022-car.md` 6 | `markings.py` |
| Road surface, wear, grip | `config/surfaces.yaml`, `config/materials.yaml`, `config/track.yaml` `road_age`, `data/road_resurfaced.csv` | `docs/road-age.md`, `docs/textures.md`, `docs/track-settings.md`, `docs/reviews/road-surface-v16s.md` | `road_age.py`, `wear.py`, `tdf.py`, `surface_check.py` |
| AI line, pits, start, sessions | `config/track.yaml` | `docs/track-settings.md`, `docs/windows-findings.md` ("Lap distance 0", "pit boxes") | `aiw.py`, `rf2_files.py`; `tools/aiw_bisect.py` |

## Beside the road

| Topic | Data (truth) | Docs | Generator or tool |
| --- | --- | --- | --- |
| Film alignment (film time to station) | `data/film_anchors.csv`, `data/film_alignment.csv`, `data/film_jumps.csv`, `config/video_anchors.yaml`, `config/video_landmarks.yaml` | `docs/film-survey.md` "Alignment", `docs/video-reference.md` | `survey_alignment.py`, `video_reference.py`, `tools/film_survey.py` |
| Roadside edges, buildings, furniture per 10 m and side | `data/roadside_survey.csv` (the committed survey is the source), `data/survey_additions.csv`, `data/roadside_reference.csv` (older per-stretch log), `data/edge_heights_film.csv` | `docs/film-survey.md`, `docs/film-*.md`, `docs/scenery.md` | `scenery.py`, `film_buildings.py`; checks `tools/film_check.py`, `tools/accuracy_check.py` |
| Race-day barriers, boards, padding (and the people, now off) | `data/raceday_survey.csv` (Windy and Creg rows hand-set), `data/marshal_huts.csv` and `data/marshal_huts_survey.csv` (marshals' huts, 74 corners read, T-105 slice 5), `data/viewing_spots.csv`, `config/crowds.yaml`, `config/dressing.yaml` `race_day` | `docs/film-survey.md` "Race day", `docs/crowds.md`, `docs/race-dressing.md` | `raceday.py`, `crowds.py`, `life3d.py`; `tools/raceday_check.py` |
| Character per stretch (house types, walls, hedges, trees) | `data/scenery_style.csv`, `config/scenery_style.yaml`, `data/building_fronts.csv` | `docs/scenery.md` | `styles.py`, `house_types.py`, `house_detail.py` |
| Landmarks | `config/landmarks.yaml` | `docs/landmarks/` (one page per place), `docs/reviews/landmarks-top20.md`, `docs/model-makeovers.md` | `landmarks.py`, `landmark_models.py`, `landmark_pubs.py`, `landmark_fronts.py`, `quarterbridge.py` |
| Junction layouts (arms, kerbs, level, signals, side-road markings) | `data/junction_layouts.yaml`; `config/course.yaml` `scenery.junction_layouts` | `docs/junction-layouts.md`, `docs/junctions/` | `junction_layouts.py` |
| Hedges, banks, walls, verges | `config/course.yaml` `scenery`, `corridor`; `data/mountain_white_walls.csv`, `data/ivy_stone_base.csv` | `docs/scenery.md`, `docs/performance.md` "Near detail" | `hedgerow.py`, `hedgeart.py`, `mountain_walls.py`, `rough_verges.py`, `verdure.py` |
| Stone wall tops (copings), per run | `data/wall_tops.csv`; `config/course.yaml` `scenery.stone_walls` | `docs/stone-walls.md` | `stone_walls.py` |
| Trees and woods | canopy heights in `data/raw/` (not in git), `data/tree_kinds.csv` (kinds by run and side, from film), `config/course.yaml` | `docs/trees.md` (placement seeded by place since T-065: "Stable woods"), `docs/scenery.md`, `docs/textures.md` | `trees.py`, `leafart.py`, `tree_kinds.py`; `tools/plant_diff.py` (do two builds place the same plants) |
| Dressing (poles, lamps, gates, marshal posts) | `config/dressing.yaml`, `data/pole_audit.csv`, `data/furniture_audit.csv` | `docs/dressing.md`, `docs/pole-audit.md`, `docs/furniture-audit.md` | `dressing.py`, `street_furniture.py` |
| Signs | `config/signs.yaml`, `data/signs_manual.csv`, `data/sign_audit.csv`, `data/sign_audit_reverse.csv`, `data/direction_sign_audit.csv` | `docs/signs.md`, `docs/sign-audit.md`, `docs/direction-sign-audit.md` | `signs.py`, `sign_faces.py`, `sign_reverse.py` |
| TT corner boards | `data/corner_boards.csv`, `data/corner_board_audit.csv`, `data/corner_board_sketches.csv` | `docs/corner-boards.md` | `corner_boards.py` |
| Hoardings, branding, flags | `config/hoardings.yaml`, `config/branding.yaml`, `data/flags.csv`; partner art in `private/` | `docs/release.md`, `docs/textures.md` | `hoardings.py`, `adverts.py`, `branding.py`, `flags.py` |
| Far distance, moor, hill fog | `config/course.yaml` `horizon`, `mist`; `data/moor_scars.csv`, `data/lowland_scars.csv`, `data/far_land_colour.json` | `docs/far-view.md`, `docs/scenery.md` | `horizon.py`, `farland.py`, `moorart.py`, `fieldtint.py` |

## Look, sound, performance, package

| Topic | Data (truth) | Docs | Generator or tool |
| --- | --- | --- | --- |
| Textures and materials | `config/materials.yaml`, `data/ground_tint.csv`, `assets/cc0` | `docs/textures.md`, `docs/photo-textures.md` (CC0 scans by material, what was tried), `docs/pbr-materials.md`, `docs/texture-budget-plan.md` | `textures.py`, `texgen.py`, `materials_json.py`, `texbudget.py` |
| Lighting | `config/track.yaml`, `config/materials.yaml` | `docs/lighting-test.md`, `docs/track-settings.md` | `windows/ibl_switch.py` |
| Performance, draw distances, collision | `config/track.yaml` `performance`, `collision`; `config/perf_profiles.yaml` | `docs/performance.md`, `docs/fps-run.md`, `docs/reviews/rf2-capability-audit.md` | `rf2_files.py`, `collision.py`, `tools/view_budget.py`, `tools/fps_report.py` |
| Sound | `config/sound.yaml` | `docs/sound.md` | `sound.py`, `soundgen.py` |
| Cameras | `config/cameras.yaml` | | `cameras.py` |
| Version, loading screen, credits | `config/package.yaml` | `docs/release.md` | `package_files.py`, `tools/release_check.py` |
| Export and install | | `docs/build.md`, `docs/windows-toolchain.md` | `windows/build_mod.py`, `windows/export_gmt.py` |

## Reference material and what has been taken from it

- **Films** (all in `work/`, never committed; reference for observation only):
  2023 onboard (roadside and paint surveys, the film check's frames); 2025 Harrison onboard (second roadside
  survey, start line); 2022 slow road-car lap, pre-TT (third survey, 10 m frames, paint, roadside objects);
  2016 Higgins car record (speed per second, widths, flow); 2011 Subaru film (roof-camera widths, events);
  2023 360-degree trailing camera and 2017 "Learn the Course" (edge distances, paint); 2026 "TT Explained"
  (aerials). One doc each: `docs/film-*.md`, `docs/subaru-film-analysis.md`. Method: `docs/film-survey.md`.
- **Chris's recordings:** the whole lap both ways, 16 Dec (`docs/car-run-20261216.md`); car runs of 13 Dec, 12.9 km (`docs/car-run-20261213.md`); his laps in the game with
  captures (`docs/reviews/run-v16q-captures.md`, `docs/capture-review-0.19.2.md`, `out/capture/`).
- **Guides:** 2008 official circuit guide (text private), Hickman 2018 commentary, published rider and driver
  guides: codes in `docs/pace-notes.md`.
- **Photos:** Chris's landmark photos and screenshots (private); register of open photo sources
  `docs/photo-sources.md` (no Mapillary).
- **Open data and licences:** `docs/data-sources.md`.

## Known facts that are easy to get wrong

- Manx hedges: sod or stone banks 1-1.5 m (some 2-3 m earth banks), grass and gorse on top, hawthorn in places;
  garden hedges (privet, laurel) in Douglas, Glen Vine, Cronk-ny-Mona; no hedges on the Mountain (post-and-wire,
  short stone-faced banks); Kirk Michael and Ballaugh houses at the kerb.
- Trees: Sitka spruce, Douglas fir and pine in plantations, larch mostly lost; sycamore, ash, beech lowland; a
  third of ash thin and pale (dieback); gorse and heather not in flower in early June.
- Race-day padding seen in the films: red-white padded poles; white-wrapped, red-white or orange-wrapped bales;
  air fences red (Quarterbridge, Gooseneck), blue (Braddan, Sulby Bridge), white (Windy Corner), red-white
  (Keppel Gate). Barriers follow the films run by run (`docs/decisions.md`).
- The pit lane is on the driver's left at the Grandstand.
- A film's station comes from its alignment, not its frame's file name (`docs/film-survey.md`, "Looking up a place").
- The 2022 road-car film leaves the course at the Nook (about 59,535 m), and it is pre-TT: no race-day kit in it
  counts as evidence of absence.
- Captures taken with Windows HDR on are not colour evidence (Run 12).
- The test PC is faster than the rigs: about 110 fps there is the floor for 60 on the rigs, about 160 for 120
  (ESTIMATED, `docs/performance.md`, `docs/fps-run.md`).
- Phone GNSS gives no line or width (3-5 m sideways); phone barometers lag (crests land late unless
  corrected or driven both ways). The phone's accelerometer does give crossfall changes, but only driven both ways,
  only for features of about 3 % or more over 80 m or longer, and never the absolute crown (`docs/crossfall.md`).
  Fitting body roll on the course's own bends absorbs the banking (MEASURED trap, -5.9 %/g): never do it.
- Estimates that look like facts: bump heights and lengths outside `data/measured_bump_shapes.csv`, cambers outside the 25 measured bends, side-road widths, far building
  heights, where the hill fog sits (`docs/cloud-knowledge.md`, last section).

## Lessons (do not repeat)

Each is in `docs/windows-findings.md` in full.

- Read the whole trace, not a grep. The trace is written only on a clean exit.
- A crash on load right after the car's sound init is the Windows audio device, not the track (15 Dec).
- ModDev has its own Controller.JSON.
- Run `hoardings.py` before `textures.py`; restore `assets/hoardings` after a build.
- DXT1 with alpha 1 made the road mirror the sky. Block-compressed maps need sizes in multiples of 4.
- GMT export needs absolute paths, baked transforms, one material per mesh and a selection; stale GMTs must be
  cleared; a GMT stays under 20,000 triangles and object names within 31 characters.
- Never install (`--skip-gmt --moddev`) a build that was not exported.
- Never re-run `tools/film_survey.py merge` without the survey locks (in since 0.36.0) or re-applying the hand-set rows.
- Repeated smoothing of the line collapses hairpins (`ease_corners`): do not go back to it.
- A YAML key `on:` parses as `true:`: a switch named `on` silently misfires (the 0.30.0 `moor_value` bug).
- Deleting a worktree through its junctions wipes the real folder (CLAUDE.md "Housekeeping").
- More from the cloud era (failed attempts, method facts): `docs/cloud-knowledge.md`.
