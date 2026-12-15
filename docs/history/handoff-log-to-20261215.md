# Handoff log, 8 to 15 December 2026 (archive)

> **History, not instructions.** This is `docs/handoff.md` as it stood on 15 Dec 2026, 20:45, kept word for word.
> It was the running log of one long session: newest section first, most sections superseded. The current state and
> to-do list are in [`docs/handoff.md`](../handoff.md); the build table is in [`docs/changelog.md`](../changelog.md);
> the rebuild commands moved to [`docs/build.md`](../build.md). Paths such as `docs/x.md` below are relative to the
> repository root. Do not add to this file.

## 15 Dec, ~20:45: Chris's first lap of 0.35.1 (read this first)

- **fps (Full, 20:00 run, out/capture/fps_full_20261215_2000/fps_report.md):** whole lap 232 avg, 1 % low 142, 0.1 % low 86;
  every named place PASS; **only 13-14 km short** (1 % low 98 vs 110 floor; worst 500 m 13.5-14.0 km, 83): the known
  Glen Helen approach overdraw. 728 screenshots in the same folder. High run not yet done.
- **Race-day life off by default (Chris: "not adding any immersion due to their low quality"), 0334a25:** crowds.yaml
  `enabled: false` (people, marshals, campsites, car parks, cars, flags, bunting, gazebos, spectator banks, sheep; flag panels stay),
  dressing.yaml `race_day.life: false`, course.yaml house_detail `cars` off, landmarks marshals off. Merge into
  staging-0.36 (also lacks 1b91857) before building 0.36.0.
- **Installed ModDev scene edited for tonight** (Crowds, Spectators, Parked, Livestock instances dropped, 1,468; marshal posts and
  TV towers in RaceDay remain until 0.36.0): restore with `cp out/scn_bisect/orig.scn` over SnaefellMountain_Lap.scn.

## 15 Dec, evening: superseded (0.35.1 exported and installed in ModDev ~19:30: GMT done 20,866 meshes, PBR 92 files, no OVER LIMIT; Chris testing)

**Exports only on Chris's word** (CLAUDE.md). 0.29.0 stays in ModDev. Chris is at the gaming PC 15 Dec night: when he
says so, export and install **0.35.1** (Chris's card 15 Dec afternoon: 0.35.1 over 0.34.1; film check 97.4 / 88.6 / 20,
0 regressed like for like, pre-flight GO, export pre-flight 0 on build/lap; fallbacks 0.34.1, 0.34.0 in out/backup), then he
runs `docs/lighting-test.md` (`windows/ibl_switch.py --legacy all` restores the old materials in seconds) and
`docs/fps-run.md`. No standard renders after builds any more (Chris, 15 Dec).

**Rigs:** three projectors at **120 Hz**, 5760 x 1080 (Chris, 15 Dec; the 60 Hz note was wrong). **Target: a steady
60 fps pass/fail, 120 fps the aim** (Chris's card 15 Dec). **Everything new ships ON, each behind its own switch; dial back
after the fps run.** moor_value stays off (Chris's card).

**0.34.0** (backup `out/backup/build_lap_v0.34.0`; `out/logs/CHANGES_v0.34.0.md`; not exported): worst view
1,285,286 / 907; textures 2,211 MB; 7,353 spectators; crowd cap worst 2.12 x. Film check 97.3 / 92.1 / 19, 0
unclassified; 19 regressions, 7 from the check's end-bin rule, 12 local ones to fix in 0.35.0 (listed in CHANGES).
Pre-flight GO. Review `review-v0.34.0.md`: fit to export; hedgerow plant cards had metre UVs (3 x 3 atlas block per card),
fixed in **0.34.1** (one word, `veg_hedge` in write_obj's keep list).
**0.33.0** (backup, review-v0.33.0: fit to export) is the fallback.

**Tonight's export:** (1) no pipeline build during the export (it reads build/lap ~1 h 50); (2) rF2 closed;
(3) `python windows/build_mod.py --moddev` > `out/logs/export_v0.35.1.log`, expect "GMT done", "PBR: 90/91 material
files", no "GMT OVER LIMIT"; (4) first load with `+trace=3`, exit cleanly; crash after `ps30_IBLStandard` ->
`windows/ibl_switch.py --legacy all`. **build/lap holds 0.35.1 (copied from its backup 15 Dec ~15:45; git_commit 7d6892f, Version=0.35.1): ready to export.
Do not build in the main checkout before the export.**

**0.35.0 built, checked, backed up** (`out/backup/build_lap_v0.35.0`; not exported): 2022 car lap merged (paint,
rows, walls under growth, roadside objects), review-v0.34.0 fixes, woods at every level. Worst view 1,289,761 / 912;
overdraw 2,000 m 14.36 (0.34: 16.97), Glen Helen 18.8 (22.9). Review `review-v0.35.0.md`: fit on budgets, but 12 race
barriers lost (fixed in 0.35.1); fps run should start at 11.5-15.5 km (worst cut-out views now Glen Helen-Laurel Bank).

**0.35.1 built, checked, backed up** (patch; `out/backup/build_lap_v0.35.1`; `out/logs/CHANGES_v0.35.1.md`; built in
`.claude/worktrees/build-0.35.1` so build/lap kept 0.34.1; not exported): barriers kept in front of backing edges,
sliver join, Laurel Bank 2023 anchor (+48 m), bus bay v2, start crowd 45; 26 stale DDS gone. Worst view 1,274,643 /
911; textures 2,205 MB. Film check 97.4 / 88.6 / 20; like for like vs 0.35.0 22 fixed, 0 regressed. Pre-flight GO.
It is in build/lap now.

**staging-0.36 (for 0.36.0; all merged, 295 tests pass; build after Chris's fps results):** bank faces (mossy rock on
banks/cuttings `rock_bank_face`, Mountain cut faces `moor_face_v3`, `bank_canopy_shade`, `hedge_depth`, wall under
growth scope `toe`); fill-rate switches (`fill_rate.card_hull` ON, lossless, -9-12 % cut-out pixels, +75-135k tris a
view, lap worst ~1.41 M est.; `deep_crowns`/`near_clusters` OFF, lossy, for the 120 aim; table in docs/performance.md
"Fill-rate switches (0.36)"); `horizon.hedge_lines` (far shells near the road); survey locks + ingest ledger (committed
survey is the source); 120 kept rows settled (docs/survey-kept-audit.md: 2025 race-day rows Hawthorn-Ballacraine moved
up to 212 m, Greeba Bridge stop line); strokes() solid blades; film_check --prev. Open: Governor's approach is the lap's
worst cut-out view (27.4) and the 2023 frame shows open sky where the model is a tree tunnel; Metzeler boards' backs
seen mirrored at Governor's; paint moves near Chris's holds (2.8-3.5 km, 59.4-60.3 km) approved by Chris (card, 15 Dec evening).

**2022 car slow lap (Chris, 15 Dec: analyse frame by frame):** gFDvRHlwDPA, `work/video_car2022/` (never commit).
Film `video_car2022` aligned (116 anchors), frames every 10 m, surveyed in four stretches: ~4,300 roadside and ~1,300
paint rows (`work/survey_out`, `work/paint_out`), findings `docs/film-2022-car-findings-1..4.md`. The car leaves the
course at the Nook (~59,535), not Governor's. Merged in 0.35.0: 129 anchors (2023 corrected ~34 m at Laurel Bank), 3,092 roadside + 1,301 paint rows, ranking
(`scenery.film.car2022`), wall under growth, paint (`markings.paint_car2022`, reasons in `docs/film-2022-car.md` §6),
roadside objects (six `car2022_*` switches, 13 mile plates, Crosby chapel, kiosk, huts, phone/post boxes, shelters,
Belisha beacons). Hazard: `work/` stretch files drifted from the committed survey; a fresh ingest+merge would move
~150 other-film rows: re-sync them first. The 22,755 L direction sign is now read (off Chris's Street View list).

**Chris's cards (15 Dec morning):** keep no rule people where both films say nobody; keep clipped hedges when any film
says so and coping only where seen; reproduce the Signpost hand-in-shield. Still open: DXT1 albedo one-material test
(`albedo_dxt1`, off).
**Waiting on Chris (15 Dec night):** export word; lighting test; fps run; moor brightness, kerb black, Nook bales, tree
crowns, ivy, hedge and bank faces in game; Street View of 8 direction signs + 34,938 speed limit.

## 15 Dec, overnight (superseded): (0.29.0 in ModDev; 0.31.0 built; 0.32.0 building, everything on)

**Exports only on Chris's word** (CLAUDE.md). 0.29.0 stays in ModDev. Chris is at the gaming PC 15 Dec night: when he
says so, export and install the newest good build (0.32.0 or later), then he runs `docs/lighting-test.md` (scenery IBL
is back on; `windows/ibl_switch.py --legacy all` restores the old materials in seconds) and `docs/fps-run.md`.

**Rigs:** three projectors at 120 Hz, 5760 x 1080 (Chris, 15 Dec; 14 Dec's 60 Hz was wrong). **Chris (14 Dec night): everything new ships ON,
each behind its own switch; dial back after the fps run.** moor_value stays off (his card) - note: a YAML `on:` bug
had it on in 0.30.0/0.31.0; fixed in 0.32.0, so the Mountain banks return to 0.29.0's brightness.

**0.31.0** (not exported; backup `out/backup/build_lap_v0.31.0`; `out/logs/CHANGES_v0.31.0.md`): review-v0.29.0 plan.
Worst view 1,244,558 / 893; textures 1,711 MB; 7,605 spectators; film check 96.8 / 92.1 / 20. Review `review-v0.31.0.md`.

**0.32.0 building** (staging-0.32 merged), all ON: scenery IBL + film haze/probe (lighting); 3D spectators with
faces/clothing, 3D marshals, gazebos, marquees, bikes, vans (`life3d`); hedgerow plants (`near_tufts` high); house
extras and wall coping/moss (`near_detail`); tree form v2 (+ vertex colour on crowns in game); Quarterbridge,
Creg-ny-Baa, Raven, Sulby Glen Hotel, Ginger Hall, timekeepers' box, Mitre, Glen Helen Inn, Bungalow remodels
(`docs/landmarks/`); rough-verge lush tint; Spar crowd rule fix; Sulby Bridge boards; Handley's edge; St Ninian's
gabled bays; release guard (`tools/release_check.py`, `docs/release.md`); fps kit (`docs/fps-run.md`).

**staging-0.33 (for 0.33.0):** review-v0.30.0 fixes, landmark passes C (Railway Inn, Crosby, Ballacraine, Greeba
Castle) and D (Parliament Square, Ramsey Hairpin, Guthrie's, Kate's, Hillberry/Cronk-ny-Mona) merged (175 passed).
**Running:** review-v0.31.0 fixes (floor top-up, film-empty cells, rough verges, Handley's, Braddan top, Douglas
houses, colours, height misses); landmark follow-ups (Hairpin wall, Greeba terrace, Guthrie's platform, tile brown,
Swan corner, Railway deck); edge faces ("moss on rock") plus the material-class build check.

**Waiting on Chris (15 Dec night):** export word; lighting test; fps run; moor brightness, kerb black, Nook bales, tree
crowns and ivy in game; Street View of 8 direction signs + 34,938 speed limit; optional Quarterbridge east end.

## 14 Dec, late night (superseded):  (0.29.0 in ModDev; 0.30.0 built, not exported; 0.31.0 building)

**New rule (Chris, 14 Dec, CLAUDE.md):** no Blender export or ModDev install unless Chris says he is ready to test.
Builds stop after the film check, backup, renders and review. **0.29.0 stays in ModDev.** Chris is on the gaming PC
15 Dec night: export the newest good build when he says so.

**0.30.0** (not exported; backup `out/backup/build_lap_v0.30.0`; `out/logs/CHANGES_v0.30.0.md`): all 8 review-v0.28.0
findings. Worst view 1,244,715 tris / 891 objects; textures 1,710 MB; 6,683 spectators; 0 back-to-back faults; film check
edges 96.8 %, buildings 92.1 %, unclassified 1 (`bld_metalroof`, fixed in 0.31.0). Review `review-v0.30.0.md` (Opus).

**0.31.0 is building** (staging-0.31 merged): review-v0.29.0 fixes. Douglas house forms (semis back at St Ninian's and
Bray Hill, a 1960s-70s form, 59,450 R glazed block); sheets at film height (Spar shows), 170 m of boards dropped where
both films show none, crowds 0.5 on weak race-day evidence (Chris's card), Handley's wall-top people, banner print from
`private/brand_art/` (Chris's card: reproduce; never in a public zip); height test fixed (83 to 22 misses), real misses
fixed, 6 m ramps at height changes, Handley's wall from 19,100, rough verges +2.8 side-km, Brandish sign 56,520 L.

**Running for 0.32.0:** known-issue fixes (Brandish grass tint, Spar raised spectators, moor_value bug with switch left
off, Sulby Bridge row, Handley's edge, St Ninian's gabled bays, 2023 timing near 59,400); release guard + fps kit
(`docs/fps-run.md`) for Chris's 15 Dec drive.

**Waiting on Chris (15 Dec night):** fps run; moor brightness, kerb black, Nook bales in the game; Street View of 8
direction signs + the 34,938 speed limit.

## 14 Dec, night (superseded):  (0.29.0 installed; 0.30.0 building)

**0.29.0 is in ModDev** (installed 14 Dec night, rF2 not running; backup `out/backup/build_lap_v0.29.0`; changes
`out/logs/CHANGES_v0.29.0.md`). Worst view (Full) 1,246,729 tris / 888 objects; textures 1,709 MB; film check edges 96.8 %,
buildings 92.1 %, runs_30m 20, unclassified 1 (`bld_brand` in Walls, fixed for 0.30.0); export exit 0. 6,508 spectators
(rule crowds 0.2 where films empty). Review `docs/reviews/review-v0.29.0.md` (Opus).

**0.30.0 is building** (staging-0.30 merged; `out/logs/CHANGES_v0.30.0.md`): all 8 review-v0.28.0 findings.
Two-faced speed signs back to back (one board size, build check), plates set 0.45 m clear of the road, Ballaugh 30 L out of
the hedge, yellow boards on older rows (Windy); moor plant patches, broken fringe, Windy drain + earth strip; pit exit one
4 m lane, start crowd step to 0.72 m, staging only for 3+, open timber staging, Braddan grey parapet + galvanised rails +
white chairs + wall end 2,830, Bray Hill garden walls / dark rendered walls / grey hut; Milntown hedge uncapped (3.2 m),
film_check bank-toe fix, 1,773 pad on L map sign, 34,938 roundels 50, Kaneens kiosk lettering, Spar board over the door.
Needs the texture step (white chairs, verge_ditch, verge_earth, kaneens panel).

**Chris's cards (14 Dec night):** moor brightness: leave it, check in the game (`moor_value` stays off; the switch misses
about half the cut-bank vertices, unexplained); moor patches, fringe and Windy strips: all in.

**Waiting on Chris:** fps run through TestBed; Street View of 8 unread direction signs + the 34,938 speed limit.

## 14 Dec, late evening (superseded):  (0.28.0 installed; 0.29.0 building)

**0.28.0 is in ModDev** (installed about 18:45 14 Dec, rF2 not running; backup `out/backup/build_lap_v0.28.0`; changes
`out/logs/CHANGES_v0.28.0.md`). Worst view (Full) 1,250,050 tris / 887 objects; textures 1,687 MB; film check edges 96.8 %,
buildings 91.9 %, runs_30m 20, unclassified 0; export exit 0. 12,151 spectators. Review `docs/reviews/review-v0.28.0.md` (Opus).

**0.29.0 is building** (`out/logs/CHANGES_v0.29.0.md`): Union Mills single forecourt + Kaneens/Manx Petroleum, EVF at St Ninian's,
Kirk Michael and Ramsey (doubles removed), Spar at Union Mills (Chris has permission: Spar, EVF, Manx Petroleum); rule crowds 0.2
where films empty (card); sign pads tied to drawn signs + signs under lone pads (rugby club board etc.); Ballacraine under-panels;
Nook round bales, kerb, barrier ends at the mouth; corner-board sketches; far crown cards only where films show woods; film edge
heights (Handley's, May Hill, Milntown, Crosby, Ballacrye) + film-check height test; Grandstand run-in two-tone house + low
building; Douglas suburb types and St Ninian's walls; Snugborough town houses; Bungalow moor turf; rough verges; banner boards.

**Waiting on Chris:** fps run through TestBed; Street View of 8 unread direction signs.

## 14 Dec, evening (superseded):  (0.27.0 installed; 0.28.0 building; Chris not driving tonight)

**0.27.0 is in ModDev** (installed about 17:00 14 Dec, rF2 not running; backup `out/backup/build_lap_v0.27.0`; changes
`out/logs/CHANGES_v0.27.0.md`). Worst view (Full) 1,244,909 tris / 881 objects; textures 1,687 MB; film check edges 96.8 %,
buildings 91.9 %, runs_30m 20; export exit 0. Review `docs/reviews/review-v0.27.0.md` (Opus).

**0.28.0 is building** (`out/logs/CHANGES_v0.28.0.md`): reverse sign check (+54 filmed signs, yellow backing boards), start/finish
crowd step and railings, sight fallback and top-up (every film stretch 0.9-1.5x), Braddan seated crowd behind boards,
start-line wall to +90 m, Windy near fence off, Kirk Michael garden walls, Bray Hill 1930s houses, Braddan Bridge railings,
Bray Hill painted kerbs, moor colour olive (`moor_film`), offline renderer `--textures` (section renders show real tarmac).
Chris can't drive on 14 Dec: install 0.28.0 when it passes.

**Waiting on Chris:** fps run through TestBed on the installed build; Street View of 8 unread direction signs.

## 14 Dec, afternoon (superseded):  (0.26.0 installed for Chris's 20:00 drive; 0.27.0 building)

**0.26.0 is in ModDev** (installed 14:15 14 Dec, rF2 not running; backup `out/backup/build_lap_v0.26.0`; changes
`out/logs/CHANGES_v0.26.0.md`). Worst view (Full) 1,242,935 tris / 883 objects; textures 1,688 MB; film check edges 96.8 %,
buildings 92.1 %, runs_30m 20; export exit 0. Crowd 11,119 spectators (rule people hidden behind walls dropped), sunk 0.86 %.
Renders `out/renders_0.26.0_corners` (partner boards: never commit). Review `docs/reviews/review-v0.26.0.md` (Opus).
Open from the renders: the Glencrutchery Road crowd (60,650 L) still doesn't show over the pit boards; the moor is still tan.

**0.27.0 is building**: Braddan map sign + "Welcome to Braddan" (Chris's Street View), parish welcome sign type, Ballacraine
stack sign 12,140 L, Crosby Co-op + Costa, Governor's dip-entry wall restored, Nook wrapped blocks/bales/chevron, Kate's
One way sign + open grass, Grandstand house + marquees, TT corner boards films-only (41 of 89) in the 2023 design (cards).
Installs before the drive only if it passes by about 18:00; else 0.26.0 stays.

**Waiting on Chris:** Street View screenshots of 8 unread direction signs (`docs/direction-sign-audit.md`).

## 14 Dec, midday (superseded):  (0.25.0 installed; 0.26.0 building for Chris's 20:00 drive)

**0.25.0 is in ModDev** (installed about 12:10 14 Dec; backup `out/backup/build_lap_v0.25.0`; changes `out/logs/CHANGES_v0.25.0.md`).
Worst view (Full) 1,246,283 tris / 880 objects; textures 1,688 MB; film check edges 96.8 %, buildings 92.1 %, runs_30m 20,
unclassified 0; export exit 0. Governor's roundabout and barriers, Nook blocks, Bedstead footbridge, far woodland, Kate's,
Ginger Hall. Review: `docs/reviews/review-v0.25.0.md` (Opus, running). 0.24.0: backup and review-v0.24.0.md.

**0.26.0 is building** (`out/logs/CHANGES_v0.26.0.md`): films-only sign audit (41 of 427 kept), Braddan mini-roundabout signs,
side-road STOP lines, Quarterbridge map sign (Geograph), Kirk Michael split finished, marker posts 46-54 km, wall band from
film measurements, crowds by line of sight + busy stretches + start/finish. Installs before the drive only if it passes
(spectator total about 14,600, sunk under 2 %); else 0.25.0 stays.

**Waiting on Chris (15 Dec):** Street View screenshots of the 11 unread direction signs (`docs/direction-sign-audit.md`).

## 14 Dec, morning (superseded):  (0.23.0 installed; 0.24.0 building for Chris's 20:00 drive)

**0.23.0 is in ModDev** (installed 07:35 14 Dec; backup `out/backup/build_lap_v0.23.0`; changes `out/logs/CHANGES_v0.23.0.md`).
Worst view (Full) 1,240,109 tris / 878 objects; textures 1,699 MB; film check edges 96.8 %, buildings 92.1 %, runs_30m 20,
unclassified 0; export 14,570 meshes, exit 0. Review: `docs/reviews/review-v0.23.0.md` (Opus, running). 0.22.0: backup and
review-v0.22.0.md.

**0.24.0 is building** (`out/logs/CHANGES_v0.24.0.md`), from Chris's morning notes and review-v0.22.0: direction signs only where
films show them (162 of 167 removed), give-way lines half width, Manx flags from the CC0 SVG, Joey Dunlop Foundation remodel,
wall band +0.10 m, Governors line (card), Kirk Michael split (card), crowds follow the films (cards: cap 1.0, verge seats
0.6-0.7 m), Bungalow, dapple off at Low, Windy/Gooseneck/Creg corner fixes. Install by 18:00 if it passes; else 0.23.0 stays.
Next (0.25.0): far-woodland slabs at Governors/Braddan/Glen Helen and the Jubilee Oak position (agent running).
Waiting on Chris: photos of the 12 real direction signs (docs/direction-sign-audit.md) so their text can be drawn.

**Chris's drive at 20:00 on 14 Dec:** TestBed.exe (now also records fps; `TestBed.exe --main` records the normal game,
e.g. the Workshop course, for comparison). Check: load time (AIW stall fix), fps by km, flags and marshals waving
(Quarterbridge, left), Ballaugh jump, Governors Bridge, Mountain white walls (42.9-45.9 km), whites (Kate's), air-fence
colour, lamp pads on Bray Hill (red), the moor colour (still too yellow?), side screens in the captures not repeating.

**Decisions waiting for Chris (cards):** Governors dip-exit centre line about 85 m late (paint); the unpainted edge run
at 2,856-3,517 m L that the next `film_survey.py merge` would extend by 41 m (18 other paint rows are held in
`data/paint_survey_holds.csv`).

## 13 Dec afternoon: read this first (0.18.0 installed for Chris's 20:00 drive)

**0.18.0 is in ModDev** (installed 15:45 13 Dec, rF2 not running; backup `out/backup/build_lap_v0.18.0`; changes and
tonight's checklist in `build/lap/CHANGES.md` = `out/logs/CHANGES_v0.18.0.md`). 0.17.0 was installed at 14:00 and
backed up (`out/backup/build_lap_v0.17.0`), but was never driven. Worst view (Full) 1,214,095 tris / 869 objects; High
1,158,455; Medium 1,094,827; textures 600.3 MB; collision 1.34 M tris; film check edges 96.8 %, buildings 92.1 %,
runs_30m 20; export exit 0. Review: `docs/reviews/review-v0.18.0.md` (Opus, running).

**0.19.0 is built and exported but NOT installed** (Chris, card: install after the 20:00 drive). Backup
`out/backup/build_lap_v0.19.0`; export ready in `out/SnaefellMountain`. Install with `python windows/build_mod.py --skip-gmt --moddev`
(check rF2 is not running first). Changes: `out/logs/CHANGES_v0.19.0.md` (review-v0.18.0 fixes). Worst view (Full)
1,211,845 tris / 869 objects; textures 600.5 MB; film check edges 96.8 %, buildings 92.1 %, runs_30m 20; export exit 0.
The review of 0.19.0 waits until it is installed.

**Chris's drive at 20:00 (0.18.0):** the checklist below still applies, and so does the 0.18.0 "Check tonight" list in CHANGES.md:
- [ ] no green box above the trees at 36.2 km; Gooseneck approach on the left; Quarterbridge approach; Grandstand on the right;
  fields near the road not bare (if they are, set `horizon.far_hedges_from_m: 20`)
- [ ] windows read as recessed (Kirk Michael, Ramsey, Union Mills); new CC0 textures up close have no tiling
- [ ] Gooseneck crowd shows from the chest up; Windy Corner: one hut, windsock and sentry box before the bend, no crowd outside
- [ ] Creg-ny-Baa: stand, race box and pub follow in that order (timing against the film still open, about 30-40 m)
- [ ] never re-run `tools/film_survey.py merge` without re-applying the hand-edited Windy and Creg stations in
  `data/raceday_survey.csv`
- [x] (fixed for 0.19.0) known generator bug: `scenery._moor_cover_v2` crashes on short sections (empty `rng.choice`) at 40.6-41.0 km

## 13 Dec midday (superseded) (v16w installed; 0.17.0 (was v16x) to follow before 20:00)

**v16w is in ModDev** (installed about 10:40 13 Dec, rF2 was not running; backup `out/backup/build_lap_v16w`; changes
in `build/lap/CHANGES.md`). Worst 180-degree view (Full) 1,218,225 tris / 870 objects; lap 14.81 M tris; textures
588 MB; film check edges 96.8 %, buildings 92.3 %, bare runs 21; export 0 errors. Review: `docs/reviews/review-v16w.md` (nothing blocks loading; load estimate 16-21 s warm; fps risk is the moor cards' overdraw).

**Chris's drive at 20:00 (v16w, or 0.17.0 if installed by then):**
- [ ] fps holds 60+ on the triple screens, above all on the Mountain (new moor plants, +0.9 M lap tris) and Windy Corner
- [ ] warm and cold load times (no hard pass mark; Chris, 13 Dec)
- [ ] stills at 42.5 / 45 / 47.5 / 51 / 53.5 km: moor colour (renders read too yellow), plants side-on, wall tone
- [ ] Braddan island and layout; Quarterbridge paint; junction mouths read as the course tarmac
- [ ] Grandstand tower (shape, logos, TT sign), Quarterbridge and Creg lettering: sharp, right way round
- [ ] pit lane and footpaths no longer near white; mist variant (variants/mist.scn) if time
- [ ] fps at Track Detail Full / High / Medium at Windy Corner and the Verandah (Full->High drops the straw grass and tufts,
  High->Medium the moor plants; about 100-110 fps on the test PC is the floor for 60 on the 3080 rigs, review-v16w)
- [ ] still at 47,500: do the moor dots and the yellow show in the game? (review-v16w finding 2)
- [ ] junction mouths: no brightness step where they meet the course; logos and tree crowns have clean edges
- [ ] fallbacks: game refuses the track -> `performance.lod.object_lodding: false`; slow load -> `scenery.moor_cover.v2.enabled`
  off first, then `scenery.near_detail.tufts` (both need a re-export: the draw distances are also in the meshes)

**Next build 0.17.0 (was v16x; versions are now major.minor.patch, CLAUDE.md "Versions"):** height profile lag fix and Chris's car heights (docs/car-run-20261213.md; crests
were about 30 m late), the Gooseneck rebuilt to Chris's photo and the films, fixes from review-v16w.

**For 0.18.0, the "green mass" (review-v16w item 8): done, needs `horizon.py` re-run.** It was the `FarHedges_*` shells
from 12 m off the road, and it shows in the game too (fin2, 36.2 km). Now no tree-tall shell where single trees stand, and no
hedge shell within 30 m (`horizon.far_hedges_clear_trees`, `far_hedges_from_m`); lap -43.5k triangles. Chris checks:
no flat green box at 36.2 km, the Gooseneck approach on the left, the Quarterbridge approach, and the right side at the
Grandstand (docs/scenery.md, "The middle and far distance").

**For 0.18.0 (village depth and landmark placing, committed 13 Dec afternoon; details docs/scenery.md "Village depth"):**
windows and doors carry painted reveals, frames, set-back glass, nets and their own normal and AO maps
(`config/materials.yaml` `village_depth`, `enabled: false` = as v16w); door hoods (`scenery.house_types.door_hoods`,
0 = none); worst view +280 triangles, 0 objects, textures +1.3 MB. Windy Corner: windsock to 52,122 R, sentry box and
its bend sign to 52,140 L (the rule's sign at 52,006 dropped), the marshals' hut drawn once and glazed. Creg-ny-Baa:
scaffold stand to 55,392, race box to 55,420. Check in the game: windows read recessed (not a pale picture frame)
in Kirk Michael, Ramsey and Union Mills; reflections differ pane to pane; hoods; the Windy and Creg order against the film.

## 13 Dec morning (superseded)

**Build**: **v16v** installed in ModDev 13 Dec, about 04:10 (v16s-v16u not driven). The photo-realism phase, stacked into one
build (Chris, 13 Dec: approved; target a consistent 60+ fps): ground merge and per-part draw distances; two-level
walls and hedges (ObjectLodding, first use: **if the game refuses the track, set `performance.lod.object_lodding: false` and
re-export; if it only loads slowly, turn off `scenery.near_detail.tufts`, then `scenery.near_detail` (review-v16v)**); contact darkening; near-detail hedges and walls; verge tufts; road groove/wet/details/marble maps;
30 scenery materials on IBL; landmarks (Creg-ny-Baa, four-sided Grandstand tower, Bungalow tram overhead and
footbridge, Quarterbridge pub, Braddan oak, windsocks, Kirk Michael chapel); village repair marks removed.
What to check, in order: `build/lap/CHANGES.md` (= `out/logs/CHANGES_v16v.md`). Load time and fps first (tufts off
first if short). Backup `out/backup/build_lap_v16v`. Film check: edges 96.7 %, buildings 89.5 %, runs 22. Budget
(Full, worst view): 1,216,950 triangles, 853 objects (v16u 1,163), 516 MB textures; 378 two-level instances.
Capability audit: `docs/reviews/rf2-capability-audit.md`. Review: `docs/reviews/review-v16v.md` (Opus).
Switches to flip after the drive (order in CHANGES): `pbr.scenery.vcol_group`, `bc5_normals`; fog/haze variants via
`windows/layout_only.py --variant`. Waiting on Chris: Braddan island (road reshape at 2,615-2,650), junction radii,
fresh tarmac lap-wide.

## 12 Dec late night (superseded)

**Build**: **v16u** installed in ModDev 12 Dec, about 23:15 (v16s and v16t not driven). Since v16t: road wear layer by
road type (plain in the country and on the Mountain; patched only in villages, Glencrutchery Road and data-patched runs,
12.8 km; Chris approved); Kirk Michael house fronts matched to the films by hand (`data/building_fronts.csv`); edges
follow the bend eases (Kate's bank, Kerrowmoar hedge); fresh-tarmac joints; Ramsey barrier set-backs. Kerrowmoar chapel
house checked: at the kerb in both films, so the ease stays partial. AI pace left as it is (Chris). What to check:
`build/lap/CHANGES.md` (= `out/logs/CHANGES_v16u.md`), plus the v16t and v16s lists. Backup `out/backup/build_lap_v16u`.
Film check: edges 96.6 % (Mountain 98.2 %), buildings 89.5 %, runs 22. Budget (Full detail, worst view): 1,207,784 triangles, 1,163 objects (37 to spare), 485 MB textures.
Review: `docs/reviews/review-v16u.md` (Opus).
Waiting on Chris's drive: junction corner radii, fresh tarmac lap-wide, rubber shapes (start straight, Ballaugh),
bumps, whether the wear overlay shows in game, load time and frame rate (last measured v12).

## 12 Dec night (superseded)

**Build**: **v16t** installed in ModDev 12 Dec, about 18:30 (v16s not driven; Chris: "assume v16s changes are good and push
on"). Since v16s: barriers in the colours the films show; road age cut to the films (seals and patches in villages and
Glencrutchery Road, no drains on the open Mountain, rubber only at 4 filmed corners); **fresh-tarmac A/B test, Ramsey
Hairpin to Waterworks** (judge before it goes lap-wide); village fronts at the pavement; Glen Helen barrier on its verge;
flag panels 41 -> 4 (seen only); 104 film pads and a big screen; road shape (seven kinks eased, Kerrowmoar partly,
Crosby jump to 8,102, Barregarrow compression and climb-out, Ballacrye, AI line solver; AI lap 19:11.9 -> 18:55.9).
What to check: `build/lap/CHANGES.md` (= `out/logs/CHANGES_v16t.md`); v16s checks in `out/logs/CHANGES_v16s.md` still
apply. Backup `out/backup/build_lap_v16t`. Film check: edges 96.4 %, buildings 89.5 %, runs 28. Budget: 1.20 M
triangles, 1,147 objects, 484 MB textures. Reviews: `docs/reviews/review-v16t.md` (Opus, running),
`road-surface-v16s.md`, `road-shape-v16s.md`.
Waiting on Chris's drive: junction corner radii, fresh tarmac lap-wide, rubber shapes (start straight, Ballaugh),
bumps, Kerrowmoar (chapel house 1.9 m off the edge limits the ease), AI pace (`ai.speed_scale`).

## 12 Dec evening (superseded)

**Build**: **v16s** installed in ModDev 12 Dec, about 14:50, for Chris to drive. It brings the accuracy pass (four sectors),
survey alignment, paint following the film, pit boxes at the wall, villages, race-day crowds and furniture, landmarks
(St Ninian's, not a stand, at Bray Hill), banks, hedges and trees, the Mountain closed to spectators (marshals only;
the outside of Windy Corner and the Bungalow keep their crowds), far view and haze, smooth normals (and the export fix
for 1,388 meshes with zero normals), open moor, signs out of the road, landmark details and marshals.
What to check: `build/lap/CHANGES.md` (= `out/logs/CHANGES_v16s.md`). Backup `out/backup/build_lap_v16s`.
Film check: edges agree 86.0 -> 93.4 %, buildings 86.2 -> 88.7 %, bare runs over 30 m 226 -> 54 (Mountain edges
92.0 -> 90.0 %). Budget: worst view 1.21 M triangles, 1,152 objects; textures 474 MB.
Review: `docs/reviews/review-v16s.md` (Opus; sub-agents default to Opus from 12 Dec, Fable only for the biggest challenges).
Not done, for later: screens/gantries/padding, hedge stubs, 3 furniture items and 193 barrier feet just inside the
road edge, Mountain hill fences (need survey rows), near-field pattern within 1.5 km, `scene_fog` untested.

## 12 Dec morning (superseded)

**Build**: **v16r** installed in ModDev 12 Dec, 08:30: Chris's v16q lap fixed (Ramsey footbridge wall, verge drop,
bumpy surface, give-ways in the mouths, Quarterbridge/Braddan, crowd behind edges, race barriers from the films, lamp
heads, footbridge banners, look pass with leaf-scan foliage and photo stone, iconic places from the 2023 film).
What changed and what to check: `build/lap/CHANGES.md` (= `out/logs/CHANGES_v16r.md`). Backup `out/backup/build_lap_v16r`.
Before/after renders: `out/renders/demo/*_compare.jpg`. Review: `docs/reviews/review-v16r.md` (Fable, in progress).
Known regressions (renders): Glen Helen turf banks flat and dark; Ballacraine grey (film: white); Grandstand right-side
boards gone; tan block at Quarterbridge. **Drive v16r** for the in-game checks in CHANGES (colour, vertex colour on
rendered houses, road wear overlay, frame rate at Glen Helen and Lezayre), and Ramsey to the finish (not captured yet).

**Accuracy pass (for v16s)**: `tools/accuracy_check.py` measures the film survey against the built meshes per 10 m
station and side. Four Fable agents, one per sector, render every 200 m beside the film frame, score 0-3 and remodel
from the films (worktrees; report by 13:00). Found so far: survey stations 45-85 m off at Sulby, Ginger Hall-Kerrowmoar
and Lezayre Road (corrected, `data/survey_station_fixes.csv`); film buildings now restyle the mapped ones.

## 11 Dec (superseded) (Chris on the gaming PC from 19:30; no game run since 10 Dec 21:35)

**Build**: **v16q** installed in ModDev 11 Dec, about 21:00: v16p plus the road paint from the continuous paint
survey and the fix for the v16p crash (flag_anim_p2 frame names; v16p cannot be driven). Worst view 1.21 M triangles,
1,155 objects. What changed: `build/lap/CHANGES.md` (v16q, v16p sections). Backups: `out/backup/build_lap_v16p`,
`out/backup/build_lap_v16q`. **Drive v16q.**

**v16r (committed, not built)**: 200 survey rows with shifted columns repaired; fences removed only within 1.5 m (the
Mountain fence at 43.2-43.5 km R stays). Next: sod banks, crowds on banks (below), review-v16p plan.

**Known in v16p, fix in v16q** (seen in `tools/render_offline.py` stills, 11 Dec): at "bank" viewing spots (Glen
Helen, likely Rhencullen and Ballaugh) people stand at ground level about 2 m back, behind the 1.8 m film bank at the
kerb, so the crowd is hidden; on the real course they stand on top of the bank. Sod banks also read as mossy stone.

**v16o checks** (review-v16m plan 1): cold and warm load time; fps at 2 km, Glen Helen, Ballaugh, Ramsey (Medium and
Max shadows); people at Bray Hill and Quarterbridge from 30 to 60 degrees; a marshal as you pass; the Grandstand
crowd; a road sign and a logo tee read the right way (not mirrored); the Grandstand from the grid (does it look low?); the Bungalow car park from behind; flags waving (trace free of
`flag_anim` errors); hit a Mountain fence at 47.3 km L (gives way); a tree (solid). The verge at 15.5 km still
has a cliff in v16o (fixed in v16p).

**Test list for Chris** (run `TestBed.exe`, drive, quit from the menu; one item per drive is best):
1. **Race start and timing first** (the line moved): AI leave the grid, the lap and sector times appear (sector 1
   ends near Glen Helen, 15.5 km after the line). Grid, lights and the timekeepers' box should sit just before
   the Grandstand.
2. **Road colour**: at the start line, is the road grey and normally bright (not green, not about three times too
   bright, not wet or dusty all over)? All tarmacs are now neutral-cool.
   **A/B, sRGB albedo** (review-v16a 2.1 a; every road albedo is marked sRGB): after the first drive, quit, run
   `python windows/ab_albedo.py plain` (flips all seven road albedos to the unmarked header in ModDev, same blocks),
   drive again. Which road looks right? `python windows/ab_albedo.py srgb` puts the mark back. No difference = the
   game ignores the mark.
   **If the road is black, pink or chalky all over** (the whole road is on the new shader, unseen): quit, run
   `python windows/ab_albedo.py oldshader` and reload (estimated: the old-shader maps are still installed, so the
   old road should return); `... pbr` puts the new shader back.
3. **Measure**: load time (pass: warm scene load under 20 s, printed by the test bed), fps at Quarterbridge, Glen Helen, Ramsey, shadows Medium and Max. Pass mark: about 160 fps here for 120 on the TT rig (RTX 3080, 5800X3D, three 1080p projectors at 120 Hz; estimated).
   **If fps at 2 km is under about 160**: quit, `python windows/layout_only.py --step 1`, drive again; then `--step 2`,
   3, 4 (they add up; each acts at every setting: 1 roof shadows off, 2 trees to 1.5 km, 3 far buildings and woods
   nearer, 4 small things' shadows off). About a minute each, no rebuild. Write the setting beside each fps figure.
   Note the first step that passes; `--step 0` puts the build's settings back.
4. **Feel**: Kerrowmoar (33.0 km) and the run to Windy Corner: no kinks; wider Glencrutchery Road, narrower Mountain.
5. **One AI pit stop** in a short **race** (not practice or qualifying with 31 or 32 cars: in v16h the garage row is
   on grass and the last two spots touch a wall; fixed in the next build) (review-v16e): the AI enter and leave the pits without a penalty.
6. Tree shade at Glen Helen, Lezayre, Ballaugh; trace free of "AIW DEV- reseting Waypoints for grid and pit".

**Decided by Chris (11 Dec)**: start line moved (2025 film), widths by majority of films, kinks smoothed; bales to
sheeted barriers and boards; 16 new painted kerbs.

**Log** (newest last):
- 10 Dec 21:35 race start fixed (stock-sized timing gates), seen with Chris.
- v16a built and installed; review `docs/reviews/review-v16a.md` (Fable). Its two v16b bugs fixed in v16c.
- Heights: ICESat-2, all 47 passes: Copernicus 1.3 m low near the coast, right on the hills; no correction.
- 11 Dec: five films fetched to `work/` (never committed) and logged by Fable: `docs/film-2025-harrison.md`
  (done), `docs/film-2023-2017.md`, `docs/film-2016-higgins.md`, `docs/film-2026-explained.md` (running).
  Chris: aim for a modern look the films agree on, not strictly 2025.
- In code for **v16d** (after v16c): boards orange-red with navy bands (film); Mountain Mile keeps its set-back
  fences, gains verge marker posts; bales become blue-sheeted barriers and slow-corner bales plain coloured
  boards (Chris approved); 16 new painted kerbs (approved; the red-white one at Douglas Road Corner draws
  black-white until markings.py has a red kerb); LED screen opposite the Grandstand; flatter terrain coarse.
- In code for **v16e**: sRGB albedo, AI crest cap 0.85 (straight crests 150 mph, lap estimate 19:11.6), Creg-ny-Baa
  scaffold stand, black-wrapped round bales (Gooseneck, Sulby Bridge, Mountain Box), mile boards from the line.
- 11 Dec: Chris decided start line, widths, kinks. v16d built (lap 60,792.5 m, timing line 60,642.5; worst view
  1.07 M triangles, 1,139 objects; textures 214 MB). Red-white kerbs now drawn red. Next build: mile boards count
  from the timing line (d80edfc).

## History: Windows session, 8 Dec 2026 (superseded by the section above; kept for the record)

- Current build: **v15.1** in ModDev (layout files and road textures on v14 meshes; `docs/windows-findings.md`, "v15").
  **v16a** built, not installed: first PBR material (`road_asphalt`), ShadowGroups, tree shadow hulls
  (findings "v16a"). Then v16b: 2025 dressing, heights from free data, PBR on the rest.
- **Race start FIXED 10 Dec**: the timing gates were too small for the game to see a car cross (findings, "Lap distance 0"). AI now leave the grid; a timed lap is still to be seen.
- Race start (Run 14 in `docs/windows-findings.md`): stock control starts; ours reaches green but no AI
  moves (retired at 30 s); grid is right on screen but the game measures it at -2..0 m. `v5_like` variant
  ruled out six `.aiw` settings. Next: the ideas at the end of Run 14 (GRID/ALTGRID/TELEPORT sections).
  Batch runner: `variants.sh` idea in Run 14; `race_test.py` closes Steam, retries drive, forces quit.
- Realism: game-against-film loop agreed. Next session: start `capture_lap.ps1 -Name run14` and
  `rf2_state.py`, Chris drives (HDR off), then `lap_sheets.py --capture out/capture/run14_*`.
  First target: the green road (textures are grey, so shading or material).
- **Test bed in one click: `TestBed.exe`** (repo root; source `windows/testbed.py`, rebuild line in
  `windows/testbed_launcher.py`): HDR off, Steam closed, capture + lap logger + PresentMon (fps), ModDev; after
  the drive HDR back on, `fps_by_km.csv` and an fps summary (whole lap, named places, worst 10 km, against the
  100-110 fps floor; `docs/performance.md` "Measuring fps"), and film-against-game sheets in `out/sheets` with the fps
  at each. Rebuilt 13 Dec 21:02.
- TT rig (11 Dec, owner): RTX 3080, Ryzen 7 5800X3D, three 1080p projectors at 120 Hz (5760 x 1080) (`docs/performance.md`). 3080 taken as 10 GB (Chris, 11 Dec).
- Read `docs/knowledge.md` before modelling.

## History: cloud handover (final), 8 Dec 2026

The cloud sessions have stopped. The Windows session owns the whole project from here, including the
Python pipeline. This section is the cloud's last word; older sections below are history.

- Branch: `grip-and-events` holds everything. Baseline build: `full-lap-v13.zip` (project files,
  `full-lap-v13/`; private content inside, so not a GitHub release).
- Private inputs: `handover-private.zip` (project files, `handover/`), with a README that says where
  each file goes. A rebuild needs it.
- Knowledge that was only in chats is now in `docs/cloud-knowledge.md` (decisions, sources and
  their rules, method facts, what failed, what is estimated).

### v13 baseline numbers

| | v13 | v12 |
| --- | --- | --- |
| Meshes / triangles | 12,728 / 6.72 M | 9,855 / 5.94 M |
| Textures | 243 files, 197 MB (budget 256) | 225, 186 MB |
| Collision triangles, predicted `.cbash` | 1.03 M, 62 MB | 2.04 M, 123 MB |
| Worst 180-degree view, Full | 1.08 M triangles, 1,281 objects at 2.0 km | reported 685,000 / 1,075 |
| AI lap (predicted) | 19:16 | 19:16 |

The v12 worst-view figure left the far terrain out by mistake (it is always drawn); counted the same
way v12 was about 1.0 M and 1,200. v13 is 7 % over the 1,200-object guide at Quarterbridge. v12
measured 234 fps median on the test PC, so the guide is cautious; if the rigs are short, turn down
`density_scale` in `config/crowds.yaml` first. `full-lap-v13.zip` is 305 MB; `CHANGES.md` inside
lists what is new.

Nothing in v13 beyond v12 has been seen in the game. v12 as driven (Run 12 interim): loads with AI,
234 fps median on the triple screens.

### What each merged thread added, and what to check in the game

| Thread (branch) | Added | Docs | Check in the game |
| --- | --- | --- | --- |
| Build (`claude/v13-collision-mist`) | v12: AI-hang fix, reflection alpha, bumps by speed, collision reach, junctions (383), far distance. v13: separate collision meshes (`CollVerge*`, `CollSolid*`), hill fog (`Mist_*`), pit-box waypoints back, `clear_carriageway` guard | `performance.md`, `scenery.md` (junctions, far distance, hill fog), `track-settings.md` | Car drives on verges and is stopped by walls with `collision.mesh: true` (never tested: `Render=False` + `CollTarget/HATTarget`); `.cbash` size and load time; fog exports see-through (`export_gmt.py blend()` is a guess: read its `TEX mist:` line); nothing see-through or black from the reflection alpha; seam at 1.2 to 1.5 km; far clip |
| Scenery and landmarks (`-nnpj57`) | Building styles, 41 landmarks, dressing (poles, wires, lamps, gates, garden walls, marshal posts, TV towers), near woodland; v13: 12 landmarks corrected from the photo set, painted names, Halfway House | `scenery.md` ("Landmarks checked against photos", "Notes for the next owner"), `dressing.md` | Lettering legible and not flickering; Creg gables; Quarterbridge tower end; Run 12 list: hedges as flat boxes, untextured blocks in verges, plain buildings |
| Textures (`-17g1k8`) | Materials and shaders, anti-tiling, leaf-card trees, bark, 22 species, hoardings and adverts placement; v13: road age (covers, gullies, patches, seals, braking rubber, `tarmac_rubbered`) | `textures.md`, `road-age.md` | Flicker between road layers at 50 to 150 m; rubber reads as rubber; covers flush; Run 12: orange-red trunks, stone too large, moorland like gravel, repeated centre-line crack |
| Signs (`-dm14xi`) | 639 signs, 233 own-drawn faces, Manx names | `signs.md` | Faces not mirrored, cut-outs clean, none in the road (Run 12 found two: 23,550 and 38,300 m; the guard now removes them) |
| Crowds (`-356h4n`) | 38,300 people, parked vehicles, campsites, sheep at 89 published viewing spots | `crowds.md` | Cut-out cards clean (no black boxes), tinted vehicles not black, fps at Creg, Ballaugh, Bungalow; knob `density_scale` |
| Sound (`-00dxwy`) | Reverb per waypoint, seven ambient loops, 245 emitters | `sound.md` (five checks) | Compare with a stock track first |
| Pace notes and circuit guide (`-0it1mq`) | Corners, events, surfaces from published notes and the 2008 guide | `pace-notes.md` | Bumps verdict (`event_g_scale`); Sartfell rise at 17.5 km |
| Video reference (`-sl47no`) | Film placement tools, roadside log, markings, corner names | `video-reference.md` | Nothing new in the game: its data has been in the build since v11. Its "proposals awaiting Chris's OK" (the road-car film rows) were approved by Chris on 8 Dec and are in the build |
| Data sources (`-labtda`), photo sources (`-d1x9pq`) | Source registers, `import_gpx.py`, `fetch_photos.py` | `data-sources.md`, `photo-sources.md` | Nothing |

### Older branches and pull requests

Fully contained in `grip-and-events` (nothing unique left): `pilot-pipeline` (PR 1), `logger` and
`claude/project-thread-vuc4fa` (PR 2), `p3` (PR 3 as first pushed), `full-lap` (PR 6), `windows-stage`
(PR 7), `pr9` and `-0it1mq` (PR 9), `-nnpj57` (PRs 10, 12), `-dm14xi`, `-00dxwy`, `-356h4n`, `-17g1k8`,
`claude/v13-collision-mist`, and, merged at this handover, `-sl47no` with `p4` (PR 4), `-labtda`
with `p5` (PR 5), `-d1x9pq` (PR 11). PR 8 is `grip-and-events` itself.

Still holding something unique:
- `claude/project-thread-4v5x8c` (PR 3): one commit, "skip side roads that run alongside the
  course". Not merged: the code it patched was rewritten by the v12 junction work. If a slip road
  is drawn beside the course, that rule is the idea to port into `Scenery.junctions`.
- `claude/project-thread-d1x9pq`: `.github/workflows/photo-index.yml` only. Left off this branch on
  purpose, because it starts a two-hour Actions run on push. `pipeline/fetch_photos.py` runs fine
  on the PC instead.

No pull request was merged by the cloud. GitHub shows a PR as merged when its branch is contained in
its base, which is how PRs 9 to 12 read.

### Rebuild `build/lap` from a clean checkout

Needs Python 3.12 or 3.13 and `handover-private.zip` unpacked over the checkout (its README). Cloud
versions: numpy 2.5, scipy 1.18, shapely 2.2 (2.1 or later is required by `collision.py`), pyproj 3.8,
rasterio 1.5, pyarrow 26, pandas 3.0, pillow 13, matplotlib 3.11, PyYAML 6, cairosvg 2.9.

```
pip install -r requirements.txt cairosvg
# 1. Open data. Skip if data/raw/ came from the private zip (it is the copy that made v13).
python pipeline/fetch_data.py                 # Overture release 2026-11-18.0 (set in fetch_data.py), Copernicus tile; about 1 min
python pipeline/fetch_data.py canopy          # canopy heights along the course
# 2. Centre line. Skip unless the route changes: data/course_centreline.csv is in git.
python pipeline/route.py
# 3. Heights from recorded laps. Skip unless a ride or drive is added: data/road_profile.csv is in the private zip.
#    python pipeline/import_gpx.py <file.gpx> ... ; python pipeline/fuse_drives.py     (drives.max_gap_s: 30)
# 4. The lap. About 20 min. Runs, inside it: scenery, landmarks, street furniture, dressing, crowds,
#    signs, adverts, road paint, road age.
python pipeline/build_track.py lap
python pipeline/collision.py lap              # 40 s. CollSolid_* and collision_replaced.csv
python pipeline/horizon.py lap                # 1 min. Island, sea, far woods, hedges, houses, hill fog
python pipeline/sound.py lap                  # reverb zones, ambient loops; must come before aiw.py
python pipeline/rf2_files.py lap              # .scn, .gdb, .wet, objects.csv, draw_budget.csv, limit checks
python pipeline/aiw.py lap --variants         # .aiw and build/lap/aiw_variants/
python pipeline/hoardings.py                  # partner boards into private/hoardings; must say "logos missing: none"
python pipeline/textures.py lap               # 2 min. Add --photo on the PC after `textures.py fetch`
python pipeline/cameras.py lap
python pipeline/package_files.py lap          # loading screen, thumbnail, map, credits
python tools/film_check.py build/lap --tag vNN   # film check (12 Dec): accuracy against the films into out/film_check/history.csv, and 30 named places beside the 2023 film for the review and for Chris to rate (rate.csv); ~25 min
git checkout -- assets/hoardings              # the build rewrites these tracked files
```

About 30 minutes in all on the cloud machine. Then, on Windows: `python windows/build_mod.py --moddev`
(empties the GMT folder, exports, runs `pipeline/tdf.py`, installs). `ground_tint.py` (Sentinel-2
colour) only needs re-running if the tint source changes: `data/ground_tint.csv` is in git.
`pytest`: 18 of 21 tests pass. The 3 failures are all in `tests/test_video_reference.py`, which came in with the video-reference merge and was written against the old pilot branch (`road_half_width` is now `measured_width`; two config keys moved). The film tools themselves were not changed; the tests want updating.

### Open problems

1. **The race never starts** (below).
2. **"Speeding In Pitlane" on the open road at 166 km/h** (Run 12). The pit gates are right
   (`xpitin` at 60,616 m and `xpitout` at 50 m span only the pit strip, 3.7 to 12.7 m left of the
   centre line). Two candidates: (a) since v6 every racing-line waypoint has `wp_pitlane=(1)`, copied
   from a reading of the working files; the variant `wp_pitlane_0_on_racing_line.aiw` tests it.
   (b) A Practice session starts in the pits, and there is no wall between the pit strip and the road,
   so a car can leave the strip sideways without crossing `xpitout` and stay "in the pit lane" for
   ever. Test: leave through the exit gate and see if the penalty still comes.
3. **Pit boxes:** v13 writes self-looped box waypoints (`box_stubs="self"`), the variant that
   cleared the warning in Run 12 in a Practice session. Not yet seen: an AI car actually pitting.
4. **Things on the road** (Run 12): `clear_carriageway` in `pipeline/scenery.py` now removes every
   face more than 0.3 m inside the road edge and under 4.2 m (`scenery.keep_road_clear`), and lists
   what it removed in `build/lap/carriageway_cleared.csv`. That is a guard: the sources still want
   fixing (barriers at Governor's Bridge 59,830 to 59,860 m come from the other leg of the dip;
   shrubs inside Ramsey Hairpin). It also trims the 254 leaf cards that hung over the road.
5. **Bumps "built at 0 m"** (Bottom of Bray Hill, Glen Duff): by design. The recorded heights
   already hold that dip or crest (`seen_in_rides_m` is larger than the event), so nothing is added.
6. **Realism list from the Run 12 stills**, none of it done: hedges as 3 to 4 m flat boxes (wanted:
   sod or stone banks with a planted, uneven top), untextured pale blocks in verges, plain buildings,
   untapered and orange-red trunks, stone texture too large, gravel-looking moorland, yellow
   railings, a repeated dark centre-line crack.
7. **Collision cache and load time:** never measured for v12 or v13. v13 predicts 62 MB.
   If still slow, the remaining lever is a lighter collision road (486,000 triangles now).
8. **Known wrong shapes:** Hailwood's Height about 4 m high; Glen Tramman.
9. `wp_wpse=(1,<n>)` is still not written on the pit lane (its meaning is unknown).
10. CC0 photo textures from the PC (`cc0_textures.zip`) were not wired in.

### The race start: what we know and every hypothesis

Facts (Runs 4 to 7, 12): AI drive off in Practice (no lap or sector was ever scored: review-v14 5.1). In a Race the cars sit on the grid, no light
sequence runs, the steward logs `After plugin: yfs=0 SC=0 laps=0 ld=...` every 5 s and lines the field
up as `lane=0` / `lane=4`, `reldist` -2 to +2 m; the driver saw "FCY, pit lane open"; at 30 s every AI
car is retired for standing still. `StartLight` with `RDLTA`/`RDLTB` exists since Run 7 and the
"could not find light" line is gone. Not yet repeated on v12 or v13.

First, a control that has never been run: **start a Race with AI on a stock track in the same
ModDev install**, with the same `player.JSON`. If that does not start either, the cause is the ModDev
set-up (formation setting, rules plugin), not the track.

Hypotheses, most likely first:

1. **The game thinks the field is in the pit lane or under caution.** "FCY, pit lane open" and the
   two-lane line-up are what a formation or safety-car phase does, not a standing start. Since v6
   every racing-line waypoint carries `wp_pitlane=(1)`; Run 12's pit-lane speeding on the open road
   points the same way. Test `wp_pitlane_0_on_racing_line.aiw` in a Race. Generator:
   `pipeline/aiw.py`, `OPTS["main_wp_pitlane"]`.
2. **Start type.** The `.gdb` writes `FormationAndStart = 0` and `SafetyCarAvailable = 0`
   (`config/track.yaml`: `session.formation_and_start`, `gdb_extra`); stock files leave
   `FormationAndStart` out. ModDev's `player.JSON` has "Formation Lap: 3" (track default). Try: remove
   the key from the `.gdb`; force a standing start in `player.JSON`; try 4 (fast rolling). If a
   rolling start works, the standing-start path is what is broken (lights or grid).
3. **Start lights are found but not usable.** The log still says `Could not find glow "STARTGLOW"`.
   We wrote it off as optional because no stock scene names it. Check how a stock `StartLight.gmt`
   is built: material count against `NumStartingLights` (ours 2), whether the lamps need a second,
   lit material or an animated texture (`rdlt.dds` with frames), and whether the instance needs to
   be in a particular `VisGroups` or carry a flag. Generator: `build_track.py write_lights`,
   `rf2_files.py` (`LIGHTS`), `windows/export_gmt.py` (flat `RDLTA.tga`).
4. **Grid spots and the line.** Grid spot 0 is about 10 m behind the line at the end of the lap
   distance (about 60,780 m); our first waypoint is at 0.00 m and the last at 60,790.9 m, where stock
   files start at the lap length. The pit entry gate (60,616 m) is behind the grid and the exit gate
   (50 m) ahead of it, so the whole grid stands between the two pit gates. If the game decides "in the
   pits" by lap distance between those gates, the grid is in the pit lane. Test: move the pit exit
   behind the line, or the grid further back (`config/track.yaml` `pits`, `session.grid`).
5. **Too few pit or garage spots.** `pitspots=11` against 9 to 20 AI; stock
   has 52. Cars without a spot may never be "ready". Test with 5 AI.
6. **Paths.** "less than 3 paths defined in AIW" is still logged although four are written
   (`FASTEST, LEFT, RIGHT, BLOCK`); stock has five. `lane=4` in the steward line-up may want a fifth.
   Add a `60S_FAST`-style fifth path as a copy of the line.
7. **`.aiw` header values that differ from every working file:** `StartingStretch`, `LaneSpacing`,
   `autogengridf` and `autogenaltgridf` (now -1), `teleportwp`, `AIBrakingStiffness`, `BestAdjust`,
   `MidAdjust`. The variants folder covers the first group.
8. **Race length.** A 60.7 km lap with the default race distance could round to zero laps
   (`laps=0` in the steward line may be laps set, not laps done). Set laps explicitly in the session.
9. **Timing gates.** `xfinish`, `xsector1`, `xsector2` are 5 m tall quads across the road only. If
   grid cars straddle `xfinish` (it is 1 m past the line), the start detection could trip. Gates:
   `build_track.py gate()`.

What to capture on the next Race attempt: the steward lines around `et` 0 to 45 s, whether the pit
light and "pit lane open" message show, and the same session on a stock track.

### Windows-side notes for the fog and collision

- `export_gmt.py` now has a material kind `blend` (hill fog). Its `blend()` tries likely add-on
  property names; if the log says `BLEND NOT SET`, it lists the properties to use instead. Until it
  works: `mist.draw: false` in `config/track.yaml`, then `python pipeline/rf2_files.py lap`.
- If the car falls through the verge or drives through walls: `collision.mesh: false` in
  `config/track.yaml`, then `build_track.py`, `collision.py`, `rf2_files.py`. The `.scn` then matches v12.
- 12,700 meshes: allow about 40 minutes for the export.

---

Last updated: 15 Dec 2026, 17:30 (usage near its limit until Thursday 17 Dec: Chris tests in game meanwhile)
Rules: see `CLAUDE.md`. Tick items as they are done; add new ones at the end of the right list.

## History: for the cloud build (v12)

Details and evidence: `docs/windows-findings.md`, "Run 11", especially "In the game".

Blockers: fixes pushed 8 Dec (code and config; they reach the game with the v12 zip):
- [x] **AI hang**: `pipeline/aiw.py`. Likeliest cause: every pit-lane waypoint carried a branch
  pointer back to the racing line (third number of `WP_PTRS`), so once v6 switched the pit lane on
  (`wp_pitlane=(1)` everywhere, `pitlanepaths=(2,3)`) a path search could go round for ever. v12
  writes -1 there, drops the 22 pit-box stub waypoints (the game has `[PITS]`), and writes a real
  `[AUX]` section (two spots, `auxspots=8`, as the working files). NOT proven: it cannot be tested
  in the cloud. `build/lap/aiw_variants/` holds 13 files that each change one thing (README.txt
  there); `python pipeline/aiw.py lap --variants` rewrites them. Still not written: `wp_wpse=(1,<n>)`
  on the pit lane (the meaning of the number is unknown).
- [x] **Green road**: every colour and spec map now carries its material's `reflect` as alpha (DXT5;
  `settings.reflect_alpha`, `reflect_default: 0` and `reflect:` per material in
  `config/materials.yaml`). Road 0.03-0.08, water 0.5, metal 0.12, everything else 0. Texture memory
  163 MB (was 97; budget 256). To check: nothing has turned see-through, and the road is grey. If
  alpha is not what scales the reflection, say which stage does.
- [x] **Bumps**: each event is shaped by the car's speed there (`peak_g` per kind or per row, new
  columns `ramp` and `peak_g` in `data/road_events.csv` and `data/pace_events.csv`); one knob,
  `elevation.event_g_scale` in `config/course.yaml`; ceiling `max_vertical_g` on the rest of the
  profile. v11 peaked at 8.8 g of vertical acceleration at road speed; v12 at about 1.5 g (Ballaugh
  Bridge). `build/lap/road_events_built.csv` lists what each event became.
- [x] **Collision cache**: far terrain and road paint no longer collide; walls, hedges, buildings
  and race-day kit wholly more than 12 m from the road edge do not either (`collision` in
  `config/track.yaml`); verge mesh coarser beyond 0.5 m. Collision triangles 3.29 M -> 1.88 M,
  expected `.cbash` about 114 MB (1.9 MB per km; road, verges and nearby walls are what is left).
  Road paint is now visual only (`markings.collide: false`): the wet-grip difference on lines is gone.

Realism: built into v12 (8 Dec). What each is and what is estimated: `CHANGES.md` in the zip.
- [x] Far distance to the coast: `pipeline/horizon.py` (island mesh, sea, far woods, field hedges,
  far houses, moorland above 230 m). `docs/scenery.md`, last section.
- [x] Bark, 7 more species, woodland with depth.
- [x] Road signs: 639, own-drawn faces (`docs/signs.md`, `build/lap/signs.csv`).
- [x] Junctions: 383 mouths with 100 m of side road (`build/lap/junctions.csv`).
- [x] Furniture (`docs/dressing.md`, `build/lap/dressing_items.csv`).
- [x] Buildings: Grandstand tower and stands, footbridges, pubs. Landmark corrections from the
  course photos and the Halfway House are for v13.
- [ ] GitHub release `build-v12`: NOT published. The zip holds the partner boards (private), so it
  cannot go on a public release as it is. Chris has the zip (project files, `full-lap-v12/`).

v12 numbers: 9,855 meshes, 5.94 M triangles, 186 MB textures, predicted `.cbash` 123 MB, worst
view 685,000 triangles / 1,075 objects at 2.0 km (Full), AI lap 19:16.

Open for v13: `wp_wpse` on the pit lane; Hailwood's Height about 4 m high; Glen Tramman shape;
a low-detail collision mesh if the cache is still too slow to build.
Sound for v13 (branch `claude/project-thread-00dxwy`, `docs/sound.md`): run `python pipeline/sound.py lap`
after the scenery and before `aiw.py`; it writes `wp_reverb` levels, 191 `AMBIENTSOUND` emitters in
the `.cam` and seven synthesised `.wav` loops (14 MB) in the layout folder.

v13, built on this branch but not yet in a zip (waits for Run 12):
- [x] Separate collision meshes (`docs/performance.md`, last section): 1.03 M collision triangles
  (v12: 2.04 M), predicted `.cbash` 62 MB. Road untouched. `collision.mesh: false` undoes it.
- [x] Hill fog on the Mountain tops (`docs/scenery.md`, last section). Needs alpha blending in
  `windows/export_gmt.py` `blend()`, which is a guess until the Windows run sees its printout.

Already done by the cloud since Run 11: VisGroups in the stock pattern; credits wording.

From Run 12 (interim; details in `docs/windows-findings.md`, "Run 12"):
- [ ] **Pit boxes**: v12 loads with AI (hang cured) but warns "No pit box waypoints found";
  `box_stubs_v5_selfloop` removes the warning. Make it the default in `pipeline/aiw.py`.
- [ ] **"Speeding In Pitlane" on the open road** at 166 km/h: some racing-line waypoints (or the
  pit-lane boundary) still count as pit lane.
- [ ] **On the carriageway**: race-day kit at 59,830-59,860 m (Governor's Bridge), shrubs at
  39,360-39,480 m, furniture at 14,300 and 60,540 m, signs at 23,550 and 38,300 m; tree cards
  overhang the road in 254 stretches.
- [ ] **Bumps built at 0 m**: Bottom of Bray Hill and the Glen Duff crest (`road_events_built.csv`).
- [ ] **Realism from the lap stills**, biggest first: hedges as 3-4 m flat boxes (make them sod or
  stone banks with an uneven planted top); untextured pale yellow or lime blocks in verges;
  buildings as plain boxes (sills, gutters, chimneys, doors, shop fronts, variety); tree trunks
  untapered, in even rows, many bright orange-red; stone texture too large on some walls and
  cuttings; stretched bank textures, faceted far hills, gravel-looking moorland; yellow railings,
  cyan kerbs (partly HDR); a repeated dark crack along the centre line.

## History: for the Windows test (Run 12)

- [x] Chris gives the path of `full-lap-v12.zip` and the Run 12 prompt (checks A to L, AI start
  first). Unzip into an emptied `build/lap`; move `brand_logos` to `private/brand_logos`.
- [x] `python pipeline/hoardings.py` before any `textures.py` run, or the boards are stale.
- [ ] Record everything as "Run 12" in `docs/windows-findings.md` and update this file.

Still to drive in Run 12: race start with AI (lights, AI lap), load times and `.cbash`, fps at the
listed places with 20 AI, checks D to L. Recapture the stills with Windows HDR off.

- [ ] Run 13: the five sound checks at the end of `docs/sound.md` (stock reference first).

Waiting on Chris: Run 12 on the gaming PC.
