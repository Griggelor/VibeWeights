import unittest

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit11m import ACTIONS, ARMS, AuditError, audit, expected_choice


def fixture():
    rows = []
    for seed in range(1601, 1617):
        blocks = {}
        for arm in ARMS:
            history = []
            entries = []
            for i in range(8):
                first = {a: 0.1 + (ACTIONS.index(a) % 3) * .01 for a in ACTIONS} if arm not in ("linear", "blind") else {}
                later = {a: 0.08 + (ACTIONS.index(a) % 2) * .01 for a in ACTIONS} if arm not in ("linear", "blind") else {}
                if arm == "fixed":
                    choice = "a1"
                elif arm == "long":
                    choice = expected_choice(history, "later")
                elif arm == "short":
                    choice = expected_choice(history, "first")
                else:
                    choice = blocks["long"][i]["choice"]
                entry = {"choice": choice, "first": first, "later": later}
                entries.append(entry)
                history.append(entry)
            blocks[arm] = entries
        row_arms = {arm: {"blocks": blocks[arm], "exam": {"a": 110, "b": 110, "joint": 100, "exact": 128, "unknown": True}} for arm in ARMS}
        rows.append({"seed": seed, "base": f"{seed:064x}", "old": 1024, "withdrawals": [True, True], "restart": True, "arms": row_arms})
    comparisons = {arm: {"delta": 0, "wins": 0, "passed": False} for arm in ARMS if arm != "long"}
    return {"autonomous_release": False, "grade_one": False, "protocol": "pt11m-v1", "rows": rows, "comparisons": comparisons}


class AuditTests(unittest.TestCase):
    def test_valid_fixture(self):
        result = audit(fixture())
        self.assertEqual(result["rows"], 16)

    def test_rejects_future_data_in_choice(self):
        data = fixture()
        data["rows"][0]["arms"]["long"]["blocks"][0]["choice"] = "skip2"
        with self.assertRaises(AuditError):
            audit(data)

    def test_rejects_incorrect_aggregate(self):
        data = fixture()
        data["comparisons"]["short"]["delta"] = 1
        with self.assertRaises(AuditError):
            audit(data)

    def test_rejects_nonfinite_or_out_of_range_loss(self):
        data = fixture()
        data["rows"][0]["arms"]["short"]["blocks"][0]["first"]["a1"] = float("nan")
        with self.assertRaises(AuditError):
            audit(data)
        data = fixture()
        data["rows"][0]["arms"]["short"]["blocks"][0]["first"]["a1"] = 2
        with self.assertRaises(AuditError):
            audit(data)


if __name__ == "__main__":
    unittest.main()
