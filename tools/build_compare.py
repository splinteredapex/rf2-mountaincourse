"""One table of a lap build's checks against the build before it (T-096, 19 Dec 2026).

    python tools/build_compare.py out/logs/build_vX.Y.Z --prev out/logs/build_vX.Y.W [--md]

Why: on 19 Dec two faults reached a finished lap because each check was read for its fault count and nobody set the
totals side by side. 0.40.2 planted trees on a dropped road's line (leaf cost at 2,000 m 10.25 -> 11.30, a figure no
build step printed), and 0.40.3's final pier check removed 22 good piers (286 -> 264) while its "lone piers" count
improved. This reads the logs the lap build writes (`tools/lap_build.sh`: one log per build step, `chk_<name>.log` per
check) and prints every total with the previous build's, marks the ones that moved the wrong way, and names every
object on the tarmac that the previous build did not have (`tools/walls_on_pad.py`, `tools/pad_on_road.py`).

Exits 1 when a line is marked. A marked line is a question, not a verdict: if the change is right (a pier the films do
not show was removed on purpose), say so in the build's CHANGES; the next build compares against this one, so an
accepted change is the new baseline without further work (`docs/build.md`, "Checks after the build").
"""
import argparse
import os
import re
import sys

BUDGET = {"triangles": 1_500_000, "objects": 1_200, "texture_mb": 3_072}

# (label, log file, pattern with one group, rule, tolerance)
# rules: up = a rise beyond the tolerance is marked; down = a fall beyond it; move = either; zero = must be 0;
#        cap:<n> = must not pass n; info = shown only
METRICS = [
    ("worst view, triangles (full detail)", "rf2_files.log",
     r"draw budget, full\s+detail: worst point\s+\d+ m,\s+([\d,]+) triangles", f"cap:{BUDGET['triangles']}", 0),
    ("worst view, objects (full detail)", "rf2_files.log",
     r"draw budget, full\s+detail: worst point\s+\d+ m,\s+[\d,]+ triangles,\s+([\d,]+) objects", f"cap:{BUDGET['objects']}", 0),
    ("worst view, at station (m)", "rf2_files.log", r"draw budget, full\s+detail: worst point\s+(\d+) m", "info", 0),
    ("textures, MB", "textures.log", r"textures: \d+ DDS files, ([\d.]+) MB", f"cap:{BUDGET['texture_mb']}", 0),
    ("textures, DDS files", "textures.log", r"textures: (\d+) DDS files", "info", 0),
    ("scenery objects", "build_track.log", r"^\s*scenery_objects: (\d+)", "info", 0),
    ("collision, triangles", "collision.log", r"-> \d+ objects, ([\d,]+) triangles", "info", 0),
    ("collision, objects", "collision.log", r"-> (\d+) objects, [\d,]+ triangles", "info", 0),
    ("collision, objects without an outline", "collision.log", r"collision check: (\d+) of", "zero", 0),
    ("AI lap (s)", "aiw.log", r"lap (\d+:[\d.]+)", "move", 1.0),
    ("edges on tarmac, objects", "chk_walls_on_pad.log", r"objects standing on the tarmac: (\d+)", "up", 0),
    ("junction pieces proud of the road, objects", "chk_pad_on_road.log", r"^objects: (\d+)", "up", 0),
    ("speed signs", "chk_sign_level.log", r"^(\d+) speed signs", "info", 0),
    ("speed-sign pairs", "chk_sign_level.log", r"(\d+) pairs;", "down", 0),
    ("single speed signs (faults)", "chk_sign_level.log", r"(\d+) single \(faults\)", "up", 0),
    ("speed-sign pairs not level (over 0.05 m)", "chk_sign_level.log", r"over 0\.05 m: (\d+)", "up", 0),
    ("piers", "chk_lone_piers.log", r"^piers: (\d+)", "down", 2),
    ("piers not joined to a wall", "chk_lone_piers.log", r"not joined to a wall: (\d+)", "up", 0),
    ("film piers", "chk_lone_piers.log", r"film piers (\d+)", "down", 0),
    ("gates", "chk_lone_piers.log", r"^gates: (\d+)", "down", 0),
    ("marker posts, left", "chk_marker_posts.log", r"^L: (\d+) posts", "move", 5),
    ("marker posts, right", "chk_marker_posts.log", r"^R: (\d+) posts", "move", 5),
    ("fence doubles, left (m)", "chk_fence_runs.log", r"^L summary:.*doubles_m (\d+)", "up", 0),
    ("fence doubles, right (m)", "chk_fence_runs.log", r"^R summary:.*doubles_m (\d+)", "up", 0),
    ("fence open gaps, left (m)", "chk_fence_runs.log", r"^L summary:.*open_gaps_m (\d+)", "up", 0),
    ("fence open gaps, right (m)", "chk_fence_runs.log", r"^R summary:.*open_gaps_m (\d+)", "up", 0),
    # all station-sides (printed from 0.40.12 on); the like-for-like figure is of the station-sides scored by the same
    # film row in both builds, a subset when rows moved: 0.40.10's "97.31" was 11,006 of 12,150, the lap was 97.15
    ("film check, agreement, all station-sides (%)", "chk_film_check.log", r"all station-sides: n=\d+\s+agree ([\d.]+) %", "down", 0.0),
    ("film check, like for like, before (%)", "chk_film_check.log", r"agree ([\d.]+) % -> [\d.]+ %", "info", 0),
    ("film check, like for like, now (%)", "chk_film_check.log", r"agree [\d.]+ % -> ([\d.]+) %", "info", 0),
    ("film check, like for like, station-sides", "chk_film_check.log", r"in both\): n=(\d+)", "info", 0),
    ("film check, station-sides that left 'agree'", "chk_film_check.log", r"fixed \d+\s+regressed (\d+)", "zero", 0),
    ("film check, station-sides fixed", "chk_film_check.log", r"fixed (\d+)\s+regressed", "info", 0),
    ("film check, height misses", "chk_film_check.log", r"^Height misses[^:]*: (\d+) station-sides", "up", 0),
    ("film check, runs of 30 m not agreeing", "chk_film_check.log", r"runs of 30 m or more not agreeing: (\d+)", "up", 0),
    ("pop-in, nearest switch-in seen (m)", "chk_popin.log", r"nearest switch-in seen (\d+) m", "down", 0),
    ("pop-in, triangles switching in (p95)", "chk_popin.log", r"triangles switching in p95 (\d+)", "up", 500),
]
ALPHA = re.compile(r"^(\d+): .*\| all (\d+) obj ([\d,]+) tris ([\d.]+) alpha", re.M)
ALPHA_TOL = 0.3      # screens of leaf overdraw; 0.40.2's fault was +1.05 and +2.16
ON_TARMAC = re.compile(r"^(?:s\d+ )?(\S+)\s+(\d+) vert(?:ices|s) (?:on the tarmac|above the road).*?stations (\d+)-(\d+)"
                       r"(?: ([LR])|.*?\(([LR])\))?", re.M)
MATCH_M = 15.0       # object numbers shift between builds, so an object is matched by kind, material, side and place


def read(folder, name):
    try:
        with open(os.path.join(folder, name), errors="ignore") as fh:
            return fh.read()
    except OSError:
        return None


def number(text):
    text = text.replace(",", "")
    if ":" in text:
        m, s = text.split(":")
        return int(m) * 60 + float(s)
    return float(text)


def metric(folder, name, pattern):
    text = read(folder, name)
    if text is None:
        return None
    hit = None
    for hit in re.finditer(pattern, text, re.M):
        pass
    return number(hit.group(1)) if hit else None


def verdict(rule, tol, new, old):
    """'' or the reason a line is marked."""
    if new is None:
        return "not in the log"
    if rule.startswith("cap:"):
        cap = float(rule[4:])
        return f"over the budget of {cap:,.0f}" if new > cap else ""
    if rule == "zero":
        return "must be 0" if new else ""
    if old is None or rule == "info":
        return ""
    if rule in ("up", "move") and new - old > tol:
        return "rose"
    if rule in ("down", "move") and old - new > tol:
        return "fell"
    return ""


def kind_of(name):
    """Walls_239_stone_wall -> ('Walls', 'stone_wall')."""
    p = name.split("_")
    i = next((k for k, s in enumerate(p) if s.isdigit()), None)
    return (p[0], "_".join(p[2:])) if i == 1 else (name, "")


def on_tarmac(folder, name):
    text = read(folder, name) or ""
    out = []
    for m in ON_TARMAC.finditer(text):
        out.append({"name": m.group(1), "kind": kind_of(m.group(1)), "n": int(m.group(2)), "a": float(m.group(3)),
                    "b": float(m.group(4)), "side": m.group(5) or m.group(6) or "", "line": m.group(0).strip()})
    return out


def new_entries(now, before):
    """Entries of `now` with no entry of the same kind, material and side within MATCH_M of them in `before`."""
    def same(x, y):
        return (x["kind"] == y["kind"] and x["side"] == y["side"]
                and x["a"] <= y["b"] + MATCH_M and y["a"] <= x["b"] + MATCH_M)
    return [x for x in now if not any(same(x, y) for y in before)]


def fmt(v):
    if v is None:
        return "-"
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}"


def compare(now, prev):
    """(rows, marked): rows are (label, previous, this, change, mark)."""
    rows, marked = [], []
    for label, name, pattern, rule, tol in METRICS:
        new = metric(now, name, pattern)
        old = metric(prev, name, pattern) if prev else None
        if new is None and old is None and read(now, name) is None:
            continue                                          # that check was not run for either build
        why = verdict(rule, tol, new, old)
        change = "" if new is None or old is None else (f"{new - old:+,.2f}".rstrip("0").rstrip(".") if new != old else "=")
        rows.append((label, fmt(old), fmt(new), change, why))
        if why:
            marked.append(f"{label}: {fmt(old)} -> {fmt(new)} ({why})")
    a_now = {int(m.group(1)): float(m.group(4)) for m in ALPHA.finditer(read(now, "chk_alpha.log") or "")}
    a_old = {int(m.group(1)): float(m.group(4)) for m in ALPHA.finditer(read(prev, "chk_alpha.log") or "")} if prev else {}
    for st in sorted(a_now):
        new, old = a_now[st], a_old.get(st)
        why = "rose" if old is not None and new - old > ALPHA_TOL else ""
        rows.append((f"leaf overdraw at {st:,} m (screens)", fmt(old), fmt(new),
                     "" if old is None else ("=" if abs(new - old) < 0.005 else f"{new - old:+.2f}"), why))
        if why:
            marked.append(f"leaf overdraw at {st:,} m: {old:.2f} -> {new:.2f}")
    fresh, gone = [], []
    if prev:
        for name, what in (("chk_walls_on_pad.log", "edge on tarmac"), ("chk_pad_on_road.log", "junction piece proud")):
            n_, o_ = on_tarmac(now, name), on_tarmac(prev, name)
            if read(prev, name) is None:
                continue
            fresh += [(what, x["line"]) for x in new_entries(n_, o_)]
            gone += [(what, x["line"]) for x in new_entries(o_, n_)]
        marked += [f"new {what}: {line}" for what, line in fresh]
    return rows, marked, fresh, gone


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("logs", help="this build's log folder (out/logs/build_vX.Y.Z)")
    ap.add_argument("--prev", help="the previous build's log folder")
    ap.add_argument("--md", action="store_true", help="print a Markdown table (for the build's CHANGES)")
    a = ap.parse_args()
    rows, marked, fresh, gone = compare(a.logs, a.prev)
    if a.md:
        print("| Check | Before | This build | Change | |\n| --- | ---: | ---: | ---: | --- |")
        for r in rows:
            print(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {'**' + r[4] + '**' if r[4] else ''} |")
    else:
        for r in rows:
            print(f"{r[0]:48s} {r[1]:>12s} {r[2]:>12s} {r[3]:>10s}  {('<< ' + r[4]) if r[4] else ''}")
    for title, items in (("new on the tarmac", fresh), ("gone from the tarmac", gone)):
        print(f"\n{title}: {len(items)}")
        for what, line in items:
            print(f"  [{what}] {line}")
    print(f"\nmarked: {len(marked)}")
    for m in marked:
        print(f"  {m}")
    return 1 if marked else 0


if __name__ == "__main__":
    sys.exit(main())
