# Glen Helen Inn (formerly the Glen Helen Hotel), about 15,450-15,500 m, left

Review, research and remodel, 15 Dec 2026 (landmark pass B). Switch: `scenery.remodel_glen_helen` in
`config/course.yaml` (true = this remodel; false = the 0.30.0 cream block, kept in `config/landmarks.yaml` under
`switch: "!remodel_glen_helen"`).

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = my judgement or a size scaled by eye.

## Where

- The brief put it at 14,400-14,600 m. It is actually at **15,450-15,500 m L**: the map footprint (20.8 x 7.4 m) touches
  the left road edge at 15,474 m.
- 2023 onboard (`work/video_2023`): 326.6-327.4 s, with frames at 15,400, 15,440, 15,445, 15,455, 15,462, 15,470 and
  15,500 m. 2025 onboard (`work/video_harrison`): 273.2 s, with frames at 15,440 and 15,480 m.

## Status

- The Inn has been **closed since 2014**. Manx Radio (2 May 2018) reported plans to demolish it for a welcome centre
  and glamping pods (planning application 16 Apr 2018). The building still stands in the 2023 and 2025 onboards
  (SEEN), so it is modelled as it stands: closed, with no pub fascia or lettering.

## Faults in 0.30.0 (renders `b_15400`, `b_15440`, `b_15470_--ahead8`)

1. A plain cream block with generic windows. The front has round-headed first-floor sashes, wide ground-floor
   windows, white frames with hoods, a black plinth and dark sills (SEEN, 2023 onboard 326.6-327.4 s).
2. A black pub fascia band with block letters between the floors. It is not on the building (SEEN, 2023 onboard
   326.9 s: plain cream render over the ground-floor windows).
3. No door. The front has a white door with a fanlight (SEEN, 2023 onboard).
4. Nothing at its foot. A low dark timber fence runs along the front (SEEN, 2023 onboard).
5. Not in scope, left open: two white blocks at about 15,470 m R, opposite the Inn, that read as unfinished.

## Research (sources)

- **Film, primary:** 2023 onboard 326.6-327.4 s. SEEN:
  - a long cream rendered two-storey front hard on the left edge;
  - a black plinth, wide white-framed ground-floor windows and first-floor sashes with round heads, dark sills;
  - a white door with a fanlight, a low dark timber fence along the foot, a slate roof and end stacks.
- **Film, second:** 2025 onboard 273.2 s. SEEN: the building still stands, unchanged in outline.
- **Photographs** (Geograph, CC BY-SA 2.0; reference only, not copied into the repo): 8396927 and 5742959 show the road
  through the glen and the car park opposite. They give the setting, not the front.
- **News:** Manx Radio, 2 May 2018 (closure since 2014; the demolition and welcome-centre plans).

## What was remodelled (`config/landmarks.yaml`, `pipeline/landmark_models.py`)

- New entry "Glen Helen Hotel" (the remodel; switch `remodel_glen_helen`, model `inn`):
  - two storeys of 3.0 m, six bays (ESTIMATED);
  - ground-floor windows 1.5 m wide and first-floor sashes 1.0 x 1.45 m;
  - round heads with white hoods on both floors (`arched.floor: [0, 1]`);
  - a black plinth and sills, a white door at 0.3 of the front, two end stacks, a 38 deg slate roof;
  - a dark timber fence 0.85 m high, 0.35 m in front of the wall.
- Style kind `detached` instead of `pub`, which drops the generic pub fascia band and its letters.
- New `inn` options (generic, shared with the Mitre): `ground_window_w`, `upper_h_share`, `front_fence`, and
  `arched.floor` as a list.
- ESTIMATED: the bay count, the window sizes, the door's place, the fence height and the storey height.

## Cost (section builds `lmb_gh` on and `lmb0_gh` off)

See "Measured cost" at the end of this file.

## Renders

All under `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksB/`:

- Before: `before/b_15400.png`, `before/b_15440.png`, `before/b_15470_--ahead8.png`, and the sheet `before/sheet_gh_b.jpg`.
- After, final: `after/a2_15440.png` and `after/a2_15470_--ahead8.png`.
- After, first pass, which still had the fascia band: `after/a_15440.png`, `after/a_15470_--ahead8.png` and
  `after/sheet_gh_a.jpg`.
- Film: `film/f23/video_2023_at_15440.jpg` to `film/f23/video_2023_at_15500.jpg`, `film/fh/video_harrison_at_15440.jpg`,
  `film/fh/video_harrison_at_15480.jpg`, and the sheet `film/sheet_gh_film.jpg`.
- Reference photographs: `web/geo_8396927.jpg`, `web/geo_5742959.jpg` and the sheet `web/sheet_gh.jpg`.

## Open items

- The two white blocks at about 15,470 m R.
- The arch hoods sit a little above the window heads in close renders. This is cosmetic: the `inn` arch head follows
  the window's frame height.
- If the Inn is demolished (the 2018 plans), switch `remodel_glen_helen` off and replace the entry with the new
  building.

## Measured cost

Section builds `lmb_gh` (14.95-15.85 km, switch on) and `lmb0_gh` (switch off); `tools/view_budget.py` at a 50 m
step, plus a count of the scenery.obj faces within 40 m of 15,474 m.

- The Inn: +1,238 triangles (Buildings +1,158, Roofs +80) and +4 objects.
- Whole section: 353 objects and 638,723 triangles, against 351 and 637,539 switched off.
- Worst 180-degree view: 226 objects (+2) and 558,196 triangles (+1,184).
- The lap's worst view in v0.30.0 was 1,244,715 triangles and 891 objects (budgets 1.5 M and 1,200), so the change leaves the worst view inside the budget with room to spare. There are no new textures: the new branding panels go into the existing `bld_brand` atlas, which stays 2048 x 2048.
