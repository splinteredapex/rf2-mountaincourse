# Handoff: current state

Last updated: 19 Dec 2026, 21:35 (**0.40.15 building; three element sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec, 17:50 and 17:55: "Keep working autonomously through the night ... I'll get an opportunity to test
  tomorrow night"** (20 Dec), then **"Don't worry, we won't hit the limit overnight. Keep working, I'll review in the
  morning"**: no usage stop line. `python tools/usage_proxy.py --since 2026-12-19T17:50` gives the night's cost for the
  morning note. **No export without his word**; name the best export candidate here for him.
  Standing: overnight defaults kept, judged on the drive; the famous house deferred, do not ask.
- **Film anchors** (T-108, `docs/film-anchors-applied.md`): 55 twice-read anchors in (`tools/film_rekey.py`; its
  ledger pins **data rows by line: append, never insert**, also inside `config/dressing.yaml`'s `race_day`).
- **0.40.12 and 0.40.13** (`docs/changes/`): hedge faces and bush shapes (T-091: rounded bushes above, upright dark
  joins that read as panels within 5 m), far land and far houses (T-064; the far ground pieces **need the export**; the
  sea's colour is Chris's: kept, judged on the drive), film anchors slice 2, the Bungalow's paint (T-104).
  **The sunlit hedge at 9,590 R is a strong yellow-green offline: look there first for lime.**
- **0.40.14 built, read and backed up** (`docs/changes/CHANGES_v0.40.14.md`; 20:09-21:20): **dressing slice 3**
  (T-105: wall ends cut back at four mouths, **Milntown's mouth open**; Governor's rubble pillar, block and stub; five
  mouth closures; five empty stands) and **the Bungalow as a junction** (T-110: forecourt, kerbed island, hatched
  triangle, Sulby Glen Road). Worst view 1,033,973 / 734; RaceSurface identical to 0.40.13; film check 97.23 %; alpha
  unchanged. **Faults: the Bungalow's left strip removes the films' bank and doubles the fence at 49,690-49,718 L
  (road lane, with "AHEAD ONLY"); Milntown's yellow barriers not drawn, and holes in the air fence at 59,854 L (in
  every lap since 0.40.11 or before; both sent to `race-dressing-4`).** Blocks and the tramway's fence cross the
  forecourt in this build only.
- **0.40.15 is building** (started 21:22 from `staging-0.40`, `bash tools/lap_build.sh 0.40.15 0.40.14 ...`; logs
  `out/logs/build_v0.40.15/`; renders `work/review_builds/v0.40.15/`). It adds: **Sulby crossroads** (T-103;
  `docs/landmarks/sulby-crossroads.md`: Sulby Methodist with tower and spire, corner house as April 2025, stubs gone);
  **the Bungalow's objects** (T-103: three signals, tramway fence off the forecourt, blocks and bales set back; race
  runs on pad height lap-wide, `race_runs_on_pads_t103`); **verges, first part** (T-012; `docs/verges.md`: grass and
  fern at hedge, bank and wall feet, fern banks at Glen Helen and the Nook); **Governor's, fourth part** (T-071:
  the block's print kept, Governor's Road's entry, the A18's east side); **film anchors slice 3** (T-108: the
  Bungalow's rails and Ballacaley Road). Must show: the spire from 30,860; open crossing and signals at the Bungalow;
  `feet_on_pad` no worse; `verge_foot.py check build/lap` passing; alpha at 13,850, 15,300, 59,700 (about +0.19),
  59,850; the block's print and give-way at 59,859; no lone pair at 30,473-30,477 R; film check within 0.1 of 97.24.
  Then back up, CHANGES, changelog, findings, delete `build_lap_v0.40.10`, version 0.40.16.
  **Export candidate: 0.40.13 now (clean); 0.40.15 if it reads clean (0.40.14 has the Bungalow's forecourt faults).**
- **Merged for 0.40.16** (988 tests at `31004d9`): **verges, part 2** (T-012; `docs/verges.md`): long-grass cards on
  the lower face of a hedge at the kerb (`verge_foot.skirt`; lands mostly 33,200-33,900 R) and SEEN long-grass verges
  as a continuous band (`verge_foot.band`; 18,500 R, 2,508-3,129, 56,600-57,400). Alpha +0.28 at 18,500, +0.12 at
  33,300, nil at the Nook. Modest to the eye: the hedge body above still reads as panels (T-091, now at work).
- **At work (three; back to two if a lap fails or slows):** `hedge-face-2` (T-091 sixth part, edge, from 21:35: the
  hedge's lower face, which reads as flat panels within 5-15 m; diagnosis first, +15 % hedge triangles at most).
  `race-dressing-4` (T-105, objects: Governor's block against the pillar, bales, marshals' huts, the stands left, the
  Bungalow's race items against the new anchor, plus the two finds above). `junctions-road` (T-061, road, from 21:23:
  the Bungalow's left strip and "AHEAD ONLY", Parliament Square's stop line and studs).
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002). Review of 0.40.4: probably objects and shadow casters
  there; first test on the next drive is Shadows at his setting against Low. Export the newest good build.
- **Tree "slats" (T-092, blocked on a drive):** a fix tried, not merged (`trees-r4`).
- **ESTIMATED until driven: everything since 0.39.1. A section build is not the lap** (map stations; lone piers and
  wall cells only show there). **An anchor moves a row's ends to where the note was taken**: read the ends again.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

1. Junctions: kerbs and stop line (T-061), mouths (T-010), T-090's three walls.
2. Foliage: verges and the hedge foot (T-012, at work), the hedge face (T-091), the Mountain's posts (T-084), crowns
(T-092, blocked). 3. Mountain views: far ridges and haze (T-064), Kate's outcrops (T-013). 4. Buildings: brick (T-044),
lamps (T-043), Signpost blocks (T-062). 5. Film rows (T-108, T-069), fps levers (T-002), switches (T-030).

## Waiting on Chris

Only he can: **say when to export** (not today); name the "famous house on the way to Ramsey" (deferred); say where the
yellow lines looked wrong, and send the six photos listed in `docs/yellow-lines.md`; say whether the board at the Glen
Auldyn Road corner is a Milntown board; wake the screens for the HDR test (T-088); on the next drive: an fps capture,
Braddan with Shadows on Low (T-092), the far sea's look from Kate's and the Creg (card: keep, judge on the drive), blue
strips from the Mountain, the Nook bend's feel; the pit exit (T-048); the mapping email (T-027); the 7 direction-sign
screenshots (T-017). Never ask for a car pass on the Nook lane or Governor's.

## Cards waiting

1. After the next drive, which overnight defaults to reverse: Mountain race-period signs covered; far hedges to 2 km, Onchan's
   ground to 3.4 km; the Crosby moved 24 m; the Creg's forecourt walls gone; rule piers capped 0.3 m over their wall; the
   bank at 9,590 R, the far coast's white strip and hedge blossom not drawn (`python tools/switches.py --since 3e68b63`).
2. Sulby's near right corner: the cream shop with the pink awning (2022 and 2023 films) or the new house going up in
   April 2025? Built as the 2025 house, plain grey (`sulby_corner_house_t103`); the shop would be SEEN in two films.

## Hazards (read before touching these)

- **Audio device:** rF2 crashes on load (`onFatalError 11`) with no working playback device: check the headset first.
- **Film survey merge:** settled rows are locked; `merge --dry-run` first: 0 rows, **against a current `build/lap`
  junction list** (the main checkout's is of 15 Dec and moves 2 paint rows; copy a backup's `junctions.csv` in first).
  Hand-set rows must survive: Windy Corner and Creg-ny-Baa in `data/raceday_survey.csv`, `data/paint_survey_holds.csv`.
- **Exports:** no pipeline build in the staging worktree while an export reads its `build/lap`. rF2 closed. Never
  `--skip-gmt --moddev` on a build that was not exported. If the game crashes after `ps30_IBLStandard`,
  `python windows/ibl_switch.py --legacy all` restores the old materials.
- **One heavy job at a time** (lap build, export or texture run): 31 GB of memory. Section builds may run beside a lap.
- **Hoardings and branding:** `pipeline/hoardings.py` before `textures.py`; after a build `git checkout -- assets/hoardings`
  and the four `gh_*.png` Ginger Hall panels (`pipeline/branding.py` re-renders them in the wrong font here).
- **Worktrees:** `data/raw`, `data/drives`, `private`, `work` are junctions. Remove only with `tools/worktree.py`, and only
  when no session is writing to `work/` (its private-folder count tripped on 19 Dec; nothing lost; findings "09:20").
- **Pavements** (T-011; Chris: "Keep the narrow kerbed strip as a footway"): read `chk_sign_level.log` after every change.
- **Display:** do not toggle Windows HDR or start rFactor 2 unattended. The HDR stills test needs the screens awake.

## Housekeeping

19 Dec, 21:22: 344 GB free (Chris's card, 17:35: `out/renders`, `out/staged`, `out/mtn_mile_tex` deleted; 8 stale pull requests
closed, #8 kept; `main` stays until 1.0). Backups: `build_lap_v0.36.0`, `v0.39.1`, `v0.40.10` to `v0.40.14`. Worktrees: `staging-0.40`,
`staging-0.39`, `trees-r4`; at work `hedge-face-2`, `race-dressing-4`, `junctions-road`. Merged, to remove when no session writes to `work/`: 24.
