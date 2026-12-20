"""tools/tasks.py (the register) and tools/worktree.py (links to the private folders must survive a removal)."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import tasks as tk  # noqa: E402
import worktree as wt  # noqa: E402


def _task(folder, tid, lane="edge", status="ready", depends="", owner="", priority=2):
    p = folder / f"{tid}-x.md"
    p.write_text(f"---\nid: {tid}\ntitle: Task {tid}\nlane: {lane}\nsections: [all]\npriority: {priority}\nstatus: {status}\n"
                 f"depends: [{depends}]\nowner: {owner}\nbranch:\nneeds_chris:\nvalidated_by: a drive\nupdated: 2026-12-17\n"
                 "---\n\n## Objective\n\n## Start from\n\n## Acceptance\n\n## Log\n", encoding="utf-8")
    return p


@pytest.fixture
def reg(tmp_path):
    f = tmp_path / "docs" / "tasks"
    f.mkdir(parents=True)
    return f


def test_the_committed_register_is_well_formed():
    tasks = tk.load(ROOT / "docs" / "tasks")
    assert tasks and tk.problems(tasks, tk.known_sections(ROOT)) == []


def test_claim_marks_the_owner_and_a_second_claim_is_refused(reg):
    p = _task(reg, "T-001")
    tk.main(["claim", "T-001", "--owner", "walls: part 2"], reg)
    t = tk.read_task(p)
    assert (t["status"], t["owner"]) == ("in-progress", "walls: part 2") and "claimed by" in t["body"]
    with pytest.raises(SystemExit, match="in-progress"):
        tk.main(["claim", "T-001", "--owner", "other"], reg)
    assert not (reg / ".lock").exists()


def test_lane_limit_writer_limit_and_dependencies(reg):
    _task(reg, "T-001", "edge", "in-progress", owner="a")
    _task(reg, "T-002", "edge")
    _task(reg, "T-003", "road", depends="T-001")
    _task(reg, "T-004", "objects")
    refuse = lambda i: tk.claim_refusal(tk.load(reg)[i], tk.load(reg))  # noqa: E731
    assert "lane is taken" in refuse("T-002")
    assert "waits for T-001" in refuse("T-003")
    assert refuse("T-004") is None
    _task(reg, "T-005", "platform", "in-progress", owner="b")
    assert refuse("T-004") is None                             # three writing sessions since 19 Dec 2026
    _task(reg, "T-007", "far", "in-progress", owner="c")
    assert "3 writing sessions" in refuse("T-004")
    _task(reg, "T-006", "coordination")
    assert refuse("T-006") is None


def test_validated_needs_evidence(reg):
    p = _task(reg, "T-001", status="checked")
    with pytest.raises(SystemExit, match="evidence"):
        tk.main(["set", "T-001", "validated"], reg)
    tk.main(["set", "T-001", "validated", "--note", "driven 0.37.0"], reg)
    assert tk.read_task(p)["status"] == "validated" and "driven 0.37.0" in p.read_text(encoding="utf-8")


def test_new_task_is_well_formed(reg):
    tk.main(["new", "Kerbs: the villages", "--lane", "edge"], reg)
    tasks = tk.load(reg)
    assert tk.problems(tasks) == [] and tasks["T-001"]["title"] == "Kerbs: the villages"


# ---- worktrees -------------------------------------------------------------------------------------------------------

windows_only = pytest.mark.skipif(sys.platform != "win32", reason="junctions")


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    run = lambda *a: subprocess.run(["git", *a], cwd=r, check=True, capture_output=True)  # noqa: E731
    run("init", "-b", wt.BASE)
    run("config", "user.email", "t@example.com")
    run("config", "user.name", "t")
    (r / ".gitignore").write_text("data/raw/\ndata/drives/\nprivate/\nwork/\n.claude/worktrees/\ndata/road_profile.csv\n")
    (r / "a.txt").write_text("a")
    run("add", ".")
    run("commit", "-m", "x")
    for rel in wt.LINKS:
        (r / rel / "deep").mkdir(parents=True)
        (r / rel / "deep" / "precious.txt").write_text(rel)
    (r / "data" / "road_profile.csv").write_text("heights")
    return r


def _precious(r):
    return all((r / rel / "deep" / "precious.txt").read_text() == rel for rel in wt.LINKS)


@windows_only
def test_worktree_links_the_private_folders_and_removal_leaves_them_whole(repo, capsys):
    w = wt.new(repo, "walls")
    assert all(os.path.isjunction(w / rel) for rel in wt.LINKS)
    assert (w / "private" / "deep" / "precious.txt").read_text() == "private"
    assert (w / "data" / "road_profile.csv").read_text() == "heights"
    wt.remove(repo, "walls", yes=False)
    assert w.exists() and len(wt.links_in(w)) == 4
    wt.remove(repo, "walls", yes=True)
    assert not w.exists() and _precious(repo)
    assert "walls" not in wt.git(repo, "branch")


@windows_only
def test_removal_refuses_unmerged_and_changed_worktrees(repo):
    w = wt.new(repo, "banks")
    (w / "a.txt").write_text("changed")
    with pytest.raises(SystemExit, match="changed tracked"):
        wt.remove(repo, "banks", yes=True)
    wt.git(w, "commit", "-am", "work")
    with pytest.raises(SystemExit, match="not merged"):
        wt.remove(repo, "banks", yes=True)
    assert w.exists() and _precious(repo)


@windows_only
def test_removal_refuses_a_worktree_whose_task_is_claimed(repo):
    w = wt.new(repo, "kerbs")
    reg = repo / "docs" / "tasks"
    reg.mkdir(parents=True)
    _task(reg, "T-001")
    tk.main(["claim", "T-001", "--owner", "kerbs session", "--branch", "kerbs"], reg)
    with pytest.raises(SystemExit, match="in use: T-001"):
        wt.remove(repo, "kerbs", yes=True)
    assert w.exists()


@windows_only
def test_removal_refuses_the_main_checkout_and_plain_folders(repo):
    assert "not directly inside" in wt.refusal(repo, repo)
    (repo / ".claude" / "worktrees" / "left_over").mkdir(parents=True)
    with pytest.raises(SystemExit, match="not a git worktree"):
        wt.remove(repo, "left_over", yes=True)


# ---- sections --------------------------------------------------------------------------------------------------------

def test_sections_cover_the_lap_without_gaps():
    import section_report as sr
    s = sr.sections(ROOT)
    assert s[0]["from"] == 0 and s[-1]["to"] >= 60800 and len({x["id"] for x in s}) == 12
    assert all(a["to"] == b["from"] for a, b in zip(s, s[1:]))
    assert all(x["to"] - x["from"] >= 1200 for x in s)      # shorter section builds crash the terrain code


def test_section_figures_count_only_their_own_stretch():
    import section_report as sr
    cells = [{"station_m": m, "verdict": v} for m, v in ((10, "agree"), (20, "wrong"), (99, "agree"), (100, "wrong"))]
    f = sr.figures({"from": 0, "to": 100}, cells, [{"from_m": 100}], [{"from_m": 5, "status": "use"}], [], [],
                   [{"from_m": 0, "low1_fps": 90}, {"from_m": 50, "low1_fps": 80}])
    assert round(f["agree"], 1) == 66.7 and f["runs"] == 0 and (f["banked"], f["held"]) == (1, 0) and f["fps"] == 80
