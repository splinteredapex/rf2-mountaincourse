---
id: T-055
title: 'Junction follow-ups from the 0.37.0 review: Braddan wall join, side-road asphalt, Kirk Braddan signs, stale survey rows'
lane: road
sections: [1A]
priority: 1
status: in-progress
depends: []
owner: junction follow-ups agent
branch: junction-followups
needs_chris:
validated_by: renders beside the films, then Chris's drive
updated: 2026-12-18
---

## Objective

Four small, visible faults the 0.37.0 review found at the new junctions (plan items 5, 6, 7, 13).

## Start from

- `docs/reviews/review-v0.37.0.md` sections 2 and 7; renders in `work/review_v0.37.0/` (private)
- **Braddan Road wall join**, 2,590-2,600 R: the new retaining wall meets the surveyed wall as a sheared wedge plus a separate block. One continuous wall turning the corner (`data/junction_layouts.yaml`, 2022 film 197.9 s)
- **Side-road asphalt**: `road_mouth` / `road_side` render lighter than the course for the first 45 m and read as run-off (clear at Quarterbridge 1,920 L). Match albedo and roughness to the course (`scenery.junction_surface`, `config/materials.yaml`). Not the course's own surface: that stays
- **Kirk Braddan signs** at 2,783 L and 2,789 R stand past the give-way line (2,770 m): move to 2,765-2,768 m
- **Stale survey rows**: 2,620 R and 12,240 L (model right, row stale or placed late); 11,200 L (start the Kennaa wall run at 11,205 or accept)
- To check on the 0.38.0 lap build: material `grass_verge` on the Signpost layout's kerb verge (lime in section renders)

## Acceptance

- [ ] Render 2,590 R against the 2022 film: one wall round the corner
- [ ] Render 1,920: no pale fan at the side roads
- [ ] Signs before the line in a render at 2,745
- [ ] Film check like-for-like regressions back to the six known
- [ ] Validated by: renders beside the films, then Chris's drive

## Log

- 2026-12-18: opened by the coordinator from the plan of `docs/reviews/review-v0.37.0.md`
- 2026-12-18: claimed by junction follow-ups agent
