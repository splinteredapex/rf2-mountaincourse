"""Every true/false switch in config/, with its value and its comment (T-030, 19 Dec 2026).

    python tools/switches.py                       # all of them, file by file
    python tools/switches.py --off                 # only those set false
    python tools/switches.py --since 51176c5       # those added or changed since a commit (a build's commit: docs/changelog.md)
    python tools/switches.py --grep hedge          # path or comment contains the word
    python tools/switches.py --md > switches.md    # a Markdown table (not kept in git: print it when needed)

Why: every realism feature ships on behind its own switch with a comment saying what `false` restores (CLAUDE.md
"Switches"), and by 19 Dec there were about 500 of them in five files with no single list. After a drive Chris is asked
which defaults to reverse; `--since <commit of the build he drove before>` is that list.

Read from the text, not through a YAML loader, so the comments come with it: a switch is a line `key: true|false`; its
comment is the run of `#` lines straight above it (and anything after the value on its own line); its path is the keys
it is indented under. Nothing here is kept by hand.
"""
import argparse
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
KEY = re.compile(r"^(\s*)(?:- )?([A-Za-z_][\w\-]*):\s*(.*?)\s*$")
BOOL = re.compile(r"^(true|false)\s*(?:#\s*(.*))?$", re.I)


def switches(text):
    """[(path, value, comment, line number)] of every `key: true|false` in a YAML text. A switch with no comment of
    its own (`enabled:` under a block) takes the comment above its block; an entry of a list is named by its `name:`."""
    out, stack, note = [], [], []          # stack: (indent, key, the comment above it); note: the lines straight above
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        s = line.strip()
        if not s:
            note = []
            continue
        if s.startswith("#"):
            note.append(s.lstrip("#").strip())
            continue
        m = KEY.match(line)
        if not m:
            note = []
            continue
        dash = line.lstrip().startswith("- ")
        indent = len(m.group(1))
        key, val = m.group(2), m.group(3)
        words = " ".join(x for x in note if x)
        while stack and stack[-1][0] >= indent:
            stack.pop()
        if dash:                           # a list entry: its keys hang under a part named after it
            label = val.split(" #")[0].strip("'\" ") if key == "name" else ""
            stack.append((indent, f"[{label[:40]}]", words))
            indent, words = indent + 2, ""
        b = BOOL.match(val)
        if b:
            if b.group(2):
                words = (words + " " + b.group(2)).strip()
            if not words and stack:
                words = stack[-1][2]
            out.append((".".join([k for _, k, _ in stack] + [key]), b.group(1).lower() == "true", words, n))
        elif not val or val.startswith("#"):
            stack.append((indent, key, words))
        note = []
    return out


def files():
    return sorted(glob.glob(os.path.join(ROOT, "config", "*.yaml")))


def at_commit(ref, rel):
    try:
        return subprocess.run(["git", "-C", ROOT, "show", f"{ref}:{rel}"], capture_output=True, text=True,
                              encoding="utf-8", errors="ignore", check=True).stdout
    except (subprocess.CalledProcessError, OSError):
        return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--off", action="store_true", help="only switches set false")
    ap.add_argument("--since", help="only switches added or changed since this commit")
    ap.add_argument("--grep", help="only switches whose path or comment contains this (case ignored)")
    ap.add_argument("--md", action="store_true", help="a Markdown table")
    ap.add_argument("--width", type=int, default=150, help="characters of comment to print (0 = all)")
    a = ap.parse_args()
    total = shown = 0
    if a.md:
        print("| File | Switch | Value | Comment |\n| --- | --- | --- | --- |")
    for path in files():
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        with open(path, encoding="utf-8", errors="ignore") as fh:
            rows = switches(fh.read())
        total += len(rows)
        if a.since:
            before = {p: v for p, v, _, _ in switches(at_commit(a.since, rel))}
            rows = [r + (("new" if r[0] not in before else f"was {str(before[r[0]]).lower()}"),)
                    for r in rows if before.get(r[0]) != r[1]]
        else:
            rows = [r + ("",) for r in rows]
        if a.off:
            rows = [r for r in rows if not r[1]]
        if a.grep:
            g = a.grep.lower()
            rows = [r for r in rows if g in r[0].lower() or g in r[2].lower()]
        if not rows:
            continue
        shown += len(rows)
        if not a.md:
            print(f"\n{rel}: {len(rows)}")
        for p, v, words, n, how in rows:
            if a.width and len(words) > a.width:
                words = words[:a.width - 1].rstrip() + "…"
            val = str(v).lower() + (f" ({how})" if how else "")
            if a.md:
                print(f"| {rel}:{n} | `{p}` | {val} | {words.replace('|', '/')} |")
            else:
                print(f"  {p:58s} {val:18s} {words}")
    print(f"\n{shown} shown of {total} switches in {len(files())} files", file=sys.stderr if a.md else sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
