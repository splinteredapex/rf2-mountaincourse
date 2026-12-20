---
id: T-133
title: Faceted lumps and flat hedge walls - shrub masses and hedge-bank tops with broken rounded outlines, wooded banks set back and leaned
lane: edge
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: hedge-forms
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Chris's drive of 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". The QA of lap 0.40.20
(edge action 2) found shrub masses and hedge-bank tops drawn as big faceted polygon humps at 9 of 60 stations (3,750,
7,630, 10,640, 19,010, 26,230, 32,950, 39,270, 56,300, 58,360), and lap 0.40.21's renders still show them (33,300 R,
20,500 L). T-131 found the related flat form: at 30,040 R a tall wooded bank is a 3 m flat vertical green face at the
kerb where both films show a grass verge first, then a wooded bank set back with trunks. Find what draws the humps
and the flat face (which generator, which form, which mesh density and normals) and give them broken, rounded,
natural outlines.

## Start from

- `pipeline/hedgerow.py`, `hedgeart.py`, the Manx forms and shrub masses in `pipeline/scenery.py`; `docs/hedges.md`
  (all rounds, T-128, T-131); `docs/reviews/qa-lap-v0.40.20.md` edge action 2; sheets `work/qa_lap/sheets/`,
  `work/photo_textures/sheets5/sheet_20500.jpg`, `work/edge_kinds/sheets/30040.jpg`.

## Acceptance

- The cause named, with how many metres of the lap carry the form. A general fix behind a switch (false = as lap
  0.40.23). Sheets at six of the stations beside both films, at eye 1.2 m and 0.9 m: no flat facets larger than about
  1 m catch the eye, silhouettes are broken, no hedge stands on tarmac (`tools/hedge_barrier_check.py`).
- Worst view of the lap within +1 % triangles; leaf overdraw at 2,000, 13,500 and 59,700 not worse. Full tests pass.

## Log
- 2026-12-20: claimed by hedge-forms (Opus agent)
- 2026-12-20: released: Handed back at 63c29ae; pyramids on hedge tops gone, crowns rounded with sprays, Quarry Bends bank set back; hedge bodies still show flat planes
- 2026-12-20: merged. Merged as 5655c25; full suite passed
- 2026-12-20: checked. On lap 0.40.24 - tops rounded, no pale pyramids; overdraw at 59,700 +0.08; bodies still flat (T-140)
