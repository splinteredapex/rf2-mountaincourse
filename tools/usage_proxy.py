"""A stand-in for the usage meter, which a session cannot read (19 Dec 2026).

Sums the tokens in this PC's Claude Code transcripts for this project, weighted roughly as they are charged
(input 1, cache write 1.25, cache read 0.1, output 5), per day or since a given time. It is a proxy, not the meter:
ESTIMATED weights, no difference made between models, and other projects on the account are not counted.

    python tools/usage_proxy.py                           # per day, in millions of weighted tokens
    python tools/usage_proxy.py --since 2026-12-19T17:50  # one total since that time (UTC, as the transcripts)
    python tools/usage_proxy.py --since 2026-12-19T17:50 --budget 130   # and how much of a budget (millions) is left

How the 19 Dec night was paced: Chris said 40 % of the allowance was left at 17:50 and to stop at 10 %. The worst case
is that the whole 60 % was spent that day (259 M weighted by 17:50), so 30 % is at least 130 M: stop there.
"""
import argparse
import collections
import glob
import json
import os

W = {"input_tokens": 1.0, "cache_creation_input_tokens": 1.25, "cache_read_input_tokens": 0.1, "output_tokens": 5.0}


def transcripts():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    root = os.path.join(os.path.expanduser("~"), ".claude", "projects")
    key = "".join(c if c.isalnum() else "-" for c in here.split(os.sep + ".claude" + os.sep)[0]).lower()
    for d in glob.glob(os.path.join(root, "*")):
        if os.path.basename(d).lower() == key:
            return d
    return root


def weighted(folder, since=None):
    """{day: millions of weighted tokens}; each API message counted once."""
    day, seen = collections.defaultdict(float), set()
    for f in glob.glob(os.path.join(folder, "**", "*.jsonl"), recursive=True):
        try:
            fh = open(f, encoding="utf-8", errors="ignore")
        except OSError:
            continue
        with fh:
            for line in fh:
                if '"usage"' not in line:
                    continue
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                m = o.get("message") or {}
                u, ts = m.get("usage"), o.get("timestamp", "")
                key = (m.get("id"), o.get("requestId"))
                if not u or not ts or key in seen:
                    continue
                seen.add(key)
                if since and ts < since:
                    continue
                day[ts[:10]] += sum(w * (u.get(k) or 0) for k, w in W.items()) / 1e6
    return day


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--since", help="count only after this UTC time, e.g. 2026-12-19T17:50")
    ap.add_argument("--budget", type=float, help="millions of weighted tokens allowed since --since")
    a = ap.parse_args()
    day = weighted(transcripts(), a.since)
    if a.since:
        total = sum(day.values())
        left = f"; budget {a.budget:.0f} M, {a.budget - total:.1f} M left ({100 * total / a.budget:.0f} % used)" if a.budget else ""
        print(f"since {a.since} UTC: {total:.1f} M weighted tokens{left}")
    else:
        for d in sorted(day):
            print(f"{d}  {day[d]:8.1f} M")


if __name__ == "__main__":
    main()
