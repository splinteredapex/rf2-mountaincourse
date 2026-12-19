# Handoff: current state

Last updated: 19 Dec 2026, 06:05 (**0.40.0 reviewed; patches 0.40.1 and 0.40.2 built and backed up; patch 0.40.3 building; nothing exported**).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

**Open work is in the register, not here:** `python tools/tasks.py` (`docs/tasks/`). Sections: `docs/sections.md`.

## State

- **In ModDev: 0.39.1** (exported 18 Dec 20:36; Chris drove it 18 Dec 20:56: 33 points, `docs/windows-findings.md`
  "18 Dec, evening"). fps on that drive: lap 238, 1 % low 144; **2.0-2.5 km 99, the only stretch under the 110 floor** (T-002).
- **0.40.0** answers those 33 points (built 19 Dec 02:11-03:05 at `51176c5`; `docs/changes/CHANGES_v0.40.0.md`). Its
  review (`docs/reviews/review-v0.40.0.md`): fit to export once the filling station is fixed; of the 33 points 14 answered,
  7 partly, 1 not (the famous house: waits on Chris), 7 only tellable in the game, 3 praise. Its plan is tasks T-091 to T-096.
- **Three patch laps since, each backed up in `out/backup/build_lap_vX.Y.Z` with `docs/changes/CHANGES_vX.Y.Z.md` and a
  findings section; none exported, none seen in the game:**
  - **0.40.1** (03:32-04:28, `f3515f4`): the filling station after Parliament Square; the Crosby's red tree.
  - **0.40.2** (04:34-05:32, `08593a5`): Braddan Bridge without the false mouths of a road that passes under it (T-093);
    hedge leaves off the edge line and the banks' ragged seam (T-091, `hedges_r4`). Checks sound, **but do not export
    it:** trees planted over the dropped road's line raised the leaf cost at 2,000 / 2,250 m from 10.25 / 9.96 to
    11.30 / 12.12 (`tools/alpha_cost.py`), in the one stretch that is short of frame rate.
  - **0.40.3 is building** (from 05:49 at `ce7275a`, due about 06:55; script `build0403.sh` in the session's scratch;
    logs `out/logs/build_v0.40.3/`; renders `work/review_v0.40.0/p3/`; CHANGES drafted in the scratch folder). It adds:
    `dropped_road_keep_clear` (the leaf cost fix; section 10.13 / 9.93); T-094 (Ramsey school's range, the Black Dub's
    sheeted building, the Crosby's corner; lone piers pruned after the walls are cut, rule piers at most 0.3 m over
    their wall, the open roof behind the Swan not drawn); T-097 (the white hooped railing on Braddan Bridge's left);
    T-095 (Ballaugh's 30 pair joined, Glen Helen's 50, six singles shown single by the films); T-098 (hedge cut at
    Governor's roundabout pad). 710 tests.
  - **When 0.40.3 is built, prove on the lap:** `chk_alpha.log` at 2,000 / 2,250 back near 10.25 / 9.96; `lone_piers`
    0 not joined and `piers_gates.pruned` about 2, no gateway looking too low (the 0.3 m cap is lap-wide);
    `sign_level` 24 pairs, 0 single faults, 6 single (film); `hedges_r4_mouth_cut_lines` / `_m` small and Governor's
    clear; Braddan's railing in the render at 2,652; `Walls_003_stone_wall_2` not on tarmac at 2,592-2,608 R. Then back
    up, fill the CHANGES placeholders, changelog row, findings section, set the tasks `checked`.
  - **Export the newest build that has passed its checks** (0.40.3 if it passes, else 0.40.1), on Chris's word only.
- **Merged after 0.40.3 started, in no build yet (718 tests; they go into a 0.40.4):** T-090's wall cells
  (`walls_at_pavement_t090`: five mapped mouths trimmed to the films' openings, two dropped; proven on a section only at
  15,460 R) and T-064's land colour (`rough_grazing` in `config/materials.yaml`: the Gooseneck's inside as moor grass).
- **At work (06:05):** two Opus element sessions: `cuttings` (T-013, edge: the rock faces at Kate's Cottage 53,600-53,800 L
  and Laurel Bank 13,700-13,760 L) and `fronts-at-pavement` (T-100, objects: six buildings the films show at the pavement).
- **Tree "slats" (T-092, blocked on a drive):** the straight-edged panels in crowns at 2.2-2.3 km are the SHADOWS of
  neighbouring trees' shade sheets (T-038) cutting the leaf cards; shadows Low or Off removes them offline. A fix was tried
  and not merged (branch and worktree `trees-r4`, WIP `d476713`). Chris: one pass through Braddan with Shadows on Low.
- **ESTIMATED until driven:** that the shade sheets cure the tree flicker (T-038); the hedge collision's feel (T-079); pop-in
  (T-076, T-078); the Gooseneck's inside (T-077); houses on the sea from Kate's (`far_view.ground_reach` takes effect only
  with the export); the oncoming give-way line at Signpost; the Nook bend's feel; whether the growth over the banks' seam
  reads as flat cards (it does at 59,610 offline; switch `hedges_r4.bank_seam`); fps at 2.0-2.5 km for any 0.40.x.
- **Film anchors are off:** 2023 onboard 50 m late at 58,250-58,520 (T-089), 23 m early at the Nook (T-072).
- **A section build is not the lap:** prove layouts on a lap. Section builds run in map stations; render stations are
  absolute. A section's pit strip clears walls on its side; a section that ends on a main road lays that road back along
  the course (false hedges on tarmac in `walls_on_pad`); lone piers and the leaf cost of a wider view only show on the lap.
  Run `tools/alpha_cost.py` on any change at 2.0-2.5 km.

## Priority (Chris, 17 Dec; `CLAUDE.md`), as the review of 0.40.0 leaves it

1. Export and drive the newest 0.40.x with an fps capture (T-002): it decides the rest. 2. Foliage he will judge first: hedges
(T-091 part 1), crowns (T-092: Shadows Low test first). 3. Junction finish: Cronk-ny-Mona's film anchor and left side (T-089),
kerbs and stop line (T-061), Governor's (T-071). 4. Walls and fronts at the pavement (T-090, T-100 at work), hedges at mouths (T-099).
5. Moor colour and the Mountain views (T-064), the cuttings (T-013, at work). 6. Checks in the build (T-096).

## Waiting on Chris

Only he can: **approve the export** (card 1); say which "famous house on the way to Ramsey" is missing (T-094); run
`python windows/hdr_capture_test.py` with HDR on and the screens awake, or allow the session to (it shows a colour card for
14 s and changes no setting; until then stills switch HDR off, T-088); say whether he saw blue strips from the Mountain and
how the Nook bend felt; drive Braddan once with Shadows on Low (T-092); say what looks wrong at the pit exit (T-048); send
the mapping email (T-027); screenshots of the 7 unread direction signs (T-017). Never ask him for a car pass on the Nook
lane or Governor's Bridge: closed to the public.

## Cards waiting

1. **Export and install the newest checked build** (0.40.3 if it passes; 2 h 14 min, rFactor 2 closed). Recommended: yes,
   as soon as he approves.
2. Defaults taken overnight, each behind a switch, for him to confirm or reverse after the drive: the Mountain's race-period
   signs drawn covered; the moor ground back on the lit shader lap-wide; far hedges to 2 km and Onchan's ground to 3.4 km at
   about +2 % triangles in the slow 2.0-2.5 km stretch; the Crosby moved 24 m on the 2022 car film's evidence; the Creg's
   forecourt walls removed; rule piers capped 0.3 m over their wall; the bank at 9,590 R not drawn (the films show ivy,
   no stone); the far coast's white strip left as it is (T-064). Hedge blossom: a seasonal choice (not drawn).
3. Housekeeping, the rest (T-024): four old `agent-*` worktrees with one changed tracked file each, old bulk in `out/`, the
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

19 Dec, 05:52: 384 GB free. Backups kept under the rule: `build_lap_v0.36.0` (installed before 0.39.1), `v0.39.0` to
`v0.40.2` (`v0.37.0` and `v0.38.0` deleted overnight, 11 GB). Worktrees: `staging-0.40` (the build), `staging-0.39` (the
installed build's export), `cuttings`, `fronts-at-pavement`, `trees-r4` (unmerged WIP), four old `agent-*` (card 3).
Removed overnight with the tool, private folders unchanged each time: every merged task's worktree. Scratch section
builds `build/fs0401`, `cr0401`, `kcon`, `kcoff` in the main checkout may be deleted (not in git).
