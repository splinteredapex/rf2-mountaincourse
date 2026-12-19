"""tools/film_check.previous: the like-for-like and regression lines find the previous build when it was checked in
another worktree, skip a previous tag whose accuracy.csv is gone, and take --prev (15 Dec 2026)."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import film_check  # noqa: E402


def _check(root, tag, date, with_acc=True):
    root.mkdir(parents=True, exist_ok=True)
    (root / tag).mkdir(exist_ok=True)
    if with_acc:
        (root / tag / "accuracy.csv").write_text("station_m,side,verdict\n0,L,agree\n", encoding="utf-8")
    h = root / "history.csv"
    rows = list(csv.DictReader(open(h, encoding="utf-8"))) if h.exists() else []
    rows.append({"date": date, "tag": tag, "build": "build/lap"})
    with open(h, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["date", "tag", "build"])
        w.writeheader()
        w.writerows(rows)


def test_fresh_worktree_finds_the_main_checkouts_previous_build(tmp_path):
    here, main = tmp_path / "wt/out/film_check", tmp_path / "main/out/film_check"
    _check(main, "v0.35.0", "2026-12-15 08:00")
    _check(main, "v0.35.1", "2026-12-15 12:00")
    tag, folder = film_check.previous("v0.36.0", [here, main])
    assert tag == "v0.35.1" and folder == main / "v0.35.1"


def test_a_previous_tag_without_accuracy_is_skipped(tmp_path, capsys):
    here, main = tmp_path / "wt", tmp_path / "main"
    _check(main, "v0.35.0", "2026-12-15 08:00")
    _check(main, "v0.35.1", "2026-12-15 12:00", with_acc=False)
    tag, _ = film_check.previous("v0.36.0", [here, main])
    assert tag == "v0.35.0"
    assert "v0.35.1 skipped" in capsys.readouterr().out


def test_a_build_checked_in_another_worktree_is_found_by_prev(tmp_path):
    here, main, other = tmp_path / "wt", tmp_path / "main", tmp_path / "other"
    _check(main, "v0.35.0", "2026-12-15 08:00")
    _check(other, "v0.35.2-staging", "2026-12-15 20:00")
    # other agents' histories do not pick the default
    assert film_check.previous("v0.36.0", [here, main, other])[0] == "v0.35.0"
    tag, folder = film_check.previous("v0.36.0", [here, main, other], prev="v0.35.2-staging")
    assert tag == "v0.35.2-staging" and folder == other / "v0.35.2-staging"
    tag, folder = film_check.previous("v0.36.0", [here, main], prev=str(other / "v0.35.2-staging"))
    assert tag == "v0.35.2-staging"


def test_nothing_to_compare_says_so(tmp_path, capsys):
    assert film_check.previous("v0.36.0", [tmp_path / "a", tmp_path / "b"]) == (None, None)
    assert "--prev" in capsys.readouterr().out
    assert film_check.previous("v0.36.0", [tmp_path / "a", tmp_path / "b"], prev="v9") == (None, None)


def test_a_failed_accuracy_run_writes_no_history_row(tmp_path, monkeypatch):
    import subprocess

    import pytest
    monkeypatch.setattr(film_check, "ROOT", tmp_path)
    monkeypatch.setattr(film_check.subprocess, "run",
                        lambda *a, **k: subprocess.CompletedProcess(a, 1, "", "Traceback: boom\n"))
    out = tmp_path / "out/film_check/v0.36.0"
    out.mkdir(parents=True)
    with pytest.raises(SystemExit):
        film_check.accuracy(tmp_path / "build/lap", "v0.36.0", out)
    assert not (tmp_path / "out/film_check/history.csv").exists()
    assert "boom" in (out / "accuracy.txt").read_text(encoding="utf-8")
