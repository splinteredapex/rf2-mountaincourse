---
id: T-101
title: Yellow lines - where they run, where they stop and how they sit at the kerb
lane: road
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: yellow-lines
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-19
---

## Objective

Chris, 19 Dec, about 08:15: "Also review our placement of yellow lines". The yellow lines are film-surveyed already
(`data/road_paint_survey.csv` kind `yellow`: 186 rows from the 2023 onboard and the 2022 car film), and 0.40.4 draws
6.1 km of them (left 3.66 km, right 3.08 km). MEASURED from the survey, the reasons to doubt it: (1) 14 km of each side
is `unclear` (the film could not tell) and is drawn as none; (2) the lines fall in four clusters only (0-5 km 3.1 km,
Kirk Michael 1.9 km, Sulby 0.5 km, Ramsey 1.15 km) with **none at all** at 5-20 km (Union Mills, Glen Vine, Crosby,
Ballacraine), 25-30 km (Ballaugh) or 55-60.8 km (Hillberry, Signpost, Governor's, Glencrutchery Road); (3) only two
films were read, and one is a wide-lens onboard at racing speed; (4) nothing checked how they sit: 0.25 m inside the
road edge by rule (`markings.py` `yellow_inset_m`), cut at every mapped mouth, with no end bars.

Review where they run and stop, single or double, per side, against more than one film, and how they are drawn at the
kerb, at mouths, bus stops and crossings. Then correct the survey and the drawing rule.

## Start from

`docs/paint-survey.md`, `docs/road-paint.md`; `data/road_paint_survey.csv`, `data/paint_survey_additions.csv`,
`data/paint_survey_holds.csv` (hand-set, must survive); `pipeline/markings.py` (the yellow rule from line 699);
`config/track.yaml` `markings`. Films: the 2022 car film (low camera, best for paint), Harrison 2025, the 2023 onboard.
A change to road paint needs its reason in `docs/windows-findings.md`: Chris's request of 19 Dec is the reason.

## Acceptance

- An audit file with every stretch checked: station from/to, side, what the survey says, what each film shows (time), verdict
- Every `unclear` stretch in a built-up place resolved from a second film, or marked "no film shows it"
- Sheets at 12 places (film frame beside render) covering each cluster and each empty stretch
- The drawing checked at the kerb, at junction mouths, bus stops and crossings, with the faults counted
- Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-19: opened by the coordinator from Chris's message of about 08:15
- 2026-12-19: ready. Audit done (research session, 19 Dec; docs/yellow-lines.md, data/yellow_line_audit.csv; reason written in docs/windows-findings.md '19 Dec, 08:30'). Where the lines run is nearly right; how they are drawn is wrong. TO DO in the road lane, each behind a switch - (1) white dashes inside the yellows drawn as kerb paint, not road paint (26 runs, 2.3 km); (2) yellows carried round the kerb about 10 m into the side road at 35 public mouths; (3) yellow_inset_m 0.25 to about 0.12, 0.20 where kerb paint lies inside; (4) Union Mills 4,176-4,224 L as a bus-stop bay (paint_survey_additions.csv); (5) colour judged in the game. Check the audit's 'none seen' villages against every frame, not samples, while there. Chris - six photos would settle the 2022-against-2023 differences (list in the doc)
- 2026-12-19: claimed by yellow-lines (Opus agent)
- 2026-12-19: merged. 19 Dec 10:30 merged (yellow-lines c82ce0b, 792 tests) - switches markings.yellow_side_dashes_are_kerb (20 white dash runs, 1,606 m L and 777 m R, now 1,646 m of black-and-white kerb blocks; 353 m plain kerb; 23 m dashes kept), yellow_tight (0.12 m, 0.20 m beside kerb paint), yellow_junction_returns (56 corners at 35 mouths, about 1,385 m, only on built tarmac), union_mills_bus_stop_t101. Sections - RaceSurface and every non-paint object identical; switches off identical to before; white paint changed only in the edge band at those stations. Recheck of the nine 'none seen' villages - none found (machine-read 15,701 frames, by eye 345 car-film frames; 2023 sheets for Crosby, Ballacraine 12,380-12,500 and Hillberry not read by eye). Left - returns overlap the give-way dashes' ends at some mouths (Kirk Michael crossroads, Bray 560; cosmetic); returns follow the map's mouths (Devonshire Road about 9 m before the film's); Ramsey 38,155-38,196 L and 38,213-38,294 L drawn though the audit says none (needs a photo); colour to judge in the game. Lap 0.40.7
- 2026-12-19: checked. lap 0.40.7 - 58 returns at 37 mouths drawn, none not drawn; 20 dash runs as 1,651 m of kerb blocks; yellows tight to the kerb at Kirk Michael and Ramsey in the renders. Follow-up - a return crosses the give-way dash ends at Kirk Michael; three give-way lines read as kerb dashes (fixed by T-109's none rows). Not seen in the game
