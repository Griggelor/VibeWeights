from collections import Counter
import importlib
from pathlib import Path
import pytest


def test_replay_budget_and_order(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "scripts"))
    trial = importlib.import_module("trial_classroom07")
    a = trial.schedule("block", 4, 8)
    b = trial.schedule("cycle", 4, 8)
    assert a != b and Counter(a) == Counter(b)
    for i in range(3):
        assert [n for s, n in b if s == i] == list(range(4, 8))
    with pytest.raises(ValueError):
        trial.schedule("unknown", 4, 8)
