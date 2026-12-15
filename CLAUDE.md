# Snaefell Mountain Course for rFactor 2: project context

Read this first, then `docs/handoff.md`.

## Goal

The most realistic model of the TT Mountain Course ever made, for The Sim Centre (Union Mills).
The Sim Centre runs triple-screen rFactor 2 rigs (RTX 3080; three projectors at 120 Hz, 5760 x 1080 combined), so frame
rate is pass/fail, as important as looks: a steady 60 fps is pass/fail, 120 fps the aim (Chris, 15 Dec 2026). Load time is
not critical (Chris, 13 Dec 2026: the owner loads the track on the rig before customers arrive; even 5 minutes is
acceptable): measure it, but never trade looks or frame rate for it. Chris (SplinteredApex) owns the project and drives every build.

## One session, one branch (Chris, 13 Dec 2026)

Claude Code in VS Code on Chris's gaming PC does everything: data, generators (`pipeline/`), the build (`build/lap`),
the Blender GMT export, the ModDev install and the tests. (The cloud build session was retired on 8 Dec 2026.)
Work on **`grip-and-events`**: push when done; never merge a pull request. Sub-agents work in their own worktree
branches, which this session merges into `grip-and-events`.

## Keeping track

- `docs/handoff.md` is the to-do list: at the start of a session read it; at the end tick what is done, add what
  is next, set "Last updated", and push. Keep it short: details go in the findings or the docs it links to.
- `docs/windows-findings.md` holds one section per run in the game; its last section, "For the Python pipeline",
  is the standing list of generator work.
- **Releases only for milestones** (Chris, 13 Dec 2026): publish a build as a GitHub release only when Chris names it
  (e.g. one going to the Sim Centre):
  `gh release create build-vX.Y.Z full-lap-vX.Y.Z.zip --target grip-and-events --title "full-lap vX.Y.Z" --notes-file <changes>`.
  Releases are public on a public repo; check first that the zip holds nothing private (no partner logos or boards
  beyond those approved, no rider recordings or car runs). Every build is backed up in `out/backup/build_lap_vX.Y.Z`.

## Versions (Chris, 13 Dec 2026)

Builds are numbered **major.minor.patch** (semantic versioning), written `vX.Y.Z` in file names, tags and docs, and set
in `config/package.yaml` `version` before each build (it shows on the loading screen and in the credits).
- **Major:** a Sim Centre release, or a change that breaks setups or saved data. 0.x until the first release (1.0.0).
- **Minor:** a normal build with new or changed content.
- **Patch:** a fix-only rebuild of the same content (a build that failed to load, a hotfix).

The old numbering ran v12 to v16x; **v16x became 0.17.0**, so v16 = 0.16. Older names (review-v16w.md, build-v16w)
stay as they are.

## Rules

- **Decisions go on question cards** (Chris, 13 Dec 2026): in this project, ask Chris for every outstanding decision or
  approval with the question/decision card tool (AskUserQuestion), recommended option first, not in a "For you" list at
  the end of the reply. This replaces the global "For you" rule here. Actions only he can do (drive a build, send a
  screenshot) are still stated plainly in the reply.

- Tune only in `config/` and `data/`. Never edit generated files (`.scn`, `.gdb`, `.aiw`, `.cam`,
  OBJ, textures) by hand; if a generated file is wrong, fix the generator.
- Budgets per 180-degree view (`docs/performance.md`): 1.5 M triangles, 1,200 objects, 3 GB of
  textures (Chris, 13 Dec 2026, raised from 1 GB now load time is not critical; the rigs run RTX 3080s with 10 GB;
  check fps after each big texture increase). Load time: not critical (see Goal); keep it measured, and fix only cheap wins.
- Our own textures and models, or CC0 sources credited. No copied game or map art.
  **Exception (Chris, 13 Dec 2026, who has permission): real branding along the course may be reproduced**: pub
  names and signs (e.g. Creg-ny-Baa, The Quarterbridge), brewery names on pubs, shop and venue signs, and the
  grandstand and tower branding. Reproduce it from photos as faithfully as the model allows and note the source.
  Partner logos and the boards made from them stay in `private/`, never committed.
- Mark what is seen (films, map, imagery) and what is estimated, in the data's notes, so the
  Windows run knows what to check.
- Do not change the road paint, the road surface or the driving line without a reason in the
  findings; the driver rates them highly.
- **The onboard films are the primary source for everything the rider sees beside the road** (Chris, 11 Dec 2026):
  edges (walls, hedges, sod banks, fences, barriers), openings (gates, drives, junctions), buildings and what they
  are (houses, shops, pubs, petrol stations, campsites, farms, churches), street furniture (bus stops, lamps, poles,
  signs) and the side roads beyond each junction. Survey them continuously, per side, at station spacing (every 10 m
  along the road, not one frame a second), across more than one film, into `data/`. The map and rules only fill what
  no film shows, and are marked estimated. Missing wall or hedge that regulars know is there breaks immersion.
- **Every build reports film coverage**: the share of each side of the lap whose edge comes from a film, from the
  map, or from a rule, and the bare runs over 100 m with no edge. The review checks these against the films, not
  only against the data.

## Export and install only on Chris's word (Chris, 14 Dec 2026)

By default a build stops after the pipeline: run the film check, back it up to `out/backup/build_lap_vX.Y.Z` and
review it. No standard set of renders after each build (Chris, 15 Dec 2026); the reviewer renders only what its
findings need. **Do not run the Blender export (`python windows/build_mod.py`, about 85 min) or install
in ModDev** (`--skip-gmt --moddev`) unless Chris says he is ready to test on the gaming PC; then export and install the
newest good build. Never run `--skip-gmt --moddev` on a build that was not exported (it would mix stale game files).
Note "not exported" in the build's CHANGES and the handoff.

## Review after every build (Chris, 10 Dec 2026)

Each time a normal (minor or major) build is completed (a new `build/lap`, numbered vX.Y.Z, checked and backed up), start a
**Opus sub-agent** (Agent tool, `model: "opus"`; Chris, 12 Dec: default to Opus, Fable 5.2 only for the
biggest challenges, such as a milestone review before a Sim Centre release) to review it for **quality, reliability,
performance, immersion and closeness to reality**. Brief it with the build number, what changed
(`build/lap/CHANGES.md`, the findings), and the previous review. It writes its findings to
`docs/reviews/review-vX.Y.Z.md`: evidence-based, seen vs estimated marked, sources credited. The file must
end with **the delta between this build and the north star** (the most realistic rFactor 2 model of the
TT Mountain Course possible, at pass/fail frame rate): what is still missing or wrong, by
area, ranked by how far it holds the course back, and a prioritised plan to close it. Read-only apart
from that file. Relay its top findings to Chris and commit the review. The first review (v14, before this
rule) is `docs/reviews/review-v14.md`. Patch builds (fix-only, e.g. 0.19.1) get no full review (Chris, 13 Dec 2026):
a short note in `docs/windows-findings.md` instead.

## Housekeeping (Chris, 15 Dec 2026)

The gaming PC's drive is small. On 15 Dec the repo folder held 477 GB with only 27 GB free.
So **clean up after every build, at the start of each session, and whenever the drive has under 60 GB free**,
then note in the handoff how much was freed.
- **Agent worktrees** (`.claude/worktrees`): remove any whose branch is merged into `grip-and-events` and has no
  uncommitted tracked changes. Always keep the current staging worktree, any unmerged one, and any dirty one.
  **Unlink the junctions first** (`data/raw`, `data/drives`, `private`, `work`) with `[System.IO.Directory]::Delete(path, $false)`,
  then check that none is left before `git worktree remove --force` or `Remove-Item -Recurse`. Deleting through a
  junction would wipe the real folder. Count the files in those four folders before and after, and stop if a count drops.
- **Build backups** (`out/backup/build_lap_vX.Y.Z`): keep the build installed in ModDev, the one installed before it,
  the five newest, and any milestone release. Delete the other `build_lap_*`.
  Anything in `out/backup` that is not a `build_lap_*` folder: ask first.
- **Other bulk in `out/`** (old renders, staged/test builds, old captures): ask on a card before deleting.
  Chris's fps and drive captures in `out/capture` are kept unless he says otherwise.
- Never delete `data/`, `private/`, `work/`, `reference-files/`, or anything tracked by git.
  Delete only what is listed above.

## Where things are

- `pipeline/`: generators. `windows/`: export (`build_mod.py`, `export_gmt.py`). `tools/`: estimators.
- `docs/performance.md`, `docs/textures.md`, `docs/road-paint.md`, `docs/track-settings.md`,
  `docs/scenery.md`: what each part does and its knobs.
- Windows: rF2 at `C:\Program Files (x86)\Steam\steamapps\common\rFactor 2`; ModDev with
  `Bin64\rFactor2 Mod Mode.exe +path=".\ModDev" +trace=3`; logs in `ModDev\UserData\Log` (the trace
  is only written on a clean exit). Test PC: RX 7900 XTX, Ryzen 7 9800X3D, three 2560 x 1440 screens.
