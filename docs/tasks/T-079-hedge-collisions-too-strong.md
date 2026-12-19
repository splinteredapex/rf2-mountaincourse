---
id: T-079
title: Hedge collisions too strong
lane: platform
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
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
- 2026-12-18: merged. On grip-and-events (coordinator, 18 Dec). MEASURED on 0.39.1 the outline is within 0.2 m of the leaves at car height along 94 % of 13,617 two-metre cells of hedge (5.8 % over 0.2 m, 1.4 % over 0.5 m), 316 cells stand within 0.3 m of the road edge, so the hard response was the cause. config/surfaces.yaml soft_hedges (on) moves material hedge from wall (Spring 0, Damper 0, immovable) to its own surface hedge, a copy of the stock hay-bale block, Spring 7000, Damper 400, CollFrict 0.80 (ESTIMATED, to tune after a drive). Stays hard - the bank under a hedge (Walls, bank), walls, stone bases, trunks, buildings. Collision step re-run on 0.39.1 lap objects - 188 CollSolid hedge objects split from the walls (594 objects, was 440), 0 without an outline. The .tdf is written at export, so only a drive shows the feel. Off restores 0.39.1.
- 2026-12-19: checked. 0.40.0 - hedge leaves soft, outline 0.3 m inside the leaves; collision solids 220,999 triangles (0.39.1 217,153), 0 objects without an outline
