import copy
import json
import unittest

from vibeweights import guard12, reason12


class GuardTests(unittest.TestCase):
    @staticmethod
    def linear(a, b, guess):
        return guess == str(int(a) + 3 * int(b))

    def test_learn_review_and_restart(self):
        training, review = [], []

        def confirm(a, b, guess):
            training.append((a, b))
            return self.linear(a, b, guess)

        def check(a, b, guess):
            review.append((a, b))
            return self.linear(a, b, guess)

        result = guard12.teach(None, [], confirm, review=check, seed=3, budget=80)
        self.assertEqual(result['status'], 'accepted')
        self.assertIsInstance(result['trace'], list)
        self.assertIsInstance(result['checks'], list)
        self.assertTrue(training)
        self.assertTrue(review)
        self.assertTrue(all(len(a) == 3 and len(b) <= 3 for a, b in training))
        self.assertTrue(any(max(len(a), len(b)) >= 8 for a, b in review))
        self.assertTrue(set(training).isdisjoint(review))
        restored = json.loads(json.dumps(result))
        for a, b in [('0', '0'), ('99999999', '12345678'), ('100000000', '7')]:
            self.assertEqual(reason12.predict(restored['cell'], a, b), str(int(a) + 3 * int(b)))

    def test_insufficient_budget_preserves_parent(self):
        for parent in (None, {'linear': [0, 1, 1, 1]}):
            original = copy.deepcopy(parent)
            result = guard12.teach(parent, [], self.linear, review=self.linear, budget=0)
            self.assertNotEqual(result['status'], 'accepted')
            self.assertEqual(result['cell'], original)
            self.assertEqual(parent, original)
            json.dumps(result)

    def test_out_of_class_last_three_digits(self):
        parent = {'linear': [0, 1, 1, 1]}
        original = copy.deepcopy(parent)

        def truncated(a, b, guess):
            return guess == str(int(a[-3:]) + int(b[-3:]))

        result = guard12.teach(parent, [], truncated, review=truncated, seed=1, budget=80)
        self.assertNotEqual(result['status'], 'accepted')
        self.assertEqual(result['cell'], original)
        self.assertEqual(parent, original)

    def test_independent_review_can_reject_misleading_experience(self):
        parent = {'linear': [0, 1, 1, 1]}
        original = copy.deepcopy(parent)
        misleading = [((x, y, z), x + y + z) for x, y, z in [(1, 2, 0), (2, 3, 1)]]
        result = guard12.teach(parent, misleading, self.linear,
                               review=lambda a, b, guess: False, budget=80)
        self.assertNotEqual(result['status'], 'accepted')
        self.assertEqual(result['cell'], original)
        self.assertEqual(parent, original)

    def test_invalid_training_judgment_and_interrupt(self):
        with self.assertRaises(ValueError):
            guard12.teach(None, [], lambda *args: 1, review=self.linear, budget=80)
        def stop(*args):
            raise InterruptedError('stop')
        with self.assertRaises(InterruptedError):
            guard12.teach(None, [], stop, review=self.linear, budget=80)

    def test_invalid_review_judgment_and_interrupt(self):
        for judgment, error in ((lambda *args: 1, ValueError),
                                (self._interrupt, InterruptedError)):
            with self.assertRaises(error):
                guard12.teach(None, [], self.linear, review=judgment, budget=80)

    @staticmethod
    def _interrupt(*args):
        raise InterruptedError('stop')


if __name__ == '__main__':
    unittest.main()
