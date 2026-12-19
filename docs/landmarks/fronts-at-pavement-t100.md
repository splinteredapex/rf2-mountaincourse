# Buildings at the pavement (T-100, 19 Dec 2026)

The 0.40.0 film check lost `agree` at six cells where a film row describes a building at the pavement and the model's
nearest building was 6-8 m back or missing (in 0.39.1 a stray pier 0.6 m off the edge had counted as the "wall").
Each cell was looked at in three films (2023 onboard, 2022 road car, 2025 Harrison) and in a render of the 0.40.2 lap.
Frames and sheets (private, not committed): `work/fronts_at_pavement_t100/` (`sheet_<cell>.jpg`: film frames above,
render before and after below; `contact_<cell>.jpg`: three frames from each film).

Measured on the 0.40.2 lap (`out/backup/build_lap_v0.40.2`) per 2 m along each cell, as `tools/accuracy_check.py`
reads it (the nearest building vertex in each 2 m, lap stations).

| Cell | What the films show (SEEN) | Cause | Change | Front in the bin, before -> after |
| --- | --- | --- | --- | --- |
| 6,570 L Glen Vine | Blue shop at the pavement, then the chimneyed gable of a grey two-storey roughcast terrace a few metres on (a narrow passage between), the terrace on the pavement in line with the shop (2023 150.1-150.3 s; 2022 car 434.6-435.2 s; Harrison 125.8-126.0 s) | Map terrace footprint 31309559 began 11 m past the shop, 3.2 m back, one storey | `data/building_fronts.csv` square 31309559, 6,578-6,596 L, 2.0 m, 2 storeys, grey roughcast, 9 m deep | none in 6,574-6,578 -> 2.0 m from 6,578 (section; in the lap from about 6,578 lap). The mapped passage (a pad at 6,572-6,574 lap) stays open |
| 38,220 L Parliament Square | One cream two-storey building with a straight front on the narrow pavement behind the black-and-white kerb, right after the low white shop, about 38,217-38,238 (2023 778.6-779.4 s; 2022 car 2177.5-2178.5 s; Harrison 635.7-636.0 s) | Two mapped footprints (a9ff2a3c, ea51f461) skewed 5-10 m back behind a grass strip with race barriers on it | square ea51f461 (38,226-38,238 L, 10 m deep) then a9ff2a3c (38,217-38,226 L, 9 m deep), both 2.0 m, cream, 2 storeys | 6.1-10.0 m -> 1.6-3.4 m (section) |
| 2,940 R | Cream bungalow gable at the pavement (2023 86.0-86.2 s; 2022 car 219.8-220.2 s), then at 86.4 s (about 2,945) the building-site yard with yellow barriers and the white commercial block set back | The 2023 row 2,927-2,945 R runs 5 m into the bin; the bin is the yard | none: the model (gable 2,926-2,935 at 2.2 m, block 6 m back behind the yard) matches the films | row end (left over) |
| 24,610 R | White house, then the cream cottage with porch behind a low white wall; at 512.0 s (about 24,613) the houses are passed: a gap, a white block, then the slate wall (2023 511.4-512.0 s; 2022 car 1432.4-1433.5 s) | The 2023 row 24,584-24,613 runs 3 m into the bin | none: houses end 24,601 at 1.4-1.9 m, the wall from 24,620 | row end (left over) |
| 24,880 R | White rendered gable at the pavement to about 24,878, then a forecourt, then the slate stone cottage (2023 516.9-517.2 s; 2022 car 1446.5-1448.0 s; Harrison 422.5-422.8 s) | The 2023 row 24,856-24,884 runs 4 m into the forecourt | none: white houses 24,858-24,873, cottage from 24,890 | row end (left over) |
| 31,660 L | A wide side-road mouth with barriers across (636.4 s), the dark rubble wall, then the pale blue house with navy garage doors seen ahead (636.6 s) (2023; 2022 car 1808.3-1809.5 s; Harrison 520.6-521.0 s) | The 2023 and Harrison rows start at the frame where the blue house is first seen ahead, about 10 m before it | none: the mouth with barriers 31,660-31,675, the blue house from 31,676 at 0.9-1.6 m | row start (left over) |

ESTIMATED: the exact starts and ends (+-3 m: the film alignment is good to about 5 m here, and a section build runs in
map stations, 3.2 m on from the lap at Glen Vine and 5.2 m at Parliament Square), the depths, and the 2.0 m set-back
(the pavement behind the kerb).

Switch: `scenery.fronts_at_pavement_t100` (config/course.yaml). The three rows carry it in their `enabled` column;
since T-100 that column may name a scenery switch (`!key` the other way round, `pipeline/scenery.py` `_fronts_by_hand`).
false = the rows left out: section builds 6.2-6.9 km and 37.9-38.55 km with it off gave `scenery.obj` and
`buildings.csv` byte-identical to builds of the commit before.

Checks, section builds, switch off -> on: Glen Vine 6.2-6.9 km: walls on tarmac 0 -> 0, lone piers 0 -> 0, feet on
pads none -> none, scenery faces 91,370 -> 91,008. Parliament Square 37.9-38.55 km: walls on tarmac 11 -> 11 (all at
38,405-38,422 R, the section's last 300 m on the main road, older), lone piers 0 -> 0, faces 250,627 -> 250,356.
Squared footprints are plain boxes, so faces go down.

At Parliament Square the race barriers that stood on the grass strip in front of the old footprints are gone with the
strip (the 2023 film shows a yellow barrier at the building's foot). Check on a lap: the barrier line there, and the
cells' film-check verdicts (they are scored in lap stations).
