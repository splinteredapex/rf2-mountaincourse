# Handoff: current state

Last updated: 19 Dec 2026, 09:30 (**0.40.5 built and backed up; 0.40.6 next; four sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec 06:45 (cards):** no export today: "keep adding development all today and through tonight". Overnight
  defaults: keep all, he judges on the drive. The famous house: deferred.
- **Chris, 19 Dec about 09:20** (`docs/decisions.md`, `CLAUDE.md` Priority 5, findings "09:20" and "09:30"):
  - **Race-week circuit dressing everywhere the films confirm it** (barriers, marshals' huts, tyre walls, bales, not an
    exhaustive list); crowds, campsites, cars stay off. T-105 (objects, P1, not started: both element slots are taken);
    a research session is logging huts, tyre walls and bales from the race films (`data/race_dressing_audit.csv`).
  - Cards: Governor's two markings on the course's tarmac, "draw both" (T-071); the four race-week mouths "done
    properly" (T-056, now inside T-105); the four old `agent-*` worktrees removed (one left, see Hazards).
- **Chris, 19 Dec, 07:30-08:15** (findings "08:20", "08:30"; the 2018 game video: `docs/game-video-2018-technique.md`):
  - **Milntown:** the entrance is the estate's own access at 37,179 R (his pin), not Glen Auldyn Road. Merged: the gate
    (`milntown_gate`) and its flush tarmac apron. Left on T-047: the drive beyond the piers is bare ground; wall tops flat.
  - **Pavements** "rendering as flat green patches": the films were never asked (the map alone, 2.0 m wide). Merged
    (T-011 part 1, `pavements_film`): a ground-strip survey from the 2022 car film drives the footway, at the film's
    width up to the wall or hedge; a film row takes a mapped pavement away only at high confidence
    (`remove_min_confidence`; one film, 1 spot check in 4 wrong). Session `pavements-2` at work: a second film,
    Quarterbridge, Parliament Square's corner, Douglas 59,520-60,792.
  - **Yellow lines** (T-101): audit done (`docs/yellow-lines.md`, `data/yellow_line_audit.csv`): where they run is nearly
    right, how they are drawn is wrong. Session `yellow-lines` at work on the drawing (kerb-paint dashes, returns at
    mouths, inset, Union Mills bus bay) and a frame-by-frame recheck of the "none seen" villages.
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002).
- **Review of 0.40.4** (`docs/reviews/review-v0.40.4.md`; plan turned into T-102 to T-104 and notes): footways as grass
  (answered by T-011); Cronk-ny-Mona's course paint (T-089); two faceted planting lumps (T-102); hedges still faceted
  (T-091); flat bank faces; sea where the film shows land from Kate's and the Creg (T-064); Sulby's church (T-103).
  **2.0-2.5 km is probably limited by objects and shadow casters (819 drawn, 105 casting at 2,250), not leaf overdraw:**
  first test on the next drive is Shadows at Chris's setting against Low there. Verdict: export 0.40.5 or later.
- **0.40.5** (08:12-09:21 at `a3431c1`; `docs/changes/CHANGES_v0.40.5.md`): Governor's ring and entries (T-071 part 1),
  the hedge road face (T-091 part 2), Bray Hill's garden walls stopping at the mouths (T-099 part 2), the Glen Auldyn
  corner board. Worst view 1,025,877 / 726; leaf cost, textures, piers unchanged; tarmac rows 107 to 102, 0 new. Marked
  lines traced: 560 R and 670 R lie in the opened mouths (accepted); six hedge banks rose 0.04-0.25 m (T-091 fault).
  Open: `feet_on_pad` reads Governor's pillar 4.6 m over its pad (T-071, explain before an export).
- **0.40.6 (next lap; version set) will hold** what is merged since `a3431c1`: Milntown's gate and apron, pavements from
  the film, Glencrutchery Road from Governor's ring to the mini roundabout (T-071 part 2), and what the sessions hand back.
  Prove there: no new `pad_on_road` or `walls_on_pad` row at 37,160-37,200, 59,800-59,900, 59,950-60,050; footways at
  Sulby left, Lezayre Road, Braddan 2,010-2,380 R; cost per view.
- **Tools** (`docs/build.md`): `tools/lap_build.sh`, `tools/build_compare.py` (read its marked lines first),
  `tools/switches.py --since 3e68b63` (the 70 switches Chris can reverse since 0.39.1).
- **Tree "slats" (T-092, blocked on a drive):** the panels in crowns at 2.2-2.3 km are the shadows of neighbouring trees'
  shade sheets; Shadows Low or Off removes them offline. A fix was tried, not merged (worktree `trees-r4`, `d476713`).
- **ESTIMATED until driven:** tree flicker (T-038); hedge collision (T-079) and face (T-091); pop-in (T-076, T-078); houses
  on the sea from Kate's; Signpost's give-way; the Nook bend; fps at 2.0-2.5 km for any 0.40.x; the footways' pale surface.
- **Film rows found misplaced and film anchors off:** listed in T-069, T-089 (58,250-58,520, 50 m late), T-072 (the Nook).
- **A section build is not the lap:** map stations; its pit strip clears walls on its side; one ending on a main road lays
  that road back along the course; lone piers, pier totals, wall cells and a wide view's leaf cost only show on the lap.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

0. Raised today: pavements (T-011, at work), yellow lines (T-101, at work), race-week dressing (T-105, next free slot). 1. Junctions: Governor's rest
(T-071: the A18's exit lane and splitter, ring markings, the pillar island), Cronk-ny-Mona's anchor (T-089), kerbs and stop
line (T-061), the Bungalow's paint (T-104), mouths (T-010), T-090's three walls, the planting lumps (T-102). 2. Foliage:
the verge strip that hides every foot (T-012), the hedge skyline (T-091: a 1 m road face, about +7 % hedge triangles),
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

1. Housekeeping (T-024): four old `agent-*` worktrees, old bulk in `out/`, the 9 old pull requests, and `main`.
2. Race-week dressing: do marshal figures, flags and bunting stay off with the crowds? (Default taken: yes, off.)
3. After the next drive, which overnight defaults to reverse: Mountain race-period signs covered; far hedges to 2 km, Onchan's
   ground to 3.4 km; the Crosby moved 24 m; the Creg's forecourt walls gone; rule piers capped 0.3 m over their wall; the
   bank at 9,590 R, the far coast's white strip and hedge blossom not drawn (`python tools/switches.py --since 3e68b63`).

## Hazards (read before touching these)

- **Audio device:** rF2 crashes on load (`onFatalError 11`) with no working playback device: check the headset first.
- **Film survey merge:** the committed survey is the source; settled rows are locked; `merge --dry-run` first: 0 rows.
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

19 Dec, 09:30: 368 GB free. Backups kept: `build_lap_v0.36.0` (installed before 0.39.1), `v0.39.1`, `v0.40.1` to `v0.40.5`
(`v0.40.0` deleted). Worktrees: `staging-0.40`, `staging-0.39` (the installed build's export), `pavements-2`, `yellow-lines`
(at work), `trees-r4` (unmerged WIP), one old `agent-*`. Research sessions at work: tarmac-row triage (T-096), race dressing.
