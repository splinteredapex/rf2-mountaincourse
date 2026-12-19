# Handoff: current state

Last updated: 19 Dec 2026, 11:30 (**0.40.7 building; two element sessions and film research at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec:** 06:45, no export today. 10:05: "Keep working autonomously for the rest of the day and through the
  night." Overnight defaults: keep all, he judges on the drive. The famous house: deferred, none of the map's named houses.
- **Chris, 19 Dec about 11:00: the black-and-white kerbs are raised in real life, verify** (T-109). Verified
  (`docs/kerb-form.md`, findings "11:25"): 13.0 km of kerb paint is a flat band on the tarmac in the build; the films
  show 13.5 of 14.6 km on raised kerbstones painted face and top (0.10-0.13 m, 0.15-0.17 m at the Gooseneck and
  Governor's), 208 m flush, 629 m with no kerb paint (survey and T-101 mistakes). **Step 2, the build, is at work**
  (session `raised-kerbs`, edge lane): the pavement's own kerb painted, a lone kerbstone elsewhere, race-week extent.
  He also asked how junctions can be misplaced with good map data: they are not (layouts sit on map nodes); it is the
  films' time-to-distance placement that is off (`docs/film-placement-audit.md`), and map junctions are the fix.
- **Chris, 19 Dec about 09:20** (`docs/decisions.md`, `CLAUDE.md` Priority 5): **race-week dressing everywhere the films
  confirm it**; crowds, campsites, cars, marshal figures, flags, bunting stay off. T-105 slice 1 merged (`c54198d`:
  posts, huts, scaffold, towers, tyre stacks, bales, the Raven's blue corner, the Bungalow's run; `docs/race-dressing.md`).
  **Slice 2 at work** (session `race-dressing`): bales chrome-bright and lying (films: matte, on end), Governor's ring as
  slumped sacks, the Bungalow's low segmented blocks, METZELER lettering, the Gooseneck's row (2025: bales, not tyres),
  four barriers that moved with the pavement in 0.40.6, then the audit's remaining rows and the 2025 Mountain rows.
- **Film reading round 2** (T-108): placement audit done, 68 anchors PROPOSED, none applied; a blind second reading is
  running, then a platform session applies only twice-supported anchors. Read today: the race-week 2025 Mountain drive
  and Hickman's 2023 lap (`docs/film-mountain2025-hickman2023.md`); the April 2025 360-degree lap is being aligned and
  read (`data/film_alignment_lap360_2025.csv` arrives uncommitted; commit with its doc when the session reports).
  **Map audit** (T-107): the course's own `sidewalk` tags are not read; 14.6 km of right side disagrees with one-film rows.
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002). Review of 0.40.4: probably objects and shadow casters
  there; first test on the next drive is Shadows at his setting against Low. Export 0.40.7 or later.
- **0.40.6** (`docs/changes/CHANGES_v0.40.6.md`): Milntown's gate and apron (T-047, checked), pavements from the films
  (T-011: 18.3 to 26.3 km of side), Glencrutchery Road at Governor's. Worst view 1,024,432 / 730. **Fault:** forecourt
  rows paved 4 m along whole cells pushed 31 walls back; fixed (`forecourt_min_confidence: high`, `51b2244`).
- **0.40.7 is building** (started 11:23 at `51b2244`, `bash tools/lap_build.sh 0.40.7 0.40.6 ...` in `staging-0.40`; logs
  `out/logs/build_v0.40.7/`; renders `work/review_builds/v0.40.7/`): yellow lines at the kerb (T-101), race-week dressing
  slice 1 (T-105), the forecourt fix. Prove: the 31 forecourt rows agree again (not 9,200-9,265 L or 27,480-27,570 R)
  and piers back near 283; `yellow_return_*` items, none `not_drawn`; kerb blocks at Kirk Michael, Ramsey, Sulby, Bray;
  no kerb yellow at Union Mills bus stop; the Gooseneck's row and tower, the Raven's blue corner, the Bungalow's run
  ending at the first building, Governor's bales, nobody at any post; cost per view. Then back up, CHANGES, changelog,
  findings, delete `build_lap_v0.40.2`, version 0.40.8.
- **Edges on side-road tarmac** (`docs/walls-on-pad-triage.md`): T-106 merged 11:30 (`5d7a8b2`, ten of 13 places, switch
  `scenery.mouths_clear_t106`; **not in 0.40.7**, goes in 0.40.8), objects T-094 (10, Ballaugh's parapets first), road T-071 (2).
  Open at Governor's (T-071): `feet_on_pad` reads the
  pillar and the island's bales about 4 m over a pad; a blue board on end at the ring; six hedge banks rose (T-091).
- **Tree "slats" (T-092, blocked on a drive):** shadows of neighbouring trees' shade sheets; a fix tried, not merged (`trees-r4`).
- **ESTIMATED until driven:** everything since 0.39.1 (flicker, hedge face and collision, pop-in, the Nook bend, fps at 2.0-2.5 km).
- **A section build is not the lap:** map stations; lone piers, pier totals and wall cells only show on the lap.
- **A survey cell's one reading is not its whole length** (0.40.6's forecourts): gate new film rules on two-film rows.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

0. Raised today: raised painted kerbs (T-109, next in the edge lane), race-week dressing (T-105). 1. Junctions: Governor's rest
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

1. Housekeeping (T-024): old bulk in `out/`, the 9 old pull requests, and `main`.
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

19 Dec, 11:20: 366 GB free. Backups kept: `build_lap_v0.36.0` (installed before 0.39.1), `v0.39.1`, `v0.40.2` to `v0.40.6`
(`v0.40.1` deleted). Worktrees: `staging-0.40` (the build), `staging-0.39`, `race-dressing` and `raised-kerbs` (at work),
`pavements-2`, `yellow-lines` and `mouths-clear` (merged, to remove when no session writes to `work/`),
`trees-r4` (unmerged WIP), one `agent-*`.
