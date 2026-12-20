---
id: T-011
title: Kerbs, gutters and pavements
lane: edge
sections: [1A, 1B, 1C, 2C, 3A, 3B, 4D]
priority: 1
status: ready
depends: [T-009]
owner:
branch: pavements-3
needs_chris:
validated_by: Chris's drive through Crosby, Kirk Michael and Ramsey
updated: 2026-12-19
---

## Objective

Every village and Douglas: kerb kinds and heights, dropped and painted kerbs, drains, footways. Kerbs have looked black in the game.

## Start from

- `docs/focus-areas.md` ring 2; plan part 2 item 3 in `docs/real-world-data-plan.md`
- Find the cause of the black kerbs first (material or lighting: T-022)

## Acceptance

- [ ] Kerb kind per run and side in one data file, with film and time
- [ ] No step between road, kerb and pavement in the collision mesh
- [ ] Kerb colour in a game capture close to the film's
- [ ] Validated by: Chris's drive through Crosby, Kirk Michael and Ramsey

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-17: no longer waits for the road width work (T-006, lowered)
- 2026-12-19: ready. Chris, 19 Dec 08:05 - 'We seem to have an issue with pedestrian pavements rendering as flat green patches between the kerbs and hedges in lots of places. Are we having trouble detecting these from the footage?' Found by the coordinator - the films were never asked. scenery.pavements() decides a pavement from the MAP alone (mapped sidewalks and buildings within 20 m, over a 100 m window, a built-up side copied to the other at 0.7), 18.3 km of side in 0.40.4, always 2.0 m wide; anything else between the road edge and the wall or hedge is grass. The film survey records the edge every 10 m but not the ground strip in front of it - 150 pavement_only rows, and 478 rows that name a pavement or footway in their notes (10.9 km left, 7.3 km right, by 5 km band from the start - 3.8, 2.2, 1.3, 0.4, 2.4, 1.5, 2.7, 3.0 km, then none on the Mountain, 0.5 and 0.7 at the end). Raised to priority 1
- 2026-12-19: claimed by pavements (Opus agent)
- 2026-12-19: ready. First slice merged (pavements 25b5731 + coordinator's gate 7860d53, 776 tests). Switch scenery.pavements_film - data/ground_strip_survey.csv (938 rows, 2022 car film, every 10 m per side, 0-39,600 and 55,080-59,520; read from sheets by sub-agents - one of four spot checks wrong) drives the pavement - a film footway at the film's width (median 1.1 m, was always 2.0), widened up to 1 m to the wall or hedge at its back; where no row speaks the map rule. MEASURED on four sections (14 km of side) - the map rule missed 2,049 m of footway (the green patches - worst Sulby left, Lezayre Road left) and drew 3,364 m the film does not show. COORDINATOR'S GATE - remove_min_confidence high - a film row takes a mapped pavement away only at high confidence (31,005-31,178 R says verge where the film has the school's kerbed footway). LEFT (part 2) - a second film on every stretch where film and map disagree, the right side first; Quarterbridge 1,890-2,010 R (unclear) and 2,400-2,560 R; Parliament Square's corner 38,190-38,240 L (forecourt, green in the render); Douglas 59,520-60,792; kerbed strips under 0.8 m (2.3 km, drawn as grass); 1,330 m where the wall stands over 1 m behind the film's footway; footways behind a grass strip (6,300-6,430 L); the pavement's pale look (materials). HAZARD found - the car-film sheets and frames_true.csv in work/video_car2022/survey are stale by up to 335 m at 34.0-37.9 km - look frames up with film_survey.frame_at. Lap must show ground_strip in build_info.yaml and totals within 3 per cent
- 2026-12-19: claimed by pavements-2 (Opus agent)
- 2026-12-19: ready. 19 Dec 09:40 part 2 merged (pavements-2 8339b96, 782 tests) - 388 checkpoints read blind from the 2023 onboard (Harrison's fairing hides the strip in 56-62 % of frames); the first survey was wrong on 24 % (L) and 41 % (R) of the contested metres; survey now 1,046 rows, high = two films agree (L 11.1 km, R 6.8 km), right-side footways 6.7 to 10.5 km; Sulby school 31,105-31,178 R, Quarterbridge 1,890-1,950 R, 2,400-2,560 R, Parliament Square 38,190-38,240 L and Douglas 59,520-60,792 read; forecourt_paving switch (853 m L, 904 m R as paving); remove_min_confidence stays high (3.1 km removed, all two-film). Section proof only - lap 0.40.6. Left - 72 km of side on one film; kerbed strips under 0.8 m (L 1.6 km) still grass; 1,330 m where the wall stands over 1 m behind the footway; footways behind a grass strip (6,300-6,430 L); row ends tens of metres off at Quarterbridge, Union Mills, 9.1-14.5 km; Parliament Square corner is on the layout pad (road lane)
- 2026-12-19: merged. lap 0.40.6 - pavement 18.3 to 26.3 km of side; no green strip at 31,105-31,178 R or 2,400-2,560 R (renders). Fault - forecourt paving moved 31 station-sides of wall back to 4.1 m; fixed for 0.40.7 with forecourt_min_confidence high (coordinator, 51b2244). Check again on 0.40.7
- 2026-12-19: ready. stays open for what is left - kerbed strips under 0.8 m, the left side on one film, forecourt rows as real aprons at their true length, the map's sidewalk tags (T-107)
- 2026-12-19: ready. 360-degree lap ground strip read (data/ground_strip_lap360_2025.csv) - a second or third witness for every 10 m of both sides; 42 runs over 50 m (12.0 km) contradict one-film rows, listed in docs/film-lap360-2025.md. Fold in with T-107
- 2026-12-19: claimed by pavements-3 (Opus agent)
- 2026-12-19: released: part 3 merged (834 passed, 3 skipped) - the 360 lap and the map's sidewalk tags (data/map_sidewalk_tags.csv) vote with the survey; switches witnesses, contested_strip, narrow_strips in scenery.pavements_film (all false = lap 0.40.8). Lap estimate L 16.7 km, R 20.6 km (0.40.7 - 25.4 km in all). 22 two-film rows overridden (listed in docs/pavements.md). Sheets at 13,400 R and 26,750 L read right beside both films. Left - footways narrowed to 0.85 m in front of a set-back-1 wall (Kirk Michael 22,800-22,890 R shows 1.5 m), no room at 25,476-26,230 L and 28,600-28,890 L, footways behind a grass strip (6,300-6,430 L), the pale pavement look, a Douglas section. Lap 0.40.9 must show ground_strip_witnesses
- 2026-12-19: ready. 0.40.9 lap (part 3) - pavement 38.05 km of side (L 16.9, R 21.1), contested narrow strip 3.5 km L and 8.8 km R kept as a footway on Chris's word (19 Dec 14:00, docs/decisions.md), 1.6 km no room before the edge, no agreeing film row lost. Side effect - eight speed-sign pairs rose to 2.1 m over new footways and the Crosby pair went 0.20 m out of level (pair_level.max_raise_m 0.8 to 1.0 for 0.40.10). LEFT - footways narrowed to 0.85 m before a set-back wall, the no-room stretches, footways behind a grass strip
- 2026-12-20: from T-143 (kerb corrections) - the model stands a pavement where both films show a soft verge at the Highlander 8,008-8,085 R, the A10 end 3,750-3,790 R, 4,730-4,748 R (grass verge level with the road) and 22,062-22,150 R (verge up to the hedge). Sheets work/kerb_fixes/sheets/highl_8015R.jpg, dougl_22090R.jpg
