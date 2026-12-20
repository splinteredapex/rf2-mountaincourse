---
id: T-105
title: Race-week circuit dressing wherever the films confirm it - marshals' huts, tyre walls, bales, barriers
lane: objects
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: marshal-huts
needs_chris:
validated_by: reviewer against the race films, then Chris's drive
updated: 2026-12-20
---

## Objective

Chris, 19 Dec, about 09:25: "let's add race-week dressing everywhere films confirm it exists. The only thing I don't want
at the moment are crowds, campsites and cars etc. but we should add barriers, marshall huts, tyre walls, and bales (not
an exhaustive list) wherever we're confident they exist". This narrows 15 Dec "race-day life off" (`docs/decisions.md`,
`CLAUDE.md` Priority 5).

Today `config/dressing.yaml` `race_day.life: false` (with `config/crowds.yaml` `enabled: false`) switches off, in one
piece, both what he still does not want (people, tents, gazebos, toilets, vans, car parks, campsites) and fixed dressing
he now wants (marshal posts at corners, marshals' huts and shelters from the film furniture rows, TV towers and camera
platforms, scaffold stands, enclosures). Split it: every fixed, unpeopled piece of race-week dressing that a race film
shows, with at least medium confidence, is drawn where the film shows it, each kind behind its own switch (on). People,
campsites, vehicles stay off. Chris, card, 19 Dec about 09:50: marshal figures, flags and bunting stay off too ("None of them yet").

Kinds to cover (not exhaustive): red-and-white padded modules, air fence, straw bales (sheeted or bare as the film),
tyre walls and tyre stacks (Governor's island, SEEN 2023 1,241.8 s), yellow and grey crowd barriers, sheeted fence,
tape, boards and banners, marshals' huts and shelters, marshal posts (the box and board, no figure), scaffold towers,
TV towers, camera platforms, big screens, footbridges, speakers. At the four mouths of T-056 (Ballacraine, Ballaugh,
Sulby, the Bungalow) draw what the race film shows, not rows of yellow crowd barriers (card, 19 Dec).

## Start from

`data/raceday_survey.csv` (3,182 rows from the 2023 onboard and Harrison 2025: barrier 1,123 by value, furniture 334,
marshal 357, people 1,267, flag 101; hand-set Windy Corner and Creg-ny-Baa rows must survive), `pipeline/raceday.py`,
`pipeline/dressing.py`, `config/dressing.yaml` `race_day`, `config/crowds.yaml`, `docs/crowds.md`,
`docs/junctions/race-barriers*.md`, T-056, T-062 (Signpost blocks), T-084 (Mountain edge). The survey has no kind for
huts, tyre walls or bales standing alone away from an edge: a film pass for those comes first (research file
`data/race_dressing_audit.csv`, if the research session has delivered it). Quality bar: Chris switched life off for
"low quality"; a piece that reads as a cut-out or a primitive from the rider's eye does not ship on.

## Acceptance

- A table of every kind: rows in the survey, drawn before, drawn after, switch, what `false` restores
- Nothing peopled, no vehicle, tent, toilet or campsite comes back (counted on the lap)
- Film beside render at 15 places covering every kind, and the four T-056 mouths
- Only rows a race film shows at medium or high confidence are drawn; SEEN (film, time) on each; rule-placed pieces listed as ESTIMATED and off
- Nothing on the tarmac or the pads (`walls_on_pad`, `pad_on_road`, collision outline for every solid piece); cost per view and the worst view within budget
- Validated by: reviewer against the race films, then Chris's drive

## Log

- 2026-12-19: opened by the coordinator from Chris's message of about 09:25
- 2026-12-19: claimed by race-dressing (Opus agent)
- 2026-12-19: research delivered and committed (docs/race-dressing-audit.md, data/race_dressing_audit.csv; 1fab82a) - 471 pieces in the two race films (195 high, 188 med, 88 low); 244 have a piece of the same family drawn within 40 m, 189 are not drawn, 31 are held off by race_day.life. Not modelled - most corner pieces (marshal scaffold platforms with red boards, sentry boxes, the Gooseneck scaffold tower). Read as primitives - air fence, pole pads, bales (glossy drums), tyre stacks; Governor's island's ring of about 12 tyres is not drawn. A leak - data/roadside_reference.csv still draws 14 marshal posts and 10 huts, gated by scenery.race_day, not life. Sampled every 60 m on the open road (2023); unread stretches listed in the doc. Sent to the race-dressing session
- 2026-12-19 11:05: slice 1 merged (c54198d; 799 passed, 3 skipped). Sheets reviewed beside the films - Gooseneck tyre
  wall and tower, the Raven's blue corner read well. Weak - bales chrome-bright and lying (Mountain Box, film shows two
  matte bales on end), Governor's ring reads as steel drums (film - slumped black sacks), the Bungalow run is a tall
  tube (film - low segmented blue blocks), no METZELER lettering. Slice 2 given to the same session - those four
  first, then the audit's mouth closures and padding rows, sentry box 59,805 L, bales 49,605 R.
- 2026-12-19: released: slice 2 merged (67b83d6; 822 passed, 3 skipped) - matte bales on end, Governor's sacks, water-filled block model (Bungalow, Keppel, Mountain Mile, Kirk Michael), METZELER lettering at the Raven, the Gooseneck's row as bales, the 2025 Mountain film as second witness (139 rows), Crosby's two mouths, the Governor's board. bale_wrap_gloss in config/materials.yaml made matte (not switchable). Left - the audit's mouth closures and padding-at-object rows, sentry box 59,805 L, bales 49,605 R, the stands, Sulby 31,647-31,660 L gap (survey barrier cell sharing), Windy air fence start, Bedstead footbridge, the roadside_reference leak (edge lane). Lap 0.40.9 must show them
- 2026-12-19: ready. 0.40.9 lap (slice 2) - race-week objects 614 to 661, by material no people, vehicles, tents, toilets, flags or bunting; the Bungalow's blue block run seen in a render. FAULT LEFT - a blue board on end still stands on Governor's island on the lap (RaceDay_240_board_blue, render at 59,840) though the section build showed it gone. Rest as listed above
- 2026-12-19: claimed by race-dressing-3 (Opus agent)
- 2026-12-19: released: Slice 3 merged 19 Dec 19:13 (d9c1e60, 959 tests) - scenery.bridge_parapet_mouth_cut (four cuts - Milntown 36,886-36,897 R, Greeba 10,576 R, Quarterbridge 1,950-1,957 L, Union Mills 4,174-4,177 R), Governor's rubble pillar, printed padded block and stub (config/landmarks.yaml), race_day.slice3 (sentry box 59,806 L, Bungalow bales 49,627 R, Sulby yard panels, St Ninian's air fence, Barregarrow blocks, five mouth closures, seven object pads, five scaffold stands). Lap 0.40.14 must show - no walls_on_pad or feet_on_pad row at 36,870-36,900 R, every new pad row a mouth closure, film check holding, the start's stands against the pit rows. Left - block against the pillar needs road lane's road.islands clear_margin_m, Kirk Michael's second stand, closures 225 R and 3,750 L, primitive sentry box, bales and St Ninian's fence, a 37-face turf to rock patch at 15,799 L when slice 3 is on (unexplained)
- 2026-12-19: claimed by race-dressing-4 (Opus agent)
- 2026-12-19: released: Slice 4 merged 19 Dec (ce5d6b7, 1,003 tests) - Governor's block against the pillar, the trunk cleared, the island's air fence removed (2023 shows none), sentry box with roof and window, closure on pad height; bales banded with flat ends lap-wide (+256 triangles a bale, slice4.bales); the Bungalow's blocks 49,604-49,639 in front of the hut and clear of the rails, bales re-read; St Ninian's air fence as a 0.7 m cushion; Milntown's yellow barriers at 36,890 R; shrubs kept out of race barrier footprints and padding 0.35 m further from a hedge. Holed air fence traced - island shrubs up to 1.0 m inside the fence. Foliage inside barriers at 57 places on lap 0.40.14, most of the rest hedges (edge lane). No marshals' huts added - no clear hut in single frames at the four survey rows; 74 corners listed in work/race_dressing_4/hut_candidates.csv. LEFT - hedges through barriers (edge lane; worst 36,615-36,656 L, 59,873-59,961 L, 6,025-6,087, 9,334-9,666 R, 14,633-14,692 R, 39,303-39,934 R), Governor's NE wall and footway (edge), mirrored board backs behind Governor's block, the Bungalow's locked survey rows about 35 m early (platform), closures at 225 R and 3,750 L need mapped side roads, marshals' huts. Waits for lap 0.40.16
- 2026-12-19: claimed by marshal-huts (Opus agent)
- 2026-12-20: released: slice 5 merged (marshal-huts 8e2ffe6, 1,043 tests) - 75 corners read in three films (56 show no hut, 10 already drawn, 1 not a hut, 1 not confirmed - Glen Tramman 35,075 R); five huts drawn - Gorse Lea 11,365 L, 11th Milestone 18,350 R, Barregarrow 20,340 R, Sky Hill 36,090 L (double green store; the mapped pastel cottage omitted), Ramsey Hairpin 39,336 R; switch race_day.slice5.marshal_huts; data/marshal_huts.csv and marshal_huts_survey.csv. Left for the edge lane - Gorse Lea's bank too high 11,355-11,370 L, the hedge hiding the 11th Milestone store 18,300-18,350 R; objects - Hailwood's sentry box about 38 m early (50,532 L, film has 50,570), Bedstead's film_scaffold row 59,135 L probably the footbridge stairs. Lap 0.40.18 renders 11,355, 18,342, 20,315, 36,065, 39,312
- 2026-12-20: checked. Lap 0.40.18 - slice 5 shown - huts read at 11,355 L, 20,315 R, 36,065 L, 39,312 R; the 11th Milestone store at 18,350 R is hidden behind the wall from the driver's eye (edge opened by T-084 round 2 in 0.40.19); survey row 18,409 R not drawn; Sky Hill's mapped cottage omitted
