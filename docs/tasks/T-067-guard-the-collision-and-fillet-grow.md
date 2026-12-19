---
id: T-067
title: Guard the collision and fillet grow-and-shrink steps
lane: platform
sections: [all]
priority: 2
status: checked
depends: []
owner:
branch: grip-and-events
needs_chris:
validated_by: the count in a lap build's log
updated: 2026-12-19
---

## Objective

The first 0.39.0 lap build died because a grow-and-shrink of a junction pad returned nothing (fixed there: `close_slivers` in `pipeline/junction_layouts.py` checks its result). The review of 0.39.0 found two more places that do the same thing with no check:

1. `pipeline/collision.py` about line 112: each solid's outline is grown and shrunk. If the shrink fails, a drawn object silently has no collision.
2. `pipeline/junction_layouts.py` about line 286: the corner fillets. Looks only.

## Start from

- `docs/reviews/review-v0.39.0.md` sections 2.5 and 7
- `close_slivers` and `tests/test_t037_nook_lane.py::test_pad_clean_up_survives_a_failed_shrink`
- The failure showed on the lap and not on a section build of the same place, so check on lap-sized data

## Acceptance

- [ ] Both steps check the result (area kept) and fall back as `close_slivers` does
- [ ] The collision step prints how many drawn solids were left without a collision outline; the lap build shows zero, or each one is listed
- [ ] A test for each
- [ ] Validated by: the count in a lap build's log

## Log

- 2026-12-18: opened by the coordinator from review-v0.39.0 plan 7
- 2026-12-18: claimed by coordinator
- 2026-12-18: merged. Done by the coordinator, 18 Dec. collision.close_gaps and junction_layouts.fillet check the result (98 % of the area kept) and fall back as close_slivers does; the collision step prints 'collision check'. MEASURED on the 0.39.1 lap's objects (scratch run of the step on the backup) - 0 of 440 objects without an outline, 0 fallbacks, scenery_coll.obj byte-identical to the build's; all 8 junction pads and their fillets identical on the lap's course arrays. tests/test_t067_shrink_guards.py (4). To validate - the 'collision check' line in the next lap build's log.
- 2026-12-19: checked. 0.40.0 - collision check 0 of 595 objects without an outline, gap closing fell back on 0
