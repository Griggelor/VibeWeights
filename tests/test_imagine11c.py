"""PT11C. Designer sees only current weights and an unlabeled menu."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from vibeweights.school10 import digest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import imagine11c as lab
finally:
    sys.path.pop(0)


class DesignTests(unittest.TestCase):
    def setUp(self):
        self.seed = 1807
        self.model = lab.trial_rates07.initial(self.seed)
        self.model["heads"]["switch"] = [1., 0., 0., 0., 0.]
        self.model["shared"][0] = [1., 0., 0., 0.]
        self.pool = next(lab.core11c.pools(self.seed))

    def test_interpolates_matched_confidences_without_teacher(self):
        # z = tanh(x0). Equal magnitude opposing logits yield the midpoint.
        pool = [(sign*i/16, i/16, float(sign), 1.) for i in range(1,17) for sign in (-1,1)]
        with patch.object(lab, "check", side_effect=AssertionError):
            queries, count = lab.propose(self.model, pool)
        self.assertEqual(count, 8)
        self.assertEqual(queries, [(0., i/16, 0., 1.) for i in range(16, 8, -1)])

    def test_interpolates_logits_instead_of_probabilities(self):
        import math
        pool = [(-1., 0., 0., 1.)] + [(i/62, 1., 1., 1.) for i in range(1,32)]
        batch, count = lab.propose(self.model, pool)
        self.assertEqual(count, 1)
        self.assertAlmostEqual(batch[0][1], math.tanh(1.)/(math.tanh(1.)+math.tanh(.5)))
        self.assertEqual(batch[1:], pool[1:8])

    def test_degenerate_or_one_sided_uses_unsure_candidates(self):
        pool = [(s*i/16, 0., 0., 1.) for i in range(1,17) for s in (-1,1)]
        self.assertEqual(lab.propose(self.model, pool), (pool[:8], 0))
        single = [(i/32, 0., 0., 1.) for i in range(1,33)]
        self.assertEqual(lab.propose(self.model, single[::-1]), (single[:8], 0))
        repeated = [(s*i/16, .5, 0., 1.) for i in range(1,17) for s in (-1,1)]
        batch, count = lab.propose(self.model, repeated)
        self.assertEqual((count, len(set(batch))), (1, 8))

    def test_invalid_signal_label_or_reuse_rejected(self):
        for x in ((0.,0.,0.,1.), (float("nan"),1.,1.,1.), self.pool[1]):
            with self.assertRaises(ValueError):
                lab.propose(self.model, [x] + self.pool[1:])
        for label in (None, True, 2):
            with patch.object(lab, "check", return_value=label), self.assertRaises(ValueError):
                lab.train_generated(self.model, self.seed, set())
        own = lab.propose(self.model, self.pool)[0][0]
        for x in (self.pool[0], own):
            with self.assertRaises(ValueError):
                lab.train_generated(self.model, self.seed, {x})

    def test_only_asked_examples_are_taught(self):
        before = deepcopy(self.model)
        with patch.object(lab, "check", wraps=lab.check) as teacher, \
                patch.object(lab.trial_rates07, "forward", wraps=lab.trial_rates07.forward) as forward:
            states, log = lab.train_generated(self.model, self.seed, set())
        self.assertEqual(teacher.call_count, 192)
        # Every gradient update includes its own forward pass.
        self.assertEqual(forward.call_count, 768+192)
        self.assertEqual(log["queries"], [c.args[1] for c in teacher.call_args_list])
        self.assertEqual(len(set(log["queries"])), 192)
        self.assertEqual(digest(log["queries"]), log["selections"])
        self.assertGreater(log["synthetic"], 0)
        self.assertEqual(set(states), {8, 24})
        self.assertNotEqual(states[8], states[24])
        self.assertEqual((states, log), lab.train_generated(before, self.seed, set()))
        self.assertEqual(before, self.model)
