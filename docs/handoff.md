# Handoff: current state

Last updated: 20 Dec 2026, 04:59 (**0.40.20 building; three sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec, 17:50-17:55: work autonomously through the night, no usage stop line; he tests on the evening of
  20 Dec** (`python tools/usage_proxy.py --since 2026-12-19T17:50` for the morning note). **No export without his word.**
- **Film anchors** (T-108): 55 in; `tools/film_rekey.py` pins **data rows by line: append, never insert** (also `race_day`).
- **0.40.12 to 0.40.18** (`docs/changes/`): hedge faces and bush shapes (T-091), far land and houses (**needs the export**),
  the Bungalow junction, Sulby crossroads, verges, **the K tree**, **Bishopscourt**, photo textures rounds 1-2, five
  marshals' huts. Leaf overdraw at 59,700 is the lap's highest (17.58): `scenery.verge_foot` and the Nook's
  `fern_banks` are the first fps switches. **0.40.18 (no marked line) is the safe export candidate.**
- **0.40.19 built, read and backed up** (`docs/changes/CHANGES_v0.40.19.md`; four marked lines, all traced): photo
  textures round 3 (T-113), the Mountain's moor from photographs (T-114), the Mountain's marker posts and fences
  (T-084: posts 78 L / 766 R at a median 8 m; fence doubles 134 / 34 m), buildings' glass, doors, slates (T-115).
  Worst view unchanged (1,035,883 / 736); textures 2,160.2 MB (+34.5: the hedge's legacy detail map, the moor bank's
  grain, 8.8 MB of stale files). Film check 97.18 % (11,370 L: a stale film row). **Readings: tall hedges no longer
  wallpaper but the patches are strong (9,590 R; `photo_hedge_masses` `amp` 0.4 is the dial); the posts read as the
  films. Two faults, both fixed for the lap after 0.40.20: a grey outbuilding at 18,340 R, a cream house at 49,470 R.**
- **0.40.20 is building** (started 04:11 from `staging-0.40`; logs `out/logs/build_v0.40.20/`; renders
  `work/review_builds/v0.40.20/`; 1,108 tests). All switchable: **banks round 2** (T-013, `scenery.banks_r2`:
  cut-bank ends tapered, crest wander, a face swell, rock blocks at Kate's, **`fence_ends` lap-wide: a post at every
  wire end**); **buildings round 2** (T-115: `photo_walls_weather`, rendered walls' albedo on UV_A with tone drift
  and rain runs, `photo_trims`; **if walls show stretched or flat in the game, switch it off: textures and JSON only,
  no export**); **the far hillsides** (T-064: `moor_far_luma`, `moor_measured.near_reach`); **timber from
  photographs** (T-116: `photo_fence_boards`, close-board fences as weathered boards, Ballaugh 27,450 L;
  `photo_fence_posts`, wire-fence posts grey; +4.5 MB). Must show: `banks_r2_*` stats, single wire-fence posts,
  collision at 49,690 and 49,728 L, `c_fence` at 1024 px. Then back up, records, delete `build_lap_v0.40.15`,
  version 0.40.21. **An export takes about 2 h 15 min: for the evening of 20 Dec, start by late afternoon, on his word.**
- **Chris, 19 Dec, 22:35: photo textures are "critical". Show him the sheets**: `work/photo_textures/sheets/` to `sheets4/`,
  `work/moor_photo/`, `work/bld_photo2/`, `work/banks_2/`, `work/hedges_r5/`. Round 1 modest; 2 real on clipped hedges; 3 strong.
- **Merged for lap 0.40.21** (1,136 tests): **objects follow-ups** (T-117: Bray Hill's filling station, Crosby's slate roofs,
  Glen Tramman's store, Milntown's sheeting, the Bedstead's false scaffold gone, the 11th Milestone's outline left out, the
  Victory Cafe's neighbour a low clad block); **hedges round 5** (T-091, `scenery.hedges_r5`: the band at 33,300 R cured, it was
  the leaning sprays; the foot on the set-back bank; **clipped hedges on `hedge_clipped`**, even again, +22.4 MB; the Conker
  bank's stone darker, perhaps too dark); **buildings by rule** (T-120, after the QA `docs/reviews/qa-buildings-v0.40.19.md`:
  43 of 107 map outlines drawn wrong; `roof_rule_t120`: rule-tiled roofs 410 to 196, as 44 read in the films; `qa_buildings_t120`:
  31 of the QA's 37 actions, the Signpost bungalows, six Mountain shelters, Kate's outbuilding; `barn_fix_t120`: 25 barns
  become houses). Render 375, 395, 7,530, 18,330, 49,470, 33,300, 9,590, 35,880, 35,960, 58,700, 58,377, 38,950, 46,170,
  47,468, 50,792, 30,719, 42,039, 35,371. **Check no Mountain shelter is drawn twice** (`glazed_hut` registers as a hut).
- **At work (three):** `ktree-field` (T-121, far: tall plant cards in the K tree's field, where the films show mown parkland).
  `fences-edges` (T-122, edge: grey fences, Ballaugh's fence shape, grey post-and-rail, Bray's brick wall, Bishopscourt's
  post box). `buildings-r3` (T-123, objects: a film row copying a neighbour's look, the QA's leftovers, three buildings the
  map lacks, the red tile's tone). **All append at the end of `scenery:`: keep both sides.** T-118 waits for the drive.
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002). Review of 0.40.4: probably objects and shadow casters
  there; first test on the next drive is Shadows at his setting against Low. Export the newest good build.
- **ESTIMATED until driven: everything since 0.39.1. A section build is not the lap** (map stations; lone piers and
  wall cells only show there). **An anchor moves a row's ends to where the note was taken**: read the ends again.
  Tree "slats" (T-092, blocked on a drive): a fix tried, not merged (`trees-r4`).

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

1. Junctions: validated on 18 Dec; mouths (T-010), T-090's walls. 2. Foliage: hedges (T-091 round 5 merged), crowns (T-092, T-074:
after the drive). 3. Mountain views (T-064). 4. Photo textures (T-116 merged; fences next). 5. Film rows (T-069).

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
closed, #8 kept; `main` stays until 1.0). Backups: `build_lap_v0.36.0`, `v0.39.1`, `v0.40.15` to `v0.40.19`. Worktrees: `staging-0.40`,
`staging-0.39`, `trees-r4`; at work `ktree-field`, `fences-edges`, `buildings-r3`. Merged, to remove when quiet: 46.
