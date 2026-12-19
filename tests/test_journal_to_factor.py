import sys
from pathlib import Path
import json
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from journal_to_factor import exercise


def test_cross_process_propagation(tmp_path):
    out = tmp_path / "synthetic"
    report = exercise(out)
    assert report["cold_exact"] and report["current_count"] == 42
    states = json.loads((out / "cold-input.json").read_bytes())["states"]["11"]
    stages = report["stages"]
    assert stages["parent"]["abstain"] == 64
    for name in ("learned", "corrected", "withdrawn"):
        assert stages[name]["new"] == 16
        assert stages[name]["other"] == 56 and stages[name]["focus"] == 8
    assert stages["without_propagation"]["focus"] == 0
    assert states["without_propagation"] == states["corrected"]
    assert report["predictions"]["corrected"] == report["predictions"]["without_propagation"]
    for phase in ("corrected", "withdrawn"):
        assert [k for k, v in states[phase]["weights"].items()
                if v != states["learned"]["weights"][k]] == ["avero"]
