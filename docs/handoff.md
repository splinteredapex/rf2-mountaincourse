# Handoff: current state

Last updated: 18 Dec 2026, 10:20 (0.37.0 and 0.38.0 built, reviewed, not exported; Chris answered the cards; T-059, T-060 and T-037 merged; 0.39.0 building).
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
- **The game draws ground, road and verges only to 3,000 m from each piece's centre** (SEEN 18 Dec, T-059: 0.36.0 rendered both
  ways against three stills of the 17 Dec drive; sheets in `work/far_ground_t059/finding2/`). Two consequences. (1) The build's draw
  budget overstated ground in every build: 0.38.0's "1.2 % over budget" (1,517,366 / 1,042) is a counting fault; its real extra cost
  is the far land drawn to 41 km, about +20 objects. (2) The blue strips and "bays" seen from the Mountain are the sea sheet through
  the far land's hole under the course ground beyond 3 km. **Fixed for 0.39.0 (T-059, merged):** the hole is filled inside the 55
  far-land tiles, below the near ground (12,236 triangles, no new objects; `far_view.ground_fill`), and `draw_budget` counts ground
  as the game draws it (old rule printed alongside). True worst view, Full: 0.37.0 983,273 / 680; 0.38.0 995,742 / 710; with the
  fill 1,000,186 / 710, all at 2,000 m. To check in the game: no blue strips, no flicker 2-5 km off, the step in the land at 3 km.
- **Where it is:** built in `.claude/worktrees/staging-0.38` at `338a1ae`; backup `out/backup/build_lap_v0.38.0`. 0.37.0:
  `staging-0.37`, `build_lap_v0.37.0`. 0.36.0 and its export: `staging-0.36`, `build_lap_v0.36.0`.
- **Merged after 0.38.0 started, for 0.39.0:** Parliament Square's shopfronts (T-054), hedges round 2 with green lowland verges and
  Handley's left opened (T-058; the verge there now drives as grass: `docs/windows-findings.md`). 512 tests pass.
- **At work:** build 0.39.0 is running in `.claude/worktrees/staging-0.39` (second start; the first died at the junction step, fixed in `9d16c3c`; about 70 minutes; log
  `out/logs/build_v0.39.0.log` there). Then the checks, backup, CHANGES (not exported), review, and the export card again.
- **Merged for 0.39.0, the Nook to Governor's (T-037):** the course runs on the lane 59,564-59,854 m (`road.reroutes`, switch
  `scenery.nook_lane`; the map line is not edited and stations are kept, so no data file moved), the A18 drawn beside it as the
  main road. Lane 6.0 m, its heights and crossfall ESTIMATED (Chris's laps drove the A18): a recorded pass is wanted. The hairpin
  moves up to 1.7 m. To prove on the lap build: the line is identical to 0.38.0 outside 59,524-59,928. Left over: T-066. 545 tests.
- **Also merged for 0.39.0:** the conifer card box (T-060: cypress crowns whole; the texture build stops when a drawing leaves its
  box). The leaf-area rise at 13,850 m is the woods reshuffling between builds, not the conifers: T-065 (stable woods). 538 tests pass.
- **Review of 0.38.0** (`docs/reviews/review-v0.38.0.md`): fit to export and drive; plan in T-060 to T-064.
- **Also merged for 0.39.0:** small visible faults (T-007: Laurel Bank face, hillside boxes, wall ends, Ballacraine wall); tarmac grain (T-040, `tarmac_grain_t040`; fewer white flecks, no 2 m repeat; at the strong end of
  "slightly", `light_gain: 1.5` is halfway back). 516 tests pass.
- **Review of 0.37.0** (`docs/reviews/review-v0.37.0.md`): fit to export and drive. Its plan is done in 0.38.0 (T-055, T-056, T-057)
  apart from what needs the game. Before any drive: the Material Editor test on one STANDARD and one BLEND material (below).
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
2. When to export, and which build: ask again when 0.39.0 is built.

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

18 Dec, 08:00: 391 GB free (30 GB more from the 7 clean worktrees and 9 leftover test folders Chris approved). Removed this session with the tool (private folders unchanged each time): the finished worktrees
`ballacraine`, `trees`, `mountain-views`, `quick-fixes`, `quarterbridge`, `signpost`, `hedges`, `mountain-views-2`, `boards-trees`,
`junction-followups`, `shopfronts`, `hedges-2`; and the backups `build_lap_v0.29.0`, `v0.34.0`, `v0.34.1` (19 GB; the rule keeps the
installed build, the one before it and the five newest). Kept: `staging-0.36`, `staging-0.37`, `staging-0.38`. Other bulk in `out/` waits on card 1.
