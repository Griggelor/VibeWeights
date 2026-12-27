"""Checks on selection and delayed revision without ED reserve access."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import choice11ed as ed
from vibeweights.value11ed import ActionSchool, costs


class ValueTests(unittest.TestCase):
    def setUp(self):
        self.data = ed.du.material()
        self.offers = tuple(f.tokens for f, _, _ in self.data)
        self.school = ActionSchool(self.offers)

    def test_loss_boundary_and_confirmed_role_override(self):
        values = np.zeros((6, 6))
        values[:, 0] = [3., .25, .251, .251, .251, .251]
        blocked = np.array([True, False, False, False, False, False])
        known = {3: 1, 2: 0}
        for penalty in (1, 5):
            out = costs(values, blocked, .25, penalty, known)
            np.testing.assert_array_equal(out[:4], [1, 1, 0, penalty])
            self.assertAlmostEqual(out[4], penalty * 5 / (np.exp(.753) + 5))
            np.testing.assert_allclose(costs(values[None, None], blocked, .25, penalty, known),
                                       out[None, None])

    def test_same_start_and_no_unasked_labels(self):
        self.assertEqual(self.school.blocked.sum(), 13)
        starts = set()
        for policy in ed.POLICIES:
            clean, actual = ed.teach_run(self.data, self.school, self.offers, 3, policy, False)
            self.assertEqual(clean, actual)
            self.assertEqual(len(clean), 18)
            starts.add(tuple(clean)[:6])
            calls = []

            def teach(i):
                calls.append(i)
                return actual[i] if i in actual else 5

            self.assertEqual(ed.select(self.school, self.offers, teach, 3, policy), clean)
            self.assertEqual(calls, list(clean))
        self.assertEqual(len(starts), 1)
        with self.assertRaises(ValueError):
            self.school.choose(clean, 'unknown')

    def test_late_revision_and_live_followup(self):
        clean, _ = ed.teach_run(self.data, self.school, self.offers, 0, 'value', False)
        faulty, truth = ed.teach_run(self.data, self.school, self.offers, 0, 'value', True)
        i = list(faulty)[6]
        self.assertEqual(list(clean)[:7], list(faulty)[:7])
        self.assertNotEqual(clean.keys(), faulty.keys())
        self.assertEqual([k for k in faulty if faulty[k] != truth[k]], [i])
        self.assertEqual(ed.swap(faulty[i]), truth[i])
        wrong, corrected, dropped = ed.revisions(self.data, faulty, truth)
        self.assertEqual(wrong.pack(), ed.dv.render(self.offers, faulty))
        self.assertEqual(corrected.pack(), ed.dv.render(self.offers, truth))
        self.assertEqual(dropped.pack(), ed.dv.render(self.offers, {k: v for k, v in truth.items()
                                                                   if k != i}))
        with self.assertRaises(ArithmeticError):
            ed.revisions(self.data, truth, truth)

    def test_real_anchor_checks(self):
        clean, _ = ed.teach_run(self.data, self.school, self.offers, 7, 'value', False)
        stats, model = ed.anchor_changes(self.data, clean)
        self.assertEqual(stats['checked'], sum(range(6, 18)))
        self.assertEqual(stats['blocked'], sum(self.data[i][0].blocked for n in range(6, 18)
                                               for i in list(clean)[:n]))
        self.assertEqual(model.pack(), ed.dv.render(self.offers, clean))
