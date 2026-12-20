---
id: T-123
title: Buildings round 3 - the QA's leftovers, a film row copying a neighbour's look, missing buildings, the red tile's tone
lane: objects
sections: [all]
priority: 2
status: checked
depends: []
owner:
branch: buildings-r3
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

What T-119's QA and T-120 left, in order:

1. **A film row can copy a neighbour's look onto a map outline** (`pipeline/film_buildings.py`): the portaloo's blue
   on the steel store at 42,039 R, the Old Courthouse's castellated stone on the houses behind it at Kirk Michael
   (22,977 / 22,985). A general rule with its own test, and the count of outlines it changes lap-wide.
2. **The QA's "not checked"** (`docs/reviews/qa-buildings-v0.40.19.md`): whether the Mitre is drawn twice (map
   outline `6b57c0cb` and the landmark), 39,239 R `2aea51fa`, 58,665 R `2a3fe608`; then its low-confidence actions
   20, 21, 22, 29, 31, 35, 36, 37, each read again in two films.
3. **Buildings the films show and the map lacks** (QA "noticed in passing"): a small green-and-blue hut at about
   19,040 L, a whitewashed cottage at the road's edge at about 20,010-20,030 L, a dark timber shed at about 26,840 R.
4. **`tile_red` is more orange than the films' red roofs** (seen on T-120's Ramsey sheet): its albedo, with the
   Ramsey edge's left side read in a film (T-120 turned it brown unchecked).

## Start from

`docs/reviews/qa-buildings-v0.40.19.md`, T-120's section in `docs/windows-findings.md` and `docs/scenery.md`
("Roofs and barns by rule, T-120"), `pipeline/film_buildings.py`, `pipeline/styles.py`, `config/landmarks.yaml`
(`map_id:` matching from T-120), `data/building_fronts.csv`, `data/roof_rule_sample.csv`.

## Acceptance

- Each part behind a switch that ships on; every change read in two films where two cover it, SEEN marked.
- Sheets before / after / film at 42,039 R, 22,980, 19,040 L, 20,020 L, 26,840 R, 38,950.
- Triangles and objects per part; off-state proof on a section; tests; the full suite passes.

## Log
- 2026-12-20: claimed by buildings-r3 (Opus agent)
- 2026-12-20: released: Merged (buildings-r3 09f51f5, merge 3063ca4; full suite passes) - scenery.film_match_t123 (9 outlines lose a wrongly copied look), qa_buildings_t123 and hand_typed_t123 (the houses behind the Old Courthouse white render and slate), tile_red_t123 (tile_red_brown). Left - a ten-place film check of the narrowed rows, QA actions 20, 21, 22, 29, 35, 36, 37, three buildings the map lacks that need a second film (19,040 L, 20,010-20,030 L, 26,840 R), dbbe8fd1's roof, tile_dark_brown on the Ramsey edge, Bray Hill's red tiles
- 2026-12-20: merged. Coordinator's reading of the sheets - 22,980 the white houses behind the Courthouse match the 360 film; 38,950 the orange roofs now red-brown as the car film. For lap 0.40.21
- 2026-12-20: checked. In lap 0.40.21 (built 05.47-06.59 from 20cb768) - stats and renders read, docs/changes/CHANGES_v0.40.21.md
