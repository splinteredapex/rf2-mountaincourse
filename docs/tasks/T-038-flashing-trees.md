---
id: T-038
title: Flashing trees
lane: platform
sections: [all]
priority: 1
status: ready
depends: []
owner:
branch:
needs_chris: 'Say where the trees flash, if you remember: near the car or far off, in shade or sun'
validated_by: Chris sees no flashing in the next drive
updated: 2026-12-17
---

## Objective

Chris, 17 Dec: "Trees are flashing (possibly shadows flickering on/off?)" Find the cause before the foliage is remodelled.

## Start from

- Cause not known. To test: shadow hulls by kind (`config/track.yaml` `shadows`, TreeDapple), the change from near leaf clusters to crown cards at 350 m (`TreesNear`), `draw_jitter`, overlapping cards fighting
- Stills are 2 s apart and cannot show it: use frames from a short capture of the game, or `windows/layout_only.py` variants that switch one suspect off at a time

## Acceptance

- [ ] The cause shown by one switch that stops it
- [ ] Fixed, with the fps cost stated
- [ ] Validated by: Chris sees no flashing in the next drive

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
