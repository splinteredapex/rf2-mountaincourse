# Handoff: current state and next steps

Last updated: 17 Dec 2026 (0.36.0 built, backed up, not exported).
Rules: `CLAUDE.md`. Rewrite, do not append (under 100 lines). History: `docs/history/`, `docs/changelog.md`.

## State

- **In ModDev: 0.35.1** (exported and installed 15 Dec about 19:30; backup `out/backup/build_lap_v0.35.1`;
  `build/lap` holds it). Chris drove his first full lap of it on 15 Dec.
- **The installed scene was edited by hand on 15 Dec** (race-day objects dropped); 0.36.0 replaces it. The original:
  `out/scn_bisect/orig.scn`.
- **Chris's verdict (15 Dec):** "the immediate focus has to be getting more real world data to help get the course
  right; there are several places where it doesn't look or feel right. Then we can focus on the immediate trackside
  environment." Race-day life is off by default from 0.36.0 (commits 0334a25, f7dc97e: `crowds.yaml enabled: false`,
  `dressing.yaml race_day.life: false`, house `cars` off, landmark marshals off, sheep off).
- **fps, 0.35.1, Track Detail Full, test PC at 7680 x 1440** (`out/capture/fps_full_20261215_2000/fps_report.md`):
  whole lap 232 avg, 1 % low 142, 0.1 % low 86. Every named place passes. **Only 13-14 km is short** (1 % low 98
  against the 110 floor; worst 500 m is 13.5-14.0 km at 83): the Glen Helen approach overdraw. The High run is not done.
- **0.36.0 built 17 Dec, backed up, NOT exported, not driven** (`out/backup/build_lap_v0.36.0`; built in
  `.claude/worktrees/staging-0.36`, which holds it in `build/lap`). Chris took it off hold on 17 Dec. The measured road, the
  stone walls, bank faces, far hedge lines, `fill_rate.card_hull`, race-day life off. `docs/changes/CHANGES_v0.36.0.md`.
  Worst view 1,410,714 triangles / 884 objects at 2,250 m: **only 6 % under the triangle budget**. fps not measured.
- **The road is measured (17 Dec)**, from Chris's 16 Dec lap both ways: crests and dips, 25 banked bends, the bend below
  Kate's (approved by Chris), 29 short bumps (provisional: two preset test marks missed, Chris chose on) and Ginger Hall
  opened a little (our call; he has not been asked). **Measurement comes before driver notes** (`CLAUDE.md`); the grip
  stretches stay. Record, tests, limits: `docs/car-run-20261216.md`. `data/road_profile.csv` (private) was rebuilt on this
  PC; the 0.35.1 one is `out/car_runs_20261216/road_profile_0.35.1.csv`.
- **Stone walls** (16 Dec): nine kinds of top from 147 film runs (`data/wall_tops.csv`), switch `scenery.stone_walls`.
  12.3 of 23.4 km still get their top by rule. `docs/stone-walls.md`.
- **Our rating of the road, 17 Dec (judgement, not driven): 6 of 10.** Heights 8, line 7, short bumps 5, camber 4,
  width 4, surface texture and grip 3.
- Tests on `grip-and-events`: 396 passed, 17 Dec.

## Next, in order

Priority is real-world data, then the trackside (CLAUDE.md "Priority"). Plan: `docs/real-world-data-plan.md`.
**Chris now names one element per session, ranked from the centre line outwards** (`docs/focus-areas.md`): that comes first.

1. [ ] **Get Chris's list of the places that look or feel wrong** in 0.35.1 (plan step A1). Make the game-against-film
   sheets from tonight's capture (`windows/lap_sheets.py --capture out/capture/fps_full_20261215_2000`), ask him to
   name the places, and record them in the findings with stations. This list orders everything below.
2. [ ] **0.36.0 in the game**: Chris approved the export and install (17 Dec); log `out/logs/export_v0.36.0.log` in the staging
   worktree. Then his drive (list in the build's CHANGES) and the fps run at 2,250 m and 13-14 km. From the review, small and
   before 0.37: start the banking ramp before the bend (mean tilt is 64 % of the figure); fix the film check's wall foot;
   Laurel Bank 13,720 L face and the green boxes ahead of 14,060; square wall end at 9,856 L.
3. [ ] **Geometry evidence map** (plan step A2): per 100 m of the lap, what the line, height, crossfall, width and
   verge terrain rest on (measured, film, map, rule). Desk work, no new data needed. It shows where data is thinnest.
4. [ ] **Still unread**: the 9-26 m waves between the 29 bumps (the lanes agree on them lap-wide, r 0.79), and local width
   differences (`docs/reviews/road-shape-v16s.md` item 8).
5. [ ] **When circle and parked recordings arrive**: add reading them to `tools/car_run_crossfall.py`. They pin the body
   roll and may release the 33 held bends. Also fix the half-lap wrap in `tools/car_run_compare.py` and `car_run_report.py`.
6. [ ] fps: the 13-14 km dip. Try 0.36.0's fill-rate switches there before anything else; ask Chris for the High run.
7. [ ] Then the trackside environment, in the order the plan's part 2 gives. Ready to start: about 2.1 km where the
   films show a wall and the model has a hedge or nothing (list in `docs/stone-walls.md`, "Open").

## Waiting on Chris

- His list of places that look or feel wrong (item 1).
- **LiDAR quoted GBP 7,000: ruled out (15 Dec).** Send the short follow-up for the other three items
  (`docs/enquiry-mapping-2026-12.md`, end). With no LiDAR, his two phone laps and the RTK decision after them carry
  the camber and crest work. Cards answered 15 Dec: see `docs/decisions.md`.
- Recorded drives, next best first: start to Quarterbridge both ways without stopping on Bray Hill; Governor's Dip both
  ways; parked in both headings and slow car-park circles; Ballagarey with no traffic (`docs/car-run-20261216.md`, end).
- In the game, on 0.35.1 or 0.36.0, when he next drives: the lighting test (`docs/lighting-test.md`), the High fps
  run (`docs/fps-run.md`), moor brightness, kerb black, the Nook bales, tree crowns, ivy, hedge and bank
  faces. On the next build: the wall tops; the road at Ballacrye, Black Dub (no jump now), Barregarrow, Rhencullen;
  the banking at Creg-ny-Baa, Windy Corner, Brandish and Hillberry; the bend below Kate's.
- Street View screenshots of the 7 unread direction signs (`docs/direction-sign-audit.md`) and the speed limit sign
  at 34,938 m. Remind him until done.

## Cards waiting

1. Selborne Drive: steepen the guides' adverse tilt (0.46 % built at mid-row) towards the measured 3.6-3.9 %, or wait
   for a clean pass both ways (recommended: wait). Same direction as the build; the 13 Dec note said opposite, wrongly.

## Hazards (read before touching these)

- **Audio device:** rF2 crashes on load (`onFatalError 11`) when Windows has no working playback device. Check the
  headset is on before blaming a build (`docs/windows-findings.md`, "15 Dec evening").
- **Film survey merge:** the committed survey is the source. From 0.36.0 its settled rows are locked and an ingest ledger
  keeps old `work/` files from moving about 150 rows. Run `merge --dry-run` first: it should move 0 rows.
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

17 Dec: 370 GB free. Backup 0.33.0 and the worktree `car-run-1216` removed. For a card: 9 orphan worktree folders, the
merged agent worktrees, old bulk in `out/`.
