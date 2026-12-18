"""Does the HDR capture of windows/capture_lap.ps1 (-Hdr) give true colours? Run with Windows HDR ON.

    python windows/hdr_capture_test.py [--screen 0] [--sdr-white 240] [--self-test]

It shows a card of 18 known sRGB patches full screen on the main screen for a few seconds (it closes by
itself; nothing is clicked), grabs that screen twice with ffmpeg ddagrab (once as the capture does without
-Hdr, 8 bits; once through the HDR chain) and prints how far each patch is from what was shown, in levels
of 0-255. PASS: every patch within 6 levels through the HDR chain. Then `testbed.py --keep-hdr` gives
stills that can be compared with the films, and HDR need not be turned off for a drive (T-088).

It changes no display setting. The screens must be awake (ddagrab gets no frame from a sleeping screen:
the grabs then time out and the test says so). --screen is the ddagrab output of the main screen
(0 = centre on the gaming PC). The two captures are kept in out/capture/hdr_test/.

--self-test needs no screen: it runs the chain on a made-up HDR frame (the card at SDR white, as linear
16-bit float) and prints the same errors. It checks the arithmetic of the chain, not the desktop.
"""
from __future__ import annotations
import argparse
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PATCH = [(0, 0, 0), (32, 32, 32), (64, 64, 64), (96, 96, 96), (128, 128, 128), (160, 160, 160),
         (192, 192, 192), (224, 224, 224), (255, 255, 255), (200, 30, 30), (30, 160, 40), (30, 60, 200),
         (120, 104, 70), (87, 109, 74), (90, 96, 100), (230, 200, 40), (150, 200, 235), (60, 45, 35)]
PASS_LEVELS = 6


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import os
    hits = sorted(Path(os.environ.get("LOCALAPPDATA", "")).glob("Microsoft/WinGet/Packages/**/ffmpeg.exe"))
    if not hits:
        raise SystemExit("ffmpeg not found: winget install Gyan.FFmpeg")
    return str(hits[0])


def hdr_chain(sdr_white, w=1280, h=720, download=True):
    """One screen's HDR frame -> w x h sRGB. The same text as $one in windows/capture_lap.ps1: keep them alike."""
    gain = f"{80.0 / sdr_white:.6f}".rstrip("0")
    lin = "color_trc=linear:color_primaries=bt709:colorspace=gbr:range=pc"
    return (("hwdownload," if download else "") + f"format=rgbaf16le,setparams={lin},"
            f"libplacebo=w={w}:h={h}:{lin}:tonemapping=clip:gamut_mode=clip:format=gbrpf32le,"
            f"colorchannelmixer=rr={gain}:gg={gain}:bb={gain},"
            "zscale=tin=linear:t=iec61966-2-1:pin=bt709:p=bt709:min=gbr:m=gbr:rin=pc:r=pc,format=bgra")


def card(w, h):
    img = np.zeros((h, w, 3), np.uint8)
    cw, ch = w // 6, h // 3
    for k, c in enumerate(PATCH):
        r, q = divmod(k, 6)
        img[r * ch:(r + 1) * ch, q * cw:(q + 1) * cw] = c
    return img


def errors(img):
    """Largest channel error of each patch, read at its centre (median of a small block)."""
    h, w = img.shape[:2]
    cw, ch = w // 6, h // 3
    out = []
    for k, c in enumerate(PATCH):
        r, q = divmod(k, 6)
        y, x = r * ch + ch // 2, q * cw + cw // 2
        got = np.median(img[y - 3:y + 4, x - 3:x + 4].reshape(-1, 3).astype(float), axis=0)
        out.append(int(np.abs(got - np.array(c)).max().round()))
    return out


def linear(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def self_test(sdr_white, work):
    w, h = 96, 48
    frame = np.ones((h, w, 4), np.float16)
    frame[..., :3] = linear(card(w, h)) * (sdr_white / 80.0)
    raw, out = work / "synthetic_rgbaf16.raw", work / "synthetic_out.raw"
    frame.tofile(raw)
    subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgbaf16le",
                    "-s", f"{w}x{h}", "-i", str(raw), "-vf", hdr_chain(sdr_white, w, h, download=False),
                    "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", str(out)], check=True, timeout=120)
    return errors(np.fromfile(out, np.uint8).reshape(h, w, 3))


def show_card(secs):
    import tkinter as tk
    from PIL import Image, ImageTk
    root = tk.Tk()
    w, h = root.winfo_screenwidth(), root.winfo_screenheight()
    root.overrideredirect(True)
    root.geometry(f"{w}x{h}+0+0")
    root.attributes("-topmost", True)
    ph = ImageTk.PhotoImage(Image.fromarray(card(w, h)))
    tk.Label(root, image=ph, borderwidth=0).pack()
    root.after(int(secs * 1000), root.destroy)
    root.mainloop()


def grab(screen, chain, fmt, path):
    src = f"ddagrab=output_idx={screen}:framerate=5{fmt}"
    try:
        r = subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", src,
                            "-vf", chain, "-frames:v", "1", str(path)], capture_output=True, text=True, timeout=25)
    except subprocess.TimeoutExpired:
        return "no frame in 25 s (is the screen asleep?)"
    return None if r.returncode == 0 and path.exists() else (r.stderr.strip() or "ffmpeg failed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--screen", type=int, default=0, help="ddagrab output of the main screen")
    ap.add_argument("--sdr-white", type=float, default=None, help="nits; default: read from Windows")
    ap.add_argument("--self-test", action="store_true", help="made-up frame, no screen")
    a = ap.parse_args()
    work = ROOT / "out" / "capture" / "hdr_test"
    work.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(ROOT / "windows"))
    import testbed
    state = testbed.hdr_state()
    white = a.sdr_white
    if white is None:
        got = [testbed.sdr_white(ad, tid) for ad, tid, _s, on in state if on]
        white = next((g for g in got if g), 240.0)
    print(f"HDR on for {sum(1 for s in state if s[3])} of {len(state)} screens; SDR white {white:.0f} nits")

    if a.self_test:
        e = self_test(white, work)
        print("made-up frame through the HDR chain: worst patch", max(e), "levels", e)
        raise SystemExit(0 if max(e) <= PASS_LEVELS else 1)
    if not any(s[3] for s in state):
        raise SystemExit("Windows HDR is off: turn it on (Win+Alt+B) and run this again.")

    from PIL import Image
    t = threading.Thread(target=show_card, args=(14,))
    t.start()
    import time
    time.sleep(3)                                   # the card is up and Windows has composed it
    results = {}
    for name, chain, fmt in (("8 bit (as now)", "hwdownload,format=bgra", ""),
                             ("HDR chain", hdr_chain(white, 1280, 720), ":output_fmt=rgbaf16")):
        path = work / (("hdr_chain" if fmt else "eight_bit") + ".png")
        path.unlink(missing_ok=True)
        err = grab(a.screen, chain, fmt, path)
        results[name] = err if err else errors(np.asarray(Image.open(path).convert("RGB")))
    t.join()
    ok = True
    for name, r in results.items():
        if isinstance(r, str):
            print(f"{name}: {r}")
            ok = ok and not name.startswith("HDR")
        else:
            print(f"{name}: worst patch {max(r)} levels  {r}")
            if name.startswith("HDR"):
                ok = max(r) <= PASS_LEVELS
    print("PASS: stills taken with HDR on are true to the screen (testbed.py --keep-hdr)" if ok and
          not isinstance(results["HDR chain"], str) else "FAIL: keep turning HDR off for captures")
    print("captures:", work)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
