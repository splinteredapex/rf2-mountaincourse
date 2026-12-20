"""Raised black-and-white kerbs where the films show them (T-109 step 2; switch scenery.raised_kerbs_t109).

Chris, 19 Dec 2026: "Lots of the black and white kerbs show flat in our renderings but they're actually painted raised
kerbs in real life, so we need to verify that." Step 1 (docs/kerb-form.md, data/kerb_form_survey.csv) read every run of
kerb paint in three films: 92 % of it is on raised kerbstones painted on the face and the top. This module builds what
the survey says, row by row of the corridor (stations: the build's own, as the paint survey's, which markings.py reads):

- form `raised_kerb` where the corridor has a pavement (scenery.pav): the pavement's own kerb carries the paint, a thin
  skin over its face and the first 0.16 m of its top; markings.py draws no flat band on the tarmac in front. Chris,
  19 Dec 2026: "Make the raised kerbs solid at real height": the pavement (scenery.kerb_raise) stands at the row's
  height (0.08-0.17 m) instead of the rule's 0.12 m.
- form `raised_kerb` with no pavement: a lone kerbstone. The corridor's first verge column (0.05 m beyond the edge) is
  raised by the row's height (scenery.kerb_raise), so the stone is solid and drivable exactly as the pavement's kerb is
  (the same ground and CollVerge mesh, kerb surface on its face); the verge falls back from its top to the 0.5 m column.
  The painted skin gives it a battered face, a rounded top edge and a back face.
- form `dropped` (drives, zebras, yards): no stone and no paint; on a pavement row the kerb is lowered to a crossover
  (scenery.kerb_raise: dropped_m at the kerb's face, the pavement's height 0.5 m back).
- form `none`: no kerb paint at all (the flat band goes too). `flush_paint` and `unread`: as before (the flat band).
- never across a junction mouth or a junction layout's pad (scenery.junc), nor on the pit strip.

The skin is visual only (kind Markings: drawn to performance.draw_m Markings, 350 m, like the road paint), in the road
paint's own materials line_white / line_red, the atlas black (trim_black), and `kerb` for a lone stone's unpainted stretches. Cost: 6
triangles a metre on a pavement kerb, 8 on a lone stone (face, rounded edge, top, back), plus block ends.
SEEN: the forms, block lengths, colours and heights of the survey rows (films and times in the CSV). ESTIMATED: the
stone's profile (battered 12 mm over the face, 35 mm round, 0.16 m of top), the crossover height, the race-week extent
of the paint on rows read in April.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import numpy as np

NO, RAISED, NONE, DROPPED, FLUSH, UNREAD = 0, 1, 2, 3, 4, 5
FORMS = {"raised_kerb": RAISED, "none": NONE, "dropped": DROPPED, "flush_paint": FLUSH, "unread": UNREAD}
# later forms win where rows of one side overlap (a `none` or `dropped` row cut out of a longer raised run)
ORDER = (UNREAD, RAISED, FLUSH, NONE, DROPPED)
# paint codes per row: 0 plain stone, 1 black and white, 2 white blocks on plain stone, 3 red and white
PLAIN, BW, WHITE, RW = 0, 1, 2, 3
KIND = "Markings"
DEFAULTS = {"enabled": False, "data": "data/kerb_form_survey.csv", "height_default_m": 0.12, "height_min_m": 0.06,
            "height_max_m": 0.17, "block_default_m": 1.0, "dropped_m": 0.025, "top_m": 0.16, "proud_m": 0.012,
            "batter_m": 0.012, "round_m": 0.035, "below_m": 0.02, "faded_as": "black/white", "material_plain": "kerb",
            "kerb_paint_t113": False}
# kerb_paint_t113 (T-113 round 2, 20 Dec 2026): the skin's white and black blocks in painted-concrete materials
# (config/materials.yaml texture_budget.items.photo_kerb_paint: kerb_paint_white / kerb_paint_black, the kerbstone's
# CC0 concrete grain under the paint) instead of the road paint's line_white and the atlas black. False = 0.40.16's skin.
PAINT_T113 = ("kerb_paint_white", "kerb_paint_black")


def cfg(scenery_c: dict) -> dict:
    """scenery.raised_kerbs_t109 with its defaults; enabled False when the key is missing or false."""
    c_ = scenery_c.get("raised_kerbs_t109") or {}
    if not isinstance(c_, dict):
        c_ = {"enabled": bool(c_)}
    return {**DEFAULTS, **c_}


def parse_block(s: str, default: float = 1.0) -> tuple[float, float]:
    """(white, dark) block lengths in metres from the survey's block_m: '1.5', '~1.0 each', 'white ~1.0, black ~2.0',
    'black ~2, white ~1', 'white ~1.0, gaps ~2'. Blank or unreadable: default for both."""
    s = (s or "").strip().lower()
    num = r"~?\s*([0-9]+(?:\.[0-9]+)?)"
    w = re.search(r"white\s*" + num, s)
    d = re.search(r"(?:black|gaps?|dark)\s*" + num, s)
    if w or d:
        wv = float(w.group(1)) if w else default
        return wv, float(d.group(1)) if d else wv
    m = re.match(num, s)
    if m and "continuous" not in s:
        v = float(m.group(1))
        return v, v
    return default, default


def paint_code(colours: str, faded_as: str = "black/white") -> int:
    """The paint of a raised row from the survey's colours: plain stone, black and white (the default), white blocks
    with plain stone between, or red and white. Faded (worn in April) is painted as `faded_as` (race week)."""
    c = (colours or "").strip().lower()
    if c == "faded":
        c = faded_as
    if c == "plain":
        return PLAIN
    if "red" in c:
        return RW
    if c == "white":
        return WHITE
    return BW


def load(path: Path) -> list[dict]:
    rows = []
    if not path.exists():
        return rows
    for r in csv.DictReader(path.open(encoding="utf-8")):
        f = FORMS.get((r.get("form") or "").strip())
        if f is None:
            continue
        rows.append({"a": float(r["station_from_m"]), "b": float(r["station_to_m"]), "side": r["side"].strip(),
                     "form": f, "height": r.get("height_m") or "", "block": r.get("block_m") or "",
                     "colours": r.get("colours") or "", "painted": (r.get("painted") or "").strip(),
                     "id": (r.get("notes") or "").split(":")[0][:8]})
    return rows


class Forms:
    """Per corridor row and side (column 0 left, 1 right): the survey's form, height, block lengths and paint."""

    def __init__(self, st, rows: list[dict], c: dict):
        st = np.asarray(st, float)
        n = len(st)
        self.form = np.zeros((n, 2), int)
        self.height = np.full((n, 2), float(c["height_default_m"]))
        self.white = np.full((n, 2), float(c["block_default_m"]))
        self.dark = np.full((n, 2), float(c["block_default_m"]))
        self.paint = np.full((n, 2), BW, int)
        self.rowid = np.full((n, 2), -1, int)       # which survey row set the paint (blocks are phased per row)
        # row_switches (T-111, 19 Dec 2026): {id prefix: bool}; a survey row whose id (its notes up to the colon) starts
        # with a prefix switched false is left out, so a place task's rows come and go with its switch (T111: the
        # Conker Fields' painted kerbs, docs/landmarks/k-tree.md). Rows with no listed prefix are always read.
        offs = tuple(str(k_) for k_, v_ in (c.get("row_switches") or {}).items() if v_ is False)
        # supersede_prefix (T-143, scenery.kerb_fixes_t143 kerb_form_prefix): rows whose id starts with it are corrections
        # appended to the survey (rows are pinned by line, never edited). With supersede_on they are read after every other
        # row, in file order, and win whatever their form (a raised row over an earlier `none`); without, they are left out.
        sup = str(c.get("supersede_prefix") or "")
        late = [j for j, r in enumerate(rows) if sup and str(r.get("id", "")).startswith(sup)]
        order = [(f, j) for f in ORDER for j, r in enumerate(rows) if r["form"] == f and j not in late
                 and not (offs and str(r.get("id", "")).startswith(offs))]
        if c.get("supersede_on", False):
            order += [(rows[j]["form"], j) for j in late]
        for f, j in order:
            r = rows[j]
            on = (st >= r["a"]) & (st < r["b"]) if r["b"] - r["a"] >= 1.0 else np.abs(st - (r["a"] + r["b"]) / 2) <= 0.5
            for col in ([0] if r["side"] == "L" else [1] if r["side"] == "R" else [0, 1]):
                self.form[on, col] = f
                if f != RAISED:
                    continue
                h = float(r["height"]) if r["height"] else float(c["height_default_m"])
                self.height[on, col] = min(max(h, float(c["height_min_m"])), float(c["height_max_m"]))
                w_, d_ = parse_block(r["block"], float(c["block_default_m"]))
                self.white[on, col], self.dark[on, col] = w_, d_
                self.paint[on, col] = paint_code(r["colours"], c["faded_as"])
                self.rowid[on, col] = j


def lone_mask(forms: Forms, pav, junc, pit_rows, pit_side: int):
    """Rows of a lone kerbstone: a raised row with no pavement, not in a junction mouth or on the pit strip."""
    m = (forms.form == RAISED) & ~pav & ~junc
    m[pit_rows, pit_side] = False
    return m


def _segments(st, run, white, dark):
    """Positions along a run (fractional row indices) and whether each piece between them is white: the rows themselves
    plus every block boundary more than 0.2 m from a row, the blocks phased from the run's first row."""
    s0 = float(st[run[0]])
    pos = [float(k) for k in run]
    s_run = st[run]
    period = white + dark
    j = 0
    while True:
        for b in (s0 + j * period, s0 + j * period + white):
            if b >= s_run[-1]:
                break
            if b > s_run[0] and np.min(np.abs(s_run - b)) > 0.2:
                pos.append(float(np.interp(b, s_run, run)))
        if s0 + j * period >= s_run[-1]:
            break
        j += 1
    pos = np.array(sorted(pos))
    mid = (pos[:-1] + pos[1:]) / 2
    s_mid = np.interp(mid, run, s_run)
    is_white = ((s_mid - s0) % period) < white
    return pos, is_white


BLACK = "look:trim_black"     # the road paint's line_black renders as dark tarmac grey on a lit face: the atlas black


def _face(lay, mat, e, n, pts, nrm):
    """One face of the skin: a material, or an atlas look (look:<name>, the colour of sf.painted_kerb's black)."""
    if mat.startswith("look:"):
        lay.look(KIND, mat[5:], e, n, pts, nrm, corners=False)
    else:
        lay.mesh(KIND, mat, e, n).face(pts, nrm)


def draw(sc, lay, surface, P, c: dict) -> dict:
    """The painted skin of every raised row (pavement kerb or lone stone). Returns metres and triangles by kind."""
    fm: Forms = sc.kerb_forms
    st = np.asarray(sc.st, float)
    n = len(st)
    step = float(np.median(np.diff(st))) if n > 1 else 1.0
    pit_side = getattr(sc, "pit_side", 0)
    stats = {"pavement_painted_m": 0.0, "lone_m": 0.0, "lone_painted_m": 0.0, "dropped_m": 0.0, "none_m": 0.0,
             "flush_m": 0.0, "unread_m": 0.0, "raised_in_mouth_m": 0.0, "triangles": 0, "runs": 0}
    top_m, proud, batter, rnd, below = (float(c[k]) for k in ("top_m", "proud_m", "batter_m", "round_m", "below_m"))
    plain_mat = str(c["material_plain"])
    white_mat, black_mat = PAINT_T113 if c.get("kerb_paint_t113") else ("line_white", BLACK)
    tri0 = sum(m.tris for (nm, _), m in lay.parts.items() if nm.startswith(KIND + "_"))
    for col, sgn in ((0, 1.0), (1, -1.0)):
        form = fm.form[:, col]
        pav = sc.pav[:, col]
        lone = sc.kerbstone[:, col]
        free = ~sc.junc[:, col]
        if col == pit_side:
            free &= ~sc.pit_rows
        stats["dropped_m"] += float((form == DROPPED).sum() * step)
        stats["none_m"] += float((form == NONE).sum() * step)
        stats["flush_m"] += float((form == FLUSH).sum() * step)
        stats["unread_m"] += float((form == UNREAD).sum() * step)
        stats["raised_in_mouth_m"] += float(((form == RAISED) & ~free).sum() * step)
        # a row is skinned where it is raised and stands as a pavement kerb or a lone stone; plain paint on a pavement
        # kerb needs no skin (the corridor's own kerb shows)
        # T-135 (scenery.kerb_edge_paint_t135): a pavement kerb beside the survey's broken edge line is painted too
        t135 = getattr(sc, "kerb_t135", None)
        raised = (form == RAISED) | (t135[:, col] if t135 is not None else False)
        skin = raised & free & (pav | lone) & ~(pav & (fm.paint[:, col] == PLAIN))
        if t135 is not None:
            stats["t135_painted_m"] = stats.get("t135_painted_m", 0.0) + float((skin & t135[:, col]).sum() * step)
            stats["t135_new_skin_m"] = stats.get("t135_new_skin_m", 0.0) + float(
                (skin & t135[:, col] & (form != RAISED)).sum() * step)
        stats["pavement_painted_m"] += float((skin & pav).sum() * step)
        stats["lone_m"] += float(lone.sum() * step)
        stats["lone_painted_m"] += float((lone & (fm.paint[:, col] != PLAIN)).sum() * step)
        # one run per stretch of the same survey row (blocks phased per row)
        key = np.where(skin, fm.rowid[:, col], -2)
        idx = np.flatnonzero(skin)
        if not len(idx):
            continue
        cuts = np.flatnonzero((np.diff(idx) > 1) | (np.diff(key[idx]) != 0)) + 1
        for run in np.split(idx, cuts):
            if len(run) < 2:
                continue
            stats["runs"] += 1
            k = run
            off_lo, Zk = surface.off2[k], surface.Z[k]
            half = sc.half[k]
            le, ln = sc.le[k], sc.ln[k]

            def zat(o):                     # height at o metres beyond the edge on this side, per row of the run
                return np.array([np.interp(sgn * (h + o_), off_lo[i], Zk[i]) for i, (h, o_) in
                                 enumerate(zip(half, np.broadcast_to(o, len(k))))])
            # the corridor's first verge column (the kerb's top edge: 0.05 m beyond the edge, less in a squeezed bend)
            bey = sgn * off_lo - half[:, None]
            fc = np.argmin(np.where(bey > 1e-4, bey, np.inf), axis=1)
            c_o = bey[np.arange(len(k)), fc]
            z_c = Zk[np.arange(len(k)), fc]
            sc_ = np.clip(c_o / 0.05, 0.3, 1.0)[:, None]                 # the face's batter and round fit inside it
            z_e = zat(-0.02)                # just inside the road's edge
            z_t = np.maximum(z_c, z_e + 0.03) + proud                   # the kerb's top, just proud of the corridor's
            z_b = zat(top_m)
            # profile (offset beyond the edge, height) per row: face foot, face top, round, top back, back foot
            prof_o = np.c_[np.zeros(len(k)), batter * sc_[:, 0], (batter + rnd) * sc_[:, 0], np.full(len(k), top_m),
                           np.full(len(k), top_m)]
            prof_z = np.stack([z_e - below, z_t - rnd * sc_[:, 0] + 0.005, z_t, z_t, z_b - below], axis=1)
            E = sc.pe[k][:, None] + sgn * le[:, None] * (half[:, None] + prof_o)
            N = sc.pn[k][:, None] + sgn * ln[:, None] * (half[:, None] + prof_o)
            pos, is_white = _segments(st, run, float(fm.white[run[0], col]), float(fm.dark[run[0], col]))
            ri = np.arange(len(run), dtype=float)
            pr = np.interp(pos, run, ri)    # positions as fractional indices into the run

            def at(p):
                i = min(int(p), len(run) - 2)
                t = p - i
                return (E[i] * (1 - t) + E[i + 1] * t, N[i] * (1 - t) + N[i + 1] * t, prof_z[i] * (1 - t) + prof_z[i + 1] * t, i)
            code = int(fm.paint[run[0], col])
            for q in range(len(pos) - 1):
                e0, n0, z0, i0 = at(pr[q])
                e1, n1, z1, _ = at(pr[q + 1])
                is_lone = bool(lone[run[i0]])
                if code == PLAIN:
                    mat = plain_mat
                elif is_white[q]:
                    mat = white_mat
                else:
                    mat = {BW: black_mat, RW: "line_red", WHITE: plain_mat}[code]
                if mat == plain_mat and not is_lone:
                    continue                # a gap between white blocks on a pavement kerb: the corridor's kerb shows
                out = np.array([sgn * le[i0], sgn * ln[i0], 0.0])        # away from the road
                last = 4 if is_lone else 3
                for p_ in range(last):
                    a0, a1 = P(e0[p_], n0[p_], z0[p_]), P(e0[p_ + 1], n0[p_ + 1], z0[p_ + 1])
                    b0, b1 = P(e1[p_], n1[p_], z1[p_]), P(e1[p_ + 1], n1[p_ + 1], z1[p_ + 1])
                    nrm = (-out + np.array([0, 0, 0.3]) if p_ == 0 else -out + np.array([0, 0, 1.0]) if p_ == 1
                           else np.array([0, 0, 1.0]) if p_ == 2 else out)
                    _face(lay, mat, float(e0[0]), float(n0[0]), [a0, b0, b1, a1], nrm)
            # end caps where a lone stone starts or stops (a pavement kerb's end is the corridor's)
            for p_end, dirn in ((pr[0], -1.0), (pr[-1], 1.0)):
                i_ = int(round(p_end))
                if not lone[run[min(i_, len(run) - 1)]]:
                    continue
                e_, n_, z_, i0 = at(p_end)
                t_ = np.array([sc.te[run[i0]], sc.tn[run[i0]], 0.0]) * dirn
                mat = plain_mat if code == PLAIN else white_mat
                pts = [P(e_[p_], n_[p_], z_[p_]) for p_ in range(5)]
                _face(lay, mat, float(e_[0]), float(n_[0]), [pts[0], pts[1], pts[2], pts[3]], t_)
                _face(lay, mat, float(e_[0]), float(n_[0]), [pts[0], pts[3], pts[4]], t_)
    stats["triangles"] = sum(m.tris for (nm, _), m in lay.parts.items() if nm.startswith(KIND + "_")) - tri0
    return {k: (round(v, 1) if isinstance(v, float) else v) for k, v in stats.items()}
