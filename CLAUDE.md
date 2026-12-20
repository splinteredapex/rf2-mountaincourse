# Snaefell Mountain Course for rFactor 2: standing rules

This file holds the rules that do not change from day to day. The state of the work is in `docs/handoff.md`.

**Start of every session:** `/tt-start` (read `docs/handoff.md`, see the board with `python tools/tasks.py`, claim a task, make its
worktree). Before modelling or researching anything, look it up in `docs/knowledge.md` (sources of truth by topic) and
`docs/README.md` (index of every doc), so nothing is done twice. **End:** `/tt-finish`. **Where are we:** `/tt-status`.
Nothing that matters may live only in a conversation.

## Goal

The most realistic model of the TT Mountain Course ever made, for The Sim Centre (Union Mills).
Chris (SplinteredApex) owns the project and drives every build.

- **Frame rate is pass/fail, as important as looks.** The Sim Centre rigs are RTX 3080 (10 GB) driving three
  projectors at 120 Hz, 5760 x 1080 combined. A steady 60 fps is pass/fail; 120 fps is the aim (Chris, 15 Dec 2026).
- **Load time is not critical** (Chris, 13 Dec 2026: the owner loads the track before customers arrive; even
  5 minutes is acceptable). Measure it, take cheap wins, never trade looks or frame rate for it.
- **Budgets per 180-degree view** (`docs/performance.md`): 1.5 M triangles, 1,200 objects, 3 GB of textures.
  Check fps after each big texture increase.

## Priority (Chris, 17 Dec 2026, after his lap of 0.36.0)

The road "felt very good": leave its line, heights and camber alone unless a task says otherwise. Now, in this order:

1. **Real-life junctions that feel like junctions**, not race-track corners: layout, arms, markings, surroundings (T-009).
2. **Trackside foliage**: trees, then hedges and shrubs, done as the stone walls were (T-015, T-014).
3. **Distant views from the Mountain**, critical for immersion (T-029). The exception to "centre line outwards" below.
4. The rest of his list, by priority in the register. Further road data as it arrives: `docs/real-world-data-plan.md`.
5. **Race-week circuit dressing is drawn wherever the films confirm it** (Chris, 19 Dec 2026): barriers, marshals' huts,
   tyre walls, bales and the like (not an exhaustive list), "wherever we're confident they exist". What stays **off by
   default** and gets no work until Chris asks is race-day life: crowds, campsites, parked cars "etc." (15 Dec: "not
   adding any immersion due to their low quality"). Marshal figures, flags, bunting and sheep stay off until he says.

**From the centre line outwards** (Chris, 16 Dec 2026): work, quality, realism and level of detail are ranked by distance
from the road's centre line. The inner job comes first; when frame rate is short, detail goes from the outside in.
The elements, ring by ring: `docs/focus-areas.md`.

Work that serves none of these waits, unless Chris asks for it or it fixes a failure (load, fps, a broken build).

## How the work is run

- **One coordinator and up to three element sessions** (Chris, 19 Dec 2026; two from 17 Dec), all on his gaming PC. The third
  is taken only in a lane nobody is writing in; back to two if a lap build fails or slows. The **coordinator** owns the
  register, priorities, merges, version, builds, exports, reviews and the handoff. An **element session** does one claimed task
  in its own worktree and branch, then hands it over. Research and QA sessions read anything and write only their own report
  or data file. With one session open, it is both.
- **Work is split by files, not by place.** Five lanes (`road`, `edge`, `far`, `objects`, `platform`), one writing session in each at most:
  `docs/tasks/README.md` has the files. In a shared config, edit only your own block. A change to the road line runs alone.
- **`docs/tasks/` is the only list of open work.** Built is not validated: only a measurement or Chris's drive makes a task
  `validated`. The 12 sections of the lap (`docs/sections.md`) are for scoring, test builds and his feedback.
- **One element per session** (Chris, 16 Dec 2026): when he names an element (stone walls, trees, junctions), do that one
  across the whole lap and finish it. List, order and method: `docs/focus-areas.md`.
- **Branch `grip-and-events`.** Only the coordinator merges into it. Sub-agents that write also work in their own
  worktrees. Push when done. Never merge a pull request. Worktrees are
  made and removed with `python tools/worktree.py`.
- **Decisions go to Chris on question cards** (Chris, 13 Dec 2026): every outstanding decision or approval is asked
  with AskUserQuestion, recommended option first. In this project that replaces the "For you" list of his global
  instructions. Things only he can do (drive a build, send a screenshot, record a run) are stated plainly in the reply.
  When he is away, take the safe recommended default, keep going, and list the card under "Cards waiting" in the handoff.
- **Tests:** `python -m pytest -q tests` must pass before every merge into `grip-and-events` and before every build.

## Keeping track

| File | Holds | Rule |
| --- | --- | --- |
| `docs/tasks/` | Every open task: objective, acceptance, status, owner, log | Through `tools/tasks.py`. The coordinator commits it. New finds and review plan items become tasks |
| `docs/handoff.md` | Current state, cards waiting, hazards | Under 100 lines. Rewrite it, do not append. The coordinator updates it and pushes after every merge, build and drive |
| `docs/sections.md` | Where each of the 12 sections stands | Generated: `python tools/section_report.py` after each film check and drive |
| `docs/changelog.md` | One row per build | Add the row when the build is backed up |
| `docs/changes/CHANGES_vX.Y.Z.md` | What changed in a build and what to check in the game | Copy `build/lap/CHANGES.md` here from 0.36.0 on (`out/` is not in git) |
| `docs/windows-findings.md` | One dated section per run in the game, and the reason for every change to road paint, surface or line | Append only |
| `docs/decisions.md` | Chris's standing decisions, dated, with what each replaced | Add a row when he decides something that outlives the build |
| `docs/reviews/` | One review per minor build | See "Review" |
| `docs/README.md` | Index of every doc | Add a line when a doc is added, moved or retired |

History goes to `docs/history/`, not into the handoff.

## Rules for the model

- **Tune only in `config/` and `data/`.** Never edit generated files (`.scn`, `.gdb`, `.aiw`, `.cam`, OBJ, textures)
  by hand; if one is wrong, fix the generator.
- **Mark SEEN and ESTIMATED** in the data's notes and in the docs: what was seen or measured (film, map, imagery,
  a recorded run) and what is a rule or a guess, with the source, so the next test knows what to check.
- **Measurement before driver notes, for the road itself** (Chris, 17 Dec 2026). Line, heights, crests, bumps, camber,
  width and surface come from measured data first (car runs, survey, map), then from film of cars. Rider and driver notes
  are mostly from motorcycles, and the rigs race four-wheeled cars of every speed: a note may say where to look, but it
  does not shape the road. Exception: the grip zones stay as they are. Where nothing is measured, build the plain road and list the place to be recorded.
- **Do not change the road paint, the road surface or the driving line without a reason written in
  `docs/windows-findings.md`.** The driver rates them highly. New real-world data is a reason; write down which.
- **The onboard films are the primary source for everything the rider sees beside the road** (Chris, 11 Dec 2026):
  edges (walls, hedges, sod banks, fences, barriers), openings (gates, drives, junctions), buildings and what they
  are, street furniture, and the side roads beyond each junction. Survey them continuously, per side, every 10 m
  along the road, across more than one film, into `data/`. The map and rules only fill what no film shows, and are
  marked estimated. A missing wall or hedge that regulars know is there breaks immersion.
- **A modern look the films agree on** (2016 to 2026), not pinned to one year (Chris, 11 Dec 2026).
- **Every build reports film coverage:** the share of each side of the lap whose edge comes from a film, from the
  map, or from a rule, and the bare runs over 100 m with no edge. Reviews check these against the films, not only
  against the data.
- **Switches:** every new realism feature ships **on**, behind its own switch in `config/`, with a comment saying
  what `false` restores (Chris, 14 Dec 2026). Stack many changes into one build; dial back after the fps run.
  Exception: race-day life (crowds, campsites, cars) stays **off**; race-week dressing the films confirm is on (see Priority).
- **Finding sources is the session's job** (Chris, 17 Dec 2026): fetch maps, photos and films itself, within the rules below.
  Ask Chris only for what it may not or cannot get.
- **Art and sources:** our own textures and models, or CC0 sources credited. No copied game or map art.
  Never read, copy or commit anything from `reference-files/`, and never unpack a `.mas` file.
  **No Mapillary** (Chris, 13 Dec 2026). Films, Chris's photos and the Street View screenshots he sends are reference
  for observation only: nothing from them is copied into the track or committed. Source rules: `docs/data-sources.md`.
- **Real branding along the course may be reproduced** (Chris, 13 Dec 2026, who has permission): pub names and
  signs, brewery names on pubs, shop and venue signs, the grandstand and tower branding. Reproduce it from photos
  as faithfully as the model allows and note the source.
- **Private, never committed:** partner logos and the boards and banners made from them (`private/`), film frames
  and survey work files (`work/`), rider recordings and Chris's car runs (`data/drives/`, `work/car_runs/`),
  `data/road_profile.csv`, renders and captures (`out/`). The hoarding art already in `assets/hoardings` may stay
  public (Chris, 11 Dec 2026); run `git checkout -- assets/hoardings` after a build, which rewrites those files.

## Versions (Chris, 13 Dec 2026)

Builds are numbered **major.minor.patch**, written `vX.Y.Z` in file names, tags and docs, and set in
`config/package.yaml` `version` before each build (it shows on the loading screen and in the credits).

- **Major:** a Sim Centre release, or a change that breaks setups or saved data. 0.x until the first release (1.0.0).
- **Minor:** a normal build with new or changed content.
- **Patch:** a fix-only rebuild of the same content.

The old numbering ran v12 to v16x; **v16x became 0.17.0**, so v16 = 0.16. Old names (review-v16w.md) stay as they are.

## The build cycle

Commands and run times: `docs/build.md`.

1. **Build** (the pipeline, into `build/lap`), then the film check. Build when there is enough new content to be
   worth a review, whether or not Chris can drive it yet.
2. **Back up** to `out/backup/build_lap_vX.Y.Z`; add the changelog row; copy CHANGES into `docs/changes/`.
3. **Review** (minor and major builds; below). Turn its plan into tasks, then start the next one (`tasks.py next`) without asking.
4. **Stop there.** Export and install only on Chris's word (below). **No standard set of renders after a build**
   (Chris, 15 Dec 2026): a reviewer renders only what its findings need.

### Export and install only on Chris's word (Chris, 14 Dec 2026)

Do not run the Blender export (`python windows/build_mod.py`, about 85 minutes) or install in ModDev
(`--skip-gmt --moddev`) unless Chris says he is ready to test on the gaming PC. Then export and install the newest
good build. Never run `--skip-gmt --moddev` on a build that was not exported: it would mix stale game files.
Write "not exported" in the build's CHANGES, the changelog row and the handoff.

### Review after every minor build (Chris, 10 Dec 2026)

When a minor or major build is built, checked and backed up, start an **Opus sub-agent** (Agent tool,
`model: "opus"`; Fable only for the biggest challenges, such as a milestone review before a Sim Centre release).
Brief it with the build number, the build's CHANGES, the findings, the previous review and
`docs/real-world-data-plan.md`. It reviews for **quality, reliability, performance, immersion and closeness to
reality**, and writes `docs/reviews/review-vX.Y.Z.md`: evidence-based, SEEN and ESTIMATED marked, sources credited.
The file must end with **the delta between this build and the north star** (the most realistic rFactor 2 model of
the TT Mountain Course possible, at pass/fail frame rate): what is still missing or wrong, by area, ranked by how
far it holds the course back, with the priority order above deciding ties, and a prioritised plan to close it.
The reviewer is read-only apart from that file. Relay its top findings to Chris and commit the review.
Patch builds get no full review (Chris, 13 Dec 2026): a short section in `docs/windows-findings.md` instead.

### Releases only for milestones (Chris, 13 Dec 2026)

Publish a build as a GitHub release only when Chris names it (for example one going to the Sim Centre):
`gh release create build-vX.Y.Z full-lap-vX.Y.Z.zip --target grip-and-events --title "full-lap vX.Y.Z" --notes-file <changes>`.
Releases are public on a public repo: run the check in `docs/release.md` first (no partner logos or boards beyond
those approved, no rider recordings or car runs).

## Housekeeping (Chris, 15 Dec 2026)

The gaming PC's drive is small. On 15 Dec the repo folder held 477 GB with only 27 GB free.
So **clean up after every build, at the start of each session, and whenever the drive has under 60 GB free**,
then note in the handoff how much was freed.

- **Worktrees** (`.claude/worktrees`): `python tools/worktree.py list`, then `remove <name> --yes` for any that is merged and clean.
  Keep the current staging worktree and any a session is using. **Never delete a worktree folder any other way:** its junctions
  (`data/raw`, `data/drives`, `private`, `work`) lead to the real folders. The script unlinks them and counts the files.
- **Build backups** (`out/backup/build_lap_vX.Y.Z`): keep the build installed in ModDev, the one installed before it,
  the five newest, and any milestone release. Delete the other `build_lap_*`.
  Anything in `out/backup` that is not a `build_lap_*` folder: ask first.
- **Other bulk in `out/`** (old renders, staged/test builds, old captures): ask on a card before deleting.
  Chris's fps and drive captures in `out/capture` are kept unless he says otherwise.
- Never delete `data/`, `private/`, `work/`, `reference-files/`, or anything tracked by git.
  Delete only what is listed above.

## Where things are

- `pipeline/`: generators (one module per kind of object; `build_track.py` runs the lap). `tools/`: checks,
  estimators, film survey, offline renders. `windows/`: Blender export, ModDev install, test bed, fps capture.
  `config/`: settings and switches. `data/`: surveyed and measured inputs. `tests/`: pytest.
  `android-logger/`: the phone app that records Chris's drives.
- `build/lap` (generated), `out/` (backups, logs, captures, renders), `work/`, `private/`, `data/raw`,
  `data/drives`: not in git. In a worktree the last four are junctions to the main checkout.
- Docs: start from `docs/README.md`.
- rFactor 2: `C:\Program Files (x86)\Steam\steamapps\common\rFactor 2`. ModDev:
  `Bin64\rFactor2 Mod Mode.exe +path=".\ModDev" +trace=3`; logs in `ModDev\UserData\Log` (the trace is only written
  on a clean exit). Steam's launch prompt needs a click, so an unattended test must be queued for Chris.
- Test PC (the gaming PC): RX 7900 XTX, Ryzen 7 9800X3D, three 2560 x 1440 screens. It is faster than the rigs:
  the pass marks for it are in `docs/performance.md` and `docs/fps-run.md`.
