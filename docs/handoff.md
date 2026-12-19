# Handoff: current state

Last updated: 19 Dec 2026, 20:31 (**0.40.14 building; three element sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec, 17:50 and 17:55: "Keep working autonomously through the night ... I'll get an opportunity to test
  tomorrow night"** (20 Dec), then **"Don't worry, we won't hit the limit overnight. Keep working, I'll review in the
  morning"**: no usage stop line. `python tools/usage_proxy.py --since 2026-12-19T17:50` gives the night's cost for the
  morning note. **No export without his word**; name the best export candidate here for him.
- **Standing (Chris):** overnight defaults kept, judged on the drive. The famous house: deferred, do not ask.
- **Film anchors** (T-108, `docs/film-anchors-applied.md`): 55 twice-read anchors in (`tools/film_rekey.py`; its
  ledger pins **data rows by line: append, never insert**, also inside `config/dressing.yaml`'s `race_day`).
- **0.40.12**: hedge faces (T-091 fourth part), the far land's first part (T-064; the sea's colour is Chris's: kept,
  judged on the drive). **The sunlit hedge at 9,590 R is a strong yellow-green offline: look there first for lime.**
- **0.40.13 built, read and backed up** (`docs/changes/CHANGES_v0.40.13.md`; 18:56-20:08): far houses (T-064
  follow-up; the far ground pieces **need the export**), film anchors slice 2 (T-108), hedge bush shapes (T-091 fifth
  part: near hedge triangles 476k to 582k; rounded bushes above, upright dark joins that read as panels within 5 m),
  the Bungalow's paint (T-104). Worst view 1,032,005 / 733; film check 97.24 %; height misses 21. Marked lines traced:
  piers and gates moved or went only in 28,100-29,520 (the re-placed stretch). **Faults, to T-108: a garden wall lost
  at 30,460 R (its pier pair lone at 30,477 R); Milntown's mouth still walled.** The Nook is unchanged to the eye.
- **0.40.14 is building** (started 20:09 at `6dffcd2`, `bash tools/lap_build.sh 0.40.14 0.40.13 ...` in `staging-0.40`;
  logs `out/logs/build_v0.40.14/`; renders `work/review_builds/v0.40.14/`). It adds **dressing slice 3** (T-105;
  `docs/race-dressing.md`: map bridge parapets stop at a mouth, **Milntown's fix**; Governor's rubble pillar, printed
  block and stub; a sentry box, five empty scaffold stands, five mouth closures, pads at seven posts) and **the
  Bungalow as a junction** (T-110, `docs/junctions/bungalow.md`: forecourt with yellow box and rails, kerbed island,
  Sulby Glen Road's hatched merge; drivable and flush). Must show: no pad row at 36,870-36,900 R, every new pad row a
  mouth closure, the start's stands against the pit rows, RaceSurface as 0.40.13, no step at the Bungalow's edge, the
  turf-to-rock patch at 15,799 L. The tramway's fence stands on the forecourt in this build (gone in 0.40.15). Then
  back up, CHANGES, changelog, findings, delete `build_lap_v0.40.9`, version 0.40.15. **Export candidate: 0.40.13
  now; 0.40.14 or 0.40.15 if they read clean.**
- **Merged for 0.40.15: Sulby crossroads and the Bungalow's objects** (T-103, `e65817c`, 972 tests;
  `docs/landmarks/sulby-crossroads.md`): the church is Sulby Methodist, built with its tower and spire (trees cleared
  30,938-30,985 R so it shows); the corner house as April 2025; the two stubs gone. At the Bungalow: three signals, the
  tramway's fence and ballast off the forecourt, blocks and bales set back; race runs stand on a pad's own height
  lap-wide (`race_runs_on_pads_t103`: read `feet_on_pad` on the lap).
  **Verges, first part** (T-012, `ca58f98`, 980 tests; `docs/verges.md`): grass and fern cards at hedge, bank and
  wall feet (`scenery.verge_foot`, 560-row film survey), fern banks at Glen Helen (+2.1 screens, accepted) and the
  Nook (thinned to +0.19 at 59,700: read the lap's alpha there), the board-like sward at 57,000 made ragged.
- **At work (three; Chris's card, 19 Dec; back to two if a lap fails or slows):** `verges-2` (T-012, edge: a grass
  skirt on the hedge's lower face where it stands at the kerb, the strip as a band at 18,500 R). `governors-4`
  (T-071, road: the block against the pillar, the ring's markings, the A18 arm 8 m off). `film-anchors-3` (T-108,
  platform: the wall lost at 30,460 R, gate and piers gone in 28,100-29,520, a 2023 anchor at the Bungalow's rails).
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002). Review of 0.40.4: probably objects and shadow casters
  there; first test on the next drive is Shadows at his setting against Low. Export the newest good build.
- **Tree "slats" (T-092, blocked on a drive):** a fix tried, not merged (`trees-r4`).
- **ESTIMATED until driven: everything since 0.39.1. A section build is not the lap** (map stations; lone piers and
  wall cells only show there). **An anchor moves a row's ends to where the note was taken**: read the ends again.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

1. Junctions: Governor's rest (T-071, at work), kerbs and stop line (T-061), mouths (T-010), T-090's three walls.
2. Foliage: verges and the hedge foot (T-012, at work), the hedge face (T-091), the Mountain's posts (T-084), crowns
(T-092, blocked). 3. Mountain views: far ridges and haze (T-064), Kate's outcrops (T-013). 4. Buildings: brick (T-044),
lamps (T-043), Signpost blocks (T-062). 5. Film rows (T-108 at work, T-069), fps levers (T-002), switches (T-030).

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
  when no session is writing to `work/`: its private-folder count tripped on 19 Dec while sessions wrote scratch frames
  (checked, nothing lost; findings "09:20"). `agent-a9357f9292412dd45` is approved for removal and waits for that.
- **Pavements** (T-011; Chris: "Keep the narrow kerbed strip as a footway"): read `chk_sign_level.log` after every change.
- **Display:** do not toggle Windows HDR or start rFactor 2 unattended. The HDR stills test needs the screens awake.

## Housekeeping

19 Dec, 20:20: 357 GB free (Chris's card, 17:35: `out/renders`, `out/staged`, `out/mtn_mile_tex` deleted; 8 stale pull requests
closed, #8 kept; `main` stays until 1.0). Backups: `build_lap_v0.36.0`, `v0.39.1`, `v0.40.9` to `v0.40.13`. Worktrees: `staging-0.40`,
`staging-0.39`, `trees-r4`; at work `verges-2`, `governors-4`, `film-anchors-3`. Merged, to remove when no session writes to `work/`: 21.
