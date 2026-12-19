---
id: T-107
title: Map attributes the build does not read - the course's own sidewalk tags, named and registered buildings, small kinds
lane: edge
sections: [all]
priority: 2
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: the film frames at the disagreements, then the lap
updated: 2026-12-19
---

## Objective

Chris, 19 Dec, about 10:00: "Are we making maximum use of the good mapping data we have?" MEASURED the same morning by the
coordinator: everything in the raw OpenStreetMap extract (`work/refpack/osm/iom.osm.pbf`, 17 Dec) within 30 m of the
course, against what `pipeline/` reads (scripts in `work/map_audit_t107/`, private; they need `osmium`, installed outside
the project). The build reads the map through Overture (release 2026-11-18), which keeps the geometry and drops most tags
on road ways. Used already: the road line and arms, 847 building outlines, 227 wall, fence and hedge lines, land use and
cover, water, single trees (40) and tree rows, bus stops (111), crossings (130), signals, lamps, post boxes, benches,
memorials, milestones, speed limits, place names. **Not read:**

1. **The course's own `sidewalk` tags**, per side: 43.0 km of the left and 46.6 km of the right carry one (pavement
   18.6 / 25.7 km, explicitly none 24.4 / 21.0 km). Against the film ground strip (`data/ground_strip_survey.csv`) they
   agree on 76-81 % of the two-film rows; on the one-film rows only 72 % (L) and 41 % (R): **14.6 km of the right side is
   "none" in a one-film row where the map says pavement** (longest: 17,200-18,750, 4,470-5,750, 19,190-20,330,
   13,090-14,150, 14,570-15,360, 2,980-3,770, 16,400-17,150, 21,210-21,840; a drawn footway line lies 1.5-4.5 m from the
   course in the four runs checked). The car film reads the right side across the road, and part 2 of T-011 found exactly
   this fault. Not yet known which is right at each run. Where the tag is `yes` (10.9 km, no separate footway line drawn)
   the old map rule could not see the pavement at all; where it is `no` the rule need not guess from buildings.
2. **Building names and the register:** of 847 buildings within 30 m, 85 carry a house name, 58 a name, 37 an amenity,
   18 a registered-building reference with a link to the Government's register entry. Only 10 carry a storey count and
   9 a roof shape, so the map cannot give facades: the films do. The names are a checklist against `config/landmarks.yaml`
   (the "famous house on the way to Ramsey" is none of these, Chris 19 Dec; it stays deferred: Elmville 28,999; Ballacowell 30,704; Kella Mills 31,755;
   Brookdale, Brookville 31,800; Ballahowin 32,173; Riverside 32,298; The Rectory 35,308; The Elms, Briarfield, The
   Beeches 37,740-37,810; The Auburns 37,989).
3. **Small kinds never drawn:** cattle grids (49,645 and 49,648 at the Bungalow, 52,223), the tramway's level-crossing
   nodes at 49,641-49,646 (T-104), traffic calming near 127, 4,181, 7,498, 23,103, 23,572, 30,970 (9-27 m off, probably
   side roads), `maxspeed:conditional` (race-week limits, 5.2 km), `incline=12%` (649 m).
4. **Freshness:** Overture's snapshot is a month older than the extract; no difference counted yet.

Do 1 first: read the tags into the ground-strip rule as a third witness (never above a two-film row), and recheck the
film at each run where they disagree with a one-film row.

## Start from

`pipeline/ground_strip.py`, `docs/pavements.md` ("What is left"), `data/ground_strip_survey.csv`, T-011;
`tools/map_sheets.py` (reads the extract with `osmium`); `work/map_audit_t107/sidewalk.py` (way direction against the
course decides left and right). ODbL: data (c) OpenStreetMap contributors, credited already.

## Acceptance

- A committed data file of the course's sidewalk tag per 10 m and side, with the way id, and a switch for its use (false = 0.40.6)
- Every disagreement run over 100 m with a one-film row: film frame looked at, verdict, survey row corrected or the tag marked wrong
- The named and registered buildings within 30 m listed against the landmarks, with the ones the model lacks or draws as a plain block
- Validated by: the film frames at the disagreements, then the lap

## Log

- 2026-12-19: opened by the coordinator from Chris's question and the audit of that morning
- 2026-12-19 11:45: third witness (360-degree lap, data/ground_strip_lap360_2025.csv) - on seven of the eight right-side
  runs the map's footway is right (17,200-18,750, 4,470-5,750, 13,090-14,150, 14,570-15,360, 16,400-17,150; about two
  thirds of 19,190-20,330 and 2,980-3,770); at 21,210-21,840 the one-film row is right (no footway). The film agrees
  with the map's sidewalk tags on 94 % (L) and 86 % (R), and sees a footway where our survey says none on 7.8 km (L)
  and 11.1 km (R). Rule to choose - the 1.0-1.3 m tarmac strip behind a low kerb in the country (L 22.9-35 km) - footway
  or kerbed edge strip.
- 2026-12-19: ready. item 1 done inside T-011 part 3 (the sidewalk tags read into data/map_sidewalk_tags.csv, 209 runs, a witness in the ground-strip rule). Items 2 to 4 open (building names as a checklist, cattle grids and the tram crossing nodes, freshness)
