---
id: T-060
title: Conifer card box and leaf fill at Glen Helen
lane: edge
sections: [all]
priority: 1
status: in-progress
depends: []
owner: conifer agent
branch: conifer-box
needs_chris:
validated_by: the build log and the leaf-area tool, then Chris's fps run
updated: 2026-12-18
---

## Objective

Two faults from the fuller conifers of T-057 (review of 0.38.0, findings 2 and 3). The cypress crowns are cut to flat
vertical sides because the leaf-card box was not recomputed (build log: `WARNING atlas trim: veg_crowns cell 13 ...
re-run tools/atlas_trim.py`). And the cut-out leaf area at 13,850 m rose from 12.96 to 14.12 screens, all of it crowns
50-200 m away (ESTIMATED cause: the broader conifers).

## Start from

- `docs/reviews/review-v0.38.0.md` sections 2.3 and 6, plan items 4 and 6; `tools/atlas_trim.py`; `scenery.conifer_form` in `config/course.yaml`
- Render at 5,920 L (flat-sided cypresses). `tools/alpha_cost.py build/lap 13500 13850 --sections s03,s04`
- `pipeline/textures.py` now honours `--config` and `--only` (T-040)

## Acceptance

- [ ] No atlas-trim warning in the build log; render 5,920 L shows round-edged cypresses
- [ ] Section 13.0-14.5 km with `conifer_form` off and on: the cause of the rise named; 13,850 m back to about 12.96 screens,
      or the cost stated for Chris's fps run
- [ ] Validated by: the build log and the leaf-area tool, then Chris's fps run

## Log

- 2026-12-18: opened from the review of 0.38.0
- 2026-12-18: claimed by conifer agent
