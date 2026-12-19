---
id: T-108
title: Film reading round 2 - placements fixed, then villages, junctions and corners re-read at 5 m from full-size frames with two witnesses
lane: platform
sections: [all]
priority: 1
status: ready
depends: []
owner:
branch:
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
resolution (640 px sheet frames could not read Governor's ring markings), view (Harrison's fairing hides the roadside
in 56-62 % of frames). So:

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
