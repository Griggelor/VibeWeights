"""Integration checks against the real persistent Application journal."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pt02_journal import snapshots


def test_scoped_revisions_and_independent_runs():
    worlds = ("dorin", "pelan")
    rules = {"dorin": "Dorin: sun is wool.", "pelan": "Pelan: sun is linen."}
    expected = {
        "initial": {"dorin": rules["dorin"], "pelan": rules["pelan"], "foreign": None},
        "corrected": {"dorin": "Dorin: sun is silk.", "pelan": rules["pelan"], "foreign": None},
        "withdrawn": {"dorin": None, "pelan": rules["pelan"], "foreign": None},
    }
    assert snapshots("scarf", worlds, rules, "Dorin: sun is silk.", "foreign") == expected
    assert snapshots("scarf", worlds, rules, "Dorin: sun is silk.", "foreign") == expected


def test_arbitrary_input_values_and_world_order():
    worlds = ("rensa", "votin")
    rules = {"rensa": "leaf → oil", "votin": "leaf → gas"}
    result = snapshots("lamp", worlds, rules, "leaf → electricity", "elsewhere")
    assert result == {
        "initial": {"rensa": "leaf → oil", "votin": "leaf → gas", "elsewhere": None},
        "corrected": {"rensa": "leaf → electricity", "votin": "leaf → gas", "elsewhere": None},
        "withdrawn": {"rensa": None, "votin": "leaf → gas", "elsewhere": None},
    }
