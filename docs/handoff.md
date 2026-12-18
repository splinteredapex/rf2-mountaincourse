# Handoff: current state

Last updated: 18 Dec 2026, 12:00 (0.39.0 built and backed up, not exported, under review; 0.36.0 is still the build in ModDev).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.36.0**, exported and installed 17 Dec. **Chris drove a full lap of it on 17 Dec.** His verdict: "the track felt very
  good"; his 24 points are in the findings and the register. Capture: `out/capture/drive_20261217_1952_20261217_1952`.
- **fps, 0.36.0, test PC** (that drive): whole lap 225 avg, 1 % low 140. **Short of the 110 floor: 13.5-14.0 km (93) and 2.0-2.5 km (95).**
  Just under: 13.0-13.5 km (106), 57.5-58.0 km (108). T-002. The High run is not done.
- **Newest build: 0.39.0, built 18 Dec 10:45-11:43, NOT exported, never seen in the game.** `docs/changes/CHANGES_v0.39.0.md`.
  It holds 0.37.0 and 0.38.0 (not exported either: junctions, trees by film run, the moor, hedges round 1, conifers, worn paint, the
  Mountain's far views) plus: the course on the Nook lane with the A18 beside it (T-037), the far land filled under the course
  (T-059), hedges round 2 (T-058), Parliament Square's shopfronts (T-054), small visible faults (T-007), cypress cards whole
  (T-060), tarmac grain (T-040). Film check 97.3 / 88.4 / 20. Tests 546. Pre-flight 0 problems. Textures 2,073 MB. AI lap 18:47.8.
- **Where it is:** built in `.claude/worktrees/staging-0.39` at `9d16c3c`; backup `out/backup/build_lap_v0.39.0`. 0.36.0 and its
  export: `staging-0.36`, `build_lap_v0.36.0`. Film-check histories of every build: `out/film_check/` in the main checkout.
- **The road changed only at the Nook** (proved against 0.38.0's `centreline.csv`): line 59,519-59,907 m (up to 25.3 m), heights
  59,560-59,824 m, width 59,559-59,863 m, camber 59,521-59,728 m. Switch `scenery.nook_lane`; the map line is not edited and
  stations are kept (`road.reroutes`), so no data file moved. Lane width 6.0 m, heights and camber ESTIMATED (Chris's laps drove
  the A18): a recorded pass on the lane is wanted. The pillar island narrows the hairpin to 5.25 m (0.38.0: 5.68 m). Left over: T-066
  (planted island, fences, roundabout arms, the boards and hedge lost at 59,820-59,840 R, the 2023 film's stations at the Nook).
- **The game draws ground, road and verges only to 3,000 m from each piece's centre** (SEEN 18 Dec, T-059; `docs/far-view.md`).
  So the old budget count overstated ground, and the blue strips seen from the Mountain were the sea through the far land's hole.
  0.39.0 fills the hole inside the far-land tiles, below the near ground (`far_view.ground_fill`), and counts the worst view as the
  game draws it: Full 1,013,313 triangles / 717 objects at 2,000 m (0.38.0 on the same count 995,742 / 710). ESTIMATED until
  driven: the 6 m the fill lies under the ground, and that the step in the land at 3 km does not show.
- **Leaf area** (screens): 2,250 m 11.88 (0.38.0: 9.70), 13,500 m 14.16, 13,850 m 13.33, the Nook lane at 59,700 m 17.14. The
  woods reshuffle between builds (T-065). Frame rate at 2-2.5 km and 13-14 km (T-002) must pass before any release.
- **At work:** the Opus review of 0.39.0 (`docs/reviews/review-v0.39.0.md`, read-only apart from that file). Then its plan into
  tasks, the build's tasks to `checked`, and the export card to Chris (he said: ask again when 0.39.0 is built).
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
2. When to export, and which build: 0.39.0 is built; ask Chris when its review is in.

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

18 Dec, 12:00: 398 GB free. Removed today with the tool (private folders unchanged each time): the finished worktrees of every
merged task, `staging-0.37` and `staging-0.38`; the 9 leftover test folders Chris approved; the backups `build_lap_v0.29.0`,
`v0.34.0`, `v0.34.1`, `v0.35.0` (the rule keeps the installed build, the one before it and the five newest: 0.35.1 to 0.39.0).
Kept: `staging-0.36` (the installed build's export), `staging-0.39`. Other bulk in `out/` and four old agent worktrees wait on card 1.
