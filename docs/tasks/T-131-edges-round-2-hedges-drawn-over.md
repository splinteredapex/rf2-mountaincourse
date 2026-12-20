---
id: T-131
title: Edges round 2 - hedges drawn over film rows of another kind (6.8 km), the map wall at Handley's, flat hedge-wall forms
lane: edge
sections: [all]
priority: 1
status: in-progress
depends: []
owner: edge-kinds (Opus agent)
branch: edge-kinds
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

T-128's audit (`tools/edge_height_audit.py`) found 6.8 km of side-cells where a hedge over 2 m is drawn over a film row
of another kind: a wall, a sod bank, a barrier. The hedge comes from the map, a rule or the Manx hedge forms, and it
hides or replaces what the films show. This is the largest cause T-128 did not work. Also left: the map wall that now
shows about 6 m back at 19,010 R where the films have a timber rail; the flat hedge-wall form at 30,040 R and similar
(a wooded bank drawn as a vertical green wall); a sheet for 32,080.

## Start from

- `tools/edge_height_audit.py`, `pipeline/edge_heights.py`, `scenery.edge_heights_t128`, `docs/hedges.md` "T-128".
- `docs/reviews/qa-lap-v0.40.20.md` edge actions 1, 2 and 6; sheets `work/edge_heights/sheets/`, `work/qa_lap/sheets/`.
- Render at eye 1.2 m as well as 0.9 m: the films are shot from 1.3 m or more.

## Acceptance

- The 6.8 km split by cause (map, rule, Manx form) with metres each; the general cause fixed behind a switch so a film
  row of another kind is drawn as that kind, with a hedge only where the note says one stands on or behind it.
- Sheets at ten places from the audit beside both films; no edge lost where the films show one; the film check and
  film coverage not worse; `tools/hedge_barrier_check.py` clean; worst view within budget. Full tests pass.

## Log
- 2026-12-20: claimed by edge-kinds (Opus agent)
