import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit11n import ARMS, COMPARISONS, AuditError, audit


def fixture():
    rows = []
    for seed in range(1701, 1717):
        phases = {}
        for ai, arm in enumerate(ARMS):
            seq = "01234" * 5 if arm in ("active", "flat", "blind") else "12341" * 5
            if arm in ("linked", "subject", "mixed"):
                seq = "0" * 25
            if arm == "random":
                seq = "12341" * 5
            phases[arm] = []
            for pi in range(4):
                families = []
                for fi in range(5):
                    size = 128 if fi == 4 else 64
                    half = size // 4
                    families.append({"a": [half, half, half, half],
                                     "b": [half, half, half, half], "joint": size // 2})
                phases[arm].append({"n": (pi + 1) * 250, "old": 1024, "restart": True,
                                    "receipt": f"{seed + pi + ai:064x}", "facts": 12,
                                    "choices": seq, "asked": sum(c != "0" for c in seq),
                                    "searched": (pi + 1) * 10, "exam": families,
                                    **({"withdrawal": True} if arm == "active" else {})})
        row_arms = {a: {"phases": phases[a]} for a in ARMS}
        rows.append({"seed": seed, "base": f"{seed:064x}", "parent": f"{seed + 1:064x}",
                     "bag": f"{seed + 2:064x}", "arms": row_arms})
    # Equal family-4 scores mean zero delta and no wins for every comparison.
    comparisons = {key: {"delta": 0, "wins": 0, "passed": False} for key in COMPARISONS}
    return {"protocol": "pt11n-v1", "grade_one": False, "autonomous_release": False,
            "rows": rows, "comparisons": comparisons}


class AuditTests(unittest.TestCase):
    def test_valid_fixture(self):
        self.assertEqual(audit(fixture())["rows"], 16)

    def test_rejects_bad_digest_and_seed(self):
        data = fixture()
        data["rows"][0]["bag"] = "A" * 64
        with self.assertRaises(AuditError):
            audit(data)
        data = fixture()
        data["rows"][1]["seed"] = 1701
        with self.assertRaises(AuditError):
            audit(data)

    def test_rejects_wrong_choice_counts_and_arm_behavior(self):
        data = fixture()
        data["rows"][0]["arms"]["active"]["phases"][0]["asked"] = 0
        with self.assertRaises(AuditError):
            audit(data)
        data = fixture()
        data["rows"][0]["arms"]["random"]["phases"][0]["choices"] = "0" + "1234" * 6
        with self.assertRaises(AuditError):
            audit(data)

    def test_rejects_unbalanced_exam_or_search_mismatch(self):
        data = fixture()
        data["rows"][0]["arms"]["active"]["phases"][0]["exam"][4]["a"][0] -= 1
        with self.assertRaises(AuditError):
            audit(data)
        data = fixture()
        data["rows"][0]["arms"]["blind"]["phases"][2]["searched"] += 1
        with self.assertRaises(AuditError):
            audit(data)

    def test_rejects_wrong_aggregate_and_active_withdrawal(self):
        data = fixture()
        data["comparisons"]["active-linked"]["delta"] = 1
        with self.assertRaises(AuditError):
            audit(data)

    def test_rejects_partial_repeat_or_impossible_joint(self):
        data = fixture()
        data["rows"][0]["arms"]["linked"]["phases"][0]["choices"] = "0" + "1" * 24
        data["rows"][0]["arms"]["linked"]["phases"][0]["asked"] = 24
        with self.assertRaises(AuditError):
            audit(data)
        data = fixture()
        # With 64 correct in both sets of 128, at most 64 overlap.
        data["rows"][0]["arms"]["active"]["phases"][3]["exam"][4]["joint"] = 65
        with self.assertRaises(AuditError):
            audit(data)

    def test_comparison_uses_only_last_phase_family_four(self):
        data = fixture()
        active = data["rows"][0]["arms"]["active"]["phases"]
        linked = data["rows"][0]["arms"]["linked"]["phases"]
        active[0]["exam"][4]["joint"] = 64
        # Only the last phase contributes; this one start is a tie in the target block.
        linked[0]["exam"][4]["joint"] = 32
        audit(data)
        data = fixture()
        del data["rows"][0]["arms"]["active"]["phases"][0]["withdrawal"]
        with self.assertRaises(AuditError):
            audit(data)


if __name__ == "__main__":
    unittest.main()
