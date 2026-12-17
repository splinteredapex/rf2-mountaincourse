# Focus areas: one element per session, from the centre line outwards

16 Dec 2026, Chris: "Targeting one element of the model has really stepped up quality." And: the list "works from the
centre line of the road outwards, such that we prioritise our work, quality, realism, level of detail outwards from
that point."

**The rule.** What is nearer the centre line comes first, gets the finer detail, and gets the larger share of the frame
budget. When two jobs compete, take the inner one. When the frame rate is short, take detail from the outside in.
A ring need not be perfect before the next one starts, but an outer element should not look better than an inner one.

The stone walls session (`docs/stone-walls.md`) is the pattern: one element, the whole lap, finished.

## How to ask

> Evaluate our **[element]**. [What looks right, what looks wrong.] Improve our knowledge of it around the circuit from
> the films, and remodel where necessary. We're aiming for maximum realism.

Say what already looks good as well: "the textures are good, the shape is wrong" kept the walls session on the right
problem.

## The rings

Distances are from the road edge: the average of the 2023 film survey's set-back classes, read by eye, so ESTIMATED.
Amounts are from the same survey, both sides of the road added together.

### Ring 1: the road

| Element | Covers | Can it start now? | Start from |
| --- | --- | --- | --- |
| **Corner shapes and line** | Entry, apex and exit of the bends | Better with Chris's list of places that feel wrong | `real-world-data-plan.md`, `reviews/road-shape-v16s.md` |
| **Bumps, crests and jumps** | Ballaugh, Ago's Leap, the Mountain's crests | **Crests and dips measured and in (17 Dec)**; 29 short bumps with their own size too | `car-run-20261216.md` |
| **Camber and banking** | Crossfall through the bends | **25 bends banked (17 Dec)**; 33 more wait for circle and parked recordings | `car-run-20261216.md`, `crossfall.md` |
| **Road width** | Narrow and wide stretches | Yes, from the 2022 car film; tape measurements to confirm | `real-world-data-plan.md` A4 |
| **Road surface** | Tarmac, patches, joins, wear | Rated highly: only for a stated reason | `road-age.md`, `textures.md` |
| **Road paint** | Centre and edge lines, lettering | Rated highly: only for a stated reason | `road-paint.md` |

### Ring 2: the road's edge (0 to 1 m)

| Element | Covers | Why | Start from |
| --- | --- | --- | --- |
| **Junction mouths and side roads** | Corner shape, give-way lines, the road beyond | About 160 in the film, opening straight off the road; corner shapes rest on a rule | `scenery.md` "Junctions and side roads" |
| **Kerbs, gutters and pavements** | Kerb kinds, dropped and painted kerbs, drains, footways | Every village and Douglas; kerbs have looked black in the game | `real-world-data-plan.md` part 2 |
| **Verges and ground cover** | Grass, long grass, weeds, dirt at the tarmac's edge | In view for most of the lap, and plain | `scenery.md` "Rough verges" |

### Ring 3: the first thing that stands up (about 1 to 2 m)

| Element | Distance, amount | Why | Start from |
| --- | --- | --- | --- |
| **Grass banks and cuttings** | 0.9 m, 22 km | Nearest of all, and the reviews keep finding them too smooth | `scenery.md` "Edge faces v2"; branch `staging-0.36` already reworks them |
| **Hedges and shrubbery** | 1.0 m on banks, 1.7 m alone; 45 km together | The most common edge on the lap; often a flat wall of leaves | `scenery.md` "Near-field hedgerow foliage", "Manx banks" |
| **Bridges** | 0.9 m, 1.2 km | Few, but at corners people know | `landmarks/` |
| **Stone walls** | 1.2 m, 14 km | **Done 16 Dec 2026.** Open: about 2.1 km where the films show a wall and the model has none | `stone-walls.md` |
| **Painted and garden walls** | 1.2 to 2 m, 4 km | Rendered, white, brick and low garden walls in the villages | `stone-walls.md`, `scenery.md` "White walls v2" |
| **Trees at the roadside** | 1.1 to 1.6 m | Trunks, and the crowns over the road at Braddan, Glen Helen and Sulby; simple close up, and a large frame rate cost | `scenery.md` "Near-road trees", "Tree form v2" |
| **Gates, drives and gateposts** | 1.5 m, about 250 | Field gates, house drives, piers | `data/roadside_survey.csv` openings |
| **Race barriers and padding** | 1.9 m, 5 km | The rider looks straight at them at the corners | `corner-boards.md`, `dressing.md` |

### Ring 4: just behind the edge (2 to 10 m)

| Element | Distance, amount | Why | Start from |
| --- | --- | --- | --- |
| **Poles, lamps and wires** | Lamps 2.3 m; over 200 in all | They set the rhythm of the road | `pole-audit.md`, `furniture-audit.md` |
| **Fences and railings** | 2 to 4 m, 7 km | Post and wire, timber, railings | `scenery.md` |
| **Road signs** | 3.1 m, about 250 | Seven direction signs still unread | `signs.md`, `direction-sign-audit.md` |
| **Pubs, shops and public buildings** | About 5 m | What regulars recognise; branding is allowed | `landmarks/`, `model-makeovers.md` |
| **Houses and front gardens** | About 5 m | Form, windows, doors, roofs | `scenery.md` "Village fronts" |
| **Woods behind the road** | 6 m and more | Woodland floor, the depth behind the first trees | `scenery.md` |

### Ring 5: beyond (over 10 m)

| Element | Covers | Start from |
| --- | --- | --- |
| **Fields and the Mountain's moorland** | Heather, pasture, field walls, open skyline | `scenery.md` "Mountain look v2" |
| **The distance** | Hills, far hedges and woods, the sea | `far-view.md` |
| **Race-day life** | Crowds, marshals, flags, parked cars | Off until Chris asks |

### Across every ring

Light, shadow and weather (`lighting-test.md`, `pbr-materials.md`); sound (`sound.md`); frame rate (`performance.md`,
`fps-run.md`). Lighting and frame rate need Chris in the game.

## Next, by the rule

1. **Bumps, crests and jumps**, then **road width**: ring 1, and both can start without new data.
2. **Junction mouths**, **kerbs**, **verges**: ring 2.
3. **Grass banks** (once `staging-0.36` is merged), **hedges and shrubbery**, **roadside trees**: ring 3.

Camber and corner shapes go to the front as soon as Chris's laps or list arrive.

## One place at a time

The other way to narrow a session: one place, everything in it, still from the centre line outwards. `landmarks/` has a
page for each of 26 places, from the Grandstand to Signpost and Governor's.

## For the session

- Look at the model first, beside the films, and say what is wrong before changing anything.
- Record what the films show, run by run, in one file in `data/` (SEEN), and keep a rule for the rest (ESTIMATED).
- One generator module, one switch, tests, one doc page. Compare renders with frames of the same place.
- Give detail by distance: the nearest metres get the geometry; the same element across a field stays plain.
- Test on sections with a scratch config (1.2 km or longer: shorter ones crash the terrain code), then one lap test
  build in its own folder. Never overwrite `build/lap`.
- Mark the element done here and update the handoff.
