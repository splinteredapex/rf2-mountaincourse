---
id: T-071
title: 'The Governor''s roundabout as a layout: its ring, the A18''s two-lane entry, Governor''s Road''s divided entry'
lane: road
sections: [all]
priority: 2
status: ready
depends: []
owner:
branch: governors-4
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
- 2026-12-19: ready. third part merged (governors-paint 9007e49, 0a20e96, tests running) - markings.governors_nose (a flush solid worn white wedge 24 m long, 3.4 m wide at the ring, SEEN 2023 1,238.8-1,241.2 s and car 3,245.5-3,247.0 s; no hatch readable in three films, so solid) and markings.governors_a18_give_way (six dashes on the ring's edge), false = paint as driven in 0.39.1; owns_ring_lines in the layout - the map's two trunk ways at 59,849 and 59,858 L are the ring itself and were laid as ribbons 3-7 m under its pad with a rule wall on one, which is what feet_on_pad (pillar, bales +5 m) and walls_on_pad (Walls_239) were reading - both rows gone in the section. FOUND - no A18 exit lane or kerbed splitter exists in the films or the map; no paint on the ring. WEAK - the course's widened hairpin covers the real A18 lane, so the A18 meets the ring about 8 m from where the films show it and the give-way is hard to see; nose sizes ESTIMATED. LEFT - survey row 59,845 give_way stop_line is probably the nose's long edge misread (T-061); the film's left-turn arrow beside the nose; Poles_002/003 read +8.4 m by feet_on_pad at 59,580-59,836. Lap must show - nose at 59,820-59,845, no ribbon or wall under the ring, no Furniture or bale rows in feet_on_pad at 59,851-59,855
- 2026-12-19: ready. third part - full tests 897 passed, 4 skipped at 0a20e96; for lap 0.40.11
- 2026-12-19: ready. Lap 0.40.11 - third part shown - the nose painted on the tarmac, no ring wall on tarmac (Walls_239 gone), no pillar or bale rows over the pad in feet_on_pad. Left - ring markings, the pillar island, the A18 meeting the ring 8 m off
- 2026-12-19: claimed by governors-4 (Opus agent)
- 2026-12-19: released: Fourth part merged 19 Dec 20:55 (bd10699, 985 tests) - road.islands keep_looks (the pillar island's clearing keeps the padded block and its print), scenery.governors_entry_seen (Governor's Road entry - one row of long dashes, paved splitter; no paint on the ring itself, two films agree), scenery.governors_a18_mouth (tarmac, kerb and footway on the A18's east side to the ring; kerb meets the ring at 125 degrees, films 104, a stone wall is in the way). RaceSurface 7 of 7 the same, course paint unchanged. Lap 0.40.15 must show - the print on the block, give-way still at 59,859, mile board 37 at 59,389, no tree in the block. Left - the rule mouth at 59,985-59,999 L through the hedge (moving it moves the course's rule give-way), objects lane - block to about 2.1 m from the pillar centre, the ring's north-east wall return 2-3 m out, closure board and cones on the pad's height; edge lane - lamp pole and grit bin on the A18 tarmac at 59,835-59,840 L
