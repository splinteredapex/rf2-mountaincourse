# Handoff: current state

Last updated: 20 Dec 2026, 11:42 (**0.40.24 built and backed up; two sessions finishing; then one last lap, export, close**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec, 17:50-17:55: work autonomously through the night, no usage stop line; he tests on the evening of
  20 Dec** (`python tools/usage_proxy.py --since 2026-12-19T17:50` for the morning note). 
  **Chris, 20 Dec, 06:00 (card): export the newest clean lap at 15:00. 07:55: "Don't sacrifice quality to achieve today's
  timings"; late is fine. 10:45: "Don't start any new work now. Once the current agents finish, let's merge, build and
  export. Then update all documentation so we can close this session gracefully." So: no new sessions; when T-143 and
  T-140 are in and tested, one last lap, read it, export and install it, then the records.**
- **Film anchors** (T-108): 55 in; `tools/film_rekey.py` pins **data rows by line: append, never insert** (also `race_day`).
- Leaf overdraw at 59,700 is the lap's highest (17.58): `scenery.verge_foot`, the Nook's `fern_banks` are the first fps switches.
- **0.40.19 to 0.40.21** (`docs/changes/`): photo textures round 3, the moor from photographs, marker posts, banks,
  **buildings' walls weathered** (`photo_walls_weather`; **if walls show stretched or flat in the game, switch it off:
  textures and JSON only, no export**), hedges round 5, buildings by rule, fences. `photo_hedge_masses` `amp` 0.4 is the dial.
- **0.40.22** (`docs/changes/CHANGES_v0.40.22.md`): T-124, T-125, T-127 to T-129. Hedge over 2 m 33.3 to 27.7 km; the film
  check's 8 station-sides (97.13 %) are T-128's corrections against stale rows (T-069). Ballahutchin open; cushion plain red.
- **Chris, 19 Dec, 22:35: photo textures are "critical". Show him the sheets**: `work/photo_textures/sheets/` to `sheets5/`,
  `work/hedges_r5/`, `work/fences_edges/`, `work/edge_heights/`, `work/mountain_verges2/`, `work/qa_lap/`, `work/qa_lap2/`.
- **Shape, not texture, now holds views back** (70 % of the off-road screen is photographs). Kate's grey band still wrong
  (`cuttings.outcrops`). **Render at 1.2 m: 0.9 m makes 1 m edges look taller than the films (shot from 1.3 m or more).**
- **Chris, 20 Dec, 07:44: a raised kerb is likely painted black and white, not plain beside a broken white line** (T-135,
  `docs/decisions.md`, findings 07:50 and 08:36). **Do not remove black-and-white kerbs on a QA's word** (round 1's action
  10 is not acted on). He may name stretches whose kerb is plain: add them to `kerb_edge_paint_t135.plain_kerb_m`.
- **0.40.23 built, read and backed up** (08:56-10:01; `docs/changes/CHANGES_v0.40.23.md`; **no marked line**): **the kerb
  paint** (T-135, `scenery.kerb_edge_paint_t135`: 8,647 m of kerb newly painted, broken edge line 15.28 to 5.25 km,
  give-ways unchanged; every run in `kerb_edge_paint.csv` and `docs/kerb-form.md`), the Mountain's tufts (T-130) and
  long-grass band on `moor_verge_mtn` (T-134, T-139; brighter than the straw, short straight strips close to the eye),
  edge kinds (T-131). Worst view 1,036,983 / 737; textures 2,232.8 MB; scenery objects 14,389 (+1,331 on the Mountain).
- **QA round 2** (T-132, `docs/reviews/qa-lap-v0.40.21.md`, `work/qa_lap2/sheets/`): 60 stations at eye 1.2 m, no road fault.
- **0.40.24 built, read and backed up** (10:18-11:25; `docs/changes/CHANGES_v0.40.24.md`; **no marked line**): hedge forms
  (T-133: tops rounded, no pale pyramids; faces still flat planes) and objects (T-137: 30 painted buildings kept, dressing at
  six places). Height misses 21 to 14; overdraw at 59,700 17.66. Wrong: Halfway House stand, black bales at 46,130 R (T-141).
- **Merged for 0.40.25, tested (1,273), not yet on a lap:** T-136 (`scenery.edges_open_t136`: 14 too-open places, two fence
  gaps, and **`level_verge`: about 6.6 km of verge held level with the road, lifts to 3.5 m**: read it on the lap, check
  17,160 R) and T-138 (`far_land.june_fields_t138`; `scenery.far_walls_t138`, about +60-100 objects; the sea pinned by a test).
- **Kerb QA** (T-142, `docs/reviews/qa-kerb-paint-v0.40.23.md`): 93 % of T-135's changes confirmed in three films. Wrong:
  421 m plain kerb, 188 m real line on tarmac, three kept lines, about 800 m of solid line lost, 1,258 m of painted kerb
  not built, Cronk-y-Voddy's pattern (white blocks, 4-5 m gaps). **Chris, 11:20: Greeba 9,884-10,063 R is a raised kerb,
  painted; May Hill 38,462-38,530 L and 10,745-10,755 R are painted. And: no check lap, one final version (0.40.25).**
- **At work (two, the last today):** `kerb-fixes` (T-143, road: the QA's high and medium corrections behind a switch).
  `hedge-bodies` (T-140, edge: the black rectangle at 44,301, the wall at 53,469 L, dark near walls, then the flat hedge
  bodies; its steps 3 and 4 dropped on Chris's word and stay in the task). T-141 (objects) was stopped at launch: ready.
  **Config appends at the end of `scenery:`: keep both sides.**
- `6d09caf` "Course Logger 1.1.0" came from a cloud session on 20 Dec 05:35 (pull request 13's patch); Chris: keep it.
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002). Review of 0.40.4: probably objects and shadow casters
  there; first test on the next drive is Shadows at his setting against Low. Export the newest good build.
- **ESTIMATED until driven: everything since 0.39.1. A section build is not the lap** (map stations; lone piers and
  wall cells only show there). **An anchor moves a row's ends**: read them again. Tree "slats" (T-092): `trees-r4`, unmerged.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

1. Junctions: validated on 18 Dec; mouths (T-010), T-090's walls. 2. Foliage: hedges (T-091 round 5 merged), crowns (T-092, T-074:
after the drive). 3. Mountain views (T-064). 4. Photo textures (round 5, T-125). 5. Film rows (T-069).

## Waiting on Chris

Only he can: judge the photo-texture sheets; a photo of the Bungalow forecourt's "AHEAD ONLY"; where the yellow lines
looked wrong and the six photos in
`docs/yellow-lines.md`; whether the board at the Glen Auldyn Road corner is a Milntown board; wake the screens for the
HDR test (T-088); on the next drive: an fps capture, Braddan with Shadows on Low (T-092), the far sea from Kate's and
the Creg, blue strips from the Mountain, the Nook bend's feel; the pit exit (T-048); the mapping email (T-027); the 7
direction-sign screenshots (T-017). Never ask for a car pass on the Nook lane or Governor's.

## Cards waiting

1. After the next drive, which overnight defaults to reverse: Mountain race-period signs covered; far hedges to 2 km, Onchan's
   ground to 3.4 km; the Crosby moved 24 m; the Creg's forecourt walls gone; rule piers capped 0.3 m over their wall; the
   bank at 9,590 R, the far coast's white strip and hedge blossom not drawn (`python tools/switches.py --since 3e68b63`).

Answered 20 Dec: export at 15:00; logger commit stays; Sulby's corner the 2025 house (T-103); Gorse Lea's air fence plain red.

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

20 Dec, 11:42: 251 GB free. Backups: `build_lap_v0.36.0`, `v0.39.1`, `v0.40.20` to `v0.40.24`. Worktrees: `staging-0.40`,
`staging-0.39`, `trees-r4`; at work `kerb-fixes`, `hedge-bodies`. Merged or empty (`objects-3`), to remove when quiet: 64.
