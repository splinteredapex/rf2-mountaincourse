# Handoff: current state

Last updated: 19 Dec 2026, 19:20 (**0.40.13 building; three element sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec, 17:50 and 17:55: "Keep working autonomously through the night ... I'll get an opportunity to test
  tomorrow night"** (20 Dec), then **"Don't worry, we won't hit the limit overnight. Keep working, I'll review in the
  morning"**: no usage stop line. `python tools/usage_proxy.py --since 2026-12-19T17:50` gives the night's cost for the
  morning note. **No export without his word**; name the best export candidate here for him.
- **Standing (Chris):** overnight defaults kept, judged on the drive. The famous house: deferred, do not ask.
- **Film anchors applied** (T-108, `1f58081`; `docs/film-anchors-applied.md`): 50 twice-read anchors in, 10 retired;
  every film row re-placed with its keyed data and config numbers (`tools/film_rekey.py`, `undo` restores; its ledger
  pins **data rows by line: append to `data/*.csv`, never insert**).
- **0.40.10** (`docs/changes/CHANGES_v0.40.10.md`): the film anchors alone, plus the sign limit. All 24 speed-sign
  pairs level; film check level (97.16 to 97.15 % over all station-sides). **Fault: Glen Auldyn Road's mouth at
  Milntown is walled across** (36,870-36,892 R); 55 station-sides left "agree" (16 clusters, in the CHANGES).
- **0.40.11**: hedge skyline, Governor's paint, eight mouths, corner planting. Open: two gem-cut shrubs on Governor's
  left island; the pillar drawn square.
- **0.40.12 built, read and backed up** (`docs/changes/CHANGES_v0.40.12.md`; 17:31-18:46): hedge faces (T-091 fourth
  part: brighter, toned bush by bush) and the far land's first part (T-064: `horizon.fill_fit`, `sea_curve`; the sea's
  colour is Chris's: kept, judged on the drive). No marked line: worst view 1,030,799 / 734, every other count as
  0.40.11, film check 97.19 %. **The sunlit hedge at 9,590 R is a strong yellow-green offline (as in 0.40.11): look
  there first for lime.** **The best export candidate so far**, though it still has Milntown's walled mouth.
- **0.40.13 is building** (started 18:56 at `6f48f56`, `bash tools/lap_build.sh 0.40.13 0.40.12 ...` in `staging-0.40`;
  logs `out/logs/build_v0.40.13/`; renders `work/review_builds/v0.40.13/`). It holds four merges:
  **far houses** (T-064 follow-up: `far_view.ground_reach.pieces`, +43.9k triangles at 58,300, **needs the export**;
  `horizon.building_foot`; judge the darker unhazed band at 58,250); **film anchors, slice 2** (T-108: five anchors,
  row ends re-read at 15 mouths; compare the Nook at 59,480 and 59,530 with `work/review_builds/nook/`);
  **hedge bush shapes** (T-091 fifth part, `scenery.hedges_r4.bush_shapes`: a row of bushes from 10-40 m, still panels
  within 5 m; near hedge triangles about 476k to 581k, worst view about 1.034 M); **the Bungalow's paint** (T-104:
  double white 49,610-49,671, stop lines 49,622 and 49,667, rails as flush dark lines). Must show: those counts, height
  misses not up, `signal_stop_line` rows in `road_paint_items.csv`, no "named pieces not in this build" warning.
  Milntown's mouth is still walled in it. Then back up, CHANGES, changelog, findings, delete `build_lap_v0.40.8`,
  version 0.40.14.
- **Merged for 0.40.14: dressing slice 3** (T-105, `d9c1e60`, 959 tests; `docs/race-dressing.md`): map bridge parapets
  stop at a junction mouth (`scenery.bridge_parapet_mouth_cut`: **Milntown's fix**, and Greeba, Quarterbridge, Union
  Mills); Governor's rubble pillar, printed padded block and stub; a sentry box, five scaffold stands (empty), five
  mouth closures, pads at seven posts, Barregarrow's blocks (`race_day.slice3`). Must show: no pad row at
  36,870-36,900 R, every new pad row a mouth closure, the start's stands against the pit rows. Unexplained: a 37-face
  patch of bank at 15,799 L turns from turf to rock with slice 3 on. The block against the pillar needs the road lane.
- **At work (three; Chris's card, 19 Dec; back to two if a lap fails or slows):** `verges` (T-012, edge: a foot strip
  of long grass, cow parsley and fern where the films show it; told of the board-like grass cards at 57,000).
  `bungalow-layout` (T-110, road: forecourt, Sulby Glen Road's arm, hatching; the course's mesh untouched).
  `sulby-church` (T-103, objects: the Bungalow's three signals first, then St Stephen's with its spire, the shop).
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002). Review of 0.40.4: probably objects and shadow casters
  there; first test on the next drive is Shadows at his setting against Low. Export the newest good build.
- **Tree "slats" (T-092, blocked on a drive):** neighbouring trees' shade sheets; a fix tried, not merged (`trees-r4`).
- **ESTIMATED until driven: everything since 0.39.1. A section build is not the lap** (map stations; lone piers and
  wall cells only show there). **An anchor moves a row's ends to where the note was taken**: read the ends again.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

0. Raised today: the anchors' follow-up (T-108, the Milntown fault first), dressing (T-105), pavements (T-011). 1. Junctions:
Governor's rest (T-071: ring markings, the pillar island), kerbs and stop line (T-061), the Bungalow as a junction (T-110),
mouths (T-010), T-090's three walls. 2. Foliage: the verge strip that hides every foot (T-012), the hedge face (T-091),
the Mountain's posts (T-084), crowns (T-092, blocked). 3. Mountain views: the sea band and far ridges (T-064), Kate's
outcrops (T-013). 4. Buildings: brick (T-044), lamps (T-043), Signpost blocks (T-062), Sulby's church (T-103).
5. Film rows (T-069), fps levers for the drive (T-002), settled switches (T-030).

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

19 Dec, 17:35: 365 GB free (Chris's card: `out/renders`, `out/staged`, `out/mtn_mile_tex` deleted; 8 stale pull requests
closed, #8 kept; `main` stays until 1.0). Backups: `build_lap_v0.36.0` (installed before 0.39.1), `v0.39.1`, `v0.40.8` to `v0.40.12`.
Worktrees: `staging-0.40` (the build), `staging-0.39`, `verges`, `bungalow-layout`, `sulby-church` (at work), `trees-r4`.
Merged, to remove when no session writes to `work/`: today's seventeen merges, `pavements-2`, one `agent-*`.
