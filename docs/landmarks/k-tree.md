# The K tree and the Conker Fields (T-111), 35,650-36,100 m

Chris, 19 Dec 2026, during a comparison drive: "there's a tree with a K on it, shortly after ginger hall. Where is it
and do we have this bit modelled?" Regulars know the place as the K tree or the Conker Fields: parkland on the left after
Lezayre church, before Milntown. A white K is painted on a big trunk at the inside of a left-hander, warning riders of
the kerb there.

**SEEN** = read in a film frame. **ESTIMATED** = judged or worked out. Stations are lap stations, from
`tools/film_survey.py` `Alignment(<film>).station(t)`. Frames and sheets are private, in `work/conker_fields/`.

## Where the K tree is

**35,778 m, left (SEEN in two films, within 5 m of each other).**

| Film | What it shows | Time | Station |
| --- | --- | --- | --- |
| 2022 car film (April, `video_car2022`) | The white **K is read plainly** on the trunk's face towards the road and the oncoming traffic, from 60 m back. The trunk stands at the back of the footway on the inside of the left-hander, with black-and-white kerb blocks in front | 2,023.0-2,026.2 s (the trunk leaves the frame's left edge at about 2,026.1 s). The video's chapter title is "Churchtown / K Tree", at 33:40 | Passed at 35,774-35,776; strip of the frame's left column puts it at 35,772 + ~5 |
| 2023 onboard (race week, `video_2023`) | The K is on the trunk ahead at 726.0-726.3 s, small but legible. A blue padded board stands against its foot. The rider passes it at 726.45 s, when the blue fills the frame | 726.0-726.5 s | Passed at 35,779-35,782 |

The two agree within 5 m: **35,778 L**. The letter is about 0.4-0.45 m tall and stands about 1.5-1.9 m above the
ground (ESTIMATED against the trunk's width, about 1.1 m). It faces between the road and the riders coming up to it
(ESTIMATED 45 degrees). There is a white spot under the K in 2022 (2,025.8 s), not drawn.

Not used: the Harrison 2025, Hickman 2023, Higgins and 2025 360 films were not read for this; two films agreed.
The map pin in Chris's screenshot (observation only) is about 100-150 m after the Lezayre church road (35,650 R):
35,750-35,800, which agrees.

**The kerb "that juts out".** The tree stands on the inside of a left-hander, and the black-and-white kerb runs round
that inside, from the gate pillars at about 35,685 to just past the tree (SEEN 2022 2,022.0-2,026.5 s). No step in the
kerb line could be read in either film. ESTIMATED: the kerb and the tree behind it are the nearest hard edge to a
rider's line at the apex. The road's line, width, heights, camber and surface are **not changed**.

**Species** (ESTIMATED): horse chestnut, because of the place's name, the Conker Fields, and because the avenue's trees
are in early leaf in April 2022, as horse chestnuts are. The leaf shape was not resolved.

## What else the films show, 35,650-36,100

- **The avenue, 35,695-35,800 L** (SEEN 2022 2,021.5-2,027.3 s, 2023 724.9-726.9 s). Great old trunks stand about
  12-15 m apart at the back of the footway, some ivy-clad. Behind them is dark iron estate railing, with a galvanised
  field gate at about 35,705-35,720. The trees were timed from a strip of the 2022 film's left column, read 15 times a
  second.
- **35,800-35,940 L**: open parkland behind a post-and-rail fence, with big domed trees standing 20-60 m back in the
  field. There are no trees at the kerb. A dark evergreen stands at the fence at about 35,890.
- **The great trunks, 35,945-36,010 L** (SEEN 2022 2,033.2-2,038.1 s, with cattle under them; 2023 729.1-729.7 s, with
  spectators beside them). Very large smooth pale grey trunks stand in the fence line. ESTIMATED: beech.
- **The kerb paint, L.** Black-and-white blocks are on the kerbstone, top and face:
  - 35,685-35,790 in both films, April and June, so it is not only race week;
  - 35,862-35,920 fresh in 2023 (727.9-728.9 s), only faint traces in April 2022 (2,032.5 s);
  - plain kerb between them in both films.

  The paint survey's 2023 rows read both painted stretches as "thick dashes at the kerb", a broken edge line on the
  tarmac. That is the same misreading as T-101.
- **The right side**: a low bank about 1 m high, faced in ivy and stone, with fence posts and wire on top and fields
  behind (SEEN 2022 2,021-2,038 s). In June 2023 it has grown into a trimmed green hedge on that bank, with
  spectators behind it.

## What is built (each part behind its own switch, all on)

| Part | Switch | `false` restores | What |
| --- | --- | --- | --- |
| The K tree | `scenery.k_tree_t111` | No K tree (as lap 0.40.16) | A 21 m horse chestnut at 35,778 L, trunk centre 2.3 m beyond the road edge (the trunk's face about 1.7 m), drawn by the scenery's own tree (`Scenery._tree`, full crown, species kept). Its trunk is solid like every roadside trunk (`collision.trunk_posts` reads its bark). Our own white K in flat paint (atlas `score_white`, no texture): 3 strokes in 9 short pieces wrapped round the drawn trunk, read back from its bark faces so it follows the stem's lean, 1.5 cm proud, 0.45 m tall, centred 1.7 m up, facing 45 degrees between the road and the oncoming riders. 18 triangles. Race days only: a blue padded board, 0.9 m by 1.2 m, stood against the trunk's road face at its foot (`trunk_pad`, RaceDay, solid, 10 triangles) |
| The avenue and great trunks | `scenery.conker_trees_t111` | The generic trees of lap 0.40.16 | 7 avenue trees, 35,700-35,799 L at 2.5-2.8 m, and 5 great trunks, 35,947-36,008 L at 3.0-3.2 m, placed tree by tree (`config/landmarks.yaml`, `type: tree` with `stations:`). `own_kind: true`: the run's tree kind (`data/tree_kinds.csv`) neither drops them nor swaps their species. Its 35,700-35,740 L row ("none", field fence, 2023 724.4 s) would otherwise have dropped three of the avenue's trees, which both films show. Heights 19-23 m; species ESTIMATED. The scenery's generic trees within 12 m of the left edge are cleared over 35,680-35,812 and 35,935-36,020 (`type: clear`) |
| The painted kerb | `scenery.raised_kerbs_t109.row_switches.T111` | The kerb of 0.40.16 (flat band, no rows) | Rows T111A-C appended to `data/kerb_form_survey.csv`: raised black-and-white kerbstone 35,685-35,790 L and 35,862-35,920 L, height 0.12 m, on the footway's kerb (T-109); none 35,790-35,862 L. The old 35,700-35,850 film-log row of `data/road_markings.csv` (Harrison) is left as it is; the T111 rows override it |
| The edge dashes | `markings.conker_kerb_t111` (config/track.yaml) | The paint of 0.40.16 | Two rows tagged `[T-111 kerb]` appended to `data/road_paint_survey.csv`, edge `none` at 35,680-35,800 L and 35,862-35,920 L. The 2023 "thick dashes at the kerb" are the kerb blocks, so no line is drawn on the tarmac there |

Code: `pipeline/landmarks.py` (`_station_trees`, `_trunk_rings`, `_k_mark`), `pipeline/kerbstones.py` (`row_switches`),
`pipeline/markings.py` (the `[T-111 kerb]` tag). Tests: `tests/test_t111_conker_fields.py`.

## Checks (section build 35.3-36.6 km, 19 Dec 2026)

- **RaceSurface unchanged.** Its 5,200 faces are identical vertex for vertex between the base and T-111 section builds.
  The whole `track.obj` and `lod1.obj` are byte-identical.
- **Switches off.** With all four switches off, every file of the section build is byte-identical to the base,
  including `rf2/`. The one exception is `build_info.yaml`'s `git_dirty` flag.
- **Cost, scenery:**
  - 4,582 fewer triangles (373,621 to 369,039): the generic trees cleared outweigh the 13 trees and the letter;
  - one more object (`Trees_001_bld_wall`, the letter).
- **Cost, alpha overdraw** (`tools/alpha_cost.py`, three screens, before to after):

  | Station | Before | After | Change |
  | --- | --- | --- | --- |
  | 35,800 | 3.021 | 2.993 | -0.03 |
  | 35,880 | 2.323 | 2.560 | +0.24 |
  | 35,960 | 3.793 | 3.789 | -0.00 |

- Kerb: 157 m of painted raised kerb on the footway, 72 m none; `kerb_paint_m` (the flat band) 151 to 0.
- Collision: `collision.trunk_posts` was run by hand on the section's scenery, because `collision.py` reads only
  the lap's split files. The K tree gets a solid post at 35,778, 2.4 m beyond the edge, radius 0.8 m. Every new trunk
  has its post. No post from any tree comes within 0.3 m of the road edge below 3 m over the road, before or after.
- Renders beside the films: `work/conker_fields/sheets/compare_35752.jpg`, `compare_35800.jpg`, `compare_35880.jpg`,
  `compare_35960.jpg` (base, T-111, 2022 car film, 2023 onboard at the same station) and `k_tree_close.jpg`.

## Left, and why

- **The right side** is still the clipped hedge of 0.40.16, about 1.5 m tall. The films show a lower bank, about 1 m,
  faced in ivy and stone, with a post-and-wire fence on top. That hedge in June is the bank's growth. The edge is drawn
  by `pipeline/scenery.py` from the survey rows, which is the edge lane's file. Brief for the edge lane below.
- **The left fence** is drawn as post-and-wire. The films show dark iron estate railings behind the avenue (about
  35,720-35,795) and a timber post-and-rail fence beyond. The same applies: edge lane.
- **Parkland specimens** behind the fence (35,800-35,940 L) are the scenery's parkland trees and were not placed one
  by one. The base already draws big trees there.
- **The 2023 blue board** is seen in one film only (race week), and its size is ESTIMATED.
- **What would settle the rest:** a photo of the K tree from the footway on the approach, showing the letter's height
  and size, the trunk's girth and any step in the kerb at the tree. Street View from about 35,740 would do.

## Brief for the edge lane (scenery.py, not touched here)

35,679-36,016 R: draw the edge as a low earth bank, about 1.0 m, faced in ivy and stone, with a post-and-wire fence
on its top. Behind it, open fields rising to the wooded hillside. Now it is a 1.5 m clipped hedge. Sources: the
survey rows `sod_bank` (2022 car film, high) and `hedge_bank` / `hedge` (2023, mid). In June the bank's top is green
growth to about 1.2 m.

35,720-35,795 L: dark iron estate railings, about 1.1 m, behind the avenue's trunks. 35,797-36,061 L: timber
post-and-rail (brown posts with rails). Now it is post-and-wire.

**Done by the edge lane (T-049).**

- **Lap 0.40.17.** The fixes above.
- **Round 2 (20 Dec).** The right bank is drawn neat (`scenery.conker_bank_neat_t049`):
  - a stone face with ivy patches to about 0.6-0.7 m;
  - a clipped leafy top at about 1.2 m;
  - post-and-wire posts at about 1.5 m showing above it;
  - none of the bank's loose dark plant cards.
- **Details and renders:** `docs/hedges.md`, "T-049 round 2".

## The field beyond (T-121, 20 Dec 2026)

The tall spiky cards across the field on the left were the far woods' cut-out flanks, not scrub. Switch
`scenery.parkland_far_woods_t121` (on) clears far woods within 300 m where the films name parkland or pasture; the
far hedge line at the back of the field stays. See `docs/far-view.md`, T-121.
