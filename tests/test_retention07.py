"""Integrity checks using a pair of real journal branches."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from trial_retention07 import OMITTED, SUBJECTS, order
from trial_scope06s import LIVE, clone, corpus, laboratory, pair, setup, start
from vibeweights.retention07 import marker, require_marker
from vibeweights.transfer06t import Classroom, Refused, grounding


def test_equal_teaching_amounts_without_omitted_subject():
    reference = sorted(SUBJECTS * 7)
    for style in ("block", "cycle", "mixed"):
        assert sorted(order(style)) == reference and OMITTED not in order(style)
    assert len({tuple(order(s)) for s in ("block", "cycle", "mixed")}) == 3


def test_same_event_number_is_not_a_valid_history(tmp_path):
    tasks = corpus()
    profiles, sensor = setup(tasks, False)
    bank = grounding(tasks)
    a, b = tmp_path / "left.db", tmp_path / "right.db"
    with laboratory(a, profiles, sensor) as pop:
        start(pop, sensor, tasks, 0)
        e = Classroom(pop, sensor, LIVE, bank)
        origin = marker(e)
        clone(pop.db, b)
        e.local(*pair(tasks[0]["local"][0], True), e.version())
        left = marker(e)
    with laboratory(b, profiles, sensor) as pop:
        e = Classroom(pop, sensor, LIVE, bank)
        e.local(*pair(tasks[1]["local"][0], True), e.version())
        right = marker(e)
        require_marker(e, right)
        require_marker(e, origin)
        assert left != right and left.startswith("1.") and right.startswith("1.")
        for invalid in (left, "0.", "00." + "a"*64, 1, None, "1." + "f"*64):
            with pytest.raises(Refused):
                require_marker(e, invalid)
