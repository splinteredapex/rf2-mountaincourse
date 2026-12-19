---
id: T-095
title: Speed-limit signs still single (8), the 27,187 L and 27,237 R pair first
lane: objects
sections: [all]
priority: 3
status: in-progress
depends: []
owner: sign-singles (Opus agent)
branch: sign-singles
needs_chris:
validated_by: measurement
updated: 2026-12-19
---

## Objective

Chris, driving 0.39.1: "Some isolated speed limit signs (typically they'd exist on both sides of the road)". T-075
(in 0.40.0) levelled 23 pairs; 8 signs are still single (`tools/sign_level_check.py`, `build/lap/sign_levels.csv`).
27,187 L and 27,237 R look like one pair split by 50 m (ESTIMATED). Pair each single, or show from a film that only one
sign stands there.

## Start from

`out/logs/build_v0.40.0/final/chk_sign_level.log`; `data/sign_audit*.csv`, `data/signs_manual.csv`;
`pipeline/signs.py`; the 2022 car film first (it shows both sides best).

## Acceptance

- `sign_level_check.py`: a single only where a film frame shows one sign (frame named in the data's note)
- Validated by: measurement

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.0 (plan items 11)
- 2026-12-19: claimed by sign-singles (Opus agent)
