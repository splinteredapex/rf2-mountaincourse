# 0.40.19: patch on 0.40.18 (the Mountain's moor from photographs, the Mountain's marker posts and fences round 2, photo textures round 3, the buildings' glass, doors and roofs)

Built 20 Dec 2026 (02:41 to 03:46, checks and renders to 03:58) from `staging-0.40` at `4831f5f`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.18
(`docs/changes/CHANGES_v0.40.18.md`) plus the changes below, each behind its own switches. The road's line, heights,
width, camber, surface and paint are unchanged. It does **not** hold banks round 2, the rendered walls' weathering,
the far hillsides' brightness-only overlay or the timber fences from photographs (merged 03:10 to 04:04): those are
built as 0.40.20.

## What changed since 0.40.18

- **The Mountain's moor from photographs** (T-114; `docs/photo-textures.md`; `config/materials.yaml`
  `texture_budget.items`): the moor's ground grain from a CC0 photograph of sparse grass (`moor_photo_ground`), the
  cut banks' grain from two CC0 grass scans (`moor_photo_bank`), gorse, bracken and bilberry cards filled from CC0
  photographs (`moor_photo_plants`). false on each restores 0.40.18's drawing.
- **The Mountain's edge, round 2** (T-084; `docs/mountain-edge.md` "Round 2"; `data/mountain_marker_posts.csv`):
  the right-hand marker posts post by post from the films (810 rows right, 723 of them SEEN; 74 left), in the 2025
  look (white body, black foot, black top band, reflector to the traffic), in place of a rule at 40-60 m
  (`mountain_posts_film`, `mountain_posts_data`, `mountain_post_look_2025`); the second wire fence closed up where
  the films show one fence (`mountain_fence_r2`); the edges at two marshals' huts as the films show them
  (`hut_edges_t084`: Gorse Lea 11,335-11,395 L an open verge, the 11th Milestone 18,331-18,395 R a low wall).
- **Photo textures, round 3** (T-113; `docs/photo-textures.md` "Round 3"): tall hedges carry bush-scale masses of
  light and shade over the leaf photograph (`photo_hedge_masses`: the hedge becomes a two-stage material with a
  128 m macro), the fringe's foot shaded into the face (`photo_fringe_shade`), shrubs from the photograph
  (`photo_shrubs`), tufts in the verge's macro (`photo_verge`). `photo_crowns_detail` stays off (no gain).
- **Buildings from photographs, round 1** (T-115; `pipeline/bldphoto.py`): window glass, doors and a slate scan on
  the roofs from six CC0 photographs (`photo_windows`, `photo_doors`, `photo_roofs`). +0 MB.

## Checks against 0.40.18 (`tools/build_compare.py`; logs `out/logs/build_v0.40.19/`)

| | 0.40.18 | 0.40.19 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,035,883 / 736 | the same |
| Textures | 660 DDS, 2,125.7 MB | 667 DDS, 2,160.2 MB |
| Scenery objects | 12,997 | 12,993 |
| Foliage inside race barriers (`tools/hedge_barrier_check.py`), vertices / clusters | 6 / 2 | 6 / 2 |
| Collision, triangles / objects / without outline | 220,563 / 622 / 0 | 220,544 / 622 / 0 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.65 / 9.70 / 14.72 / 13.21 / 17.58 | the same |
| Edges standing on side-road tarmac, objects | 62 | 62 (0 new, 0 gone) |
| Marker posts, left / right | 23 / 183 | **78 / 766** |
| Marker posts, right: median spacing | (rule, 40-60 m) | 8.0 m (10-90 %: 6.0-11.0) |
| Fence doubles, left / right (m) | 178 / 114 | 134 / 34 |
| Fence open gaps, left / right (m) | 98 / 142 | 66 / 112 |
| Film check, all station-sides | 97.19 % | 97.18 % |
| Film check, left "agree" / fixed | 0 / 0 | **1** / 0 |
| Pop-in, triangles switching in (p95) | 1,598 | 1,613 |

**Four marked lines, all traced:**
- **Marker posts 23 / 183 to 78 / 766** (two lines): intended. They are the films' posts (T-084 round 2). The posts
  are "Furniture", not solid, and cost no collision.
- **Film check 97.19 to 97.18 %, one station-side left "agree"** (two lines): the single cell 11,370 L, where the
  film-check row says "stone gate pier and wall" and the model now draws a low hedge 2 m back (`hut_edges_t084`).
  Read again by the coordinator in the 2022 car film (704.1 s) and the 2023 onboard (232.5 s), observation only:
  SEEN a low sod bank up to the pole, then the verge near road level with the "7" board and the black wrapped bales
  on it, and no stone wall on the left. The model is right; the check's row is stale (T-069).

**Not marked, traced all the same:**
- **Textures +34.5 MB, seven DDS.** `d_hedge.dds` +22.4 MB: the two-stage hedge's detail map in the legacy slot,
  2048 px uncompressed (the game's own maps for the hedge are the `smc_hedge_*` set, which grew 1.4 MB for the
  overlay). The moor bank's new grain set `*_moor_bankgrass` +9.3 MB, while the old `*_moor_tussock` set (8.8 MB,
  four files) stays in the folder though no material or scene file names it any more: **stale files from the
  lap before**, since a lap build does not clear `build/lap/textures`. Three ground overlays +1.05 MB each
  (`photo_verge`). Follow-up (platform lane): clear textures nothing refers to at the end of a build, and make the
  hedge's legacy detail map small.
- Scenery objects -4, collision -19 triangles: the edges at the two huts.

**Seen in renders** (`work/review_builds/v0.40.19/`, private):
- 9,590 R: the tall hedge is no longer an even wallpaper: patches of light and shade about 2-4 m across. They are
  strong and a little like camouflage close to; `photo_hedge_masses` `amp` (0.4) is the dial. 33,300 L: the clipped
  hedge is mottled too, where 0.40.18's read as real: T-091 round 5 gives clipped hedges their own material.
  33,300 R: the fringe's band is softer, not gone. 18,450 R: the tall bank hedge reads well.
- 45,000 and 54,200: the marker posts stand every 8 m or so on the right in the 2025 look, as the films. The moor
  is an even straw and olive without the orange-and-blue speckle near the road; the banks' faces read as grass,
  rather flat (banks round 2 is in 0.40.20). 49,680: the Bungalow as before, the bank's end still square (the
  run-out is in 0.40.20).
- 11,355: Gorse Lea's left is open: the timber hut, the pole and a black wrapped bale on the verge, as the films.
- **18,330: a grey pebble-dash box stands right behind the 11th Milestone's new low wall.** It is the map's 10 m2
  outline at 18,340 R, hidden by the hedge until now. The films show only the open field there and the green store
  further on (drawn from `data/marshal_huts.csv`), so the outline is the store drawn twice. Passed to T-117 to
  leave out; fixed in the lap after 0.40.20 at the earliest. The store itself shows in the field.

## What to check in the game (when a later build is exported)

Tall hedges at speed (9,590 R, 18,450 R): do the patches read as bushes or as blotches? The marker posts over the
Mountain: spacing, look, and whether 766 posts cost frame rate from the Gooseneck to Brandywell. The moor near the
road at the Bungalow and the Verandah. `photo_hedge_masses: false` restores 0.40.18's hedge (textures and material
files only, no long export).
