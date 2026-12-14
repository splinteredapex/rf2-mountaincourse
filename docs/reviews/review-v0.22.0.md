# Review of full-lap 0.22.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus; read-only; this file is its only repo output). Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.21.0.md`.
**0.22.0 has not been driven.** It was installed in ModDev about 05:15 on 14 Dec; 0.23.0 is building now for Chris's
20:00 drive. Everything here comes from the backup, the logs, the film check, two offline renders and film frames.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/backup/build_lap_v0.22.0/CHANGES.md`, `git log` from `d8a22bd` to `669e3a0`;
- `docs/reviews/review-v0.21.0.md` (findings and plan);
- the logs `out/logs/build_v0.22.0.log` (431 lines) and `export_v0.22.0.log` (749 k lines);
- the film check `out/film_check/v0.22.0/` (accuracy, runs, regressions, renders) and `history.csv`, against `v0.21.0/`;
- the backups `out/backup/build_lap_v0.22.0/` and `build_lap_v0.21.0/`: `build_info.yaml`, `objects.csv`,
  `draw_budget.csv`, `crowd_supports.csv`, `crowd_float_check.csv`, `crowd_spots.csv`, `life_items.csv`,
  `packaging/loading.jpg` and `CREDITS.txt`, the texture list;
- `config/crowds.yaml` (`edges.support`, `mountain`), `config/course.yaml` (`retaining_walls`, `verge_strips`),
  `config/track.yaml` (`shadows`), `config/materials.yaml` (`verge_stone`);
- `pipeline/crowds.py` (`support_at`, `draw_supports`, `PLACE_STYLE`, the Mountain `film_class_cap`),
  `pipeline/rf2_files.py` (shadow-only kinds, draw distances);
- `data/raceday_survey.csv` and `data/roadside_survey.csv` at the stations below.

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Sources credited:**
- The 2023 onboard lap (`work/video_2023`). Frames were cut at true stations with
  `tools/film_survey.py frame video_2023 <station> --grab`: 7,660 (166.0 s), 15,120 (317.5 s), 21,010 (437.9 s),
  32,080 (643.8 s), 47,750 (990.4 s), 49,490 (1025.0 s), 57,750 (1185.5 s). They were looked at here and never copied.
- The survey rows from it and from the Harrison 2025 onboard (`data/raceday_survey.csv`, `data/roadside_survey.csv`).
- OpenStreetMap (ODbL) through `buildings.csv`; Poly Haven and ambientCG (CC0) as in `assets/cc0/CREDITS.md`.
- Renders: the film check's renders for 0.21.0 and 0.22.0 (32,080, 47,750, 49,490, 57,750, 15,120, 21,010), plus two
  offline renders made here with `tools/render_offline.py` from the 0.22.0 backup at 7,600 and 17,250, kept in the
  session scratchpad. Some renders show partner hoardings, so they are not for committing.

## 1. Summary, most important first

1. **Crowd supports stand far more people than the films show, often in the wrong place** (SEEN in the data and in
   renders; COMPUTED counts).
   - 2,170 people stand on the 129 drawn supports. The film-seen heads within those runs, as `life_items.csv` places
     them, number 784. That is about 2.8 times as many.
   - The extra people come from the published spots' density. The Mountain has `film_class_cap` (few 2, group 5,
     crowd 12 per 10 m), but the lowlands do not (`pipeline/crowds.py`: `cap_ = ... if mtn_ else {}`).
   - The worst runs:

     | Run | Support | People | Film notes |
     | --- | --- | --- | --- |
     | 7,635-7,690 L (Crosby) | timber staging 56 m | 96 | "1 standing, 5-6 sitting or lying on grass bank"; "about 10 seated on grass bank" |
     | 17,239-17,404 L (Cronk-y-Voddy) | bank 166 m | 115 | twos and threes seated on the verge bank, one stretch of about 10-12 per 20 m |
     | 32,000-32,210 L (Sulby) | staging 98 m + bank 115 m | 185 | "2 seated on grass", "scattered 2-4 seated ... every 20-40 m", "about 10 seated in a row" |
     | 27,424-27,460 L | bank 36 m | 75 | "2-3 standing by parked blue car" |
     | 30,943-30,980 L (Sulby crossroads) | staging 38 m | 70 | "about 15 standing behind yellow barriers" |

   - **Place.** The films put most of these people *seated on the verge in front of the hedge*: setback 1-2 m, class
     `@verge`. `PLACE_STYLE` maps `verge` to a bank *behind* the edge. So the rider sees heads in a standing line over
     the hedge, where the film shows people sitting at its foot. Render 17,250 shows an empty left verge where the
     film has seated groups.
   - **Form.** The supports have a flat top, a vertical cut end and a bare `bank` back slope. Where the edge ends or
     the support shows past it, they read as built plinths. Render 32,080 L shows a raised earth slab with a vertical
     brown face beside the tree. Render 7,600 shows a tan timber deck with about 20 people standing on it behind the
     Crosby wall. The 2023 frame at 7,660 shows a grass verge and a hedge there, with a few people seated.
   - What works: 0 floating people; 4 of 22,039 people in front of an edge; the supports stay behind the edge and out
     of the car's reach.
2. **The Mountain crowd is much better, but the Bungalow still differs from the film in three ways** (SEEN: render
   49,490 against 0.21.0 and the 2023 frame at 1025.0 s).
   - **Better:**
     - the standing wall of people is gone; seated groups on chairs read clearly;
     - one level car line (`cars_not_level 29` refused);
     - the moor is less lime.
   - **Still different:**
     - **The red-and-white tape on posts is still there.** The film shows posts and wire, no tape. Review-v0.21.0 2.9
       flagged it, and 0.23.0 does not list it.
     - **The groups stand along the skyline of a steep bank.** In the film they are spread over a gently rising field
       from the fence to the cars, against grass, not sky. ESTIMATED: either the drawn ground behind the Bungalow is
       too steep (corridor cut slope or terrain), or `depth_m: [0, 12]` puts them all at the crest. Wide-angle film
       flattens slopes, so this needs a profile check, not only the picture.
     - **The cars are dark low-poly boxes** with an orange quad.
3. **The near-road trees and the dapple are a real gain, at a cost that fits** (SEEN renders 15,120, 21,010 and 57,750
   against the film; COMPUTED costs).
   - **Look:**
     - trunks are round and barked, and the beech and ash trunks are pale as in the films;
     - the crowns are darker and less lime;
     - the dappled shade on the road at 21,010 matches the 2023 frame (437.9 s) in pattern and contrast;
     - the white hawthorn blossom agrees with the same frame.
   - **Left over** (SEEN):
     - large flat crown planes still show near the road (15,120, top right);
     - a flat pale limb card stands beside a round trunk at 32,080 L;
     - leaf cards jut edge-on out of the hedge banks at 15,120 L and 21,010 L. Those are hedge clumps, not trees.
   - **Cost:**
     - the worst view rose only from 1,213,653 to 1,242,507 triangles (+28.9 k) and from 873 to 876 objects; the
       CHANGES estimate was 1.29 M;
     - `Trees` rose from 1.68 M to 2.31 M lap-wide;
     - the shadow-only hulls are 811 k (TreeShadow 147 k + TreeDapple 664 k). Within their 500 m reach that is about
       18 k at the median and 70 k at worst (COMPUTED, 15.0 km). Cheap.
   - **One knob is wrong:** `TreeDapple: {cast: texture, groups: 15}` casts at *every* shadow setting, Low included, as
     an alpha-tested caster. A player on Low cannot shed it.
4. **Frame rate is still unmeasured, thirteen builds on** (SEEN: no fps row in `docs/windows-findings.md` since v12).
   - Full detail: 1,242,507 triangles and 876 objects in the worst 180° view, at 2,000 m (83 % and 73 % of budget).
   - 15.34 M triangles lap-wide (0.21.0: 14.50 M); 1,882 MB of textures in 519 DDS files; 24,655 people; 123 animated
     stages.
   - TestBed now records fps, so tonight's drive can settle this. Until it does, every look gain is a bet.
5. **Build provenance works** (SEEN).
   - `build_info.yaml` has `git_commit 532c1d3`, `git_branch grip-and-events` and `git_dirty false`. That commit is
     "0.21.0 installed in ModDev; version 0.22.0", which holds every 0.22.0 merge.
   - The loading screen shows "v0.22.0 (532c1d3)" at the bottom right. `CREDITS.txt` line 1 has the same.
   - The surface check ran at the start: no unmapped surfaces; export notes only the three known stock-token
     overlaps.
   - Loading-screen figures: 60.72 km and Hailwood's Height 422 m. The build's own figures are 60.79 km and a maximum
     of 426.1 m, a 4 m difference.
6. **The moor is closer, but now warm tan rather than olive green** (SEEN; COMPUTED mean colours; the grade is
   ESTIMATED).
   - At the Verandah (47,750) the bank above the new wall averages (166, 154, 116) in 0.22.0. It was (199, 179, 96) in
     0.21.0, and the film shows (85, 87, 70).
   - On the Bungalow's left hill: 0.22.0 (170, 174, 152) against the film's (138, 131, 103).
   - The yellow is gone. Red still exceeds green on the near banks, where the film's green is level with red. The
     renders also run about 25-30 brighter than the film.
   - The offline grade has a green-cyan cast (the road reads (158, 169, 163) against the film's neutral 142). Judge the
     hue in the game tonight, not here.
7. **The Verandah retaining wall is right** (SEEN, 47,750 against 990.4 s).
   - A dry-stone retaining wall about 0.75 m high at the right kerb, with the moor bank rising behind it.
   - The film's wall is a little darker and smoother on top, with grass spilling over. Ours has a rough coping and no
     overhang. Minor.
8. **The gravel verge strips are in the right places, but too wide and too bright** (SEEN; COMPUTED).
   - At 49,490 R the strip renders 30 levels brighter than the road. In the film the chippings are within about 5 of
     the road's grey.
   - `width_m: 2.0` follows the corridor's verge column. The films read 1-1.5 m (the config's own note).
9. **Reliability is good** (SEEN).
   - The build runs straight through; the export writes 14,702 meshes, 192 materials and 123 animated stages, exit 0.
   - Collision: 1,342,742 triangles (about 81 MB `.cbash`).
   - The film check matches 0.21.0 to the decimal: edges 96.7 %, buildings 92.1 %, height 90.8 %, runs 21,
     regressions 0. That is as expected: supports and trees are not edges.
   - The 186 "unclassified" objects are the dapple hulls, fixed in tooling (`1cd94b9`).
   - Known and unchanged: the verge fold warning, and Ballaugh -2.72 g at 111 km/h (27,497).

## 2. Against the films, by what 0.22.0 targets

### 2.1 Crowd supports (as built: mixed)

- **Mechanics** (SEEN `crowd_supports.csv`, `crowd_float_check.csv`):
  - 129 runs: 76 bank (2,167 m) and 53 staging (789 m), 17,136 triangles;
  - support tops 0.25-1.45 m above the edge's foot (median 0.46 m), behind edges of 1.25-2.6 m (median 1.64 m);
  - so heads and shoulders show over the hedge, as designed;
  - float check: 1,173 people on banks and 424 on staging are over 0.3 m above the ground under them, every one on a
    drawn support; 0 unsupported.
- **People per support** (COMPUTED): 2,170 on supports against 784 film heads in the same runs. The density is the
  spot's, not the film's. See summary 1 for the worst five.
- **Kind** (ESTIMATED): timber staging behind a village wall is plausible in a few places, for example garden steps
  or a trailer bed. As a continuous 56-98 m deck in the country (Crosby, Sulby), it is not what the films show.
- **Form** (SEEN, renders 32,080 and 7,600):
  - bank supports have a flat top and vertical end caps;
  - the back slope is the bare `bank` (earth) material; only the top is `grass_verge`;
  - where a support runs past the end of its edge, it reads as an earth plinth.
- **Lowlands only:** `skip_data_m [[39300, 55400]]` leaves the Mountain to its own pass.

### 2.2 Near-road trees (good; small leftovers)

- **Counts** (SEEN, build log): `near_trees 16,798`, `dappled_hulls 36,891`, `trees_lifted_over_road 6,362`.
- **Trunks and crowns** (SEEN, renders 15,120, 21,010, 57,750):
  - round barked trunks rise into the crowns;
  - no V-shaped flat trunks at 21,010 or 57,750;
  - at 32,080 L a flat limb card still stands beside a round trunk.
- **Dapple** (SEEN): sun flecks inside the shade on the road at 15,120 and 21,010, as in the 2023 frame at 437.9 s.
  Whether the game honours a `Texture` shadow caster with this cut-out is not proven offline.
- **Crown cards:** some large flat planes still show close in (15,120, upper right).
- **Hedge clumps:** leaf cards jut edge-on out of the banks (15,120 L, 21,010 L). That is the hedge and bank
  dressing (`bank_face_clumps 91,713`), not the trees. 0.23.0's Manx-by-class pass may change it.

### 2.3 Mountain spectators, walls, strips and moor

| Item | 0.22.0 | Film (2023) | Verdict |
| --- | --- | --- | --- |
| Bungalow groups | seated and standing groups, mostly along the crest | seated groups spread over a gentle field, fence to cars (1025.0 s) | better; still on the skyline |
| Car line | one level line, about 10-15 vehicles | about 10-15 cars and vans in a line on the top | right in kind; boxy models |
| Tape | red-and-white tape on posts | posts and wire, no tape | **wrong**, carried from 0.21.0 |
| Verandah wall | dry-stone retaining wall at 0.75 m, right | the same (990.4 s) | right |
| Gravel strips | four strips, 2.0 m, pale | grey chippings about 1-1.5 m, road-grey | place right; width and brightness off |
| Moor | warm tan; yellow gone | olive green and brown | closer; hue still warm |

### 2.4 Build provenance (done)

See summary 5. One gap: the version string is a short hash, with no build date. A date would help when two builds a
day go to ModDev.

## 3. Reliability

- **Build:** one pass. `git_dirty false`. The surface check ran at the start.
- **Export:** 14,702 meshes (pipeline 14,676 plus gates, lights and LOD pairs), PBR 15 files and 127 maps, exit 0.
- **Crowds:**
  - 0 floating;
  - 4 people in front of an edge and 7 with no edge within 4 m;
  - marshals 1 in front;
  - 148 film-seen tries still hidden where no support fits.
- **Tools:**
  - the film check does not test crowds at all. A per-run "people against film class" check would have caught
    summary 1 before the build;
  - the classifier fix for the dapple hulls is in (`1cd94b9`).

## 4. Performance (COMPUTED from the backup; the game unmeasured)

| Measure | 0.21.0 | 0.22.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,213,653 tris / 873 objects | 1,242,507 / 876 | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | — | 1.01 M / 1.12 M / 1.19 M | — |
| Lap meshes / triangles | 14,338 / 14.50 M | 14,676 / 15.34 M | — |
| `Trees` (drawn to 2,200 m at every detail level) | 1.68 M | 2.31 M | — |
| Shadow-only hulls (TreeShadow + TreeDapple, 500 m) | 0.59 M | 0.81 M; within reach 18 k median, 70 k worst | — |
| Textures | 1,884 MB, 516 DDS | 1,882 MB, 519 DDS (+`shadow_dapple`, `verge_stone`) | 3 GB per view |
| People | 22,746 | 24,655 (2,170 on supports) | — |

fps risk, ranked (ESTIMATED):
1. alpha overdraw: the moor cards and tufts on the Mountain, the hedge clumps and crown cards in the tree tunnels
   (Glen Helen, 15 km);
2. crowd cards at the big spots;
3. alpha-tested dapple casters in every shadow cascade, at all settings.

Each is cheap per object; together they are unmeasured.

## 5. review-v0.21.0 plan: what moved

| # | Item | State |
| --- | --- | --- |
| 1 | fps and load | **Open**: tonight, TestBed records fps |
| 2 | Manx banks by class | **In 0.23.0** |
| 3 | Mountain Mile walls | **In 0.23.0** (W06 pad too) |
| 4 | Telegraph poles from the films | **In 0.23.0** (258 in place of 591) |
| 5 | IBL bisect, emissive fill | Fill 0.10 **in 0.23.0**; the IBL bisect is **open** |
| 6 | Texture right-sizing | **In 0.23.0** (-183 MB) |
| 7 | Film-check regressions | **In 0.23.0** |
| 8 | Marshal tabards | **In 0.23.0** |
| 9 | Governor's island and corner boards | **Open** (card) |
| 10 | WP10 left-overs and the Crosby white box | **Open**. Render 7,600 shows two white boxes behind the Crosby wall (ESTIMATED: vans or portaloos with no texture) |
| 11 | Road feel | Waits on the drive |

Findings of 0.21.0 that 0.22.0 itself addressed:
- the Bungalow crowd wall and stacked campers (mostly);
- the Verandah wall;
- the yellow moor (partly);
- the crown planes and flat trunks near the road (mostly);
- provenance and the surface check.

Not addressed: the Bungalow tape.

## 6. What to watch for in tonight's drive (0.23.0, or 0.22.0 if it stays)

1. **fps by km, at Full then High**, and once with shadows on Low. Floor: about 100-110 fps on the test PC for 60 on
   the 3080s. Watch Glen Helen (15 km), Kirk Michael, Sulby, the Bungalow, Creg.
2. **Load, cold and warm.**
3. **Crowds behind hedges:** Crosby (7.6 km L), Cronk-y-Voddy (17.2-17.4 km L), Sulby (32.0-32.2 km L). Do heads over
   the hedge in a standing line, or bare plinths and decks, look built?
4. **Dapple on the road** in the tunnels: does it show in the game, and does it shimmer at speed?
5. **The Bungalow:** the tape, crowd on the skyline, the gravel strip's brightness.
6. **The moor hue** against memory: olive, or tan?

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a pass/fail 60+ fps on the
Sim Centre's RTX 3080 rigs. The table ranks what is still missing or wrong by how far it holds the course back. The
last column says what 0.23.0 does about it.

| Rank | Area | Missing or wrong | Evidence | 0.23.0 |
| --- | --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No fps since v12; 15.3 M triangles, 1.9 GB, 24.7 k people, alpha moor, hedges and crowns, dapple casters at all settings | 4 | no; tonight |
| 2 | **Shader state** | Scenery IBL off; whites lean on an emissive fill; foliage and pads lit flat | review-v0.21.0 1.4, 2.5 | fill 0.10 only |
| 3 | **Crowds by rule, not film** | Lowland supports carry spot density, about 2.8 times the film's heads; seated verge groups become standing lines behind hedges; timber decks in the country | 1.1, 2.1 | no |
| 4 | **The Mountain's look** | Moor warm tan, not olive; Bungalow crowd on the skyline; tape; gravel strip too bright and wide; boxy cars | 1.2, 1.6, 1.8 | walls only |
| 5 | **Hedge form** | Manx banks over-applied (0.21.0); edge-on leaf cards out of banks | review-v0.21.0 1.1; 2.2 | Manx by class, yes |
| 6 | **Trees, close** | Some flat crown planes and limb cards near the road | 2.2 | no |
| 7 | **Far land** | Faceted dark-green prism hedges and woods at 200-600 m (renders 21,010 R and 7,600 L) | SEEN renders | no |
| 8 | **Local film disagreements** | 21 runs over 30 m; buildings flat at 92.1 % since v0.18 (60 missing); Governor's island | film check | 3 regressions, yes |
| 9 | **Road feel unverified** | Ballaugh -2.72 g; car-run bumps unused | 3 | no |
| 10 | **Light and sky** | Mist, fog and dusk untested with the new dapple and fill | — | no |
| 11 | **Pits, AI, package** | `.aiw` speeds, `.rfcmp`, ModMgr install | findings | no |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.
- **Not repeated here** (0.23.0 does them): Manx banks by class, the Mountain Mile walls and W06 pad, the texture
  trims, the pole audit, white fill 0.10, the regressions at 10,900 L, Ginger Hall and Parliament Square, and the
  marshal tabards.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris, tonight | **fps and load** | TestBed lap at Full and High, and one at shadows Low; note cold and warm load | A findings run section with fps by km and load times | S | none |
| 2 | Main session | **Crowd supports by the film** | (a) Apply `film_class_cap` lap-wide wherever a film covers the side, supports included (few 2, group 5, crowd 12 per 10 m). (b) `@verge` people with setback ≤ 2 m sit on the verge in front of the edge where there is 0.8 m or more of verge, seated at the Mountain's share; no support. (c) Staging only where the film's place is wall, garden, pavement or grandstand, and in runs of at most 15 m. (d) Banks: taper the ends to the ground over 2 m, and grass the back slope | Per run, people on supports ≤ 1.5 × film heads; renders 7,600, 17,250 and 32,080 against 166.0 s, 366.2 s and 643.8 s show seated verge groups, no deck at Crosby, no plinth ends | S-M | none (fewer cards) |
| 3 | Main session | **Bungalow finish** | Drop the red-and-white tape where the film shows bare posts (Mountain spots: `spot_fence` open line off, or a per-spot `race_barrier_tape` exclusion); check the ground profile behind 49.3-49.6 km R against the film and the DEM, and spread groups over the field (`depth_m` up to 20 m on level ground) so few stand on the skyline; gravel strip 1.2 m wide and road-grey | Render 49,490 against 1025.0 s: no tape, groups against grass, strip within about 10 levels of the road | S | none |
| 4 | Main session, after item 1 | **Scenery IBL bisect** | As review-v0.20.0 item 4. If IBL lands, set `white_paint.fill` to 0 | Loads without `onFatalError 11`; a shaded Kirk Michael front at 0.8-1.1 of the sunlit road | M | low |
| 5 | Main session | **Shadow knobs for the dapple** | `TreeDapple` groups 15 → 14 (off at Low), so a player can shed it; keep `TreeShadow` at 15 | `.scn` shows the new groups; the Low-shadow fps run in item 1 sees no tree flecks | S | lowers it |
| 6 | Main session, after tonight's captures | **Moor hue, second pass** | Measure the in-game moor against the 2023 film at 47,750 and 49,490 from the captures, not the offline grade; move `moor_olive` toward G ≥ R | In-game capture: R/G of the near bank within 5 % of the film's | S | none |
| 7 | Main session | **A crowd check in the film check** | Per side per 50 m: people drawn against the film's class (none, few, group, crowd) and place (in front, behind); list runs over 2 × the cap | Run on 0.22.0 flags the summary 1 runs; added to `history.csv` | S | none |
| 8 | Main session | **Near leftovers: crown planes, limb cards, hedge clumps** | Within 15 m of the road: no single crown or limb card larger than 2 m; bank face clumps turned at least 30° off edge-on to the rider | Renders 15,120 and 32,080 with no flat planes in the near third | S | none |
| 9 | Main session | **Far hedges and woods** | Soften the prism look at 200-600 m: card tops or a noise edge, darker sides | Renders 7,600 and 21,010 without faceted prisms | M | low |
| 10 | Main session, card to Chris | **Governor's island and corner boards** | Carried from review-v0.20.0 item 8 | As there | S | none |
| 11 | Main session | **WP10 left-overs and the Crosby white boxes** | Carried; texture or drop the two white boxes behind the wall at about 7,640 L | Render 7,600 | S | none |
| 12 | Main session, after the drive | **Road feel** | Carried, if Chris flags Ballaugh or the Ginger Hall bumps | Chris's notes | S-M | none |

**Order.** Item 1 decides every cost. Items 2 and 3 are the clearest film disagreements this build added or left, and
both lower the card count. Item 5 is free and gives the rigs a lever. Item 4 is still the largest look lever. Items 6
and 7 need tonight's captures or are tooling that stops the next over-count. Add no new alpha or crowd content until
the fps table exists.
