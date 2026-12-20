"""Edge rows whose end an anchor change moved into a junction mouth, or across one (T-108 slice 2, 19 Dec 2026).

    python tools/film_mouth_ends.py [--base cc2393e] [--junctions build/lap/junctions.csv] [--csv out.csv]

The lesson of lap 0.40.10 (Glen Auldyn Road at Milntown, docs/film-anchors-applied.md): an anchor moves a row's ends
to where the note was taken, not to where the thing is. A wall row noted a second before the car was abeam began
before the mouth once its film was re-anchored, and the wall stood across the side road. This lists, lap-wide and on
both sides, every edge row (walls, hedges, banks, fences, railings, barriers; data/roadside_survey.csv edge rows and
data/raceday_survey.csv barrier rows) that now has an end inside a mapped junction mouth, or spans one, when it did
not at the base commit (the survey files as they stood before the anchors moved). A row is matched to its base by
film, side, kind, value and the notes before any later re-read note, nearest station first.

Mouths: the junction list of a current lap build (its `mouth_m`, the side road's width and bellmouth by class, rule);
service mouths and tracks are listed too. What the list means is for a person with the frames: the row's end may be
right (the thing does reach the mouth's corner) or it may need its end read again. A row that spans a mouth is cut
there by the edge generator; the risk is in what reads the rows near a mouth (a bridge's parapet, a gate, a pier).
"""
import argparse
import csv
import io
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import film_survey as fs  # noqa: E402

EDGE_VALUES = ("stone_wall", "rendered_wall", "brick_wall", "garden_wall_low", "bridge_parapet", "sod_bank",
               "hedge_bank", "hedge", "fence_post_wire", "fence_timber", "fence_metal", "railings", "armco",
               "barrier_temp", "rock_cutting", "building_front")
SKIP_BARRIER = ("none", "unclear", "")
LATER_NOTE = re.compile(r";\s*T-108 slice \d.*$")


def is_edge(r, raceday):
    if raceday:
        return r.get("kind") == "barrier" and (r.get("value") or "") not in SKIP_BARRIER
    return r.get("kind") == "edge" and (r.get("value") in EDGE_VALUES or r.get("value", "").startswith(("fence", "wall")))


def key(r):
    return (r["film"], r["side"], r["kind"], r["value"], LATER_NOTE.sub("", r.get("notes") or "").strip())


def git_rows(rev, path):
    out = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(out.decode("utf-8"))))


def mouths(path):
    out = []
    for r in csv.DictReader(open(path, encoding="utf-8")):
        s, half = float(r["station_m"]), float(r.get("mouth_m") or 0) / 2
        if half > 0:
            out.append((s - half, s + half, r["side"], r.get("class", ""), r.get("name", ""), s))
    return out


def relation(a, b, m0, m1, inset=1.0):
    """'end in' if an end lies inside the mouth (more than `inset` m from its corners), 'spans' if the row runs across
    it, else ''."""
    if a < m0 - inset and b > m1 + inset:
        return "spans"
    if m0 + inset < a < m1 - inset or m0 + inset < b < m1 - inset:
        return "end in"
    return ""


def pair_rows(base, now):
    """(base row or None, current row) for each current row: matched by key, nearest start first."""
    pool = {}
    for r in base:
        pool.setdefault(key(r), []).append(r)
    out = []
    for r in now:
        c = pool.get(key(r)) or []
        if not c:
            out.append((None, r))
            continue
        s = float(r["station_from_m"])
        j = min(range(len(c)), key=lambda i: abs(float(c[i]["station_from_m"]) - s))
        out.append((c.pop(j), r))
    return out


def check(base_rev="cc2393e", junctions=None, files=(fs.SURVEY, fs.RACEDAY)):
    """Rows (dict) whose relation to a mouth on their side is new since base_rev."""
    ms = mouths(junctions or fs.BUILD / "junctions.csv")
    found = []
    for path in files:
        raceday = path == fs.RACEDAY
        now = [r for r in fs.read_csv(path) if is_edge(r, raceday)]
        base = [r for r in git_rows(base_rev, f"data/{path.name}") if is_edge(r, raceday)]
        for b, r in pair_rows(base, now):
            a1, b1 = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            if b is None:
                continue                      # a row with no base (added since): not an anchor's doing
            a0, b0 = sorted((float(b["station_from_m"]), float(b["station_to_m"])))
            if max(abs(a1 - a0), abs(b1 - b0)) < 1.0:
                continue
            for m0, m1, side, cls, name, s in ms:
                if side not in (r["side"], "B") and r["side"] != "B":
                    continue
                rel = relation(a1, b1, m0, m1)
                if rel and not relation(a0, b0, m0, m1):
                    found.append(dict(file=path.name, film=r["film"], side=r["side"], kind=r["kind"], value=r["value"],
                                      t_from_s=r["t_from_s"], t_to_s=r["t_to_s"], before=f"{a0:.0f}-{b0:.0f}",
                                      now=f"{a1:.0f}-{b1:.0f}", relation=rel, mouth=f"{m0:.0f}-{m1:.0f}",
                                      mouth_station=f"{s:.0f}", mouth_class=cls, mouth_name=name,
                                      locked=fs.locked(r), notes=(r.get("notes") or "")[:90]))
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="cc2393e", help="the commit before the anchors moved (default: T-108's base)")
    ap.add_argument("--junctions", default=str(fs.BUILD / "junctions.csv"),
                    help="a current lap build's junction list (copy a backup's in: the main checkout's may be stale)")
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()
    rows = check(a.base, Path(a.junctions))
    for r in sorted(rows, key=lambda r: float(r["mouth_station"])):
        print(f"{r['mouth_station']:>6} {r['side']} {r['mouth_class']:<12} {r['mouth_name'][:22]:<22} {r['relation']:<6} "
              f"{r['file'][:8]} {r['film']:<14} {r['t_from_s']}-{r['t_to_s']} s {r['value']:<15} {r['before']} -> "
              f"{r['now']} (mouth {r['mouth']}){' locked' if r['locked'] else ''}")
    print(f"{len(rows)} rows now end in or span a mapped mouth that they did not at {a.base}")
    if a.csv:
        fs.write_csv(Path(a.csv), list(rows[0].keys()) if rows else ["file"], rows)


if __name__ == "__main__":
    main()
