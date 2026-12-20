"""The task register: docs/tasks/T-nnn-*.md, one file per task (docs/tasks/README.md).

    python tools/tasks.py                        # the board: in progress, blocked, ready, waiting on Chris, recent
    python tools/tasks.py next                   # ready tasks that can be claimed now, best first
    python tools/tasks.py list --section 2A      # also --status, --lane
    python tools/tasks.py show T-005
    python tools/tasks.py claim T-005 --owner "road width session"
    python tools/tasks.py release T-005 --note "why, and what is left"
    python tools/tasks.py set T-005 merged --note "commit, tests, section build"
    python tools/tasks.py new "Title" --lane edge --priority 2
    python tools/tasks.py check                  # every file well formed (also run by the tests)

The register is always the one in the MAIN checkout, whichever worktree this runs in, so a claim is seen by every
session on this PC at once. It writes the task file only; the coordinator commits it.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import date
from pathlib import Path

import yaml

LANES = ("coordination", "road", "edge", "far", "objects", "platform")
WRITE_LANES = LANES[1:]
MAX_WRITERS = 3                       # Chris, 19 Dec 2026: a coordinator and up to three element sessions (two from 17 Dec)
STATUSES = ("ready", "in-progress", "merged", "checked", "validated", "blocked", "dropped")
DONE = ("merged", "checked", "validated")       # a task that depends on one of these can start
NEEDS_NOTE = ("merged", "checked", "validated", "blocked", "dropped")
KEYS = ("id", "title", "lane", "sections", "priority", "status", "depends", "owner", "branch", "needs_chris",
        "validated_by", "updated")
HEADINGS = ("## Objective", "## Start from", "## Acceptance", "## Log")


def main_checkout(here: Path | None = None) -> Path:
    here = here or Path(__file__).resolve().parent
    out = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=here,
                         capture_output=True, text=True, check=True).stdout.strip()
    return Path(out).parent


def read_task(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise ValueError(f"{path.name}: no front matter")
    t = yaml.safe_load(m.group(1))
    t.update(path=path, body=m.group(2))
    t["depends"] = t.get("depends") or []
    t["sections"] = t.get("sections") or []
    return t


def load(folder: Path) -> dict[str, dict]:
    tasks = {}
    for p in sorted(folder.glob("T-*.md")):
        t = read_task(p)
        if t.get("id") in tasks:
            raise ValueError(f"{p.name}: {t['id']} is used twice")
        tasks[t.get("id")] = t
    return tasks


def problems(tasks: dict[str, dict], sections: set[str] | None = None) -> list[str]:
    bad = []
    for tid, t in tasks.items():
        n = t["path"].name
        bad += [f"{n}: '{k}' is missing" for k in KEYS if k not in t]
        if not re.fullmatch(r"T-\d{3}", str(tid)) or not n.startswith(f"{tid}-"):
            bad.append(f"{n}: id {tid} does not match the file name")
        if t.get("lane") not in LANES:
            bad.append(f"{n}: lane {t.get('lane')}")
        if t.get("status") not in STATUSES:
            bad.append(f"{n}: status {t.get('status')}")
        if t.get("priority") not in (1, 2, 3):
            bad.append(f"{n}: priority {t.get('priority')}")
        bad += [f"{n}: depends on unknown {d}" for d in t["depends"] if d not in tasks]
        bad += [f"{n}: unknown section {s}" for s in t["sections"] if sections and s not in sections and s != "all"]
        bad += [f"{n}: no '{h}'" for h in HEADINGS if h not in t["body"]]
        if t.get("status") == "in-progress" and not t.get("owner"):
            bad.append(f"{n}: in progress without an owner")
    return bad


def waiting_for(t: dict, tasks: dict[str, dict]) -> list[str]:
    return [d for d in t["depends"] if d in tasks and tasks[d]["status"] not in DONE]


def claim_refusal(t: dict, tasks: dict[str, dict]) -> str | None:
    """Why this task cannot be claimed now, or None."""
    if t["status"] != "ready":
        return f"{t['id']} is {t['status']}" + (f" (owner: {t['owner']})" if t.get("owner") else "")
    wait = waiting_for(t, tasks)
    if wait:
        return f"{t['id']} waits for {', '.join(wait)}"
    if t["lane"] in WRITE_LANES:
        busy = [o for o in tasks.values() if o["status"] == "in-progress" and o["lane"] in WRITE_LANES]
        same = [o["id"] for o in busy if o["lane"] == t["lane"]]
        if same:
            return f"the {t['lane']} lane is taken by {same[0]}"
        if len(busy) >= MAX_WRITERS:
            return f"{MAX_WRITERS} writing sessions are at work already ({', '.join(o['id'] for o in busy)})"
    return None


def update(path: Path, fields: dict, log: str | None):
    """Rewrite single front-matter lines and add a line to the log; everything else stays as written."""
    text = path.read_text(encoding="utf-8")
    head, body = re.match(r"(---\n.*?\n---\n)(.*)", text, re.S).groups()
    for k, v in {**fields, "updated": date.today().isoformat()}.items():
        v = "" if v is None else str(v)
        if v and re.search(r"[:#\[\]{}\"']", v):
            v = '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
        head, n = re.subn(rf"(?m)^{k}:.*$", lambda _: f"{k}: {v}".rstrip(), head)
        if not n:
            raise ValueError(f"{path.name}: no '{k}' line")
    if log:
        body = body.rstrip("\n") + f"\n- {date.today().isoformat()}: {' '.join(log.split())}\n"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(head + body, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


@contextmanager
def locked(folder: Path, wait_s=10.0):
    """One session at a time changes the register."""
    lock, end = folder / ".lock", time.monotonic() + wait_s
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
            break
        except (FileExistsError, PermissionError):
            if time.monotonic() > end:
                raise SystemExit(f"the register is locked; if no session is writing, delete {lock}")
            time.sleep(0.1)
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)


def order(t):
    return t["priority"], LANES.index(t["lane"]), t["id"]


def line(t, tasks) -> str:
    s = f"  {t['id']}  P{t['priority']}  {t['lane']:<12} {t['title']}"
    if t["sections"] and t["sections"] != ["all"]:
        s += f"  [{', '.join(t['sections'])}]"
    if t.get("owner"):
        s += f"  <{t['owner']}>"
    wait = waiting_for(t, tasks)
    return s + (f"  (after {', '.join(wait)})" if wait else "")


def board(tasks) -> str:
    ts = sorted(tasks.values(), key=order)
    by = lambda *st: [t for t in ts if t["status"] in st]  # noqa: E731
    ready = by("ready")
    groups = [("In progress", by("in-progress")),
              ("Blocked", by("blocked")),
              ("Ready now", [t for t in ready if not waiting_for(t, tasks)]),
              ("Ready, but after another task", [t for t in ready if waiting_for(t, tasks)]),
              ("Merged, not yet checked in a build", by("merged")),
              ("Checked in a build, not yet validated", by("checked"))]
    out = []
    for name, g in groups:
        out += [f"{name} ({len(g)})"] + [line(t, tasks) for t in g] + [""]
    chris = [t for t in ts if t.get("needs_chris") and t["status"] not in ("validated", "dropped")]
    out += [f"Needs Chris ({len(chris)})"] + [f"  {t['id']}  {t['needs_chris']}" for t in chris] + [""]
    recent = sorted(by("validated"), key=lambda t: str(t["updated"]), reverse=True)[:8]
    out += [f"Validated, newest first ({len(by('validated'))})"] + [f"  {t['updated']}  {t['id']}  {t['title']}"
                                                                   for t in recent]
    return "\n".join(out)


def known_sections(root: Path) -> set[str]:
    p = root / "data" / "sections.csv"
    return {r.split(",")[0] for r in p.read_text(encoding="utf-8").splitlines()[1:] if r} if p.exists() else set()


TEMPLATE = """---
id: {id}
title: {title}
lane: {lane}
sections: [{sections}]
priority: {priority}
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by:
updated: {today}
---

## Objective

## Start from

## Acceptance

## Log
"""


def main(argv=None, folder: Path | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("board")
    sub.add_parser("next")
    sub.add_parser("check")
    p = sub.add_parser("list")
    p.add_argument("--status", choices=STATUSES)
    p.add_argument("--lane", choices=LANES)
    p.add_argument("--section")
    sub.add_parser("show").add_argument("id")
    p = sub.add_parser("claim")
    p.add_argument("id")
    p.add_argument("--owner", required=True)
    p.add_argument("--branch", default="")
    p = sub.add_parser("release")
    p.add_argument("id")
    p.add_argument("--note", required=True)
    p = sub.add_parser("set")
    p.add_argument("id")
    p.add_argument("status", choices=[s for s in STATUSES if s != "in-progress"])
    p.add_argument("--note", default="")
    p = sub.add_parser("new")
    p.add_argument("title")
    p.add_argument("--lane", choices=LANES, required=True)
    p.add_argument("--priority", type=int, choices=(1, 2, 3), default=2)
    p.add_argument("--sections", default="all")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    root = main_checkout() if folder is None else folder.parent.parent
    folder = folder or root / "docs" / "tasks"
    if a.cmd in ("claim", "release", "set", "new"):
        with locked(folder):
            return change(a, folder)
    tasks = load(folder)
    if a.cmd == "check":
        bad = problems(tasks, known_sections(root))
        print("\n".join(bad) or f"{len(tasks)} tasks, all well formed")
        return 1 if bad else 0
    if a.cmd == "show":
        print(tasks[a.id]["path"].read_text(encoding="utf-8"))
    elif a.cmd == "next":
        free = [t for t in sorted(tasks.values(), key=order) if claim_refusal(t, tasks) is None]
        print("\n".join(line(t, tasks) for t in free) or "nothing can be claimed now: see the board")
    elif a.cmd == "list":
        for t in sorted(tasks.values(), key=order):
            if ((not a.status or t["status"] == a.status) and (not a.lane or t["lane"] == a.lane)
                    and (not a.section or a.section in t["sections"] or "all" in t["sections"])):
                print(f"{line(t, tasks)}  {t['status']}")
    else:
        print(board(tasks))
    return 0


def change(a, folder: Path) -> int:
    tasks = load(folder)
    if a.cmd == "new":
        tid = f"T-{max([int(k[2:]) for k in tasks] or [0]) + 1:03d}"
        slug = "-".join(re.findall(r"[a-z0-9]+", a.title.lower())[:6])
        path = folder / f"{tid}-{slug}.md"
        path.write_text(TEMPLATE.format(id=tid, title=yaml.safe_dump(a.title, width=1000).splitlines()[0], lane=a.lane,
                                        sections=a.sections, priority=a.priority, today=date.today().isoformat()),
                        encoding="utf-8", newline="\n")
        print(f"{path}: fill in the objective, where to start and the acceptance checks")
        return 0
    t = tasks.get(a.id)
    if t is None:
        raise SystemExit(f"no task {a.id}")
    if a.cmd == "claim":
        why = claim_refusal(t, tasks)
        if why:
            raise SystemExit(f"not claimed: {why}")
        update(t["path"], {"status": "in-progress", "owner": a.owner, "branch": a.branch}, f"claimed by {a.owner}")
    elif a.cmd == "release":
        update(t["path"], {"status": "ready", "owner": None}, f"released: {a.note}")
    else:
        if a.status in NEEDS_NOTE and not a.note:
            raise SystemExit(f"'{a.status}' needs --note: the evidence, or the reason")
        update(t["path"], {"status": a.status, "owner": None}, f"{a.status}. {a.note}".strip())
    print(f"{a.id}: {read_task(t['path'])['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
