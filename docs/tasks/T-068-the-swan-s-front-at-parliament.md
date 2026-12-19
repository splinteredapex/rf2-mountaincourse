---
id: T-068
title: The Swan's front at Parliament Square
lane: objects
sections: [3B]
priority: 2
status: checked
depends: []
owner:
branch: swan-front
needs_chris:
validated_by: Chris's drive through Parliament Square
updated: 2026-12-19
---

## Objective

The Swan at Parliament Square still has a plain front. T-054 did the shopfronts on the square but not the Swan's own (its log says so; review-v0.39.0 6.1 and plan 8). The pub is the landmark of the corner.

## Start from

- SEEN: 2023 onboard at 775.7 s (cream render, black "THE SWAN" lettering); render `work/review_v0.39.0/sheet_38140.jpg`
- T-035 and T-054 (how the square's fronts are made); real pub names and signs may be reproduced (Chris, 13 Dec), source noted
- The film check rows 38,170-38,180 R ("pub frontage at pavement") still read far: the front stands back

## Acceptance

- [ ] Render at 38,140 m beside the 2023 frame: the Swan reads as the Swan (render colour, lettering, where it stands)
- [ ] Texture cost stated; one switch
- [ ] Validated by: Chris's drive through Parliament Square

## Log

- 2026-12-18: opened by the coordinator from review-v0.39.0 plan 8 (T-035 is closed)
- 2026-12-18: claimed by swan-front (Opus agent)
- 2026-12-18: built (swan-front, section 37.9-38.4 km, not the lap). Switch scenery.ps_swan_front (false = the 0.39.0 Swan). model blocks on the map outline: the cream gable block on the Lezayre Road pavement (four-light window, staggered sashes, a black swan in the gable), the front 4 m back behind the white wall with THE SWAN on a cream band over the door, the east end with porch and canted bay; render_warm_white. The low white wall starts at the gable's corner (38,123 m, was 38,108 m through the gable). Read from video_2023 775.0-776.6 s, video_car2022 2168-2170 s, video_harrison 632.4-633.0 s. Panels swan_name and swan_emblem drawn by us; brand atlas stays 2048 x 2048 (first-fit fallback in pipeline/branding.py), 0 MB added. Section -796 triangles, objects unchanged. Sheet work/swan_front_t068/final_sheet.jpg (private). NOT done: the pub flag, lamps, the east side's distance (map 10 m, film nearer 5 m by eye). Not seen in the game.
- 2026-12-18: merged. Merged 18 Dec (6791c7e), 576 tests. Switch ps_swan_front. Sheet work/swan_front_t068/final_sheet.jpg - the gable on the pavement, THE SWAN over the door behind the white wall, the black swan in the gable. Section figures - triangles down 796, no texture added (brand atlas stays 2048 square). Colour judged offline only (render_warm_white). Not yet in a lap build.
- 2026-12-19: checked. 0.40.0 - in the lap (landmarks 177 placed); no lap render taken of the Swan, the section sheet stands
