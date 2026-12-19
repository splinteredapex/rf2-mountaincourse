---
id: T-015
title: Trees at the roadside
lane: edge
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: trees
needs_chris:
validated_by: Chris's drive, and the fps run
updated: 2026-12-18
---

## Objective

Chris, 17 Dec: "Trackside trees, hedges, bushes, foliage etc need an upgrade (like we did for stone walls)." Trees first. Also the largest frame rate cost, so this remodel must make them cheaper as well as better.

## Start from

- SEEN: Chris's drive of 17 Dec, still `c005_010.jpg` in `out/capture/drive_20261217_1952_20261217_1952` (2,571 m) and most lowland stills draw tall bare trunks under flat, pine-like crowns. The 2023 film at the same places shows broadleaf trees, full to the ground, with ivy and undergrowth
- `docs/stone-walls.md` is the pattern: kinds read from the films run by run, then a rule for the rest
- `docs/scenery.md` "Near-road trees" and "Tree form v2"; `pipeline/trees.py`, `pipeline/leafart.py`
- Flashing (T-038) may be in the same cards and shadows: read it first

## Acceptance

- [ ] A table of tree kinds by run and side, from the films (SEEN), with a rule for the rest (ESTIMATED)
- [ ] Crown shape, trunk and undergrowth right beside film frames at 12 places across the lap
- [ ] Fill rate lower than 0.36.0 at 13,850 m and 2,250 m (`tools/alpha_cost.py`); worst view at or under 1.35 M triangles
- [ ] Validated by: Chris's drive, and the fps run

## Log

- 2026-12-17: raised and rewritten from Chris's feedback on 0.36.0
- 2026-12-17: claimed by trees agent
- 2026-12-18: merged. Merged 5f979a4 (branch commits 4f7bf7b, 172e270); 427 tests pass after the merge. data/tree_kinds.csv (1,057 runs per side, SEEN in the 2023 film), pipeline/tree_kinds.py, tree form v3; switches scenery.tree_kinds and settings.tree_form_v3. Leaf fill (tools/alpha_cost.py, screens): 13,850 m 22.92 to 13.87; 2,250 m 11.20 to 11.04; down at 9 of 12 places, up a little at Crosby, Creg Willey's and Milntown where leaves replace bare stems. Section 0.3-4.6 km worst view 1,067,408 to 910,495 triangles; lap worst estimated 1.25 M, to confirm on the lap build. Reviewed beside the film by the coordinator at 2,250, 2,571, 4,300, 13,850 and 36,300 m. Open: Chris's drive and the fps run; the right side at 2,250 m is still dark and streaked (dapple hulls, T-038); garden runs at Union Mills still hold tall trees where the film has a house and garden; two of four film readers gave one height per kind; low-confidence rows want a second film
- 2026-12-18: checked. In lap build 0.37.0 (18 Dec, not exported): tests 457, pre-flight 0, film check 97.3 / 88.4 / 20, reviewed in docs/reviews/review-v0.37.0.md. Not validated: needs Chris's drive.
- 2026-12-18: checked. Chris's drive of 0.39.1, 18 Dec - 'Trees look like interlocking slats now'. Not validated. Follow-up T-074.
