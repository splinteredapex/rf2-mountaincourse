---
id: T-137
title: Objects from QA round 2 - pastel render toned to white and cream, race-week dressing at five places, three wrong buildings, the round 1 leftovers
lane: objects
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: objects-qa2
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

The objects the second QA round found wrong, and round 1's leftovers, in one pass of the objects lane.

## Start from

- `docs/reviews/qa-lap-v0.40.21.md` (QA round 2, lap 0.40.21, eye 1.2 m; sheets `work/qa_lap2/sheets/`).
- **Pastel render:** saturated sky-blue, yellow, pink and turquoise house fronts at 4,300 (Union Mills), 23,394 (Kirk
  Michael), 38,705; the films show white and cream render. Probably one palette (find it before touching single houses).
- **Race-week dressing the films confirm:** blue sheeting on the right at Ballaugh Bridge (27,493; both films) and the
  parapets as stone, not smooth concrete; Ginger Hall 32,515-32,570 R red-white blocks (drawn as blue boards) and L white
  rails (drawn as a low white wall); the scaffold stand at Ballacrye; yellow barriers at Barregarrow; the Mountain Box air
  barrier 45,829 L cut from about 40 m to the survey's 19 m, with the stone wall before it.
- **Buildings:** Barregarrow chapel as a chapel (its row at 20,352 L is already `church`); the plain grey three-storey box
  at Crosby (7,121); the orange house and scaffold tower at 8,130.
- **Round 1 leftovers:** Ballaspur 12,580, Greeba 9,650, the Creg 55,380, the Swan panel 38,140, the field gate at
  4,850 L, the Mountain Box bales at 46,160 (four black bales read as one ball), the cream `wall_house` wall 6 m back at
  Handley's 19,000-19,040 R.
- Chris's rule: race-week dressing wherever the films confirm it; no crowds, cars, marshal figures, flags or bunting.
  `config/dressing.yaml` `race_day`: append only.

## Acceptance

- Each item fixed from the films (frame times noted) or explained. Sheets before and after beside both films.
- No house on the lap in a saturated pastel the films do not show; the palette change listed with its switch.
- Behind switches, on. Full tests pass. Objects in the worst view within 1,200.

## Log
- 2026-12-20: claimed by objects-qa2 (Opus agent)
- 2026-12-20: released: Handed back at f7eb7c6; pastel fronts, six race-week places, chapel, Crosby house, Swan panel, the gate at 4,850 L
- 2026-12-20: merged. Merged as e7169da; full suite 1,253 passed, 6 skipped
- 2026-12-20: checked. On lap 0.40.24 - dressing and fronts in place; 30 painted buildings kept; leftovers T-141
