---
id: T-071
title: 'The Governor''s roundabout as a layout: its ring, the A18''s two-lane entry, Governor''s Road''s divided entry'
lane: road
sections: [all]
priority: 2
status: in-progress
depends: []
owner: governors-paint (Opus agent)
branch: governors-paint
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
- 2026-12-19: ready. 19 Dec 09:06 second part merged (junction-pads 2c1b021, 780 tests) - Glencrutchery Road as arm glen from the ring to the mini roundabout (7.3 m, kerbed, SE footway 1.8 m, centre line; course_contact false keeps the course's paint and the give-way at 60,001 L as 0.40.4). Section jp_g - all RaceSurface objects identical, no new pad_on_road or walls_on_pad row, alpha 59,700 unchanged. Not on a lap yet (0.40.6). Left - A18 exit lane and kerbed splitter with keep-left bollards (needs the Nook layout's A18 rebuilt near the ring); ring and edge markings (need a full-resolution 2023 grab at 1,241-1,242 s and Harrison 2025); the pillar island's black-and-white kerb; the film sheet redone with the camera on the film's heading; the island is open grass with a tyre wall in the 2023 film where the model stands trees (see T-102)
- 2026-12-19: ready. 19 Dec card - Chris 'Draw both' - the A18's give-way dashes at the ring (59,855) and the hatched nose with its left-turn arrow between the course's lane and the A18, on the course's own tarmac, behind a switch (false = paint as driven in 0.39.1). Reason written in docs/windows-findings.md '19 Dec, 09:20'. Needs a full-resolution 2023 grab at 1,240.5-1,241.5 s for the pattern. Road lane, after T-101
- 2026-12-19: ready. 0.40.5 lap (first part) - no new tarmac rows at 59,800-59,900, alpha at 59,700 unchanged (17.52), renders at 59,825 and 59,850 read as a roundabout. Open - feet_on_pad reads Furniture_240_bld_wall (the pillar, 59,845) 4.6 m above the pad under it though it stands on its island in the renders - explain before an export; Walls_239 stone wall 24 vertices on the ring's tarmac at 59,842-59,853 L (as 0.40.4)
- 2026-12-19: ready. 19 Dec triage - the ring's stone wall still crosses the arm by 4.3 m at 59,852 L (2.35 m deep); a rule mouth at 59,994 L is drawn through a hedge the 2023 film (1250.5 s) shows unbroken
- 2026-12-19: claimed by governors-paint (Opus agent)
