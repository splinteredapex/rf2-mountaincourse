# Handoff: current state

Last updated: 18 Dec 2026, 19:55 (0.39.1 built, checked and backed up; its export and install started 18:22 on Chris's word and is still running; 0.39.0 reviewed; 0.36.0 is still the build in ModDev; T-065, T-067 and T-004 merged since the build).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.36.0**, exported and installed 17 Dec. **Chris drove a full lap of it on 17 Dec.** His verdict: "the track felt very
  good"; his 24 points are in the findings and the register. Capture: `out/capture/drive_20261217_1952_20261217_1952`.
- **fps, 0.36.0, test PC** (that drive): whole lap 225 avg, 1 % low 140. **Short of the 110 floor: 13.5-14.0 km (93) and 2.0-2.5 km (95).**
  Just under: 13.0-13.5 km (106), 57.5-58.0 km (108). T-002. The High run is not done.
- **Newest build: 0.39.1, built 18 Dec 12:19-13:18, NOT exported, never seen in the game.** `docs/changes/CHANGES_v0.39.1.md`
  (a patch on `CHANGES_v0.39.0.md`). It holds 0.37.0 and 0.38.0 (not exported either) plus: the course on the Nook lane with the
  A18 beside it (T-037), the far land filled under the course (T-059), hedges round 2 (T-058), Parliament Square's shopfronts
  (T-054; not the Swan's own front, T-068), small visible faults (T-007), the cypress card box (T-060), tarmac grain (T-040).
  Film check 97.2 / 88.4 / 20. Tests 547. Pre-flight 0 problems. Textures 2,073 MB. AI lap 18:46.8.
- **Where it is:** built in `.claude/worktrees/staging-0.39` at `3e68b63`; backups `out/backup/build_lap_v0.39.1` and `v0.39.0`.
  0.36.0 and its export: `staging-0.36`, `build_lap_v0.36.0`. Film-check histories: `out/film_check/` in the main checkout.
- **The road changed only at the Nook** (proved against 0.38.0's `centreline.csv`): line 59,501-59,906 m (up to 25.9 m), heights
  59,539-59,817 m, width 59,542-59,862 m, camber 59,521-59,728 m. Switch `scenery.nook_lane`; the map line is not edited and
  stations are kept (`road.reroutes`). **0.39.1 (from the review):** the turn onto the lane is a 46 m bend (0.39.0: 18.7 m, a
  flick; AI 116 km/h, film about 125), and the hairpin is back within 0.45 m of the driven line (5.81 m at the pillar island).
  ESTIMATED: the lane's width 6.0 m, heights, camber and the mouth's flare (Chris's laps drove the A18): the lane and the dip are
  closed to the public, so no car pass can measure them (Chris, 18 Dec): the large-scale map (T-027) is the next source. The hairpin's line jumps about with `rejoin_before_m`: a test holds it. Left over: T-066.
- **The game draws ground, road and verges only to 3,000 m from each piece's centre** (SEEN 18 Dec, T-059; `docs/far-view.md`).
  So the old budget count overstated ground, and the blue strips seen from the Mountain were the sea through the far land's hole.
  0.39.0 fills the hole inside the far-land tiles, below the near ground (`far_view.ground_fill`), and counts the worst view as the
  game draws it: Full 1,013,313 triangles / 717 objects at 2,000 m (0.38.0 on the same count 995,742 / 710). ESTIMATED until
  driven: the 6 m the fill lies under the ground, and that the step in the land at 3 km does not show.
- **Leaf area** (screens, 0.39.1): 2,250 m 11.02 (0.38.0: 9.70), 13,500 m 14.44, 13,850 m 13.59, the Nook lane at 59,700 m 17.04. The
  woods reshuffle between builds (T-065). Frame rate at 2-2.5 km and 13-14 km (T-002) must pass before any release.
- **Review of 0.39.0** (`docs/reviews/review-v0.39.0.md`): fit to export and drive. Its plan is in the register: 0.39.1 did the
  Nook turn, the hairpin and the stray pad piece; T-065 (stable woods) comes before any more tree or fps work; T-066 (the Arai
  boards lost at 59,820-59,846 R, planted island, fences, arms), T-067 (collision and fillet shrink unguarded), T-068 (the Swan).
- **At work:** (1) **the export of 0.39.1, on Chris's word** (card, 18 Dec: "Export and install now"): `python windows/build_mod.py
  --moddev` in `staging-0.39`, log `out/logs/export_v0.39.1.log` there, about 95 minutes or more; it installs in ModDev over 0.36.0.
  Until it says done: rF2 closed, no lap build or other heavy job. Then write "exported" in CHANGES and the changelog and tell
  Chris what to check. (2) Two Opus element sessions, section builds only: **T-066** the Nook lane's leftovers (worktree and
  branch `nook-rest`; the line is frozen; it answers the four station questions, the coordinator applies any anchor move) and
  **T-068** the Swan's front, then T-062 Signpost blocks (`swan-front`).
- **Merged since 0.39.1, in no build yet** (`grip-and-events`, 561 tests): **stable woods** (T-065, `scenery.stable_woods`: every
  plant keyed by its place; the next lap build re-draws the lap's plants ONCE, then they hold still; validate with
  `tools/plant_diff.py` build A against 0.39.1, then build B against A, and `alpha_cost.py` at 2,000, 2,250, 13,500, 13,850 m);
  **checked grow-and-shrink** in the collision outlines and corner fillets (T-067; on the 0.39.1 lap's objects: 0 of 440 without
  an outline, collision file identical; look for the `collision check` line in the next lap log); **the film check's wall foot**
  (T-004, `WALL_FOOT_LOWEST`: walls reading below 144 to 46 on 0.39.1, all heights 95.8 to 97.0 %; so the next build's height
  figures are not like for like with 0.39.1's 95.8 %). The 46 left are T-070; the check's stale race-day rows are T-069.
- **A section build is not the lap:** the first 0.39.0 lap build died at the junction step on a pad that built on the section
  (fixed, `close_slivers`), and the hairpin's island figures differ between the two. Prove road changes on a lap build.
- **Reviews:** 0.38.0 (`docs/reviews/review-v0.38.0.md`) and 0.37.0: fit to export and drive; their plans are done or in the register.
- **The road is measured** from Chris's 16 Dec lap both ways: `docs/car-run-20261216.md`. `data/road_profile.csv` (private).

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

Answered by Chris on 18 Dec, 07:50 (rows in `docs/decisions.md`): **no export yet**; the Nook to Governor's moves onto the lane (T-037;
his car laps drove the A18 there); race boards at the mouths stay as the film times them; the painted roundabout discs stay and the
kerbed refuges lifted for racing are not built; vertex colour falls back to `AlbedoOverlay` first; Selborne Drive waits for a clean pass;
old clean worktrees and leftover test folders deleted.

1. Housekeeping, the rest (T-024): four old agent worktrees with one changed tracked file each, old bulk in `out/`, the 9 old pull
   requests, and `main`.
2. Answered 18 Dec: export and install 0.39.1 now. (If its colours are wrong in the game: the `AlbedoOverlay` fallback, then reinstall.)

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

18 Dec, 13:35: 392 GB free (six backups kept: 0.35.1 to 0.39.1). Removed today with the tool (private folders unchanged each time): the finished worktrees of every
merged task, `staging-0.37` and `staging-0.38`; the 9 leftover test folders Chris approved; the backups `build_lap_v0.29.0`,
`v0.34.0`, `v0.34.1`, `v0.35.0` (the rule keeps the installed build, the one before it and the five newest: 0.35.1 to 0.39.0).
Kept: `staging-0.36` (the installed build's export), `staging-0.39`. Other bulk in `out/` and four old agent worktrees wait on card 1.
