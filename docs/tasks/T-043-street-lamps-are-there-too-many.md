---
id: T-043
title: 'Street lamps: are there too many?'
lane: objects
sections: [all]
priority: 2
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: reviewer against the films, then Chris's drive
updated: 2026-12-17
---

## Objective

Chris, 17 Dec: "Are lampposts too frequent around the course?" 0.36.0 draws 180, of which the films confirmed 118 (build log). Check the other 62, and the spacing of the rest.

## Start from

- `docs/furniture-audit.md`; `data/furniture_audit.csv`; `config/dressing.yaml` `lamps`; `pipeline/dressing.py` `lamps_from_films`
- Dense rows to look at first: after Quarterbridge, 2,071 m (`c005_004.jpg`)

## Acceptance

- [ ] Each lamp has a film or map source, or is removed
- [ ] Spacing per run beside the film, for every run of three or more
- [ ] Validated by: reviewer against the films, then Chris's drive

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
