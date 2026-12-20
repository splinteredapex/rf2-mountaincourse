---
id: T-088
title: 'Stills with Windows HDR left on: tone-map the capture instead of switching HDR off'
lane: platform
sections: [all]
priority: 2
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: Chris's drive with HDR on, stills that look as the screen did
updated: 2026-12-18
---

## Objective

Chris, 18 Dec (after his drive of 0.39.1): "review if we need to disable HDR. We currently do, otherwise the screenshots look odd. But the game doesn't look its best with HDR off." The test bed (`windows/testbed.py`) switches Windows HDR off on every screen for a run, because the stills (`windows/capture_lap.ps1`, ffmpeg `ddagrab`) come out washed out with HDR on: the desktop is then captured as linear light. So he drives, and judges the look, with HDR off. Leave HDR on and convert the stills instead: capture the 16-bit linear frames and tone-map them to ordinary sRGB JPEGs (scale by the Windows SDR white level, then roll off the highlights), so the game is driven as he likes it and the stills look as the screen did.

Also say plainly what HDR does for rFactor 2 here: the game draws SDR, so with HDR on the picture is Windows' Auto HDR or the SDR-in-HDR mapping. Our look is judged from what he sees, so the stills and the offline renders should be compared in the mode he drives in.

## Start from

- `windows/capture_lap.ps1` (the ffmpeg filter chain), `windows/testbed.py` (`hdr_state`, `hdr_set`, `--keep-hdr`)
- ffmpeg `ddagrab` output formats (`output_fmt`), `zscale` and `tonemap`; the SDR white level is a Windows display setting
- Frame-rate cost matters: only one frame per tick is copied off the GPU now; keep it so
- It can be tried on the desktop with HDR on and no game running; the proof is a drive

## Acceptance

- [ ] With HDR on, a still of a known SDR picture on the desktop matches the same still with HDR off (mean colour within a few levels)
- [ ] The test bed leaves HDR as it finds it by default; a switch restores the old behaviour
- [ ] `docs/fps-run.md` updated; the cost of the capture to the game not higher
- [ ] Validated by: Chris's drive with HDR on, stills that look as the screen did

## Log

- 2026-12-18: opened by the coordinator from Chris's message after the drive
- 2026-12-18: ready. Prepared, not proved. Cause found: ffmpeg's converter clips the HDR desktop's float frames at 1.0 (SDR white is 3.0 at this PC's 240 nits), which is the washed-out look. New chain (float frame through libplacebo, gain 80/SDR white, linear to sRGB): worst patch 1 level of 255 on a made-up frame, 2 after JPEG; 10 triple stills at 2560x1440 in 1.7 s. capture_lap.ps1 -Hdr and testbed.py --keep-hdr use it (the SDR white level is read from Windows); default unchanged (HDR still turned off) until windows/hdr_capture_test.py passes on the real desktop: the screens were asleep on 18 Dec night and no display setting was touched. Auto HDR state not read. Next: run the test with screens awake, then make --keep-hdr the default.
