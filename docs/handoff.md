# Handoff: current state

Last updated: 19 Dec 2026, 10:10 (**0.40.6 building; two element and two research sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec:** 06:45, no export today. 10:05: "Keep working autonomously for the rest of the day and through the
  night." Overnight defaults: keep all, he judges on the drive. The famous house: deferred, none of the map's named houses.
- **Chris, 19 Dec about 09:20** (`docs/decisions.md`, `CLAUDE.md` Priority 5, findings "09:20" and "09:30"):
  - **Race-week circuit dressing everywhere the films confirm it** (barriers, marshals' huts, tyre walls, bales, not an
    exhaustive list); crowds, campsites, cars, marshal figures, flags, bunting stay off. T-105: session `race-dressing` at
    work; the film audit is in (`docs/race-dressing-audit.md`: 471 pieces, 189 not drawn; bales, tyre stacks, air fence
    and pole pads read as primitives, to be remodelled first).
  - **Film reading round 2** (T-108, his go-ahead 10:05): placements first (research session at work,
    `docs/film-placement-audit.md` to come), more witnesses (research session, `docs/film-witnesses.md`), then villages,
    junctions and corners at 5 m from full-size frames with two witnesses. **Map audit** (T-107): the course's own
    `sidewalk` tags are not read; 14.6 km of the right side disagrees with one-film rows.
  - Cards: Governor's two markings on the course's tarmac, "draw both" (T-071); the four race-week mouths "done
    properly" (T-056, now inside T-105); the four old `agent-*` worktrees removed (one left, see Hazards).
- **Chris, 19 Dec, 07:30-08:15** (findings "08:20", "08:30"; the 2018 game video: `docs/game-video-2018-technique.md`):
  - **Milntown:** the entrance is the estate's own access at 37,179 R (his pin), not Glen Auldyn Road. Merged: the gate
    (`milntown_gate`) and its flush tarmac apron. Left on T-047: the drive beyond the piers is bare ground; wall tops flat.
  - **Pavements** "rendering as flat green patches": the films were never asked (the map alone, 2.0 m wide). Merged
    (T-011 part 1, `pavements_film`): a ground-strip survey from the 2022 car film drives the footway, at the film's
    width up to the wall or hedge; a film row takes a mapped pavement away only at high confidence
    (`remove_min_confidence`). Part 2 merged (09:40): 388 checkpoints read from the 2023 onboard; the first survey was
    wrong on 24 % (L) and 41 % (R) of contested metres; high now means two films agree; Sulby school, Quarterbridge,
    Parliament Square, Douglas read; `forecourt_paving`. Left: 72 km of side on one film, narrow kerbed strips (T-011).
  - **Yellow lines** (T-101): audit done (`docs/yellow-lines.md`, `data/yellow_line_audit.csv`): where they run is nearly
    right, how they are drawn is wrong. Session `yellow-lines` at work on the drawing (kerb-paint dashes, returns at
    mouths, inset, Union Mills bus bay) and a frame-by-frame recheck of the "none seen" villages.
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002).
- **Review of 0.40.4** (`docs/reviews/review-v0.40.4.md`): 2.0-2.5 km is probably limited by objects and shadow casters, not
  leaf overdraw: first test on the next drive is Shadows at Chris's setting against Low there. Export 0.40.5 or later.
- **0.40.5** (`docs/changes/CHANGES_v0.40.5.md`): Governor's ring and entries, the hedge road face, Bray Hill's garden
  walls stopping at the mouths, the Glen Auldyn corner board. Worst view 1,025,877 / 726; tarmac rows 107 to 102, 0 new.
  Open: six hedge banks rose 0.04-0.25 m (T-091); `feet_on_pad` reads Governor's pillar 4.6 m over its pad (T-071).
- **0.40.6 is building** (started 09:42 at `7ca2cff`, `bash tools/lap_build.sh 0.40.6 0.40.5 ...` in `staging-0.40`; logs
  `out/logs/build_v0.40.6/`; renders `work/review_builds/v0.40.6/`): Milntown's gate and apron, pavements from the films
  (both parts), Glencrutchery Road from Governor's ring (T-071 part 2). Prove: no new `pad_on_road` or `walls_on_pad` row
  at 37,160-37,200, 59,800-59,900, 59,950-60,050; no green strip at 1,930 R, 2,400-2,560 R, 31,105-31,178 R; `ground_strip`
  in `build_info.yaml` (film removes about 3.1 km); cost per view. Then back up, CHANGES, changelog, findings, delete v0.40.1.
- **Edges on side-road tarmac triaged** (`docs/walls-on-pad-triage.md`): 20 places still block a side road in 0.40.5: edge
  T-106 (13), objects T-094 (8, Ballaugh's parapets first), road T-071 (2). NextGIS and Geofabrik: nothing to buy.
- **Tree "slats" (T-092, blocked on a drive):** shadows of neighbouring trees' shade sheets; a fix tried, not merged (`trees-r4`).
- **ESTIMATED until driven:** tree flicker (T-038); hedge collision (T-079) and face (T-091); pop-in (T-076, T-078); houses
  on the sea from Kate's; Signpost's give-way; the Nook bend; fps at 2.0-2.5 km for any 0.40.x; the footways' pale surface.
- **Film rows found misplaced and film anchors off:** listed in T-069, T-089 (58,250-58,520, 50 m late), T-072 (the Nook).
- **A section build is not the lap:** map stations; the pit strip clears walls; lone piers, pier totals and wall cells only show on the lap.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

0. Raised today: yellow lines (T-101) and race-week dressing (T-105), both at work. 1. Junctions: Governor's rest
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
2. After the next drive, which overnight defaults to reverse: Mountain race-period signs covered; far hedges to 2 km, Onchan's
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

19 Dec, 09:45: 368 GB free. Backups kept: `build_lap_v0.36.0` (installed before 0.39.1), `v0.39.1`, `v0.40.1` to `v0.40.5`
(`v0.40.0` deleted). Worktrees: `staging-0.40` (the build), `staging-0.39`, `yellow-lines`, `race-dressing` (at work),
`pavements-2` (merged, to remove when no session writes to `work/`), `trees-r4` (unmerged WIP), one old `agent-*`.
