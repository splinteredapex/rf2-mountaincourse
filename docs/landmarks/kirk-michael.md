# Kirk Michael, the former Isle of Man Bank (about 23,119-23,134 m, left)

Review, research and remodel, 15 Dec 2026 (landmark pass F). The switch is `scenery.remodel_km_bank` in
`config/course.yaml`: true = this remodel, false = the `inn` model as staging-0.33.

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = judgement or a size scaled by eye.

## Faults in staging-0.33 (renders `b_km_23095.png`, `b_km_23115.png`)

- The bank was drawn by the generic `inn` model: square-headed windows everywhere, a plain door at the pavement and
  no steps.
- The film shows:
  - dark rubble stone;
  - round-arched ground-floor windows under pale dressed-stone arches;
  - an arched door in the fourth bay, reached by a flight of stone steps that runs along the front;
  - pale bands and a parapet hiding the roof.

## Research (sources)

- **2023 onboard:** 483.2-484.0 s. The crops `film/z_bank2.jpg` (483.7 s) and `film/k_strip.jpg` are in the pass F
  scratch.
- **Geograph 3781274** (11 Dec 2013): reference only, already cited in the old entry. Two storeys, five bays.
- **Map footprint** a366f016: 175 m2, 15.2 x 11.5 m, its front 13 m left of the centre line, facing 118°.

## Remodel

- **A new `model: blocks` entry**, "Kirk Michael, former bank (left, opposite the chapel), blocks". The old `inn`
  entry is kept behind `"!remodel_km_bank"`.
  - One block, 15.2 x 11.5 m, eaves 7.0 m.
  - A hipped roof at 15° behind a 0.7 m stone parapet with a stone coping.
  - Front:
    - five bays;
    - four arched windows under `sill_stone` hoods;
    - an arched black door at bay four, raised 0.8 m;
    - black sashes above;
    - a pale band at 3.6 m and a projecting cornice at 6.75 m.
  - Two bays of windows on each end wall.
  - A stone stack.
  - The landing and a three-step flight along the front, drawn as stone boxes.
- **SEEN:** the stone, the arches and their pale heads, the door's bay, the steps along the front, the parapet, the
  bands.
- **ESTIMATED:**
  - all heights;
  - the bay spacing;
  - window sizes;
  - the steps' exact run;
  - the chimney;
  - the end-wall windows.

## Also reviewed, not changed

- The white cottages on the right at 23,050-23,080 were suspected to be single storey. The 2023 onboard (482.6 s)
  shows them two storeys, low, behind a brown picket fence, as the build draws them.
- They were left as they are.

## Cost

Measured with `tools/view_budget.py <section> --step 25`, section 22.85-23.45 km.

| Measure | Before | After |
|---|---|---|
| Triangles in the build | 528,911 | 529,019 (+108) |
| Objects in the build | 294 | 294 |
| Triangles per view, median | 382,707 | 382,815 |

There is no new texture.

## Sheet (scratch, not in the repo)

`C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksF/sheet_kirk_michael.jpg`.

## Pass G (15 Dec 2026)

- **The bank at the pavement** (switch `km_bank_edge`): a `survey_edge_fixes` row makes 23,113-23,146 L
  pavement only, so no stone wall is drawn in front of the former bank; the blue race barrier stands at the kerb as
  before. SEEN: the bank's front at the back of the pavement (2023 onboard, pass F crops).
- **Quoins**: pale stone blocks (`sill_stone`) alternating 0.5 m and 0.3 m wide, 0.3 m high, up both corners of the
  front and the ends (panels with `switch: km_bank_edge`). SEEN: pale quoins at the corners. ESTIMATED: block sizes
  and count.
- Cost: +1 object, -3.9 k triangles in the section (the wall goes).

## Open

- The quoins are flat panels; check they do not flicker on the render in the game.

## T-094 (19 Dec 2026): Douglas Road bridge's right parapet (`scenery.objects_off_roads_t094`)

The map's bridge (9 m at 21,943, plus 3 m each end) drew the right parapet 21,935-21,951: 3 m into the mouth of the
track the map has at 21,949 R (0.2 m from the course) and on the corner of the service way it has at 21,934 R.
SEEN 2022 car film 1271.5-1272.4 s and 2023 onboard 458.2-458.6 s (lap 21,925-21,942): the white parapet runs unbroken
on the right to about 21,939 and ends; grass beyond it, then blue sheeting across the track's mouth from about 21,947.
Now the right run is 21,939-21,945 (lap stations), ending with the survey's white wall row (21,869-21,945 R); the left
side is as before. ESTIMATED: the ends (+-4 m). On the lap's geometry: on side-road tarmac 1.7 m2 -> 0, 1.8 m clear of
the track. A section build runs in map stations (3.2 m on here), so section t94km still shows the run's first metre on
the service way's corner (2 rows before and after); the lap does not.
Left for the edge lane: the films show the white wall unbroken where the map has the service way at 21,934 R (a mouth
the films do not show, or 5 m out).
