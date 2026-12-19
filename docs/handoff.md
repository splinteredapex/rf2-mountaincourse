# Handoff: current state

Last updated: 19 Dec 2026, 04:42 (**0.40.0 reviewed; patch 0.40.1 built and backed up; patch 0.40.2 building; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.39.1** (exported 18 Dec 20:36; Chris drove it 18 Dec 20:56: 33 points, `docs/windows-findings.md`
  "18 Dec, evening"). fps on that drive: lap 238, 1 % low 144; **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002).
- **0.40.0** answers those 33 points. Built 19 Dec 02:11-03:05 in `.claude/worktrees/staging-0.40` at `51176c5`; backup
  `out/backup/build_lap_v0.40.0`; **not exported, not seen in the game**. What changed, the checks table and known faults:
  `docs/changes/CHANGES_v0.40.0.md`. Logs `out/logs/build_v0.40.0/` (`final/`; two trial laps before it). 673 tests.
- **Measured on 0.40.0:** worst view 1,033,079 triangles / 728 objects at 2,250 m (0.39.1: 1,010,862 / 715); textures
  2,090 MB; collision solids 220,999 triangles; AI lap 18:46.8 (the road is unchanged); film check 97.2 / 88.3 / 21.
- **Review of 0.40.0** (`docs/reviews/review-v0.40.0.md`): fit to export and drive once the filling station fix is in. Of
  the 33 points: 14 answered, 7 partly, 1 not (the famous house: waits on Chris), 7 only tellable in the game, 3 were praise.
  Top findings: hedges still faceted on the narrow roads and their tops lean 0.16-0.27 m over the edge line (T-091); slat
  panels left in crowns at 2.2-2.3 km (T-092); fps at 2.0-2.5 km probably unchanged (first lever
  `performance.draw_m.FarHedges` 2000 to 1500); Braddan's wall only part gone (T-093); 8 speed signs still single (T-095).
  Its plan is in the register: T-091 to T-096 opened, notes on T-002, T-013, T-064, T-069, T-089, T-090.
- **0.40.1 (patch) is built and backed up:** 03:32-04:28 at `f3515f4`, `out/backup/build_lap_v0.40.1`,
  `docs/changes/CHANGES_v0.40.1.md`. The filling station after Parliament Square on a paved forecourt, its red band to the
  road, SPAR over a glazed shop front; the Crosby's red tree. Every check identical to 0.40.0 line for line; SEEN right in
  lap renders (`work/review_v0.40.0/p1/sheet.jpg`). **Not exported.**
- **0.40.2 (patch) is building** (from 04:34 at `08593a5`; script `build0402.sh` in the session's scratch; logs
  `out/logs/build_v0.40.2/`; renders `work/review_v0.40.0/p2/`): 0.40.1 plus Braddan Bridge without the two false mouths of
  a road that passes under the bridge (T-093, `braddan_access_road_under`; about 31k triangles fewer at 2.0-2.5 km) and
  hedges round 4's first part (T-091, `hedges_r4`: leaves kept off the edge line on narrow roads, sod banks' level seam
  made ragged, the film check's hedge foot read right). **When built:** compare `chk_*.log` with `build_v0.40.1/`; look at
  the bank-seam growth in the renders at 59,610 and 14,900 (it may read as cards: switch `hedges_r4.bank_seam`); back up;
  CHANGES; changelog; findings. **Export the newest build that has passed its checks.**
- **Merged after 0.40.2 started, in no build yet (693 tests):** T-094 items 1-3 (`ramsey_school_r3`, `black_dub_sheeted`,
  `crosby_corner_r3`). A further patch lap (0.40.3) takes them and whatever the two sessions below hand back in time.
- **At work (04:42):** two Opus element sessions: `braddan-approach` (T-097, edge: the film's wall at 2,329-2,529 L and the
  white railing on the bridge's left parapet) and `sign-singles` (T-095, objects: the 8 single speed signs).
- **Tree "slats" (T-092, blocked on a drive):** the straight-edged panels in crowns at 2.2-2.3 km are the SHADOWS of
  neighbouring trees' shade sheets (T-038) cutting the leaf cards; shadows Low or Off removes them offline. A fix was tried
  and not merged (branch and worktree `trees-r4`, WIP `d476713`). Chris: one pass through Braddan with Shadows on Low.
- **ESTIMATED until driven:** that the shade sheets cure the tree flicker (T-038); the hedge collision's feel (T-079); pop-in
  (T-076, T-078); the Gooseneck's inside (T-077); houses on the sea from Kate's (`far_view.ground_reach` takes effect only
  with the export); the oncoming give-way line at Signpost; the Nook bend's feel (never remarked on).
- **Film anchors are off:** the 2023 onboard about 50 m late at 58,250-58,520 m (T-089), 23 m early at the Nook (T-072);
  rows at Creg-ny-Baa 20-40 m late. With the stray piers gone the film check shows about 20 cells where walls and fronts
  are drawn 5-10 m back (T-090). The right side's coverage moved 4.5 points to "open on film" (the Mountain's one fence).
- **A section build is not the lap** (the Nook fence crossed a lane's mouth only on the lap): prove layouts on a lap build.
  Section builds run in map stations; render stations are absolute (`build/<name>/centreline.csv`).

## Priority (Chris, 17 Dec; `CLAUDE.md`), as the review of 0.40.0 leaves it

1. Export and drive the newest 0.40.x with an fps capture (T-002): it decides the rest. 2. Foliage he will judge first: hedges (T-091),
crowns (T-092: Shadows Low test first). 3. Junction finish: Braddan (T-093), Cronk-ny-Mona's film anchor and left side (T-089), kerbs and stop line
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

1. **Export and install the newest checked build** (0.40.1 now; 0.40.2 or 0.40.3 if they pass; 2 h 14 min, rFactor 2
   closed). Recommended: yes, as soon as he approves.
2. Defaults taken overnight, each behind a switch, for him to confirm or reverse after the drive: the Mountain's race-period
   signs drawn covered; the moor ground back on the lit shader lap-wide; far hedges to 2 km and Onchan's ground to 3.4 km at
   about +2 % triangles in the slow 2.0-2.5 km stretch; hedges allowed to lean over the edge line on narrow stretches
   (T-091 is capping it); the Crosby moved 24 m on the 2022 car film's evidence; the Creg's forecourt walls removed.
3. Hedge blossom: a seasonal choice (not drawn).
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

19 Dec, 04:42: 387 GB free. Backups kept under the rule: `build_lap_v0.36.0` (installed before 0.39.1), `v0.38.0` to
`v0.40.1` (`v0.37.0` deleted, 5.8 GB). Worktrees: `staging-0.40` (the build), `staging-0.39` (the installed build's
export), `braddan-approach`, `sign-singles`, `trees-r4` (unmerged WIP), four old `agent-*` (card 4). Removed overnight with
the tool, private folders unchanged each time: every merged task's worktree and `staging-0.36`.
