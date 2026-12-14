# Review of full-lap 0.20.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus; read-only; this file is its only repo output). Nothing was built, exported
or installed, and ModDev and rFactor 2 were not opened. It follows `review-v0.18.0.md`. 0.19.0 was never reviewed, and
0.19.1 and 0.19.2 were patch builds. **0.20.0 has not been driven.** It was installed at 01:00 on 14 Dec, and the next
drive (20:00 on 14 Dec) will be on 0.21.0. Everything here comes from the backup, the logs and the offline renders.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.20.0.md` and `CHANGES_v0.21.0.md`;
- `git log a4a101b..d5b8d7c` (0.19.2 to the 0.20.0 version commit) and the commits after it up to `ae537c9`;
- `docs/windows-findings.md` (the 0.19.2 lap and Chris's ten notes), `docs/capture-review-0.19.2.md`,
  `docs/reviews/review-v0.18.0.md`;
- the logs `out/logs/build_v0.20.0.log`, `build_v0.20.0_resume.log`, `export_v0.20.0.log` (727 k lines) and
  `install_v0.20.0.log`;
- the film checks `out/film_check/{v0.18.0,v0.19.0,v0.20.0}/` (accuracy, runs, regressions, renders) and
  `out/film_check/history.csv`;
- the backups `out/backup/build_lap_v0.19.2/` and `build_lap_v0.20.0/` (`objects.csv`, `draw_budget.csv`,
  `build_info.yaml`, the `.scn`, the scenery OBJs);
- `data/corner_boards.csv`, `tools/accuracy_check.py` and `tools/raceday_check.py`.

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Sources credited:**
- The 2023 onboard lap (`work/video_2023/tt2023_raw.mp4`). Frames were cut at the true stations with
  `tools/film_survey.py frame video_2023 <station> --grab` (22,860, 47,750, 49,490 and 59,870), looked at and measured
  here, never copied.
- The survey rows from it and from the Harrison 2025 onboard (`data/roadside_survey.csv` as at `d5b8d7c`).
- The Subaru 2011 film, as cited in the commits.
- OpenStreetMap (ODbL) through `buildings.csv`; Poly Haven and ambientCG (CC0) as in `assets/cc0/CREDITS.md`.
- The IoMTT shop's board images, which `data/corner_boards.csv` cites for the 8 traced sketches.
- Renders: the 35 offline renders in `out/film_check/v0.20.0/`, compared with `v0.19.0/`. Some of them carry partner
  hoardings, so they are not for committing.

## 1. Summary, most important first

1. **The film-check "regression" is a measurement artefact, not a build fault** (COMPUTED). Of the 100 station-sides
   that got worse, 93 lost the class `blocks`. 0.20.0's ageing (`config/materials.yaml` `ageing.pads`, commit
   `fc51398`) moved the red-and-white blocks and pole pads from the atlas material `bld_wall` to a new material,
   `race_pad`. That moved 30 RaceDay objects and added 75 `race_pad` objects. `tools/accuracy_check.py` `built_class`
   knows `barrier_red_white` and `RaceDay` + `bld_wall` as blocks, but not `race_pad`, so the blocks became invisible
   to the check. Re-run on the backup with `race_pad` counted as blocks and the 0.20.0 survey:
   - **edges agree 96.7 %** (the tool said 96.0; 0.18.0 had 96.8);
   - **22 runs of 30 m or more** (the tool said 36; 0.18.0 had 20);
   - sectors 95.1 / 96.5 / 96.0 / 98.1 (0.18.0: 95.1 / 96.5 / 96.0 / 98.2).

   The two real new runs are both at Governor's Bridge, which was rebuilt (section 2). `tools/raceday_check.py`
   `mat_class` has the same blind spot. **0.21.0 does not fix the tools**, so its film check will show the same false
   drop.
2. **Every one of Chris's ten 0.19.2 notes has a change behind it. Five are confirmed in the build files; none is
   confirmed in the game** (SEEN in logs and meshes). The confirmed ones:
   - floating crowd: unsupported floaters 0, Kirk Michael 224 to 0;
   - flags: the export says "50 animated stages, 50 given their frame count";
   - Mountain pop-in: moor plants by size, switching in at 57-133, 101-233 and 181-387 m (SEEN in the `.scn`);
   - Governor's Bridge: the island hedge blob is gone and the pillar shows (render 59,870 against 0.19.0);
   - the board supports have moved behind the boards.

   The bumps after Ginger Hall moved little in the data: the Schoolhouse dip went from 1.24 g to 1.11 g, and the
   commit says the profile is no rougher there than anywhere else. Chris must feel it.
3. **Load: the 55 s AIW stall fix is the largest load gain since v12, but it has not been measured** (SEEN commit
   `b54d7fe`; ESTIMATED effect). The 0.19.2 cold scene load was 113 s. Removing a 53-61 s stall would put it near
   60 s cold if nothing else changed. 0.20.0 adds 370 MB of textures, about 2-5 s (ESTIMATED).
4. **Frame rate is still unmeasured, eleven builds on** (SEEN findings: 0.19.2 "Frame rate: not logged").
   - The test bed now records fps (`119e245`), and 0.21.0 fixes its 150 m station offset.
   - 0.20.0 is within every budget (section 4), but it adds three things that cost fps: +1,480 small moor objects on
     the Mountain, crowd cards at 8 triangles a person (was 4), and solid camper models.
5. **The build had a hard stop and a provenance gap** (SEEN).
   - The first run stopped at its very last step with "material metal: no surface in config/surfaces.yaml". The
     Governor's Bridge part 3 rail was the first `metal` object the car can touch (chunk 175). The fix (`metal` to the
     `barrier` surface, stock `grdr`) and the resume took about 25 minutes.
   - The 0.20.0 build is not the 0.20.0 commit. It also holds the Bray Hill sea fix (`6cbab7d`, 22:43) and the metal
     fix (`070ca1e`, 23:00), both committed after `d5b8d7c` (22:16). Horizon +942 triangles in the backup confirms the
     sea fix is in.
   - `build_info.yaml` records no commit, so a build cannot be traced to its source.
6. **The Mountain still reads wrong in the renders** (SEEN, renders 47,750 and 49,490 against the film).
   - The slopes are yellow-orange; the film's are olive-green.
   - Dark gorse domes stand on open hillsides that the film shows smooth.
   - The wall at 47,750 R stands about 1.2 m proud; the film's is a low retaining wall under a grass bank.
   - At the Bungalow, a solid wall of standing figures lines a tape on a lime bank, with cars stacked up the slope.
     The film has small seated groups, a white gravel strip by the road and one line of cars.
   - The pop-in fix made the domes visible further away (MoorTall now draws to 180-390 m).
   - 0.21.0's moor film-fit and palette target the colour and the domes. The crowd density does not change.
7. **Governor's Bridge is much better, but against the 2023 film it is still a mix of years** (SEEN, render 59,870
   against the frame at 1243.2 s).
   - The island carries white partner hoardings round its nose. In the 2023 film, marshals stand on an open island and
     the dip's outside is a blue printed air fence.
   - The film check's two new runs are both here: 59,840-59,870 R (film hedge, built boards and blocks) and
     60,140-60,180 L (film tall white panel, built wall).
   - The dip-exit centre line about 85 m late waits on Chris's card (handoff).
8. **The TT corner boards are a strong new cue, but 70 of the 89 are placed by rule** (SEEN `data/corner_boards.csv`
   and CHANGES: 19 placed from the films). The Bungalow board is "SEEN (probable)" from the 2025 film, ±30 m. Bray Hill, Quarterbridge and
   Creg-ny-Baa are ESTIMATED, 150 m before the corner. Rule-placed boards where none stand are a closeness-to-reality
   risk, and the boards carry the TT logo, so check them before any public release (section 3).
9. **Film coverage is unchanged** (SEEN, build log):

   | Side | From a film | From the map | Old log | Rule or nothing (by subtraction) | Bare runs over 100 m |
   | --- | --- | --- | --- | --- | --- |
   | Left | 92.3 % (82.3 edge + 10.0 open) | 3.3 % | 0.2 % | 4.2 % | 0 |
   | Right | 93.2 % (82.9 edge + 10.3 open) | 2.9 % | 0.0 % | 3.9 % | 0 |

   Buildings the film saw are present within 45 m at 92.1 %, as at 0.18.0.

## 2. The film-check regression: which stretches, and why

**What the tool reported.** Edges agree 96.0 % and runs_30m 36 (`history.csv`, 23:24 on 13 Dec).
`regressions.csv` has 100 rows; the `left_agree` column of `history.csv` holds that count, not a percentage.

**Classification of the 100 regressions** (COMPUTED from `out/film_check/v0.20.0/regressions.csv`, the built classes
before and after):

| Film class | Verdict now | Lost | Gained | Station-sides |
| --- | --- | --- | --- | --- |
| barrier | wrong | blocks | - | 72 |
| wall (painted red and white) | wrong | blocks | - | 9 |
| barrier | missing | blocks | - | 8 |
| barrier / wall | far / wrong | blocks | - | 4 |
| barrier / hedge | wrong | bank, hedge (and barrier) | wall | 6 (Governor's) |
| hedge / wall | wrong / missing | hedge | - | 1 |

**Cause.** These are the 16 new runs the tool listed, for example:
- 5,950-6,060 L (110 m, "red and white barrier blocks to 5995");
- 9,430-9,530 L, 15,530-15,610 R and 43,640-43,710 L;
- 35,150-35,210 R, 22,880-22,920 L and 18,360-18,400 R (walls painted red and white).

All of them are red-and-white blocks the films saw. The blocks are still built: the build log says `blocks 1370` m in
both 0.19.0 and 0.20.0. Only their material changed (COMPUTED, object names in the scenery OBJs):

| Material | 0.19.2 objects | 0.20.0 objects |
| --- | --- | --- |
| RaceDay `bld_wall` (atlas: blocks, posts, huts) | 156 | 126 |
| RaceDay `race_pad` (new: worn blocks and pads) | 0 | 75 |

`accuracy_check.built_class` maps `race_pad` to nothing, so where the blocks were the only edge, the station reads
"wrong" or "missing".

**Corrected figure** (COMPUTED). I re-ran `accuracy_check.main` on `out/backup/build_lap_v0.20.0` with the survey as at
`d5b8d7c` and one change: `race_pad` counted as blocks. The script and its output are in the scratchpad.

| Sector | 0.18.0 | 0.20.0 as reported | 0.20.0 corrected |
| --- | --- | --- | --- |
| Grandstand - Ballacraine | 95.1 | 93.8 | 95.1 |
| Ballacraine - Ballaugh | 96.5 | 95.5 | 96.5 |
| Ballaugh - Ramsey | 96.0 | 95.6 | 96.0 |
| Ramsey - Grandstand | 98.2 | 97.7 | 98.1 |
| **Lap** | **96.8** | **96.0** | **96.7** |
| Runs of 30 m or more | 20 | 36 | **22** |

**The two real new runs** both follow from the Governor's Bridge rework, parts 1-3:
- **59,840-59,870 R**: the film saw a "dense green bank with ivy, trees overhead; blue Arai barrier". The build has
  boards and blocks at 0.2-0.4 m.
- **60,140-60,180 L**: the film saw a "tall plain white panel hoarding or rendered wall about 2 m". The build has a
  wall at 2.1 m. The wall is the right height; the film class is barrier. This one is minor.

The other 20 runs are those of 0.18.0. Reasons for them are in review-v0.18.0 9 and review-v16w.

**Fix** (S, tools only, no rebuild):
- Add `race_pad` to the blocks class in `tools/accuracy_check.py` `built_class` and in `tools/raceday_check.py`
  `mat_class`, as `rw`, with the same height test as `barrier_red_white`. Pole pads are short runs; they fall under the
  same "a run, not a point" test the atlas class uses.
- Re-run the 0.20.0 and 0.21.0 checks and rewrite their `history.csv` rows.
- Guard against the next rename: the check should print every RaceDay or Walls material it does not classify. Here it
  would have said "race_pad: 75 objects, unclassified".

## 3. Load and run risk

| Check | Result | Evidence |
| --- | --- | --- |
| Build | stopped at the end, "material metal: no surface"; fixed in `config/surfaces.yaml` (`metal` to `barrier`, `grdr`); resumed and completed | SEEN, build and resume logs, `070ca1e` |
| Export | 14,278 GMTs, 187 materials, 499 DDS; "No geometry issues found"; 184 LOD1 levels; the three stock-token notes as before | SEEN, export log |
| Flags | the resume log's layout pass says "0 given their frame count"; the export's final pass says "50 given their frame count"; 4 flag phases, 12 frames at 12 Hz | SEEN, export log lines 99,248-99,258 and the tail |
| AIW | pit-box branch IDs from 106 again (as stock Loch Drummond); the 0.19.2 file is kept as variant `box_ids_after_grid_v15` | SEEN, `b54d7fe` |
| Crowd float | "unsupported 0"; bank 75 and stand 550 people supported by their bank or stand | SEEN, build log |
| Crowd in front of the edge | 4 of 20,409 people; 1 of 403 marshals | SEEN, build log |
| Scenery IBL | still off (`pbr.scenery.enabled: false`); the BC1 sRGB cause is fixed (`albedo_format: bc3_srgb`) but untested in the game | SEEN, CHANGES |
| New materials | `race_pad` (2048 x 1024), `camp_kit` (2048 x 2048), corner-board atlas (2048 x 2048 DXT5), on the legacy shader with scenery IBL off | SEEN, `docs/textures.md`, commits |
| Provenance | the build holds commits after `d5b8d7c`; `build_info.yaml` has no commit field | SEEN |
| Install | copied to ModDev with 7 ambient loops | SEEN, install log |

Nothing here should stop the track loading. The new GMT shapes (camp kit, corner boards, cloth flags) are plain
`L2BUMPSPECMAPT0`-family meshes, the path every build since v14 has used. The flag frame-count patch (`gmt_anim_fix.py`)
is the only binary edit of the GMTs. It changed one integer field per animated stage, and a dry run on the stock Loch
Drummond GMTs found nothing to change, which shows it reads the stock format correctly. It is still the newest thing
the game has to accept (ESTIMATED low risk).

**Release check for the corner boards** (ESTIMATED). The board design reproduces the TT logo and the official board
layout, traced from the IoMTT shop's product images. CLAUDE.md allows real branding along the course with Chris's
permission. A public GitHub release should still confirm that permission covers the TT logo and the shop-derived road
sketches (8 boards), and that the build zip holds no partner hoarding art.

## 4. Performance

| View (worst per 5 km, Full) | 0.19.2 | 0.20.0 | What changed |
| --- | --- | --- | --- |
| 0-5 km (2,000 m) | 1,211,845 / 869 | 1,214,269 / 877 | crowd 4.9 k to 9.0 k (people.volume) |
| 35-40 km (38,750) | 1,017,560 / 685 | 1,019,956 / 687 | crowd 4.8 k to 8.1 k |
| 45-50 km | 586,597 / 331 (46,000) | 596,306 / 388 (49,500) | moor split; camper kit at the Bungalow (Parked 0 to 32.5 k); crowd 3.9 k |
| 50-55 km (50,750) | 551,079 / 343 | 554,453 / 366 | moor 14.3 k to 17.2 k, +23 objects |
| 25-30 km (29,750) | 638,850 / 428 | 649,724 / 428 | Parked 28.4 k to 40.4 k (camper models) |
| Track Detail High / Medium / Low | 1,156,205 / 1,094,827 / 985,575 | 1,159,749 / 1,094,267 / 985,015 | |
| Lap | 12,552 meshes, 14.41 M triangles | 14,252 meshes, 14.59 M triangles | |
| Textures | 487 DDS, 600.5 MB | 499 DDS, 970.3 MB | tier 1 +336 MB; race_pad, camp_kit, corner boards and worn hoardings |
| Collision | 1,341,806 triangles / 3,173 objects | 1,339,457 / 3,216 | pads and blocks to air_fence solids |

Source: COMPUTED from `draw_budget.csv` and `objects.csv` in the two backups, and the build logs.

**Against the budgets** (1.5 M triangles, 1,200 objects, 3 GB of textures): 81 % triangles, 73 % objects and 32 %
textures at the worst view. All pass.

The +1,700 meshes are almost all on the Mountain, from the pop-in fix:

| Kind | 0.19.2 | 0.20.0 |
| --- | --- | --- |
| MoorCover | 797 | 1,279 |
| MoorMid | 0 | 492 |
| MoorTall | 0 | 293 |
| MoorFringe | 56 | 269 |

Moor triangles fell by 0.49 M in MoorCover and rose by 0.49 M in Mid and Tall, so the lap total is level. The cost is
in draw calls and in alpha-tested cards that now stay drawn further out. Mountain views are far under the object budget
(388 of 1,200), so this is fine as long as the fps table agrees.

**fps risk ranking** (ESTIMATED):
1. alpha cards on the side screens (straw fringe, tufts, moor cards, crowd);
2. the lowland 2,000 m view (1.21 M);
3. the 970 MB of textures, on a 10 GB RTX 3080 that also holds the car and the game.

None is measured. The first drive with the test bed's fps (0.21.0, tonight) must give fps by km at Full and at High.
On the RX 7900 XTX test PC, 100-110 fps is about the floor that gives 60 on the rigs' 3080s (review-v16w).

**Load** (ESTIMATED):
- **Cold:** 0.19.2 was 113 s. Without the AIW stall and with +370 MB of textures, about 60-65 s.
- **Warm:** never measured; the AIW stall was in every load, so a large drop is expected.
- Not critical (Chris, 13 Dec), but measure both tonight to confirm the stall has gone: the game log should no longer
  print "No pit box waypoints found!".

## 5. Chris's ten notes (0.19.2 lap): what 0.20.0 did

| # | Note | 0.20.0 change | Evidence | State |
| --- | --- | --- | --- | --- |
| 1 | Bumps after Ginger Hall | `elevation.event_speed_overrides`: Schoolhouse dip, Kerrowmoar jump and brow sized at the AI's speed | 33,412: 1.24 g to 1.11 g (SEEN `build_info.yaml`); the profile there is "no rougher than the rest" (commit) | **Drive to judge**. If still bumpy, the cause is not the named events: compare the logged heights at 32.5-38 km with the car run |
| 2 | Sign posts low | `signs.yaml` `mount_by_kind` (lower edge 1.2-1.6 m, ESTIMATED from TSRGD practice) | render 49,490: the tram warning sign stands higher | Done in data |
| 3 | Metal frames on the track side | `scenery.board_supports: behind` | commit `c94907a`: 2,459 m of boards fixed | Done in data |
| 4 | Floating crowd at Kirk Michael | `edges.lift_mode: ground`; float check every build | 224 floaters to 0; people 1,883 to 1,674 (SEEN) | Done; render 22,860 shows the crowd behind the wall, chest-up, as the film |
| 5 | 2D crowd, red eyes | eye mesh fixed, cards re-rendered; `people.volume` V-fold | crowd triangles doubled in view (SEEN) | Done; check in the game |
| 6 | Campers, tents, bikes, portaloos | `camp_kit` atlas and models | render 49,490: rounded campers replace boxes (SEEN) | Done; heavier (section 4) |
| 7 | Barriers too perfect | `ageing` (wear.py), worn hoardings, `race_pad` | render 22,860: worn blocks; the white blocks read light grey, where the film's are bright white | Partly. The white cells are too dark (ESTIMATED; under the legacy shader) |
| 8 | Flags rigid | GMT frame count 2 to 12; cloth fallback | export log (SEEN) | **Drive to judge** (0.21.0 adds marshal flag flip-books) |
| 9 | Mountain shrub pop-in | size classes, draw jitter ±30 %, 30 m fringe pieces | switch-in distance median 36 to 110 m (commit); `.scn` LODOut (SEEN) | Done in data; domes now visible further (finding 6) |
| 10 | Governor's Bridge broken | profile 4.5 m dip at the bridge; island, pillar, film re-anchor; tunnel | render 59,870: the hedge blob gone, pillar and kerb read; boards on the island (finding 7) | Much better; 2 new film-check runs |

**Other 0.20.0 work:**
- **Ballaugh and Ballacrye jumps from the Subaru film** (SEEN `data/film_jumps.csv`): Ballaugh now has the lap's
  sharpest vertical event, -2.72 g at the build's 111 km/h estimate (the film: 2.0 g at 95 km/h). This is intended,
  but it is the biggest change to the road's feel in 0.20.0. Chris should judge the take-off and landing at race speed
  and at AI speed.
- **Corner boards** (finding 8).
- **Texture tier 1** (+336 MB): not judged in the renders, whose resolution and grade hide it. Check close-up in the
  game: hedges, walls and hoardings at 2-5 m.
- **Soft pads and blocks:** air-fence response. The posts stay hard (SEEN in the commit); untested.
- **The sea down Bray Hill is gone** (SEEN, render 830: land and town to the horizon).

## 6. Immersion and closeness to reality, against the film

### 6.1 Kirk Michael, 22,860 (render against 2023 at 478.3 s)

The layout matches: red-and-white blocks on the left, a stone wall on the right with spectators behind it, the road
curving right, houses ahead.

Differences (SEEN):
- the film's wall carries a tall mesh fence (the playing field) and a lamp column; both are missing;
- the film's blocks are bright white and red; ours read light grey and dark red;
- the film's left has a low clipped hedge behind the blocks; ours is a tall lumpy shell. This is WP1, which 0.21.0's
  Manx banks covers.

### 6.2 The Bungalow, 49,490 (render against 2023 at 1025.0 s)

Differences (SEEN):
- **Crowd:**
  - Film: small groups, mostly sitting on the grass in chairs, wire-fence posts and a stone verge.
  - Ours: a continuous line of standing figures along a red-and-white tape, three or four deep up the bank.
  - The race-day rule (`spot_when_film_empty`) and the standing pose drive this.
- **Verge:** the film has a white gravel strip about 0.6 m wide along the right edge; ours is lime grass to the line.
- **Cars:** the film has one parked line on the flat. Ours are stacked up the slope above the crowd and read like a car
  park on a hillside.
- **Colour:** the slopes are saturated yellow-green (the renderer's grade adds some of this; review-v0.18.0 6).

0.21.0's spot fences from the films may change the tape. Nothing in 0.21.0 changes the crowd's density or posture
there.

### 6.3 The Verandah approach, 47,750 (render against 2023 at 990.4 s)

Differences (SEEN):
- **Domes:** dark conical gorse domes stand on the open right-hand slope; the film's slope is smooth grass and heather
  to the skyline. 0.21.0 covers this ("no dark gorse domes above 300 m").
- **Wall:** the right-hand wall is a free-standing 1.2 m wall with a wavy top. The film's is a low retaining wall
  (about 0.6-0.8 m, ESTIMATED from the rider's height) with the grass bank rising straight off its top. 0.21.0's white
  culvert walls are at 42.9-45.9 km, not here.
- **The view:** the sea shows at the left in both. The left fence and the slope read right in kind.

### 6.4 Governor's Bridge, 59,870 (render against 2023 at 1243.2 s)

Against 0.19.0 (SEEN):
- the large hedge blob on the island is gone;
- the pillar (1.5 x 1.3 m) and the kerb ring read;
- the dip's tree tunnel shows ahead.

Against the 2023 film:
- the island is open, with five marshals and a chair; ours has partner hoardings round it and two marshals behind them;
- the dip's outside is the blue printed air fence (Arai); ours is placed per part 3 (merged printed boards);
- crown planes still show as flat translucent panes overhead (WP8, not in 0.21.0).

The hoardings may come from the 2025 film. The data should say which year each run is from. If both years have them,
keep them; if only one does, Chris's "modern look" rule picks the newer, but this needs a card.

### 6.5 Bray Hill top, 830 (render)

The sea is gone (good). The Bray Hill corner board stands on the pavement mouth by the junction (rule, ESTIMATED).
Three other things show:
- a flat black slab at the left (an untextured vehicle or skip, ESTIMATED; capture-review family J);
- the copper beech crown shows its card planes;
- the houses read grey pebble-dash where the films show cream and white render. This is WP3, covered by 0.21.0's
  white paint.

## 7. Where the capture review's work packages stand

| WP | Subject | 0.20.0 | 0.21.0 | Left open after 0.21.0 |
| --- | --- | --- | --- | --- |
| 1 | Hedge shells to Manx banks | - | Manx banks, lower hedges, film edges before map | per-row survey re-class at 55.1-60.6, 28-31 and 0.5-2.5 km, if not done in that branch |
| 2 | Woodland and tufts on open runs | - | Creg to Brandish opened; `grass_card_max_m` | Hillberry picket silhouettes (57.8-58.2 km R) and 13-17 km tufts not named |
| 3 | White render | - | `settings.white_paint`; Kate's own white | the probe (a white house's pixel value in a game still) |
| 4 | Missing landmarks | - | Quarterbridge café, Ginger Hall front, Bedstead brick building | - |
| 5 | Moor plants, colour, water | pop-in only | film palette, no domes above 300 m, rush-clump streams | hill-face seams |
| 6 | Air fence look | ageing | 2023 film colours, low shine | printed branding bands |
| 7 | Far slabs and fields | sea gap filled | field tints, farmland over cover, far slabs | the Ballahutchin slab (4,567): check it is gone |
| 8 | **Tree look and road shadow** | - | - | **all**: crown card planes, flat trunks, dappled shadow |
| 9 | Tooling | - | stations, synchronised capture | the film-check classifier (section 2) |
| 10 | Local walls and road | - | Guthrie's area (white culvert walls 42.9-45.9 km) | **the 33rd black wall band; pale road at 34.0-34.5 km** |

## 8. review-v0.18.0 plan: what moved

| v0.18.0 plan | Item | State |
| --- | --- | --- |
| 1 | Drive and measure | **Half**: 0.19.2 driven, cold load 113 s; **fps still not logged** |
| 2 | Frame lookup by alignment | **Done** (`film_survey.py frame`, used here) |
| 3 | Moor colour and verge | Still yellow in the renders; 0.21.0 film palette |
| 4 | Gooseneck exit | Not checked here |
| 5 | Creg-ny-Baa approach | **Done**: the 55,365 L and 55,374 L outbuildings removed (SEEN, build log) |
| 6 | Windy sentry box | Not checked here |
| 7 | Act on the numbers | Waits on fps |
| 8 | IBL cut-outs and mouths | Scenery IBL off since the crash; cause fixed but untested |
| 9 | Residual slabs and crown planes | Crown planes remain (59,870 and 830) |
| 10 | Re-check hand placings | Partly done: Governor's re-anchored |
| 11 | Bumps, `L2IBLTERRAIN` | Bumps: events re-sized; `L2IBLTERRAIN` open |

## 9. For tonight's drive (0.21.0), added from this review

1. **fps by km at Full, then at High**, at the 2 km start view, Glen Helen, Ramsey, the Bungalow (49.5 km, the new worst
   Mountain view with the campers) and Windy Corner. Without this nothing else in the plan can be weighed.
2. **Load:** cold and warm. Check the log for "No pit box waypoints found!", which should be gone.
3. **Ballaugh Bridge:** take-off and landing at race speed; is the AI sane over it?
4. **The Bungalow (49.3-49.6 km):** does the crowd wall and the stacked cars read wrong next to the film?
5. **Governor's island:** hoardings or an open island with marshals?
6. **Corner boards:** any board where the rider knows there is none?

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a pass/fail 60+ fps on the
Sim Centre's RTX 3080 rigs. The table ranks what is missing or wrong by how far it holds the course back. The last
column says what 0.21.0 does about it.

| Rank | Area | Missing or wrong | Evidence | 0.21.0 |
| --- | --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No fps measured since v12. 14.6 M triangles, 970 MB textures, 20 k crowd cards at 8 triangles, alpha moor and verge cards; pass/fail on the rigs | 4 | tooling ready; tonight's drive must log it |
| 2 | **Shader state** | Scenery IBL off. Three capture-review families (flat pads, lime foliage, grey whites) are partly shader. The bc3_srgb fix is untested | 3; capture review | no |
| 3 | **Edges and vegetation form** | Hedge shells too tall and lumpy (49 % of captures); crown card planes, flat trunks, no dappled shade (22 %) | capture review 6; 6.1, 6.4 | edges yes (Manx banks); **trees no** |
| 4 | **The Mountain's look** | Yellow slopes, dark domes, free-standing walls where the film has low retaining walls, lime verge, no gravel strips | 6.2, 6.3 | colour and domes yes; walls only at 42.9-45.9 km; verges no |
| 5 | **Race-day density and posture** | Mountain spots drawn as standing walls of people and stacked cars; the films show seated groups and parked lines | 6.2 | barriers yes; density no |
| 6 | **Tool trust** | The film check misreads `race_pad`; builds are not tied to a commit; the surface check comes last | 2, 3 | no |
| 7 | **Year consistency at landmarks** | Governor's island hoardings against the open island in 2023; corner boards 70 of 89 by rule | 6.4, finding 8 | no |
| 8 | **Road feel unverified** | Ballaugh -2.72 g, Ballacrye; Ginger Hall bumps; Governor's dip 4.5 m; 21 car-run bump stations still unused | 5 | no |
| 9 | **Small local faults** | 33rd black wall band; pale road at 34.0-34.5 km; untextured vehicles; Kirk Michael field fence; white blocks grey | 6, 7 | partly |
| 10 | **Light and sky** | Mist, fog and haze variants untested; HDR off in the 0.19.2 lap | handoff | no |
| 11 | **Pits, AI, package** | `.aiw` speeds, `.rfcmp`, ModMgr install | findings "For the Python pipeline" | no |

### Plan

**Key:**
- **Effort:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.
- **Already covered by 0.21.0 and not repeated here:** furniture audit, marshals, Manx banks, white paint, open runs at
  Creg to Brandish, Quarterbridge, Ginger Hall and Bedstead, moor colour and domes, field tints, air-fence colour,
  white culvert walls, texture tier 2, capture tooling.

| # | Who | Item | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris, tonight | **fps and load** | As section 9: fps by km at Full and High, warm and cold load | A Run section with the table; 100-110 fps floor on the test PC | S | none |
| 2 | Main session, now | **Film-check classifier** | `race_pad` as blocks in `accuracy_check.built_class` and `raceday_check.mat_class`; print unclassified RaceDay and Walls materials; re-run 0.20.0 and 0.21.0, fix `history.csv` | 0.20.0 reads 96.7 % and 22 runs | S | none |
| 3 | Main session | **Build provenance and early surface check** | Write `git rev-parse HEAD` and a dirty flag into `build_info.yaml`; run the "every collide material has a surface" check on the config and the generators' material list before the long stages, not at the scene write | A build with an unknown material stops in the first minute; the backup names its commit | S | none |
| 4 | Main session, after item 1 | **Scenery IBL bisect** | Switch `pbr.scenery` on with `only:` one family at a time (bc3_srgb albedo), one short ModDev load each, queued for Chris | Loads without `onFatalError 11`; pads, foliage and whites re-scored against the capture review | M | low (crash risk is contained by the bisect) |
| 5 | Main session | **Trees (WP8)** | Crown atlas without speckle and with fewer planar cards near the road; round trunks within 30 m; check the game's shadow setting for the `TreeShadow` hulls; dappled shade where the films show it (Ballacrye 28,860, Sulby Glen, Glencrutchery Road) | Renders 830 and 59,870 without visible card planes; capture review's TREECARD stills | M | medium (alpha; measure) |
| 6 | Main session | **Mountain spot crowds** | Per-spot density and posture from the films (sitting, chairs, groups) in `crowds.yaml`; cars parked in one line on level ground, not up the bank; a gravel-strip verge where the films show it (Bungalow 49.3-49.6 km R) | Render 49,490 against 2023 at 1025 s | S-M | lowers fps |
| 7 | Main session | **Mountain retaining walls** | Where the film shows a low wall under a bank (47.5-48.2 km R and similar), draw a 0.6-0.8 m retaining wall with the bank meeting its top, not a free-standing 1.2 m wall | Render 47,750 against 2023 at 990 s | S-M | none |
| 8 | Main session, card to Chris | **Governor's island and corner boards** | Mark each Governor's board run with its film year and pick by the modern-look rule; for the 70 rule boards, run a film pass to confirm or drop each one where both films pass the spot without one | The film check at 59,840-59,870 R agrees; a boards list with SEEN or "not in either film" | S | none |
| 9 | Main session | **WP10 left-overs** | Trace the 33rd black wall band (material per object) and the pale road at 34.0-34.5 km (fresh-tarmac joints); texture the black slab at 830 L | Stills at 33rd and 34.2 km; render 830 | S | none |
| 10 | Main session, after item 1 | **Road feel** | If Ballaugh or the Ginger Hall stretch feels wrong: Ballaugh's ceiling at the AI's 96 km/h crest; compare 32.5-38 km heights with the 21 car-run bump stations | Chris's notes; `vertical_g` list | S-M | none |
| 11 | Main session | **Blocks white** | `race_pad` white cells nearer the film's white (and under IBL when item 4 lands) | Render 22,860: blocks bright white against the film | S | none |

**Order.** Item 1 decides how much alpha and crowd the rest can afford. Items 2 and 3 are cheap, and they stop the
review numbers and the builds misleading the work: the 0.21.0 film check will show the same false drop until item 2
lands. Item 4 is next, because three of the capture review's fault families may be shader, not content; fixing their
content first risks doing it twice. Items 5-7 are the largest look gains not already in 0.21.0. Do not add crowds or
alpha cards until the fps table exists. Item 6 removes cards, so it is safe either way.
