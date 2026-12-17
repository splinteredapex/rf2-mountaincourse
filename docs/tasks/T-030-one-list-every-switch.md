---
id: T-030
title: One list of every switch
lane: platform
sections: [all]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: like-for-like build
updated: 2026-12-17
---

## Objective

About 360 true/false settings in `config/` have no single list, and settled ones make the generators harder to read.

## Start from

- `docs/reviews/framework-review-2026-12-15.md` 6.7; Chris, 15 Dec: prune settled switches

## Acceptance

- [ ] A script prints each switch, its value and its comment; nothing is kept by hand
- [ ] Settled switches listed for Chris; those he agrees to are removed with a like-for-like build
- [ ] Validated by: like-for-like build

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
