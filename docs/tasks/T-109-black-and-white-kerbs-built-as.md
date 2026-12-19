---
id: T-109
title: Black-and-white kerbs built as raised painted kerbs where the films show them
lane: edge
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: raised-kerbs
needs_chris:
validated_by: Chris's drive (the kerbs at Bray Hill, Kirk Michael, Ramsey, the Gooseneck, the Nook and Governor's)
updated: 2026-12-19
---

## Objective

Chris, 19 Dec 2026: "Lots of the black and white kerbs show flat in our renderings but they're actually painted raised
kerbs in real life, so we need to verify that." MEASURED in 0.40.5: 13,033 m of black-and-white or white kerb paint is a
flat band on the tarmac, 0 to 0.15 m inside the road's edge (`pipeline/markings.py`, from `data/road_paint_survey.csv`);
0.40.7 adds 1,646 m more (T-101). Only 426 m is a raised painted kerb (`scenery.py` `_painted_kerb`, six rows of
`data/roadside_reference.csv`). Where a pavement is built its 0.12 m kerb stands beside the paint, unpainted; where
none is built (the Gooseneck's inside, the Nook, Governor's) there is no kerb at all.

1. **Verify** (research, any time): every kerb-paint run read in the films for its form: raised kerbstone (height,
   painted on face and top or top only), flush paint on a strip, dropped at drives, or no paint. Into
   `data/kerb_form_survey.csv` and `docs/kerb-form.md`, SEEN film and time on each row.
2. **Build** (edge lane, with `markings.py` from the road lane): where step 1 says raised, the blocks are painted on a
   raised kerb at the road's edge and the flat band on the tarmac goes; flush runs stay as paint. Behind one switch,
   on; `false` = the flat paint of 0.40.7. Solid, as the pavement kerb is.

## Start from

- `pipeline/markings.py` about line 1090 (kerb codes `w`, `bw`, `rw` drawn as bands), `pipeline/scenery.py`
  `kerb_raise` and `_painted_kerb`, `street_furniture.painted_kerb`; `docs/road-paint.md`, `docs/yellow-lines.md`.
- The road's surface, line, heights, camber and width stay as they are: the kerb stands at and beyond the edge.
- The reason for the paint change goes in `docs/windows-findings.md` (Chris's request above, plus the film rows).

## Acceptance

- The survey covers every kerb-paint run of the build, with a count of metres raised, flush and unread.
- Section builds: RaceSurface identical vertex for vertex; switch off = identical output; the kerb reads raised beside
  the film at Bray Hill, Kirk Michael, Ramsey, the Gooseneck, the Nook and Governor's (renders beside frames).
- Lap: no kerb block across a side-road mouth or a drive the films show dropped; triangles and objects per view stated.
- A car run over a kerb in the game does not launch the car (to check on Chris's drive).

## Log

- 2026-12-19: opened from Chris's note. Step 1 started as a research session (film reading, no model change).
  Step 2 waits for the edge lane (T-106 holds it).
- 2026-12-19 11:25: step 1 done (docs/kerb-form.md, data/kerb_form_survey.csv, 134 rows). SEEN in three films - 13,461 m
  of the 14,642 m of kerb paint is on raised kerbstones painted face and top (0.10-0.13 m; about 0.15-0.17 m at the
  Gooseneck, Governor's island, Ballaugh Bridge); 208 m is flush paint (9,884-10,063 R, Ballacraine 11,220-11,235 L);
  247 m dropped at mouths and drives; 629 m has no kerb paint (three give-way lines read as kerb dashes by T-101 at
  1,270, 1,668 and 1,765 L; Kirk Michael 23,030-23,218 R; 39,060-39,260 L; others in the doc); 97 m unread. Where a
  pavement is built the painted kerb is the pavement's own kerb. Block lengths differ by place (1 m towns, up to 2 m
  Sulby Straight). Paint is renewed for race week - some runs are plain in the April films. Step 2 (build) waits for
  the edge lane.
- 2026-12-19: claimed by raised-kerbs (Opus agent)
- 2026-12-19 11:45: Chris decided - "Make the raised kerbs solid at real height" (docs/decisions.md). Passed to the
  session. Step 2 at work (session raised-kerbs, edge lane, with markings.py for the kerb paint).
- 2026-12-19: merged. step 2 merged; 816 passed, 3 skipped. Switch scenery.raised_kerbs_t109 (false = the flat paint of 0.40.7). Pavement kerb painted at the row's height, lone kerbstone elsewhere (corridor's first verge column raised - in CollVerge), crossovers at dropped rows, none rows lose the band. Sheets read raised at the Gooseneck and Kirk Michael. Left - paint round corner radii, Ballaugh K052, 312 m swallowed by map-rule mouths on the sections, film-log kerb runs still flat (35,700 L, 54,200 L, 46,950 R, 59,950-60,050), stone top 0.05 m deep (film about 0.3 m at the Gooseneck). Lap 0.40.8 must show about 13 km painted and RaceSurface identical
- 2026-12-19: checked. 0.40.8 lap - 12,876 m raised and painted (5,838 m pavement kerb, 7,038 m lone stone), 583 m of the films' raised kerb inside mouths not drawn, flat kerb paint 14,581 to 1,750 m, worst view +1,085 triangles, collision 218,091. Renders at 700, 23,020, 38,090, 40,905, 58,860, 59,590 show the stones proud of the road. LEFT for a later slice - lone stone top 0.05 m deep, paint stops at mouths, film-log kerb runs and Ballaugh K052 still flat, some plain grey blocks at the Governor's dip
