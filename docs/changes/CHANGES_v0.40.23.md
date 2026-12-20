# 0.40.23: patch on 0.40.22 (kerbs painted where a broken line was drawn, the Mountain's tufts and long-grass band, edge kinds)

Built 20 Dec 2026 (08:56 to 10:01, checks and renders to 10:16) from `staging-0.40` at `4b8d45c`. **Not exported,
not installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.22
(`docs/changes/CHANGES_v0.40.22.md`) plus the changes below, each behind its own switches. The road's line, heights,
width, camber and surface are unchanged. **The road paint changes** (reason: `docs/windows-findings.md`, 20 Dec 07:50,
Chris's rule). It does not hold the hedge forms (T-133) or the second QA round's objects (T-137): those are 0.40.24.

## What changed since 0.40.22

- **Raised kerbs painted black and white, not beside a broken white line** (T-135; `scenery.kerb_edge_paint_t135`;
  Chris, 20 Dec: "if we're modelling a raised kerb, it's likely that it has black and white paint, rather than a broken
  painted line next to it"). Where the build stands a raised kerb along the survey's broken edge line, the line is not
  drawn and the kerb is painted: 4,272 m of dashes gone on the left and 5,756 m on the right, **8,647 m of kerb newly
  painted** (11,236 m of pavement kerb and 247 m of lone kerbstone now carry the rule's paint, counting those already
  painted). Broken edge line on the lap 15.28 to **5.25 km**: 4,864 m where no kerb is built, the rest across mouths,
  drives and laybys or on runs a frame shows (387 m beside a pavement kerb, each listed with its reason). Three runs the
  2023 film shows plain get neither: 19,499-19,678 R, 23,880-23,970 R, 60,130-60,214 L. Give-way lines unchanged (96
  half-width, 108). Every run: `kerb_edge_paint.csv` in the build, and the table in `docs/kerb-form.md` "T-135".
- **The Mountain's verges rough** (T-130; `scenery.mountain_tufts`): tussock and rush tufts from the edge to the fence.
- **The Mountain's long-grass band** (T-134 and its second pass T-139; `scenery.mountain_band`, 9,537 m of side, 24,626
  cards): short slanted pieces of green and straw grass along both road edges, on the verge's own material
  `moor_verge_mtn` (`scenery.mountain_verge_material`); the lowland `moor_verge` strips are back on 0.40.22's maps.
- **Edge kinds, round 2** (T-131; `scenery.edge_kinds_t131`): about 0.9 km of hedge that only a note put there drawn as
  low growth; Handley's 19,004-19,045 R a timber rail on the bank.

## Checks against 0.40.22 (`tools/build_compare.py`; logs `out/logs/build_v0.40.23/`)

| | 0.40.22 | 0.40.23 |
| --- | --- | --- |
| Worst view, triangles / objects (2,000 m) | 1,036,301 / 737 | 1,036,983 / 737 |
| Textures | 679 DDS, 2,216.7 MB | 683 DDS, **2,232.8 MB** |
| Scenery objects | 13,058 | **14,389** |
| Collision, triangles / objects / without outline | 220,394 / 622 / 0 | 220,370 / 622 / 0 |
| Fence doubles, left / right (m) | 134 / 34 | 134 / 34 |
| Fence open gaps, left / right (m) | 100 / 112 | 100 / 112 |
| Film check, agreement | 97.13 % | 97.13 % |
| Film check, height misses | 21 | 21 |
| Pop-in, triangles switching in (p95) | 1,594 | 1,598 |
| Leaf overdraw at 59,700 (screens) | 17.58 | 17.58 |
| Broken edge line / solid edge line (km) | 15.28 / 60.81 | **5.25** / 60.81 |

**No marked line.** Not marked: textures +16.1 MB in four DDS (`moor_verge_mtn`'s maps, as the session forecast);
scenery objects +1,331 (the Mountain's tufts and band, kind `MoorCover`: the frame-rate cost on the Mountain is for the
drive to show).

**Seen in renders** (`work/review_builds/v0.40.23/`, private; contact sheets `sheet_A.jpg` to `sheet_E.jpg`):
- Kerbs black and white with no broken line beside them at Lezayre Road (36,150 L), Braddan (3,100 R), Union Mills'
  approach (3,700, both sides), Sulby (31,900 L with its double yellow, 32,150 L, 32,900 L, 33,300 L), Rhencullen
  (24,300 L), Glen Helen (13,400 R, 14,400 R), Crosby (7,200 R, 8,850 R), Cronk-y-Voddy (16,800 R), Handley's (19,010 R).
  At the side-road mouth by Milntown (36,975 L) the kerb stops and the dashes run across. Glen Vine 6,612 R keeps 24 m
  of dashes at a dropped kerb and 15 m where the kerb's form is unread.
- The Mountain (47,250, 45,320, 50,620, 48,375, 53,700): a green long-grass band at both edges, straw tussock beyond,
  tufts to the fence. The band's green is brighter than the straw verge and some pieces still show as short straight
  strips close to the eye (50,620 L, 48,375 L).
- Not from this build, for the edge lane: regular rows of tufts on the wide verge at 3,100 L; lilac blotches on the tall
  bank at 14,400 L; the hedge tops' pale pyramids at 33,300 R (T-133 is in 0.40.24).

## What to check in the game (when a later build is exported)

Kerbs: Lezayre Road, Rhencullen, Sulby, Braddan to Union Mills, Glen Helen, Crosby, Cronk-y-Voddy: black and white, with
dashes only across mouths; say where a kerb should be plain. The Mountain: the grass band and tufts (looks, pop-in at
60-100 m, frame rate).
