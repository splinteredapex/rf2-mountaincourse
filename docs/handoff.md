# Handoff: current state

Last updated: 19 Dec 2026, 09:08 (**0.40.4 checked, backed up and reviewed; 0.40.5 building; two sessions at work; nothing exported, on Chris's word**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec 06:45 (cards):** no export today: "keep adding development all today and through tonight". Overnight
  defaults: keep all, he judges on the drive. The famous house: deferred.
- **Chris, 19 Dec, later in the morning** (`docs/windows-findings.md` "19 Dec, 08:20" and "08:30"):
  - the 2018 official game's lap video: `docs/game-video-2018-technique.md` (technique only).
  - **Milntown:** the entrance is the estate's own access at 37,179 R (his pin; two 2010 screenshots, private in
    `work/milntown_t047/chris_2026-12-19/`), not Glen Auldyn Road. Merged: the gate (`milntown_gate`: piers, bellmouth
    walls, boards) and its flush tarmac apron. Left on T-047: the drive beyond the piers is bare ground; wall tops flat.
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
- **0.40.0 to 0.40.4** answer those points: each backed up, with CHANGES and a findings section; none exported or driven.
- **Review of 0.40.4** (`docs/reviews/review-v0.40.4.md`; plan turned into T-102 to T-104 and notes): footways as grass
  (answered by T-011); Cronk-ny-Mona's course paint (T-089); two faceted planting lumps (T-102); hedges still faceted
  (T-091); flat bank faces; sea where the film shows land from Kate's and the Creg (T-064); Sulby's church (T-103).
  **2.0-2.5 km is probably limited by objects and shadow casters (819 drawn, 105 casting at 2,250), not leaf overdraw:**
  first test on the next drive is Shadows at Chris's setting against Low there. Verdict: export 0.40.5 or later.
- **0.40.5 is building** (started 08:12 at `a3431c1`, `bash tools/lap_build.sh 0.40.5 0.40.4 ...` in `staging-0.40`; logs
  `out/logs/build_v0.40.5/`, `compare.log` there; renders `work/review_builds/v0.40.5/`). It adds: Governor's roundabout's
  arms (T-071 part 1), the hedge road face (T-091 part 2), Bray Hill's garden walls stopping at the mouths (T-099 part
  2), the board at the Glen Auldyn Road corner (T-047). **Prove on the lap:** the marked lines of `compare.log`; hedge
  triangles and leaf cost equal to 0.40.4; no new tarmac rows at 59,800-59,900 and the verge at 59,846-59,850 L; garden-wall
  piers at 563-737 m. Then back up, CHANGES, changelog row, findings section, delete `build_lap_v0.40.0`.
- **0.40.6 (next lap) will hold** what is merged since `a3431c1`: Milntown's gate and apron, pavements from the film,
  Glencrutchery Road from Governor's ring to the mini roundabout (T-071 part 2), and what the two sessions hand back.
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

0. What Chris raised today: pavements (T-011, at work), yellow lines (T-101, at work). 1. Junctions: Governor's rest
(T-071: the A18's exit lane and splitter, ring markings, the pillar island), Cronk-ny-Mona's film anchor (T-089), kerbs
and stop line (T-061), the Bungalow's paint (T-104), mouths (T-010), T-090's three walls, the planting lumps (T-102). 2. Foliage: the verge strip that hides every foot (T-012, priority 1), the hedge skyline
(T-091: a 1 m road face, about +7 % hedge triangles, no alpha), crowns (T-092, blocked). 3. Mountain views: far ridges
and haze (T-064), Kate's outcrops (T-013). 4. Buildings: St Ninian's brick (T-044), lamps (T-043), Signpost blocks
(T-062), the pier at 19,995 L (T-094), Sulby's church (T-103). 5. Film rows (T-069), fps levers ready for the drive (T-002), settled switches (T-030).

## Waiting on Chris

Only he can: **say when to export** (he will say; not today); name the "famous house on the way to Ramsey" (deferred);
say where the yellow lines looked wrong to him, and send six photos that settle 2022 against 2023 (list in
`docs/yellow-lines.md`); say whether the board at the Glen Auldyn Road corner is a Milntown board;
wake the screens for the HDR test, or run `python windows/hdr_capture_test.py` himself (T-088); on the next drive: an fps
capture, Braddan once with Shadows on Low (T-092), blue strips from the Mountain, the Nook bend's feel; say what looks
wrong at the pit exit (T-048); send the mapping email (T-027); screenshots of the 7 unread direction signs (T-017).
Never ask him for a car pass on the Nook lane or Governor's Bridge: closed to the public.

## Cards waiting

1. Housekeeping, the rest (T-024): four old `agent-*` worktrees with one changed tracked file each, old bulk in `out/`, the
   9 old pull requests, and `main`.
2. Governor's: two real markings on the course's own tarmac are not drawn (the A18's give-way dashes at the ring, SEEN
   2023 at 59,855; the hatched nose between the lane and the A18). Draw them, or keep the course's paint as driven?
3. Race barriers and bales against open mouths at Ballacraine, Ballaugh, Sulby, the Bungalow (review of 0.40.4, plan 14).
4. After the next drive: which overnight defaults to reverse (the Mountain's race-period signs covered; far hedges to 2 km
   and Onchan's ground to 3.4 km; the Crosby moved 24 m; the Creg's forecourt walls removed; rule piers capped 0.3 m over
   their wall; the bank at 9,590 R not drawn; the far coast's white strip; hedge blossom not drawn).

## Hazards (read before touching these)

- **Audio device:** rF2 crashes on load (`onFatalError 11`) with no working Windows playback device: check the headset first.
- **Film survey merge:** the committed survey is the source; settled rows are locked; `merge --dry-run` first: 0 rows. Hand-set
  rows must survive any merge: Windy Corner and Creg-ny-Baa in `data/raceday_survey.csv`, `data/paint_survey_holds.csv`.
- **Exports:** no pipeline build in the staging worktree while an export reads its `build/lap`. rF2 closed. Never
  `--skip-gmt --moddev` on a build that was not exported. If the game crashes after `ps30_IBLStandard`,
  `python windows/ibl_switch.py --legacy all` restores the old materials.
- **One heavy job at a time** (lap build, export or texture run): 31 GB of memory. Section builds may run beside a lap.
- **Hoardings and branding:** `python pipeline/hoardings.py` before `textures.py`; after a build `git checkout -- assets/hoardings`
  and the four `gh_*.png` Ginger Hall panels (`pipeline/branding.py` re-renders them in the wrong font on this PC).
- **Worktrees:** `data/raw`, `data/drives`, `private`, `work` are junctions. Remove only with `tools/worktree.py`.
- **Display:** do not toggle Windows HDR or start rFactor 2 unattended. The HDR stills test may be run; it needs the screens awake.

## Housekeeping

19 Dec, 09:08: 373 GB free at 08:15. Backups kept under the rule: `build_lap_v0.36.0` (installed before 0.39.1), `v0.39.1`,
`v0.40.0` to `v0.40.4` (the five newest; `v0.40.0` goes when 0.40.5 is backed up). Worktrees: `staging-0.40` (the build),
`staging-0.39` (the installed build's export), `pavements-2` and `yellow-lines` (sessions at work), `trees-r4` (unmerged
WIP), four old `agent-*` (card 1). Every merged task's worktree was removed with the tool, private folders unchanged.
