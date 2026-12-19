"""Stock-file bisect for the race start (docs/reviews/review-v14.md, 5.1 and plan item 2).

    python tools/aiw_bisect.py            # writes out/aiw_bisect/*.AIW from the stock Loch Drummond Long file

Each variant is the stock LochDrummond_Long.AIW with one of OUR habits applied, so a 5-AI race on Loch
Drummond (loads in seconds) shows which habit breaks lap distance:

    python windows/race_test.py --track Drummond --aiw out/aiw_bisect/a_no_grid_branches.AIW

race_test.py installs the file over the stock one for one run and puts the stock file back; this tool never
writes into the game folder. A variant that turns race_test's verdict from LOCALISED to NOT LOCALISED has
found the cause. Variants:
  a_no_grid_branches   side branches 2..105 removed (ours has none), their pointers from the lap set to -1
  b_no_pit_crosslinks  pit-lane waypoints' third pointer -1 and wp_wpse zeroed (ours writes neither)
  c_our_header         header keys in our order, the fifth path (60S_FAST) removed (ours has four)
  d_all                a + b + c
  e_dense              (size test) a waypoint inserted between each pair on the lap: twice as many
Reference only; stock files are never shipped or committed (out/ is git-ignored).
"""
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STOCK = Path(r"C:\Program Files (x86)\Steam\steamapps\common\rFactor 2\ModDev\Locations\LochDrummond"
             r"\LochDrummond_Long\LochDrummond_Long.AIW")
OUT = ROOT / "out" / "aiw_bisect"


def split(t):
    head, rest = t.split("\nwp_pos=", 1)
    body = "wp_pos=" + rest
    wps = re.split(r"\n(?=wp_pos=)", body)
    tail = ""
    last = wps[-1]
    m = re.search(r"\n(?=\[(?!Waypoint))", last)          # anything after the waypoints (e.g. [END])
    if m:
        wps[-1], tail = last[:m.start()], last[m.start():]
    return head, wps, tail


def join(head, wps, tail):
    head = re.sub(r"number_waypoints=\d+", f"number_waypoints={len(wps)}", head)
    return head + "\n" + "\n".join(w.rstrip("\n") for w in wps) + "\n" + tail.lstrip("\n")


def branch(w):
    return int(re.search(r"wp_branchID=\((-?\d+)\)", w).group(1))


def ptrs(w):
    return [int(x) for x in re.search(r"WP_PTRS=\(([^)]*)\)", w).group(1).split(",")]


def set_ptrs(w, p):
    return re.sub(r"WP_PTRS=\([^)]*\)", "WP_PTRS=(%s)" % ",".join(str(x) for x in p), w)


def remove(wps, drop):
    """Delete waypoints `drop` (indices) and renumber every pointer; pointers to deleted ones become -1."""
    keep = [i for i in range(len(wps)) if i not in drop]
    new = {old: k for k, old in enumerate(keep)}
    out = []
    for i in keep:
        p = ptrs(wps[i])
        p[:3] = [new.get(x, -1) if x >= 0 else x for x in p[:3]]
        out.append(set_ptrs(wps[i], p))
    return out


def no_grid_branches(wps):
    return remove(wps, {i for i, w in enumerate(wps) if 2 <= branch(w) <= 105})


def no_pit_crosslinks(wps):
    out = []
    for w in wps:
        if branch(w) == 1:
            p = ptrs(w)
            p[2] = -1
            w = set_ptrs(w, p)
            w = re.sub(r"wp_wpse=\([^)]*\)", "wp_wpse=(0,0)", w)
        out.append(w)
    return out


OUR_ORDER = ["trackstate", "drivinglines", "autogengridf", "autogenaltgridf", "number_waypoints", "teleportwp",
             "pitlanepaths", "lap_length", "sector_1_length", "sector_2_length"]


def our_header(head, wps):
    pre, wp_head = head.split("[Waypoint]\n", 1)
    lines = wp_head.split("\n")
    keyed = {l.split("=")[0]: l for l in lines if "=" in l}
    first = [keyed[k] for k in OUR_ORDER if k in keyed]
    rest = [l for l in lines if l and l.split("=")[0] not in OUR_ORDER]
    wp_head = "\n".join(first + rest)
    pre = re.sub(r"definepath=60S_FAST\npathtime=[0-9.]+\n", "", pre)
    out = [re.sub(r"wp_pathinfo2=\(4,[^)]*\)\n|wp_oriantation=\(4,[^)]*\)\n|wp_pathflags=\(4,[^)]*\)\n", "", w)
           for w in wps]
    return pre + "[Waypoint]\n" + wp_head, out


def dense(wps):
    """Halve the lap's waypoint spacing (a size test): insert a midpoint copy between lap waypoints."""
    lap = [i for i, w in enumerate(wps) if branch(w) == 0]
    out, new_of = [], {}
    for i, w in enumerate(wps):          # first pass: index mapping
        new_of[i] = len(out)
        out.append(w)
        if branch(w) == 0:
            out.append(None)
    fixed = []
    for i, w in enumerate(wps):
        p = ptrs(w)
        p[:3] = [new_of[x] if x >= 0 else x for x in p[:3]]
        if branch(w) == 0:
            nxt, me = p[1], new_of[i]
            mid = me + 1
            a = [float(v) for v in re.search(r"wp_pos=\(([^)]*)\)", w).group(1).split(",")]
            nw = wps[[k for k, v in new_of.items() if v == nxt][0]]
            b = [float(v) for v in re.search(r"wp_pos=\(([^)]*)\)", nw).group(1).split(",")]
            s0 = float(re.search(r"wp_score=\(\d+,([0-9.]+)", w).group(1))
            s1 = float(re.search(r"wp_score=\(\d+,([0-9.]+)", nw).group(1))
            p_me = p[:]
            p_me[1] = mid
            fixed.append(set_ptrs(w, p_me))
            m = set_ptrs(w, [me, nxt, -1, p[3]])
            m = re.sub(r"wp_pos=\([^)]*\)", "wp_pos=(%.4f,%.4f,%.4f)" % tuple((x + y) / 2 for x, y in zip(a, b)), m)
            sm = (s0 + s1) / 2 if s1 > s0 else s0 + 2.5
            m = re.sub(r"wp_score=\((\d+),[0-9.]+\)", lambda g: "wp_score=(%s,%.3f)" % (g.group(1), sm), m)
            fixed.append(m)
        else:
            fixed.append(set_ptrs(w, p))
    # the waypoint after each midpoint must point back to the midpoint
    for k, w in enumerate(fixed):
        if branch(w) == 0 and k % 1 == 0:
            p = ptrs(w)
            if p[0] >= 0 and branch(fixed[p[0]]) == 0 and ptrs(fixed[p[0]])[1] != k:
                prev_mid = p[0] + 1 if ptrs(fixed[p[0]])[1] == p[0] + 1 else None
                if prev_mid is not None and prev_mid != k:
                    p[0] = prev_mid
                    fixed[k] = set_ptrs(w, p)
    return fixed


def main():
    t = STOCK.read_text(encoding="latin-1").replace("\r\n", "\n")
    head, wps, tail = split(t)
    OUT.mkdir(parents=True, exist_ok=True)
    variants = {}
    variants["a_no_grid_branches"] = (head, no_grid_branches(wps))
    variants["b_no_pit_crosslinks"] = (head, no_pit_crosslinks(wps))
    variants["c_our_header"] = our_header(head, wps)
    h, w = our_header(head, no_pit_crosslinks(no_grid_branches(wps)))
    variants["d_all"] = (h, w)
    variants["e_dense"] = (head, dense(wps))
    for name, (h, w) in variants.items():
        p = OUT / f"{name}.AIW"
        p.write_text(join(h, w, tail).replace("\n", "\r\n"), encoding="latin-1")
        n0 = sum(branch(x) == 0 for x in w)
        print(f"{p.name:28s} {len(w):5d} waypoints ({n0} on the lap)")
    print(f"stock: {len(wps)} waypoints; run each with: python windows/race_test.py --track Drummond --aiw <file>")


if __name__ == "__main__":
    main()
