# Building the lap: commands, checks, backup, export

The rules (when to build, review, export) are in `CLAUDE.md`, "The build cycle". This page is the how.

> **Status of this page (15 Dec 2026):** the command chain was moved here from the old handoff, where it was written
> at the cloud handover (8 Dec) and patched since. The script names and flags were checked against the code on
> 15 Dec; the order and run times were **not re-run** for this page. The session that builds 0.36.0 corrects
> anything that differs and removes this note.

## Before a build

1. `python -m pytest -q tests` passes.
2. `config/package.yaml` `version` is the new number (CLAUDE.md "Versions").
3. Private inputs are in place: `data/raw/`, `data/drives/`, `data/road_profile.csv`, `private/`, `work/`
   (in a worktree: the four junctions exist). Without the private heights the build falls back to the 30 m open
   elevation; without `private/` the boards are placeholders.
4. No Blender export is running: it reads `build/lap` for about 95 minutes (0.36.0). Build in a worktree
   (`.claude/worktrees/build-X.Y.Z`) if the main checkout's `build/lap` must stay as it is.
5. Needs Python 3.12 or 3.13: `pip install -r requirements.txt cairosvg` (shapely 2.1 or later for `collision.py`).

## The chain

```
# Only when inputs change:
python pipeline/fetch_data.py                 # open data (Overture release set in fetch_data.py, Copernicus tile)
python pipeline/fetch_data.py canopy          # canopy heights along the course
python pipeline/route.py                      # centre line; data/course_centreline.csv is in git
python pipeline/import_drive.py <run>.zip     # a phone-logger run        } then
python pipeline/import_gpx.py <file.gpx>      # a shared ride             } python pipeline/fuse_drives.py
python pipeline/ground_tint.py                # Sentinel-2 ground colour; data/ground_tint.csv is in git

# Every build:
python pipeline/build_track.py lap            # road, scenery, landmarks, furniture, dressing, signs, paint, road age
python pipeline/collision.py lap              # CollSolid_* and collision_replaced.csv
python pipeline/horizon.py lap                # island, sea, far woods, hedges, houses, hill fog
python pipeline/sound.py lap                  # reverb zones, ambient loops; must come before aiw.py
python pipeline/rf2_files.py lap              # .scn, .gdb, .wet, objects.csv, draw_budget.csv, limit checks
python pipeline/aiw.py lap --variants         # .aiw and build/lap/aiw_variants/
python pipeline/hoardings.py                  # partner boards into private/hoardings; must say "logos missing: none"
python pipeline/textures.py lap               # after hoardings.py, or the boards are stale
python pipeline/cameras.py lap
python pipeline/package_files.py lap          # loading screen, thumbnail, map, credits
git checkout -- assets/hoardings              # the build rewrites these tracked files
```

`pilot` in place of `lap` builds the 5 km Union Mills test section. Every script takes `--config <course.yaml>`.

**One command for "every build", the checks and the comparison** (T-096, 19 Dec 2026), run from the staging worktree:
`bash tools/lap_build.sh <version> <previous version> [render station ...]`. It writes one log per step to
`out/logs/build_vX.Y.Z/` in the main checkout, stops at the first build step that fails, and ends with "ALL DONE".

## Checks after the build

`tools/lap_build.sh` runs these and writes `chk_<name>.log` for each: `pad_on_road`, `walls_on_pad`, `feet_on_pad`,
`sign_level_check`, `popin_check`, `lone_piers`, `marker_posts`, `fence_runs`, `film_check`, `release_check`,
`alpha_cost` (leaf overdraw at 2,000, 2,250, 13,500, 13,850 and 59,700 m). Then
`python tools/build_compare.py out/logs/build_vX.Y.Z --prev out/logs/build_vX.Y.W` (`compare.log`; `--md` prints the
table for CHANGES) sets every total beside the previous build's, marks each one that moved the wrong way (piers or film
piers fewer, leaf overdraw up by more than 0.3 screens, a budget passed, a film cell lost, the AI lap changed) and
**names every object on the tarmac that the previous build did not have**. Read the marked lines before anything else:
a fault count that improves can hide a total that fell (0.40.3: "lone piers 2 -> 1" was 22 good piers removed).

**Accepting a new baseline:** the baseline is simply the previous build's logs. When a marked change is right, say why
in the build's CHANGES ("Checks") and go on; the next build is compared with this one. When it is wrong, fix it before
the backup, or list it in CHANGES as a known fault with its task. Object numbers shift between builds, so an object on
the tarmac is matched by kind, material, side and station (within 15 m), not by name.

```
python tools/film_check.py build/lap --tag vX.Y.Z --no-render   # agreement with the film survey; history in out/film_check
python tools/release_check.py build/lap                          # private textures: docs/release.md
```

- `textures.py` stops ("atlas trim: the leaf-card boxes ... cut the drawings") when a leaf drawing changed and
  `data/atlas_trim.json` no longer holds it (T-060): run `python tools/atlas_trim.py --draw`, commit the file, rebuild
  from `build_track.py` (the scenery cuts the cards to the boxes).
- `rf2_files.py` prints the worst 180-degree view at each detail level (`build/lap/draw_budget.csv`): compare with
  the budgets (1.5 M triangles, 1,200 objects, 3 GB textures).
- `film_check.py` without `--no-render` also renders 30 named places (about 25 minutes). Since 15 Dec 2026 there is
  no standard render set: render only what a finding needs (`--places`, or `tools/render_offline.py`,
  `docs/offline-render.md`).
- Report in the build's CHANGES: film coverage per side (film, map, rule; bare runs over 100 m), worst view,
  texture total, film-check agreement and regressions against the previous build, and "not exported".
- Other checkers, used when their area changes: `tools/raceday_check.py`, `tools/road_clear_check.py`,
  `tools/material_classes.py`, `tools/view_budget.py`, `tools/check_heights.py`, `tools/accuracy_check.py`.

## Switches

`python tools/switches.py` lists every true/false switch in `config/` with its value and comment (T-030; nothing kept by
hand). `--since <commit>` gives those added or changed since a build (its commit is in `out/logs/build_vX.Y.Z/commit.txt`
and the changelog): after a drive, that is the list of defaults Chris can reverse. `--off`, `--grep <word>`, `--md`.

## Backup and records

1. Copy `build/lap` to `out/backup/build_lap_vX.Y.Z`.
2. Copy `build/lap/CHANGES.md` to `docs/changes/CHANGES_vX.Y.Z.md` and commit it (`out/` is not in git).
3. Add the build's row to `docs/changelog.md`; update `docs/handoff.md`; set the build's tasks to `checked` where their checks pass;
   `python tools/section_report.py`.
4. Start the review (minor and major builds), then the housekeeping check.

## Export and install (only on Chris's word)

```
python windows/build_mod.py --moddev > out/logs/export_vX.Y.Z.log     # Blender GMT export, .tdf, install; about 95 min
python windows/build_mod.py --skip-gmt --moddev                       # install an already exported build only
```

- rF2 closed; no pipeline build in the same checkout meanwhile.
- The log should say "GMT done" and a "PBR: n/n material files" line, with no "GMT OVER LIMIT" and no
  "PREFLIGHT FAILED".
- First load with `+trace=3`, then exit cleanly (the trace is only written on a clean exit). A crash right after
  the car's sound init is the audio device, not the track (`docs/windows-findings.md`, "15 Dec evening").
- If the game crashes after `ps30_IBLStandard`: `python windows/ibl_switch.py --legacy all`.
- Changes that need no rebuild (draw distances, fog variants, shadow steps): `windows/layout_only.py`.
- Chris's test tools: `TestBed.exe` (source `windows/testbed.py`; capture, lap logger, fps), `docs/fps-run.md`,
  `docs/lighting-test.md`. Detail of the export stage: `docs/windows-toolchain.md`.
