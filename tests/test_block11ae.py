"""Protocol invariants on synthetic panels, without the held-out exam."""
import sys
import unittest
from pathlib import Path
try:
    import numpy as np
except ImportError:
    np = None
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
    from diagnose11ae import check, paid, verify, study, expand, score, encode


@unittest.skipIf(np is None, 'optional NumPy')
class TestBlock(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.x = rng.normal(size=(272, 10))
        self.old = rng.random((272, 24))
        self.y = rng.integers(2, size=272)
        self.state = dict(reader={}, paths=[], last=8)
        self.seed, self.rules = 875, [dict(kind='patch', column=8, source=1,
                                           low=-.2, high=.5, complement=True)]

    def run_block(self, mode='active', extra=None):
        reply, log = paid(self.y)
        before = encode(self.state)
        after, event = study(self.state, self.seed, 'Hof drehe', self.x, self.old,
                             self.rules, reply, mode, extra)
        check(log, event)
        self.assertEqual(len(set(log)), 156)
        self.assertEqual(before, encode(self.state))
        return after, event

    def test_exact_choice_and_no_test_feedback(self):
        after, e = self.run_block()
        verify(self, self.state, 'Hof drehe', self.x, self.old, self.y, after, e)
        saved = encode([after, e])
        a = score(e, self.old, self.x, self.y)
        b = score(e, self.old, self.x, 1-self.y)
        self.assertEqual(encode([after, e]), saved)
        self.assertEqual(a['lost'], b['gained'])
        self.assertEqual(a['hits'][-1]+b['hits'][-1], 272)

    def test_same_evidence_and_unaltered_prefix(self):
        _, a = self.run_block()
        _, b = self.run_block(extra=expand)
        _, c = self.run_block('fixed96')
        _, d = self.run_block('fixed')
        self.assertEqual(a['queries'], b['queries'])
        self.assertEqual(a['queries'], c['queries'])
        self.assertEqual(a['train'], b['train'])
        self.assertEqual(a['options'], b['options'][:b['width']])
        self.assertEqual(a['choice'], b['original'])
        self.assertEqual(len(b['options'])-b['width'], 12)
        self.assertEqual(d['queries'], list(range(12)))
        self.assertEqual(c['train'], d['train'])

    def test_reject_repeats_and_unpaid_indices(self):
        reply, _ = paid(self.y)
        reply([1])
        for batch in ([1], [-1], [272], [2, 2]):
            with self.assertRaises(ValueError):
                reply(batch)
