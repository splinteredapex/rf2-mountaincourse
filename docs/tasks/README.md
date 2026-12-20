# The task register

**The only list of open work** (from 17 Dec 2026). One file per task: `T-nnn-short-name.md`. It replaced the lists in the
handoff, the data plan, the focus areas and the reviews; a new review's plan items become tasks here.

```
python tools/tasks.py                          # the board: in progress, blocked, ready, needs Chris
python tools/tasks.py next                     # what can be claimed now, best first
python tools/tasks.py claim T-006 --owner "road width session" --branch road-width
python tools/tasks.py set T-006 merged --note "commit, tests, section build"
python tools/tasks.py release T-006 --note "what is done, what is left"
python tools/tasks.py new "Title" --lane edge --priority 2
```

The script always works on the register in the **main checkout**, so every session on this PC sees a claim at once.
Do not edit or commit task files from a worktree: the coordinator commits the register. **This repo is public:** no
private names, places Chris has not published, or partner details in a task.

## Status

| Status | Means | Who sets it, on what evidence |
| --- | --- | --- |
| `ready` | Can be claimed once the tasks it depends on are merged | Coordinator |
| `in-progress` | Claimed; the owner is named | The session, with `claim` |
| `merged` | In `grip-and-events`, tests pass | Coordinator, on merging |
| `checked` | In a full build; its acceptance checks pass | Coordinator or reviewer, after the build |
| `validated` | Confirmed against the real road: a measurement, or Chris's drive | Only on that evidence, which is named in the log |
| `blocked` | Waits on something outside the session; the log says what | Anyone |
| `dropped` | Will not be done; the log says why | Coordinator |

A script that ran, or a model that exists, is `merged` at most. A task file is never deleted: its log is the record.

## Lanes

One writing session per lane, three in all (Chris, 19 Dec 2026; two before). A session edits only its lane's files and its own block of a shared config.

| Lane | Files |
| --- | --- |
| `road` | `build_track.py`, `road_crossfall.py`, `route.py`, `restation.py`, `fuse_drives.py`, `markings.py`, `road_age.py`, `wear.py`, `aiw.py`; road data; `course.yaml` `road`, `elevation`, `drives`; `surfaces.yaml` |
| `edge` | `scenery.py`, `stone_walls.py`, `mountain_walls.py`, `hedgerow.py`, `hedgeart.py`, `verdure.py`, `rough_verges.py`, `trees.py`, `leafart.py`; `data/roadside_survey.csv`; `course.yaml` `scenery`, `corridor` |
| `far` | `horizon.py`, `farland.py`, `moorart.py`, `fieldtint.py`; `course.yaml` `horizon`, `mist`; the moor plants in `scenery.py` (agree edits with the edge session) |
| `objects` | `landmarks.py` and `landmark_*.py`, `house_*.py`, `styles.py`, `film_buildings.py`, `signs.py` and `sign_*.py`, `dressing.py`, `street_furniture.py`, `corner_boards.py`, `raceday.py`; `landmarks.yaml`, `signs.yaml`, `dressing.yaml`, `branding.yaml` |
| `platform` | `tools/`, `windows/`, `textures.py`, `texgen.py`, `materials_json.py`, `rf2_files.py`, `collision.py`, `sound.py`, `cameras.py`, `package_files.py`; `materials.yaml`, `track.yaml`; `android-logger/` |
| `coordination` | Handoff, decisions, changelog, register, version, merges, builds, reviews |

- **Need a file from another lane?** Ask its session (SendMessage) or the coordinator; keep the change small and say so
  in the task's log. A new element gets its own module (as `stone_walls.py`) with one call from the shared file.
- **A junction task** (T-009, T-033 to T-037) is claimed in the road lane and covers everything at that place. Its layout lives in its own
  module and data file, so it does not fight the other lanes.
- **A change to the road line runs alone:** every survey row is keyed to the stations.

## Acceptance by kind of work

| Quality | Checked by | Validated by |
| --- | --- | --- |
| Geometry, driving feel | Built against measured, with the error | A second recording, or Chris's drive |
| Looks, completeness, surroundings | Film check; renders beside film frames of the same station | Reviewer against the films, then Chris |
| Road surface | Film frames, roughness from the car runs | Chris's drive |
| Collision, rFactor 2 compatibility | Tests, pre-flight, `tools/road_clear_check.py` | A clean load and lap in the game |
| Performance | `tools/view_budget.py`, `tools/alpha_cost.py`, the budgets in CLAUDE.md | fps run |
