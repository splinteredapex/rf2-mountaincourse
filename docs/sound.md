# Trackside sound

`python pipeline/sound.py lap` (after `build_track`, `horizon` and the dressing; before `aiw.py`).
Knobs: `config/sound.yaml`. Tests: `tests/test_sound.py`.

Two things reach the game:

| What | Where in the game files | From |
| --- | --- | --- |
| **Reverb**: how much the car sound echoes at each point of the road | `wp_reverb=(level)` on every AI waypoint in the `.aiw` | `build/lap/sound_zones.csv` (level and class every 5 m) |
| **Ambient sound**: looping sounds placed beside the road | `AMBIENTSOUND=generic { FILE= ATTENUATION= POSITION= }` blocks at the end of the `.cam` | `build/lap/ambient_sounds.csv`, the `.wav` loops in the layout folder |

`build/lap/sound_profile.png` shows the reverb along the lap and a map of the emitters.

## Reverb

Worked out from what the build placed, not from a separate guess. Every vertex of a reflecting mesh
within 28 m of the road is put on its station and side:

- **Walls and buildings** (stone, brick, render: 1.0; earth banks 0.45; hedges 0.25; wire fences 0;
  bales and air fences 0.15). A surface counts more the taller it is (full at 4 m) and the closer
  (full within 6 m of the centreline, nothing beyond 28 m).
- **Steep banks and rock cuttings**: verge ground rising at least 0.6 m per metre from the edge.
- **Both sides** walled = a village street, which adds the "canyon" term.
- **Tree crowns** over and beside the road (canopy): a softer, diffuse echo.
- **Road bridges** (parapets both sides) and **footbridges** over the course (overhead), from
  `landmarks.csv`.

Level = 0.6 x mean of the two sides + 0.4 x the weaker side + 0.3 x canopy + 1.0 x overhead, capped
at 1 and smoothed over 25 m. v13 numbers: median 0.18, 90th percentile 0.40; above 0.7 at the road bridges and footbridges,
Kirk Michael, Ballaugh, Sulby and Ramsey; near 0 across the open Mountain.

`aiw_reverb` in `config/sound.yaml`: `level` (default) writes `0.000` to `1.000`; `flag` writes 1
where the level is at least `flag_threshold`; `off` writes 0 everywhere, as v12.
`build/lap/aiw_variants/reverb_off.aiw` is the same file with reverb 0, to rule it out if the AI or
loading misbehaves.

## Ambient emitters (v13: 191)

| Kind | Where | Count | Basis |
| --- | --- | --- | --- |
| Wind (`wind`, `wind_gusts`) | open ground above 230 m (Mountain Mile to Brandish, top of Barregarrow), louder higher up, none under trees | 45 + 15 | estimated: height and canopy |
| Birds (`birds_a`, `birds_b` alternated) | woods of 90 m or more with crowns over the road, 14 m into the trees on the treed side | 70 | canopy height data (seen from satellite) |
| Stream | water within 45 m of the road (Glen Helen to Sarah's Cottage, Ballaugh, Sulby, the Mountain streams...), on the water | 35 | map water (OpenStreetMap/Overture) |
| Crowd (`crowd_a`, `crowd_b`) | viewing spots, volume by density | 26 (v12 enclosures); 80 with the 89 viewing spots of the crowds work | `build/lap/crowd_spots.csv` or `data/viewing_spots.csv` from the crowds work; until it lands, the 13 enclosures in `config/dressing.yaml` at density 0.6 |

Per-kind caps (`max`) and a total cap (`max_total: 250`) keep the count down. Positions are in the
same axes as the cameras (east, up, north).

## The sound files

Seven 24 s mono 16-bit 44.1 kHz loops (2 MB each, 14 MB), all **synthesised** by
`pipeline/soundgen.py`: no recordings, nothing to credit. They loop without a click (the tail is
cross-faded into the head) and are levelled to `audio.target_rms_dbfs`. Names start `SMC_amb_` so
nothing clashes with another mod.

- wind: shaped noise with slow gusts and a whistle that rises with the gust
- stream: thousands of tiny rising bubbles over a gurgling bed
- birds: leaf rustle plus chirp runs, trills, two-note whistles and fluty warbles, near and far
- crowd: 48 synthetic voices (pitched pulses through vowel formants, in speech-like bursts, taking
  turns) with a hubbub bed and slow swells

To use a real recording instead: a **CC0** file at `assets/sound/<kind>.wav` (committed, and listed
below) or any file at `private/sound/<kind>.wav` (never committed) replaces the synthesised loop;
it is converted to mono 44.1 kHz and levelled the same way. Credits for recordings used: none yet.

## Seen and estimated

- Seen: walls, buildings, banks and bridges (map and film log), tree crowns (canopy data), water (map).
- Estimated: every reflectivity and weight above; the wind height threshold; bird density; crowd
  density until the crowds data lands; every volume.
- Unknown until the game is run: what `wp_reverb` does and its range; what the four
  `ATTENUATION` numbers mean (we copy the developer guide's example `1.0, 0.75, 3.0, 0.022` and
  treat the first as volume); whether the game wants mono or stereo files.

## Checks for the Windows run (Run 13)

1. **Stock reference first (5 min).** Find a stock `.cam` with an `AMBIENTSOUND` block (loose under
   `ModDev\Locations`, or unpack a stock track's layout MAS with ModMgr) and paste one block and its
   `.wav` format (channels, rate) into the findings. In the stock `.aiw` files, list the distinct
   `wp_reverb` values (`Select-String wp_reverb | group`).
2. **Loads.** No warning box or trace-log line about `SMC_amb_*.wav` or `AMBIENTSOUND`.
3. **Hear it.** Stop the car (engine off if possible) at Glen Helen (birds), Sulby Bridge (stream),
   Creg-ny-Baa (crowd), Mountain Mile (wind). Each audible? Too loud or too quiet? Fades out within
   about 100 m? A replay TV camera at the same spots is the easiest way to listen.
4. **Reverb.** Drive Kirk Michael village, then the open Mountain: is the car echoier in the
   village? If there is no difference, set `aiw_reverb: flag` and try again; if the stock values from
   check 1 are whole numbers, `flag` is the likely right mode.
5. **No cost.** Frame rate and load time the same as without (swap `reverb_off.aiw` and delete the
   `AMBIENTSOUND` blocks from a copy of the `.cam` to compare, only if something looks worse).
