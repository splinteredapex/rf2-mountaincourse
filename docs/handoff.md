# Handoff: current state

Last updated: 18 Dec 2026, 03:45 (night run: 0.37.0 built, backed up and reviewed, not exported; hedges and Mountain views round 2 at work).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.36.0**, exported and installed 17 Dec. **Chris drove a full lap of it on 17 Dec.** His verdict: "the track felt very
  good"; his 24 points are in the findings and the register. Capture: `out/capture/drive_20261217_1952_20261217_1952`.
- **fps, 0.36.0, test PC** (that drive): whole lap 225 avg, 1 % low 140. **Short of the 110 floor: 13.5-14.0 km (93) and 2.0-2.5 km (95).**
  Just under: 13.0-13.5 km (106), 57.5-58.0 km (108). T-002. The High run is not done.
- **Newest build: 0.37.0, built 18 Dec, NOT exported, never seen in the game.** `docs/changes/CHANGES_v0.37.0.md`. In it: Ballacraine,
  Quarterbridge, Braddan Bridge and Kirk Braddan as junctions; trees by film run; the Mountain's moor colour and pop-in; six fixes from
  the drive; vertex colour (below). Worst view 1,315,154 triangles / 874 objects at 2,000 m (12 % under budget; 0.36.0 had 6 %).
  Leaf fill at 13,850 m 12.96 screens (0.36.0: 21.50). Film check 97.3 / 88.4 / 20. Tests 457. Pre-flight 0 problems.
- **Where it is:** built in `.claude/worktrees/staging-0.37` (`build/lap`); backup `out/backup/build_lap_v0.37.0`. 0.36.0 and its export:
  `.claude/worktrees/staging-0.36`, backup `out/backup/build_lap_v0.36.0`.
- **Merged after 0.37.0, for 0.38.0:** Signpost Corner (T-036) and Parliament Square (T-035). 464 tests pass.
- **Review of 0.37.0** (`docs/reviews/review-v0.37.0.md`): fit to export and drive, nothing blocks the export. Before the drive: the
  Material Editor test on one STANDARD and one BLEND material (35 of the 48 vertex-colour materials are BLEND, a combination the game
  has not compiled for this track). Offline the near moor is too orange and the sea too cyan (being fixed in T-052). Its plan is in
  the register: T-055 junction follow-ups, T-056 race boards at the mouths, T-057 trees round 2, notes on T-014, T-052, T-053, T-004.
- **At work, 03:45:** hedges (T-014, branch `hedges`, with the plant guard and hedge colour fixes from the review); Mountain views
  round 2 (T-052, branch `mountain-views-2`, with the moor verge and sea colour fixes). Next for the road lane: T-055, then worn road
  paint (T-041). Then build 0.38.0.
- **The road is measured** from Chris's 16 Dec lap both ways: `docs/car-run-20261216.md`. `data/road_profile.csv` (private).

## Priority (Chris, 17 Dec; `CLAUDE.md`)

The road itself is good. Now: real-life junctions (six done by the method in `docs/junction-layouts.md`; the Nook with Governor's waits
on card 5), trackside foliage (trees done, hedges at work), distant views from the Mountain (round 1 done, round 2 at work). Frame rate
at 2-2.5 and 13-14 km (T-002) must pass before any release: the next fps run decides.

**The game never drew our vertex colour on IBL materials (T-053, SEEN 18 Dec):** house colours, field greens, lamp post paint and contact
darkening were missing in every game build since the IBL move; offline renders showed them and so flattered the model. Cause, about 80 %
sure: we wrote `VERTEXCOLOR "@Null"`, the game wants a mode. 0.37.0 writes `AlbedoMultiply` (`pbr.scenery.vertex_colour_mode`; `"@Null"`
restores 0.36.0). ESTIMATED until seen in the game: scenery may be 10-25 % darker. Two-minute test: `docs/pbr-materials.md`.

## Waiting on Chris

Nothing blocks the work above. Only he can: say when to export (the newest good build then goes to ModDev, about 95 minutes); do the
two-minute vertex colour test in the Material Editor; set shadows to Low where trees flash (T-038); say what looks wrong at the pit exit
(T-048); send the mapping email (T-027: GBP 500 buys the whole island's large scale map with aerial photos, if the licence allows our
use; text at the end of `docs/enquiry-mapping-2026-12.md`).

## Cards waiting

1. Selborne Drive: steepen the guides' adverse tilt (0.46 % built at mid-row) towards the measured 3.6-3.9 %, or wait
   for a clean pass both ways (recommended: wait).
2. Housekeeping (T-024): leftover folders and old worktrees, old bulk in `out/`, the 9 old pull requests, and `main`.
3. Race barriers across junction mouths (Ballacraine, Quarterbridge, Braddan, Parliament Square): they are what the race films show and
   his 15 Dec decision keeps them, but they hide much of the opened junctions. Keep (now), or open the mouths? Parliament Square has its
   own switch (`scenery.parliament_square_race_barriers`).
4. Vertex colour (T-053): 0.37.0 ships it on. If the game then looks too dark or wrong: `AlbedoOverlay`, or `"@Null"` (as 0.36.0)?
5. **The Nook to Governor's (T-037): the course is drawn on the A18; the real course is the lane beside it** (Old Bemahague Road, 6 to 25 m
   west, about 290 m; SEEN in both films and on the map). Move the course onto the lane (line and heights change, nothing measured there),
   or keep the line and draw the A18 alongside? And which road did his car laps drive there? Nothing changed meanwhile.
6. Lifted for racing: the approach islands at Quarterbridge, Kirk Braddan and Signpost are in the open-roads film and gone in the race
   film, so they are recorded but not built. Agreed?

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

18 Dec, 03:00: 369 GB free. Removed this session: the finished worktrees `ballacraine`, `trees`, `mountain-views`, `quick-fixes`,
`quarterbridge`, `signpost` (with the tool; private folders unchanged), and the backups `build_lap_v0.29.0` and `v0.34.0` (12 GB; the
rule keeps the installed build, the one before it and the five newest). Old worktrees and other bulk in `out/` wait on card 2.
