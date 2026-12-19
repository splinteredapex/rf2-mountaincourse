"""Film check for every build (improvement item 6, 12 Dec 2026): how close the build is to the onboard films.

    python tools/film_check.py build/lap --tag v16s [--prev v16r] [--places key|all] [--no-render]

1. Runs tools/accuracy_check.py (film survey against the built meshes, per 10 m station and side) and appends the
   lap and per-sector figures to out/film_check/history.csv, so every build's score sits beside the last one's.
2. Renders the named places (data/corner_names_film.csv; `key` = the 30 a regular would judge first, `all` = all
   93) from the rider's eye 30 m before the place, and pairs each with the 2023 onboard frame at that station
   (station -> film time through the merged survey's alignment, data/roadside_survey.csv, so the frame follows
   when the survey is re-anchored). Sheets: out/film_check/<tag>/sheet_NN.jpg, plus
   out/film_check/<tag>/rate.csv, one row per place with empty score/notes columns: the sheet for Chris to rate
   (improvement item 7; 0 = wrong place, 3 = a regular would recognise it at once).
3. Height check (review-v16v 4, 13 Dec): the built height of every hedge, bank and wall beside the road against the
   height class the film survey gave it (low under 0.8 m, mid 0.8-1.5 m, high over 1.5 m; a height the row's note
   states, within 0.3 m). Measured on the LOD0 meshes per 10 m station and side: from the road-side foot to the top as
   seen (a hedge's leafy fringe card counts at its half-cover line, 0.28 m under its top; where a film hedge or hedge
   bank has no hedge body in the station, a gap in a Manx bank's top, the gorse, bramble and hawthorn clumps there count
   at their foliage top, 0.15 m under the card's top, within the bank's footprint: the rider sees them as the hedge,
   review-v0.21.0 finding 1; `--no-growth` = without; a sod bank's class is the bank's own, so not there). Writes
   out/film_check/<tag>/heights.csv and the share within class per class into history.csv (`height:<class>`).
   `--heights-only` runs this step alone (section builds; a few seconds).
4. Regressions (review-v16v plan 9): the station-sides that agreed in the previous build in history.csv and do not now,
   one line and out/film_check/<tag>/regressions.csv (`left_agree` in history.csv), and the like-for-like line.
   The previous build (`prev` in history.csv) is `--prev <tag or folder>`, else the latest other tag in the
   history.csv of this checkout, the main checkout or any worktree whose accuracy.csv still exists (15 Dec 2026: a
   build checked in another worktree, or a previous tag whose folder is gone, no longer drops the comparison).
Renders take ~45 s each (Blender, offline): `key` ~25 min, `all` ~70 min. Frames and renders stay in out/ and work/
(never committed). Seen = the film frame; the render is the build.
"""
import argparse
import csv
import datetime
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from accuracy_sheet import film_time  # noqa: E402

KEY = ["Start line / Grandstand", "Bray Hill", "Quarterbridge", "Braddan Bridge", "Union Mills", "Glen Vine",
       "Crosby Crossroads", "Greeba Bridge", "Ballacraine", "Laurel Bank", "Glen Helen 1", "Sarah's Cottage",
       "Cronk Y Voddy", "Barregarrow (Bottom)", "Kirk Michael", "Rhencullen", "Ballaugh Bridge", "Quarry Bends",
       "Sulby Bridge", "Ginger Hall", "Parliament Square", "Ramsey Hairpin", "Gooseneck", "Guthrie's",
       "Verandah", "Bungalow", "Windy Corner", "Creg-ny-Baa", "Hillberry", "Governor's Bridge"]


def places(which):
    rows = list(csv.DictReader(open(ROOT / "data/corner_names_film.csv", encoding="utf-8")))
    if which == "key":
        norm = lambda s: re.sub(r"[^a-z]", "", s.lower())       # noqa: E731
        want = {norm(k) for k in KEY}
        rows = [r for r in rows if norm(r["name"]) in want]
    S, T = film_time("video_2023")
    out = []
    for r in rows:
        # the list's film_station_m is a lap station (its video_t_s is another film's time); the 2023 frame is
        # found through the merged survey's alignment: station -> 2023 film time
        st = float(r["film_station_m"] or 0)
        t = float(np.interp(st, S, T))
        out.append((r["name"], t, st))
    return out


def film_frame(t, H):
    place = np.genfromtxt(ROOT / "work/video_2023/survey/place.csv", delimiter=",", names=True)
    lab = int(place["station_m"][np.argmin(np.abs(place["t_s"] - t))])
    f = ROOT / f"work/video_2023/survey/frames/s_{lab:05d}.jpg"
    if not f.exists():
        return None
    im = Image.open(f).convert("RGB")
    return im.resize((int(im.width * H / im.height), H))


def regressions(out, prev_out, prev_tag):
    """Station-sides that agreed with the film in the previous build and do not now (review-v16v plan 9): printed as one
    line, listed in out/regressions.csv. Returns the count (None when the previous build's accuracy.csv is missing)."""
    a_now, a_prev = out / "accuracy.csv", prev_out / "accuracy.csv"
    if not (a_now.exists() and a_prev.exists()):
        print(f"regressions: no accuracy.csv for {prev_tag}; not compared")
        return None
    before = {(r["station_m"], r["side"]): r for r in csv.DictReader(open(a_prev, encoding="utf-8"))}
    lost = [r for r in csv.DictReader(open(a_now, encoding="utf-8"))
            if r["verdict"] != "agree" and before.get((r["station_m"], r["side"]), {}).get("verdict") == "agree"]
    with open(out / "regressions.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["station_m", "side", "film_class", "verdict_now", "built_now", "built_before", "film_notes"])
        for r in lost:
            w.writerow([r["station_m"], r["side"], r["film_class"], r["verdict"], r["built"],
                        before[(r["station_m"], r["side"])]["built"], r["film_notes"]])
    print(f"left 'agree' since {prev_tag}: {len(lost)} station-sides"
          + (f" (first: {', '.join(r['station_m'] + r['side'] for r in lost[:8])}) -> {out / 'regressions.csv'}" if lost else ""))
    return len(lost)


def like_for_like(out, prev_out, prev_tag):
    """Agreement on the station-sides scored by the same truth in both builds (same film, class and set-back allowance;
    review-v0.35.0 finding 3: the totals mix in the bins a new film or a moved row scores). Printed beside the totals and
    written to out/like_for_like.txt. Returns (n, agree % previous, agree % now, fixed, regressed), or None."""
    a_now, a_prev = out / "accuracy.csv", prev_out / "accuracy.csv"
    if not (a_now.exists() and a_prev.exists()):
        return None
    key_ = ("film", "film_class", "film_setback_max_m")
    before = {(r["station_m"], r["side"]): r for r in csv.DictReader(open(a_prev, encoding="utf-8"))}
    both = [(before[k], r) for r in csv.DictReader(open(a_now, encoding="utf-8"))
            for k in [(r["station_m"], r["side"])] if k in before and all(before[k].get(c) == r.get(c) for c in key_)]
    if not both:
        return None
    n = len(both)
    ag0 = sum(p["verdict"] == "agree" for p, _ in both)
    ag1 = sum(q["verdict"] == "agree" for _, q in both)
    fixed = sum(p["verdict"] != "agree" and q["verdict"] == "agree" for p, q in both)
    lost = sum(p["verdict"] == "agree" and q["verdict"] != "agree" for p, q in both)
    line = (f"like for like with {prev_tag} (same film, class and set-back in both): n={n}  agree {100 * ag0 / n:.2f} % -> "
            f"{100 * ag1 / n:.2f} %  fixed {fixed}  regressed {lost}")
    print(line)
    # every station-side of this build, to two places: the like-for-like figures above are of a subset whenever film rows
    # moved (0.40.10: 11,006 of 12,150), so a build comparison must not read them as the lap's agreement
    rows_ = list(csv.DictReader(open(a_now, encoding="utf-8")))
    if rows_:
        print(f"all station-sides: n={len(rows_)}  agree {100 * sum(r['verdict'] == 'agree' for r in rows_) / len(rows_):.2f} %")
    (out / "like_for_like.txt").write_text(line + "\n", encoding="utf-8")
    return n, round(100 * ag0 / n, 2), round(100 * ag1 / n, 2), fixed, lost


def film_check_roots():
    """out/film_check folders where a previous build's check may be: this checkout's first, then those of the main
    checkout and every other worktree (`git worktree list`): a build checked in another worktree (staging, a patch)
    leaves its accuracy.csv there, and a fresh worktree has no history of its own."""
    roots = [ROOT / "out/film_check"]
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "worktree", "list", "--porcelain"], capture_output=True, text=True,
                           timeout=30)
        roots += [Path(ln[9:].strip()) / "out/film_check" for ln in r.stdout.splitlines() if ln.startswith("worktree ")]
    except (OSError, subprocess.SubprocessError):
        pass                       # the first listed worktree is the main checkout: roots[1] (or roots[0] when it is this one)
    out = roots[:2]                # this checkout, the main one (the same folder twice when this is the main checkout)
    seen = {str(p.resolve()).lower() for p in out}
    for p in roots[2:]:
        k = str(p.resolve()).lower()
        if k not in seen:
            seen.add(k)
            out.append(p)
    return out                     # folders that do not exist are kept, so roots[:2] stay this checkout and the main one


def prev_folder(tag, roots):
    """The first roots/<tag> holding an accuracy.csv, or None."""
    return next((r / tag for r in roots if (r / tag / "accuracy.csv").exists()), None)


def previous(tag, roots, prev=None):
    """(previous tag, its folder) to compare a build with, or (None, None). `prev`: a tag (looked up in every root) or
    a folder holding accuracy.csv (`--prev`). Otherwise the latest check (by date) in the history.csv of this checkout
    or the main checkout (roots[:2]) whose tag is not this one and whose accuracy.csv still exists in any root; tags
    skipped for a missing accuracy.csv are named."""
    if prev:
        p = Path(prev)
        if (p / "accuracy.csv").exists():
            return p.name, p
        f = prev_folder(prev, roots)
        if f is None:
            print(f"--prev {prev}: no {prev}/accuracy.csv in out/film_check of this checkout, the main checkout or "
                  f"{max(0, len(roots) - 1)} other worktree(s); not compared")
            return None, None
        return prev, f
    rows = []
    for r in dict.fromkeys(roots[:2]):     # this checkout's history and the main checkout's (not other agents' trials)
        h = r / "history.csv"
        if h.exists():
            rows += [o for o in csv.DictReader(open(h, encoding="utf-8")) if o.get("tag") and o["tag"] != tag]
    rows.sort(key=lambda o: o.get("date") or "")
    missing = []
    for o in reversed(rows):
        if o["tag"] in missing:
            continue
        f = prev_folder(o["tag"], roots)
        if f is not None:
            if missing:
                print(f"previous build: {o['tag']} ({', '.join(missing)} skipped: no accuracy.csv left)")
            return o["tag"], f
        missing.append(o["tag"])
    print("previous build: none found in " + (", ".join(str(r) for r in roots) or "out/film_check")
          + (f" ({', '.join(missing)} have no accuracy.csv)" if missing else "") + "; pass --prev <tag or folder>")
    return None, None


def accuracy(build, tag, out, hrow=None, prev=None):
    import time
    t0 = time.time()
    r = subprocess.run([sys.executable, str(ROOT / "tools/accuracy_check.py"), str(build), "--out", str(out / "accuracy")]
                       + (["--end-inclusive"] if END_INCLUSIVE else []), capture_output=True, text=True)
    txt = r.stdout + r.stderr
    (out / "accuracy.txt").write_text(txt, encoding="utf-8")
    acc = out / "accuracy.csv"
    if r.returncode != 0 or not acc.exists() or acc.stat().st_mtime < t0 - 1:
        # a crashed accuracy run (or a stale accuracy.csv of an earlier run of this tag) must not become a history row
        # with no figures, which the next build would then take as its previous build (15 Dec 2026)
        print("\n".join(txt.strip().splitlines()[-15:]))
        sys.exit(f"film_check: tools/accuracy_check.py failed (exit {r.returncode}"
                 f"{'' if acc.exists() and acc.stat().st_mtime >= t0 - 1 else ', no fresh accuracy.csv'}); "
                 f"history.csv not written; full output in {out / 'accuracy.txt'}")
    row = {"date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "tag": tag, "build": str(build)}
    part = "edges"
    for line in txt.splitlines():
        if line.startswith("Buildings"):
            part = "bld"
        m = re.match(r"\s+(.+?)\s+n=\s*\d+\s+(?:agree|present)\s+([\d.]+) %", line)
        if m:
            row[f"{part}:{m.group(1).strip()}"] = m.group(2)
        m = re.match(r"runs of 30 m or more not agreeing: (\d+)", line)
        if m:
            row["runs_30m"] = m.group(1)
        m = re.match(r"unclassified materials: \d+ \((\d+) objects\)", line)
        if m:
            row["unclassified"] = m.group(1)       # objects the classifier had no rule for (tools/material_classes.py)
    for k_, (n_, pct) in (hrow or {}).items():
        row[f"height:{k_}"] = pct
    hist = ROOT / "out/film_check/history.csv"
    old = list(csv.DictReader(open(hist, encoding="utf-8"))) if hist.exists() else []
    prev, prev_out = previous(tag, film_check_roots(), prev)
    if prev:
        row["prev"] = prev
        row["left_agree"] = regressions(out, prev_out, prev)
        lfl_ = like_for_like(out, prev_out, prev)
        if lfl_:
            row["like_for_like"] = f"{lfl_[0]}:{lfl_[1]}->{lfl_[2]}:+{lfl_[3]}/-{lfl_[4]}"
        else:
            print(f"like for like with {prev}: no station-side scored by the same truth in both (or no accuracy.csv)")
    keys = list(dict.fromkeys([k for o in old for k in o] + list(row)))
    with open(hist, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(old + [row])
    lines = r.stdout.splitlines()                  # from the runs line on: the runs and the unclassified materials
    i = next((k for k, ln in enumerate(lines) if ln.startswith("runs of 30 m")), None)
    print("\n".join(lines[i:]) if i is not None else (txt.strip().splitlines() or ["accuracy_check gave no output"])[-1])
    return row


HEIGHT_EDGE = {"hedge": "hedge", "hedge_bank": "hedge", "sod_bank": "bank", "stone_wall": "wall", "rendered_wall": "wall",
               "brick_wall": "wall", "garden_wall_low": "wall", "bridge_parapet": "wall"}
HEIGHT_CLASS = {"low": (0.0, 0.8), "mid": (0.8, 1.5), "high": (1.5, 99.0)}
HEIGHT_FRAME_TOL = 0.4         # a height read off a frame (data/edge_heights_film.csv): within this either side
NOTE_H_PARSE = "v0.31"          # "v0.29": the old first-match parse (--note-h v0.29), for comparing runs
END_INCLUSIVE = False           # --end-inclusive: accuracy_check's film rows also speak for the bin their to_m starts (0.33.0)
BIG_MISS_M = 0.6               # a built height this far off a frame's or a note's height is listed as a miss
HEIGHT_TOL = 0.1               # metres either side of a class boundary still counted within it
FRINGE_HALF_COVER = 0.28       # textures.hedge_edge: half cover 0.72 m up the 1.0 m strip
GROWTH_TOP_MARGIN = 0.15       # trees.shrub_cards: the card stands 1.15 h + 0.12; its foliage reaches about h (ESTIMATED)
COPED_WALL_MATS = ("wall_mtn_white",)   # walls drawn with coping stones on top (pipeline/mountain_walls.py)
EDGE_DEPTH_M = 4.0             # a hedge's or bank's vertices within this of its road foot (a 2 m hedge bank is about 3 m deep)
WALL_DEPTH_M = 1.2             # a wall's vertices within this of its road face: the nearest wall, not one behind it
WALL_FACE_BAND_M = 0.04       # a wall's road face: vertices within this of its least offset (the foot of a battered face)
WALL_FOOT_LOWEST = True       # a stone-by-stone wall's foot from the face's lowest vertices (T-004); False = the 5th percentile, as up to 0.39.1
HEDGE_STONE_TOE = True         # a stone base under a hedge counts as its toe (--no-hedge-stone-toe = as 0.33.0)
HEDGE_FOOT_FACE_M = 0.8       # a hedge's road foot also from the lowest hedge vertices within this of its least offset
                              # (T-091; None = the near half's 5th percentile only, as up to 0.40.1)
GROWTH_BAND_M = (0.3, 0.5)     # a clump counts within the edge's footprint: this far before its front, behind its back
# a bank note whose height is the bank's and whose hedge stands on top of it ("grass bank about 1 m, gorse, hedge on top")
BANK_THEN_HEDGE = re.compile(r"hedge (?:on|along) (?:the |its )?top|(?:topped|capped) (?:by|with)[^,;.]{0,30}hedge|hedge above", re.I)
NOTE_H = re.compile(r"(?:~|about |approx\.? |around |roughly )(\d(?:\.\d+)?)(?:(?:-| to )\d(?:\.\d+)?)? ?m\b"
                    r"(?! (?:wide|behind|back|from|long|away|beyond|apart|in front|off))|\b(\d(?:\.\d+)?) ?m (?:high|tall)\b", re.I)
# a height mention with its range (review-v0.29.0 finding 4: NOTE_H took a range's far or near end as the height)
NOTE_H_RANGE = re.compile(r"(?:(?:~|about |approx\.? |around |roughly )(\d(?:\.\d+)?)(?:(?:-| to )(\d(?:\.\d+)?))? ?m\b"
                          r"(?! (?:wide|behind|back|from|long|away|beyond|apart|in front|off))"
                          r"|\b(\d(?:\.\d+)?)(?:(?:-| to )(\d(?:\.\d+)?))? ?m (?:high|tall)\b)", re.I)
# the thing a height belongs to: the last of these nouns before the number in its clause (review-v0.29.0 finding 4: 25
# misses read "grass verge ~3 m" as a hedge's height, 10 read "timber fence about 1.8 m on top" as the bank's)
NOTE_H_EDGE = {"hedge": r"hedges?|hedgerows?|privet|conifers?|laurels?|shrubs?", "bank": r"banks?|cuttings?|sod",
               "wall": r"walls?|parapets?|rubble|stonework"}
NOTE_H_OTHER = r"verges?|pavements?|footways?|footpaths?|paths?|strips?|fences?|fencing|railings?|rails?|lawns?|kerbs?" \
               r"|gaps?|drives?|gates?|signs?|posts?|boards?|barriers?|lay-?bys?|aprons?|setbacks?|set back|ditch(?:es)?"
NOTE_H_NOUN = re.compile(r"\b(?:(?P<hedge>%s)|(?P<bank>%s)|(?P<wall>%s)|(?P<other>%s))\b" % (
    NOTE_H_EDGE["hedge"], NOTE_H_EDGE["bank"], NOTE_H_EDGE["wall"], NOTE_H_OTHER), re.I)


def note_height(note, grp=None):
    """The height range (lo, hi) m a film note states for the edge itself, or None (review-v0.29.0 finding 4).
    A number counts when the last noun before it in its clause (since the last comma, semicolon or bracket) is an edge
    (hedge, bank, wall) or there is none; one after a verge, pavement, strip, fence or railing is that thing's size.
    A range ("3-5 m tall", "about 2.5 to 3 m") is kept as a range. Where several count, the one whose noun is grp's
    (hedge, bank, wall) wins, else the first."""
    note = note or ""
    found = []
    for m in NOTE_H_RANGE.finditer(note):
        a, b = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        lo = float(a)
        hi = float(b) if b else lo
        if hi < lo:
            lo, hi = hi, lo
        cut = max(note.rfind(c, 0, m.start()) for c in ",;()")
        nouns = list(NOTE_H_NOUN.finditer(note[cut + 1:m.start()]))
        kind = nouns[-1].lastgroup if nouns else None
        if kind == "other":
            continue
        found.append((kind, lo, hi))
    if not found:
        return None
    for kind, lo, hi in found:
        if grp and kind == grp:
            return lo, hi
    return found[0][1], found[0][2]


CELL_TAP = None                # set to f(station_m, side, g, o, z) to study what the height check sees in each cell


def cell_heights(g, o, z):
    """Built height and least offset of each edge group in one 10 m cell of one side: {want: (height m, offset m)}.
    g: vertex group (hedge, fringe, bank, wall, wallc, growth), o: offset from the road edge, z: height over the
    road. Height is road-side foot to the top as seen (see heights())."""
    res = {}
    for want, groups in (("hedge", ("hedge", "bank", "fringe")), ("bank", ("bank", "hedge", "fringe")), ("wall", ("wall", "wallc", "wallb")),
                         ("bank_body", ("bank",))):
        sel = np.isin(g, groups)
        solid = sel & (g != "fringe")
        if solid.sum() < 6:
            continue
        if want in ("bank", "bank_body") and (g == "bank").sum() >= 6:
            # a stone-faced bank (scenery._wall bank_round, stone_k): its lower road face is a stone_wall mesh, the
            # bank's own toe. Counted with the bank, else the foot was taken at the top of the stone and a 0.75-1.0 m
            # bank read 0.3 m (0.30.0: Handley's 19,290-19,300 R in the 0.29.0 lap, 19,220-19,230 R in a section
            # build; the 2023 film 403.6-406.0 s shows a continuous bank of about 1 m). Only stone at or in front of
            # the bank's nearer half, so a wall standing behind the bank does not count.
            ob_ = o[g == "bank"]
            toe = (g == "wall") & (o >= ob_.min() - 0.3) & (o <= np.median(ob_))
            sel, solid = sel | toe, solid | toe
        if want == "hedge" and HEDGE_STONE_TOE and (g == "hedge").sum() >= 6:
            # an ivy face on a low stone base (scenery.ivy_face.stone_base, 15 Dec): the stone_wall mesh under the leaves
            # is the hedge's own toe, as the stone face of a bank above. Counted with the hedge, else the foot was taken
            # at the top of the stone and a 3.0 m ivy face on a 0.6 m base read 2.2-2.6 m (section build 3,930-3,960 L).
            # Only stone in the hedge's footprint whose top is at most 0.3 m above the leaves' lowest points, so a wall
            # in front of a hedge, or a wall standing behind it, does not count.
            oh_, zh_ = o[g == "hedge"], z[g == "hedge"]
            wl_ = (g == "wall") & (o >= oh_.min() - 0.3) & (o <= np.median(oh_))
            if wl_.sum() >= 6 and float(np.percentile(z[wl_], 95)) <= float(np.percentile(zh_, 5)) + 0.3:
                sel, solid = sel | wl_, solid | wl_
        o0 = o[solid].min()
        if want == "wall" and NOTE_H_PARSE != "v0.29":
            # the nearest edge wall only (review-v0.29.0 finding 4: 1,720-1,730 L read 2.5-2.6 m where the road wall is
            # 1.2-1.5 m; a garden wall up the slope 4-6 m behind it counted in the top). Building-family pieces (wallb:
            # map walls and parapets in bld_* materials, brand boards) are measured only where no edge wall stands.
            ew = solid & (g != "wallb")
            if ew.sum() >= 6:
                o0 = float(o[ew].min())
                band = (o >= o0 - 0.05) & (o <= o0 + WALL_DEPTH_M) & (g != "wallb")
            else:
                band = o <= o0 + WALL_DEPTH_M
            solid, sel = solid & band, sel & band
        elif want in ("hedge", "bank") and NOTE_H_PARSE != "v0.29":
            # the edge at the road, not a hedge or bank further up a rising hillside behind it (34,250 R in 0.29.0 read
            # 4.15 m: a hedge 7 m back on the slope; the 2023 frame at 693.3 s shows a grass bank of about 1.5 m)
            band = o <= o0 + EDGE_DEPTH_M
            solid, sel = solid & band, sel & band
        # the road-side foot: the lowest points of the half nearer the road (a bulge stands nearer than the foot;
        # the far foot may sit lower or higher on a cross slope). Faces are sunk 0.2 m into the ground.
        foot = float(np.percentile(z[solid & (o <= np.median(o[solid]))], 5)) + 0.2
        if want == "hedge" and HEDGE_FOOT_FACE_M and (g[solid] == "hedge").sum() >= 6:
            # T-091 (19 Dec): a hedge whose bush masses lean out over its verge (hedges round 3, 0.40.0) has its road foot
            # in the far half of the offsets: the near half was all bulge, shoulder and top, so its 5th percentile fell
            # about 1 m up the face and Kerrowmoar's 2.6-2.9 m hedge read 1.30-1.45 m (32,900, 32,910, 33,050 R in the
            # lap; 32,990 R in a section build). The foot is also taken from the lowest hedge vertices (the third
            # lowest) within HEDGE_FOOT_FACE_M of the hedge's least offset: the road face's foot, not the far face's.
            hf_ = solid & (g == "hedge") & (o <= o0 + HEDGE_FOOT_FACE_M)
            if hf_.sum() >= 3:
                foot = min(foot, float(np.sort(z[hf_])[2]) + 0.2)
        top = float(np.percentile(z[solid], 90))
        if want == "wall" and (g[sel] == "wallc").any():
            # a wall with coping stones: its foot from its road face alone (review-v0.23.0 finding 1, plan item 3).
            # On the Mountain's white walls (pipeline/mountain_walls.py) most vertices are the castellated coping
            # stones, so the nearer half's 5th percentile fell on the stones and the walls read 0.1-0.3 m tall
            # where they stand 0.8-0.95 m. The road face is the vertices at the wall's least offset (the coping is
            # inset 0.07 m or more behind it). Other walls keep the measure above.
            face = solid & (o <= o0 + WALL_FACE_BAND_M)
            if face.sum() >= 3:
                foot = float(np.percentile(z[face], 5)) + 0.2
        elif want == "wall":
            # 17 Dec: walls topped stone by stone (scenery.stone_walls) crowd the top with vertices in the same way: 501
            # cells read half their height (36,830 L 0.62 m, its mesh stands 1.2 m). The lower of the two feet.
            face = solid & (o <= o0 + WALL_FACE_BAND_M)
            if face.sum() >= 3:
                foot = min(foot, float(np.percentile(z[face], 5)) + 0.2)
                if WALL_FOOT_LOWEST:
                    # T-004 (18 Dec; review-v0.36.0 4.3): where the stones are many, even the face's 5th percentile
                    # lands on the first course: 36,880 L in 0.39.1 has 201 face vertices and under ten of them at the
                    # foot, so it read 0.60 m; its neighbour 36,870 L, the same wall with 34 face vertices, read 1.21 m.
                    # The foot is where the face's lowest vertices are: the third lowest (two strays do not set it).
                    foot = min(foot, float(np.sort(z[face])[2]) + 0.2)
        fr = sel & (g == "fringe")
        if fr.sum() >= 4:
            top = max(top, float(np.percentile(z[fr], 95)) - FRINGE_HALF_COVER)
        if want == "hedge" and (g[solid] == "hedge").sum() < 6:
            # a film hedge or hedge bank where no hedge body stands (a gap in a Manx bank's top): the gorse, bramble
            # and hawthorn there, within the bank's footprint (not the verge plants in front, nor the field's behind),
            # are the hedge the rider sees (review-v0.21.0 finding 1). Not for a film sod bank: its class is the bank's.
            gr = (g == "growth") & (o >= o0 - GROWTH_BAND_M[0]) & (o <= o[solid].max() + GROWTH_BAND_M[1])
            if gr.sum() >= 8:
                top = max(top, float(np.percentile(z[gr], 90)) - GROWTH_TOP_MARGIN)
        res[want] = (round(top - foot, 2), round(float(o0), 1))
    return res


def _row_switch_on(r):
    """A data/edge_heights_film.csv row naming a `switch` counts only while config/course.yaml scenery.<switch> is on
    (as pipeline/scenery.py draws it; 15 Dec, mountain faces pass)."""
    sw = (r.get("switch") or "").strip()
    if not sw:
        return True
    import yaml
    sc = (yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8")) or {}).get("scenery") or {}
    # "!key": the row counts only while scenery.key is off (the old reading a switch replaces; Handley's, 15 Dec);
    # "a&b": all terms hold (0.35.0, as pipeline/scenery.py switch_on)
    for term in sw.split("&"):
        term = term.strip()
        if term and bool(sc.get(term.lstrip("!"), True)) == term.startswith("!"):
            return False
    return True


def heights(build, out, growth=True):
    """Built height of hedges, banks and walls against the film survey's height class (see the module docstring).
    Returns {class: (n, share within %)} and writes out/heights.csv. SEEN: the class (film rows); the build side is
    measured on its meshes."""
    from scipy.spatial import cKDTree
    build = Path(build)
    cl = np.genfromtxt(build / "centreline.csv", delimiter=",", names=True)
    st, xy, wid, zr = cl["station_m"], np.c_[cl["x_east"], cl["y_north"]], cl["width_m"], cl["z_up"]
    t = np.gradient(xy, axis=0)
    t /= np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)[:, None]
    left = np.c_[-t[:, 1], t[:, 0]]
    tree = cKDTree(xy)
    files = sorted(build.glob("scenery_s*.obj")) or [f for f in (build / "scenery.obj",) if f.exists()]
    P, G = [], []                          # (x, y, z), group: hedge body, fringe card, bank, wall
    for f in files:
        cur = None
        with open(f, "r", errors="ignore") as fh:
            for line in fh:
                if line.startswith("o "):
                    m = re.match(r"([A-Za-z]+)_\d+_?(.*)$", line[2:].strip())
                    cur = None
                    if m:
                        k, mat = m.group(1), m.group(2)
                        if k == "Hedges" or (k == "Walls" and mat == "hedge"):
                            cur = "hedge"
                        elif mat == "hedge_edge":
                            cur = "fringe"
                        elif k == "Walls" and (mat in ("bank", "moor_bank", "grass_verge", "moor_earth") or "bank" in mat):
                            cur = "bank"
                        elif k == "Walls" and mat.startswith(COPED_WALL_MATS):
                            cur = "wallc"
                        elif k == "Walls" and NOTE_H_PARSE != "v0.29" and mat in ("bld_wall", "bld_stone", "bld_brand"):
                            cur = "wallb"
                        elif k == "Walls" and (mat.startswith(("stone_wall", "wall_")) or mat in ("bld_wall",)):
                            cur = "wall"
                        elif growth and k == "Shrubs" and mat == "veg_shrubs":
                            cur = "growth"
                elif cur and line.startswith("v "):
                    p = line.split()
                    P.append((float(p[1]), -float(p[3]), float(p[2])))
                    G.append(cur)
    if not P:
        return {}
    P, G = np.array(P), np.array(G)
    _, j = tree.query(P[:, :2])
    lat = np.einsum("ij,ij->i", P[:, :2] - xy[j], left[j])
    off = np.abs(lat) - wid[j] / 2
    ok = (off > -0.5) & (off < 8.0) & (np.abs(np.einsum("ij,ij->i", P[:, :2] - xy[j], t[j])) < 3.0)
    P, G, j, lat, off = P[ok], G[ok], j[ok], lat[ok], off[ok]
    zrel = P[:, 2] - zr[j]
    key = (st[j] // 10).astype(int) * 2 + (lat < 0)          # bin * 2 + (0 = L, 1 = R)
    order = np.argsort(key, kind="stable")
    key, G, off, zrel = key[order], G[order], off[order], zrel[order]
    cuts = np.r_[0, np.flatnonzero(np.diff(key)) + 1, len(key)]
    built = {}
    for a, b in zip(cuts[:-1], cuts[1:]):
        if CELL_TAP is not None:                   # a study hook: the cell's station, side and vertices as measured
            CELL_TAP(int(key[a] // 2) * 10, "LR"[int(key[a] % 2)], G[a:b], off[a:b], zrel[a:b])
        for want, v in cell_heights(G[a:b], off[a:b], zrel[a:b]).items():
            built[(int(key[a] // 2), "LR"[int(key[a] % 2)], want)] = v
    lo_b, hi_b = float(st[0]) // 10, float(st[-1]) // 10
    film, rank = {}, {}
    RANK = {("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3,
            ("video_harrison", "med"): 2, ("video_2023", "low"): 1}
    from film_survey import with_car2022        # the 2022 road car below the newer films, as the generator
    RANK = with_car2022(RANK, ROOT)
    for r in csv.DictReader(open(ROOT / "data/roadside_survey.csv", encoding="utf-8")):
        if r["kind"] != "edge":
            continue
        try:
            s0, s1 = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        except ValueError:
            continue
        q = RANK.get((r.get("film", ""), r.get("confidence", "")), 0)
        if not q:
            continue
        for sd in ("L", "R") if r["side"] in ("B", "both") else (r["side"],):
            for b_ in range(int(s0 // 10), int(np.ceil(s1 / 10))):
                if lo_b <= b_ <= hi_b and q > rank.get((b_, sd), 0):
                    rank[(b_, sd)] = q
                    film[(b_, sd)] = r
    # heights read off film frames (data/edge_heights_film.csv, review-v0.27.0 finding 5): these cells are checked against
    # the frame's height, not the row's class ("high" is open-ended: a 3 m wall drawn 2 m passed)
    framed = {}
    fpath = ROOT / "data/edge_heights_film.csv"
    for r in (csv.DictReader(open(fpath, encoding="utf-8")) if fpath.exists() else []):
        if str(r.get("enabled") or "true").strip().lower() == "false" or not _row_switch_on(r):
            continue
        s0, s1 = sorted((float(r["from_m"]), float(r["to_m"])))
        for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
            for b_ in range(int(s0 // 10), int(np.ceil(s1 / 10))):
                if lo_b <= b_ <= hi_b:
                    fh_ = float(r["height_m"])
                    if (r.get("ramp_in_m") or "").strip():
                        # the row's own ramp in (review-v0.31.0 finding 5, Handley's): the frame height at the cell's middle
                        ri_ = float(r["ramp_in_m"])
                        h0_ = float(r.get("ramp_in_h_m") or 0.0)
                        fh_ = h0_ + (fh_ - h0_) * min(1.0, max(0.0, (b_ * 10 + 5 - s0) / max(ri_, 0.1)))
                    film[(b_, sd)] = {"value": r["value"], "height": "frame", "notes": r.get("notes") or "",
                                      "film": r.get("film", ""), "_frame_h": round(fh_, 2)}
                    framed[(b_, sd)] = True
    rows, score, misses = [], {}, []
    for (b_, sd), r in sorted(film.items()):
        grp = HEIGHT_EDGE.get(r["value"])
        if not grp or (b_, sd, grp) not in built:
            if (b_, sd) in framed:                 # a framed edge with nothing built is the biggest miss of all
                misses.append((b_ * 10, sd, r["value"], "frame", r["_frame_h"], "", "", "not built", r["film"], r["notes"][:60]))
            continue
        h, o0 = built[(b_, sd, grp)]
        if NOTE_H_PARSE == "v0.29":
            mh = NOTE_H.search(r.get("notes") or "")
            nh = (float(mh.group(1) or mh.group(2)),) * 2 if mh else None
        else:
            nh = note_height(r.get("notes"), grp)
        miss_band = BIG_MISS_M
        if "_frame_h" in r:
            want_h = r["_frame_h"]
            cls, lo, hi = "frame", want_h - HEIGHT_FRAME_TOL, want_h + HEIGHT_FRAME_TOL
        elif nh:
            cls, lo, hi = "note", nh[0] - 0.3, nh[1] + 0.3
            miss_band = BIG_MISS_M + (nh[1] - nh[0]) / 2     # a range: a miss is this far outside the range, not its middle
            if grp == "bank" and BANK_THEN_HEDGE.search(r.get("notes") or "") and (b_, sd, "bank_body") in built:
                # "grass bank about 1 m ... hedge on top" (Handley's 19,206-19,347 R, 2023 401.8-404.7 s): the height is
                # the bank's; the hedge stands on it. Measured on the bank body alone (it counted the hedge: 14 false
                # misses at 2.3-2.7 m where the frames show a bank of about 1-1.5 m with gorse and shrubs over it)
                h, o0 = built[(b_, sd, "bank_body")]
        elif r["height"] in HEIGHT_CLASS:
            cls = r["height"]
            lo, hi = HEIGHT_CLASS[cls][0] - HEIGHT_TOL, HEIGHT_CLASS[cls][1] + HEIGHT_TOL
        else:
            continue
        v = "within" if lo <= h <= hi else "above" if h > hi else "below"
        rows.append((b_ * 10, sd, r["value"], cls, h, o0, v, r["film"], (r.get("notes") or "")[:60]))
        if cls in ("frame", "note") and abs(h - (lo + hi) / 2) > miss_band:
            misses.append((b_ * 10, sd, r["value"], cls, round((lo + hi) / 2, 2), h, o0, v, r["film"], (r.get("notes") or "")[:60]))
        for k_ in (f"{grp}:{cls}", "all"):
            d = score.setdefault(k_, {"within": 0, "above": 0, "below": 0, "h": []})
            d[v] += 1
            d["h"].append(h)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "heights.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["station_m", "side", "film_value", "film_class", "built_h_m", "built_offset_m", "verdict", "film", "notes"])
        w.writerows(rows)
    with open(out / "height_misses.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["station_m", "side", "film_value", "film_class", "want_h_m", "built_h_m", "built_offset_m", "verdict", "film", "notes"])
        w.writerows(misses)
    print(f"Height misses over {BIG_MISS_M} m against a frame or a note's height: {len(misses)} station-sides"
          f" (out/film_check/<tag>/height_misses.csv)")
    for m_ in misses[:12]:
        print(f"  {m_[0]:7d} {m_[1]} {m_[2]:12s} {m_[3]:5s} want {m_[4]} m, built {m_[5]} m  {m_[9]}")
    res = {"misses": (len(misses), len(misses))}   # history.csv height:misses = the count
    print("Heights (built, road-side foot to the top as seen) against the film survey class:")
    for k_ in sorted(score, key=lambda k: (k == "all", k)):
        d = score[k_]
        n = d["within"] + d["above"] + d["below"]
        res[k_] = (n, round(100 * d["within"] / max(n, 1), 1))
        print(f"  {k_:12s} n={n:5d}  within {res[k_][1]:5.1f} %  above {d['above']:4d}  below {d['below']:4d}"
              f"  median {np.median(d['h']):.2f} m")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--prev", default=None,
                    help="compare with this build: a tag (out/film_check/<tag> of this checkout, the main checkout or any "
                         "worktree) or a folder holding its accuracy.csv; default the latest other tag in any history.csv")
    ap.add_argument("--places", default="key", choices=["key", "all"])
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--back", type=float, default=30.0, help="camera this far before the place (m)")
    ap.add_argument("--heights-only", action="store_true", help="only the height check (no accuracy run, no renders)")
    ap.add_argument("--no-growth", action="store_true", help="height check without the scrub tops (as before 0.22.0)")
    ap.add_argument("--note-h", default="v0.31", choices=["v0.29", "v0.31"],
                    help="height test: v0.31 skips verge/pavement/fence sizes, keeps ranges and measures the nearest wall;"
                         " v0.29 as before (first number in the note, every wall in the cell)")
    ap.add_argument("--end-inclusive", action="store_true",
                    help="accuracy: a film row also speaks for the bin its to_m starts, as 0.33.0 (default: as the generator)")
    ap.add_argument("--no-hedge-stone-toe", action="store_true",
                    help="height test: a stone base under a hedge is not its toe (as 0.33.0)")
    a = ap.parse_args()
    global NOTE_H_PARSE, END_INCLUSIVE, HEDGE_STONE_TOE
    NOTE_H_PARSE = a.note_h
    HEDGE_STONE_TOE = not a.no_hedge_stone_toe
    END_INCLUSIVE = a.end_inclusive
    out = ROOT / "out/film_check" / a.tag
    out.mkdir(parents=True, exist_ok=True)
    if a.heights_only:
        heights(a.build, out, growth=not a.no_growth)
        return
    row = accuracy(a.build, a.tag, out, hrow=heights(a.build, out, growth=not a.no_growth), prev=a.prev)
    print({k: v for k, v in row.items() if k.endswith("lap") or k in ("runs_30m", "unclassified")})
    if a.no_render:
        return
    pl = places(a.places)
    H, cells = 360, []
    with open(out / "rate.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["place", "station_m", "film_t_s", "score_0_3", "notes"])
        for name, t, st in pl:
            w.writerow([name, round(st), t, "", ""])
    for name, t, st in pl:
        png = out / f"r_{int(st):05d}.png"
        if not png.exists():
            subprocess.run([sys.executable, str(ROOT / "tools/render_offline.py"), str(a.build), str(max(st - a.back, 0)), str(png)],
                           capture_output=True)
        row_ = []
        fr = film_frame(t, H)
        if fr is not None:
            row_.append((fr, f"film 2023, {t:.0f} s"))
        if png.exists():
            im = Image.open(png).convert("RGB")
            wd = int(im.height * 1.9)
            im = im.crop(((im.width - wd) // 2, 0, (im.width + wd) // 2, im.height))
            row_.append((im.resize((int(im.width * H / im.height), H)), f"{a.tag}"))
        cells.append((name, st, row_))
        print(f"{name}: {st:.0f} m", "ok" if png.exists() else "render failed")
    for p in range(0, len(cells), 3):
        grp = cells[p:p + 3]
        W = max(sum(im.width for im, _ in r) + 4 * len(r) for _, _, r in grp) or 800
        sheet = Image.new("RGB", (W, (H + 4) * len(grp)), "white")
        d = ImageDraw.Draw(sheet)
        for j, (name, st, r) in enumerate(grp):
            x = 0
            for im, lab in r:
                sheet.paste(im, (x, j * (H + 4)))
                d.rectangle([x, j * (H + 4), x + 330, j * (H + 4) + 16], fill="black")
                d.text((x + 3, j * (H + 4) + 2), f"{name}  {st:.0f} m  {lab}", fill="yellow")
                x += im.width + 4
        sheet.save(out / f"sheet_{p // 3 + 1:02d}.jpg", quality=82)
    print(f"{len(cells)} places -> {out}")


if __name__ == "__main__":
    main()
