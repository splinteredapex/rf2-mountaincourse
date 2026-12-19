"""T-013 cuttings: rock outcrops in the Mountain's cut slopes (scenery.cutting_outcrops).

Before (0.40.3): a cut slope whose film row says rock_cutting (scenery._cut_slope, rock=True) drew its whole foot band
in `rock`, from the foot to 0.36-0.60 of the face's height, at every station of the run. Kate's Cottage
(53,640-53,790 L) read as a sheer, smooth grey rock wall about 3 m high with a straight top line under the heather
(review-v0.40.0, v_53700.png).

SEEN (2023 onboard 1105.8-1107.4 s; 2022 car film 2919.5-2921.5 s): the face is a heather-and-grass slope with grey
rock breaking through in outcrops, about 0.5-1.5 m high, over part of the length; between them the heather and grass
run down to the verge. ESTIMATED: how much of the length shows rock (share), the outcrops' heights, their lengths.

Here the rock shows only where a wander along the run passes a level (about `share` of the run), its top (the toe row)
wanders between `top_lo` and `top_hi` of the face's height with a 2 m jitter (a broken top line, no straight band),
and where no outcrop is the foot is the grown face, as any cut slope. Same rows, same triangles: only where the toe
row stands and which band takes `rock` change.
"""
from __future__ import annotations

import numpy as np

import verdure
from styles import rng_for


def settings(cfg):
    """scenery.cutting_outcrops, or None when off."""
    c_ = (cfg or {}).get("cutting_outcrops") or {}
    return c_ if c_.get("enabled", False) else None


def outcrops(c_, s, sg, rock_a):
    """For the stations s (lap metres) of one cut slope on side sg: (fr, rock) where fr is the toe row's share of the
    face's height and rock which stations have rock in the foot band. rock_a: the stations the film calls a cutting.
    Stations outside rock_a get the plain toe (0.12), as before."""
    s = np.asarray(s, float)
    rock_a = np.asarray(rock_a, bool)
    fr = np.full(len(s), 0.12)
    if len(s) < 2 or not rock_a.any():
        return fr, np.zeros(len(s), bool)
    rr = rng_for(("cutting_outcrops", int(s[0]), int(sg)))
    share = float(c_.get("share", 0.45))
    lo, hi = float(c_.get("top_lo", 0.15)), float(c_.get("top_hi", 0.45))
    # where an outcrop is: a wander of outcrops 4-12 m long (scale_m), a smaller one on top so their ends are ragged
    n = verdure.wander(s, rr, float(c_.get("scale_m", 7.0)), 1.0) + verdure.wander(s, rr, 2.5, 0.35)
    lvl = float(np.quantile(n[rock_a], 1.0 - share)) if rock_a.sum() > 4 else 0.0
    t = np.clip((n - lvl) / 0.25, 0.0, 1.0)
    # its top: wanders over top_scale_m, plus a jitter per station (2 m) so the line breaks
    q = 0.5 + 0.5 * verdure.wander(s, rr, float(c_.get("top_scale_m", 2.5)), 1.0)
    jit = rr.uniform(-1.0, 1.0, len(s)) * float(c_.get("jitter", 0.05))
    top = np.clip(lo + (hi - lo) * q + jit, 0.12, 0.65)
    rock = rock_a & (t > 0.0)
    fr = np.where(rock, 0.12 + (top - 0.12) * t, 0.12)
    return fr, rock
