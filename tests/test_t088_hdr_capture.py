"""T-088: stills with Windows HDR left on. What can be checked without a screen."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "windows"))
if sys.platform != "win32":
    pytest.skip("the test bed is Windows only", allow_module_level=True)
import hdr_capture_test as hct  # noqa: E402
import testbed  # noqa: E402


def test_capture_args_follow_the_screens():
    on, off = ("a", 1, True, True), ("a", 2, True, False)
    assert testbed.hdr_capture_args([off, off], white=lambda *_: 240.0) == []
    assert testbed.hdr_capture_args([on, on, on], white=lambda *_: 240.0) == ["-Hdr", "-SdrWhite", "240"]
    assert testbed.hdr_capture_args([on, off], white=lambda *_: 240.0) is None      # no one chain fits both
    assert testbed.hdr_capture_args([on], white=lambda *_: None) == ["-Hdr", "-SdrWhite", "240"]


def test_chain_scales_before_anything_clips():
    c = hct.hdr_chain(240)
    # the float frame reaches libplacebo untouched (ffmpeg's own converter clips at 1.0), then the gain, then sRGB
    assert c.index("format=rgbaf16le") < c.index("libplacebo") < c.index("colorchannelmixer") < c.index("zscale")
    assert "rr=0.333333" in c and hct.hdr_chain(80).count("rr=1.") == 1


def test_script_and_test_use_the_same_chain():
    ps = (ROOT / "windows" / "capture_lap.ps1").read_text(encoding="utf-8")
    for piece in ("hwdownload,format=rgbaf16le,setparams=", "tonemapping=clip:gamut_mode=clip:format=gbrpf32le",
                  "zscale=tin=linear:t=iec61966-2-1:pin=bt709:p=bt709:min=gbr:m=gbr:rin=pc:r=pc,format=bgra",
                  ":output_fmt=rgbaf16", "[switch]$Hdr"):
        assert piece in ps, piece
        assert piece in hct.hdr_chain(240) or piece.startswith((":output", "[switch"))
    assert '"hwdownload,format=bgra,scale=1280:720"' in ps          # without -Hdr the capture is as it was


def test_card_reads_back_exactly():
    assert hct.errors(hct.card(1280, 720)) == [0] * 18
    washed = (hct.card(1280, 720).astype(float) * 0.6 + 90).astype(np.uint8)
    assert max(hct.errors(washed)) > hct.PASS_LEVELS
