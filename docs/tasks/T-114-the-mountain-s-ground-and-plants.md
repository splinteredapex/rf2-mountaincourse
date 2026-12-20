---
id: T-114
title: The Mountain's ground and plants from CC0 photographs - moor grass, heather, rush and the roadside banks
lane: far
sections: [4A,4B,4C]
priority: 1
status: in-progress
depends: []
owner: moor-photo (Opus agent)
branch: moor-photo
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Chris, 19 Dec, 22:35: "I think the photographic textures work is going to be critical to improve the quality of our
product." On the Mountain (40-57 km) the screen is mostly ground: the open moor, its heather, rush and tussock, and the
banks at the roadside. Lap 0.40.16's render at 49,680 shows smooth ochre hills with green patches and a bank whose face
reads as camouflage blotches. All of it is generated art (`moorart.py`, the moor ground tiles in `textures.py`). Rebuild
those looks from CC0 photographs (Poly Haven, ambientCG, Wikimedia Commons CC0 or public domain; `assets/cc0`, credited)
where a photograph clearly reads better beside the films, keeping the Mountain's measured colours (`moor_measured`,
the film hues at Windy Corner and Kate's) and the distant view (the moor seen 0.5-5 km away must not tile or band).

## Start from

- `docs/photo-textures.md` (T-113: the method, what was tried and rejected, the audit tool, the CC0 import tool)
- `docs/far-view.md`, T-064's log (moor colours merged 19 Dec), `pipeline/moorart.py`, `config/materials.yaml`
- Films: 2023 onboard and `video_mountain2025` over 40-57 km; renders at 41,000, 44,800, 49,680, 52,212, 54,200

## Acceptance

- [ ] Before / after / film sheets at five Mountain stations, near ground and far hillside both judged; honest reading per item
- [ ] No visible tiling or banding on a hillside seen from 0.5-5 km; hues within the film's range (T-064's figures)
- [ ] Every item its own switch, on; off = the base textures byte for byte; alpha cost and texture MB reported
- [ ] Road surface and road paint untouched
- [ ] Validated by: Chris's drive over the Mountain

## Log
- 2026-12-20: claimed by moor-photo (Opus agent)
