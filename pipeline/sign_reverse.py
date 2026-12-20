"""The reverse sign check (review-v0.26.0 finding 3, plan 2): every road sign the film survey logs whose notes name a
legible regulatory kind (a speed limit, a blue mandatory disc or arrow, a warning triangle, diamond or chevron, a
give-way or stop sign) must have a drawn sign of that kind within WINDOW_M on its side, or a row in
data/sign_audit_reverse.csv that says why not (duplicate of a drawn sign, not legible, survey error) or that it was
added (data/sign_audit.csv verdict add). docs/sign-audit.md "Reverse check".

Drawn signs = what the film mode draws for these kinds: data/sign_audit.csv rows with verdict keep or add, and the hand
rows of data/signs_manual.csv. Stations are lap stations (the survey's station_from_m, the audit's station_m).

    python pipeline/sign_reverse.py          # list the unexplained rows (exit 1 if any)

Film pads round sign posts (0.29, review-v0.27.0 finding 4): the race-day pad the films show round a sign post
(data/raceday_survey.csv, barrier / padding, notes naming a sign or a post) is drawn only round a sign the build draws
within PAD_WINDOW_M on its side (pipeline/signs.py sign_pads). The check above reads only data/roadside_survey.csv
road_sign rows of a regulatory kind, so it never saw these posts: 13 pads in 0.27.0 stood on real signs that were not
drawn (a club board logged as a road sign of no regulatory kind, a roundel logged "not legible", two plates and boards
the survey never logged, two triangles drawn 15-16 m on from their own pad). lone_pads() lists every such pad with no
drawn sign (any kind: road signs, direction signs, corner boards, the boards of data/sign_audit.csv, an own_pole of
config/dressing.yaml) within PAD_WINDOW_M on its side, unless data/sign_audit_reverse.csv has a row for it (kinds
`pad`, key station_from_m|side|film) with a verdict and evidence.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOW_M = 40.0
VERDICTS = ("added", "duplicate", "not legible", "survey error")
PAD_WINDOW_M = 15.0

# survey notes -> the kinds they name (a row can name two: "50 limit and blue arrow")
_SPEED = re.compile(r"\b(20|30|40|50|60)\b.*\b(mph|limit|speed|roundel)|\bspeed[- ]limit|\bspeed sign|red-ringed|"
                    r"\b(20|30|40|50|60) mph|^(20|30|40|50|60) mph$|speed-limit|round speed|\b\d0 speed", re.I)
_MAND = re.compile(r"blue[^,;]*(arrow|keep|one-way|one way|\bround\b)|no entry|no-entry|one-way arrow", re.I)
_WARN = re.compile(r"triangle|diamond|warning|chevron|bend sign|bend-arrow|hazard", re.I)
_GIVE = re.compile(r"give[- ]way", re.I)
_STOP = re.compile(r"\bSTOP\b")
# notes that name something else even though a keyword matches
_NOT = re.compile(r"marker post|tree guard|speed warning signs ahead|speed limit signs ahead|no sign\b|windsock", re.I)

# drawn sign `sign` -> kind
KIND_OF = {"speed_terminal": "speed", "speed_repeater": "speed", "turn_right": "mandatory", "keep_left": "mandatory",
           "warning": "warning",
           "keep_right": "mandatory", "one_way": "mandatory", "no_entry": "mandatory", "give_way": "give_way",
           "stop": "stop", "bus_stop": "bus_stop", "belisha": "belisha", "chevron": "warning"}
MANUAL_KIND = {"warn": "warning", "chevron": "warning", "speed": "speed", "give_way": "give_way", "stop": "stop",
               "keep_left": "mandatory", "turn_right": "mandatory", "mini_roundabout": "mandatory"}


def kinds_of_note(note):
    """The regulatory kinds a survey row's notes name (empty: not one of this check's kinds)."""
    n = note or ""
    if _NOT.search(n):
        return set()
    k = set()
    if _SPEED.search(n):
        k.add("speed")
    if _MAND.search(n):
        k.add("mandatory")
    if _GIVE.search(n):
        k.add("give_way")
    elif _STOP.search(n):
        k.add("stop")
    if _WARN.search(n) and not ({"give_way", "stop"} & k):
        k.add("warning")
    if "mandatory" in k and "warning" in k and "chevron" not in n.lower() and "triangle" not in n.lower():
        k.discard("warning")
    return k


def drawn_kind(sign):
    if sign in KIND_OF:
        return KIND_OF[sign]
    if sign == "mini_roundabout":
        return "mandatory"
    return "warning"                    # bend and junction warning triangles


def survey_rows(root=ROOT):
    with (root / "data/roadside_survey.csv").open(encoding="utf-8") as f:
        # not the 2022 road car's sign rows (car2022 merge, 15 Dec): April 2022, some bagged or since replaced
        # (docs/film-2022-car-findings-4.md NEW 10); the sign audit stays with the 2023 and 2025 films until each of its
        # rows is checked against them
        return [r for r in csv.DictReader(f) if r["value"] == "road_sign" and r.get("film") != "video_car2022"]


def drawn(root=ROOT):
    """(station_m, side, kind) of every sign the film mode draws for the checked kinds."""
    out = []
    with (root / "data/sign_audit.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["verdict"] in ("keep", "add"):
                out.append((float(r["station_m"]), r["side"], drawn_kind(r["sign"])))
                if r["sign"] == "give_way" and "mini_roundabout" in (r["text"] or ""):
                    out.append((float(r["station_m"]), r["side"], "mandatory"))
                above = (r.get("above") or "").strip()     # a face stacked above (reverse check columns)
                if above:
                    out.append((float(r["station_m"]), r["side"], {"one_way": "mandatory"}.get(above, above)))
    with (root / "data/signs_manual.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k = MANUAL_KIND.get(r["face"])
            if k:
                out.append((float(r["station_m"]), r["side"], k))
    return out


def key(r):
    return f"{int(float(r['station_from_m']))}|{r['side']}|{r['film']}"


def unmatched(root=ROOT, window=WINDOW_M):
    """Survey rows (with the kinds they name) that have no drawn sign of a named kind within `window` on their side."""
    d = drawn(root)
    out = []
    for r in survey_rows(root):
        ks = kinds_of_note(r["notes"])
        if not ks:
            continue
        s = float(r["station_from_m"])
        miss = sorted(k for k in ks if not any(side == r["side"] and kd == k and abs(st - s) <= window
                                               for st, side, kd in d))
        if miss:
            out.append((r, miss))
    return out


def reverse_rows(root=ROOT):
    p = root / "data/sign_audit_reverse.csv"
    if not p.exists():
        return {}
    with p.open(encoding="utf-8") as f:
        return {f"{r['station_m']}|{r['side']}|{r['film']}": r for r in csv.DictReader(f)}


def unexplained(root=ROOT):
    """Unmatched legible rows that data/sign_audit_reverse.csv does not explain."""
    rev = reverse_rows(root)
    d = drawn(root)
    bad = []
    for r, miss in unmatched(root):
        v = rev.get(key(r))
        if v is None or v["verdict"] not in VERDICTS or not v["evidence"].strip() or (
                v["verdict"] == "added" and not added_ok(v, r["side"], d)):
            bad.append((r, miss, v and v["verdict"]))
    return bad


def added_ok(v, side, d):
    """An `added` verdict holds when every station in its added_station_m (';'-separated, optional side suffix L/R)
    has a drawn sign within 5 m on that side (the film shows the sign a little on from the survey's station)."""
    sts = [x.strip() for x in (v.get("added_station_m") or "").split(";") if x.strip()]
    if not sts:
        return False
    for x in sts:
        sd = x[-1] if x[-1] in "LR" else side
        st = float(x.rstrip("LR"))
        if not any(sd_ == sd and abs(s_ - st) <= 5 for s_, sd_, _ in d):
            return False
    return True


# a film pad that pipeline/dressing.py film_padding draws round a sign post (its order of tests, without the geometry)
_PAD_OTHER = re.compile(r"wall end|against wall|padded block|bale|lamp|traffic|signal|green pole|telegraph", re.I)


def is_sign_post_pad(note):
    n = (note or "").lower()
    if _PAD_OTHER.search(n) or not re.search(r"sign|post", n):
        return False
    return "sign" in n or "pole" not in n


def pad_rows(root=ROOT):
    with (root / "data/raceday_survey.csv").open(encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r["kind"] == "barrier" and r["value"] == "padding"
                and r["confidence"] in ("med", "high") and is_sign_post_pad(r["notes"])]   # raceday.points: no low rows


def drawn_posts(root=ROOT):
    """(station_m, side) of every sign post the film mode draws: data/sign_audit.csv keep / add rows of any type, the
    hand rows of data/signs_manual.csv, the direction signs kept or added (data/direction_sign_audit.csv), the TT
    corner boards (data/corner_boards.csv, and data/corner_board_audit.csv keep / add rows) and the pads' own poles (config/dressing.yaml race_day.sign_pads.own_pole)."""
    out = []
    for name, ok in (("sign_audit.csv", lambda r: r["verdict"] in ("keep", "add")), ("signs_manual.csv", lambda r: True),
                     ("direction_sign_audit.csv", lambda r: r["verdict"] in ("keep", "add")),
                     ("corner_boards.csv", lambda r: True),
                     # the boards the film mode draws (signs.yaml tt_corner_boards mode film): the audit's keep / add rows,
                     # at their seen station and side (QUARTERBRIDGE 1,786 R; corner_boards.csv has the rule's 1,798 L)
                     ("corner_board_audit.csv", lambda r: (r.get("verdict") or "") in ("keep", "add"))):
        p = root / "data" / name
        if p.exists():
            with p.open(encoding="utf-8") as f:
                out += [(float(r["station_m"]), r["side"]) for r in csv.DictReader(f) if ok(r)]
    try:
        import yaml
        sp = ((yaml.safe_load((root / "config/dressing.yaml").read_text(encoding="utf-8")) or {}).get("race_day") or {}) \
            .get("sign_pads") or {}
        out += [(float(p["station_m"]), p["side"]) for p in sp.get("own_pole") or []]
    except (ImportError, OSError):
        pass
    return out


def lone_pads(root=ROOT, window=PAD_WINDOW_M):
    """Film pads round a sign post with no drawn sign within `window` of their surveyed stretch on their side and no
    `pad` row in data/sign_audit_reverse.csv: the pads the build silently drops."""
    d = drawn_posts(root)
    rev = reverse_rows(root)
    out = []
    for r in pad_rows(root):
        a, b = float(r["station_from_m"]), float(r["station_to_m"] or r["station_from_m"])
        sides = "LR" if r["side"] in ("B", "both") else r["side"]
        for sd in sides:
            near = [max(a - s, s - b, 0.0) for s, side in d if side == sd]
            if near and min(near) <= window:
                continue
            v = rev.get(f"{int(a)}|{sd}|{r['film']}")
            if v and v["verdict"] in VERDICTS and v["evidence"].strip():
                continue
            out.append((r, sd))
    return out


if __name__ == "__main__":
    if "--pads" in sys.argv:
        bad = lone_pads()
        for r, sd in bad:
            print(f"{r['station_from_m']}-{r['station_to_m']} {sd} ({r['film']} {r['t_from_s']} s): {r['notes']}")
        print(f"{len(bad)} film pads round a sign post with no drawn sign within {PAD_WINDOW_M:.0f} m and no verdict")
        sys.exit(1 if bad else 0)
    if "--all" in sys.argv:
        for r, miss in unmatched():
            print(f"{r['station_from_m']},{r['side']},{'+'.join(miss)},{r['film']},{r['t_from_s']},{r['confidence']},"
                  f"\"{r['notes']}\"")
        sys.exit(0)
    bad = unexplained()
    for r, miss, v in bad:
        print(f"{r['station_from_m']} {r['side']} {'+'.join(miss)} ({r['film']} {r['t_from_s']} s; verdict {v}): "
              f"{r['notes']}")
    print(f"{len(bad)} surveyed signs with no drawn sign of their kind within {WINDOW_M:.0f} m and no verdict")
    sys.exit(1 if bad else 0)
