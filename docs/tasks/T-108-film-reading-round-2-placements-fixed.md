---
id: T-108
title: Film reading round 2 - placements fixed, then villages, junctions and corners re-read at 5 m from full-size frames with two witnesses
lane: platform
sections: [all]
priority: 1
status: ready
depends: []
owner:
branch: film-anchors-3
needs_chris:
validated_by: blind spot checks of the new rows against fresh frames, then the lap's film check
updated: 2026-12-19
---

## Objective

Chris, 19 Dec, about 10:05: "Should we increase our sampling frequency from all videos? Would that help improve our
model?", then "I'm happy with your plan." The plan (coordinator, from the day's evidence): denser reading helps for
small single objects and for "none seen" verdicts, not for the continuous edges (read every 10 m per side, 97 % agreement
on the lap). What cost most on 19 Dec, in order: one witness (the first ground-strip survey was wrong on 24-41 % of the
contested metres), placement (the 2023 onboard about 50 m late at 58,250-58,520 and 23 m early at the Nook; rows at
36,880-36,990 R 30-40 m late; the 2022 car film about 25 m late at 2083 s; Harrison's anchor broken at 260-410 m),
resolution (640 px sheet frames could not read Governor's ring markings), view (the Harrison onboard, a solo machine, hides the
ground strip behind its fairing and lean in 56-62 % of frames). So:

1. **Placements first:** every film's time-to-station checked against fixed things (junction mouths, bridges, buildings
   on the map) round the whole lap; offsets over 10 m listed and corrected (with T-089, T-072).
2. **Villages, junctions and named corners re-read at about 5 m** from full-size frames, per side, for single objects
   (signs, gateposts, bus-stop bays, bollards, lamp columns, gates, steps, railings, post boxes, dressing) and paint ends;
   a row is trusted when two films agree, or one clear full-size frame with the other film not contradicting it.
3. **The open-road stretches the dressing audit flagged, at 20 m:** 14,500-17,200, 20,300-22,700, 43,750-45,450, and the
   stretches it could not read (10,040-10,160, 11,060-11,180, 11,920-12,140, 12,620-12,720, 21,280-21,600, 24,920-25,600).
4. **The 10 m edge survey stays as it is.**
5. **More witnesses:** what the films we hold but barely use can give (`work/video_higgins`, `work/video_learn2017`,
   `work/video_explained`, `work/video`), and a low-camera open-road film of the Mountain (Ramsey to Brandish), if one
   exists to fetch within `docs/data-sources.md`.

## Start from

`docs/film-survey.md`, `docs/film-2022-car.md`, `docs/knowledge.md` (film rows), `data/film_anchors.csv`,
`data/film_alignment.csv`, `config/video_anchors.yaml`, `tools/film_survey.py`; today's audits: `docs/pavements.md`
(part 2), `docs/yellow-lines.md`, `docs/race-dressing-audit.md`, `docs/walls-on-pad-triage.md`. Research sessions write
their own data files; the lanes' sessions fold them in.

## Acceptance

- A table of each film's offset every 500 m and at every junction, before and after; no offset over 10 m left unexplained
- New rows carry film, time, frame size, confidence, and "two films" or "one film"; a blind re-read of 5 % of them is under 10 % wrong
- Per village, junction and corner: what the re-read added, removed and moved, against the 20 m and 10 m surveys
- Validated by: blind spot checks of the new rows against fresh frames, then the lap's film check

## Log

- 2026-12-19: opened by the coordinator from Chris's question and go-ahead of about 10:05
- 2026-12-19: step 5 delivered (research; docs/film-witnesses.md). Corrections - the 2022 car film covers 0-59,535 m (it leaves at the Nook); its gap is weather, mist from 43.4 km and thick fog 46.2-54.8 km. The Harrison 2025 film is a solo machine, not a sidecar (docs/film-survey.md's race-day section says sidecar, wrongly). video_learn2017 and work/video are 2011 footage, outside 2016-2026. Fetched (private) - work/video_lap360_2025 (a 360-degree open-road lap of 21 Apr 2025, 3840x1920, 3,854 s, clear on the Mountain, both roadsides visible all the way; some pre-TT kit already up, to be read as the car film is) and work/video_mountain2025 (race direction, Ramsey Hairpin to the Creg approach, TT fortnight 2025, 1080p60, race dressing up). Proposed anchors in the doc (15 and 10). Held and usable as a third race-week witness - Higgins 2016 (alignment +-30 m, needs 10-20 anchors). Order - align the 360 lap first, then the Mountain drive, then Higgins. Needs a platform-lane session, after the placement audit
- 2026-12-19: Chris, about 10:35 - "Download and analyse the new films". Two research sessions started - (1) the 360 lap - flat views, alignment to +-10 m (data/film_alignment_lap360_2025.csv), the ground strip blind on both sides for the whole lap (data/ground_strip_lap360_2025.csv) with the verdicts on T-107's runs, the Mountain 43.4-54.8 km in clear weather (data/mountain_lap360_2025.csv); report docs/film-lap360-2025.md. (2) the Mountain drive of TT fortnight 2025 - alignment, race dressing both sides (data/race_dressing_mountain2025.csv) against the audit, the edge; and the 2023 record-lap onboard fetched and judged (work/video_hickman2023); report docs/film-mountain2025-hickman2023.md. Their files arrive uncommitted in the main checkout - the coordinator commits them
- 2026-12-19: step 1 delivered (research; docs/film-placement-audit.md, data/film_placement_audit.csv; nothing applied). 191 map check points; 2023 onboard 180 read (median reading error 7 m), 2022 car film 167 (6 m), Harrison 18 of 73. Worst, bias-corrected - 2023 - 4,296-5,970 m 11-87 m early; 34,137-36,396 45-137 m late; May Hill 38,636-38,833 55-94 m late (anchor 794.6 s is about 100 m late); 3,153-3,866 23-64 m early; 28,828-29,568 30-63 m early; Cronk-ny-Mona 37-63 m late (T-089 confirmed); Braddan Bridge 11-68 m early; Ballig 75 m early. Car 2022 - Glen Vine 5,463-6,310 11-72 m early; Ballaugh 27,510-27,867 13-84 m late; Quarry Bends 16-73 m late (conflicts with an anchor); Kirk Michael 12-46 m late; Glen Auldyn 15-41 m late. NOT confirmed - the Nook (2023 reads -4 m, the alignment is right there; T-072), Ballacraine, Creg-ny-Baa. 68 PROPOSED anchors (38, 28, 2) retiring 8 existing; applying them would move 1,374 roadside, 523 race-day and 409 paint rows of the 2023 film and 668 and 296 of the car film by over 10 m. Each proposal rests on ONE reader - a blind second reading comes before anything is applied (research session started). Map stations that look wrong - the audit's tramway point at 49,159 (the rails cross at 49,610-49,645, where the raw OSM has the level-crossing nodes), Ballig Bridge 12,985, St Ninian's crossroads 383 (25 m before the centre), service mouths at 33,021 and 33,242
- 2026-12-19 11:20: the 2025 Mountain drive and Hickman's 2023 lap read (docs/film-mountain2025-hickman2023.md;
  data/film_alignment_mountain2025.csv 34 anchors; data/race_dressing_mountain2025.csv 218 rows - 67 confirm the 2023
  audit, 81 new). SEEN - Guthrie's white tops are whitewashed coping, not bales; the Gooseneck's black row is wrapped
  bales; no white marker posts on the right at 43,770-44,580 (the rule draws one every 50 m); right posts run on to
  about 47,420; left red-banded posts 50,640-52,320 and 53,270-54,170. Hickman - a third witness for dressing and
  edges only (camera turned on the rider at 3.9-6.3 km); 15 anchors PROPOSED, not applied. Dressing rows passed to T-105.
- 2026-12-19 11:40: blind second reading done (docs/film-anchor-second-reading.md, data/film_anchor_second_reading.csv;
  125 readings by 7 blind readers, 19 tie-breaks). 51 of the 68 proposed anchors have two readings (2023 26, car 23,
  Harrison 2), median difference 3.4 m (2023) and 2.4 m (car). Keep 790.7 s = 38,592; retire the other 7 and the car's
  1699.6 s = 29,615. Unsettled - Glencrutchery Road P186-P191 (needs a count of side roads from the Dip exit), 2023
  P036, P048, P049, the replacement for 468.7 s = 22,446. Car film lead is 8-18 m (audit had 4-8 m). NOT applied.
  Next - one platform session applies the 51 with the retirements, alone - it moves about 2,300 rows of the roadside,
  race-day and paint surveys by over 10 m, and the files keyed to them must move with them (data/kerb_form_survey.csv,
  data/race_dressing_audit.csv, data/ground_strip_survey.csv, junction_fixes and config rows keyed by film station).
  It waits until T-105 slice 2 and T-109 step 2 are merged, so no session is placing things from rows that then move.
- 2026-12-19 11:45: the April 2025 360-degree lap aligned and read (docs/film-lap360-2025.md). 197 anchors from map
  points only, error between anchors about 10-20 m (40-50 m mid-gap on the Mountain); Signpost is 3,632.5 s (the
  3,594 s anchor is Cronk-ny-Mona); the tram crossing is at 49,644. Not filmed - Ramsey 38,144-38,550 and the last
  196 m. Ground strip of both sides every 10 m (556 rows, blind re-read - footway or not differs at 8 %). Mountain
  centre line, posts and edges 43,400-54,800 (281 rows). Findings passed to T-107, T-011, T-084.
- 2026-12-19 12:19: Glencrutchery Road settled by a direct count in three films (docs/film-glencrutchery-count.md). The
  second reading was right - the checked anchor 1258.9 s = 60,358 (2023) is Second Avenue (60,194), one junction early,
  from a hedge recess at 1253.6 s read as Hillberry Green; rows between 1255 and 1263 s are up to 150 m out. Retire
  it; PROPOSED 1254.35 = 60,039, 1256.5 = 60,104, 1258.6 = 60,194, 1261.3 = 60,349, 1262.2 = 60,404, 1263.1 = 60,462,
  1265.3 = 60,600 (low-med). Keep 1252.7 = 60,009 and 1264.4 = 60,538. To go in with the 51 in the one platform change.
- 2026-12-19: claimed by film-anchors (Opus agent)
- 2026-12-19: released: film-anchors b783c48 merged (1f58081, 859 tests) - 50 anchors applied (2023 26 + 6 Glencrutchery, car 22, Harrison 2), 10 retired, survey rows re-placed (roadside 2,011, race day 630, paint 635 rows over 10 m), 638 keyed data entries and 79 config numbers moved with them (tools/film_rekey.py, ledger data/film_rekey_t108.csv, undo restores). Locks - roadside 31 to 37, paint 7 to 48, race day 12 to 17. merge --dry-run 0 rows against the 0.40.7 junction list (2 paint rows against the main checkout's stale build/lap of 15 Dec - run it only against a current junction list). To prove on its own lap (0.40.10) - film check within 0.5 point, give-way lines on their junctions, RaceSurface and AI lap unchanged, new walls_on_pad rows at 38,846 R and 58,546-58,587 L expected. NEXT SLICE - apply car P105 (1700.12 s = 29,568, Quarry Bends still +51 m), the 2023 film at the Jubilee Oak now +17 m, Glencrutchery paint holds of 14 Dec (release after the lap is read), the 15,450 give-way, Kirk Michael kerbs partly re-keyed, tree_kinds.csv, then the 5 m re-read of villages, junctions and corners
- 2026-12-19: ready. Lap 0.40.10 read (CHANGES_v0.40.10) - sign pairs level, film check 97.31 pct, 55 station-sides left agree. FAULT for the next slice, first - Glen Auldyn Road mouth walled across at 36,870-36,892 R (car row 2080.2 s starts a second early, now 36,866; 2023 has no anchor 36,396-37,600 and reads the mouth 18 m late). Then the 16 clusters in the CHANGES, the pier pair 28,706 R, the fence double 58,290-58,320 L, wall 38,842 R, Glencrutchery avenue give-way lines, car P105, Jubilee Oak, Kirk Michael kerbs, the 5 m re-read
- 2026-12-19: claimed by film-anchors-2 (Opus agent)
- 2026-12-19: released: film-anchors-2 8649522 merged (slice 2) - five twice-read anchors (2023 Glen Auldyn 747.95 = 36,890, Jubilee Oak, Ballaugh farm track; car P105; Harrison Hillberry Green), row ends read again at 15 mouths and in 6 clusters, tools/film_mouth_ends.py (121 rows listed, 49 read), ledger passes 2-4. Milntown mouth - the wall across it is the map bridge's right parapet (landmarks.py), handed to the objects session with the proven patch. Left - Bernahara P118 (third reading), 69 rows at service and track mouths unread, pier pair 28,706 R, fence double 58,290-58,320 L, Kirk Michael kerbs, tree_kinds.csv, Glencrutchery paint holds (Chris's decision), 38,842 R mouth 8 m late (edge), film_rekey prove not pass-aware. Weak - the Harrison anchor moves the Nook's rows about 17 m
- 2026-12-19: ready. Lap 0.40.13 - slice 2 shown - film check 97.19 to 97.24 %, height misses 24 to 21, lone pair 28,706 R gone, the Nook unchanged to the eye. Faults for the next slice - garden wall lost at 30,460 R with its pier pair lone at 30,477 R; filling-station fence 4,250 L; hedge gone 4,290 R; check against the films the gate at 28,332 R and piers 28,317 R, 28,578 L, 29,520 L (all gone); the 2023 anchor at the Bungalow's rails (1,028.6 s = 49,644)
- 2026-12-19: claimed by film-anchors-3 (Opus agent)
- 2026-12-19: released: Slice 3 merged 19 Dec 21:15 (fe123c6, 985 tests) - anchors 2023 1028.60 s = 49,644 (the Bungalow's rails, was 35 m short) and 619.17 s = 30,462 (Ballacaley Road's mouth); ledger pass 5; the Bungalow's 2023 rows 49,500-49,760 locked at their 0.40.13 stations (16 roadside, 21 race-day, 18 paint) and 43 other paint rows locked so the road paint is unchanged. 30,460 R - no wall was lost, the garden wall ends at its last pier (2023 619.05 s), the lone pair came from a drive row that is the lane's mouth 13 m late, rows corrected. Gates and piers gone in 28,100-29,520 all read as right in the films bar a galvanised gate near 28,340 R dropped by gate_dedupe_m (edge lane). 3,860 R and 28,570 L row ends corrected. track.obj differs at Sulby 30.2-30.75 km in the left verge, pavement and mouth meshes (roadside rows moved 1-5 m), RaceSurface identical. Lap 0.40.15 must show - no lone pair at 30,473-30,477 R, gates at 28,319 R and 28,409 L, film check within 0.1 of 97.24, the Bungalow as built. Left - the Bungalow's race-week items stand 20-35 m early under the new anchor (to the objects lane), Bernahara, fence double 58,290-58,320 L, prove pass-aware, houses 0.6-1.2 m from the edge at 30,440-30,450 R, the cream house 3.9 m back at 29,450 L, the filling-station fence 4,250 L (no film row draws it)
