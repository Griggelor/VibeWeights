"""Use the versioned measurements, or freshly generated ones in the trial job."""
import json
import os
from pathlib import Path
import unittest

from vibeweights.gate10 import FILES, decision

DEFAULT = Path(__file__).resolve().parents[1]/"docs/evidence/pt10"


class GateTests(unittest.TestCase):
    def setUp(self):
        path = Path(os.environ.get("PT10_RESULTS_DIR",DEFAULT))
        self.data = {f:json.loads((path/(f+".json")).read_text(encoding="utf-8")) for f in FILES}

    def test_scoped_decision_never_activates(self):
        result = decision(self.data)
        self.assertEqual(len(result["checks"]),18)
        self.assertEqual(result["controlled_pilot_eligible"],not result["failed"])
        self.assertFalse(result["autonomous_release"])
        self.assertFalse(result["active"])
        self.assertGreater(result["common_error_mistakes"],0)

    def test_missing_coverage_is_rejected(self):
        for key in FILES:
            with self.assertRaises(ValueError):
                decision({k:v for k,v in self.data.items() if k!=key})
        self.data["remedy10"]["seeds"][1] = 211
        with self.assertRaises(ValueError):
            decision(self.data)

    def test_threshold_uses_both_prerequisites_and_answers(self):
        # A high final score cannot mask a low number of correct triples.
        report = self.data["remedy10"]
        phase = "spaced96_fresh"
        row = report["totals"]["remedy"]["sequence"][phase]
        grouped = report["together_by_seed"]["remedy"][phase]
        for target, passed in ((3481,False),(3482,True)):
            change = row["together"]-target
            for i in range(len(grouped)):
                if not change:
                    break
                reduction = min(change,grouped[i]) if change>0 else max(change,grouped[i]-512)
                grouped[i] -= reduction
                change -= reduction
            row.update(together=target,masked=row["final"]-target)
            self.assertEqual(decision(self.data)["checks"]["sequence_spaced96_fresh"],passed)

    def test_unreconciled_transitions_are_rejected(self):
        self.data["remedy10"]["changes"]["remedy"]["sequence"]["spaced24"]["omitted_lost"] += 1
        with self.assertRaisesRegex(ValueError,"transitions"):
            decision(self.data)

    def test_missing_closed_world_control_blocks_readiness(self):
        self.data["mechanism10"]["stress"]["invalid_sources"]["stale"]["rejected"] -= 1
        self.assertIn("trusted_structure",decision(self.data)["failed"])

    def test_stale_repair_and_open_admission_block_readiness(self):
        self.data["repair10"]["runs"][3]["original_unchanged"] = False
        self.data["guard10"]["summary"]["expanded_3"]["unseen_53"]["open_admitted"] = 1
        r = decision(self.data)
        self.assertFalse(r["controlled_pilot_eligible"])
        self.assertTrue({"repair","open_guard"} <= set(r["failed"]))

    def test_one_unjustified_answer_after_withdrawal_blocks_progression(self):
        row = self.data["readiness10"]["conditions"]["withdrawn"]
        row["abstain"] -= 1
        row["incorrect"] += 1
        self.assertIn("language",decision(self.data)["failed"])

    def test_nonintegral_and_inconsistent_counts(self):
        row = self.data["remedy10"]["totals"]["remedy"]["joint"]["after"]
        for bad in (True, -1, 23.0, 4097, 0):
            row["final"] = bad
            with self.assertRaises(ValueError):
                decision(self.data)
