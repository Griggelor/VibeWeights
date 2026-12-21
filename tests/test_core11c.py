"""Small development fixtures. No PT11A/B or PT11C test seeds are used."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import core11c as lab
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class CoreProtection(unittest.TestCase):
    def setUp(self):
        self.seed = 7191
        self.model = initial(self.seed)
        self.model["heads"]["switch"] = [.12, -.46, .71, -.28, .04]
        self.reserved = {(1., .5, .25, 1.)}

    def test_matched_budget_and_frozen_parameters(self):
        before = deepcopy(self.model)
        choices = set()
        for rate in lab.RATES:
            with self.subTest(rate=rate):
                states, log = lab.train(self.model, self.seed, rate, "random", self.reserved)
                self.assertEqual(self.model, before)
                self.assertEqual(set(states), {8, 24})
                self.assertEqual(log["cost"], {"forwards":768, "updates":192})
                choices.add(log["selections"])
                for n, m in states.items():
                    self.assertEqual(m["shared"] == before["shared"], rate == 0.)
                    self.assertGreater(log["drift"][str(n)]["switch"], 0.)
                    for k in before["heads"].keys()-{"switch"}:
                        self.assertEqual(m["heads"][k], before["heads"][k])
                self.assertIsNot(states[8]["heads"]["switch"], states[24]["heads"]["switch"])
        self.assertEqual(choices, {lab.digest([list(range(8))]*24)})
        self.assertEqual(self.reserved, {(1., .5, .25, 1.)})

    def test_invalid_budget_or_hidden_collision(self):
        reserved = {list(lab.pools(self.seed))[-1][-1]}
        with patch.object(lab, "choose") as choose:
            with self.assertRaises(ValueError):
                lab.train(self.model, self.seed, 1., "random", reserved)
            choose.assert_not_called()
        for rate in (True, -.01, .02, float("nan")):
            with self.assertRaises(ValueError):
                lab.train(self.model, self.seed, rate, "uncertain", self.reserved)
        for indices in ([1]*8, list(range(1,9))[::-1], [False]+list(range(1,8)), list(range(25,33))):
            with patch.object(lab, "choose", return_value=indices), self.assertRaises(ValueError):
                lab.train(self.model, self.seed, .1, "random", self.reserved)

    def test_restart_binds_inputs_strategy_and_round(self):
        def course(mode="diverse", seed=self.seed):
            return lab._Course(self.model, seed, .1, mode, self.reserved)
        session = course()
        saved = session.run()
        self.assertEqual(session.run(resume=saved[8]), saved)
        payload, stamp = saved[8]
        for other, snapshot in ((course("uncertain"), saved[8]),
                                (course(seed=self.seed+1), saved[8]),
                                (session, (payload+" ", stamp)), (session, saved[24])):
            with self.assertRaises(ValueError):
                other.run(resume=snapshot)

    def test_repair_reselects_and_reaches_independent_reference(self):
        before = deepcopy(self.model)
        result = lab.repair(self.model, self.seed, self.reserved)
        self.assertEqual(result["saved"]+result["replayed"], 24)
        self.assertGreater(result["changed_rounds"], 0)
        self.assertTrue(result["exact_retrain"] and result["exact_withdrawal"])
        _, reference = lab.train(self.model, self.seed, .1, "uncertain", self.reserved)
        self.assertEqual(result["receipt"], reference["receipt"])
        self.assertEqual(len({result[k] for k in ("receipt","bad_receipt","withdrawn_receipt")}), 3)
        self.assertEqual(self.model, before)

    def test_contaminating_selector_or_update_rejected(self):
        def unsafe(view, pool, mode):
            view["heads"]["switch"][0] += 1
            return list(range(8))

        def leak(model, *args):
            model["heads"]["omitted"][0] += 1

        original = deepcopy(self.model)
        for name, func in (("choose",unsafe), ("step",leak)):
            with patch.object(lab, name, func), self.assertRaises(ValueError):
                lab.train(self.model, self.seed, .1, "diverse", self.reserved)
        self.assertEqual(original, self.model)
