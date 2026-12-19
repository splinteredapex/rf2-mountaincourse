---
id: T-071
title: 'The Governor''s roundabout as a layout: its ring, the A18''s two-lane entry, Governor''s Road''s divided entry'
lane: road
sections: [all]
priority: 2
status: in-progress
depends: []
owner: junction-pads (Opus agent)
branch: junction-pads
needs_chris:
validated_by: the renders beside the films, then a build Chris sees
updated: 2026-12-19
---

## Objective

The roundabout at Governor's Bridge still floats: T-066 built the planted island and the fences but not the roundabout's own arms. Governor's Road east and Glencrutchery Road to the mini roundabout are drawn as plain roads from the map. Missing: the A18's two-lane entry with arrows and a splitter island, and Governor's Road's divided entry with its island. They need the roundabout drawn as a layout of its own (ring and arms), which reaches into the existing ring and the Nook layout.

The course line, heights, width and camber stay frozen (the lane cannot be measured, Chris 18 Dec).

## Start from

- T-066's hand-over in its log and `docs/landmarks/signpost-to-governors.md` "T-066"; `work/nook_rest_t066/render/top_ring.png` (private)
- `data/junction_layouts.yaml` "The Nook and Bemahague Road"; `docs/junction-layouts.md`; `work/junction_briefs/nook-governors.md` (private)

## Acceptance

- [ ] Each arm runs on as the map and films show; splitter islands where the films show them; SEEN and ESTIMATED marked
- [ ] Every junction pad built on the lap's course arrays, not only a section
- [ ] One switch; triangles and objects stated
- [ ] Validated by: the renders beside the films, then a build Chris sees

## Log

- 2026-12-18: opened by the coordinator from T-066's hand-over
- 2026-12-19: claimed by governors-ring (Opus agent)
- 2026-12-19: ready. First part merged (governors-ring 0e3c705, 755 tests). Switch scenery.governors_roundabout_layout - Governor's Road leaves the ring as two one-way carriageways with a kerbed island, give-way line and triangle (MAP, widths and paint ESTIMATED), two-way beyond to 300 m, kerbs and footways, no rule walls; four lane arrows on the A18 (SEEN 2023 onboard 1,240.0-1,240.5 s). Course surface identical on and off; side effect - the left verge at 59,846-59,850 is levelled towards the arms (grass up to 4.6 m higher under the ring's edge, paved strip up to 6.5 cm; nothing at or inside the edge) - look at it on the lap. Section cost +3,679 faces, alpha at 59,700 unchanged. LEFT - Glencrutchery Road as an arm to the mini roundabout at 60,007 and its markings; the A18's exit lane and splitter; markings on the ring; a film-beside-render sheet. FOR CHRIS (paint on the course's own tarmac, not drawn) - the A18's give-way dashes at the ring (SEEN 2023 frame at 59,855) and the hatched nose between the lane and the A18 (SEEN 1,240.0-1,240.8 s). Lap must show - the two carriageways and island near 59,854, four arrows, no new walls_on_pad or pad_on_road rows at 59,800-59,900
- 2026-12-19: claimed by junction-pads (Opus agent)
