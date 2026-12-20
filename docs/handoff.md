# Handoff: current state

Last updated: 20 Dec 2026, 00:51 (**0.40.17 building; three element sessions at work; nothing exported**).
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
- **0.40.16 built, read and backed up** (`docs/changes/CHANGES_v0.40.16.md`; 22:45-00:04): verges part 2 (T-012), the
  Bungalow's left strip and Parliament Square's stop line (T-061), dressing slice 4 (T-105). **No marked line**; worst
  view 1,034,353 / 734; film check 97.24 %; fence doubles left 178 m; **the holed fence at Governor's is gone.**
  **Export candidate now: 0.40.16 (reads clean).**
- **0.40.17 is building** (started 00:05 from `staging-0.40`; logs `out/logs/build_v0.40.17/`; renders
  `work/review_builds/v0.40.17/`; 1,036 tests): the hedge's lower face (T-091 sixth part, `hedges_r4.lower_face`: near
  hedge triangles about +9 %, 634,600); **the K tree** (T-111, 35,778 L) with the avenue and painted kerbs;
  **Bishopscourt** (T-112: house, tower and chapel at 25,238-25,282 L, glen piers 25,367 R); **photo textures round 1**
  (T-113, `texture_budget.items.photo_*`, +28.7 MB; a modest gain); **hedges behind the race barriers** (T-049,
  `hedges_behind_barriers`), the Conker Fields' and Bishopscourt's edges, and `newer_film_keeps_look` (lap-wide: 13
  fence rows, mostly railings, take their filmed look). Must show: `tools/hedge_barrier_check.py` near 0; worst view
  and alpha (hedge triangles up); renders 33,300, 18,450, 9,050, 9,338, 39,845, 35,720-35,960, 25,190-25,350, 38,140
  and the railings at 1,101, 2,872, 27,485, 37,984. Then back up, records, delete `build_lap_v0.40.12`, version 0.40.18.
  An export takes about 2 h 15 min: for a test on the evening of 20 Dec, start by late afternoon, on Chris's word.
- **Chris, 19 Dec, 22:35, going to bed: "Work autonomously through the night; I think the photographic textures work is
  going to be critical to improve the quality of our product."** He drove Pearson's course in the normal game to
  compare (never unpacked; `docs/decisions.md`): its textures read better (photographic), our 3D elements better.
- **Merged since 0.40.17 started (for lap 0.40.18; 1,046 tests at `83c38ae`):** marshals' huts (T-105 slice 5: 75
  corners read in three films, five huts confirmed and drawn: Gorse Lea, 11th Milestone, Barregarrow, Sky Hill,
  Ramsey Hairpin; `race_day.slice5.marshal_huts`); the Conker Fields' right bank made neat and Bishopscourt's fence
  line and lawn wall (T-049 round 2: `conker_bank_neat_t049`, `bishopscourt_edges_r2_t049`). **0.40.17's Conker bank
  shows dark upright cards: judge that place on 0.40.18.** Renders: 11,355, 18,342, 20,315, 36,065, 39,312, 35,752,
  35,960, 25,150, 25,350.
- **At work (three):** `photo-textures-2` (T-113 round 2, **the night's first priority**: hedge faces, tree crowns, bark
  and painted kerbs from CC0 photographs; it has `hedgeart.py`, `leafart.py` and the kerb skin on loan; sheets in
  `work/photo_textures/sheets2/`, round 1's in `sheets/`: **show Chris both**). `moor-photo` (T-114, far: the
  Mountain's moor ground, plants and banks from CC0 photographs; sheets `work/moor_photo/sheets/`). `mountain-edge-2`
  (T-084 round 2, edge: marker posts post by post from the films, fence doubles and gaps, two edge fixes at the huts).
  **Next objects slot, once round 2 frees `textures.py`: buildings' windows, doors and roofs from CC0 photographs.**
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
closed, #8 kept; `main` stays until 1.0). Backups: `build_lap_v0.36.0`, `v0.39.1`, `v0.40.12` to `v0.40.16`. Worktrees: `staging-0.40`,
`staging-0.39`, `trees-r4`; at work `photo-textures-2`, `moor-photo`, `mountain-edge-2`. Merged, to remove when `work/` is quiet: 33.
