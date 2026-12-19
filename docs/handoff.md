# Handoff: current state

Last updated: 19 Dec 2026, 07:02 (**four patch laps on 0.40.0, all backed up; 0.40.4 building; nothing exported, on Chris's word**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **Chris, 19 Dec 06:45 (cards):** no export today. He cannot get to the gaming PC tonight: "keep adding development all
  today and through tonight". Overnight defaults: keep all, he judges on the drive. The famous house: deferred, he is
  not sure yet. The HDR stills test: yes, run it (it ran at 06:45 with the screens asleep: no result, T-088).
- **In ModDev: 0.39.1** (exported 18 Dec 20:36; Chris drove it 18 Dec 20:56: 33 points, `docs/windows-findings.md`
  "18 Dec, evening"). fps on that drive: lap 238, 1 % low 144; **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002).
- **0.40.0** answers those 33 points (19 Dec 02:11-03:05, `51176c5`). Its review (`docs/reviews/review-v0.40.0.md`): 14 answered,
  7 partly, 1 not (the famous house), 7 only tellable in the game, 3 praise. Its plan is tasks T-091 to T-096.
- **Patch laps since, each backed up in `out/backup/build_lap_vX.Y.Z` with `docs/changes/CHANGES_vX.Y.Z.md` and a section
  in `docs/windows-findings.md`; none exported, none seen in the game:**
  - **0.40.1** (`f3515f4`): the filling station after Parliament Square; the Crosby's red tree.
  - **0.40.2** (`08593a5`): Braddan Bridge without the false mouths (T-093); hedges round 4, first part (T-091). Fault: trees
    over the dropped road's line raised the leaf cost at 2.0-2.5 km by 10-22 %.
  - **0.40.3** (05:49-06:48, `ce7275a`): that leaf cost back to 0.40.1's (10.25 / 9.95; worst view 1,018,963 triangles);
    Ramsey school, the Black Dub, the Crosby's corner (T-094); Braddan's railing (T-097); the speed signs (T-095: 24 pairs,
    0 single faults); the hedge off Governor's pad (T-098). Fault: the new final pier check took out 21 gateposts the
    films name (264 piers, was 286), and 19,995 L still stands alone.
  - **0.40.4 is building** (script `build0404.sh` in the session's scratch; logs `out/logs/build_v0.40.4/`; renders
    `work/review_v0.40.0/p4/`; CHANGES drafted in the scratch folder). It adds: the pier fix (`final_check_spares_film`,
    and `piers_final_check.csv` in the build: what held each pier); T-090 wall cells (`walls_at_pavement_t090`); T-100
    (`fronts_at_pavement_t100`: Glen Vine's terrace, Parliament Square's cream building); T-064 (`rough_grazing`: the
    Gooseneck's inside as moor grass); T-013 (`cutting_outcrops` on every Mountain rock cutting, `laurel_bank_face`);
    T-099 (`hedge_mouths_t099`: four ways dropped); T-044 (`st_ninians_r2`).
  - **When 0.40.4 is built, prove on the lap:** piers back near 285 with "film piers" 21 and 38,859 L gone; read
    `piers_final_check.csv` at 19,995 L; leaf cost at 2,000 / 2,250 still 10.25 / 9.95; the film check at 13,760 R,
    15,460 R, 17,750 L, 24,610 L, 38,830 R, 6,570 L, 38,220 L; `walls_on_pad --kinds Hedges` without 38,921 R, 7,940 L,
    25,303 R, 56,392 L; the collision closed at Laurel Bank (13,700-13,760 L, now 4 m) and Kate's; no colour step at the
    Gooseneck; St Ninian's brick colour and roof; the race barrier line at Parliament Square's corner. Then back up,
    CHANGES, changelog, findings, tasks.
- **With no export today, run a full Opus review on the newest lap** (it has had four patches since the last review) and
  keep element sessions going by the priority below. Export only on Chris's word.
- **Tree "slats" (T-092, blocked on a drive):** the panels in crowns at 2.2-2.3 km are the SHADOWS of neighbouring trees'
  shade sheets (T-038); Shadows Low or Off removes them offline. A fix was tried, not merged (worktree `trees-r4`, `d476713`).
- **ESTIMATED until driven:** the tree flicker cure (T-038); the hedge collision's feel (T-079); pop-in (T-076, T-078); the
  Gooseneck's inside (T-077); houses on the sea from Kate's; Signpost's give-way line; the Nook bend's feel; the growth over
  the banks' seam (flat clumps at 59,610 offline; switch `hedges_r4.bank_seam`); fps at 2.0-2.5 km for any 0.40.x.
- **Film rows found misplaced** (T-069): 2023 rows at 20,900 R, 23,290 R, 2,927-2,945 R, 24,584-24,613 R, 24,856-24,884 R,
  31,665 L, perhaps 37,650 R. Anchors off: 2023 onboard 50 m late at 58,250-58,520 (T-089), 23 m early at the Nook (T-072).
- **A section build is not the lap:** it runs in map stations (renders absolute); its pit strip clears walls on its side; one
  ending on a main road lays that road back along the course; lone piers, pier totals and a wide view's leaf cost only
  show on the lap. Run `tools/alpha_cost.py` on any change at 2.0-2.5 km; compare totals, not only fault counts.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as things stand

1. Junctions: Cronk-ny-Mona's film anchor and left side (T-089), kerbs and stop line (T-061), Governor's (T-071), mouths
(T-010), hedges and garden walls across real side roads at 563-737 m (T-099). 2. Foliage: hedges' bush form (T-091 part 1,
better after a drive), crowns (T-092, blocked). 3. Mountain views: Kate's moor and the far coast wait for his eyes (T-064);
the other cuttings and banks (T-013). 4. Buildings he named: Milntown (T-047), lamps (T-043), Signpost blocks (T-062).
5. Checks in the build (T-096), film rows (T-069), fps levers ready for the drive (T-002).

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

19 Dec, 07:02: 384 GB free. Backups kept under the rule: `build_lap_v0.36.0` (installed before 0.39.1), `v0.39.1`,
`v0.40.0` to `v0.40.3` (`v0.37.0`, `v0.38.0`, `v0.39.0` deleted since midnight, 17 GB). Worktrees: `staging-0.40` (the
build), `staging-0.39` (the installed build's export), `trees-r4` (unmerged WIP), four old `agent-*` (card 1). Every merged
task's worktree was removed with the tool, private folders unchanged each time.
