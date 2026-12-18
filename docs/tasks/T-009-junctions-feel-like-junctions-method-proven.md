---
id: T-009
title: 'Junctions that feel like junctions: the method, proven at Ballacraine'
lane: road
sections: [1C]
priority: 1
status: validated
depends: []
owner:
branch: ballacraine
needs_chris:
validated_by: Chris's drive through Ballacraine
updated: 2026-12-18
---

## Objective

Chris, 17 Dec: places that are real-life junctions "feel like corners on a race track, rather than the immersion of being at that junction in real life". Work out the method at Ballacraine, then use it at the others (T-033 to T-037). At Ballacraine: a proper four-way signalled junction; the side roads drop away dramatically, and the markings are wrong for the type of junction.

## Start from

- SEEN: Chris's drive of 17 Dec, still `c012_018.jpg` in `out/capture/drive_20261217_1952_20261217_1952` (12,245 m) has no visible arm, a blank stone block and barriers. The 2023 film at 12,250 m shows signal heads, a wide open junction, parked cars beyond and low buildings
- `docs/landmarks/ballacraine.md`; `docs/reviews/road-shape-v16s.md` item 7; `data/paint_survey_additions.csv`; the reference pack T-050
- **The road felt very good on 17 Dec: keep the driven line, heights and camber.** Change the line only where the plan layout proves it wrong, with the reason in `docs/windows-findings.md`
- Put junction layouts in their own data file and module (arms, kerb lines, islands, levels, signals, markings), with one call from `build_track.py` and `scenery.py`

## Acceptance

- [ ] A plan drawing with each arm's width, kerb radius and level, marked SEEN or ESTIMATED with its source
- [ ] Every arm runs on for 60 m or more with no drop at the edge of the model
- [ ] Signals on every approach; markings match a signalled crossroads and the film
- [ ] Side by side with the 2023 and 2022 films from three points on the approach
- [ ] Triangles and objects within budget; one switch
- [ ] Validated by: Chris's drive through Ballacraine

## Log

- 2026-12-17: rewritten from Chris's feedback on 0.36.0. Was "Junction shapes on the course"; no longer waits for T-006
- 2026-12-17: claimed by ballacraine agent
- 2026-12-17: merged. Merged c679adc (branch commit a8bbffe); 417 tests pass after the merge. pipeline/junction_layouts.py with data/junction_layouts.yaml, switch scenery.junction_layouts. Arms level: St Johns 0.54 m lower at 60 m, Curragh Road 1.26 m (were about 2 m in 50 m and 2.8 m in 20 m). Adds 2 objects and about 5,000 triangles per view. Method: docs/junction-layouts.md. Open: Chris's drive; arm grades and side-arm stop lines are ESTIMATED; kerbed islands not supported yet (Quarterbridge needs them)
- 2026-12-18: checked. In lap build 0.37.0 (18 Dec, not exported): tests 457, pre-flight 0, film check 97.3 / 88.4 / 20, reviewed in docs/reviews/review-v0.37.0.md. Not validated: needs Chris's drive.
- 2026-12-18: checked. Chris's drive of 0.39.1, 18 Dec - 'Barriers are sunk into ground at ballacraine junction'. Follow-up T-082.
- 2026-12-18: validated. Chris, card after his drive of 0.39.1, 18 Dec - the junctions read as real junctions. Follow-up at Ballacraine - barriers sunk (T-082).
