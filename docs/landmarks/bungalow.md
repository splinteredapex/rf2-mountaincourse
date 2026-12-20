# The Bungalow: tram station, stone hut, railway board, crossing and footbridge (about 49,400-49,750 m)

Review, research and remodel, 15 Dec 2026 (landmark pass B). Switch: `scenery.remodel_bungalow_station` in
`config/course.yaml`. True gives this remodel: the station, the stone hut and the railway board. False gives the 0.30.0
station, kept in `config/landmarks.yaml` under `switch: "!remodel_bungalow_station"`, with no hut entry and no board.

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = my judgement or a size scaled by eye.

## Where

- Bungalow Station: map footprint 15.7 x 7.8 m, long axis at 102 deg, on the right beyond the tram crossing, at about
  49,600-49,640 m.
- The stone hut: map 5.6 x 4.1 m at about 49,620 m R.
- The Snaefell Mountain Railway crosses the road at the Bungalow. The temporary race-week footbridge stands at
  49,250-49,350 m.
- 2023 onboard (`work/video_2023`): 1027.5-1029.0 s, with frames at 49,480, 49,580, 49,650, 49,700 and 49,740 m.
  2025 onboard (`work/video_harrison`): frames at 49,650 and 49,740 m.

## Faults in 0.30.0 (renders `b_49480`, `b_49560`, `b_49610_--triple`, `b_49620`, `b_49700`, `b_49740`)

1. The station had a hipped roof and a cream veranda on white posts. The building is the 2001-02 rebuild:
   - rubble-stone walls to about 2.4 m under a dark stained boarded band;
   - a very steep slate roof with deep dark fascias and boarded gables;
   - a big glazed panel high in one gable;
   - small dark windows and a glazed door;
   - a dark timber palisade with a BUNGALOW STATION board on it.

   All SEEN in photographs of 2007 and 2023. The 2023 onboard (49,580 m) shows the dark building with its steep
   roof and a gable to the approach.
2. The stone hut beside the station was a grey pebbledash box (the film rule's default). It is a small dark
   rubble-stone hut under a steep slate gable (SEEN, Geograph 8016402 and 8016393).
3. The cream Snaefell Mountain Railway board by the line was missing (SEEN, Geograph 7634778).
4. Checked and left as is: the tram crossing (track, Fell rail, poles and cross-arms, white gates; an earlier entry
   from Geograph 8385399), the footbridge, the Joey Dunlop statue and the moor turf.

## Research (sources; photographs are reference only, not in the repo)

- Geograph 1925920 (19 Jul 2007, Neil Owen, CC BY-SA 2.0): the station from the road, showing the stone, boards, steep
  roof and palisade.
- Geograph 8016412, 8016402, 8016393 and 8016122 (3 Oct 2023, N Chadwick, CC BY-SA 2.0): the station from several
  sides, the glazed gable, the stone hut and the palisade with its board.
- Geograph 7634778 (25 Oct 2023, Basher Eyre, CC BY-SA 2.0): the cream board on two posts by the line, reading
  SNAEFELL MOUNTAIN RAILWAY / BUNGALOW STATION in dark brown capitals with an arrow.
- Geograph 8385399 (2025): the crossing (used by the earlier remodel; rechecked).
- 2023 onboard 1027.6 s: the dark building, its steep roof, a gable to the approach, and a second small dark building
  to its right.

## What was remodelled (`config/landmarks.yaml`, `pipeline/landmark_models.py`, `config/branding.yaml`)

- **Bungalow tram station** uses the new dedicated builder `mountain_station`, built from the model alone
  (`model_only`):
  - stone walls (`stone_manx`) to 2.4 m, then a dark timber band up to the 3.1 m eave;
  - a 52 deg slate roof with 0.6 m eave and 0.35 m verge overhangs, soffits, a black fascia and bargeboards;
  - boarded gables, and a 3.4 x 2.6 m glazed panel with mullions and transoms in the gable nearest the road;
  - on the road side, four dark windows, a glazed door and the BUNGALOW STATION board (branding panel
    `bungalow_station_name`, drawn by our code);
  - a dark palisade 1.6 m out and 1.1 m high, split around the door.
- **The stone hut** is a new building-style entry: stone walls (`stone_manx`) and a slate gable at 50 deg, one 2.4 m storey.
- **The railway board** is a new board 9 m from the edge at 49,625 m R, 2.2 x 1.3 m, facing the road (panel
  `bungalow_smr_board`: cream, dark brown lettering, an arrow; drawn by our code).
- ESTIMATED:
  - every height, the pitch and the overhangs;
  - the window and door places;
  - which gable has the glazing (taken as the one nearest the road, which matches the film's gable to the approach);
  - the board's place (+-30 m) and size.

## Cost (section builds `lmb_bung` on and `lmb0_bung` off)

See "Measured cost" at the end of this file.

## Renders

All under `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksB/`:

- Before: `before/b_49480.png`, `before/b_49560.png`, `before/b_49610_--triple.png`, `before/b_49620.png`,
  `before/b_49700.png`, `before/b_49740.png`, and the sheet `before/sheet_bung_b.jpg`.
- After: `after/a_49560.png`, `after/a_49610_--triple.png`, and the before/after sheet `after/sheet_bung_ba.jpg`.
- Film: `film/f23/video_2023_at_49480.jpg` to `film/f23/video_2023_at_49740.jpg`, `film/fh/video_harrison_at_49650.jpg`,
  `film/fh/video_harrison_at_49740.jpg`, and the crop `film/crop_bung1.png`.
- Reference photographs: `web/geo_1925920.jpg`, `web/geo_8016412.jpg`, `web/geo_8016402.jpg`, `web/geo_8016393.jpg`,
  `web/geo_8016122.jpg`, `web/geo_7634778.jpg`, `web/geo_8385399.jpg`, and the sheets `web/sheet_bung.jpg` and
  `web/sheet_bung2.jpg`.

## Pass E (15 Dec): range fix

- In section builds the railway board (and the Crosby totems) stood at the section's end when their station lay
  outside it; `name_board` and `totem` now use the landmark anchor, which skips them outside the section. The same fix
  for "Bungalow, stone hut by the station" (`_match_buildings` station_ref) and for the round bales
  (`pipeline/dressing.py`). Lap builds are unchanged (every station is inside).

## Open items

- The Victory Cafe's white script lettering on its charcoal blocks (60-85 m off the road; low priority at that distance).
- The station's platform canopy and benches on the track side (not seen from the road).
- The text on the railway board is drawn from the photograph's layout; its exact font is not matched.

## Measured cost

Section builds `lmb_bung` (49.10-50.05 km, switch on) and `lmb0_bung` (switch off); `tools/view_budget.py` at a
50 m step, plus a count of the scenery.obj faces within 45 m of 49,620 m.

- The station, hut and board together: -144 triangles and +4 objects. The 0.30.0 veranda and hipped roof cost about
  as much as the new steep gable, and the board and the dedicated model add separate material objects.
- Whole section: 357 objects and 311,761 triangles, against 352 and 312,033 switched off.
- Worst 180-degree view (49,350 m): 176 objects (+5) and 240,319 triangles (-276).
- The lap's worst view in v0.30.0 was 1,244,715 triangles and 891 objects (budgets 1.5 M and 1,200), so the change leaves the worst view inside the budget with room to spare. There are no new textures: the new branding panels go into the existing `bld_brand` atlas, which stays 2048 x 2048.

## T-103 (19 Dec 2026): the crossing's signals, and the objects on T-110's forecourt

Sources: SEEN = 2022 car film 2,741.5-2,744.0 s, June 2025 Mountain film 314.0-315.8 s, April 2025 360 lap
3,144.0-3,147.0 s, 2023 onboard 1,027.4-1,028.4 s (frames private, `work/sulby_church/film/`).

**Signals** (switch `scenery.bungalow_signals_t103`; rows at the end of `data/roadside_reference.csv`; models
`street_furniture.lx_signal_stacked` and `lx_signal_back_one`):

- The riders' signal stands at the stop line, 49,622 L (was 49,640 L). SEEN 2022 2,742.5 s, Mountain 315.0 s, 360 lap
  3,145.0 s: a straight grey post with two signal heads **one above the other**, the St Andrew's cross between them and
  a KEEP CROSSING CLEAR plate below. The 0.40.13 model drew the heads side by side.
- Two signals for the other way, backs to the riders, each with one head, the cross on top and a plate: 49,655 L
  beyond the rails and 49,660 R on the kerbed island (SEEN car 2,743.5 s, 360 lap 3,146.0 s). The 0.40.13 build had
  one, at 49,667 L.
- Both stand on the layout's tarmac at its own height (`street_furniture.ON_PADS`); the posts go 0.2 m into the
  ground by design.
- Not drawn: the blue padded cylinder at the post's foot (April 2025 only; the June 2025 race-week film shows a bare
  post). ESTIMATED: heights (heads at 2.5 m and 4.15 m), plate size.
- Seen, not drawn: the yellow box's "AHEAD ONLY" markings at the forecourt (360 lap 3,145 s; the layout's open item).

**Objects on the forecourt** (switch `scenery.bungalow_pads_t103`, plus `race_runs_on_pads_t103`):

- The tramway landmark draws no ballast, rails, Fell rail, fence or gate on the layout's pad (`clear_pads`); T-110
  draws the rails in its tarmac. The grey post-and-rail fence no longer stands across the forecourt and the yellow box
  (SEEN: an open level crossing in every film).
- The railway board moves from 9 m to 16 m past the edge, onto the grass beyond the forecourt.
- The blue water-filled blocks (49,596-49,625 R) stand across the station's front, 13 m past the edge, with open tarmac
  between them and the course; the two pairs of bales stand in front of them at 11.8 m (SEEN 2023 1,027.4-1,028.4 s).
  `config/dressing.yaml` race_day.bungalow_t103.
- Race runs and pieces stand on a pad's own height, lap-wide (`race_runs_on_pads_t103`); at the Bungalow they stood
  0.07-0.14 m into it.

Checks (section builds 48.9-50.2 km, 19 Dec, with T-110 merged): switches off, `track.obj` and `scenery.obj`
byte-identical with a base build of `grip-and-events`; switches on, `track.obj` same vertices and faces (35 vertex
colours of contact darkening on the right verge and the pad where the fence, board and blocks moved). `walls_on_pad`
0 objects on the tarmac (was 2, the board). `feet_on_pad`: the signals at -0.2 m (their buried foot), the blocks -0.19
to +0.0 at the foot (their 4 cm skirt on a sloping pad) and their dark filler caps at +0.72-0.83 (the block tops), the
far bales -0.03 to +0.42 (round), the 49,680 R warning sign's post -0.30 m (its buried foot) and its plate +1.60 m (over
another cell). Cost per view: 49,606 126 objects (+0), 108,003 to 106,821 triangles (the fence went). Sheet:
`work/sulby_church/sheets/bungalow_signals.png` (private).

