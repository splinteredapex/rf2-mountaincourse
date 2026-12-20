# 0.40.12: patch on 0.40.11 (hedge faces, the far land's first part)

Built 19 Dec 2026 (17:31 to 18:35, checks and renders to 18:46) from `staging-0.40` at `1612db9`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.11
(`docs/changes/CHANGES_v0.40.11.md`) plus the two changes below, each behind its own switches. The road's line,
heights, width, camber, surface and paint are unchanged. It does **not** hold the far houses, the second slice of film
anchors, the hedge bush shapes or the Bungalow's paint (merged 17:59 to 18:54): those are built as 0.40.13. It still
has 0.40.10's fault at Milntown (Glen Auldyn Road's mouth walled across, 36,870-36,892 R).

## What changed since 0.40.11

- **Hedge faces** (T-091 fourth part; Chris: hedges "too blocky and underdeveloped, especially vs road"): in his
  0.39.1 stills the hedge face was 0.27-0.30 of the road's brightness, against 0.44-0.85 in the films (SEEN). The hedge
  texture is brighter (`config/materials.yaml` `texture_budget.hedge_face_v4`), each bush has its own tone and its
  normals turned toward the sky (`scenery.hedges_r4.bush_light`), and the face's rows wander (`row_wander`). No
  triangles, objects or alpha added. false on all three = the hedges of 0.40.11.
- **Far land, first part** (T-064; Chris: far buildings "floating on water" from Kate's): the sea truly is in view from
  Kate's, the Creg and Governor's (SEEN in the films), but the model showed about 21 % too much of it. The far fill is
  fitted to the ground it joins (`horizon.fill_fit`) and the sea falls away with the earth's curve (`horizon.sea_curve`),
  +360 triangles. false on both = the far view of 0.40.11. The sea's colour is as it was (Chris, card, 19 Dec: keep,
  judge on the drive).

Also: `tools/film_check.py` prints the agreement over all station-sides and `tools/build_compare.py` reads it, so the
comparison no longer takes the like-for-like figure for the lap's.

## Checks against 0.40.11 (`tools/build_compare.py`; logs `out/logs/build_v0.40.12/`)

| | 0.40.11 | 0.40.12 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,030,439 / 734 | 1,030,799 / 734 |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Scenery objects | 12,691 | 12,691 |
| Hedge triangles, lap (near / far) | 476,372 / 128,188 | the same |
| Collision, triangles / objects / without outline | 221,096 / 620 / 0 | the same |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.66 / 9.70 / 14.50 / 13.03 / 17.38 | the same |
| Edges standing on side-road tarmac, objects | 65 | 65 (0 new, 0 gone) |
| Piers / film piers / not joined to a wall | 284 / 24 / 1 | the same |
| Speed-sign pairs not level | 0 | 0 |
| Film check, all 12,150 station-sides | 97.19 % | 97.19 % (0 fixed, 0 left agree) |
| Film check, height misses / runs of 30 m not agreeing | 24 / 22 | 24 / 22 |
| Pop-in, triangles switching in (p95) | 1,592 | 1,592 |

**Marked lines: none.** The only count that moved is the worst view's +360 triangles (the sea's curve, in view from
everywhere). `walls_on_pad` has the same hedge rows as 0.40.11; `feet_on_pad` the same 92 lines.

**Proofs asked of this lap, all shown:** hedge triangles and alpha equal to 0.40.11; height misses not up; hedge rows
of `walls_on_pad` unchanged; the far fill does not show through the near ground (`fill_nodes_above_near_ground 0`,
`fit_cell_violation_max_m 0.0` in `horizon.log`).

**Seen in renders** (`work/review_builds/v0.40.12/`, private; the same views of 0.40.11 in `cmp/`):
- Hedges at 9,590 R, 23,900 L and 33,300: a little brighter and greener than 0.40.11 (mean colour of the 9,590 view
  82/99/80 to 86/104/82), the faces toned bush by bush. **The sunlit hedge at 9,590 R is a strong yellow-green in the
  offline render, as it already was in 0.40.11**: the first place to look for a lime hedge in the game.
- The sea from Kate's (54,500): 0.3 % of the view's pixels changed, all in the sea's band, a little less sea. The far
  coast sits on the sea. The Creg (55,390) and Kirk Michael (23,900) read as before.
- 57,000 (Brandish to Hillberry): the long-grass cards on both verges end in hard upright rectangles. Not new;
  passed to the verges session (T-012).

**Open:** the hedge face is still a faceted mass up close (bush shapes are in 0.40.13); the two gem-cut shrubs on
Governor's left island; the pillar drawn square; Milntown's mouth (the map bridge's parapet, with the dressing session).

## What to check in the game (when a later build is exported)

Hedges anywhere from Ballacraine to Ramsey: is the face now near the road's brightness, as in the films, and is any
sunlit hedge lime (9,200-9,600 R first)? From Kate's Cottage to the Creg and at Governor's: the sea a little narrower,
no building standing on water, the far coast on the sea's edge.
