---
id: T-122
title: Timber fences and small edges as the films - grey fences, Ballaugh's fence, post-and-rail, Bray's brick wall, Bishopscourt's post box
lane: edge
sections: [all]
priority: 2
status: checked
depends: []
owner:
branch: fences-edges
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

The edge lane's briefs from the night of 19-20 Dec, in one session:

1. **Grey fences** (T-116's brief, `docs/photo-textures.md` "Round 4", "Briefs for other lanes"): close-board fences
   the films show weathered silver-grey drawn in a grey material (27,428-27,451 L, 39,000-39,115 L, 32,415-32,440 R,
   33,248 R); the red-brown stained one at 33,241-33,280 R in its own tone.
2. **Fence shape**: Ballaugh's fence (27,428-27,451 L) is a flat-topped 1.8 m slab on the ground; the films show a
   lower fence behind the car park. 33,260 R is about 1.2 m with a white capping rail.
3. **Post-and-rail** in weathered grey where the films show it (25,150 L Bishopscourt, 35,960 L the Conker Fields).
4. **Bray Hill, 390-430 R** (T-117's brief): a low brick wall at the filling station's kerb, not the stone wall.
5. **Bishopscourt's post box** (T-117's brief, `docs/landmarks/bishopscourt.md`): in the capped pier's road face at
   about 25,194 L, not on the lawn at 25,205.

## Start from

`docs/photo-textures.md` "Round 4" (the material entry and places), `docs/landmarks/bishopscourt.md` (T-117
section), `docs/landmarks/bray-hill-filling-station.md`, `pipeline/scenery.py` (fence routing: the "D" flag already
sends dark fences to `bld_timber`; `sf.railings(look="pole_wood")`; the furniture pass), `config/materials.yaml`.

## Acceptance

- Each part behind a switch that ships on (false = as the lap before); each place read in two films, SEEN marked.
- Sheets before / after / film at 27,450 L, 33,260 R, 39,060 L, 25,150 L, 35,960 L, 400 R, 25,194 L.
- Triangles, objects and texture MB per part; no alpha added; collision unchanged or explained; road frozen.
- Off-state proof on a section; tests; the full suite passes.

## Log
- 2026-12-20: claimed by fences-edges (Opus agent)
- 2026-12-20: released: Parts 1 to 5 merged (fences-edges 40394ba, merge 4da46ef; full suite passes on 3063ca4) - scenery.fences_t122 with grey_fence (13 rows, 747 m), stained_fence, Ballaugh's and 33,260 R's fence shapes, grey post-and-rail, Bishopscourt's post box; bray_wall built and left off (no clear gain). Plus 8.0 MB. Not done - the wire fence across a bank's run-out, run-outs standing outside the surveyed bank, Kate's rock blocks - passed to a new task. Briefs - a hardstanding patch for Ballaugh's car park 27,412-27,455 L (the sheet shows grass where the films show tarmac), Bray's crossroads right arm and the stone piece by the totem, a grey timber atlas look with grain, field gates still pole_wood
- 2026-12-20: merged. Coordinator's reading of the sheets - 33,260 R clearly better; 27,450 L greyer and lower, the grass strip in front is wrong. For lap 0.40.21
- 2026-12-20: checked. In lap 0.40.21 (built 05.47-06.59 from 20cb768) - stats and renders read, docs/changes/CHANGES_v0.40.21.md
