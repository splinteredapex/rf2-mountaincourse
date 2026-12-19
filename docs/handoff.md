# Handoff: current state

Last updated: 19 Dec 2026, 14:45 (**0.40.9 building; two element sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec:** 06:45, no export today. 10:05: "Keep working autonomously for the rest of the day and through the
  night." Overnight defaults: keep all, he judges on the drive. The famous house: deferred, none of the map's named houses.
- **Chris, 19 Dec about 11:00 and 11:45: black-and-white kerbs are raised in real life; "Make the raised kerbs solid at
  real height"** (`docs/decisions.md`, T-109). Verified in three films (`docs/kerb-form.md`: 13.5 of 14.6 km raised) and
  **built, checked on lap 0.40.8** (`scenery.raised_kerbs_t109`): 12.9 km raised and painted (5.8 km pavement kerb,
  7.0 km lone kerbstone, in the collision mesh), crossovers at dropped rows. Left for a later slice: paint round corner
  radii, the lone stone's 0.05 m top, Ballaugh's set-back kerb, film-log kerb runs still flat, kerb lost in mouths.
- **Film anchors applied and merged 14:39** (T-108, `1f58081`, 859 tests; `docs/film-anchors-applied.md`): 50 twice-read
  anchors in, 10 retired; survey rows re-placed (roadside 2,011, race day 630, paint 635 rows over 10 m; the reason for
  the paint moves is in the findings); 638 keyed data entries and 79 config numbers moved with them (`tools/film_rekey.py`,
  `undo` restores). **Not on a lap yet: build it alone as 0.40.10** and read the film check row by row. Next slice (task
  log): car P105 at Quarry Bends (+51 m), the Jubilee Oak (2023 now +17 m), Glencrutchery's paint holds of 14 Dec.
- **Race-week dressing** (T-105; `docs/decisions.md`; life stays off): slice 1 is in 0.40.7; **slice 2 merged**
  (`67b83d6`, for 0.40.9): matte bales on end, Governor's sacks, water-filled blocks, METZELER at the Raven, the
  Gooseneck's row as bales, Crosby's mouths. Left (ready): mouth closures, padding at objects, the stands, Windy's air fence.
- **Objects off side roads merged 13:41** (T-094, `72ba06b`, 840 tests, for 0.40.9; `scenery.objects_off_roads_t094`):
  Ballaugh Bridge's railings end at Station Road and turn into Glen Road, Kirk Michael's parapet, the Parliament Square
  corner house, the start tower. Left in other lanes: the task's log. **Hedge skyline (T-091): session `hedge-skyline`**
  (edge lane, at work): 1 m rounded road face, tops not raised, the flat panel at 18,500 R.
- **Pavements part 3 merged 13:10** (T-011 with T-107 item 1, for 0.40.9; `docs/pavements.md`): the 360 lap and the
  map's `sidewalk` tags vote with the survey; lap estimate L 16.7 km, R 20.6 km of pavement (0.40.7: 25.4 in all); the
  country's 1.0-1.3 m kerbed tarmac strip drawn as a narrow footway (`contested_strip`; **Chris, 14:00: keep it
  as a footway**). Left: footways narrowed to 0.85 m before a set-back wall, no room at 25.5-26.2 km L, the pale pavement look.
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002). Review of 0.40.4: probably objects and shadow casters
  there; first test on the next drive is Shadows at his setting against Low. Export 0.40.8 or later.
- **0.40.8** (`docs/changes/CHANGES_v0.40.8.md`): raised kerbs (T-109) and ten cleared mouths (T-106), both checked.
  Edges on side-road tarmac 101 to 76; film check 97.15 % (5 rows left agree, traced: 4 inside two cleared openings,
  58,920 R a fence never built); worst view 1,026,309 / 731. Open: is the opening at 13,432 L really 27 m (T-010).
- **0.40.9 is building** (started 13:43 at `5b8c462`, `bash tools/lap_build.sh 0.40.9 0.40.8 ...` in `staging-0.40`; logs
  `out/logs/build_v0.40.9/`; renders `work/review_builds/v0.40.9/`): dressing slice 2, pavements part 3, T-094.
  Prove: `ground_strip_witnesses` in `build_info.yaml` (about L 16.7, R 20.6 km); no agreeing film row lost because a
  wall moved; no `walls_on_pad` row at 27,507-27,517, 21,947-21,950 R, 38,229-38,238 L, 60,782-60,789 R, none new; no
  blue board at 59,850; no people, vehicles, tents or flags. Then back up, CHANGES, changelog, findings, delete
  `build_lap_v0.40.4`, version 0.40.10, then lap 0.40.10 with the film anchors alone.
- **Edges on side-road tarmac** (`docs/walls-on-pad-triage.md`): left after T-106 and T-094 are road T-071 (2), Union
  Mills 4,227 R, the edge-lane rows in T-094's log. **Governor's (T-071): session `governors-paint`** (road lane, at work):
  the two markings Chris chose ("Draw both"), the A18's exit lane and splitter, ring paint, the `feet_on_pad` reading.
- **Tree "slats" (T-092, blocked on a drive):** shadows of neighbouring trees' shade sheets; a fix tried, not merged (`trees-r4`).
- **ESTIMATED until driven:** everything since 0.39.1 (flicker, hedge face and collision, pop-in, the Nook bend, fps at
  2.0-2.5 km, yellow lines, dressing, raised kerbs: clip the Gooseneck's and Governor's on purpose).
- **A section build is not the lap** (map stations; lone piers and wall cells only show on the lap). **A survey
  cell's one reading is not its whole length** (0.40.6's forecourts): gate new film rules on two-film rows.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

0. Raised today: raised kerbs (T-109, checked), dressing (T-105), pavements (T-011), anchors (T-108). 1. Junctions: Governor's rest
(T-071: the A18's exit lane and splitter, ring markings, the pillar island), Cronk-ny-Mona's anchor (T-089), kerbs and stop
line (T-061), the Bungalow's paint (T-104), mouths (T-010), T-090's three walls, the planting lumps (T-102). 2. Foliage:
the verge strip that hides every foot (T-012), the hedge skyline (T-091, at work), the Mountain's posts (T-084),
crowns (T-092, blocked). 3. Mountain views: far ridges and haze (T-064), Kate's outcrops (T-013). 4. Buildings: brick
(T-044), lamps (T-043), Signpost blocks (T-062), the pier at 19,995 L (T-094), Sulby's church (T-103). 5. Film rows
(T-069), fps levers for the drive (T-002), settled switches (T-030).

## Waiting on Chris

Only he can: **say when to export** (not today); name the "famous house on the way to Ramsey" (deferred); say where the
yellow lines looked wrong, and send the six photos listed in `docs/yellow-lines.md`; say whether the board at the Glen
Auldyn Road corner is a Milntown board; wake the screens for the HDR test (T-088); on the next drive: an fps capture,
Braddan with Shadows on Low (T-092), blue strips from the Mountain, the Nook bend's feel; the pit exit (T-048); the
mapping email (T-027); the 7 direction-sign screenshots (T-017). Never ask for a car pass on the Nook lane or Governor's.

## Cards waiting

1. Housekeeping (T-024): old bulk in `out/`, the 9 old pull requests, and `main`.
2. After the next drive, which overnight defaults to reverse: Mountain race-period signs covered; far hedges to 2 km, Onchan's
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
- **Display:** do not toggle Windows HDR or start rFactor 2 unattended. The HDR stills test needs the screens awake.

## Housekeeping

19 Dec, 13:45: 356 GB free. Backups kept: `build_lap_v0.36.0` (installed before 0.39.1), `v0.39.1`, `v0.40.4` to `v0.40.8`.
Worktrees: `staging-0.40` (the build), `staging-0.39`, `hedge-skyline`, `governors-paint` (at work), `trees-r4` (WIP).
Merged, to remove when no session writes to `work/`: today's seven merges, `pavements-2`, one `agent-*`.
