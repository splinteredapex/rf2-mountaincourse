# Handoff: current state

Last updated: 20 Dec 2026, 07:51 (**0.40.22 building; three sessions at work; export at 15:00 on Chris's word**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec, 17:50-17:55: work autonomously through the night, no usage stop line; he tests on the evening of
  20 Dec** (`python tools/usage_proxy.py --since 2026-12-19T17:50` for the morning note). 
  **Chris, 20 Dec, 06:00 (card): export the newest clean lap at 15:00. 07:55: "Don't sacrifice quality to achieve today's
  timings"; late is fine, he can test another day. So 15:00 is a target: the export waits for a clean lap with T-135 in it.**
- **Film anchors** (T-108): 55 in; `tools/film_rekey.py` pins **data rows by line: append, never insert** (also `race_day`).
- Leaf overdraw at 59,700 is the lap's highest (17.58): `scenery.verge_foot`, the Nook's `fern_banks` are the first fps switches.
- **0.40.19 and 0.40.20** (`docs/changes/`): photo textures round 3, the moor from photographs, marker posts, banks round 2,
  **buildings' walls weathered** (`photo_walls_weather`; **if walls show stretched or flat in the game, switch it off:
  textures and JSON only, no export**). Tall hedge patches are strong (9,590 R; `photo_hedge_masses` `amp` 0.4 is the dial).
- **0.40.21 built, read and backed up** (05:47-06:59; `docs/changes/CHANGES_v0.40.21.md`): objects follow-ups (T-117), hedges
  round 5 (T-091), buildings by rule and round 3 (T-120, T-123), the K tree's field (T-121), fences (T-122). Worst view
  1,036,303 / 737; textures 2,216.7 MB (+52: `hedge_clipped` writes two 22.4 MB maps, T-118); film check 97.18 %. Four marked
  lines, all existing objects under new names. The Mountain Box's bales read as a black ball from the approach (46,170).
- **0.40.22 is building** (07:22, `staging-0.40` at `e88aa9c`; logs `out/logs/build_v0.40.22/`; 1,198 tests): the "In lap
  0.40.22 too" list below plus **T-129** (Glen Vine's cottages, the green store 7,636 L, Sulby's bungalow; Gorse Lea's air
  fence a plain red cushion; Kate's cabin dropped). Must show: left fence gaps under 126 m, height misses under 22,
  `tools/edge_height_audit.py` hedge over 2 m about 27 km (was 33.3), the Mountain's verge straw-olive at 47,250, no
  hedge lost where the films show one. Then back up, records, delete `build_lap_v0.40.17`, version 0.40.23.
- **Chris, 19 Dec, 22:35: photo textures are "critical". Show him the sheets**: `work/photo_textures/sheets/` to `sheets5/`,
  `work/hedges_r5/`, `work/fences_edges/`, `work/edge_heights/`, `work/mountain_verges2/`, `work/qa_lap/`, `work/qa_lap2/`.
- **In lap 0.40.22 too:** bank run-outs (T-124, `scenery.banks_r3`; Kate's grey band still wrong, `cuttings.outcrops`); photo
  textures round 5 (T-125: 70 % of the off-road screen photographed; **shape, not texture, now holds views back**); the
  Mountain's verges (T-127, `scenery.mountain_verges`: vertex colour, needs the export; still mown-smooth); edge heights
  (T-128, `scenery.edge_heights_t128`: 8.75 km of hedge lowered; seven QA places from the films). **QA renders at 0.9 m
  make 1 m edges look taller than the films (shot from 1.3 m or more): render at 1.2 m too.**
- **Chris, 20 Dec, 07:44: a raised kerb is likely painted black and white, not plain beside a broken white line** (T-135,
  `docs/decisions.md`, findings 07:50). The survey reads a broken edge line on 13.0 km L / 14.1 km R; 8.1 / 10.4 km of it
  has no kerb paint, yellow line or kerb-form row (Lezayre Road 36,040-37,620 L the longest). **Do not remove
  black-and-white kerbs on a QA's word** (round 1's action 10 is not acted on).
- **Merged, for lap 0.40.23** (1,211 tests): the Mountain's tufts and coarser verge ground (T-130, `scenery.mountain_tufts`,
  `moor_verge_rough` +10.9 MB; overdraw 0.94 screens at 47,250; also changes the lowland `moor_verge` strips until T-134);
  edge kinds (T-131, `scenery.edge_kinds_t131`: 0.9 km of contested hedge as low growth, Handley's rail on the bank).
- **QA round 2** (T-132, `docs/reviews/qa-lap-v0.40.21.md`, sheets `work/qa_lap2/sheets/`): 60 more stations at eye 1.2 m;
  score 0 at 1, 1 at 26, 2 at 33; no road fault. Faceted lumps 12 stations (T-133), **too open 10** (lawn and parkland
  trees where the films show hedge, bank or scrub: T-136), wrong edge kind 8, pastel house fronts and missing race-week
  dressing 6 each (T-137), the black curve over the moor (T-138).
- **At work (three):** `kerb-paint` (T-135, road). `hedge-forms` (T-133, edge: faceted lumps, flat hedge walls).
  `mountain-verges-3` (T-134, far: a continuous long-grass band, the Mountain verge on its own material).
  **Config appends at the end of `scenery:`: keep both sides.** Next as slots free: T-137 (objects), T-136 (edge, after
  T-133), T-138 (far, after T-134). **Targets only: 0.40.22 read 08:55; last lap starts about 13:00; export about 15:00.**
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

20 Dec, 07:21: 279 GB free. Backups: `build_lap_v0.36.0`, `v0.39.1`, `v0.40.17` to `v0.40.21`. Worktrees: `staging-0.40`,
`staging-0.39`, `trees-r4`; at work `kerb-paint`, `hedge-forms`, `mountain-verges-3`. Merged, to remove when quiet: 57.
