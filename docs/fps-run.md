# fps run: checklist for the gaming PC (one sitting, about an hour)

Latest result: 0.35.1 at Full, 15 Dec 2026 (whole lap 232 avg, 1 % low 142; only 13-14 km under the floor; High not
yet run): `docs/handoff.md`. This run gives fps by km and 1 % lows for the
installed build at Track Detail **Full** and **High**, with pass/fail for **60 fps on the Sim Centre's RTX 3080s**.
The 3080 figures are **ESTIMATED** from this PC (RX 7900 XTX, 9800X3D, three 2560 x 1440): see "How the verdict is
made" below. Tools: `TestBed.exe` (`windows/testbed.py`, records everything), `tools/fps_report.py` (the report).

## Before you start (5 minutes)

1. The build: whatever is in ModDev (0.29.0 on 14 Dec; 0.30.0 or later if it has been installed since). Write down
   the number on the loading screen. The repo's `build/lap` should be the same build (the report places frames on
   its stations); if it is not, the km are still right to within a few hundred metres.
2. PresentMon is at `work\tools\presentmon\PresentMon-2.6.1-x64.exe` (approved; never committed). Nothing to install.
3. Close other heavy programs (browser video, OBS). Leave Discord etc. if you must; their frames are ignored.

## The two laps

Do this twice: first at **Full**, then at **High**. Everything else stays the same both times.

| Step | Lap 1 | Lap 2 |
| --- | --- | --- |
| Start capture (the single command, in a terminal at the repo root) | `.\TestBed.exe --name fps_full --no-sheets` | `.\TestBed.exe --name fps_high --no-sheets` |
| In rF2: Settings > Graphics, **Track Detail** | **Full** | **High** |
| Session | Practice, **no AI opponents**, the car you usually drive (same car both laps) | same |
| Drive | out of the pits, **one full lap** at a steady normal pace, no stops; do not pause or open menus on track | same |
| Stop capture | Esc to the menu, **Exit the game from the menu** (not Alt+F4). The test bed stops PresentMon and the logger by itself and prints the fps summary | same |

TestBed starts and stops everything itself: it turns HDR off (and back on after), closes Steam, starts the screen
stills, the lap logger and PresentMon, launches ModDev, waits for the game to close, then prints a summary.
If changing Track Detail needs a restart of the session, change it before you leave the pits.

**HDR (T-088, 18 Dec 2026).** By default the test bed still turns Windows HDR off for the run, because an 8-bit grab of
an HDR desktop is washed out. `.\TestBed.exe --keep-hdr` leaves HDR on and takes the stills through an HDR chain
(`capture_lap.ps1 -Hdr`: the screen's linear 16-bit frame, divided by the Windows SDR white level, written as sRGB;
240 nits on the gaming PC, SEEN 18 Dec). The chain is within 2 levels of 255 on a made-up frame
(`python windows/hdr_capture_test.py --self-test`), but is ESTIMATED on the real desktop until
`python windows/hdr_capture_test.py` has passed once with HDR on and the screens awake (it shows a colour card for
14 s and changes no setting). When it passes, `--keep-hdr` becomes the default. rFactor 2 draws SDR: with HDR on,
what is seen is Windows' mapping of that picture (and Auto HDR if it is switched on), not more detail from the game.

Graphics settings to leave as they are (ModDev, Run 11): 7680 x 1440 borderless, MSAA 4, Shadows as set,
Texture Detail as set. Two to check once, before lap 1:
- **Auto Detail Framerate** (Settings > Graphics, if shown): **0 / off** for these laps, or the game lowers detail by
  itself and the numbers mean nothing.
- **V-Sync / frame limit**: off if it is easy. If it stays on, nothing reads above 165 fps; that is fine (the pass
  mark is 110), just say so.

**What to note while driving** (on paper or by voice, nothing else): the frames are placed on the lap automatically,
so you do not need km markers. Note only
- any **stutter or hitch you feel**, by corner name (e.g. "hitch at Ballacraine", "jerky through Ramsey");
- anywhere you **stopped, spun or went off**, so a slow stretch is not misread;
- the build number and that Auto Detail was off.

The report gives these places by name anyway: Quarterbridge, Glen Helen, Kirk Michael, Ramsey, the Verandah,
Windy Corner, Creg-ny-Baa (plus every km, and Douglas at 2 km, the worst view on paper).

How long: each lap is about 20-25 minutes plus loading (up to 2 minutes cold). Both laps and the report: about an hour.

## After lap 1 (one-minute check)

Look in `out\capture\fps_full_<date>_<time>\`: `presentmon.csv` should be there and several MB. If it is missing or
tiny, open `presentmon.log` beside it and send it to Claude before lap 2 (the drive still counts for the stills).

## The report (one command)

```
python tools/fps_report.py Full=out/capture/fps_full_<date>_<time> High=out/capture/fps_high_<date>_<time>
```

It finds each lap's logger file (`out\rf2_state_<time>.csv`) by itself and writes `fps_report.md` in the Full
folder (plus `fps_by_km_Full.csv`, `fps_by_km_High.csv`): a summary line per run with the verdict, the named places,
every km, and Full and High side by side. Send Claude `fps_report.md` and your notes. If a logger file was not found,
the run is reported by minute instead of by km; give it with `--state out/rf2_state_<time>.csv` (one run at a time).

## How the verdict is made (ESTIMATED)

- Frame time: PresentMon's time between presents for `rFactor2 Mod Mode.exe`; only frames with you in the car count.
- Average = frames / seconds; **1 % low** = 1000 / the 99th-percentile frame time (the slowest 1 % of frames).
- The rigs (RTX 3080) are taken as 1.67-1.83 times slower than this PC at the same 7680 x 1440 (review-v16w,
  `docs/performance.md`), so **60 fps on a rig = 100-110 fps here**. Each km's 1 % low is shown as a 3080 range:
  **PASS** at 110+ here (60+ even at the slow end), **MARGINAL** 100-110, **SHORT** below 100. A lap passes when its
  worst km passes.
- Not measured: the factor is from published raster benchmarks, not a run on a rig, and the rig CPU (5800X3D) is
  slower a thread than the 9800X3D. **The rigs are three projectors at 120 Hz, 5760 x 1080 combined** (Chris, 15 Dec
  2026; corrects a 60 Hz note of 14 Dec), about 44 % fewer pixels than this PC's 7680 x 1440, so the GPU verdicts here are on the safe side; the CPU
  side (objects, draw calls) is not. **Target (Chris, 15 Dec 2026): a steady 60 fps is pass/fail (it divides 120 Hz evenly, each frame shown twice);
  120 fps is the aim wherever switches get there without losing looks.** 120 on a rig reads as about 200-220 fps here,
  so the report also marks each km against that (AIM met at 220+ here). One lap on a rig with the same tools would replace the estimate.
