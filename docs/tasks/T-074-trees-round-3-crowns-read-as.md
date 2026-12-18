---
id: T-074
title: 'Trees round 3: crowns read as interlocking slats in the game'
lane: edge
sections: [all]
priority: 1
status: in-progress
depends: []
owner: trees-r3 (Opus agent)
branch: trees-r3
needs_chris:
validated_by: Chris's drive
updated: 2026-12-18
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Trees look like interlocking slats now." The crown cards of 0.37.0-0.39.1 (tree kinds, `tree_form_v3`, conifer form) read in the game as flat crossed planes. Trackside foliage is priority 2. Find in his stills what gives the cards away (too few planes, planes too large and too regular, hard alpha edges, no vertex colour variation, lighting flat per card) and make the crowns read as volumes at the same or lower leaf-area cost.

## Start from

- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each; compare with the 17 Dec drive's stills of 0.36.0 at the same places
- `docs/trees.md`; `pipeline/trees.py`, `leafart.py`, `tree_kinds.py`; T-015, T-057, T-060, T-065 (stable woods is merged: the woods now hold still between builds)
- Leaf area is the fps cost at 2.0-2.5 km (99 fps 1 % low, still short): `tools/alpha_cost.py`; do not raise it there

## Acceptance

- [ ] Stills of the game beside renders at five places Chris drove, before and after: no crown reads as slats
- [ ] Leaf area at 2,000, 2,250, 13,500 and 13,850 m not above 0.39.1's
- [ ] One switch restores 0.39.1's crowns
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-18: claimed by trees-r3 (Opus agent)
