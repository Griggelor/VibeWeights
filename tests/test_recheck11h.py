"""PT11H local rechecks, including missing and withdrawn evidence."""
import unittest

from vibeweights.recheck11h import assess, resolve, select


class RecheckTests(unittest.TestCase):
    def test_select_uses_prior_disagreement_and_skips_unanswered(self):
        forecasts = [1., .49, .125, .75, .25]
        replies = [None, 0, 1, 0, 1]
        self.assertEqual(select(forecasts, replies), 2)
        self.assertEqual(select(forecasts, resolve(replies, 2, 0)), 3)
        self.assertEqual(select([0, 1], [0, 1]), 0)
        self.assertEqual(select([1], [0]), 0)

    def test_rounding_affects_only_selection(self):
        tiny = 2**-42
        self.assertEqual(select([0., tiny], [0, 0]), 0)
        self.assertEqual(select([0., tiny*4], [0, 0]), 1)
        self.assertEqual(assess([0., tiny], [0, 0]), tiny**2/2)

    def test_missing_information_has_no_score(self):
        for forecasts, replies in (([], []), ((0, .9, 1), (None, None, None))):
            self.assertIsNone(select(forecasts, replies))
            self.assertIsNone(assess(forecasts, replies))
        self.assertEqual(assess([.25, 1., .5], [0, None, 1]), .15625)

    def test_authorized_revision_is_local_and_nonmutating(self):
        replies = [1, None, 0, 1]
        for y in (0, 1, None):
            revised = resolve(replies, 2, y)
            self.assertEqual(revised, [1, None, y, 1])
            self.assertIsNot(revised, replies)
            self.assertEqual(replies, [1, None, 0, 1])
        removed = resolve((1,), 0, None)
        self.assertIsNone(assess([0], removed))
        self.assertIsNone(select([0], removed))
        with self.assertRaises(ValueError):
            resolve(removed, 0, 0)

    def test_no_batch_limit_or_silent_clipping(self):
        n = 100_000
        p = [0.] * n + [1.]
        y = [0] * (n + 1)
        self.assertEqual(select(p, y), n)
        self.assertEqual(assess(p, y), 1/(n + 1))
        self.assertEqual(assess(p, resolve(y, n, 1)), 0.)

    def test_reject_invalid_values_even_at_ignored_positions(self):
        for f in (select, assess):
            for bad in (None, "0", {0: 1}, [], [True], [None], [1.01], [-.1],
                        [float("nan")], [float("inf")], ["0"]):
                with self.subTest(f=f, bad=bad), self.assertRaises(ValueError):
                    f(bad, [None])
            for bad in (None, "0", {0: 1}, [], [True], [1.], [2], [-1], ["0"]):
                with self.subTest(f=f, bad=bad), self.assertRaises(ValueError):
                    f([0], bad)

    def test_reject_unanswered_or_invalid_revisions(self):
        for index in (-1, 1, 2, 0., False, True, None, "0"):
            with self.subTest(index=index), self.assertRaises(ValueError):
                resolve([0, None], index, 1)
        for bad in (True, 1., -1, 2, "1", [], float("nan")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                resolve([0], 0, bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                resolve([0, bad], 0, 1)
