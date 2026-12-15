# Framework review, 15 December 2026

Review of how the project is run and written down (CLAUDE.md, README, `docs/`, layout, tracking), by a Fable
sub-agent on branch `worktree-agent-ad22f9f10d3b2ff67`. Docs only: no pipeline, config, data or generated file was
changed, and nothing was built, exported or run in the game. `python -m pytest -q tests`: 267 passed, 2 skipped.

Why now: Chris drove his first full lap of 0.35.1 and set a new priority (real-world data to get the course right,
then the immediate trackside), turned race-day life off, and will start new sessions more often. Until today the
project ran as one very long session, and its memory lived in that session.

## 1. What I found

| # | Finding | Evidence |
| --- | --- | --- |
| 1 | **The handoff was a log, not a to-do list.** 730 lines, 22 sections, 17 of them marked "superseded" or "history", back to the cloud handover of 8 Dec. Its title still read "between the cloud build and the Windows test". A new session had to read all of it to find the state | `docs/history/handoff-log-to-20261215.md` (the old file, word for word) |
| 2 | **Durable knowledge was buried in that log:** the only copy of the build command chain, the export checklist, the hazards (survey merge, hand-set rows, audio device) | Same file, "Rebuild `build/lap` from a clean checkout", "Tonight's export" |
| 3 | **No statement of the current priority anywhere.** CLAUDE.md had the goal and the rules but not what to work on; the personal memory still said the look pass was top priority | CLAUDE.md before this review; memory note "Look pass first" |
| 4 | **Stale or conflicting rules.** `docs/knowledge.md` (the page sessions are told to read before modelling) still gave a 1 GB texture budget, load time as pass/fail, "every build gets a Fable 5.2 review", yellow barriers replaced twice, a 2025 reference year, and listed the race start as an open problem (fixed 10 Dec) | `git show ec84472:docs/knowledge.md` |
| 5 | **Source rules contradicted practice.** `docs/data-sources.md` and `docs/photo-sources.md` said Mapillary "yes as reference" (Chris: no Mapillary) and Street View "don't use, even to check" (Chris has sent Street View screenshots since 13 Dec, used as reference) | Those two files; `docs/direction-sign-audit.md` lines 105-127 |
| 6 | **CLAUDE.md pointed at a list that no longer exists as described:** "the last section of windows-findings is the standing list of generator work". That section holds dated paint reasons and a list from Runs 5 to 7 | `docs/windows-findings.md`, "For the Python pipeline" |
| 7 | **Per-build CHANGES files are not in git.** `out/` is ignored, so what each build changed and what to check lives only on the gaming PC's small drive (one file, 0.23.0, was tracked) | `.gitignore`; `git ls-files out` |
| 8 | **No index of docs.** 51 docs in `docs/`, 26 landmark pages, 49 files in `docs/reviews/`. `knowledge.md` was meant as the index but named branches that were merged on 8 Dec | Listing of `docs/` |
| 9 | **README described v1** ("no AI line or game meshes yet", "plain-coloured blocks, no textures") | `git show ec84472:README.md` |
| 10 | **The road's "feel" rests on estimates.** Camber: a 2.5 % crown plus 12 guessed adverse rows, and the generator cannot bank a bend. Bumps: all estimated; 21 measured bumps sit unread since 13 Dec. Width: seven film-majority stretches. Three proposals from the 13 Dec car runs still wait | `docs/real-world-data-plan.md` section 1; `docs/car-run-20261213.md` section 4 |
| 11 | **A likely best source was one unexplored line in a register:** the Government's mobile-mapping survey of the whole TT course | `docs/photo-sources.md` line 29; plan source 2b |
| 12 | The big "how it works" docs carry history inside them (`scenery.md` 1,861 lines, `performance.md` with v12 and v13 sections and a 1 GB paragraph beside the 3 GB one) | Those files |

What is in good shape and was left alone: the rules themselves (clear, dated, attributed to Chris); the
SEEN/ESTIMATED habit; one review per build with a north-star delta; the film docs; the per-topic docs' content;
the code layout (`pipeline/`, `tools/`, `windows/`, `config/`, `data/`, `tests/`), which is flat but consistent.

## 2. What I changed, and why

| Change | Why |
| --- | --- |
| **`CLAUDE.md` rewritten** (171 lines): session start, goal, **priority**, how the work is run, a table of what each tracking file holds, rules for the model, versions, the build cycle (build, back up, review, stop), housekeeping (unchanged), where things are | Standing rules only, each said once. Every standing decision in the brief is kept. Added: the priority; "rewrite the handoff, do not append"; tests before merge and build; private-files list; `reference-files/` rule; the modern-look, auto-next-item, overnight-default and Steam-prompt rules that were only in personal memory |
| **`docs/handoff.md` is now 85 lines:** State, Next (ordered), Waiting on Chris, Cards waiting, Hazards, Housekeeping | Fast cold start. The old file is `docs/history/handoff-log-to-20261215.md`, unchanged apart from a header |
| **`docs/real-world-data-plan.md`** (new) | The plan for the new priority: section 3 below |
| **`docs/README.md`** (new): every doc with one line, marked living or record | The index asked for |
| **`docs/knowledge.md` rewritten** as "sources of truth by topic": data file, doc, generator per topic, checked against the repo; facts easy to get wrong; lessons | It was the stale page sessions are told to read first |
| **`docs/decisions.md`** (new): Chris's standing decisions, dated, with what each replaced | They were spread over CLAUDE.md, knowledge.md, cloud-knowledge.md, the handoff and personal memory, and several had been superseded without a trace |
| **`docs/changelog.md`** (new): one row per build, v4 to 0.36.0 | The build history was only readable from the handoff log |
| **`docs/build.md`** (new): chain, checks, backup, export | Moved out of the handoff. Flags checked against the code; **order and timings not re-run** (noted at its top) |
| **`docs/changes/`** (new; holds 0.23.0, moved from `out/logs/`) and a rule to copy each build's CHANGES there | Finding 7 |
| `docs/data-sources.md`, `docs/photo-sources.md`: dated update notes; Mapillary rows corrected; Street View practice recorded | Finding 5 |
| `docs/windows-findings.md`: new title, a "how to use" header with a contents list, the old pipeline list marked historical | Finding 6. Body untouched (append-only record) |
| `docs/crowds.md`: "off by default" note. `docs/fps-run.md`: latest result. `docs/windows-steps.md` moved to `docs/history/` | Stale openings |
| `README.md` rewritten for 0.35.1, with a "where to look" table and the layout | Finding 9 |

Not changed, on purpose: no doc was renamed that config or code comments point to; the long per-topic docs were
not pruned (finding 12): do that area by area when each is next worked on, moving superseded sections to
`docs/history/`.

## 3. The real-world-data plan

In full: **`docs/real-world-data-plan.md`**. In short:

- The road line is good (inside phone-GNSS noise), heights are fair, and **camber, bumps and most widths are
  estimated**. The ground beside the road comes from a 30 m grid that cannot hold a bank. That is where data pays.
- **Step A (this week, no new data):** Chris's list of the wrong places from the 0.35.1 lap, taken from the
  game-against-film sheets; a "geometry evidence map" reported with every build; the unread measured bumps and
  leads from 13 Dec; widths and bank heights from the 2022 road-car film.
- **Step B (Chris records):** full laps both ways with the phone logger and a camera; a few tape widths.
- **Step C (Chris asks):** one letter to the Government's mapping team for a 200 m corridor of the 2013 LiDAR
  (0.5 to 2 m terrain and surface models), the large-scale mapping, and the mobile-mapping survey of the course.
  An RTK receiver is the fallback that needs no one's permission.
- **Step D (generator work when data arrives):** a per-station crossfall table so bends can be banked, a width
  table, height corrections, a LiDAR ingest. Described, not coded.
- Then part 2: edge offsets and heights, bank shapes, kerbs, roadside buildings.

Verified and assumed are marked per source in the plan. The main assumptions: the LiDAR and the mobile-mapping
survey are known from search summaries and trade or vendor pages (the gov.im mapping pages refused an automated
read); prices and licence terms are unknown; that RTK corrections reach the island was not checked.

## 4. Decisions for Chris

For the main session to put on question cards. Recommended option first.

1. **Build 0.36.0 now, or hold it?**
   - **Build it as staged (recommended):** the work is done and tested, it carries race-day life off and the
     fill-rate switches for the 13-14 km dip, and it is trackside work that does not depend on new geometry.
   - Hold it until the first geometry data is in, and fold both into one build.
2. **Ask the Government's mapping team about the LiDAR, the large-scale mapping and the mobile-mapping survey?**
   (This reopens "no paid LiDAR", 10 Dec.)
   - **Send the enquiry for a course corridor and decide when the price is known (recommended).** Asking is free;
     nothing else gives camber, edges and banks for the whole lap.
   - Keep "no paid LiDAR": free data and Chris's own recordings only.
3. **RTK receiver for the car?**
   - **Phone laps first; decide on RTK when the mapping team has answered (recommended).** If the survey data
     comes, RTK adds little.
   - Buy or borrow a u-blox F9P kit now (about GBP 200-300, estimated) and record camber and crests directly.
4. **Trace road edges into OpenStreetMap?**
   - **Junctions and the places on Chris's list only (recommended):** a few evenings, legal, and it fixes the
     junction shapes that were called wrong (Quarterbridge, Braddan, Governor's).
   - Not now. / The whole lap.
5. **Street View screenshots.** The 6 Dec source register said never to use Street View; since 13 Dec Chris's own
   screenshots have been used as reference for single places.
   - **Keep the practice as it is (recommended):** his screenshots, reference only, never committed, nothing
     traced or copied, the source noted in the data. Prefer his own photo where he can take one.
   - Stop using them; rely on films and his own photos.
6. **This framework.**
   - **Adopt it as merged (recommended),** including the two new habits: copy each build's CHANGES into
     `docs/changes/`, and add the changelog row.
   - Adopt with changes he names.

Not a decision, but needed from him first: **the list of places that look or feel wrong** (handoff item 1).

## 5. Personal memory notes: retire or change

The main session edits these (they are outside the repo).

| Note | Action |
| --- | --- |
| Look pass first (11 Dec) | **Retire.** Superseded by the real-world-data priority |
| Everything on (14 Dec) | **Change:** add "except race-day life, off by default since 15 Dec" |
| Auto next item | **Change:** "after each build and its Opus review, start the next item in the handoff's Next list"; it said "Fable review" |
| Versioning | **Change:** drop "next normal build 0.18.0" (next is 0.36.0; the handoff says so) |
| Sign screenshots reminder | **Change:** 7 unread direction signs and the 34,938 m speed limit (it said 11, planned 15 Dec) |
| Overnight: keep going | **Change:** add "queue the cards under Cards waiting in docs/handoff.md" |
| TT Windows owns project | **Change:** "read CLAUDE.md, docs/handoff.md, then docs/knowledge.md" |
| When to build | Keep. Now also in CLAUDE.md ("worth a review") |
| Course goal; films primary; modern look; Fable budget; fps target; branding; imagery sources; decision cards; export only on Chris's word; hoarding logos; unattended tests | Keep. All are now also in CLAUDE.md or `docs/decisions.md`, so the repo no longer depends on them |
| **Add:** | "Priority from 15 Dec: real-world data to get the course right, then the trackside; race-day life off (docs/real-world-data-plan.md)" and "docs/handoff.md is rewritten, not appended; history goes to docs/history" |

## 6. Follow-ups that need code or config (not done here)

1. `tools/geometry_evidence.py` and its figures in each build's CHANGES (plan A2).
2. A per-station crossfall table and banking in `pipeline/build_track.py`, behind a switch (plan D).
3. A reader for `data/measured_bumps_20261213.csv` against the events (car-run proposal 3).
4. Remove the `mapillary` source from `pipeline/fetch_photos.py`.
5. Logger: heights with decimals, L5, the Mark button (`android-logger/`).
6. Back-fill `docs/changes/` from `out/logs/CHANGES_*.md` on the gaming PC (check each for nothing private first).
7. A generated switch register (every switch in `config/`, its default and what `false` restores): the
   "each behind its own switch" rule has no single list, and Chris is about to dial switches back after the fps runs.
8. `docs/build.md`: confirm order and timings at the 0.36.0 build and delete its status note.
9. Prune `scenery.md`, `performance.md` and `textures.md` to "how it works now" when each area is next touched.

## 7. What I could not do or check

- The gov.im mapping pages rejected automated reading, so the LiDAR and mapping products, prices and terms are
  from search summaries, not from the pages.
- I worked in an isolated worktree: I did not see `staging-0.36`, the main checkout's `out/` (captures, CHANGES,
  backups) or `work/`. The state in the handoff is from the brief and the old handoff.
- Chris's list of wrong places does not exist in writing yet, so the plan cannot name them.
- The build chain in `docs/build.md` was checked against the scripts' arguments, not run.
- Some changelog cells ("?" and blanks) are not stated in the handoff log.

## 8. Notes for the merge

- `staging-0.36` may also have edited `docs/handoff.md`. Keep the new short file; put anything unique from the
  staging version under "State" or "Hazards", or append it to the history log.
- `out/logs/CHANGES_v0.23.0.md` moved to `docs/changes/`. The other files in the main checkout's `out/logs` are
  untracked and are not touched.
- The 295 tests on `staging-0.36` are unaffected: this branch changes no code.
