---
id: T-062
title: Signpost race blocks back to the fence
lane: objects
sections: [all]
priority: 2
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: reviewer against the film frame
updated: 2026-12-18
---

## Objective

At Signpost Corner the race shield blocks stand at the front of the verge; the 2023 film has them back against the fence,
and the fence is boards, not a smooth wall.

## Start from

- `docs/reviews/review-v0.38.0.md` section 5 and plan item 10; 2023 onboard 1,209.8 s (58,885 m); `race_day.mouth_fixes` in `config/dressing.yaml`

## Acceptance

- [ ] Render 58,885 m beside the 2023 frame: blocks at the fence, the fence boarded
- [ ] Validated by: reviewer against the film frame

## Log

- 2026-12-18: opened from the review of 0.38.0
- 2026-12-18: ready. From T-007 (18 Dec): the fence along the Ballacraine hotel (12,276-12,315 L) draws in the partner-board print because it merges with an overlapping Harrison boards row; the film has a white HONDA air fence. Same lane: do it with this task.
- 2026-12-18: built (swan-front). Signpost: switch `signpost_boards_on_fence` (on), the shield row as 16 thin boards (0.10 m) hung on the fence, back 4.04 m from the edge against the fence face (4.00-4.08 m); the old blocks already touched the fence, the look was the 0.6 m depth. Fence boards and its set-back are edge/platform lane, not changed. Ballacraine: switch `ballacraine_honda_fence` (on), race_day.mouth_fixes drops the 2025 boards row 12,285-12,311 L (another sighting of the hotel fence), so the fence draws as the plain blue air fence, no partner print; the white face and HONDA lettering are not drawn. Section renders only (work/signpost_t062/sheet_t062.jpg, sheet_ballacraine.jpg); not seen in the game.
- 2026-12-18: ready. Part done in the swan-front branch (merged 18 Dec, 9556aac) - shield boards 0.10 m thick on the fence (signpost_boards_on_fence), the Ballacraine hotel fence drawn once as a plain blue air fence (ballacraine_honda_fence). LEFT - (a) the fence is still a smooth 1.85 m wall, the film has a lower boarded fence about 5-6 m back (edge lane - survey row 58,872-58,930 R, material fence); (b) coordinator, from the sheet work/signpost_t062/sheet_t062.jpg - the model's boards show only at the fence's far end, the 2023 frames 1,209.8-1,210.2 s have them along the whole fence up to the camera, so check the row's stations and length; (c) the Ballacraine fence should be white with red HONDA lettering (partner art, private/) and carry on along the stone wall.
