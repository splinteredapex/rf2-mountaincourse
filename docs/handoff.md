# Handoff: current state

Last updated: 19 Dec 2026, 08:25 (**0.40.4 checked and backed up; 0.40.5 building; review of 0.40.4 running; nothing exported, on Chris's word**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec 06:45 (cards):** no export today; he cannot get to the gaming PC tonight: "keep adding development all
  today and through tonight". Overnight defaults: keep all, he judges on the drive. The famous house: deferred.
- **Chris, 19 Dec, later in the morning** (`docs/windows-findings.md` "19 Dec, 08:20"):
  - 07:30, the 2018 official game's lap video: `docs/game-video-2018-technique.md` (technique only; lessons sent to tasks).
  - 07:40, **Milntown:** the entrance is the estate's own access at 37,179 R (his pin; two 2010 Street View screenshots,
    private in `work/milntown_t047/chris_2026-12-19/`), not Glen Auldyn Road. T-047 reopened; session `milntown-gate` at work.
  - 08:05, **pavements** "rendering as flat green patches between the kerbs and hedges in lots of places": the films were
    never asked; `scenery.pavements()` uses the map alone, 2.0 m wide. T-011 raised to priority 1; session `pavements` at work.
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; driven 18 Dec: 33 points). fps on that drive: lap 238, 1 % low 144;
  **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002).
- **0.40.0 to 0.40.4** answer those points; each backed up (`out/backup/build_lap_vX.Y.Z`), with
  `docs/changes/CHANGES_vX.Y.Z.md` and a findings section; none exported, none seen in the game.
- **0.40.4** (07:01-08:00, `57af91c`): piers 283 with the 21 film piers back; worst view 1,016,347 / 726; leaf cost at
  2,000 / 2,250 m 10.25 / 9.95; film check 97.25 %, 6 fixed, 0 lost. Open from its checks: three T-090 walls still 6-7 m
  back on the lap (13,760 R, 17,750 L, 24,610 L); the lone pier at 19,995 L is not made by the piers rule (T-094);
  St Ninian's brick mauve (T-044); Kate's outcrop a flat slab (T-013). Its full Opus review is running
  (`docs/reviews/review-v0.40.4.md`): relay the top findings, commit it, turn its plan into tasks.
- **0.40.5 is building** (started 08:12 at `a3431c1`, `bash tools/lap_build.sh 0.40.5 0.40.4 ...` in `staging-0.40`; logs
  `out/logs/build_v0.40.5/`, `compare.log` there; renders `work/review_builds/v0.40.5/`). It adds: Governor's roundabout's
  arms (T-071 part 1, `governors_roundabout_layout`), the hedge road face (T-091 part 2, `hedges_r4.bush_form`), Bray
  Hill's garden walls stopping at the mouths (T-099 part 2, `garden_walls_stop_at_mouths`), the board at the Glen Auldyn
  Road corner (T-047 first part, `milntown_entrance`). **Prove on the lap:** the marked lines of `compare.log`; hedge
  triangles and leaf cost equal to 0.40.4; no new tarmac rows at 59,800-59,900 and the verge at 59,846-59,850 L (raised
  up to 4.6 m under the ring's edge); garden-wall piers at 563-737 m (pier total).
- **Next lap (0.40.6):** the Milntown gate and the pavements slice when merged, and whatever else is in by then.
- **New tools:** `tools/lap_build.sh` (chain, checks, comparison, renders), `tools/build_compare.py` (every total against
  the previous build; read its marked lines first), `tools/switches.py --since <commit>` (the switches Chris can reverse:
  70 since 0.39.1's `3e68b63`). `docs/build.md`.
- **For a card after the next build:** two real markings at Governor's lie on the course's own tarmac and are not drawn
  (the A18's give-way dashes at the ring, SEEN 2023 frame at 59,855; the hatched nose between the lane and the A18).
- **Tree "slats" (T-092, blocked on a drive):** the panels in crowns at 2.2-2.3 km are the SHADOWS of neighbouring trees'
  shade sheets (T-038); Shadows Low or Off removes them offline. A fix was tried, not merged (worktree `trees-r4`, `d476713`).
- **ESTIMATED until driven:** the tree flicker cure (T-038); the hedge collision's feel (T-079); the hedge face's new
  shading (T-091); pop-in (T-076, T-078); houses on the sea from Kate's; Signpost's give-way line; the Nook bend's feel;
  the growth over the banks' seam (`hedges_r4.bank_seam`); fps at 2.0-2.5 km for any 0.40.x.
- **Film rows found misplaced** (T-069): 2023 rows at 20,900 R, 23,290 R, 2,927-2,945 R, 24,584-24,613 R, 24,856-24,884 R,
  31,665 L, perhaps 37,650 R; rows at 36,880-36,990 R sit 30-40 m late. Anchors off: 2023 onboard 50 m late at
  58,250-58,520 (T-089), 23 m early at the Nook (T-072); 2022 car film about 25 m late at 2083 s.
- **A section build is not the lap:** it runs in map stations (renders absolute); its pit strip clears walls on its side; one
  ending on a main road lays that road back along the course; lone piers, pier totals, wall cells and a wide view's leaf
  cost only show on the lap.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

0. What Chris raised today: pavements (T-011, at work), Milntown's gate (T-047, at work). 1. Junctions: Governor's rest
(T-071: Glencrutchery Road, ring markings), Cronk-ny-Mona's film anchor (T-089), kerbs and stop line (T-061), mouths
(T-010), T-090's three walls. 2. Foliage: the verge strip that hides every foot (T-012, priority 1), the hedge skyline
(T-091: a 1 m road face, about +7 % hedge triangles, no alpha), crowns (T-092, blocked). 3. Mountain views: far ridges
and haze (T-064), Kate's outcrops (T-013). 4. Buildings: St Ninian's brick (T-044), lamps (T-043), Signpost blocks
(T-062), the pier at 19,995 L (T-094). 5. Film rows (T-069), fps levers ready for the drive (T-002), settled switches (T-030).

## Waiting on Chris

Only he can: **say when to export** (he will say; not today); name the "famous house on the way to Ramsey" (deferred);
wake the screens for the HDR test, or run `python windows/hdr_capture_test.py` himself (T-088); on the next drive: an fps
capture, Braddan once with Shadows on Low (T-092), blue strips from the Mountain, the Nook bend's feel; say what looks
wrong at the pit exit (T-048); send the mapping email (T-027); screenshots of the 7 unread direction signs (T-017).
Never ask him for a car pass on the Nook lane or Governor's Bridge: closed to the public.

## Cards waiting

1. Housekeeping, the rest (T-024): four old `agent-*` worktrees with one changed tracked file each, old bulk in `out/`, the
   9 old pull requests, and `main`.
2. After the next drive: which overnight defaults to reverse (the Mountain's race-period signs covered; far hedges to 2 km
   and Onchan's ground to 3.4 km; the Crosby moved 24 m; the Creg's forecourt walls removed; rule piers capped 0.3 m over
   their wall; the bank at 9,590 R not drawn; the far coast's white strip; hedge blossom not drawn).

## Hazards (read before touching these)

- **Audio device:** rF2 crashes on load (`onFatalError 11`) when Windows has no working playback device. Check the
  headset is on before blaming a build (`docs/windows-findings.md`, "15 Dec evening").
- **Film survey merge:** the committed survey is the source; settled rows are locked. Run `merge --dry-run` first: 0 rows.
- **Hand-set stations:** Windy Corner and Creg-ny-Baa rows in `data/raceday_survey.csv`, and the paint holds in
  `data/paint_survey_holds.csv`, must survive any merge.
- **Exports:** no pipeline build in the staging worktree while an export reads its `build/lap`. rF2 closed. Never
  `--skip-gmt --moddev` on a build that was not exported. If the game crashes after `ps30_IBLStandard`,
  `python windows/ibl_switch.py --legacy all` restores the old materials.
- **One heavy job at a time** (lap build, export or texture run): 31 GB of memory. Section builds may run beside a lap.
- **Hoardings:** `python pipeline/hoardings.py` before `textures.py`; `git checkout -- assets/hoardings` after a build.
- **Branding panels:** `python pipeline/branding.py` on this PC re-renders the four `gh_*.png` Ginger Hall panels in the
  wrong font: `git checkout --` them afterwards.
- **Worktrees:** `data/raw`, `data/drives`, `private`, `work` are junctions. Remove only with `tools/worktree.py`.
- **Display:** do not toggle Windows HDR or start rFactor 2 unattended (Steam's prompt needs a click). The HDR stills test
  may be run (Chris, 19 Dec); it needs the screens awake.

## Housekeeping

19 Dec, 08:25: 373 GB free. Backups kept under the rule: `build_lap_v0.36.0` (installed before 0.39.1), `v0.39.1`,
`v0.40.0` to `v0.40.4` (the five newest; `v0.40.0` goes when 0.40.5 is backed up). Worktrees: `staging-0.40` (the build),
`staging-0.39` (the installed build's export), `milntown-gate` and `pavements` (sessions at work), `trees-r4` (unmerged
WIP), four old `agent-*` (card 1). Every merged task's worktree was removed with the tool, private folders unchanged.
