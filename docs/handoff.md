# Handoff: current state

Last updated: 18 Dec 2026, 07:15 (night run: 0.37.0 and 0.38.0 built, backed up, not exported; review of 0.38.0 at work).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.36.0**, exported and installed 17 Dec. **Chris drove a full lap of it on 17 Dec.** His verdict: "the track felt very
  good"; his 24 points are in the findings and the register. Capture: `out/capture/drive_20261217_1952_20261217_1952`.
- **fps, 0.36.0, test PC** (that drive): whole lap 225 avg, 1 % low 140. **Short of the 110 floor: 13.5-14.0 km (93) and 2.0-2.5 km (95).**
  Just under: 13.0-13.5 km (106), 57.5-58.0 km (108). T-002. The High run is not done.
- **Newest build: 0.38.0, built 18 Dec 05:14-06:26, NOT exported, never seen in the game.** `docs/changes/CHANGES_v0.38.0.md`. It holds
  0.37.0 (not exported either: four junctions, trees by film run, the moor, six drive fixes, vertex colour) plus Signpost Corner and
  Parliament Square, junction follow-ups, race boards moved off the mouths by the film's timing, hedges round 1, conifers, worn road
  paint and the Mountain's far views. Film check 97.3 / 88.4 / 19. Tests 499 at its commit. Pre-flight 0 problems. Textures 2,073 MB.
- **0.38.0 is 1.2 % over the triangle budget at 2,000 m** (1,517,366 / 1,042 objects; 0.37.0: 1,315,154 / 874). Cause, SEEN in
  `draw_budget.csv`: the 40 km far clip (T-052) makes the game draw the course's own ground 13-40 km away (+185,000 triangles at
  Quarterbridge, +207,000 at Ramsey). Fallback with no export: `far_view.enabled: false` + `windows/layout_only.py`. Fix: T-059.
- **Where it is:** built in `.claude/worktrees/staging-0.38` at `338a1ae`; backup `out/backup/build_lap_v0.38.0`. 0.37.0:
  `staging-0.37`, `build_lap_v0.37.0`. 0.36.0 and its export: `staging-0.36`, `build_lap_v0.36.0`.
- **Merged after 0.38.0 started, for 0.39.0:** Parliament Square's shopfronts (T-054), hedges round 2 with green lowland verges and
  Handley's left opened (T-058; the verge there now drives as grass: `docs/windows-findings.md`). 512 tests pass.
- **At work, 07:15:** the review of 0.38.0 (`docs/reviews/review-v0.38.0.md`, not yet written); small visible faults (T-007, branch
  `small-faults`); tarmac grain, with the `textures.py --config` fix first (T-040, branch `tarmac-grain`). Next: T-059, then 0.39.0.
- **Review of 0.37.0** (`docs/reviews/review-v0.37.0.md`): fit to export and drive. Its plan is done in 0.38.0 (T-055, T-056, T-057)
  apart from what needs the game. Before any drive: the Material Editor test on one STANDARD and one BLEND material (below).
- **The road is measured** from Chris's 16 Dec lap both ways: `docs/car-run-20261216.md`. `data/road_profile.csv` (private).
- **Hazard found 18 Dec:** `pipeline/textures.py` ignores `--config`: `textures.py <section> --only x` becomes a near-full texture
  build (7 GB). No element session may call it for a section until T-040 fixes it.

## Priority (Chris, 17 Dec; `CLAUDE.md`)

The road itself is good. Now: real-life junctions (six done by the method in `docs/junction-layouts.md`; the Nook with Governor's waits
on card 5), trackside foliage (trees two rounds, hedges two rounds: still a plain mass up close), distant views from the Mountain (two
rounds; T-059 pays for them). Frame rate at 2-2.5 and 13-14 km (T-002) must pass before any release: the next fps run decides.

**The game never drew our vertex colour on IBL materials (T-053, SEEN 18 Dec):** house colours, field greens, lamp post paint and contact
darkening were missing in every game build since the IBL move; offline renders showed them and so flattered the model. Cause, about 80 %
sure: we wrote `VERTEXCOLOR "@Null"`, the game wants a mode. 0.37.0 and 0.38.0 write `AlbedoMultiply` (`pbr.scenery.vertex_colour_mode`; `"@Null"`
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
3. Race barriers across junction mouths: 0.38.0 moves them to where the 2023 film times them (T-056, `race_day.mouth_fixes`), which
   opens most of the mouths. Keep that (now), or open the mouths fully? Parliament Square has its own switch
   (`scenery.parliament_square_race_barriers`).
4. Vertex colour (T-053): 0.37.0 and 0.38.0 ship it on. If the game then looks too dark or wrong: `AlbedoOverlay`, or `"@Null"` (as 0.36.0)?
5. **The Nook to Governor's (T-037): the course is drawn on the A18; the real course is the lane beside it** (Old Bemahague Road, 6 to 25 m
   west, about 290 m; SEEN in both films and on the map). Move the course onto the lane (line and heights change, nothing measured there),
   or keep the line and draw the A18 alongside? And which road did his car laps drive there? Nothing changed meanwhile.
6. Lifted for racing: the approach islands at Quarterbridge, Kirk Braddan and Signpost are in the open-roads film and gone in the race
   film, so they are recorded but not built. Agreed?
7. Which build to export when he is ready: 0.38.0 as it is (with `far_view` on or off), or wait about two hours for 0.39.0
   (shopfronts, hedges round 2, T-059 if done). Recommended: 0.39.0 if he is not in a hurry.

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

18 Dec, 07:00: 360 GB free. Removed this session with the tool (private folders unchanged each time): the finished worktrees
`ballacraine`, `trees`, `mountain-views`, `quick-fixes`, `quarterbridge`, `signpost`, `hedges`, `mountain-views-2`, `boards-trees`,
`junction-followups`, `shopfronts`, `hedges-2`; and the backups `build_lap_v0.29.0`, `v0.34.0`, `v0.34.1` (19 GB; the rule keeps the
installed build, the one before it and the five newest). Kept: `staging-0.36`, `staging-0.37`, `staging-0.38`. Old worktrees, leftover
folders and other bulk in `out/` wait on card 2.
