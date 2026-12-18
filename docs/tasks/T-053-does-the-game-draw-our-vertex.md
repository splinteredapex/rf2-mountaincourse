---
id: T-053
title: Does the game draw our vertex colour on IBL materials?
lane: platform
sections: [all]
priority: 1
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: a still from the game that shows the colour, or shows it missing
updated: 2026-12-18
---

## Objective

T-029 found that an offline render of 0.36.0 matches Chris's game stills of the Mountain only when the moor's vertex colour is left out. If the game's IBL shader ignores vertex colour, then house wall colours, field tints and everything else we colour that way is missing in the game, lap-wide, and our offline renders have been flattering the model.

## Start from

- `config/materials.yaml` `pbr.scenery.vcol_group` and its comment ("houses in several colours, not all one pale colour"); `docs/pbr-materials.md` "Test in the game" 1; `windows/ibl_switch.py`
- Chris's drive stills of 17 Dec (`out/capture/drive_20261217_1952_20261217_1952`), and older stills from builds on the legacy shader (0.19.2, 13 Dec)
- SEEN by the coordinator, one still only (Kirk Michael, 23,055 m, `c019_013.jpg`): every house wall in view is white, pale grey or stone
- Find places where the build gives houses or fields strongly different vertex colours, find the game stills there, and compare with an offline render with and without vertex colour (`tools/render_offline.py --no-vcol`)

## Acceptance

- [ ] A yes or no, with the stills and renders that show it, for houses, field parcels, walls and bark
- [ ] If the colour is missing: the options (legacy shader for those materials, colour baked into textures, another shader input), each with its cost in looks and frame rate
- [ ] Validated by: a still from the game that shows the colour, or shows it missing

## Log

- 2026-12-18: opened by the coordinator after reviewing T-029
