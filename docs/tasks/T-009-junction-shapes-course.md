---
id: T-009
title: Junction shapes on the course
lane: road
sections: [1A, 1C, 3A, 4C, 4D]
priority: 2
status: ready
depends: [T-001, T-006]
owner:
branch:
needs_chris: Trace the road edges into OpenStreetMap at these junctions (plan step C3), if he has an evening
validated_by: Chris's drive of each corner
updated: 2026-12-17
---

## Objective

The road line at junction corners uses a 9 m vertex rule and is suspect at Quarterbridge, Braddan, Ballacraine, Sulby Bridge, Creg-ny-Baa, Signpost and Governor's. Shape each from the map and films.

## Start from

- Plan steps A5 and C3 in `docs/real-world-data-plan.md`; `docs/reviews/road-shape-v16s.md` item 7
- Chris's list (T-001) decides which come first
- `config/course.yaml` `road.smooth_kinks`, `data/course_centreline.csv`. **Any line change moves stations: run alone, then `pipeline/restation.py` and the film check**

## Acceptance

- [ ] Each corner: entry, apex and exit radius against the map and at least one film, written down
- [ ] Stations elsewhere unmoved, shown by a like-for-like film check
- [ ] Reason in `docs/windows-findings.md`; one switch per place
- [ ] Validated by: Chris's drive of each corner

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
