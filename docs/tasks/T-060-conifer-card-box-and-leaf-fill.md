---
id: T-060
title: Conifer card box and leaf fill at Glen Helen
lane: edge
sections: [all]
priority: 1
status: checked
depends: []
owner:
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
- 2026-12-18: merged. Merged by the coordinator (18 Dec 11:35; goes into 0.39.0). Fault 1 FIXED: data/atlas_trim.json renewed (veg_crowns cell 13 x 0.121-0.850; other cells unchanged); the texture build now stops when a drawing leaves its box or reaches a corner cut; tools/atlas_trim.py --draw renews the file without a texture build; test tests/test_t060_conifer_box.py. Picture: work/conifers_t060/cell13_cards.png. Fault 2 NOT changed: the rise at 13,850 m (12.96 -> 14.12 screens) is not conifer_form (section: off 11.859, on 11.844). About 80 % of the leaf area there comes from trees at positions 0.37.0 did not have: the lap's woods were re-drawn because canopy tie-breaks and thinning use the scenery's shared random stream, so any change earlier in the lap moves the woods downstream (13,500 m fell 15.87 -> 14.76 in the same build). ESTIMATED: that this explains the whole difference. Levers measured (section, at 13,850): tree_kinds.back_from_m 30 -0.15; fill_rate.deep_clusters at 30 m -0.17; deep_crowns at 30 m -0.41; all three -0.59: none reaches -1.17 and each thins the woods; left off for Chris's fps run (T-002). Follow-up: T-065. A true after-render at 5,920 m needs the 0.39.0 lap build. Tests 533 pass.
- 2026-12-18: review-v0.39.0 6.2. The after-render at 5,920 m cannot be made. The cypresses there are gone in 0.39.0 (woods reshuffle, T-065). The box fix stands on its own test (the texture build stops when a drawing leaves its box). Confirm on any cypress once T-065 holds the woods still.
- 2026-12-18: checked. 18 Dec, coordinator. In 0.39.0 and 0.39.1. The box test passes and the texture build ran clean. The after-render at Glen Vine cannot be made (the cypresses moved, T-065). Confirm on a cypress once the woods hold still.
