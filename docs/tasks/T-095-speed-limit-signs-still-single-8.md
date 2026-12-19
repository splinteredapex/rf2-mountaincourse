---
id: T-095
title: Speed-limit signs still single (8), the 27,187 L and 27,237 R pair first
lane: objects
sections: [all]
priority: 3
status: checked
depends: []
owner:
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
- 2026-12-19: merged. Merged 19 Dec 05:00 (527f046). Switch sign_audit.overlay_t095. Ballaugh 30 pair joined at 27,190; Glen Helen 15,190 L face 50 not 40; six singles are single in the films. Lap check expected 24 pairs, 0 single faults, 6 single (film) - to prove on 0.40.3. Left over - repeaters drawn full size, three plates not drawn.
- 2026-12-19: checked. 0.40.3 lap - 24 pairs level (one 0.22 m as before), 0 single faults, 6 single (film); Ballaugh's pair and Glen Helen's 50 seen in renders. Waits for Chris's drive.
