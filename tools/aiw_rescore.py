"""Test variants of an installed .aiw for the lap-distance-0 bug (Fable 10 Dec, hypotheses 2 and 5).

    python tools/aiw_rescore.py <in.aiw> <out_dir>
        -> <out_dir>/score_3d.aiw        main-path scores = summed 3D steps from wp 0 (as stock: the file's
                                         scores then agree with the geometry), other branches scaled to match;
                                         lap_length and sector lengths from the new scores
        -> <out_dir>/score_3d_heights.aiw  the same, plus grid spots 0.075 m and pit boxes 0.100 m above the
                                         [GRID]/[PITS] positions, as stock (the trace's "AIW DEV- reseting
                                         Waypoints for grid and pit" line)
Only wp_score, wp_pos heights of grid/box waypoints and the header lengths change; links are untouched.
A test tool: the fix, if one proves itself, goes into pipeline/aiw.py.
"""
import math
import re
import sys
from pathlib import Path


def parse(lines):
    wps, cur = [], None
    for i, l in enumerate(lines):
        s = l.split("//")[0].strip()
        if s.startswith("wp_pos="):
            cur = {"pos_line": i, "pos": tuple(map(float, s[8:-1].split(",")))}
            wps.append(cur)
        elif cur is not None and s.startswith(("wp_score=", "WP_PTRS=", "wp_branchID=")):
            k = s.split("=")[0]
            cur[k] = (i, s.split("=", 1)[1].strip("()"))
    return wps


def rescore(lines):
    wps = parse(lines)
    ptr = [tuple(map(int, w["WP_PTRS"][1].split(","))) for w in wps]
    br = [int(w["wp_branchID"][1]) for w in wps]
    old = [tuple(float(x) for x in w["wp_score"][1].split(",")) for w in wps]
    head = {k: float(re.search(rf"^{k}=([\d.]+)", "".join(lines), re.M).group(1))
            for k in ("lap_length", "sector_1_length", "sector_2_length")}
    # walk the lap from wp 0
    cum, i, d = {0: 0.0}, 0, 0.0
    while True:
        j = ptr[i][1]
        d += math.dist(wps[i]["pos"], wps[j]["pos"])
        if j == 0:
            break
        cum[j] = d
        i = j
    lap = d
    k = lap / head["lap_length"]
    new = {}
    for n, w in enumerate(wps):
        sec = int(old[n][0])
        if br[n] == 0:
            s = lap - 0.05 if n == 0 else cum[n]
        else:
            s = old[n][1] * k
        new[n] = (sec, s)
    # sector lengths: first main waypoint in sectors 1 and 2 (scores rise from wp 1)
    order = sorted((n for n in cum if n), key=lambda n: cum[n])
    s1 = next(cum[n] for n in order if new[n][0] == 1)
    s2 = next(cum[n] for n in order if new[n][0] == 2)
    out = list(lines)
    for n, w in enumerate(wps):
        i_, _ = w["wp_score"]
        out[i_] = re.sub(r"wp_score=\([^)]*\)", f"wp_score=({new[n][0]},{new[n][1]:.3f})", out[i_])
    for key, v in (("lap_length", lap), ("sector_1_length", s1), ("sector_2_length", s2)):
        out = [re.sub(rf"^{key}=[\d.]+", f"{key}={v:.6f}", l) for l in out]
    print(f"lap {head['lap_length']:.1f} -> {lap:.1f} m; sectors {s1:.1f}, {s2:.1f}")
    return out, wps, br


def raise_grid_and_boxes(lines, wps, br):
    """Grid spot / pit-box waypoints (branches 2 up, bitfield path ends) lifted as stock: grid 0.075 m,
    boxes 0.100 m above the [GRID] / [PITS] positions. Here: the first waypoint of each two-waypoint branch
    is the spot or box (pipeline/aiw.py writes spot then lead-in, box then approach)."""
    out = list(lines)
    firsts, seen = [], set()
    for n, b in enumerate(br):
        if b >= 2 and b not in seen:
            seen.add(b)
            firsts.append(n)
    n_grid = 32
    for k, n in enumerate(firsts):
        dz = 0.075 if k < n_grid else 0.100
        x, y, z = wps[n]["pos"]
        out[wps[n]["pos_line"]] = re.sub(r"wp_pos=\([^)]*\)", f"wp_pos=({x:.4f},{y + dz:.4f},{z:.4f})",
                                         out[wps[n]["pos_line"]])
    print(f"lifted {min(len(firsts), n_grid)} grid and {max(0, len(firsts) - n_grid)} box waypoints")
    return out


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    lines = src.read_bytes().decode("latin-1").splitlines(keepends=True)   # keeps CRLF
    out, wps, br = rescore(lines)
    (dst / "score_3d.aiw").write_text("".join(out), encoding="latin-1", newline="")
    (dst / "score_3d_heights.aiw").write_text("".join(raise_grid_and_boxes(out, wps, br)), encoding="latin-1",
                                              newline="")
    print("written to", dst)


if __name__ == "__main__":
    main()
