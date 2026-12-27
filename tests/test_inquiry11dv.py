from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.inquiry11dv import School
from vibeweights.triad11du import ORDERS, Head, design
import choose11dv as dv


class Lessons(unittest.TestCase):
    def setUp(self):
        self.data = dv.du.material()
        self.offers = tuple(f.tokens for f, _, _ in self.data)
        self.school = School(self.offers)

    def test_forecast_matches_primal_refits_for_every_assignment(self):
        school = School(self.offers[:6])
        replies = {4: 2, 1: 5, 0: 1}
        free, mean, cov = school.state(replies)
        future = school.forecast(free, mean, cov)
        x = design([f for f, _, _ in self.data[:6]])[1]
        for j, index in enumerate(free):
            for k, order in enumerate(ORDERS):
                rows = x[[*replies, index]].reshape(12, -1)
                truth = np.zeros((4, 3, 3))
                for i, labels in enumerate([ORDERS[r] for r in replies.values()]+[order]):
                    for role, pos in enumerate(labels):
                        truth[i, pos, role] = 1
                w = np.linalg.solve(rows.T@rows+2*np.eye(rows.shape[1]),
                                    rows.T @ (truth.reshape(12, 3)-1/3))
                scores = x @ w
                values = np.array([[sum(m[pos, role] for role, pos in enumerate(p))
                                    for p in ORDERS] for m in scores])
                np.testing.assert_allclose(future[j, k], values, atol=1e-12, rtol=0)

    def test_only_selected_labels_and_common_start(self):
        starts = set()
        for policy in dv.POLICIES:
            calls = []

            def teach(i):
                self.assertNotIn(i, calls)
                calls.append(i)
                return i % 6

            result = dv.select(self.school, self.offers, teach, 17, policy)
            self.assertEqual(list(result), calls)
            self.assertEqual(len(result), 18)
            starts.add(tuple(calls[:6]))
        self.assertEqual(len(starts), 1)
        raw, corrupt, removed = dv.revisions(self.offers, result)
        self.assertEqual(len({raw, corrupt, removed}), 3)
        self.assertEqual(dv.render(self.offers, dict(reversed(result.items()))), raw)

    def test_history_and_storage(self):
        for bad in ({}, {0: 6}, {0: True}, {True: 1}, {-1: 3}, dict.fromkeys(range(48), 0)):
            with self.assertRaises(ValueError):
                self.school.state(bad)
        with self.assertRaises(ValueError):
            self.school.ask({0: 2}, (1,))
        with self.assertRaises(ValueError):
            School([self.offers[0]]*2)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'index').write_bytes(b'[]')
            with self.assertRaises(ValueError):
                dv.read(root)
            head = root/'temporary.du'
            head.write_bytes(Head.fit(self.data).pack())
            with self.assertRaises(ValueError):
                Head.load(head, '0'*64)
