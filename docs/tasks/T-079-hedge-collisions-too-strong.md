---
id: T-079
title: Hedge collisions too strong
lane: platform
sections: [all]
priority: 1
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive
updated: 2026-12-18
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Hedge collisions are too strong". A hedge is one hard collision object with the walls beside it (`pipeline/collision.py` groups by response: wall, barrier, air fence, bales). Give hedges their own soft response (a brush through leaves slows the car; a hedge on a bank or with a wall inside still stops it), and check how far the hedge's outline stands in front of its drawn face.

## Start from

- `pipeline/collision.py` (`resp`, `split_by_response`), `config/surfaces.yaml`, `pipeline/tdf.py`; `docs/knowledge.md` rows for collision
- Hedges round 2 billowed the faces (T-058): the outline may now stand proud of the leaves
- Which hedges have a bank or wall inside comes from the survey (`hedge_bank`, stone base)

## Acceptance

- [ ] A hedge's collision outline within 0.2 m of its drawn face, measured on a lap build
- [ ] A plain hedge gives; a hedge bank and a wall do not: stated per survey value, with the `.tdf` figures
- [ ] One switch restores 0.39.1
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
