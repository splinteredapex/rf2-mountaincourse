# Handoff: current state

Last updated: 19 Dec 2026, 23:13 (**0.40.16 building; three element sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec, 17:50 and 17:55: "Keep working autonomously through the night ... I'll get an opportunity to test
  tomorrow night"** (20 Dec), then **"Don't worry, we won't hit the limit overnight. Keep working, I'll review in the
  morning"**: no usage stop line (`python tools/usage_proxy.py --since 2026-12-19T17:50` for the morning note).
  **No export without his word.** Standing: overnight defaults kept, judged on the drive.
- **Film anchors** (T-108): 55 in; `tools/film_rekey.py` pins **data rows by line: append, never insert** (also `race_day`).
- **0.40.12 to 0.40.14** (`docs/changes/`): hedge faces and bush shapes (T-091), far land and houses (T-064; the far
  ground **needs the export**), the Bungalow as a junction (T-110), dressing slice 3. **Look for lime first at 9,590 R.**
- **0.40.15 built, read and backed up** (`docs/changes/CHANGES_v0.40.15.md`; 21:22-22:40): Sulby crossroads and the
  Bungalow's objects (T-103), verges part 1 (T-012), Governor's part 4 (T-071), film anchors slice 3 (T-108). Worst
  view 1,034,353 / 734; film check 97.22 % (four Bungalow station-sides: the check wants the blocks at the edge, the
  frames have them across the apron); piers 273, none lone; **leaf overdraw +0.2 screens at 13,500, 13,850 and 59,700
  (17.55, the lap's highest): `scenery.verge_foot` and the Nook's `fern_banks` are the first switches if fps is short.**
  Renders: the spire from 30,860, the Bungalow's clear crossing and signals, Glen Helen's fern bank. **Fault: the holed
  air fence at 59,860-59,875 L is still there** (hedge through it; slice 4 removed a different fence).
- **0.40.16 is building** (started 22:44 from `staging-0.40`; logs `out/logs/build_v0.40.16/`; renders
  `work/review_builds/v0.40.16/`; 1,003 tests at `ce5d6b7`): **verges part 2** (T-012: long-grass skirt at a hedge at
  the kerb, verges as a band; alpha +0.28 at 18,500, +0.12 at 33,300); **road lane** (T-061: the Bungalow's left strip
  narrowing to nothing by 49,716 with bank and one fence; Parliament Square's stop line at 38,140); **dressing slice
  4** (T-105: Governor's block at the pillar, island air fence gone, sentry box, banded bales lap-wide at +256
  triangles a bale, the Bungalow's blocks 49,604-49,639, St Ninian's cushion, Milntown's yellow barriers, shrubs out
  of barriers). Must show: fence doubles left 178 m; 36,890 R and 49,690-49,700 L agreeing; the worst view and
  bale-heavy corners; render 59,854 (the holed fence), 38,135, 49,680, 400, 36,880. Then back up, records, delete
  `build_lap_v0.40.11`, version 0.40.17. **Export candidate: 0.40.15 (reads clean but for the holed fence); 0.40.16
  if it reads clean.** An export takes about 2 h 15 min: for a test on the evening of 20 Dec, start by late afternoon.
- **Chris, 19 Dec, 22:35, going to bed: "Work autonomously through the night; I think the photographic textures work is
  going to be critical to improve the quality of our product."** He drove Pearson's course in the normal game to
  compare (never unpacked; `docs/decisions.md`): its textures read better (photographic), our 3D elements better.
- **Merged since 0.40.16 started (for lap 0.40.17; 1,017 tests at `ae27f7b`):** the hedge's lower face (T-091 sixth
  part, `hedges_r4.lower_face`: the upright panels gone offline; near hedge triangles +9 %, about 634,600) and **the K
  tree** (T-111: read in two films at 35,778 L; our own painted K, the avenue and great trunks, the painted kerbs
  35,685-35,920 L; `docs/landmarks/k-tree.md`). Lap 0.40.17 renders: 33,300, 18,450, 9,050, 35,720, 35,752, 35,960.
- **At work (three):** `photo-textures` (T-113, platform, **the night's first priority**: CC0 photo textures off the
  road; audit, one stretch, then lap-wide if clearly better; road surface and paint untouched; show him the sheets).
  `bishopscourt` (T-112, objects: the "famous house" he named at 22:30; lap 0.40.14 at 25,300-25,400 shows nothing
  that reads as it). `hedges-barriers` (T-049, edge: hedges and their sprays drawn in behind the race barriers at the
  20 places slice 4 listed, the holed fence at 59,860 L first; then the Conker Fields' edges from T-111's brief).
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002). Review of 0.40.4: probably objects and shadow casters
  there; first test on the next drive is Shadows at his setting against Low. Export the newest good build.
- **ESTIMATED until driven: everything since 0.39.1. A section build is not the lap** (map stations; lone piers and
  wall cells only show there). **An anchor moves a row's ends to where the note was taken**: read the ends again.
  Tree "slats" (T-092, blocked on a drive): a fix tried, not merged (`trees-r4`).

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

1. Junctions: kerbs and stop line (T-061), mouths (T-010), T-090's three walls.
2. Foliage: verges and the hedge foot (T-012, at work), the hedge face (T-091), the Mountain's posts (T-084), crowns
(T-092, blocked). 3. Mountain views: far ridges and haze (T-064), Kate's outcrops (T-013). 4. Buildings: brick (T-044),
lamps (T-043), Signpost blocks (T-062). 5. Film rows (T-108, T-069), fps levers (T-002), switches (T-030).

## Waiting on Chris

Only he can: **say when to export** (card, 19 Dec 21:55: not tonight, tomorrow as planned); judge the photo-texture
sheets; a photo of the Bungalow forecourt's "AHEAD ONLY"; where the yellow lines looked wrong and the six photos in
`docs/yellow-lines.md`; whether the board at the Glen Auldyn Road corner is a Milntown board; wake the screens for the
HDR test (T-088); on the next drive: an fps capture, Braddan with Shadows on Low (T-092), the far sea from Kate's and
the Creg, blue strips from the Mountain, the Nook bend's feel; the pit exit (T-048); the mapping email (T-027); the 7
direction-sign screenshots (T-017). Never ask for a car pass on the Nook lane or Governor's.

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
closed, #8 kept; `main` stays until 1.0). Backups: `build_lap_v0.36.0`, `v0.39.1`, `v0.40.11` to `v0.40.15`. Worktrees: `staging-0.40`,
`staging-0.39`, `trees-r4`; at work `photo-textures`, `bishopscourt`, `hedges-barriers`. Merged, to remove when `work/` is quiet: 28.
