# Chris's standing decisions

One row per decision that outlives a build. Newest first within each group. When a decision replaces an older one,
say so in the row and strike the old row through instead of deleting it. The rules that follow from these are in
`CLAUDE.md`; where the two differ, `CLAUDE.md` is what sessions follow, so fix the difference at once.
Compiled 15 Dec 2026 from `CLAUDE.md`, `docs/knowledge.md`, `docs/cloud-knowledge.md` and the handoff log.
Card-level choices about one place (a wall, a sign, a crowd) are in the findings and the data notes, not here.

## Direction and priorities

| Date | Decision | Status |
| --- | --- | --- |
| 20 Dec | **A raised kerb is likely painted black and white, not plain with a broken white line beside it** (message, 07:44): "I think we're confusing black and white painted kerbs for a broken white painted line at the edge of the road in a lot of places. It's very hard for you to see from the onboard footage. As a general rule, if we're modelling a raised kerb, it's likely that it has black and white paint, rather than a broken painted line next to it." Where the build stands a raised kerb and the survey read a broken edge line along it, the kerb is painted and the line is not drawn; dashes across mouths, gateways and laybys stay (T-135) | Current |
| 19 Dec | **The "famous house on the way to Ramsey" is Bishopscourt** (message, 22:30, with a map screenshot of Bishopscourt Glen). Built as its own landmark task (T-112) | Current. Ends the deferral of 19 Dec morning |
| 19 Dec | **Photo-texture trial** (card, 22:28, after driving another author's course: "the texture usage is much better ... more photography"): CC0 photographic textures tried off the road on one stretch, judged on before/after renders. The road surface and road paint stay as they are. His own photos stay observation-only | Current (T-113) |
| 19 Dec | Jim Pearson's TT course (installed in the normal rFactor 2) is compared by driving it in the normal game; it is not unpacked into ModDev. For looking only: nothing from it is copied | Current |
| 19 Dec | `main` stays as it is until 1.0: it is brought up to date at the first Sim Centre release, when Chris names it. Pull request #8 (grip-and-events into main) stays open as the route; the eight stale ones (#1-#7, #13) were closed on his card | Current |
| 19 Dec | The far sea keeps its colour (he likes it into Kirk Michael); whether it reads wrong from Kate's Cottage and the Creg, where the films show it dark and hazed, is judged on the next drive | Current, until that drive |
| 18 Dec | No shrubs over the Mountain: "they're popping in too much and not adding much value" (after the drive of 0.39.1). Replaces T-039's longer draw distance; the moor keeps its ground colour (T-076) | Current |
| 18 Dec | The Nook lane and Governor's Bridge are closed to the public: never ask for a car pass there; the lane stays ESTIMATED until a map or other source measures it | Current |
| 18 Dec | **The Nook to Governor's Bridge: move the course onto the lane** (Old Bemahague Road, the real race road, 6-25 m west of the A18 for about 290 m). His car laps of 13 and 16 Dec drove the main road (A18) there, so the measured heights belong to the A18, not the lane | Current (T-037). A road-line change with its reason in `docs/windows-findings.md` |
| 19 Dec | **The country's narrow kerbed tarmac strip is a footway** (message, about 14:00): "Keep the narrow kerbed strip as a footway". The 1.0-1.3 m tarmac strip behind a kerb on the country stretches (left about 22.9-35 km, much of the right; 3.5 km left and 8.8 km right on the estimate) is drawn as a narrow pavement, not grass (`scenery.pavements_film.contested_strip`, `docs/pavements.md`) | Current (T-011 part 3). Confirms the coordinator's default of 13:05 |
| 19 Dec | **Painted kerbs are raised and solid, at real height** (messages, about 11:00 and 11:45): "Lots of the black and white kerbs show flat in our renderings but they're actually painted raised kerbs in real life, so we need to verify that", then, the film check done (`docs/kerb-form.md`: 13.5 of 14.6 km on raised kerbstones), "Make the raised kerbs solid at real height". Kerbs are in collision at the height the films show (0.12 m typical, 0.15-0.17 m at the Gooseneck and Governor's); none lowered or made visual-only for drivability | Current (T-109). Replaces the flat kerb paint on the tarmac |
| 19 Dec | **Race-week circuit dressing everywhere the films confirm it** (message, about 09:25, updating the card above it by twenty minutes): "let's add race-week dressing everywhere films confirm it exists. The only thing I don't want at the moment are crowds, campsites and cars etc. but we should add barriers, marshall huts, tyre walls, and bales (not an exhaustive list) wherever we're confident they exist". Card, about 09:50: marshal figures, flags and bunting stay off too ("None of them yet") | Current (T-105). Narrows 15 Dec "race-day life off" to people, campsites and vehicles; `CLAUDE.md` Priority 5 rewritten |
| 19 Dec | **Junction mouths closed in race week stay closed, drawn as the race film shows each place** (card, about 09:15: "Race week, done properly"): at Ballacraine (A1, A3), Ballaugh Bridge (the Raven's corner), Sulby and the Bungalow (49,640-49,670 R) the rows of yellow crowd barriers and bales are replaced by what the race film has there (for example the blue padded barrier at the Raven's corner); not the open-road mouths of the 2022 car film | Current (T-056). Builds on 18 Dec, next row |
| 18 Dec | **Race boards and barriers at junction mouths stand where the race film times them** (0.38.0, `race_day.mouth_fixes`), not across the whole mouth and not removed | Current (T-056). Refines 15 Dec "barriers and padding stay" |
| 18 Dec | **Junctions in race trim:** the painted mini-roundabout discs stay; kerbed refuges and splitter islands the race film shows lifted (Quarterbridge 1,964 m, Kirk Braddan 2,745-2,770 m, Signpost approach) are recorded, not built | Current |
| 18 Dec | **Vertex colour: if the game looks too dark or wrong, try `AlbedoOverlay` first**, then `"@Null"` (as 0.36.0) | Current (T-053) |
| 18 Dec | Selborne Drive's adverse tilt waits for a clean recorded pass both ways; no change from one pass | Current |
| 17 Dec | **The road feels very good (0.36.0, driven): nothing immediate to do there.** Next: real-life junctions that feel like junctions, trackside foliage, and distant views from the Mountain ("critical for immersion") | Current. Moves the 15 Dec priority on from the road to its surroundings. Mountain views are an exception to centre line outwards |
| 17 Dec | Nothing outside git is copied elsewhere, and that is accepted | Current |
| 17 Dec | **Grip zones stay** (slippery, high-grip and damp stretches from the films and guides): the exception to the rule below, until something measures grip | Current |
| 17 Dec | **Measurement before driver notes for the road itself**: the notes are mostly from bikers and we race four-wheeled cars of varying types and speeds, so they are not valid for road design. They may say where to look | Current (rule in `CLAUDE.md`). Guide-only bumps, cambers and bumpy stretches removed the same day |
| 17 Dec | **The 29 measured short bumps are on, marked provisional**, though two of the four test marks set beforehand were missed, until another lap confirms them | Current. Replaces bumps sized from a g at an assumed speed. Record: `docs/car-run-20261216.md` 1b |
| 17 Dec | **Measured crests and dips replace the guessed ones** where the car measured the road, the approved Barregarrow, Crosby and Ballacrye shapes included; Ballaugh Bridge keeps its filmed jump | Current (`docs/car-run-20261216.md`). Replaces 12 Dec E1 and E2 and the Ballacrye row of 13 Dec |
| 17 Dec | **Bank the 25 clearest measured bends**; the 33 weaker ones wait for better data | Current |
| 17 Dec | Bend below Kate's Cottage tightened to the measured radius (143 m) | Current. Replaces the 12 Dec ease there |
| 16 Dec | **One element of the model per session** (stone walls, trees, junctions ...), across the whole lap, finished before the next: broad sessions gave weaker results. The list: `docs/focus-areas.md` | Current |
| 16 Dec | **Priority runs from the centre line of the road outwards**: work, quality, realism and level of detail. Same direction as the 15 Dec priority (the road, then the trackside), now for every element | Current (`docs/focus-areas.md`) |
| 15 Dec | No restart: **rebuild the foundation** (road line, heights, camber incl. banked bends, width) from real-world data, keeping the pipeline, surveys and export; prune settled switches | Current |
| ~~15 Dec~~ | ~~**Hold 0.36.0** and fold it into the first build with new geometry data~~ | Done: taken off hold 17 Dec with the measured road in it |
| 15 Dec | **LiDAR ruled out:** quoted GBP 7,000 by the mapping team. Ask again about the large-scale maps, aerial photos and the TT mobile-mapping survey (only the LiDAR was quoted). RTK: phone laps first, then decide | Current. Confirms 10 Dec "no paid LiDAR" |
| 15 Dec | Ask the Government mapping team for LiDAR, large-scale mapping, aerial photos and the TT mobile-mapping survey (draft `docs/enquiry-mapping-2026-12.md`; Chris sends) | Current. Reopens 10 Dec "no paid LiDAR": decide on price |
| 15 Dec | RTK receiver: phone laps first; decide after the mapping team answers | Current |
| 15 Dec | Trace road edges into OpenStreetMap at junctions and Chris's listed places only | Current |
| 15 Dec | Street View: Chris's screenshots as reference only (never committed, nothing traced, source noted); his own photos preferred | Current |
| 15 Dec | Framework of the 15 Dec review adopted (short CLAUDE.md and handoff, docs index, decisions, changelog, `docs/changes/`) | Current |
| 15 Dec | Immediate focus: more real-world data to get the course right; then the immediate trackside environment | Current (`docs/real-world-data-plan.md`) |
| 15 Dec | Race-day life off by default (crowds, marshals, campsites, flags, cars, bunting, sheep): "not adding any immersion due to their low quality" | Current for people, campsites and vehicles; narrowed 19 Dec (fixed race-week dressing the films confirm is on). Replaces 7 Dec "built in race trim" for those items; race barriers, boards, padding and flag panels stay |
| 15 Dec | fps: the rigs' projectors are 120 Hz; a steady 60 fps is pass/fail, 120 the aim | Current |
| 15 Dec | No standard set of renders after a build | Current |
| 14 Dec | New realism features ship on, each behind its own switch; stack many into a build; dial back after the fps run | Current, except race-day life (above) |
| 14 Dec | No Blender export or ModDev install unless Chris says he is ready to test | Current |
| 13 Dec | Keep building when a build is ready, even if he cannot drive it yet | Current |
| 13 Dec | Load time is not critical (even 5 minutes); the 20 s pass mark is withdrawn | Current |
| 13 Dec | Texture budget 3 GB (was 1 GB, before that 256 MB) | Current |
| 13 Dec | Target a consistent 60+ fps; photo-realism phase approved | Superseded in part: fps by 15 Dec; the look pass is no longer the first priority |
| ~~11 Dec~~ | ~~Photo-realism look pass (Loch Drummond as the benchmark) is top priority~~ | Superseded 15 Dec by the real-world-data priority |
| 8 Dec | Triangle and object budgets kept (1.5 M, 1,200 per 180-degree view) | Current |
| 7 Dec | The Sim Centre rigs are triple screen: frame rate counts as much as looks | Current |
| 7 Dec | The track is for cars, not bikes; AI pace anchored to a road-car lap | Current |
| 26 Nov | rFactor 2, for The Sim Centre; the mod is "Snaefell Mountain Course", no "TT" in any name | Current |
| 26 Nov | Data-driven: generated by script, everything placed by station and offset, hand-made assets a separate layer | Current |

## How the work is run

| Date | Decision | Status |
| --- | --- | --- |
| 19 Dec | **Up to three element sessions** (card, about 17:45): the third only in a lane nobody is writing in; back to two if a lap build fails or slows. Lap builds and Chris's drives stay the bottleneck. Replaces "up to two" of 17 Dec | Current (`CLAUDE.md`) |
| 17 Dec | **One coordinator and up to two element sessions**, each with one claimed task in its own worktree; work split by files (five lanes), not by place | Superseded 19 Dec for the number of sessions (three); the rest stands |
| 17 Dec | **The task register is one file per task in `docs/tasks/`**, not GitHub Issues or one shared table; `validated` needs a measurement or his drive | Current |
| 15 Dec | Housekeeping after every build, at session start, and under 60 GB free | Current (`CLAUDE.md`) |
| 15 Dec | New sessions more regularly, working from the files | Current (framework review) |
| 13 Dec | Decisions on question cards (AskUserQuestion), recommended option first; replaces the "For you" list here | Current |
| 13 Dec | ~~One session on the gaming PC does everything~~; branch `grip-and-events`; never merge a pull request | Sessions: replaced 17 Dec. The rest is current |
| 13 Dec | Versions major.minor.patch; v16x became 0.17.0 | Current |
| 13 Dec | GitHub releases only for milestones he names | Current |
| 13 Dec | Patch builds get no full review | Current |
| 12 Dec | Sub-agents and reviews default to Opus; Fable only for the biggest challenges | Current. Replaces 10 Dec "every build gets a Fable review" |
| 10 Dec | A review after every build, ending with the delta to the north star | Current (minor and major builds) |
| Dec (date not recorded) | When he is away or asleep: keep going on safe recommended defaults, queue the cards | Current |
| 6 Dec | "Take autonomous ownership where you can": decide and proceed; ask only for what only he can do | Current |

## Sources and evidence

| Date | Decision | Status |
| --- | --- | --- |
| 17 Dec | **The session finds and fetches further source material itself** (maps, photos, films), within the source rules; Chris is asked only for what it may not or cannot get | Current (T-050) |
| 13 Dec | No Mapillary. He sends screenshots (Street View, aerial) of a place when something looks wrong | Current. The terms question for Street View is open (framework review, card 5) |
| 13 Dec | Real branding along the course may be reproduced (he has permission): pub, brewery, shop and venue signs, grandstand and tower branding. Named since: Spar, EVF, Manx Petroleum (14 Dec) | Current |
| 11 Dec | Partner logos already in `assets/hoardings` may stay in the public repo | Current. New partner art stays in `private/` |
| 11 Dec | The onboard films are the primary source for the roadside; continuous survey per side | Current |
| 11 Dec | A modern look the films agree on (2016 to 2026), not strictly 2025 | Current. Loosens 10 Dec "reference year 2025" |
| 10 Dec | No paid LiDAR: heights from free data, corroborated | Confirmed 15 Dec (quoted GBP 7,000) |
| 8 Dec | Partner brands gave permission for their logos on hoardings (`config/hoardings.yaml`); logos and boards stay out of the public repo | Current |
| 7 Dec | All riders whose laps were shared agreed to their use; the recordings stay private | Current |
| 6 Dec | Use every data source that is legally acceptable | Current |

## The model

| Date | Decision | Status |
| --- | --- | --- |
| 15 Dec | Paint moves near his holds (2.8-3.5 km, 59.4-60.3 km) approved; no rule-made people where both films show nobody; clipped hedges where any film shows them, coping only where seen; reproduce the Signpost hand-in-shield | Current |
| 14 Dec | Signs only where a film confirms them (direction signs, then all rule-made signs) | Current (`docs/sign-audit.md`, `docs/direction-sign-audit.md`) |
| 14 Dec | TT corner boards only where filmed, in the 2023 design; house brands on boards at the iconic corners, film sponsors not reproduced | Current |
| 14 Dec | Moor brightness: leave it, judge in the game (`moor_value` off) | Open: not yet judged |
| 13 Dec | Reshape the road at Braddan for the island | Current |
| 13 Dec | Height profile lag fix and his car runs join the heights | Current (`docs/car-run-20261213.md`) |
| 12 Dec | Race-day barriers follow the films, run by run | Current. Replaces 7-8 Dec "yellow crowd barriers at openings" |
| 12 Dec | Road wear by road type: plain in the country and on the Mountain, patched in villages | Current |
| 11 Dec | Start line moved to the 2025 film's place; widths by the majority of films; kinks smoothed; four bend eases | Current |
| 11 Dec | Bales become sheeted barriers and boards; 16 painted kerbs added | Current |
| 10 Dec | Road age follows the real road, from dated sources | Current. Replaces 8 Dec "realistic wear, not matched" |
| 8 Dec | Keep the road paint, the road surface and the driving line: the driver rates them highly | Current (rule in `CLAUDE.md`) |
| 8 Dec | No time-of-day work (players choose it); mist on the Mountain is wanted | Current |
| 8 Dec | Loading screen wording: "37¾ miles", 1,385 ft, lap record to three decimals, "Created By" SplinteredApex, "Hosted By" The Sim Centre | Current |
| 7 Dec | Textures with no visible tiling; shaded, slow-drying road changes wet grip only | Current |
| ~~7 Dec~~ | ~~Built in race trim: bales, air fences and race-day items by default; crowds at realistic density~~ | Superseded 15 Dec for race-day life; barriers and padding stay |
