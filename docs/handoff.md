# Handoff: current state

Last updated: 17 Dec 2026, evening (Chris drove 0.36.0; task register and multi-session working set up).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.36.0**, exported and installed 17 Dec. **Chris drove a full lap of it on 17 Dec, 19:55 to 20:27.** It loaded and
  exited cleanly. **His verdict is not recorded yet (T-001).** Capture: `out/capture/drive_20261217_1952_20261217_1952`.
- **fps, 0.36.0, test PC** (that drive; detail setting not logged, taken as Full): whole lap 225 avg, 1 % low 140. Every named place
  passes. **Short of the 110 floor: 13.5-14.0 km (93; 0.35.1 had 83) and 2.0-2.5 km (95; had 101).** Just under: 13.0-13.5 km (106),
  57.5-58.0 km (108). T-002. The High run is not done.
- **What 0.36.0 brought:** the measured road (crests and dips, 25 banked bends, 29 provisional short bumps), stone walls, bank
  faces, far hedge lines, `fill_rate.card_hull`, race-day life off. `docs/changes/CHANGES_v0.36.0.md`, `docs/reviews/review-v0.36.0.md`.
  Worst view 1,410,714 triangles / 884 objects at 2,250 m: **6 % under the triangle budget**.
- **Where it is:** built in `.claude/worktrees/staging-0.36` (`build/lap`); backup `out/backup/build_lap_v0.36.0`.
- **Way back to 0.35.1:** the main checkout still holds its build (`build/lap`) and its finished export (`out/SnaefellMountain`), so
  `python windows/build_mod.py --skip-gmt --moddev` there restores it.
- **The road is measured** from Chris's 16 Dec lap both ways: `docs/car-run-20261216.md`. `data/road_profile.csv` (private) was rebuilt on
  this PC; the 0.35.1 one is `out/car_runs_20261216/road_profile_0.35.1.csv`.
- **Our rating of the road, 17 Dec (judgement, made before the drive): 6 of 10.** Heights 8, line 7, short bumps 5, camber 4, width 4,
  surface texture and grip 3.

## Priority

Real-world data for the road, then the trackside, from the centre line outwards (`CLAUDE.md`). Now: T-001 (Chris's list orders the
rest), T-002 (frame rate), T-003 (banking ramps), T-006 (road width, before more trackside work), T-007 (visible faults).

**Can run together:** T-003 with T-004 or T-005; then T-006 with T-007. `python tools/tasks.py next` checks the lanes.

## Waiting on Chris

The board lists it under "Needs Chris". First: his verdict on the 0.36.0 lap (T-001), and whether the films, recordings and
private folders are backed up anywhere (T-025).

## Cards waiting

1. Selborne Drive: steepen the guides' adverse tilt (0.46 % built at mid-row) towards the measured 3.6-3.9 %, or wait
   for a clean pass both ways (recommended: wait). Same direction as the build; the 13 Dec note said opposite, wrongly.
2. Housekeeping (T-024): leftover folders and old worktrees, old bulk in `out/`, the 9 old pull requests, and `main`.

## Hazards (read before touching these)

- **Audio device:** rF2 crashes on load (`onFatalError 11`) when Windows has no working playback device. Check the
  headset is on before blaming a build (`docs/windows-findings.md`, "15 Dec evening").
- **Film survey merge:** the committed survey is the source. From 0.36.0 its settled rows are locked and an ingest ledger
  keeps old `work/` files from moving about 150 rows. Run `merge --dry-run` first: it should move 0 rows.
- **Hand-set stations:** Windy Corner and Creg-ny-Baa rows in `data/raceday_survey.csv`, and the paint holds in
  `data/paint_survey_holds.csv`, must survive any merge.
- **Exports:** no pipeline build in the main checkout while an export reads `build/lap` (about 95 minutes). rF2 closed.
  If the game crashes after `ps30_IBLStandard`, `python windows/ibl_switch.py --legacy all` restores the old materials.
- **One heavy job at a time** (build, export or texture run): 31 GB of memory, and a texture build has run out before.
- **Hoardings:** `python pipeline/hoardings.py` before `textures.py`; `git checkout -- assets/hoardings` after a build.
- **Worktrees:** `data/raw`, `data/drives`, `private`, `work` are junctions. Remove only with `tools/worktree.py`.

## Housekeeping

17 Dec: 373 GB free. Worktrees hold 49 GB and `out/` 75 GB; nothing removed this session (T-024).
