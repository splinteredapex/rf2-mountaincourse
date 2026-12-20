---
id: T-135
title: Raised kerbs painted black and white where the survey read a broken edge line
lane: road
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: kerb-paint
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Chris, 20 Dec 2026, 07:44: "I think we're confusing black and white painted kerbs for a broken white painted line at the
edge of the road in a lot of places. It's very hard for you to see from the onboard footage. As a general rule, if we're
modelling a raised kerb, it's likely that it has black and white paint, rather than a broken painted line next to it. Check
where we might be guilty of this and fix it."

Find every stretch where the build stands a raised kerb (a pavement's kerb or a lone kerbstone) and also draws a broken
white edge line on the tarmac beside it. There, paint the kerb black and white and take the broken line away. Keep the
dashes that are real: give-way and edge dashes across a mouth, gateway or layby, and the places where a frame clearly shows
a line on the tarmac away from the kerb.

## Start from

- Measured from the data alone (coordinator, 20 Dec, 10 m cells): the paint survey reads `edge` / `broken` on 13.0 km of
  the left and 14.1 km of the right; lap 0.40.21 draws 15.28 km of it (`edge_broken_km`). Of the survey's broken cells,
  2.8 km L / 2.6 km R already have a `painted_kerb` row, 2.5 / 1.1 km a yellow line (T-101 turns those into kerb paint),
  4.6 / 2.6 km a `raised_kerb` row in `data/kerb_form_survey.csv`. **8.1 km L and 10.4 km R have none of these**: the
  suspects. Longest: L 36,040-37,620 (Lezayre Road), 32,700-33,610, 24,800-25,310, 34,140-35,520, 31,920-32,300;
  R 16,100-17,410 (Cronk-y-Voddy: probably a real edge line, no kerb), 2,860-3,800, 21,290-21,950, 13,130-13,570,
  14,150-15,070, 37,040-37,390, 10,280-10,560. ESTIMATED until the build's own rows are read.
- The build writes no per-station pavement or kerb list: the overlap must be taken inside the pipeline (the pavement
  mask of `scenery.pavements()` and `pavements_film`, the kerb forms of `pipeline/kerbstones.py`, the `broken & free_b`
  rows of `pipeline/markings.py` about line 1040-1090). Write it out as a CSV in the build (station, side, what stands
  there, what is drawn) so the next check does not need the internals.
- The mechanism exists for the yellow-line case: `yellow_side_dashes_are_kerb` in `pipeline/markings.py` (T-101) with its
  `keep_dashes_m` and `plain_kerb_m` lists. This task widens the same test from "under a yellow line" to "beside a raised
  kerb the build stands". `scenery.painted_kerb_on_pavement_kerb` and `scenery.raised_kerbs_t109` paint the kerb itself.
- `docs/kerb-form.md` (K005, K062, K068, K025: the known real dashes), `docs/yellow-lines.md`, `docs/pavements.md`.
- The lap QA's action 10 (remove the black-and-white kerbs at 23,928 L, 26,984 L, 29,022 L, 59,870 L) is **not** to be
  acted on: Chris's rule says the paint is likely right and the film is hard to read there.
- Road paint changes need their reason in `docs/windows-findings.md`: it is there (20 Dec, 07:50, Chris's words).

## Acceptance

- A table in `docs/kerb-form.md`: every run changed (station, side, length), every run of broken line kept beside a kerb
  and the frame that shows why, and the totals before and after (`edge_broken_km`, painted kerb metres).
- No broken white edge line is drawn along a raised kerb anywhere on the lap, except the listed kept runs.
- Mouth, gateway and layby dashes are as lap 0.40.22 (`give_way_side_road_half` count unchanged).
- Behind its own switch, on; `false` restores lap 0.40.22's paint. Data rows appended, none inserted.
- Before and after sheets at eye 1.2 m beside both films for at least six of the longest runs.
- `python -m pytest -q tests` passes. Triangles and objects in the worst view within budget.

## Log
- 2026-12-20: claimed by kerb-paint (Opus agent)
- 2026-12-20: released: Handed back at 4c5a543; 10.85 km of broken line along a raised kerb found, 8.65 km of kerb newly painted, three plain runs
- 2026-12-20: merged. Merged as c164d51; full suite 1,229 passed
- 2026-12-20: checked. Built in lap 0.40.23; no marked line; read in compare.log and renders; not exported
