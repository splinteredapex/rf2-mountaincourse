# Guthrie's Memorial (about 43,000 m, right)

Review, research and remodel, 15 Dec 2026 (landmark pass D). Switch: `scenery.remodel_guthrie` in `config/course.yaml`
(true = this remodel; false = the 0.30.0 memorial, kept in `config/landmarks.yaml` under `switch: "!remodel_guthrie"`).

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = judgement or a size scaled by eye.

## Where

- Map point "Guthrie's Memorial", right of the course on the Mountain Road above Ramsey; built 43,002 m, 7.3 m off the
  centre line. 2023 onboard 903.2-903.7 s.

## Faults in 0.30.0 (render `before/b_42985s.png`, `b_42970.png`, `b_43000.png`)

1. A stepped square pyramid of four courses under a 3.6 m pointed granite obelisk, about 6 m in all. The memorial is
   a ROUNDED cairn of big rough grey stones about head high with a slim square stone pillar, flat-topped, standing on
   it (SEEN, photograph and film).
2. No platform, no wall: it stands on a flagged platform behind a low stone wall with slate coping on its road side
   (SEEN, photograph).
3. A bronze plaque; the cairn's face carries a dark inscribed slab and a small white plaque at its foot.

## Research (sources)

- **Photograph:** Geograph 37732, Andy Stephenson, 14 Aug 2005, CC BY-SA 2.0 (via Wikimedia Commons). Reference only
  (scratch `web/guthrie_geograph37732.jpg`, not in the repo). SEEN: beehive cairn of rough slate stones, slim
  flat-topped pillar about as tall as the cairn, dark slab with the inscription, white plaque on the platform,
  flagged platform with a low curved wall and coping, the stone shelter with a pyramid roof beyond.
- **Film:** 2023 onboard 903.2-903.7 s (crops `film/c_guth1-3.jpg`, blurred at speed): a dark rounded mass with a
  pillar on the right, a low wall along the road, fence posts.
- Wikipedia "Guthrie Memorial": built 1939 by public subscription where Jimmie Guthrie retired in the 1937 Senior.
  The 2005 photograph is older than the 2016-2026 window; the 2023 film agrees with it in outline.

## Remodel

- `memorial_tower` form `cairn_pillar` (`pipeline/landmark_models.py` `_cairn_pillar`): a level flagged platform at the
  cairn's ground, cut into the slope (its sides run down to the lowest corner); a low coped U-wall round its road side
  and ends; a beehive cairn of jittered rubble rings (`bulge` 1.7, five rings, eleven sides, a fixed seed); a tapered
  square pillar in `memorial_granite`; a dark slab on the road face and a small white plaque.
- SEEN: every part and its arrangement. ESTIMATED: every size (cairn 2.7 m across, 1.8 m high; pillar 2.0 m, 0.36 m
  square tapering to 0.30; platform 6.4 x 4.6 m; wall 0.6 m), the stones' jitter, the distance from the verge.

## Cost

Measured with `tools/view_budget.py <section> --step 25` on section builds with the switch on and off (15 Dec; section 42.75-43.25 km): the build 159,887 -> 160,092 triangles (+205), objects 211 -> 212 (+1); per view median 124,189 -> 124,394. No new texture.

## Renders and sheets (scratch, not in the repo)

`C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksD/`: `sheet_guthrie.jpg`
(photograph | before | after), `before/b_42985s.png`, `after/a_42985s.png`, `web/guthrie_geograph37732.jpg`.

## Pass E (15 Dec): seated platform, beehive cairn

- `scenery.guthrie_seat` (a second entry, `switch: [remodel_guthrie, guthrie_seat]`): the platform sits on the mean
  ground under its corners plus 0.1 m (`platform_seat: mean`, `pipeline/landmark_models.py` `_cairn_pillar`) instead
  of the highest corner, so the road face no longer shows about 1.5 m of stone; the cairn is a dome
  (`profile: dome`, `dome_p: 2.2`, top radius 0.55 m, seven rings, jitter 0.14), more beehive than cone.
  SEEN 2023 onboard 903.2-903.5 s: the platform near the ground with a low wall, the dark rubble cairn under the
  pillar. ESTIMATED: the dome's shape.
- **The cabin was not changed**: the 2023 onboard at 902.5 s shows a dark green flat-roofed container by the parked
  cars and no stone shelter with a pyramid roof. The shelter in the photograph is older or out of the film's view.
- Cost (e_gu on vs off): +50 triangles, objects unchanged.
- Sheet: `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksE/cmp_gu.jpg` (with the film frames 903.35 s and 902.5 s).

## Open

- The cabin is drawn brown-dark; the 2023 film shows it dark green.
- A stone shelter with a pyramid roof (photograph) needs a dated source before it is modelled.
