# Docs index

Every doc, with one line on what it is for. Add a line when a doc is added, moved or retired.
**Living** = kept current. **Record** = written once for a build or a date; true for then, not maintained.

## Start here

| Doc | For |
| --- | --- |
| `../CLAUDE.md` | Standing rules. Read first, every session |
| `handoff.md` | **Living.** Current state, cards waiting, hazards. Read second |
| `tasks/` | **Living.** The only list of open work, one file per task. `tasks/README.md`: statuses, lanes, acceptance. Board: `python tools/tasks.py` |
| `sections.md` | **Generated.** Where each of the 12 sections of the lap stands (`tools/section_report.py`) |
| `real-world-data-plan.md` | **Living.** The current priority: what real-world data exists or can be had, what each gives, the order of work |
| `enquiry-mapping-2026-12.md` | **Draft.** The letter Chris sends the Government mapping team (LiDAR, mapping, aerial photos, TT mobile-mapping survey) |
| `knowledge.md` | **Living.** Sources of truth by topic (data file, doc, generator), easy-to-get-wrong facts, lessons |
| `decisions.md` | **Living.** Chris's standing decisions, dated, with what each replaced |
| `changelog.md` | **Living.** One row per build: date, exported, driven, figures, review |
| `build.md` | **Living.** Build commands, checks, backup, export and install |
| `windows-findings.md` | **Living, append only.** One section per run in the game, and the reason for each change to road paint, surface or line. 1,500 lines: use its contents list |

## How each part of the track works (living; one per generator area)

| Doc | For |
| --- | --- |
| `scenery.md` | The scenery layer: buildings, walls, hedges, banks, trees, junctions, villages, far distance. The longest doc: search it by heading |
| `pavements.md` | **Living.** T-011: the ground strip between the road edge and the wall or hedge (pavement, verge, none) from the films: diagnosis, survey, rule, coverage |
| `verges.md` | **Living.** T-012: the growth at the feet of hedges, banks and walls from the June films (survey, no umbellifers in race fortnight), fern banks at Glen Helen and the Nook, the ragged sward at 57,000; part 2: the grass skirt at the kerb and the band; switches, proofs, cost, what is left |
| `junction-layouts.md` | Junctions drawn from a plan (arms, kerbs, level, signals, markings): how, the switch, the method for the next junction. Per junction: `junctions/<name>.md` (Ballacraine, Quarterbridge, Braddan, Signpost, Cronk-ny-Mona, Creg-ny-Baa Back Road, Parliament Square, Governor's Bridge roundabout `junctions/governors-roundabout.md`, the Bungalow `junctions/bungalow.md`); race barriers at the six mouths against the 2023 film: `junctions/race-barriers-t056.md`; Bray Hill's side roads 540-810 m (where the mouths are, their corners, garden walls stopping at them, T-099): `junctions/bray-hill-side-roads.md` |
| `stone-walls.md` | Stone walls: the nine kinds of top the films show, where each is, how they are drawn, the switch |
| `fences.md` | Timber fences beside the road: close-board, post-and-rail; T-122's grey and stained boards, Ballaugh's and 33,260 R's shapes, grey rails, Bishopscourt's post box, with costs and readings |
| `mountain-edge.md` | The Mountain's marker posts and wire fences (T-084): the film counts per run, the rows and the one-fence rule behind their switches, `tools/marker_posts.py` and `tools/fence_runs.py` with before and after counts |
| `piers-and-gates.md` | Gate piers and gates at openings (T-083): the rules that stand them, the film evidence for each kind of gate, the switches, `tools/lone_piers.py` and its before and after counts; T-090, walls at the pavement cut by mapped service-way mouths |
| `trees.md` | Roadside trees: the eight kinds the films show by run and side (`data/tree_kinds.csv`), how each is drawn, tree form v3, undergrowth, thinning, the switches, measured fill |
| `hedges.md` | Hedges and shrubbery (T-014, T-058, T-063, T-091): the faults at ten places beside the films, billowing tops, deeper lumps, square clipped ends, the face lit in masses; round 2 grouped growth and tall hedges; round 3 bushes on the face, soft foot, growth through the top; round 4 (first part) leaves kept off the edge line, the bank seam; round 4 fifth part bushes with their own shape (the study, proofs, cost); round 4 sixth part the lower face without panels (causes measured, proofs, cost); switches, measured fill, what is left |
| `corner-planting.md` | T-102: the clipped-shrub primitive that replaced the six-sided gem lap-wide (2,895 pieces), Governor's hairpin nose (the lone hedge remnant cleared, the blue padded block beside the pillar), Cronk-ny-Mona's clipped conifers; switch, audit, cost, what only the lap shows |
| `focus-areas.md` | The elements of the model, ranked from the centre line outwards, to take one per session: how to ask, where to start |
| `textures.md` | Materials, texture sets, anti-tiling, CC0 sources |
| `photo-textures.md` | T-113: CC0 photo textures off the road (kerbs, footways, walls, woodland floor); T-114: the Mountain's moor ground, cut banks and plant cards; T-115: window glass, door leaves and slate size from photographs; audits and switches |
| `pbr-materials.md` | What the game's IBL shaders expect and what we write |
| `performance.md` | Budgets, the rigs, fps measurement, draw distances, level-of-detail, load time, collision |
| `track-settings.md` | Real Road, sun and weather, AI, pits, sessions, cameras: what can be tuned and where |
| `crossfall.md` | Crossfall and banking: `data/crossfall.csv`, its sources, the gates each channel must pass, results, how to add a run |
| `road-paint.md` | Road markings: sources, rules, switches |
| `road-age.md` | Road wear, patches, covers, rubber |
| `signs.md` | Road signs and the course's boards |
| `road-signs-t075.md` | Speed-limit pairs level and paired (table of every speed sign), UK bend glyphs, the Mountain's race-period signs covered (T-075); the last eight singles checked against the films (T-095) |
| `corner-boards.md` | The orange TT corner-name boards |
| `dressing.md` | Poles, lamps, gates, marshal posts and other furniture |
| `crowds.md` | Race-day crowds and life. **Off by default since 15 Dec 2026**; kept for when it returns |
| `sound.md` | Trackside sound: reverb, ambient loops |
| `far-view.md` | What lies beyond the roadside: hills, haze, far woods; T-138: June field colours and the far mapped walls |
| `pace-notes.md` | Corner facts from published guides, and their source codes |
| `landmarks/` | One page per landmark (34): what the films and photos show, what is built (T-086 added `ramsey-filling-station.md` and `ramsey-grammar-school.md`, and a round 2 to `the-crosby.md`; T-044 added `st-ninians-school.md`; T-047 added `milntown.md`, the estate entrance and its corner; T-103 added `sulby-crossroads.md`, the Methodist church, the corner house and the shop corner; T-111 added `k-tree.md`, the K tree at 35,778 L and the Conker Fields; T-112 added `bishopscourt.md`, the bishops' palace, its chapel, lawn and the glen gate piers at 25,200-25,370; T-117 added `bray-hill-filling-station.md`, the EVF canopy, totem, shop and forecourt at 395-425 R); `fronts-at-pavement-t100.md` (T-100): six cells where a film puts a building at the pavement, two fixed by hand rows |
| `point-to-point.md` | Building any logged road as a point-to-point track |

## Sources and surveys

| Doc | For |
| --- | --- |
| `data-sources.md` | Every data source, its licence and whether we use it (updated 15 Dec) |
| `photo-sources.md` | Open photo libraries and the indexer (no Mapillary); the reference pack of 17 Dec 2026 |
| `film-survey.md` | **Living.** How the films are surveyed every 10 m per side, and how film time becomes a station |
| `paint-survey.md` | How the road paint was surveyed continuously from the 2023 film |
| `film-placement-audit.md` | How far each film's time-to-station placement is off round the lap (T-108 step 1, 19 Dec): 191 map check points, offsets by stretch for the 2023 onboard, the 2022 car film and Harrison 2025, 68 PROPOSED anchors (not applied), the survey rows that would move; `data/film_placement_audit.csv` |
| `film-anchor-second-reading.md` | Blind second reading of the placement audit's 68 proposed anchors (T-108, 19 Dec): 51 supported by two readings (26 for the 2023 onboard, 23 car, 2 Harrison), the convention per film (2023: bike level, no lead; car: frame exit, lead 8-18 m), retirements, the 13 conflicts, what stays unsettled (Glencrutchery Road); `data/film_anchor_second_reading.csv` |
| `film-anchors-applied.md` | The second reading's anchors applied (T-108, 19 Dec): 50 applied, 10 retired, left out and why; rows moved per film, file and section; locked rows; the keyed entries moved with their rows (`tools/film_rekey.py`, ledger `data/film_rekey_t108.csv`); the audit's offsets before and after; section proofs; the way back (`data/film_anchors_before_t108.csv`); slices 2 and 3 (19 Dec: Glen Auldyn, Ballaugh, Hillberry Green; Ballacaley Road and the Bungalow, ledger passes 2-5) |
| `film-witnesses.md` | Which films witness which stretch and kind of thing (T-108 step 5, 19 Dec): the films held and their use, the gaps, two films fetched (a 360-degree open-road lap of April 2025 and a race-fortnight drive of the Mountain), proposed anchors |
| `film-glencrutchery-count.md` | Glencrutchery Road's side roads counted in three films (T-108, 19 Dec): the 2023 film's checked anchor 1258.9 s = 60,358 is one junction early (a hedge recess read as Hillberry Green); seven anchors PROPOSED for 60,039-60,600 |
| `film-lap360-2025.md` | The April 2025 360-degree open-road lap (T-108, 19 Dec): views and the slit-scan method, 197 anchors from map points (`data/film_alignment_lap360_2025.csv`), the ground strip of both sides every 10 m (`data/ground_strip_lap360_2025.csv`, 556 rows; the map's footways right on seven of T-107's eight runs), the Mountain's centre line, posts and edges (`data/mountain_lap360_2025.csv`); 400 m in Ramsey not filmed |
| `film-mountain2025-hickman2023.md` | Two new films read (T-108, 19 Dec): the race-week 2025 Mountain drive (34 anchors, 218 dressing rows in `data/race_dressing_mountain2025.csv`; Guthrie's white tops are coping, the Gooseneck's black row is bales, sentry boxes, marker posts against `mountain-edge.md`) and Hickman's 2023 lap judged as a third witness (15 proposed anchors) |
| `kerb-form.md` | Are the black-and-white kerbs raised? (T-109 step 1, 19 Dec): 94 runs read in three films, 13.5 of 14.6 km on raised kerbstones painted face and top, heights and block lengths, the 629 m with no kerb paint, the build recommendation; `data/kerb_form_survey.csv` |
| `race-dressing.md` | Race-week dressing as built (T-105, 19 Dec, slices 1 and 2): the switches and what false restores, the four mouths, the 2025 Mountain drive as second witness, the matte bale material, the section-build proofs, what is left |
| `race-dressing-audit.md` | Race-week circuit dressing in the two race films against the model (T-105, 19 Dec): inventory by kind (rows, drawn, switch, model quality), 471 film finds, the missing pieces ranked, what was read frame by frame; `data/race_dressing_audit.csv` |
| `walls-on-pad-triage.md` | Triage of the 107 rows of the edges-on-side-road-tarmac check on 0.40.4 (T-096, 19 Dec): 25 places that block a side road, 46 that only clip, by kind of fix and lane; how the check should print; `data/walls_on_pad_triage.csv` |
| `yellow-lines.md` | The yellow-line audit of 19 Dec (T-101): where they run against three films, the drawing faults with counts, the proposed rule changes, the six photos that would settle the doubts; `data/yellow_line_audit.csv` |
| `video-reference.md` | Record (cloud era): the first film log and its tools |
| `film-2023-2017.md` | Record: the 2023 360-degree lap and "Learn the Course" (2017) against the model |
| `film-2025-harrison.md` | Record: the 2025 Harrison onboard |
| `film-2016-higgins.md` | Record: the 2016 Higgins car lap (speeds, widths) |
| `subaru-film-analysis.md` | Record: the 2011 Subaru film against 0.19.2 |
| `film-2026-explained.md` | Record: "TT Explained: The Course" (2026), aerials |
| `film-2022-car.md` | Record: the 2022 slow road-car lap, method and what was merged in 0.35.0 |
| `film-2022-car-findings-1.md` to `-4.md` | Record: that film's findings by 15 km stretch |
| `capture-guide.md` | How Chris records a drive with the phone logger |
| `car-run-20261216.md` | **Chris's lap both ways, 16 Dec**: measured crests, dips, banking and bends now in the model; what to record next |
| `car-run-20261213.md` | Record: Chris's first car runs, 13 Dec, and the method |
| `flow-check.md` | Record: the model's speed profile against the films; the bend eases |

## Audits (records; their data files are in `data/`)

| Doc | For |
| --- | --- |
| `sign-audit.md` | Rule-made signs against the films |
| `direction-sign-audit.md` | Direction signs and name plates; the signs Chris still has to screenshot |
| `furniture-audit.md` | Lamp posts, gates, yellow items, pole padding |
| `pole-audit.md` | Telegraph and power poles |
| `model-makeovers.md` | Which models were crude, worst first (v16j), with later makeovers |
| `landmarks-top20-decisions.md` | Two lines: house brands stay on boards at the iconic corners (also in `decisions.md`) |
| `texture-budget-plan.md` | How the 3 GB texture budget was to be spent (13 Dec) |
| `capture-review-0.19.2.md`, `.csv` | Chris's 13 Dec lap, capture by capture against the films |

## Testing in the game

| Doc | For |
| --- | --- |
| `fps-run.md` | **Living.** Chris's fps run: two laps, the report, how the verdict is made |
| `lighting-test.md` | The scenery IBL test plan (not yet run by Chris) |
| `game-video-2018-technique.md` | What the 2018 official game's lap video shows about drawing a roadside (technique only, nothing copied) and which task each lesson goes to |
| `offline-render.md` | The offline renderer: what it predicts of the game |
| `release.md` | Public releases: keeping private textures out |
| `windows-toolchain.md` | Record with corrections in the findings: the export stage as first designed |

## Reviews (`reviews/`)

| Doc | For |
| --- | --- |
| `review-vX.Y.Z.md`, `review-v14.md` to `review-v16w.md` | One review per build, each ending with the delta to the north star. The newest is the one to read; older ones are records |
| `qa-lap-v0.40.20.md`, `qa-lap-v0.40.21.md` | QA of the lap beside both films at 60 stations each (round 2 at eye 1.2 m): scores, repeated faults, the worst places, actions by lane |
| `qa-kerb-paint-v0.40.23.md` | Independent second reading of the kerb paint of T-135: every changed run of 40 m or more against three films, a list for Chris, proposed rows |
| `framework-review-2026-12-15.md` | Review of the project framework: what changed, decisions for Chris |
| `road-shape-v16s.md` | Record, still the best summary of the road's geometry: heights, camber, width, corners |
| `road-surface-v16s.md` | Record: the road surface against the films |
| `road-paint-review.md` | Record: road paint against the films (11 Dec) |
| `accuracy-s1.md` to `-s4.md` | Record: the 12 Dec accuracy pass by sector |
| `landmarks-top20.md` | Record: the 20 most iconic places against 0.23.0 |
| `rf2-capability-audit.md` | Record: what the game engine can do that we were not using (13 Dec) |
| `evaluation-20261213.md` | Record: evaluation of the build against the objective |
| `plan-review-look-pass.md` | Record: check of the look-pass plan (11 Dec) |
| `run-v16q-captures.md` | Record: Chris's v16q lap captures |
| `qa-buildings-v0.40.19.md` | QA (T-119): map buildings drawn by rule, checked against the films; actions for the objects lane |

## Per-build changes (`changes/`)

`CHANGES_vX.Y.Z.md`: what changed in a build and what to check in the game. In git from 0.36.0
(plus 0.23.0); older ones are on the gaming PC in `out/logs/` and in each backup.

## History (`history/`): not instructions

| Doc | For |
| --- | --- |
| `history/handoff-log-to-20261215.md` | The handoff as a running log, 8 to 15 Dec: build-by-build state, old test lists, the cloud handover, the race-start hypotheses |
| `history/windows-steps.md` | The original by-hand steps for the 5 km pilot (superseded) |
| `cloud-knowledge.md` | What the cloud sessions knew at the 8 Dec handover: decisions, method facts, failed attempts, what is estimated. Still worth reading once |
