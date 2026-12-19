---
id: T-092
title: Trees round 4 - the straight-edged crown panels left at 2.2-2.3 km
lane: edge
sections: [1A]
priority: 1
status: blocked
depends: []
owner:
branch: trees-r4
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, driving 0.39.1: "Trees look like interlocking slats now". Round 3 (T-074, in 0.40.0) opened the crowns. The
review of 0.40.0 found the slats fewer, not gone: SEEN in `work/review_v0.40.0/reviewer/v_2250.png` a straight-edged
dark panel and a streaked card in the crowns at 2,200-2,300 m R. Glen Vine (5,800) and Glen Helen (15,300) read as
crowns. Find the crown drawing or the trim that makes the panel and the streak, and fix it. This is the slowest
stretch of the lap (99 fps 1 % low against 110 in 0.39.1), so leaf cover must not rise.

## Start from

`docs/trees.md` "Round 3"; `pipeline/leafart.py`, `data/atlas_trim_open.json`, `config/course.yaml`
`scenery.crown_open`; `tools/alpha_cost.py build/lap 2000 2250`; the species of the trees at 2,200-2,300 R from the
build's tree list.

## Acceptance

- Render at 2,250 before and after: no straight-edged panel, no streaked card
- Alpha cover at 2,000 and 2,250 m not above 0.40.0's (10.25 and 9.96 screens)
- Validated by: Chris's drive

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.0 (plan items 5)
- 2026-12-19: claimed by trees-r4 (Opus agent)
- 2026-12-19: blocked. cause found, not fixed (trees-r4 session, 19 Dec). The panel and the streak at 2,250 R are not drawings or atlas cells - they are the SHADOW of a neighbouring tree's shade sheet (T-038, TreeDapple) cutting a crown's leaf cards (traced on the 0.40.0 lap to a sycamore in Trees_010_veg_crowns; rendering with shadows Low or Off removes both - work/trees_r4_t092/sheet_shadows_v400_2250.png). Tried behind scenery.tree_shade_clear - sheets lowered (kills the road's dapple at Braddan) or raised above the cards (band gone, more streaks, road shade displaced); not clearly better, NOT merged; saved as branch trees-r4 d476713 (WIP) and work/trees_r4_t092/t092_wip.patch. ESTIMATED that the game's softer shadow map shows the same. Waits on Chris - drive Braddan once at Shadows Low (also T-038's test) to show whether the casters are the whole of his 'slats'; then choose - keep the raised sheets, one dapple sheet per cluster of crowns at canopy height, or a softer dapple texture. Other wooded places not looked at
- 2026-12-19: blocked. review-v0.40.4 (finding 6, plan 11) - the straight-edged dark panel is still in the 2,250 R crowns; Handley's 18,500 L has a crown of stacked pale cards with a dark rectangle, and roadside grass cards with level tops. If the drive shows headroom - an understorey band on the woods' road face at 2.0-2.5 km and Handley's
