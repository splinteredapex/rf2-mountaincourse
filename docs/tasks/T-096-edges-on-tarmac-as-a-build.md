---
id: T-096
title: Edges on tarmac as a build check, and a test that no hedge overhangs the course
lane: platform
sections: [all]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: measurement
updated: 2026-12-19
---

## Objective

The review of 0.40.0 (section 6): `tools/walls_on_pad.py` found the Nook's fence across a side lane and Braddan's wall
remainder, but only because the coordinator ran it; nothing stops a build. And nothing tests that a hedge stays off the
course. Make both part of the build: `build_track.py lap` (or the build script in `docs/build.md`) runs the edges-on-
tarmac check against a kept baseline and reports any new object more than 0.3 m inside the course; a test covers the
hedge overhang rule once T-091 sets it.

## Start from

`tools/walls_on_pad.py`, `tools/pad_on_road.py`, `tools/feet_on_pad.py`, `tools/lone_piers.py` (exits 1 already);
`out/logs/build_v0.40.0/final/chk_walls_on_pad.log` as the baseline (126 objects); `docs/build.md`.

## Acceptance

- The lap build's log lists the count and names every new object; a new one over 0.3 m inside the course fails the step
- `docs/build.md` says how to accept a new baseline
- Validated by: measurement

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.0 (plan items 12)
- 2026-12-19: merged. Coordinator, 19 Dec - tools/build_compare.py (every check total beside the previous build's, wrong moves marked, new objects on the tarmac named by kind, material, side and station; exits 1), tools/lap_build.sh (the chain, the checks, alpha_cost and the comparison in one command), tests/test_t096_build_compare.py, docs/build.md (how to accept a baseline). On the old logs it marks 0.40.3's 22 pruned piers. Not done - the test that no hedge overhangs the course, which waits for T-091 to set the rule
- 2026-12-19: ready. review-v0.40.4 (finding 10, plan 9) - the 107 edges-on-tarmac rows have never been triaged and build_compare marks only new ones - a building up to 9.2 m on Ballacraine's junction tarmac (12,275 L), one up to 9.9 m on Sulby's service way (30,882-30,897 L), Ballaugh's railing over the Glen Road mouth (27,510), and Buildings_001 reported across the whole lap (0-60,789 R). Mark each row real or accepted in a committed list, fix the real ones, make build_compare fail on an untriaged row
- 2026-12-19: ready. 19 Dec triage done (research session; docs/walls-on-pad-triage.md, data/walls_on_pad_triage.csv) - 107 rows are 76 places - 25 block a side road (20 still in 0.40.5), 46 clip, 5 rightly there, none on the course itself, no phantom rows. Fixes by lane - edge T-106 (13 places), objects (8 places, noted on T-094), road (Governor's ring wall 59,852 L and the rule mouth 59,994 L, T-071). The check itself (platform, this task) - station wrap at the start line prints 0-60789; one row per material (107 rows for 76 places); one row can cover several places and both sides; no depth or share printed. To do - cluster the flagged vertices, one line per place with depth and share, and gate the build on a baseline of the clips and rightly-there places
- 2026-12-19: ready. 19 Dec, from T-094 - walls_on_pad should not count filling-station forecourt loops as road (400 R, 407 R, 24,016 L are kiosk walls and brand panels standing correctly) and should print map stations in section reports
