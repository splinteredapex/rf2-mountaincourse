# Handoff: current state

Last updated: 19 Dec 2026, 16:20 (**0.40.11 building; two element sessions at work; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec:** 06:45, no export today. 10:05: "Keep working autonomously for the rest of the day and through the
  night." Overnight defaults: keep all, he judges on the drive. The famous house: deferred, none of the map's named houses.
- **Raised kerbs** (Chris, 19 Dec: "Make the raised kerbs solid at real height"; T-109, `docs/kerb-form.md`): checked on
  lap 0.40.8, 12.9 km raised and painted, in the collision mesh. Later slice: corner radii, lone stone top, Ballaugh.
- **Film anchors applied and merged 14:39** (T-108, `1f58081`; `docs/film-anchors-applied.md`): 50 twice-read anchors
  in, 10 retired; survey rows re-placed (roadside 2,011, race day 630, paint 635 rows over 10 m; the reason for the paint
  moves is in the findings); 638 keyed data entries and 79 config numbers moved with them (`tools/film_rekey.py`, `undo`
  restores; its ledger pins **data rows by line: append to `data/*.csv`, never insert**). Next slice (task log): car
  P105 at Quarry Bends (+51 m), the Jubilee Oak (2023 now +17 m), Glencrutchery's paint holds of 14 Dec.
- **0.40.10 built, read and backed up** (`docs/changes/CHANGES_v0.40.10.md`): the film anchors alone, plus the sign
  limit. All 24 speed-sign pairs level; film check 97.31 % (like for like 97.36 to 97.31 %); worst view 1,029,531 / 734.
  **Fault: Glen Auldyn Road's mouth at Milntown is walled across** (36,870-36,892 R): the car film's estate-wall row
  was noted a second early and now starts before the mouth. With 55 station-sides that left "agree" (16 clusters in
  the CHANGES) it is the first job of **T-108's next slice** (platform; start it when a session slot frees).
- **0.40.11 is building** (started 16:14 at `4da1e10`, `bash tools/lap_build.sh 0.40.11 0.40.10 ...` in `staging-0.40`;
  logs `out/logs/build_v0.40.11/`; renders `work/review_builds/v0.40.11/`): hedge skyline, Governor's paint, eight
  mouths, corner planting. Each task log says what the lap must show. Then back up, CHANGES, changelog, findings,
  delete `build_lap_v0.40.6`, version 0.40.12.
- **0.40.9** (`docs/changes/CHANGES_v0.40.9.md`): pavements part 3 (T-011: 38.05 km of side; **Chris, 14:00: "Keep
  the narrow kerbed strip as a footway"**), dressing slice 2 (T-105), objects off side roads (T-094, checked).
  **Read `chk_sign_level.log` after every pavement change** (a new footway under one sign put a pair out of level).
  Left on T-011: footways narrowed to 0.85 m, 1.6 km with no room. T-105: the task log.
- **In 0.40.11** (each behind its switch; what each lap must show is in its task log):
  **hedge skyline** (T-091 third part, `b732c25`): tops rise and fall as rounded bushes, triangles down 2-6 %, the six
  raised banks and the panel at 18,500 R fixed; subtle, the faces still read as faceted masses.
  **Governor's paint** (T-071 third part, `0a20e96`): the white nose and the A18's give-way on the course's tarmac
  (Chris: "Draw both"), and `owns_ring_lines` (the map's ring pieces were buried ribbons under the ring: the +5 m
  `feet_on_pad` reading). No exit lane or splitter exists; the A18 meets the ring 8 m off (our widened hairpin, frozen).
  **Eight mouths** (T-010 slice 2, `ab0ea46`, 900 tests): Laurel Bank lane, Ballacraine's hedge, Ballaugh's wall stub,
  Kirk Michael 21,934 R, Ramsey 37,655 R, the phone box, the pier at 19,995 L, Signpost's fence and bank.
  **Corner planting** (T-102, `eae04ba`, 907 tests): Governor's lump was a lone hedge-bank end and the "blue board" a
  padding sleeve, now a padded block past the pillar; Cronk-ny-Mona's conifers; 2,895 garden shrubs rounded (+64,000 triangles).
- **At work: `hedge-face`** (T-091 fourth part, edge lane): a look study against the films, then per-bush colour,
  face relief and a ragged top, alpha measured. **`far-land`** (T-064, far lane): the sea showing where the films show
  land (Kate's, 54,900, the Creg, Governor's), geometry only; sea and far coast colours stay.
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002). Review of 0.40.4: probably objects and shadow casters
  there; first test on the next drive is Shadows at his setting against Low. Export the newest good build.
- **Tree "slats" (T-092, blocked on a drive):** neighbouring trees' shade sheets; a fix tried, not merged (`trees-r4`).
- **ESTIMATED until driven:** everything since 0.39.1 (flicker, hedge face and collision, pop-in, the Nook bend, fps at
  2.0-2.5 km, yellow lines, dressing, raised kerbs: clip the Gooseneck's and Governor's on purpose).
- **A section build is not the lap** (map stations; lone piers and wall cells only show on the lap). **An anchor moves a
  row's ends to where the note was taken, not to where the thing is**: after new anchors, read the row ends again.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

0. Raised today: raised kerbs (T-109, checked), dressing (T-105), pavements (T-011), anchors (T-108). 1. Junctions: Governor's rest
(T-071: the A18's exit lane and splitter, ring markings, the pillar island), Cronk-ny-Mona's anchor (T-089), kerbs and stop
line (T-061), the Bungalow's paint (T-104), mouths (T-010), T-090's three walls, the planting lumps (T-102). 2. Foliage:
the verge strip that hides every foot (T-012), the hedge face (T-091), the Mountain's posts (T-084),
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

19 Dec, 16:20: 341 GB free. Backups kept: `build_lap_v0.36.0` (installed before 0.39.1), `v0.39.1`, `v0.40.6` to `v0.40.10`.
Worktrees: `staging-0.40` (the build), `staging-0.39`, `hedge-face`, `far-land` (at work), `trees-r4` (WIP).
Merged, to remove when no session writes to `work/`: today's eleven merges, `pavements-2`, one `agent-*`.
