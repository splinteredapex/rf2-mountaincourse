---
id: T-040
title: 'Tarmac grain: smoother and less repetitive'
lane: platform
sections: [all]
priority: 1
status: validated
depends: []
owner:
branch: tarmac-grain
needs_chris:
validated_by: Chris's drive, with HDR off
updated: 2026-12-18
---

## Objective

Chris, 17 Dec: "Tarmac grain needs slightly smoothing; it's a little repetitive on the eyes, especially with HDR off." Slightly: he rates the road highly.

## Start from

- SEEN: most stills show an even white speckle on the road, strongest on the Mountain (`c030_025.jpg`)
- `docs/textures.md`, `docs/road-age.md`; `pipeline/textures.py`, `config/materials.yaml`. Reason for the change: `docs/windows-findings.md`, "0.36.0 full lap"

## Acceptance

- [ ] Speckle contrast measured before and after, near and at 30 m
- [ ] No repeat visible over 200 m in a driver's-eye render
- [ ] A switch restores 0.36.0
- [ ] Validated by: Chris's drive, with HDR off

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-18: claimed by tarmac agent
- 2026-12-18: merged. Merged by the coordinator (18 Dec 08:10; goes into 0.39.0). Switch texture_budget.items.tarmac_grain_t040 (on: false = 0.36.0's grain, checked byte for byte). Light chips 1.7x -> 1.35x, spread 0.13 -> 0.11, grain normal 1.0 -> 0.8, a soft 5 % mottle of 0.7-8 m through the road overlay; +0 MB. Texture p99/mean 2.03 -> 1.63; repeat at 30 m and beyond 0.72 -> 0.33. Coordinator's view of work/tarmac_t040/crops_47000.png: a clear reduction in white flecks, at the strong end of 'slightly'; if Chris finds it too smooth, light_gain 1.5 is halfway. Paint, RoadAge patches, grip, line, heights untouched. Reason in docs/windows-findings.md. ESTIMATED: every value; HDR and glints only the game shows. Tests 516 pass.
- 2026-12-18: checked. 18 Dec, coordinator. In builds 0.39.0 and 0.39.1 (not exported). Checks pass, see docs/changes/CHANGES_v0.39.0.md, CHANGES_v0.39.1.md and docs/reviews/review-v0.39.0.md. Not seen in the game.
- 2026-12-18: validated. Chris's drive of 0.39.1, 18 Dec - 'Road texture is good'.
