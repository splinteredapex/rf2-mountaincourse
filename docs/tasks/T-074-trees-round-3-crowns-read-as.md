---
id: T-074
title: 'Trees round 3: crowns read as interlocking slats in the game'
lane: edge
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: trees-r3
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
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
- 2026-12-18: built on branch trees-r3 (element session). Causes, from Chris's stills of 0.39.1, the 0.39.1 crown atlas and offline renders (docs/trees.md "Round 3"): near-solid v3 drawings (fill of their outline 0.82-0.90, 0.36.0 0.65-0.80), 14 of 32 crown cells cut straight by their cell (hawthorn's woodland-edge drawing on 341 of 1,024 rows), crossed cards lit and tinted each on its own (normals 64 degrees apart where two cards cross; per-card hue); hull shadows add straight-edged wedges (T-038, not changed). Switch scenery.crown_open (on; false = the 0.39.1 crowns): open drawings with whole leaves at the cell's rim (gap 4, interior 0.25, border 0.03), crown and undergrowth card normals card_round 3, one hue per crown, own trim file data/atlas_trim_open.json. Leaf area, section builds off -> on: 2,000 m 10.90 -> 10.38, 2,250 m 10.57 -> 10.08, 13,500 m 15.32 -> 14.59, 13,850 m 12.79 -> 12.26; triangles unchanged or -16. Offline renders show the open drawings and the straight edges gone; they cannot show the lighting part. tools/render_offline.py --cull-cards added. Not validated: needs Chris's drive.
- 2026-12-18: merged. Merged aac14f3 (branch trees-r3, c144dfa): switch scenery.crown_open on (open crown drawings, no leaf cut by its cell, crown cards lit as one mass, one hue per crown). 622 tests pass. Evidence work/trees_r3_t074/sheets (private): offline the crowns are more open and the straight leaf edge at 2,288 R is gone; the lighting half cannot be shown offline, so it waits for the drive. Leaf area down 4-5 % at 2,000, 2,250, 13,500 and 13,850 m; triangles unchanged. Hull shadows untouched (T-038)
- 2026-12-19: checked. 0.40.0 - open crowns in the lap, renders at 14,500 and 37,700; alpha cover within 1 point of 0.39.1 at five places
