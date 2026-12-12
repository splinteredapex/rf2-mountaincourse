"""Our own ambient sound loops, synthesised (no samples, no third-party audio).

    python pipeline/soundgen.py out_dir [kind ...]     # e.g. wind stream birds_a crowd_a

Each loop is mono, 16-bit, config audio.sample_rate, audio.loop_s long, and loops without a click
(the tail is cross-faded into the head). Kinds:
  wind, wind_gusts  shaped noise with slow gusts and a moving whistle (moorland)
  stream            babbling water: thousands of tiny resonant bubbles over a gurgle bed
  birds_a, birds_b  woodland: leaf rustle plus chirps, trills, two-note whistles and warbles
  crowd_a, crowd_b  a race-day crowd heard from the road: many voices (pitched pulses through vowel
                    formants, in speech-like bursts) with slow swells
A recording in private/sound/<kind>.wav or assets/sound/<kind>.wav is used instead when present.
"""
from __future__ import annotations

import sys
import wave
from pathlib import Path

import numpy as np
from scipy import signal

SR = 44100


def _noise(rng, n, slope=0.0):
    """Noise with spectrum ~ 1/f^slope (0 white, 1 pink, 2 brown)."""
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    spec /= f ** (slope / 2)
    x = np.fft.irfft(spec, n)
    return x / (np.std(x) + 1e-12)


def _smooth_random(rng, n, rate_hz, lo=0.0, hi=1.0):
    """Slow random curve between lo and hi (cubic through random points every 1/rate s)."""
    k = max(int(n / SR * rate_hz) + 3, 4)
    pts = rng.uniform(lo, hi, k)
    t = np.linspace(0, k - 3, n)
    from scipy.interpolate import CubicSpline
    return np.clip(CubicSpline(np.arange(k), pts)(t + 1), lo, hi)


def _bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, min(hi, SR / 2 - 100)], "bandpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def _lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, "lowpass", fs=SR, output="sos"), x)


def _hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, "highpass", fs=SR, output="sos"), x)


def _reson(x, f, q):
    b, a = signal.iirpeak(f, q, fs=SR)
    return signal.lfilter(b, a, x)


# ------------------------------------------------------------ kinds

def wind(rng, n, gusty=False):
    g = _smooth_random(rng, n, 0.35 if gusty else 0.18, 0.25 if gusty else 0.35, 1.0) ** (1.8 if gusty else 1.2)
    g = _lp(g, 3.0)
    body = _hp(_lp(_noise(rng, n, 1.2), 1100), 70) * (0.3 + g)
    rush = _bp(_noise(rng, n, 0.6), 600, 5000) * g ** 1.5 * 0.8
    # whistle: a narrow resonance that rises with the gust strength (wind past grass, wire, stone)
    whistle = np.zeros(n)
    w = _noise(rng, n, 0.0)
    seg = 2048
    for i in range(0, n, seg):
        f = 380 + 520 * float(g[min(i, n - 1)])
        whistle[i:i + seg] = _reson(w[i:i + seg], f, 22)[: len(whistle[i:i + seg])]
    whistle = _lp(whistle, 2500) * g ** 2 * 1.2
    return body + rush + whistle


def stream(rng, n):
    bed = _bp(_noise(rng, n, 1.0), 200, 2500) * (0.5 + 0.5 * _smooth_random(rng, n, 6.0))
    out = bed * 0.5
    t_max = int(0.03 * SR)
    tt = np.arange(t_max) / SR
    count = int(n / SR * 140)                                   # bubbles per second
    for _ in range(count):
        f0 = np.exp(rng.uniform(np.log(350), np.log(2600)))
        tau = rng.uniform(0.004, 0.018)
        amp = rng.pareto(2.5) * 0.15
        sweep = f0 * (1 + rng.uniform(0.5, 3.0) * tt / tau * 0.25)   # bubbles rise in pitch as they close
        b = np.sin(2 * np.pi * np.cumsum(sweep) / SR) * np.exp(-tt / tau) * amp
        s = rng.integers(0, n)
        e = min(n, s + t_max)
        out[s:e] += b[: e - s]
    return _lp(_hp(out, 120), 7000)


def _call(rng, kind):
    """One bird call."""
    if kind == "chirps":
        notes = []
        f0 = rng.uniform(2800, 4500)
        for _ in range(rng.integers(3, 7)):
            d = rng.uniform(0.05, 0.11)
            t = np.arange(int(d * SR)) / SR
            f = f0 * (1 + rng.uniform(0.2, 0.5) * t / d) + 120 * np.sin(2 * np.pi * 45 * t)
            notes.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2)
            notes.append(np.zeros(int(rng.uniform(0.04, 0.09) * SR)))
        return np.concatenate(notes)
    if kind == "trill":
        d = rng.uniform(0.6, 1.3)
        t = np.arange(int(d * SR)) / SR
        f = rng.uniform(4000, 6000) - 600 * t / d
        am = (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(18, 28) * t)) ** 2
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * am * np.sin(np.pi * t / d) ** 0.5
    if kind == "two_note":
        hi, lo = rng.uniform(5500, 6800), rng.uniform(4000, 5000)
        parts = []
        for _ in range(rng.integers(2, 5)):
            for f0, d in ((hi, 0.12), (lo, 0.16)):
                t = np.arange(int(d * SR)) / SR
                parts.append(np.sin(2 * np.pi * f0 * t) * np.sin(np.pi * t / d) ** 2)
            parts.append(np.zeros(int(0.06 * SR)))
        return np.concatenate(parts)
    # warble: blackbird-like phrase, lower and fluty
    d = rng.uniform(1.2, 2.2)
    t = np.arange(int(d * SR)) / SR
    f = 1800 + 900 * _smooth_random(rng, len(t), 9.0) + 200 * np.sin(2 * np.pi * 7 * t)
    env = _smooth_random(rng, len(t), 7.0) ** 2 * np.sin(np.pi * t / d) ** 0.4
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return x * env


def birds(rng, n):
    rustle = _hp(_noise(rng, n, 0.8), 1500) * _smooth_random(rng, n, 0.5, 0.05, 0.4) * 0.25
    out = rustle
    singers = [(k, rng.uniform(0.25, 1.0), rng.uniform(1.0, 5.0)) for k in
               rng.choice(["chirps", "trill", "two_note", "warble", "chirps", "warble"], size=5, replace=False)]
    for kind, gain, gap in singers:
        pos = rng.uniform(0, gap) * SR
        while pos < n:
            c = _call(rng, kind) * gain
            if gain < 0.5:                                      # farther birds: duller
                c = _lp(c, 3500)
            s = int(pos)
            e = min(n, s + len(c))
            out[s:e] += c[: e - s]
            pos += len(c) + rng.exponential(gap) * SR
    return out


VOWELS = [(730, 1090, 2440), (530, 1840, 2480), (270, 2290, 3010), (570, 840, 2410),
          (300, 870, 2240), (640, 1190, 2390), (490, 1350, 1690)]


def _voice(rng, n):
    f0 = rng.uniform(95, 150) if rng.random() < 0.6 else rng.uniform(170, 250)
    pitch = f0 * (1 + 0.12 * (_smooth_random(rng, n, 3.0) - 0.5))
    phase = np.cumsum(pitch / SR)
    pulses = np.diff(np.floor(phase), prepend=0.0)               # one impulse per glottal period
    src = _lp(pulses, 3500) + 0.03 * rng.standard_normal(n)
    vs = [VOWELS[i] for i in rng.choice(len(VOWELS), 3, replace=False)]
    filt = []
    for f1, f2, f3 in vs:
        filt.append(_reson(src, f1, 6) + 0.6 * _reson(src, f2, 9) + 0.3 * _reson(src, f3, 12))
    # syllables at 3.5 to 6 per second, picking a vowel each; talk in turns with pauses
    syl = rng.uniform(3.5, 6.0)
    k = int(n / SR * syl) + 2
    which = rng.integers(0, 3, k)
    idx = np.minimum((np.arange(n) / SR * syl).astype(int), k - 1)
    mix = np.zeros(n)
    for j in range(3):
        w = _lp((which[idx] == j).astype(float), 25)
        mix += filt[j] * w
    syl_env = np.abs(np.sin(np.pi * np.arange(n) / SR * syl)) ** 0.7
    turns = np.zeros(n)
    pos = rng.uniform(0, 3) * SR
    while pos < n:
        on = int(rng.uniform(1.5, 5.0) * SR)
        turns[int(pos):int(pos) + on] = 1.0
        pos += on + rng.uniform(0.8, 4.0) * SR
    turns = _lp(turns, 6)
    return mix * syl_env * turns


def crowd(rng, n):
    out = np.zeros(n)
    for i in range(48):
        v = _voice(rng, n)
        d = rng.uniform(0.2, 1.0)                               # near and far voices
        v = _lp(v, 1800 + 2500 * d) * d / (np.std(v) + 1e-9)
        out += v
    swell = _smooth_random(rng, n, 0.12, 0.6, 1.0)
    hubbub = _bp(_noise(rng, n, 1.0), 250, 2000) * 0.25          # the many voices too far to pick out
    return (out / 7 + hubbub) * swell


KINDS = {
    "wind": lambda rng, n: wind(rng, n),
    "wind_gusts": lambda rng, n: wind(rng, n, gusty=True),
    "stream": stream,
    "birds_a": birds, "birds_b": birds,
    "crowd_a": crowd, "crowd_b": crowd,
}


# ------------------------------------------------------------ loop, level, write

def make(kind: str, seconds: float, seed: int, rms_dbfs: float) -> np.ndarray:
    rng = np.random.default_rng(seed + sum(map(ord, kind)) * 7919)
    n = int(seconds * SR)
    fade = int(2.0 * SR)
    x = KINDS[kind](rng, n + fade)
    x = x - np.mean(x)
    # seamless loop: cross-fade the extra tail (equal power) into the head
    a = np.sqrt(np.linspace(0, 1, fade))
    head = x[:fade] * a + x[n:n + fade] * np.sqrt(1 - a ** 2)
    y = np.r_[head, x[fade:n]]
    y *= 10 ** (rms_dbfs / 20) / (np.sqrt(np.mean(y ** 2)) + 1e-12)
    peak = np.max(np.abs(y))
    if peak > 0.89:                                            # -1 dBFS ceiling, soft
        y = np.tanh(y / 0.89) * 0.89
    return y


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        ch, sw, sr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(nf)
    dt = {1: np.uint8, 2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dt).astype(float)
    if sw == 1:
        x = x - 128
    x = x.reshape(-1, ch).mean(axis=1) / (2 ** (8 * sw - 1))
    if sr != SR:
        x = signal.resample_poly(x, SR, sr)
    return x


def write_wav(path: Path, y: np.ndarray):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


def write_all(kinds, out_dir: Path, acfg: dict, root: Path):
    global SR
    SR = int(acfg.get("sample_rate", 44100))
    for kind in kinds:
        dst = Path(out_dir) / f"{acfg['prefix']}{kind}.wav"
        rec = next((p for p in (root / "private/sound" / f"{kind}.wav", root / "assets/sound" / f"{kind}.wav") if p.exists()), None)
        rms = float(acfg.get("target_rms_dbfs", {}).get(kind, -22))
        if rec is not None:
            y = read_wav(rec)
            y = y * 10 ** (rms / 20) / (np.sqrt(np.mean(y ** 2)) + 1e-12)
            src = f"recording {rec.relative_to(root)}"
        else:
            y = make(kind, float(acfg["loop_s"]), int(acfg["seed"]), rms)
            src = "synthesised"
        write_wav(dst, y)
        print(f"{dst.name}: {len(y) / SR:.0f} s, {dst.stat().st_size / 2**20:.1f} MB ({src})")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    kinds = sys.argv[2:] or list(KINDS)
    write_all(kinds, out, dict(sample_rate=44100, loop_s=24, seed=397, prefix="SMC_amb_"), Path(__file__).resolve().parents[1])
