---
id: T-092
title: Trees round 4 - the straight-edged crown panels left at 2.2-2.3 km
lane: edge
sections: [1A]
priority: 1
status: in-progress
depends: []
owner: trees-r4 (Opus agent)
branch: trees-r4
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, driving 0.39.1: "Trees look like interlocking slats now". Round 3 (T-074, in 0.40.0) opened the crowns. The
review of 0.40.0 found the slats fewer, not gone: SEEN in `work/review_v0.40.0/reviewer/v_2250.png` a straight-edged
dark panel and a streaked card in the crowns at 2,200-2,300 m R. Glen Vine (5,800) and Glen Helen (15,300) read as
crowns. Find the crown drawing or the trim that makes the panel and the streak, and fix it. This is the slowest
stretch of the lap (99 fps 1 % low against 110 in 0.39.1), so leaf cover must not rise.

## Start from

`docs/trees.md` "Round 3"; `pipeline/leafart.py`, `data/atlas_trim_open.json`, `config/course.yaml`
`scenery.crown_open`; `tools/alpha_cost.py build/lap 2000 2250`; the species of the trees at 2,200-2,300 R from the
build's tree list.

## Acceptance

- Render at 2,250 before and after: no straight-edged panel, no streaked card
- Alpha cover at 2,000 and 2,250 m not above 0.40.0's (10.25 and 9.96 screens)
- Validated by: Chris's drive

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.0 (plan items 5)
- 2026-12-19: claimed by trees-r4 (Opus agent)
