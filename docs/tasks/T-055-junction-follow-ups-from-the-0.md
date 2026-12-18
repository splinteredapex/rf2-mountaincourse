---
id: T-055
title: 'Junction follow-ups from the 0.37.0 review: Braddan wall join, side-road asphalt, Kirk Braddan signs, stale survey rows'
lane: road
sections: [1A]
priority: 1
status: checked
depends: []
owner:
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
- 2026-12-18: merged. Merged by the coordinator (18 Dec, commit b871c4a of branch junction-followups, 484 tests pass; into 0.38.0). Braddan Road wall starts at 2,591 on the course and joins the survey wall (rows 2,578-2,599 R at set-back 2); road_mouth and road_side 12 % darker (offline the Peel Road mouth 1.18x -> about 1.1x the course; ESTIMATED: in the game it may read up to 5 % darker than the course, which draws no vertex colour on L2IBLROAD); Kirk Braddan signs to 2,767 L and 2,769 R (data/sign_audit.csv); rows 2,620 R and 12,240 L corrected and locked; the two Kirk Braddan give-way paint rows locked (a merge would have moved them back); Kennaa wall starts at 11,205. Coordinator's look at side_2590_film196.jpg: one wall now, but the near right corner still reads more open and paved than the 2022 film, where the retaining wall stands close to the kerb: check on the lap render. Left: beige paving west of the Peel Road mouth at Quarterbridge (pavement material); the lap render of the signs at 2,745.
- 2026-12-18: checked. In 0.38.0 (built 18 Dec, not exported) and reviewed (docs/reviews/review-v0.38.0.md). Not validated: nothing seen in the game.
