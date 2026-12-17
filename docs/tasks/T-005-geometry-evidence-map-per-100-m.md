---
id: T-005
title: Geometry evidence map, per 100 m
lane: platform
sections: [all]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: hand check against the data files
updated: 2026-12-17
---

## Objective

Show, per 100 m of the lap, what the line, height, crossfall, width and verge terrain rest on (measured, film, map or rule), so the thinnest data is found and reported with every build.

## Start from

- Plan step A2 in `docs/real-world-data-plan.md`
- Extend `tools/section_report.py` (12 sections, `docs/sections.md`) rather than start a second report
- Sources by topic: `docs/knowledge.md` "The road"

## Acceptance

- [ ] A table per 100 m in `build/` or `out/`, and a share per section in `docs/sections.md`
- [ ] Lap figures in each build's CHANGES: share with height measured both ways, crossfall measured, width measured
- [ ] Three stretches checked by hand against the data files
- [ ] Validated by: hand check against the data files

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: lowered to priority 3. Chris, 17 Dec: "the track felt very good after our recent modelling work", nothing immediate to do on the road itself
