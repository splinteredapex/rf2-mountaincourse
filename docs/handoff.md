# Handoff: current state and next steps

Last updated: 16 Dec 2026 (stone walls remodelled; crossfall branch merged on Chris's word).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

## State

- **In ModDev: 0.35.1** (exported and installed 15 Dec about 19:30; backup `out/backup/build_lap_v0.35.1`;
  `build/lap` holds it). Chris drove his first full lap of it on 15 Dec.
- **Tonight's installed scene was edited by hand for the drive** (Crowds, Spectators, Parked and Livestock instances
  dropped). It is a one-off: 0.36.0 replaces it. To put the original back: copy `out/scn_bisect/orig.scn` over
  `SnaefellMountain_Lap.scn` in ModDev.
- **Chris's verdict (15 Dec):** "the immediate focus has to be getting more real world data to help get the course
  right; there are several places where it doesn't look or feel right. Then we can focus on the immediate trackside
  environment." Race-day life is off by default from 0.36.0 (commits 0334a25, f7dc97e: `crowds.yaml enabled: false`,
  `dressing.yaml race_day.life: false`, house `cars` off, landmark marshals off, sheep off).
- **fps, 0.35.1, Track Detail Full, test PC at 7680 x 1440** (`out/capture/fps_full_20261215_2000/fps_report.md`):
  whole lap 232 avg, 1 % low 142, 0.1 % low 86. Every named place passes. **Only 13-14 km is short** (1 % low 98
  against the 110 floor; worst 500 m is 13.5-14.0 km at 83): the Glen Helen approach overdraw. The High run is not done.
- **Next build: 0.36.0**, staged in `.claude/worktrees/staging-0.36` (branch `staging-0.36`; 295 tests passed there):
  bank faces, fill-rate switches (`fill_rate.card_hull` on; table in `docs/performance.md` on that branch), far hedge
  lines, survey locks and ingest ledger, 120 kept survey rows settled, `film_check --prev`.
  **It still needs `grip-and-events` merged into it** (race-day life off, commit 1b91857, this framework).
- **Crossfall and banking (night of 15-16 Dec): merged 16 Dec (Chris); not in a numbered build, not exported.** The generator can bank a bend from `data/crossfall.csv`, but **no measured banking
  acts**: the review showed the 13 Dec readings are not safe to use (body roll not pinned, a restart at Bray Hill, a
  car on the crown line at Braddan). The film channel and the curvature rule failed their gates. What does change:
  the guides' tilt no longer flips at the Quarterbridge exit (road moves up to 15.8 cm there, 5.3 cm at Whitegates), and
  AI pit and garage spots sit on the strip. `docs/crossfall.md`.
- **Stone walls remodelled (16 Dec, Chris's request): on `grip-and-events`, not in a numbered build, not exported.** No
  ridge, no waves; nine kinds of top, stone by stone, from 147 film runs (`data/wall_tops.csv`). Switch
  `scenery.stone_walls`. Worst view 1.27 M triangles; fps not measured. `docs/stone-walls.md`. `staging-0.36` also
  edits `Scenery._wall`: expect a small conflict when merging.
- Tests on `grip-and-events`: 356 passed, 16 Dec. Claude usage near its limit until Thu 17 Dec: keep agents lean.

## Next, in order

Priority is real-world data, then the trackside (CLAUDE.md "Priority"). Plan: `docs/real-world-data-plan.md`.
**Chris now names one element per session, ranked from the centre line outwards** (`docs/focus-areas.md`): that comes first.

1. [ ] **Get Chris's list of the places that look or feel wrong** in 0.35.1 (plan step A1). Make the game-against-film
   sheets from tonight's capture (`windows/lap_sheets.py --capture out/capture/fps_full_20261215_2000`), ask him to
   name the places, and record them in the findings with stations. This list orders everything below.
2. [ ] **Foundation rebuild (Chris, 15 Dec: no restart).** Road line, heights, camber with banked bends (the
   generator cannot bank a bend yet: plan part D crossfall table), width, from real-world data; carry the surveys
   across by station mapping; prune settled switches. **0.36.0 is held** and folds into the first geometry build:
   keep `staging-0.36` current by merging `grip-and-events` into it, but do not build it alone.
3. [ ] **Geometry evidence map** (plan step A2): per 100 m of the lap, what the line, height, crossfall, width and
   verge terrain rest on (measured, film, map, rule). Desk work, no new data needed. It shows where data is thinnest.
4. [ ] **Use what is already measured and unread** (plan step A3): the 21 measured bumps
   (`data/measured_bumps_20261213.csv`), the eight height leads of
   `docs/car-run-20261213.md` 3b, the local width differences and junction corner radii of
   `docs/reviews/road-shape-v16s.md` items 7 and 8. Each needs a card or a second pass first: see the plan.
5. [ ] **Import Chris's 16 Dec recordings** the day they arrive: heights and bumps (`docs/car-run-20261213.md`), then
   crossfall (`docs/crossfall.md`, "How to add a run"). Add reading of the parked both-headings and car-park circle
   recordings to `tools/car_run_crossfall.py`: they pin the mount angle and body roll. Logger: the app already writes
   three decimals and logs Mark (the phone rounds the height; nobody tapped Mark on 13 Dec); L5 still to check.
6. [ ] fps: the 13-14 km dip. Try 0.36.0's fill-rate switches there before anything else; ask Chris for the High run.
7. [ ] Then the trackside environment, in the order the plan's part 2 gives. Ready to start: about 2.1 km where the
   films show a wall and the model has a hedge or nothing (list in `docs/stone-walls.md`, "Open").

## Waiting on Chris

- His list of places that look or feel wrong (item 1).
- **LiDAR quoted GBP 7,000: ruled out (15 Dec).** Send the short follow-up for the other three items
  (`docs/enquiry-mapping-2026-12.md`, end). With no LiDAR, his two phone laps and the RTK decision after them carry
  the camber and crest work. Cards answered 15 Dec: see `docs/decisions.md`.
- Recorded drives: a full lap in the race direction and one in reverse, with the phone logger (`docs/capture-guide.md`).
- In the game, on 0.35.1 or 0.36.0, when he next drives: the lighting test (`docs/lighting-test.md`), the High fps
  run (`docs/fps-run.md`), moor brightness, kerb black, the Nook bales, tree crowns, ivy, hedge and bank
  faces. On the next build: the wall tops.
- Street View screenshots of the 7 unread direction signs (`docs/direction-sign-audit.md`) and the speed limit sign
  at 34,938 m. Remind him until done.

## Cards waiting

1. Selborne Drive: steepen the guides' adverse tilt (0.46 % built at mid-row) towards the measured 3.6-3.9 %, or wait
   for a clean pass both ways (recommended: wait). Same direction as the build; the 13 Dec note said opposite, wrongly.

## Hazards (read before touching these)

- **Audio device:** rF2 crashes on load (`onFatalError 11`) when Windows has no working playback device. Check the
  headset is on before blaming a build (`docs/windows-findings.md`, "15 Dec evening").
- **Film survey merge:** the committed survey is the source. The stretch files in `work/` drifted from it; a fresh
  ingest and merge would move about 150 rows. staging-0.36's survey locks and ledger guard this: do not run
  `tools/film_survey.py merge` on `grip-and-events` before that branch is merged.
- **Hand-set stations:** Windy Corner and Creg-ny-Baa rows in `data/raceday_survey.csv`, and the paint holds in
  `data/paint_survey_holds.csv`, must survive any merge.
- **Exports:** no pipeline build in the main checkout while an export reads `build/lap` (about 85 minutes). rF2 closed.
  If the game crashes after `ps30_IBLStandard`, `python windows/ibl_switch.py --legacy all` restores the old materials.
- **Hoardings:** `python pipeline/hoardings.py` before `textures.py`; `git checkout -- assets/hoardings` after a build.
- **Worktrees:** `data/raw`, `data/drives`, `private`, `work` are junctions. Unlink before removing (CLAUDE.md
  "Housekeeping").
- **Open, low priority while the data work runs:** the Governor's approach is the lap's worst cut-out view and the
  2023 frame shows open sky where the model is a tree tunnel; Metzeler boards show mirrored backs at Governor's;
  the `albedo_dxt1` one-material test is still off and untested.

## Housekeeping

16 Dec: about 345 GB free. For a card: 9 orphan worktree folders, about 30 detached-HEAD worktrees, old bulk in `out/`.
