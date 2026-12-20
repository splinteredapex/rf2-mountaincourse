---
id: T-128
title: Edges drawn too tall or closed - the QA's eleven stations, heights and kinds from the films, the white wall stretched at Cronk Urleigh
lane: edge
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: edge-heights
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

The QA of lap 0.40.20 (`docs/reviews/qa-lap-v0.40.20.md`, edge action 1, the top action of the report) found the
roadside edge drawn too tall or too solid at 11 of 60 stations, the two worst of the lap among them: 16,800
Cronk-y-Voddy (2-4 m hedges where the films show a low hedge on a bank and open fields; the open straight reads as a
lane) and 4,850 Ballahutchin (a 2 m ivied wall and a 3 m hedge where the films show a 0.8 m rubble wall, a gate, a
verge and a wire fence). Also 19,010 R, 21,740 (the white wall about 2.5 m against 1.2-1.5 m, and stretched over the
gaps between its surveyed runs), 37,171 L, 40,390 R, 13,840 R, 30,040, 32,080, 34,115, 53,469. Sixty stations a
kilometre apart found eleven: the lap holds many more. Find the causes, not only the eleven places.

## Start from

- For each station: what `data/roadside_survey.csv` says (kind, height, source film or rule), what the build drew, and
  which is wrong: a survey row, a default height for a kind with no height, a rule filling a gap, or the generator
  (the white wall at 21,707-21,718 and 21,733-21,754 is drawn through the gap).
- `pipeline/scenery.py`, `hedgerow.py`, `stone_walls.py`; T-070 (walls lower than the films: the opposite fault),
  T-091 (hedges), T-008. Sheets `work/qa_lap/sheets/<station>.jpg`.
- Data rows are pinned by line: append corrections as new rows (see how T-108's anchors and later rounds override).

## Acceptance

- The causes named with counts lap-wide (how many metres each explains), and the general ones fixed behind switches.
- The eleven stations read as the films on before/after sheets; no edge lost where the films show one.
- Film coverage and the film check not worse; `tools/hedge_barrier_check.py` clean; worst view within budget.
- Full tests pass.

## Log
- 2026-12-20: claimed by edge-heights (Opus agent)
- 2026-12-20: released: Handed back (edge-heights c6a15ad, merged a404d36; its suite 1,168 passed) - tools/edge_height_audit.py measures edge tops per 10 m cell from the meshes - 53.6 km of film hedge, 33.3 km over 2 m. Causes - tall_hedges rule from the note's words 14.8 km (mostly right, left alone), the word trees alone 3.3 km, class high with no wording 6.0 km, stated 2.4 km (kept), a hedge over a film row of another kind 6.8 km (not worked), other films read lower 8.7 km. scenery.edge_heights_t128 - contested (1.8 m), clipped (1.9 m), trees_word, ivy_in_places, fixes - about 8.75 km lowered, mean top of those 3.1 to 1.95 m. The white wall at 21,740 was the survey rows, not the generator. Eight of the eleven stations corrected from the films (30,040 R kept tall, two films agree; 13,840 and 53,469 not height faults). Several QA calls were partly eye height (renders at 0.9 m, films at 1.3 m or more). Coordinator's reading - 4,850 clearly better (the right an open field behind a wire fence; the wall's gate gap has no gate); 16,800 R a grass bank with scrub and trees for the blocky hedge wall. Left - the 6.8 km of hedge over rows of another kind, flat-wall forms, the map wall at 19,010 R, a sheet for 32,080 (T-131). Briefs - objects the field gate at 4,850 L and the bench and grit bin at 37,171 L; far the wall 4-8 m back at 53,469 L and spruce at 13,840; platform the wall's stone at 40,390 R and the parapet at 34,115
- 2026-12-20: merged. Full suite to run on a404d36. For lap 0.40.22
- 2026-12-20: merged. Full suite on a404d36 - 1189 passed
- 2026-12-20: checked. Built in lap 0.40.22; read in compare.log and renders; not exported
