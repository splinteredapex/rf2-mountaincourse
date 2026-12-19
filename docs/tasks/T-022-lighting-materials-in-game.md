---
id: T-022
title: Lighting and materials in the game
lane: platform
sections: [all]
priority: 2
status: blocked
depends: []
owner:
branch:
needs_chris: Run the lighting test (docs/lighting-test.md), about one sitting at the PC
validated_by: Chris's eye, in the game
updated: 2026-12-19
---

## Objective

The scenery's lighting switches have never been judged in the game: moor brightness, black kerbs, pale or dark banks, `albedo_dxt1`.

## Start from

- `docs/lighting-test.md`; `windows/ibl_switch.py`; `windows/ab_albedo.py`; `docs/pbr-materials.md`

## Acceptance

- [ ] Chris has chosen each setting; the choices are in `config/` and `docs/decisions.md`
- [ ] Validated by: Chris's eye, in the game

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: blocked. Waits for Chris at the gaming PC
- 2026-12-19: blocked. From docs/game-video-2018-technique.md (19 Dec) - to judge with Chris in the game - darker and less saturated greens with a dark interior and lit outer leaves; a brighter, hazier sky and a lower sun as the rigs' weather and time of day. Albedo and vertex shade are ours to set, the camera grade is not
