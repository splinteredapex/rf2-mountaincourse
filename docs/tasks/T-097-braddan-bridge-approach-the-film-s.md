---
id: T-097
title: Braddan Bridge approach - the film's wall at 2,329-2,529 L that is not built, and the white railing on the bridge's left parapet
lane: edge
sections: [1A]
priority: 2
status: checked
depends: []
owner:
branch: braddan-approach
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Found by the T-093 session (19 Dec) and outside its lane. (1) At 2,329-2,529 m L the 2023 onboard and the 2022 car
film rows show a dark rubble wall 0.8-1.1 m high at the verge's edge; the model draws none at 2,470 L, in 0.40.0 or
with T-093's change (`work/braddan_wall_t093/sheet_2470_before_after.jpg`). (2) The bridge's left parapet at about
2,640-2,670 L is drawn as a stone parapet with a grey coping; the 2023 onboard (77.3-78.7 s) shows an unbroken white
railing on a low parapet over the gully (`sheet_leftwall_before_after.jpg`). Draw both as the films show them.

## Start from

`docs/junctions/braddan.md` (T-093 section); `data/roadside_survey.csv` rows 2,329-2,529 L; `config/landmarks.yaml`
Braddan Bridge entries; `scenery.braddan_access_road_under` (the rule walls down in the valley went with it).

## Acceptance

- Film check agrees at 2,329-2,529 L; a sheet at 2,470 and 2,650: film frame beside render
- No edge on tarmac (`tools/walls_on_pad.py`); triangles at 2.0-2.5 km not above 0.40.1's
- Validated by: Chris's drive

## Log

- 2026-12-19: opened by the coordinator from the T-093 hand-back
- 2026-12-19: claimed by braddan-approach (Opus agent)
- 2026-12-19: merged. Merged 19 Dec 05:00 (10c3a51). Switch scenery.braddan_left_railing. In no build yet - goes into 0.40.3. Left over - 2,663-2,702 L still the 1 m default parapet where the film shows a lower wall; check Walls_003_stone_wall_2 at 2,592-2,608 R on the lap. The approach wall fault was a section pit-strip artefact, no model change.
- 2026-12-19: checked. 0.40.3 lap (19 Dec 06:48) - the railing renders as the film at 2,652; no wall on tarmac between 2,300 and 3,000 m. Waits for Chris's drive.
