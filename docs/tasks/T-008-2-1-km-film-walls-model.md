---
id: T-008
title: The 2.1 km of film walls the model lacks
lane: edge
sections: [all]
priority: 3
status: ready
depends: [T-007]
owner:
branch:
needs_chris:
validated_by: reviewer against the film frames
updated: 2026-12-17
---

## Objective

Build the walls the films show where the model has a hedge, a bank or nothing.

## Start from

- The list of stretches: `docs/stone-walls.md`, "Open"
- Second look at the film before any row in `data/roadside_survey.csv` changes; `merge --dry-run` first (`docs/handoff.md` hazards)

## Acceptance

- [ ] Each listed stretch is built, or marked as a run end or a misreading with the frame that shows it
- [ ] Film coverage and film check no worse
- [ ] Validated by: reviewer against the film frames

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: lowered: not on Chris's list of 17 Dec
