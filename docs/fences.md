# Timber fences beside the road

Close-board fences come from the survey's `fence_timber` rows (material `fence`, the board tile of photo textures
round 4, `docs/photo-textures.md`). Post-and-rail and picket fences (top flags "rp", "rq") are drawn open with
`street_furniture.railings`. Dark-stained close-board (top "D") uses `bld_timber`. Wire fences: `docs/mountain-edge.md`.

## T-122 (20 Dec 2026): grey and stained boards, two shapes, grey rails, Bishopscourt's post box

Switch: `scenery.fences_t122` (config/course.yaml, the block at the end of `scenery:`). `enabled: false` on the block or a
part = lap 0.40.20. Code: `pipeline/fences_t122.py`, hooks in `pipeline/scenery.py`. Materials: `config/materials.yaml`
block `fences_t122` (after `hedge_clipped_t091`). Section builds only; no lap build, no export, no game run.

| Part | What | On |
| --- | --- | --- |
| `grey_fence` | close-board whose survey note says grey, weathered, silver or pale (13 rows, 747 m) draws in `fence_grey` | yes |
| `stained_fence` | a fix's top "E" draws in `fence_stained` (red-brown) | yes |
| `shape` | fix entries: Ballaugh 27,412-27,455 L grey, 1.7 m, 5 m back; 33,241-33,280 R stained, 1.2 m, white capping rail ("C"), concrete gravel board ("F") | yes |
| `rail_grey` | post-and-rail in the atlas grey `ballast` where the note says grey or weathered, or listed: Bishopscourt 25,090-25,200 L, the Conker Fields 35,810-36,020 L | yes |
| `bray_wall` | a low brick wall at the Bray filling station, 386-400 R | **no** |
| `post_box` | Bishopscourt's map box (25,205 L, on the lawn) drawn in the road face of a capped stone pier at the wall's head, 25,194 L | yes |

**SEEN** (films, observation only): Ballaugh, 2023 onboard 561.0-562.0 s and car film 1,581.5-1,583.6 s: silver-grey
vertical boards, flat top, at the back of the garage's car park, cars parked nose-in in front, a little taller than a car.
No low stone wall under it is visible (round 4's brief guessed one). 33,260 R, 2023 onboard 673.6-674.4 s: red-brown stain,
about 1.2 m, a white capping rail, a grey concrete base, hard on the road edge. Harrison's "grey board fence" there is not
borne out. Stella Maris 39,000-39,060 L, car film 2,238.8 s: pale grey close-board. Bishopscourt, car film 1,460.3-1,461.3
s and 2023 onboard 521.4-521.9 s: weathered grey rails and posts. The Conker Fields, car film 2,034-2,035 s and 2023
onboard 729.0-729.6 s: grey rails and posts. Bray, car film 39.5-42.5 s: a low red-brick wall at the forecourt's corner by
the totem. **ESTIMATED**: the colours, Ballaugh's 5 m and 1.7 m, the 1.2 m, the rail and board sizes, the grey look, the
pier and the box in it.

**Costs** (section builds, base = `grip-and-events` code against all parts on):

| Section | Triangles (scenery.obj) | Objects | Alpha at the station |
| --- | --- | --- | --- |
| 27.2-27.7 (Ballaugh) | +42 | +1 (`fence_grey`) | unchanged |
| 32.25-33.45 (33,260 R) | +120 (rail and board 180, fence lower) | +4 | unchanged |
| 38.8-39.3 (Stella Maris) | +46 | +1 | unchanged |
| 24.9-25.45 (Bishopscourt) | -11 (the pier and wall box for the pillar box) | 0 | unchanged |
| 35.7-36.2 (the Conker Fields) | 0 (a look change only) | 0 | unchanged |

Textures: `fence_grey` and `fence_stained` each 1024 px colour, spec and PBR albedo (+8.0 MB of files; normal, AO and
roughness shared with `fence`). Collision: both are in `config/surfaces.yaml` `barrier`, as `fence`. The RaceSurface groups
of `track.obj` are identical on and off in every section. Off-state proof: section 32.25-33.45 with the block off is byte
for byte the base build (every file but build_info.yaml and preview.png).

**Readings** (offline renders, private `work/fences_edges/sheets/`):

- 27,450 L: greyer, lower, set back behind the barriers. Better. The ground between barrier and fence is grass where the
  films show the car park's tarmac (objects lane: a hardstanding patch).
- 33,260 R: a red-brown fence of 1.2 m under a white rail on a concrete base, where a 2 m olive slab stood. Clearly better.
- 39,060 L: a little greyer. The same to slightly better.
- 25,150 L and 35,960 L: grey rails in place of orange-brown. Better in colour; still flat atlas colour, reads a little
  like metal in shade. A grey-timber atlas look with grain would be better (objects/platform lane).
- 25,194 L: the red box sits in a capped stone pier at the wall's head, no longer on the lawn. Better.
- 400 R: left off. The low stone piece by the totem is not a survey edge (it stays with the fix on); the fix drew only a
  short brick stub behind the race boards. The crossroads' right arm, where the slate wall really ends, is not in our map
  there (objects lane).

**The next lap build must show:** 27,450 L, 33,260 R, 39,060 L, 32,420 R (grey by note), 25,150 L, 25,194 L, 35,960 L,
60,300 L (grey post-and-rail by note); the `t122_*` counts in build_info.yaml.
