---
id: T-050
title: Reference pack for what the films cannot show
lane: coordination
sections: [all]
priority: 1
status: merged
depends: []
owner:
branch:
needs_chris:
validated_by: the tasks that use it
updated: 2026-12-17
---

## Objective

Chris, 17 Dec: the session owns finding any further source material. The films cover the road and its edges well. They are weak on junction layouts seen from above, side roads, building fronts, entrances and wide views.

## Start from

- Rules: `docs/data-sources.md`, `docs/photo-sources.md`. No Mapillary. No Google or Bing imagery fetched or traced into the track. Nothing copied into the model unless its licence allows
- **Map:** a fresh OpenStreetMap extract (ours is the 18 Nov release): kerbs, islands, arms, signals at the seven junctions. The public query server gave errors on 17 Dec: use the Geofabrik extract
- **Photos:** Wikimedia Commons by location (asked too fast on 17 Dec: go slowly) and Geograph, for St Ninian's, Black Dub, Glen Helen, Milntown, Parliament Square and the Mountain views
- **Views:** the height data we hold plus Sentinel-2 colour, to list what is really in sight from 10 Mountain viewpoints
- **Aerials Chris already sent:** Quarterbridge and Braddan, in `work/aerials`

## Acceptance

- [ ] A page per junction and building in `work/` with what was found, its licence and date; a register row in `docs/photo-sources.md`
- [ ] What is still missing is listed, with the smallest ask of Chris
- [ ] Validated by: the tasks that use it

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-17: claimed by coordinator
- 2026-12-17: merged. Done: work/refpack (private) holds a fresh map, 12 junction plans, 243 lap sheets (tools/map_sheets.py), 109 licensed photos with credits and a sheet per place (README.md there), Mountain sight lines and height tiles for the land across the sea. Register row in docs/photo-sources.md; findings in T-029, T-033 to T-037, T-044 to T-047. Still thin: St Ninian's school front, Black Dub (one photo), Signpost and the Nook (old photos). Smallest ask of Chris: none needed now; the films cover those. The mapping email (T-027) would do more than any photo
