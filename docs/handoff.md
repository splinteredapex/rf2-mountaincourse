# Handoff: current state

Last updated: 18 Dec 2026, 22:05 (**Chris drove 0.39.1** tonight: 33 points, all in the register; fps short only at 2.0-2.5 km; six tasks merged since the build; T-061 stopped for the drive, its branch waits for review).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.39.1**, exported and installed 18 Dec 20:36. **Chris drove a full lap of it on 18 Dec, 20:56.** Capture
  `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills), trace `out/rf2_state_20261218_2056.csv`. His 33 points and
  where each went: `docs/windows-findings.md`, "18 Dec, evening: Chris's drive of 0.39.1". Verdicts per section: `docs/sections.md`.
- **What he said.** Good: road texture (T-040 validated), aged paint (T-041 validated), the sea and horizon into Kirk Michael.
  Wrong, the big ones: **trees read as interlocking slats (T-074)**, **hedges blocky and underdeveloped (T-063, now P1)**,
  **things appear late** (shrubs lap-wide and **no shrubs over the Mountain**, his decision: T-076; far scenery after Ballagarey
  and buildings floating on the sea from Kate's: T-078; the Gooseneck's inside see-through: T-077), hedge collisions too strong
  (T-079), a bump leaving Parliament Square (T-080), road signs (T-075). The rest: T-081 to T-087, T-045, T-038.
- **fps, 0.39.1, test PC** (that drive): lap 238 avg, 1 % low 144. 13.5-14.0 km 112 (0.36.0: 93): passes. **2.0-2.5 km 99
  (95): still short of the 110 floor, the only half-kilometre under it** (T-002; leaf area there must not rise).
- **Not remarked on, so not validated; ask him:** the Nook bend and the hairpin, the blue strips from the Mountain, the
  scenery's colours with vertex colour on, the junctions as junctions. The installer's "kept 51 material files" is a false
  flag (T-031); 0.36.0's installed materials are in `staging-0.39/out/backup/materials_20261218_203640`.
- **0.39.1 holds** 0.37.0, 0.38.0 and 0.39.0: `docs/changes/CHANGES_v0.39.1.md` and the three before it. Film check 97.2 / 88.4 / 20.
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
- **At work:** nothing running. Branch `kerbs-bw` (T-061, commit 9eedde0 plus a merge; the session was stopped for the
  drive before its hand-over) waits for the coordinator's review. **Next:** review and merge it; start T-074 (trees) and
  T-075 (signs) as element sessions; T-076's Mountain switch is a config change; then build 0.40.0.
- **Merged since 0.39.1, in no build yet** (576 tests): stable woods (T-065, `scenery.stable_woods`: the next lap build re-draws
  the plants ONCE; validate with `tools/plant_diff.py` build A against 0.39.1, then B against A, and `alpha_cost.py`); the Nook
  lane's island, kerbs, fences, gate and boards (T-066; island checked on the lap's course arrays); the Swan as the films show
  it (T-068); Signpost boards on the fence and the Ballacraine fence drawn once (T-062, part: what is left is in its log);
  checked grow-and-shrink in collision and fillets (T-067: look for `collision check` in the lap log); the film check's wall
  foot (T-004: walls below 144 to 46 on 0.39.1, so height figures are not like for like with 0.39.1's 95.8 %).
  New tasks: T-069 to T-073. **Next build is 0.40.0: not while Chris drives or captures fps** (a lap build takes the CPU).
- **A section build is not the lap** (a pad died on the lap only; the hairpin's island differs): prove road changes on a lap build.
- **The road is measured** from Chris's 16 Dec lap both ways: `docs/car-run-20261216.md`. `data/road_profile.csv` (private).

## Priority (Chris, 17 Dec; `CLAUDE.md`), as the 18 Dec drive leaves it

Junctions (eight layouts built; follow-ups T-061, T-071, T-081, T-082, T-087), trackside foliage (trees T-074 and hedges T-063:
neither reads right in the game yet), distant views (T-076 to T-078). fps at 2.0-2.5 km (T-002) must pass before any release.

**The game never drew our vertex colour on IBL materials (T-053, SEEN 18 Dec):** house colours, field greens, lamp post paint and contact
darkening were missing in every game build since the IBL move; offline renders showed them and so flattered the model. Cause, about 80 %
sure: we wrote `VERTEXCOLOR "@Null"`, the game wants a mode. 0.37.0 and 0.38.0 write `AlbedoMultiply` (`pbr.scenery.vertex_colour_mode`; `"@Null"`
restores 0.36.0). ESTIMATED until seen in the game: scenery may be 10-25 % darker. Two-minute test: `docs/pbr-materials.md`.

## Waiting on Chris

Only he can: say which "famous house on the way to Ramsey" is missing (T-086); say what he saw of the Nook, the blue strips and
the colours; set shadows to Low where trees flash (T-038); say what looks wrong at the pit exit (T-048); send the mapping email
(T-027; text at the end of `docs/enquiry-mapping-2026-12.md`; now the only way to measure the Nook lane). Never ask him for
a car pass on the Nook lane or Governor's Bridge: closed to the public.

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
