"""PT11I. Coverage requests, deterministic offers and host binding."""
import unittest

from vibeweights.aid11i import VERSION, offer, receive, request, send
from vibeweights.school10 import digest


class AidTests(unittest.TestCase):
    def setUp(self):
        self.pool = [(-.1, 0, -.2, 1), (-.8, .7, -.1, 1), (.4, -.5, -.8, 1)]
        self.args = dict(context="history", round_no=5, sender="mentor",
                         recipient="learner", pool=self.pool, axis=0)

    def test_request_uses_mean_square_and_first_rounded_minimum(self):
        self.assertEqual(request([(-.4, 0, -.01, 1), (.4, -.3, -.01, 1)]), 2)
        self.assertEqual(request([(-.5, 0, 0, 1)]), 1)
        self.assertEqual(request([(-.1000000000001, -.1, -.2, 1)]), 0)
        self.assertEqual(request([(0, 0, 0, 1)]), 0)

    def test_request_strict_threshold_after_rounding(self):
        for value, expected in ((-.7, None), (-.6, None),
                                (-.5999999999999, None), (-.59999, 0)):
            pool = [(value, -.4, -.4, 1), (0, -.5, -.4, 1), (0, -.4, -.5, 1)]
            self.assertEqual(request(pool), expected)

    def test_offer_uses_magnitude_and_first_rounded_maximum(self):
        self.assertEqual([offer(self.pool, i) for i in range(3)], [1, 1, 2])
        self.assertEqual(offer([(-.7, 0, 0, 1), (.7000000000001, -1, 0, 1)], 0), 0)
        self.assertEqual(offer([(0, 0, 0, 1)], 2), 0)

    def test_roles_and_rounds_can_grow(self):
        heads = ("one", "two", "three", "later")
        pool = [(-i/100, 0, 0, 1) for i in range(101)]
        for n in range(1, 1001):
            args = ("run", n, heads[n % 4], heads[(n+1) % 4], pool, 0)
            body, receipt = send(*args)
            self.assertEqual(body, "100")
            self.assertIs(receive(*args, body, receipt), pool[100])

    def test_receipt_binds_even_fields_that_keep_the_index(self):
        body, receipt = send(**self.args)
        self.assertEqual(body, "1")
        self.assertEqual(receipt, digest([VERSION, *self.args.values(), body]))
        for change in (dict(context="revision"), dict(round_no=6), dict(axis=1),
                       dict(sender="other"), dict(recipient="other"),
                       dict(sender="learner", recipient="mentor"),
                       dict(pool=self.pool[::-1]), dict(pool=self.pool[:2]),
                       dict(pool=[(0, 0, 0, 1)] + self.pool[1:])):
            args = self.args | change
            with self.subTest(change=change):
                self.assertEqual(send(**args)[0], body)
                with self.assertRaises(ValueError):
                    receive(**args, body=body, receipt=receipt)
        for bad in (None, "", receipt.encode(), receipt+" "):
            with self.assertRaises(ValueError):
                receive(**self.args, body=body, receipt=bad)

    def test_resealed_alternatives_and_metadata_are_rejected(self):
        for raw in ("0", "2", "3", "-1", "01", " 1", "1\n", "1.0", "1e0",
                    "true", "[1]", "[1,0]", '{"index":1,"label":0}',
                    '{"weights":[1]}', "!", "", 1, True, None):
            stamp = digest([VERSION, *self.args.values(), raw])
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                receive(**self.args, body=raw, receipt=stamp)

    def test_reject_invalid_envelopes(self):
        body, receipt = send(**self.args)
        bad = dict(context=[" ", None, 4], round_no=[0, -1, 1., True],
                   sender=["learner", "", 0], recipient=["mentor", " ", None],
                   axis=[None, -1, 3, 0., False])
        for key, values in bad.items():
            for value in values:
                args = self.args | {key: value}
                with self.subTest(key=key, value=value):
                    with self.assertRaises(ValueError):
                        send(**args)
                    with self.assertRaises(ValueError):
                        receive(**args, body=body, receipt=receipt)

    def test_reject_impossible_duplicate_or_labeled_observations(self):
        bad = [self.pool[0], (.2, .2, .2, 1), (-1.1, 0, 0, 1),
               (0, 0, 0, True), (0, False, 0, 1), (0, 0, 0, 0),
               (float("nan"), 0, 0, 1), (float("-inf"), 0, 0, 1),
               (0, 0, 0, 1, 0), [0, 0, 0, 1], ((0, 0, 0, 1), 0)]
        for pool in [[], None, tuple(self.pool)] + [self.pool+[x] for x in bad]:
            with self.subTest(pool=pool):
                with self.assertRaises(ValueError):
                    request(pool)
                with self.assertRaises(ValueError):
                    offer(pool, 0)


if __name__ == "__main__":
    unittest.main()
