---
id: T-044
title: St Ninian's school, more realistic
lane: objects
sections: [1A]
priority: 2
status: checked
depends: [T-050]
owner:
branch: st-ninians
needs_chris:
validated_by: reviewer, then Chris's drive
updated: 2026-12-19
---

## Objective

Chris, 17 Dec: "St Ninian's school building needs making more realistic."

## Start from

- SEEN: the model has a flat brick wall with small windows (`c004_015.jpg`, 424 m). The 2023 film at 420 m shows long bands of windows, blue trim and a curved entrance
- `config/landmarks.yaml` "St Ninian's High School"; photos from T-050

## Acceptance

- [ ] Front, window bands, trim and entrance beside the film and a photo
- [ ] Validated by: reviewer, then Chris's drive

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-17: ready. SEEN in a 2012 photo of the crossroads (work/refpack/photos/st-ninians, Geograph, CC BY-SA 2.0; reference only): the school is the red-brick building with tall white windows behind railings on the left; a filling station with a red canopy stands on the far right corner (2012: check the films for today's name). Little else of the school front is in the open photos: the films are the source
- 2026-12-19: claimed by st-ninians (Opus agent)
- 2026-12-19: merged. Merged 19 Dec 06:51 (7675740, 735 tests; in no build yet - 0.40.4). Switch scenery.st_ninians_r2 - two tall storeys of big white windows in 4 m bays, blue downpipes and fascia, hipped slate roof, the entrance gable to the crossroads, on the map outline; 2,890 triangles fewer than the old three-storey box. Boundary unchanged. LEFT - the cream flat-roofed block at 505-540 m L (not in the map), quoin strips, the gable is a triangle not a curve, no name sign (no film shows it legibly). Check on the lap - the brick's colour (mauve offline with old textures, the films brown), roof slivers on the courtyard wings.
- 2026-12-19: checked. 0.40.4 lap render at 430 - two storeys of big windows, blue rails, reads as the school; the brick is mauve where the films show brown - colour to correct, then Chris's eye
