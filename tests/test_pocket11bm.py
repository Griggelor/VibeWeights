"""Portable interface tests without donor files or user data."""
from hashlib import sha256
import unittest
from unittest.mock import Mock, patch

import numpy as np

from vibeweights import pocket11bm as api
from vibeweights.sensor11bm import assimilate, unpack


def synthetic(n):
    return assimilate([np.zeros((n, 1)), np.zeros(1), np.zeros((1, 10)), np.arange(10)])


class PocketTest(unittest.TestCase):
    def setUp(self):
        self.compact = Mock(names=tuple(map(str, range(50))), conventions={"40": "angles"})
        self.pocket = api.Pocket({"digits": unpack(synthetic(196)),
                                  "speech": unpack(synthetic(480))}, self.compact)

    def test_route_never_calculates(self):
        for state, slot, action in [("answer", 40, "review"), ("ask", 8, "ask"), ("open", -1, "open")]:
            self.compact.decision.return_value = (state, slot, .1)
            result = self.pocket.route("a")
            self.assertEqual(result["action"], action)
            self.assertNotIn("estimate", result)
            if slot < 0:
                self.assertIsNone(result["name"])
                self.assertIsNone(result["slot"])
        self.compact.calculate.assert_not_called()

    def test_explicit_calculation(self):
        for args in [(37, 0, 0), (40., 0, 0), (40, True, 0), (40, 0, float("nan")), (40, -1.01, 0)]:
            with self.assertRaises(ValueError):
                self.pocket.calculate(*args)
        self.compact.calculate.assert_not_called()
        self.compact.calculate.return_value = .125
        self.assertEqual(self.pocket.calculate(40, -1, 1)["estimate"], .125)
        self.compact.calculate.assert_called_once_with(40, -1, 1)

    def test_vectors(self):
        for name, n in (("digits", 196), ("speech", 480)):
            self.assertEqual(self.pocket.sense(name, [0.]*n)["digit"], 9)
            for x in ([0.]*(n-1), [[0.]*n], [float("inf")]*n, ["0"]*n):
                with self.assertRaises(ValueError):
                    self.pocket.sense(name, x)
        with self.assertRaises(ValueError):
            self.pocket.sense("digits", [2.]*196)

    def test_identity_and_boundaries(self):
        digits, speech = synthetic(196), synthetic(480)
        with self.assertRaises(ValueError):
            api.pack(digits, speech, b"xyz")
        ids = {name: (len(b), sha256(b).hexdigest())
               for name, b in (("digits", digits), ("speech", speech))}
        with patch.object(api, "_SENSORS", ids):
            with patch.object(api.Compact, "from_bytes", return_value=self.compact) as parse:
                blob = api.pack(digits, speech, b"xyz")
                parse.assert_called_once_with(b"xyz")
                for bad in (blob[1:], blob.replace(digits, speech), blob.replace(speech, digits),
                            blob[:10], blob + b"0"*api._MAX):
                    with self.assertRaises(ValueError):
                        api.Pocket.from_bytes(bad)
                parse.assert_called_once()
            with self.assertRaises(ValueError):
                api.Pocket.from_bytes(blob)
