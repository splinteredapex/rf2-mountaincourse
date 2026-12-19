"""T-030: one list of every switch in config/, read with its comment."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import switches as sw  # noqa: E402

TEXT = """
scenery:                       # automatic layer
  # milntown_entrance (T-047): the estate board.
  #   false = 0.40.4 (nothing at the corner).
  milntown_entrance: true
  count: 3

  # Hedges round 4: bushes with their own form. false = 0.40.1.
  hedges_r4:
    enabled: true
    edge_keep: false           # false = leaves over the edge line
    depth_m: 0.4
landmarks:
  - name: The Swan, canopy
    type: outline
    omit: true
  - type: board
    enabled: false
"""


def test_each_switch_has_its_path_value_and_comment():
    got = {p: (v, c) for p, v, c, _ in sw.switches(TEXT)}
    assert got["scenery.milntown_entrance"] == (True, "milntown_entrance (T-047): the estate board. false = 0.40.4 (nothing at the corner).")
    assert got["scenery.hedges_r4.enabled"] == (True, "Hedges round 4: bushes with their own form. false = 0.40.1."), \
        "a switch with no comment of its own takes its block's"
    assert got["scenery.hedges_r4.edge_keep"] == (False, "false = leaves over the edge line")
    assert got["landmarks.[The Swan, canopy].omit"][0] is True and got["landmarks.[].enabled"][0] is False
    assert len(got) == 5, "numbers and names are not switches"


def test_every_config_file_is_read_and_the_new_switches_carry_a_comment():
    """CLAUDE.md "Switches": each new feature has its own switch with a comment saying what false restores."""
    found = {}
    for path in sw.files():
        with open(path, encoding="utf-8", errors="ignore") as fh:
            for p, v, c, n in sw.switches(fh.read()):
                found[(os.path.basename(path), p)] = c
    assert len(found) > 300
    for key in ("milntown_entrance", "st_ninians_r2", "dropped_road_keep_clear", "garden_walls_stop_at_mouths"):
        words = found[("course.yaml", "scenery." + key)]
        assert "false" in words.lower(), f"{key}: the comment does not say what false restores"
