"""PT11I. Ordered, local proposals using only previously observed building blocks."""
from copy import deepcopy
from random import Random
from unittest import TestCase

from vibeweights.compose11i import propose


class CompositionTests(TestCase):
    def test_requires_an_observed_suffix_and_a_funded_extension(self):
        names = ("x", "y")
        rng = Random(42)
        state = rng.getstate()
        for history, budget in (([], 3), ([{}, {}], 3), ([{("x", "y"): 1.}], 3),
                                ([{("x",): .5}], 1)):
            for mode in (None, rng):
                self.assertIsNone(propose(names, history, budget, mode))
        self.assertEqual(rng.getstate(), state)
        self.assertEqual(propose(names, [{("x",): -.9}], 2), ("x", "x"))

    def test_prefix_order_then_primitive_order_after_rounding(self):
        names = ("A", "B")
        observations = [{("B",): 0., ("A",): 1.e-13}]
        self.assertEqual(propose(names, observations, 2), ("B", "A"))
        observations[0][("A",)] = 1.e-9
        self.assertEqual(propose(names, observations, 2), ("A", "A"))

    def test_exploration_counts_exact_retrials_and_allows_repeats(self):
        names = ("A", "B")
        tested = {("A", "A"): -1.}
        # A has a .19/3 advantage. Halving it gives more than .025
        # (one retry discount) and less than .05 - .05/3 (two).
        history = [{("A",): .19, ("B",): 0.}, tested]
        self.assertEqual(propose(names, history, 2), ("A", "A"))
        history.extend([{}, tested])
        self.assertEqual(propose(names, history, 2), ("A", "B"))

    def test_regularized_gain_uses_all_completed_rounds(self):
        names = ("A", "B")
        history = [{("B",): .6, ("A",): .8}] + [{} for _ in range(500)]
        # B's .6/3 trails .8/3, then 1.2/4 beats .8/3.
        self.assertEqual(propose(names, history, 2), ("A", "A"))
        history.append({("B",): .6})
        self.assertEqual(propose(names, history, 2), ("B", "B"))

    def test_program_can_keep_growing_and_use_a_new_primitive(self):
        prefix = ("L",)
        history = [{prefix: .0}]
        for length in range(2, 66):
            prefix = propose(("L",), history, length)
            self.assertEqual(prefix, ("L",)*length)
            history.append({prefix: length/100.})
        names = ("L", "new step")
        self.assertEqual(propose(names, history, 66), prefix + ("L",))
        history.append({("new step",): .4})
        self.assertEqual(propose(names, history, 66), prefix + ("new step",))
        self.assertEqual(propose(names, history, 2), ("new step", "new step"))

    def test_random_control_samples_same_ordered_pairs_without_mutation(self):
        names = ("A", "unused", "B")
        history = [{("B",): .2, ("A",): .1}, {}, {("A", "B"): .9}, {("B",): .5}]
        saved = deepcopy(history)
        pairs = [("B", "A"), ("B", "B"), ("A", "A"), ("A", "B"),
                 ("A", "B", "A"), ("A", "B", "B")]
        expected, actual = Random(11), Random(11)
        for _ in range(64):
            self.assertEqual(propose(names, history, 3, actual), expected.choice(pairs))
        self.assertEqual(propose(names, history, 3), ("A", "B", "B"))
        self.assertEqual(history, saved)

    def test_external_lesson_may_fund_many_proposals(self):
        observations = {("A",)*n: n/100. for n in range(1, 101)}
        self.assertEqual(propose(("A",), [observations], 101), ("A",)*101)

    def test_invalid_inputs_even_when_no_program_could_be_funded(self):
        for names in (["A"], ("A", "A"), (" ",), ("A", 2)):
            with self.subTest(names=names), self.assertRaises(ValueError):
                propose(names, [], 2)
        for budget in (False, 0, -1, 1.5, None):
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                propose(("A",), [], budget)
        bad = [None, (), [[]], [{(): .5}], [{"A": .5}], [{("A", "B"): .5}]]
        bad.extend([{("A",): gain}] for gain in
                   (None, True, ".1", 1.1, -1.1, float("nan"), float("inf")))
        for history in bad:
            with self.subTest(history=history), self.assertRaises(ValueError):
                propose(("A",), history, 1)
        with self.assertRaises(ValueError):
            propose(("A",), [], 1, object())
