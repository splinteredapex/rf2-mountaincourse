---
id: T-015
title: Trees at the roadside
lane: edge
sections: [all]
priority: 1
status: in-progress
depends: []
owner: trees agent
branch: trees
needs_chris:
validated_by: Chris's drive, and the fps run
updated: 2026-12-17
---

## Objective

Chris, 17 Dec: "Trackside trees, hedges, bushes, foliage etc need an upgrade (like we did for stone walls)." Trees first. Also the largest frame rate cost, so this remodel must make them cheaper as well as better.

## Start from

- SEEN: Chris's drive of 17 Dec, still `c005_010.jpg` in `out/capture/drive_20261217_1952_20261217_1952` (2,571 m) and most lowland stills draw tall bare trunks under flat, pine-like crowns. The 2023 film at the same places shows broadleaf trees, full to the ground, with ivy and undergrowth
- `docs/stone-walls.md` is the pattern: kinds read from the films run by run, then a rule for the rest
- `docs/scenery.md` "Near-road trees" and "Tree form v2"; `pipeline/trees.py`, `pipeline/leafart.py`
- Flashing (T-038) may be in the same cards and shadows: read it first

## Acceptance

- [ ] A table of tree kinds by run and side, from the films (SEEN), with a rule for the rest (ESTIMATED)
- [ ] Crown shape, trunk and undergrowth right beside film frames at 12 places across the lap
- [ ] Fill rate lower than 0.36.0 at 13,850 m and 2,250 m (`tools/alpha_cost.py`); worst view at or under 1.35 M triangles
- [ ] Validated by: Chris's drive, and the fps run

## Log

- 2026-12-17: raised and rewritten from Chris's feedback on 0.36.0
- 2026-12-17: claimed by trees agent
