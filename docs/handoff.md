# Handoff: current state

Last updated: 20 Dec 2026, 03:40 (**0.40.19 building; three element sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec, 17:50-17:55: work autonomously through the night, no usage stop line; he tests on the evening of
  20 Dec** (`python tools/usage_proxy.py --since 2026-12-19T17:50` for the morning note). **No export without his word.**
- **Film anchors** (T-108): 55 in; `tools/film_rekey.py` pins **data rows by line: append, never insert** (also `race_day`).
- **0.40.12 to 0.40.17** (`docs/changes/`): hedge faces, bush shapes and the lower face (T-091), far land and houses
  (**needs the export**), the Bungalow junction, Sulby crossroads, verges (T-012), **the K tree**, **Bishopscourt**,
  photo textures round 1, hedges behind the barriers. Leaf overdraw at 59,700 is the lap's highest (17.58):
  `scenery.verge_foot` and the Nook's `fern_banks` are the first fps switches.
- **0.40.18 built, read and backed up** (`docs/changes/CHANGES_v0.40.18.md`; **no marked line**): photo textures
  round 2 (hedges, leaves, bark, painted kerbs from photographs), five marshals' huts, the Conker Fields' neat bank.
  Worst view 1,035,883 / 736; textures 2,125.7 MB. Clipped hedges read as real, **tall hedges as even wallpaper
  (9,590 R)**. **Export candidate now: 0.40.18** (0.40.19 or 0.40.20 if they read clean).
- **0.40.19 is building** (started 02:41 from `staging-0.40`; logs `out/logs/build_v0.40.19/`; renders
  `work/review_builds/v0.40.19/`; 1,076 tests). Four merges, all switchable: **photo textures round 3** (T-113:
  `photo_hedge_masses`, the hedge on the two-stage material with a 128 m macro of bush masses at +-40 %, grass
  clumps; +4.6 MB; wallpaper gone at 9,590 R, **clipped hedges mottled too at 33,300 L: lower `amp` first if it reads
  as camouflage**); **the Mountain's moor from photographs** (T-114: camouflage and glints gone, banks rather flat);
  **the Mountain's posts and fences** (T-084: 884 marker posts post by post, the right row at a median 8.4 m, not
  solid; fence doubles cured); **buildings' glass, doors and slates** (T-115: a small gain). Must show: the hedge as
  two-stage in `materials.json`, about 800 R / 70 L marker posts in 43-55 km, fence doubles down, textures about
  +5 MB. Then back up, records, delete `build_lap_v0.40.14`, version 0.40.20, start lap 0.40.20.
  **An export takes about 2 h 15 min: for the evening of 20 Dec, start by late afternoon, on his word.**
- **Chris, 19 Dec, 22:35: "Work autonomously through the night; I think the photographic textures work is going to be
  critical".** **Show him the sheets**: `work/photo_textures/sheets/`, `sheets2/`, `sheets3/`, `work/moor_photo/`,
  `work/bld_photo/`, `work/bld_photo2/`, `work/banks_2/`. Honest reading: round 1 modest; round 2 real on clipped
  hedges; round 3 breaks the wallpaper; glass and doors barely show; the walls' weathering is the buildings' gain.
- **Merged for lap 0.40.20** (1,102 tests; all switchable): **banks round 2** (T-013, `scenery.banks_r2`: cut-bank
  ends tapered, the Bungalow's wedge gone; crest wander and a face swell; rock blocks at Kate's; sod bank set back
  under shaped hedges; **`fence_ends`, lap-wide: wire-fence posts single, a post at every wire end**); **buildings
  round 2** (T-115: `photo_walls_weather`, the rendered walls' albedo on UV_A with tone drift and rain runs, and
  `photo_trims`; **if walls show stretched or flat in the game, switch it off: textures and JSON only, no export**;
  white gables at Ballaugh may read dirty: `tone` 0.05 to 0.03); **the far hillsides** (T-064: `moor_far_luma`, the
  moor overlay as brightness only, no speckle; `moor_measured.near_reach` 20-70 m). Renders wanted: 49,680, 44,800,
  54,200, 53,706, 33,285, 41,000, 52,212, 23,300, 27,450, 38,140, 400, 7,560; collision at 49,690 and 49,728 L.
- **At work (three):** `photo-textures-4` (T-116, platform: weathered timber for close-board fences, rails, gates,
  posts and huts; then weathering on roofs, brick and pebble-dash; sheets `work/photo_textures/sheets4/`).
  `hedges-r5` (T-091, edge: the fringe band at 33,300 R, the hole at the hedge's foot there, a material for clipped
  hedges, the Conker bank's tone). `objects-fixes` (T-117, objects: Bray Hill's filling station, Crosby's roofs,
  Bishopscourt's post box and pier, Hailwood's sentry box and four smaller items).
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002). Review of 0.40.4: probably objects and shadow casters
  there; first test on the next drive is Shadows at his setting against Low. Export the newest good build.
- **ESTIMATED until driven: everything since 0.39.1. A section build is not the lap** (map stations; lone piers and
  wall cells only show there). **An anchor moves a row's ends to where the note was taken**: read the ends again.
  Tree "slats" (T-092, blocked on a drive): a fix tried, not merged (`trees-r4`).

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

1. Junctions: validated on 18 Dec; mouths (T-010), T-090's walls. 2. Foliage: hedges (T-091, at work), crowns
(T-092, T-074: wait for the drive). 3. Mountain views (T-064). 4. Photo textures (T-116, at work). 5. Film rows (T-069).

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
closed, #8 kept; `main` stays until 1.0). Backups: `build_lap_v0.36.0`, `v0.39.1`, `v0.40.14` to `v0.40.18`. Worktrees: `staging-0.40`,
`staging-0.39`, `trees-r4`; at work `photo-textures-4`, `hedges-r5`, `objects-fixes`. Merged, to remove when `work/` is quiet: 41.
