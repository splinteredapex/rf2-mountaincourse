---
id: T-053
title: Does the game draw our vertex colour on IBL materials?
lane: platform
sections: [all]
priority: 1
status: validated
depends: []
owner:
branch:
needs_chris: two-minute Material Editor test at Ramsey (docs/pbr-materials.md), or look at house and field colours in 0.37.0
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
- 2026-12-18: merged. Answer: NO. In 0.36.0 the game draws vertex colour on none of the 51 IBL scenery materials (SEEN: 17 Dec stills beside renders with and without it at Ramsey 38,268 m, Kirk Michael 23,502 m, Glen Vine 16,854 m, Mountain 49,552 m; report in work/vcol_check_t053/report.md, private). Cause, about 80 % sure: we wrote VERTEXCOLOR "@Null"; the game's shader cache lists modes (AlbedoMultiply, AlbedoOverlay, AoMultiply ...). Fix by the coordinator: pbr.scenery.vertex_colour_mode: AlbedoMultiply (on; "@Null" restores 0.36.0), in 0.37.0. ESTIMATED until seen in the game; expect scenery 10-25 % darker. Options if it fails: AlbedoOverlay; legacy shader for the coloured families (as the moor, T-029); colour baked into textures. docs/pbr-materials.md has the two-minute Material Editor test.
- 2026-12-18: checked. In lap build 0.37.0 (18 Dec, not exported): tests 457, pre-flight 0, film check 97.3 / 88.4 / 20, reviewed in docs/reviews/review-v0.37.0.md. Not validated: needs Chris's drive.
- 2026-12-18: checked. Review-v0.37.0 5: 35 of the 48 AlbedoMultiply materials are on L2IBLSTANDARDBLEND, a combination the game has not compiled for this track (0.18.0 crashed on the first BLEND compile). So the Material Editor test should include one BLEND material (field or stone_wall), not only bld_render. Recovery needs no export: the JSONs are read by name. Dials if the look is too strong: scenery.contact_ao strengths (halve), hedge drift's warm end, house family tints; fallbacks AlbedoOverlay, then "@Null" per material.
- 2026-12-18: checked. DECIDED by Chris on a card, 18 Dec: if the game looks too dark or wrong, try AlbedoOverlay first, then @Null.
- 2026-12-18: validated. Chris, card after his drive of 0.39.1, 18 Dec - the scenery's colours looked right (houses, fields, nothing too dark). So AlbedoMultiply works in the game; no fallback needed.
