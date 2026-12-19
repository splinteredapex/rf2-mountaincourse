"""Make and safely remove the worktrees that element sessions work in (.claude/worktrees/<name>).

    python tools/worktree.py list
    python tools/worktree.py new road-width           # branch road-width from grip-and-events, private folders linked
    python tools/worktree.py remove road-width        # says what it would do
    python tools/worktree.py remove road-width --yes  # does it

`data/raw`, `data/drives`, `private` and `work` are not in git, so a worktree reaches them through junctions to the
main checkout. Deleting a worktree THROUGH a junction wipes the real folder. `remove` therefore refuses unless the
branch is merged, no claimed task uses it and nothing tracked is changed, takes the junctions off first, looks for any that are left, and
counts the files in the real folders before and after (CLAUDE.md "Housekeeping").
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tasks import load, main_checkout  # noqa: E402

LINKS = ("data/raw", "data/drives", "private", "work")
COPIES = ("data/road_profile.csv",)         # private heights: without them the build falls back to the 30 m elevation
BASE = "grip-and-events"


def git(cwd: Path, *args, check=True) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode:
        raise SystemExit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def is_link(p) -> bool:
    return os.path.islink(p) or os.path.isjunction(p)


def links_in(top: Path) -> list[Path]:
    """Every junction or symlink below top; never walks through one."""
    found, stack = [], [str(top)]
    while stack:
        with os.scandir(stack.pop()) as it:
            for e in it:
                if is_link(e.path):
                    found.append(Path(e.path))
                elif e.is_dir(follow_symlinks=False):
                    stack.append(e.path)
    return found


def count_files(top: Path) -> int:
    return sum(len(files) for _, _, files in os.walk(top))


def new(root: Path, name: str, base: str = BASE) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
        raise SystemExit(f"not a usable name: {name}")
    wt = root / ".claude" / "worktrees" / name
    if wt.exists():
        raise SystemExit(f"{wt} exists already")
    git(root, "worktree", "add", str(wt), "-b", name, base)
    import _winapi
    for rel in LINKS:
        src, dst = root / rel, wt / rel
        if src.is_dir() and not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            _winapi.CreateJunction(str(src), str(dst))
    for rel in COPIES:
        if (root / rel).exists():
            shutil.copy2(root / rel, wt / rel)
    return wt


def refusal(root: Path, wt: Path, base: str = BASE) -> str | None:
    """Why this worktree must not be removed, or None."""
    home = (root / ".claude" / "worktrees").resolve()
    if wt.resolve().parent != home:
        return f"{wt} is not directly inside {home}"
    if not (wt / ".git").is_file():
        return f"{wt.name} is not a git worktree: a leftover folder, ask Chris on a card first"
    branch = git(wt, "branch", "--show-current")
    for t in load(root / "docs" / "tasks").values():        # a new worktree without commits also looks merged and clean
        if t["status"] == "in-progress" and branch and t.get("branch") == branch:
            return f"{wt.name} is in use: {t['id']} ({t['owner']})"
    dirty = git(wt, "status", "--porcelain", "--untracked-files=no")
    if dirty:
        return f"{wt.name} has {len(dirty.splitlines())} changed tracked file(s)"
    head = git(wt, "rev-parse", "HEAD")
    if subprocess.run(["git", "merge-base", "--is-ancestor", head, base], cwd=root).returncode:
        return f"{wt.name} is not merged into {base}"
    return None


def remove(root: Path, name: str, yes: bool, base: str = BASE) -> int:
    wt = root / ".claude" / "worktrees" / name
    if not wt.is_dir():
        raise SystemExit(f"no worktree {name}")
    why = refusal(root, wt, base)
    if why:
        raise SystemExit(f"not removed: {why}")
    links = links_in(wt)
    extra = [n for n in git(wt, "status", "--porcelain").splitlines() if n.startswith("??")]
    print(f"{name}: merged and clean; {len(links)} junction(s) to take off; {len(extra)} untracked item(s) would go"
          + "".join(f"\n  {n}" for n in extra[:20]))
    for rel in ("build/lap", "out"):
        if (wt / rel).is_dir():
            print(f"  it holds {rel}: {count_files(wt / rel):,} files, not in git")
    if not yes:
        print("nothing done: add --yes to remove it")
        return 0
    real = {rel: root / rel for rel in LINKS if (root / rel).is_dir()}
    before = {rel: count_files(p) for rel, p in real.items()}
    for p in links:
        os.rmdir(p) if os.path.isjunction(p) else os.unlink(p)      # takes off the link, never what it points to
    left = links_in(wt)
    if left:
        raise SystemExit(f"stopped, a link is still there: {left[0]}")
    if {rel: count_files(p) for rel, p in real.items()} != before:
        raise SystemExit("STOPPED: the file count of a private folder changed while unlinking. Nothing else was deleted")
    branch = git(wt, "branch", "--show-current")
    git(root, "worktree", "remove", "--force", str(wt))
    after = {rel: count_files(p) for rel, p in real.items()}
    if any(after[rel] < before[rel] for rel in before):
        raise SystemExit(f"A PRIVATE FOLDER LOST FILES: before {before}, after {after}. Tell Chris at once")
    if branch and branch != base:
        git(root, "branch", "-d", branch, check=False)
    print(f"removed; private folders unchanged ({sum(after.values()):,} files)")
    return 0


def show(root: Path, base: str = BASE):
    home = root / ".claude" / "worktrees"
    for wt in sorted(p for p in home.iterdir() if p.is_dir()) if home.is_dir() else []:
        why = refusal(root, wt, base)
        print(f"{wt.name:<28} {'keep: ' + why if why else 'merged and clean'}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p = sub.add_parser("new")
    p.add_argument("name")
    p.add_argument("--base", default=BASE)
    p = sub.add_parser("remove")
    p.add_argument("name")
    p.add_argument("--yes", action="store_true")
    a = ap.parse_args(argv)
    root = main_checkout()
    if a.cmd == "new":
        print(f"{new(root, a.name, a.base)} on branch {a.name}")
    elif a.cmd == "remove":
        return remove(root, a.name, a.yes)
    else:
        show(root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
