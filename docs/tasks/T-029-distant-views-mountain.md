---
id: T-029
title: Distant views from the Mountain
lane: far
sections: [4A, 4B, 4C]
priority: 1
status: checked
depends: []
owner:
branch: mountain-views
needs_chris:
validated_by: Chris's drive over the Mountain
updated: 2026-12-18
---

## Objective

Chris, 17 Dec: "We must prioritise distant views over the mountain section of the track as this is critical for immersion; at the moment distant views are far too basic."

## Start from

- SEEN: stills `c029_021.jpg` (46,284 m), `c030_012.jpg` (48,347 m), `c030_025.jpg` (49,558 m) and `c031_026.jpg` (52,122 m) in `out/capture/drive_20261217_1952_20261217_1952`: hills are one smooth grey-brown, a tile grid shows on the slope at 49,558 m, and the sea is pale or missing. The 2023 film at 48,300 m has green and gold slopes and a strong blue sea
- `docs/far-view.md` has the colours measured from the film, and game haze settings never tried; `pipeline/horizon.py`, `pipeline/farland.py`, `pipeline/moorart.py`
- `config/materials.yaml` and `moor_value` (moor brightness, never judged)

## Acceptance

- [ ] For 10 viewpoints from Guthrie's to Creg-ny-Baa: what is really in view (named hills, coast, plain, towns), from the map and height data, checked in a film
- [ ] Each view beside its film frame: skyline, field pattern, heather and grass colour, sea and haze
- [ ] No visible tiling
- [ ] Triangles in the worst Mountain view within budget; 1 % low there stays over 150
- [ ] Validated by: Chris's drive over the Mountain

## Log

- 2026-12-17: rewritten and raised from Chris's feedback on 0.36.0. The lowland part is now T-051
- 2026-12-17: ready. ESTIMATED (line of sight over the Copernicus 30 m height model; list in work/refpack/mountain_views.csv, 11 viewpoints). Hailwood's Height to Keppel (50.8 to 53.6 km) looks down the whole south of the island: South Barrule, Cronk ny Arrey Laa, The Mount, Langness, Mull Hill, with sea behind Langness. Kate's Cottage has sea across the whole view ahead and Douglas Head to the right. Creg-ny-Baa has Onchan, Douglas Head, Carnane and Langness. Verandah and Bungalow are closed in by near hills, with sea only behind or to the side. Trees and houses are in the height model, so a narrow gap may be wrong: check in the film. The height file ends at 4 W and 55 N, so Cumbria is not judged
- 2026-12-17: ready. ESTIMATED: land across the sea, from eight neighbouring Copernicus 30 m tiles (work/refpack/dem) by line of sight. Kate's Cottage and Creg-ny-Baa: Wales, 88 to 129 km, about straight ahead from Creg-ny-Baa. Windy Corner, Bungalow and Creg-ny-Baa: Cumbria, 74 to 99 km, to the left. Guthrie's and Mountain Box: Ireland to the right, Scotland behind. Only on clear days: a thin, pale skyline, its own switch, after the near hills, moor and sea are right. Check a clear-day film or photo first
- 2026-12-17: claimed by mountain views agent
- 2026-12-18: merged. Merged e15236a (branch commits 1bb9832, bc89ae8); 439 tests pass after the merge. Cause found for the flat grey slopes: on the IBL shader the moor's vertex colour does not show (an offline render of 0.36.0 matches Chris's stills only without it) and its grain tiles every 2 m. Now: moor ground back on the legacy shader (pbr.scenery.moor_ground_legacy), the measured Sentinel-2 pattern on moor further than 40 m from the road (moor_measured, pipeline/moortint.py), a bluer sea (horizon.far_land.sea_blue). Ten film | before | after sheets in work/mountain_views_t029/sheets; far slope hue 67 to 59 (film 50), patchiness 0.091 to 0.119 (film 0.088). No skyline error found against the film. Coordinator's review: more varied than the grey, but the offline sheets show orange patches beside the road at the Verandah and Windy Corner that the film does not have, the sea is outside the sheets' view, and the far land renders too green; the helper says the renderer exaggerates the warm drifts (0.19.2 game stills were olive). UNSEEN in the game: all of it. Not done: landmarks in the far view (T-052)
- 2026-12-18: checked. In lap build 0.37.0 (18 Dec, not exported): tests 457, pre-flight 0, film check 97.3 / 88.4 / 20, reviewed in docs/reviews/review-v0.37.0.md. Not validated: needs Chris's drive.
