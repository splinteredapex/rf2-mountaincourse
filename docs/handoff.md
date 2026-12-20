# Handoff: current state

Last updated: 20 Dec 2026, 02:11 (**0.40.18 building; three element sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec, 17:50-17:55: work autonomously through the night, no usage stop line; he tests on the evening of
  20 Dec** (`python tools/usage_proxy.py --since 2026-12-19T17:50` for the morning note). **No export without his word.**
- **Film anchors** (T-108): 55 in; `tools/film_rekey.py` pins **data rows by line: append, never insert** (also `race_day`).
- **0.40.12 to 0.40.15** (`docs/changes/`): hedge faces and bush shapes (T-091), far land and houses (T-064; the far
  ground **needs the export**), the Bungalow as a junction (T-110), dressing slice 3, Sulby crossroads (T-103), verges
  part 1 (T-012), Governor's part 4 (T-071). **Look for lime first at 9,590 R.** Leaf overdraw at 59,700 is the lap's
  highest (17.58): `scenery.verge_foot` and the Nook's `fern_banks` are the first switches if fps is short.
- **0.40.16 built, read and backed up** (`docs/changes/CHANGES_v0.40.16.md`): verges part 2 (T-012), the Bungalow's
  left strip and Parliament Square's stop line (T-061), dressing slice 4 (T-105). No marked line; the holed fence at
  Governor's is gone.
- **0.40.17 built, read and backed up** (`docs/changes/CHANGES_v0.40.17.md`; 00:05-01:22): the hedge's lower face
  (T-091), **the K tree** and the Conker Fields (T-111), **Bishopscourt** (T-112), photo textures round 1 (T-113),
  hedges behind the race barriers and the edges at both places (T-049). Worst view 1,036,021 / 734; textures 2,119 MB;
  **foliage inside barriers 1,439 vertices to 6**; alpha unchanged; film check 97.19 % (six Bishopscourt cells read
  stale 2023 rows: T-069). **Its Conker bank on the right shows dark upright cards** (cured in 0.40.18).
  **Export candidate now: 0.40.17, or 0.40.18 if it reads clean (it has the photographic hedges).**
- **0.40.18 is building** (started 01:23 from `staging-0.40`; logs `out/logs/build_v0.40.18/`; renders
  `work/review_builds/v0.40.18/`; 1,051 tests): **photo textures round 2** (T-113: hedge face, fringe and clusters
  from a CC0 beech hedge photograph, smooth bark, kerb tone, painted kerbs on painted-concrete materials; +0 MB;
  clipped hedges read as real leaves, **tall hedges at 9,590 R and 18,450 R read as even wallpaper: round 3 is on it;
  `photo_hedge_face: false` restores the drawn face**); marshals' huts (T-105 slice 5: five confirmed in three films);
  the Conker Fields' neat right bank and Bishopscourt's fence line (T-049 round 2). Must show: textures MB unchanged;
  objects (kerb paint adds up to 2 draw calls a Markings chunk); renders 9,590, 18,450, 33,300, 3,137, 35,752, 35,960,
  38,140, 25,150, 25,350, 11,355, 18,342, 20,315, 36,065, 39,312. Then back up, records, delete `build_lap_v0.40.13`,
  version 0.40.19. An export takes about 2 h 15 min: for the evening of 20 Dec, start by late afternoon, on his word.
- **Chris, 19 Dec, 22:35: "Work autonomously through the night; I think the photographic textures work is going to be
  critical".** He compared Pearson's course in the normal game (never unpacked): its textures better, our 3D better.
- **At work (three):** `photo-textures-3` (T-113 round 3, **the night's first priority**: light and shade across the
  tall hedges' photographic face, verge and field grass, tree crowns; it has `hedge_bushes.py` on loan; sheets
  `work/photo_textures/sheets3/`, rounds 1 and 2 in `sheets/` and `sheets2/`: **show Chris all three**).
  `bld-photo` (T-115, objects: windows, doors and roofs from CC0 photographs; `work/bld_photo/`). `banks-2` (T-013
  round 2, edge: bank ends tapered, the Mountain's cut-bank faces given shape, Kate's outcrop, Kerrowmoar's foot).
- **Merged for lap 0.40.19:** the Mountain's moor from CC0 photographs (T-114, `3c42a0a`; +0 MB): ground grain, cut
  banks, plant cards; sheets `work/moor_photo/sheets/`: camouflage and glints gone, banks rather flat, heather weak
  at 54,200. The Mountain's posts and fences round 2 (T-084, 1,061 tests): 884 marker posts post by post from the
  360 lap (right row at a median 8.4 m, not 40-60 m; not solid), fence doubles cured at the Gooseneck and Bungalow,
  edges at two huts. Renders wanted: 41,000, 44,800, 49,680, 54,200, 49,300, 45,000, 50,700, 49,470, 11,355, 18,342.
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
closed, #8 kept; `main` stays until 1.0). Backups: `build_lap_v0.36.0`, `v0.39.1`, `v0.40.13` to `v0.40.17`. Worktrees: `staging-0.40`,
`staging-0.39`, `trees-r4`; at work `photo-textures-3`, `bld-photo`, `banks-2`. Merged, to remove when `work/` is quiet: 36.
