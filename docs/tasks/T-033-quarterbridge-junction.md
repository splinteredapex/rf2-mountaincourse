---
id: T-033
title: Quarterbridge junction
lane: road
sections: [1A]
priority: 1
status: validated
depends: [T-009]
owner:
branch: quarterbridge
needs_chris:
validated_by: Chris's drive through it
updated: 2026-12-18
---

## Objective

Chris, 17 Dec: "Quarterbridge roundabouts not aligned properly."

## Start from

- `docs/landmarks/quarterbridge.md`; `pipeline/quarterbridge.py`; Chris's aerial `work/aerials/quarterbridge2_aerial_chris_20261213.png` (reference only)
- `road.width_sections` 1,935-2,010 m; paint rows 1,929-1,981 m in `data/paint_survey_additions.csv`
- The method and module from T-009
- **The road felt very good on 17 Dec: keep the driven line, heights and camber.** Change the line only where the plan layout proves it wrong, with the reason in `docs/windows-findings.md`

## Acceptance

- [ ] Both mini-roundabouts sit on their map points, and their entries line up with the arms
- [ ] A remodelled junction must read as the real one at walking pace: kerb lines, islands, every arm running on level or as the ground does, signals, signs, markings of the right type, and what stands on each corner.
- [ ] Side by side with the films from three points on the approach
- [ ] Triangles and objects within budget; one switch
- [ ] Validated by: Chris's drive through it

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-17: ready. MAP (OpenStreetMap, Geofabrik extract of 17 Dec; plan in work/refpack/plans/quarterbridge.png): two mini roundabouts on the course, at about 1,950 m (Peel Road leaves to the south) and 1,994 m (New Castletown Road leaves to the south-west, with a signalled crossing about 45 m along it). A crossing with an island lies between them at about 1,964 m. Wall on the outside of both. Check against Chris's aerial and the film before building
- 2026-12-18: claimed by quarterbridge agent
- 2026-12-18: merged. Merged by the coordinator (18 Dec, 457 tests pass). Two layouts (Peel Road, New Castletown Road): kerbs, footways, give-way lines, pelican crossing; disc 2 moved to 1,993.5 m, 4.0 m left, 3.8 m across (aerial, 2023 onboard, map node). Islands are now general in pipeline/junction_layouts.py (mini, kerbed, race_day: removed, drawn_by: road.islands). Pictures beside the films: work/quarterbridge_t033/qb_new.jpg. Open: discs are flat paint without arrows; race-day barriers still hide much of the opened mouths (handoff card 3); side-road asphalt renders lighter than the course for 45 m (scenery.junction_surface).
- 2026-12-18: checked. In lap build 0.37.0 (18 Dec, not exported): tests 457, pre-flight 0, film check 97.3 / 88.4 / 20, reviewed in docs/reviews/review-v0.37.0.md. Not validated: needs Chris's drive.
- 2026-12-18: validated. Chris, card after his drive of 0.39.1, 18 Dec - the junctions read as real junctions.
