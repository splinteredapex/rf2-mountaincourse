---
id: T-034
title: Braddan Bridge junction and the Jubilee Oak
lane: road
sections: [1A]
priority: 1
status: validated
depends: [T-009]
owner:
branch:
needs_chris:
validated_by: Chris's drive through it
updated: 2026-12-18
---

## Objective

Chris, 17 Dec: "Wall at Jubilee Oak roundabout is incorrect" (his note says "walk": taken as wall) and "Braddan mini roundabout not properly aligned with junction".

## Start from

- SEEN: Chris's drive of 17 Dec, still `c005_011.jpg` in `out/capture/drive_20261217_1952_20261217_1952` (2,618 m): a high stone wall on the right, white railings on the left
- Chris's aerial `work/aerials/braddan_aerial_chris_20261213.png` (reference only); `config/course.yaml` Jubilee Oak island
- The method and module from T-009
- **The road felt very good on 17 Dec: keep the driven line, heights and camber.** Change the line only where the plan layout proves it wrong, with the reason in `docs/windows-findings.md`

## Acceptance

- [ ] The roundabout sits on its map point and lines up with its arms
- [ ] The wall's place, height and kind match the films
- [ ] A remodelled junction must read as the real one at walking pace: kerb lines, islands, every arm running on level or as the ground does, signals, signs, markings of the right type, and what stands on each corner.
- [ ] Side by side with the films from three points on the approach
- [ ] Triangles and objects within budget; one switch
- [ ] Validated by: Chris's drive through it

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-17: ready. MAP (same extract; plan braddan.png): the roundabout at about 2,630 m is a true small ring with the Braddan Road arm to the north and an island crossing on it; a second, mini roundabout is at about 2,777 m where Saddle Road leaves to the south-west, with a crossing at 2,762 m. Check against Chris's aerial and the film before building
- 2026-12-18: merged. Done by the Quarterbridge session on branch quarterbridge, merged by the coordinator (18 Dec). Braddan Road opened (7.6 m, climbing to 4.5 %), paved ring north of the oak, splitter island with bollards, 2.2 m retaining wall up Braddan Road (height and line ESTIMATED). Kirk Braddan disc moved 2,813 -> 2,776.5 m (map node 2,776.9), course give-way line 2,786 -> 2,770 m (2022 film; reason in windows-findings). Pictures: work/quarterbridge_t033/br_new.jpg, kb_new.jpg. Left over: the give-way and mini-roundabout signs at 2,785 L and 2,790 R are about 16 m late (objects lane); white railing folds into a V at 2,625-2,635 L (edge lane); SEEN by the coordinator in kb_new.jpg: the film shows Kirk Braddan church's stone tower on the left at 2,750 m, the model shows none (T-016).
- 2026-12-18: checked. In lap build 0.37.0 (18 Dec, not exported): tests 457, pre-flight 0, film check 97.3 / 88.4 / 20, reviewed in docs/reviews/review-v0.37.0.md. Not validated: needs Chris's drive.
- 2026-12-18: checked. Chris's drive of 0.39.1, 18 Dec - 'Wall sticking out at jubilee oak'. Follow-up T-087.
- 2026-12-18: validated. Chris, card after his drive of 0.39.1, 18 Dec - the junctions read as real junctions. Follow-up - the wall sticking out at the Jubilee Oak (T-087).
