# Handoff: current state

Last updated: 18 Dec 2026, 01:15 (night run: Ballacraine, trees, Mountain views and the vertex colour fix merged; quick fixes and Quarterbridge at work).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.36.0**, exported and installed 17 Dec. **Chris drove a full lap of it on 17 Dec, 19:55 to 20:27.** It loaded and
  exited cleanly. **His verdict: "the track felt very good"**; his list of 24 points is in the findings and the register. Capture: `out/capture/drive_20261217_1952_20261217_1952`.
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
- **Our rating of the road, 17 Dec (judgement, made before the drive; Chris rates it higher): 6 of 10.** Heights 8, line 7, short bumps 5, camber 4, width 4,
  surface texture and grip 3.

## Priority (Chris, 17 Dec; `CLAUDE.md`)

The road itself is good. Now: real-life junctions (T-009, method proven at Ballacraine, then T-033 to T-037), trackside foliage
(T-015 trees, then T-014 hedges), distant views from the Mountain (T-029). Frame rate at 2-2.5 and 13-14 km (T-002) is tuned after the
tree remodel, which changes the same triangles; it must pass before any release.

**Night of 17 to 18 Dec:** merged, not yet built into a lap: T-009 Ballacraine, T-015 trees, T-029 and T-039 Mountain views and moor pop-in,
T-053 (below). At work in their own worktrees: T-042 quick fixes (`quick-fixes`), T-033 then T-034 Quarterbridge and Braddan (`quarterbridge`).
Briefs for Parliament Square, Signpost and the Nook with Governor's are in `work/junction_briefs/` (private; summaries in T-035 to T-037). Next: build 0.37.0 once
quick fixes are in, film check, backup, review. Then T-041, T-052, T-014. **Chris has not said to export:** 0.36.0 stays in ModDev.

**The game never drew our vertex colour on IBL materials (T-053, SEEN 18 Dec):** house colours, field greens, lamp post paint and contact
darkening were missing in every game build since the IBL move; offline renders showed them and so flattered the model. Cause, about 80 %
sure: we wrote `VERTEXCOLOR "@Null"`, the game wants a mode. 0.37.0 writes `AlbedoMultiply` (`pbr.scenery.vertex_colour_mode`; `"@Null"`
restores 0.36.0). ESTIMATED until seen in the game: scenery may be 10-25 % darker. Two-minute test: `docs/pbr-materials.md`.

## Waiting on Chris

Nothing blocks the work above. The board lists what would help under "Needs Chris": where the trees flash (T-038), what looks wrong at the
pit exit (T-048). **The mapping email (T-027)** is the valuable one: GBP 500 buys the whole island's large scale map with aerial photos, if
the licence allows our use. Text at the end of `docs/enquiry-mapping-2026-12.md`.

## Cards waiting

1. Selborne Drive: steepen the guides' adverse tilt (0.46 % built at mid-row) towards the measured 3.6-3.9 %, or wait
   for a clean pass both ways (recommended: wait). Same direction as the build; the 13 Dec note said opposite, wrongly.
2. Housekeeping (T-024): leftover folders and old worktrees, old bulk in `out/`, the 9 old pull requests, and `main`.
3. Ballacraine: the yellow race-day barriers across the St Johns and Curragh mouths hide much of the open junction. Keep them (as the 2023
   film and his 15 Dec decision), or leave the mouths open there? Kept for now.

4. Vertex colour (T-053): 0.37.0 ships it on. If the game then looks too dark or wrong: `AlbedoOverlay`, or `"@Null"` (as 0.36.0)?
5. **The Nook to Governor's (T-037): the course is drawn on the A18; the real course is the lane beside it** (Old Bemahague Road, 6 to 25 m
   west, about 290 m; SEEN in both films and on the map). Move the course onto the lane (line and heights change, nothing measured there),
   or keep the line and draw the A18 alongside? And which road did his car laps drive there? Nothing changed meanwhile.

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
