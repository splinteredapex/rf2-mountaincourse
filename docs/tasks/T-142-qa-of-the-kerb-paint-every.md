---
id: T-142
title: QA of the kerb paint - every changed run of 40 m or more checked again in full-size frames of three films by a second reader
lane: coordination
sections: [all]
priority: 1
status: merged
depends: []
owner:
branch: qa-kerbs
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

T-135 painted 8.65 km of kerb on Chris's rule and its own reading of the frames. A second, independent reader checks
every changed run of 40 m or more (and the runs kept or left plain) in full-size frames, so Chris gets a short list of
the runs where the films disagree with the rule instead of having to find them on a drive.

## Start from

- `out/backup/build_lap_v0.40.23/kerb_edge_paint.csv` (every run on the lap), `docs/kerb-form.md` "T-135" (the session's
  table and confidence), `docs/decisions.md` (Chris's rule, 20 Dec).
- Read-only: writes `docs/reviews/qa-kerb-paint-v0.40.23.md` and private sheets in `work/qa_kerbs/`.

## Acceptance

- A verdict per run: painted kerb SEEN, plain kerb SEEN, a line on the tarmac SEEN, or cannot tell, with frame times.
- A short list for Chris of runs to look at, and rows proposed for `plain_kerb_m` / `keep_dashes_m`.

## Log
- 2026-12-20: claimed by qa-kerbs (Opus agent)
- 2026-12-20: released: Handed back at 6b3b9e8; review docs/reviews/qa-kerb-paint-v0.40.23.md; 93 percent of the long changed runs confirmed painted
- 2026-12-20: merged. Docs only; merged by the coordinator
