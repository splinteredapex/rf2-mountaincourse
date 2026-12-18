# Handoff: current state

Last updated: 18 Dec 2026, 20:45 (**0.39.1 is exported and installed in ModDev**, not yet driven; six tasks merged since it was built; T-061 at work).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.39.1**, exported and installed 18 Dec 18:22-20:36 on Chris's word (21,151 mesh files, 90 material files, 48
  with `AlbedoMultiply`; log `out/logs/export_v0.39.1.log`; the installed `.scn` and `.aiw` match the export). **Not yet driven.**
  The installer's "kept 51 material files edited in ModDev" is a false flag (its manifest lives in each worktree's `out/`,
  T-031); the copy of 0.36.0's installed materials is in `staging-0.39/out/backup/materials_20261218_203640`.
- **Before it: 0.36.0, which Chris drove on 17 Dec** ("the track felt very good"; his 24 points are in the findings and the
  register; capture `out/capture/drive_20261217_1952_20261217_1952`). fps on the test PC that drive: lap 225 avg, 1 % low 140;
  **short of the 110 floor at 13.5-14.0 km (93) and 2.0-2.5 km (95)**; just under at 13.0-13.5 (106), 57.5-58.0 (108). T-002.
- **0.39.1 holds** 0.37.0, 0.38.0 and 0.39.0, none of them seen in the game: `docs/changes/CHANGES_v0.39.1.md` and the three
  before it. Built 18 Dec 12:19-13:18. Film check 97.2 / 88.4 / 20. Pre-flight 0 problems. Textures 2,073 MB. AI lap 18:46.8.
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
- **Review of 0.39.0** (`docs/reviews/review-v0.39.0.md`): fit to export and drive. Its plan is done (0.39.1, T-065, T-067) or in
  the register (T-066, T-068). Reviews of 0.38.0 and 0.37.0: the same.
- **At work:** one Opus element session, **T-061** black-and-white kerbs at Signpost and Parliament Square (worktree and
  branch `kerbs-bw`, section builds only). **Next: Chris drives 0.39.1 with the fps capture** (2.0-2.5 km, 13.5-14 km, the
  Nook, the Mountain's far views, the colours); then the findings section, the section report, tasks validated or re-opened.
- **Merged since 0.39.1, in no build yet** (576 tests): stable woods (T-065, `scenery.stable_woods`: the next lap build re-draws
  the plants ONCE; validate with `tools/plant_diff.py` build A against 0.39.1, then B against A, and `alpha_cost.py`); the Nook
  lane's island, kerbs, fences, gate and boards (T-066; island checked on the lap's course arrays); the Swan as the films show
  it (T-068); Signpost boards on the fence and the Ballacraine fence drawn once (T-062, part: what is left is in its log);
  checked grow-and-shrink in collision and fillets (T-067: look for `collision check` in the lap log); the film check's wall
  foot (T-004: walls below 144 to 46 on 0.39.1, so height figures are not like for like with 0.39.1's 95.8 %).
  New tasks: T-069 to T-073. **Next build is 0.40.0: not while Chris drives or captures fps** (a lap build takes the CPU).
- **A section build is not the lap:** the first 0.39.0 lap build died at the junction step on a pad that built on the section
  (fixed, `close_slivers`), and the hairpin's island figures differ between the two. Prove road changes on a lap build.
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

Only he can: drive 0.39.1 with the fps capture; set shadows to Low where trees flash (T-038); say what looks wrong at the pit
exit (T-048); send the mapping email (T-027: GBP 500 buys the whole island's large scale map with aerial photos, if the licence
allows our use; text at the end of `docs/enquiry-mapping-2026-12.md`; now the only way to measure the Nook lane). If the
scenery's colours look wrong in the game: `AlbedoOverlay` first (`pbr.scenery.vertex_colour_mode`), then `--skip-gmt --moddev`.
Never ask him for a car pass on the Nook lane or Governor's Bridge: closed to the public.

## Cards waiting

Answered by Chris on 18 Dec, 07:50 (rows in `docs/decisions.md`): **no export yet**; the Nook to Governor's moves onto the lane (T-037;
his car laps drove the A18 there); race boards at the mouths stay as the film times them; the painted roundabout discs stay and the
kerbed refuges lifted for racing are not built; vertex colour falls back to `AlbedoOverlay` first; Selborne Drive waits for a clean pass;
old clean worktrees and leftover test folders deleted.

1. Housekeeping, the rest (T-024): four old agent worktrees with one changed tracked file each, old bulk in `out/`, the 9 old pull
   requests, and `main`.
2. Done: export and install of 0.39.1 (answered 18 Dec).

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

18 Dec, 20:45: 392 GB free. Backups kept under the rule: `build_lap_v0.36.0` to `v0.39.1` (0.35.1 deleted when 0.39.1 was
installed). Worktrees: `staging-0.39` (the installed build and its export), `staging-0.36` (the build installed before it; remove
once 0.39.1 has been driven), `kerbs-bw`. Removed today with the tool, private folders unchanged each time: every merged task's
worktree, `staging-0.37`, `staging-0.38`. Other bulk in `out/` and four old agent worktrees wait on card 1.
