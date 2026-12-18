---
id: T-065
title: 'Stable woods: tree placement with its own per-place random numbers'
lane: edge
sections: [all]
priority: 2
status: in-progress
depends: []
owner: stable-woods (Opus agent)
branch: stable-woods
needs_chris:
validated_by: two lap builds with an unrelated change between them place the same trees
updated: 2026-12-18
---

## Objective

Stop unrelated changes from reshuffling the woods. Canopy tie-breaks and thinning draw from the scenery's shared random
stream (`pipeline/scenery.py`), so any change earlier in the lap moves the trees downstream. Between 0.37.0 and 0.38.0
about 80 % of the leaf area in view at 13,850 m came from trees at new positions, and the fill there rose from 12.96 to
14.12 screens while 13,500 m fell from 15.87 to 14.76 (T-060; ESTIMATED that this explains the whole difference). Frame
rate at 13-14 km is the lap's weakest place (T-002), so its trees must not move by accident, and a tree Chris has got
used to should stay where it is.

## Start from

- `docs/tasks/T-060-*.md` log; `work/conifers_t060/alpha_table.txt`, `td_*.csv`; `docs/trees.md`
- Give each tree decision a random number seeded by its place (cell or station and side), not by the order of calls
- It reshuffles the lap once: behind a switch, on, with a comment that `false` restores the shared stream

## Acceptance

- [ ] Two section builds with an unrelated scenery change between them place the same trees (a test)
- [ ] Leaf area at 13,500 and 13,850 m (`tools/alpha_cost.py`) reported after the one reshuffle; no worse than 0.37.0's
      15.87 / 12.96, using the fill levers of T-060 if needed
- [ ] Validated by: two lap builds with an unrelated change between them: same trees

## Log

- 2026-12-18: opened from T-060
- 2026-12-18: review-v0.39.0 plan 3, rank 3 of the delta. Do this before any more tree or fps tuning. The woods moved again in 0.39.0. 2,250 m rose from 9.70 to 11.88 screens, nearly all trees within 50 m, at a place that already failed in 0.36.0 (95 fps 1 % low against 110). The Glen Vine cypresses at 5,920 m that showed the T-060 fault are gone in 0.39.0, so that fix cannot be confirmed at its own test place. Done when a change before 13 km moves no tree after it and the alpha figures at 2,250 and 13,850 m are the same across two builds.
- 2026-12-18: claimed by stable-woods (Opus agent)
