# Handoff: current state

Last updated: 19 Dec 2026, 03:50 (**0.40.0 built, checked, backed up and reviewed overnight; 0.40.1, a fix-only rebuild, is
building; nothing exported; Chris approves the export in the morning**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.39.1** (exported 18 Dec 20:36; Chris drove it 18 Dec 20:56: 33 points, `docs/windows-findings.md`
  "18 Dec, evening"). fps on that drive: lap 238, 1 % low 144; **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002).
- **0.40.0** answers those 33 points. Built 19 Dec 02:11-03:05 in `.claude/worktrees/staging-0.40` at `51176c5`; backup
  `out/backup/build_lap_v0.40.0`; **not exported, not seen in the game**. What changed, the checks table and known faults:
  `docs/changes/CHANGES_v0.40.0.md`. Logs `out/logs/build_v0.40.0/` (`final/`; two trial laps before it). 673 tests.
  In short: Signpost's give-way paint, Johnny Watterson's Lane and the Creg's Back Road as junctions, the Creg's open
  forecourt, race box and stand; hedges round 3 with soft collision; trees round 3 and shade sheets; far hedges to 2 km, the
  moor ground lit, Onchan's ground to 3.4 km; the Black Dub, the Crosby, the filling station, Ramsey school; stray piers and
  brown gates gone (336 lone piers to 2); the Mountain's posts on the right and one wire fence; sign pairs level; black-and-
  white kerbs at Signpost and Parliament Square; the Parliament Square lip gone.
- **Measured on 0.40.0:** worst view 1,033,079 triangles / 728 objects at 2,250 m (0.39.1: 1,010,862 / 715); textures
  2,090 MB; collision solids 220,999 triangles; AI lap 18:46.8 (the road is unchanged); film check 97.2 / 88.3 / 21.
- **Review of 0.40.0** (`docs/reviews/review-v0.40.0.md`): fit to export and drive once the filling station fix is in. Of
  the 33 points: 14 answered, 7 partly, 1 not (the famous house: waits on Chris), 7 only tellable in the game, 3 were praise.
  Top findings: hedges still faceted on the narrow roads and their tops lean 0.16-0.27 m over the edge line (T-091); slat
  panels left in crowns at 2.2-2.3 km (T-092); fps at 2.0-2.5 km probably unchanged (first lever
  `performance.draw_m.FarHedges` 2000 to 1500); Braddan's wall only part gone (T-093); 8 speed signs still single (T-095).
  Its plan is in the register: T-091 to T-096 opened, notes on T-002, T-013, T-064, T-069, T-089, T-090.
- **0.40.1 (patch, building since 03:32, commit `f3515f4`; logs `out/logs/build_v0.40.1/`; script in the session's scratch):**
  the filling station after Parliament Square on a paved forecourt, its canopy's long side to the road and a glazed shop
  front under the SPAR fascia (`ramsey_fuel_r2`; `along_road`, `kiosk_front`); the Crosby's red tree drawn red
  (`tree_kinds.landmark_species_kept`); two switch comments corrected. Both SEEN right in section renders
  (`work/review_v0.40.0/final/fs_sheet.jpg`, `cr_sheet.jpg`). 675 tests. **When it is built:** read `chk_*.log` against
  `out/logs/build_v0.40.0/final/`, look at `work/review_v0.40.0/p1/r_*.png`, back up to `build_lap_v0.40.1`, CHANGES,
  changelog row, a short section in `docs/windows-findings.md` (a patch gets no review). **Export 0.40.1, not 0.40.0.**
- **At work (03:50):** two Opus element sessions, each in its own worktree: `braddan-wall` (T-093, road lane) and `hedges-r4`
  (T-091 parts 2-4 only: foot seam, tops off the edge line, Kerrowmoar's height; edge lane). They push and hand back; the
  coordinator reviews the diff and sheets, merges, runs the tests. Whether they go into the build Chris drives depends on
  the time: a further lap takes 65 minutes with checks, and the export 2 h 14 min.
- **ESTIMATED until driven:** that the shade sheets cure the tree flicker (T-038); the hedge collision's feel (T-079); pop-in
  (T-076, T-078); the Gooseneck's inside (T-077); houses on the sea from Kate's (`far_view.ground_reach` takes effect only
  with the export); the oncoming give-way line at Signpost; the Nook bend's feel (never remarked on).
- **Film anchors are off in three places:** the 2023 onboard runs about 50 m late at 58,250-58,520 m (T-089) and 23 m early
  at the Nook (T-072); at Creg-ny-Baa the 2022 car film's frames sit 10-20 m beyond their labels. The layouts there follow
  the 2022 car film; the film check's rows there are late.
- **The film check got more honest:** with the stray piers gone, about 20 cells show walls and fronts drawn 5-10 m back from
  where the films have them (T-090). The right side's edge coverage moved 4.5 points from "film" to "open on film" with
  the Mountain's one fence (the mapped fence is kept); the fence is still drawn.
- **A section build is not the lap** (the Nook fence crossed a lane's mouth only on the lap): prove layouts on a lap build.
  Section builds run in map stations; render stations are absolute (`build/<name>/centreline.csv`).
- **The road is measured** from Chris's 16 Dec lap both ways: `docs/car-run-20261216.md`. `data/road_profile.csv` (private).

## Priority (Chris, 17 Dec; `CLAUDE.md`), as the review of 0.40.0 leaves it

1. Export and drive 0.40.1 with an fps capture (T-002): it decides the rest. 2. Foliage he will judge first: hedges (T-091),
crowns (T-092). 3. Junction finish: Braddan (T-093), Cronk-ny-Mona's film anchor and left side (T-089), kerbs and stop line
(T-061), Governor's (T-071). 4. Walls at the pavement (T-090). 5. Moor colour and the Mountain views (T-064), Kate's cutting
(T-013). 6. Buildings finish (T-094), sign singles (T-095), checks in the build (T-096).

## Waiting on Chris

Only he can: **approve the export** (card 1); say which "famous house on the way to Ramsey" is missing (T-086, T-094); run
`python windows/hdr_capture_test.py` with HDR on and the screens awake, or allow the session to (it shows a colour card for
14 s and changes no setting; until then stills switch HDR off, T-088); say whether he saw blue strips from the Mountain and
how the Nook bend felt; set Shadows to Low at Glen Helen if trees still flicker (T-038); say what looks wrong at the pit
exit (T-048); send the mapping email (T-027); screenshots of the 7 unread direction signs (T-017). Never ask him for a car
pass on the Nook lane or Governor's Bridge: closed to the public.

## Cards waiting

1. **Export and install 0.40.1** (2 h 14 min, rFactor 2 closed). Recommended: yes, as soon as he approves.
2. Defaults taken overnight, each behind a switch, for him to confirm or reverse after the drive: the Mountain's race-period
   signs drawn covered; the moor ground back on the lit shader lap-wide; far hedges to 2 km and Onchan's ground to 3.4 km at
   about +2 % triangles in the slow 2.0-2.5 km stretch; hedges allowed to lean over the edge line on narrow stretches
   (T-091 is capping it); the Crosby moved 24 m on the 2022 car film's evidence; the Creg's forecourt walls removed.
3. Hedge blossom: a seasonal choice (June hawthorn is over; not drawn).
4. Housekeeping, the rest (T-024): four old `agent-*` worktrees with one changed tracked file each, old bulk in `out/`, the
   9 old pull requests, and `main`.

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
- **Display:** do not toggle Windows HDR or start rFactor 2 unattended (Steam's prompt needs a click; no permission given).

## Housekeeping

19 Dec, 03:50: 389 GB free. Backups kept under the rule: `build_lap_v0.36.0` (installed before 0.39.1) and `v0.37.0` to
`v0.40.0`; when 0.40.1 is backed up, `v0.37.0` may go. Worktrees: `staging-0.40` (the build), `staging-0.39` (the
installed build's export), `braddan-wall`, `hedges-r4`, four old `agent-*` (card 4). Removed overnight with the tool, private
folders unchanged each time: ten merged task worktrees and `staging-0.36`. Scratch section builds deleted from `build/`.
