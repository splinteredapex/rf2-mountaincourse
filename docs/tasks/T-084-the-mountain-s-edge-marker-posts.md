---
id: T-084
title: 'The Mountain''s edge: marker posts on the right, doubled wire fences and gaps'
lane: edge
sections: [4A, 4B, 4C]
priority: 2
status: checked
depends: []
owner:
branch: mountain-edge-2
needs_chris:
validated_by: Chris's drive
updated: 2026-12-20
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "I feel like the right hand edge of the mountain road has more regularly space white posts with black and red tops; review their placement" and "We're also placing two layers of wired fencing in some places along the mountain, and there see some gaps too".

## Start from

- The 2023 and 2025 onboards over the Mountain, per side: count the marker posts in sampled runs and measure their spacing (estimated from speed)
- `pipeline/scenery.py` marker posts and wire fences; `pipeline/mountain_walls.py`; two fence sources (survey and map, or survey and rule) may both draw
- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each

## Acceptance

- [ ] Marker posts at the spacing and on the side the films show, SEEN runs listed
- [ ] No stretch with two wire fences one behind the other; gaps only where a film shows one
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-19: claimed by mountain-edge (Opus agent)
- 2026-12-19: merged. merged (mountain-edge ed62f01; in the final 0.40.0 lap). Switches scenery.mountain_marker_posts and mountain_one_fence (false = 0.39.1). Posts now on the right only, about 50 m on the Mountain Mile and 40 m from the Bungalow (2023 onboard counts in 12 runs); left row and log markers gone. One wire fence where film and map drew the same one; far fence 44.6-45.5 km R added. 0.39.1 lap 40-56.5 km measured 89 L and 203 R posts, doubles L 424 m and R 4,526 m. Five 1 km sections after - no doubles, objects unchanged, triangles down. Tools tools/marker_posts.py and tools/fence_runs.py; doc docs/mountain-edge.md. Open - Black Hut breaks 47,502-47,560 L not checked in frames, single left posts, fence distance at 50.8-52.2 km R
- 2026-12-19: checked. 0.40.0 - marker_posts R 184 at a median 40 m, L 23; fence_runs R doubles 4,526 m to 114 m, L 424 m to 148 m; open gaps R 136 m, L 108 m
- 2026-12-19: ready. reopened on two 2025 films (docs/film-lap360-2025.md, docs/film-mountain2025-hickman2023.md) - right posts about 26 m apart where consecutive (measured 44,799, 44,825, 44,887, 44,913), in runs 43,400-43,820, 44,620-46,650, 47,320-47,470, none at 43,820-44,580; from the Bungalow about 129 posts at 20-40 m; left red-banded runs 45,680-45,800, 50,620-50,870, 52,440-52,480 not in the rule. The rule draws 50-60 m
- 2026-12-20: claimed by mountain-edge-2 (Opus agent)
- 2026-12-20: released: Round 2 merged (mountain-edge-2 9c952ce, 1,061 tests pass) - 884 marker posts post by post from the 360 lap 2025 (810 R at a median 8.4 m, 74 L red), the post's look from the 2025 films, Gooseneck and Bungalow fence doubles cured, two false gaps closed, edges at the Gorse Lea and 11th Milestone huts. Switches mountain_posts_film, mountain_post_look_2025, mountain_fence_r2, hut_edges_t084 (false = lap 0.40.16). Posts are not solid (Furniture). Waits for lap 0.40.19. Left - doubles outside the Mountain (31.5 km R, 58.3 km L, 59.4 km L) not judged; fence_runs.py pairs whole runs by median set-back (false double at the Verandah) - platform; wire-fence triangles at 47.0-49.0 km fell 1,772 with length unchanged, not run down
- 2026-12-20: merged. Round 2 merged, 1,061 tests pass - waits for lap 0.40.19
- 2026-12-20: checked. Lap 0.40.19 - marker posts 78 L / 766 R, right median 8.0 m; fence doubles 134 / 34 m; Gorse Lea open as the films (coordinator read car film 704.1 s, 2023 232.5 s). Found - map outbuilding at 18,340 R now shows behind the 11th Milestone wall, passed to T-117. Waits for the drive
