---
id: T-111
title: The Conker Fields and the K tree, 35,650-36,100 m
lane: road
sections: [3B]
priority: 1
status: checked
depends: []
owner:
branch: conker-fields
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-20
---

## Objective

Chris, 19 Dec 2026, after driving another author's version of the course: "there's a tree with a K on it, shortly after
ginger hall. Where is it and do we have this bit modelled?" The K tree stands in the Conker Fields, the parkland
stretch after Lezayre church and before Milntown: a mature tree at the left kerb with a white K painted on its trunk,
which warns riders of the kerb that juts out there. Lap 0.40.14 at 35,880 m has the footway, a plain kerb, a wire
fence and small generic trees on the left and a clipped hedge on the right. The films show: a black-and-white kerb on
the left (2023 onboard 728.0-728.8 s, lap 35,866-35,911; plain grey in the April 2022 car film, so race week), a
timber park fence, very large parkland trees with their trunks at the kerb (2023 729.2-729.6 s, about 35,930-35,960),
open parkland beyond, and on the right a low ivy-covered stone wall with a post-and-wire fence and a field behind it.
Make this stretch read as the place regulars know: the K tree itself, the big trunks at the kerb, the painted kerb
where the films have it, the right-hand wall.

## Start from

- `data/road_markings.csv` row 35,700-35,850 L `painted_kerb_black_white` (Harrison, station +-150 m): the 2023 film
  puts the painted kerb later. `data/roadside_survey.csv` rows 35,681-36,118 L and R. `docs/kerb-form.md` (T-109).
- Chris's map screenshot (observation only) pins the K tree on the left about 100-150 m after the Lezayre church road
  junction (35,650 R): about 35,750-35,800. The films' big trunks at the kerb are at about 35,930-36,016. Read which.
- Films: 2023 onboard 726-732 s, 2022 car 2,020-2,042 s, 2025 360 lap, Harrison 590-598 s, Hickman 2023, Higgins.
- Private frames already pulled: `work/k_tree/`.

## Acceptance

- [ ] The K tree placed within 10 m from two films, its trunk at the kerb, the white K on the face riders see
- [ ] The left kerb painted where two films agree, raised and solid as T-109; the road's line, width and surface unchanged
- [ ] Trunks at the kerb and parkland trees as the films, per tree where they can be read; the right side as the films
- [ ] Renders at 35,800, 35,880 and 35,960 beside the film frames; switches restore lap 0.40.16's base
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-19: opened by the coordinator from Chris's message during his comparison drive
- 2026-12-19: claimed by conker-fields (Opus agent)
- 2026-12-19: released: merged (conker-fields 45dfbe8, 1,017 tests) - the K read in two films at 35,778 L (2022 car 2,023-2,026 s, 2023 onboard 726.0-726.4 s); switches scenery.k_tree_t111, scenery.conker_trees_t111, raised_kerbs_t109.row_switches.T111, markings.conker_kerb_t111. K tree with our own painted K and its race-week blue board; avenue of 7 and 5 great trunks placed from the film; raised black-and-white kerb 35,685-35,790 and 35,862-35,920 L, edge dashes off the tarmac there (reason in windows-findings). Section - RaceSurface identical, scenery -4,582 triangles, alpha +0.24 at 35,880. Left for the edge lane (T-049) - right bank, left railings and post-and-rail. Lap 0.40.17 must show the K from about 35,720
- 2026-12-20: checked. lap 0.40.17 - the K tree, avenue, railings and raised painted kerb seen from 35,720; the right bank's dark cards cured in 0.40.18 (T-049 round 2)
