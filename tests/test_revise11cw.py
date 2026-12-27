"""Analytic examples for minimum-norm lexical revisions."""
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights.lexical11ct import LexicalHeads
from vibeweights.revise11cw import revise


class Revision(unittest.TestCase):
    def setUp(self):
        self.vocab = list(' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz') + ['cc']
        table = np.zeros((len(self.vocab), 3), '<f4')
        for token, score in [('a', -2), ('b', 4), ('f', -4), ('e', 2)]:
            table[self.vocab.index(token), :2] = [score, -score]
        table[:, 2] = -0.0
        self.model = LexicalHeads(['x', 'y', 'z'], self.vocab, table)
        self.before = self.model.pack()
        self.anchors = {('x', 'ccf'): -1, ('x', 'b'): 1}

    def tearDown(self):
        self.assertEqual(self.model.pack(), self.before)

    def test_coupled_minimum_and_revoke(self):
        reviews = {('x', 'ccccd'): 1, ('x', 'cce'): 1}
        new = revise(self.model, self.anchors, reviews)
        # cc cc d must average 3, cc f and cc e must retain their means.
        # With t = delta_cc the squared norm is 3t² + (9-2t)².
        expected = self.model.table.copy()
        for token, delta in [('cc', 18/7), ('d', 27/7), ('f', -18/7), ('e', -18/7)]:
            i = self.vocab.index(token)
            expected[i, 0] = float(expected[i, 0]) + delta
        np.testing.assert_array_equal(new.table, expected)
        self.assertEqual(new.table[:, 1:].tobytes(), self.model.table[:, 1:].tobytes())
        self.assertAlmostEqual(new.scores('ccccd')[0], 3, places=6)
        self.assertAlmostEqual(new.scores('cce')[0], 1, places=6)
        self.assertAlmostEqual(new.scores('ccf')[0], -2, places=6)
        self.assertEqual(new.pack(), revise(self.model, self.anchors,
                                            dict(reversed(list(reviews.items())))).pack())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'new.ct'
            path.write_bytes(new.pack())
            again = LexicalHeads.load(path, sha256(new.pack()).hexdigest())
            self.assertEqual(again.predict('x', 'ccccd'), 1)
        self.assertEqual(revise(self.model, self.anchors, {}).pack(), self.before)
        partial = revise(self.model, self.anchors, {('x', 'ccccd'): 1})
        self.assertAlmostEqual(partial.scores('cc')[0], 3, places=6)
        self.assertNotEqual(partial.pack(), new.pack())

    def test_wrong_and_missing_independent_topics(self):
        anchors = self.anchors | {('y', 'ccf'): 1, ('y', 'b'): -1}
        reviews = {('x', 'e'): -1, ('y', 'e'): 1, ('x', 'd'): 1, ('y', 'd'): -1}
        new = revise(self.model, anchors, reviews)
        for word, score in [('e', -3), ('d', 3)]:
            np.testing.assert_array_equal(new.scores(word), [score, -score, 0])
        self.assertEqual(revise(new, anchors, reviews).pack(), new.pack())

    def test_duplicate_equations_and_conflict(self):
        consistent = {('x', 'de'): -1, ('x', 'ed'): -1}
        changed = revise(self.model, self.anchors, consistent)
        self.assertAlmostEqual(changed.scores('ed')[0], -3)
        with self.assertRaisesRegex(ValueError, 'incompatible'):
            revise(self.model, self.anchors, {('x', 'ed'): 1, ('x', 'de'): -1})
        with self.assertRaisesRegex(ValueError, 'incompatible'):
            revise(self.model, self.anchors, {('x', 'fcc'): 1})

    def test_infeasible_after_rounding(self):
        # The real-valued minimum adds 3 to each token. At this magnitude
        # both corrections disappear on export, making the result a tie.
        table = self.model.table.copy()
        table[self.vocab.index('g'), 0] = 2**29
        table[self.vocab.index('d'), 0] = -(2**29)
        model = LexicalHeads(self.model.names, self.vocab, table)
        with self.assertRaisesRegex(ValueError, 'lost in FP32'):
            revise(model, self.anchors, {('x', 'gd'): 1})
        self.assertEqual(model.predict('x', 'gd'), 0)

    def test_invalid_inputs_before_solve(self):
        with patch('numpy.linalg.lstsq', side_effect=AssertionError('unexpected solve')):
            for anchors, reviews in [
                (self.anchors, self.anchors), ({}, {('x', 'd'): 1}),
                ({('x', 'b'): 1}, {('x', 'e'): 1}),
                ({('x', 'a'): 1}, {}), (self.anchors, {('x', 'd'): True}),
                (self.anchors, {('x', 'd'): 0}), (self.anchors, {('no', 'd'): 1}),
                (self.anchors, {('x', 'bad!'): 1}), (self.anchors, {'ab': 1}),
                (self.anchors, {('x', 'd'*i): 1 for i in range(1, 129)})]:
                with self.subTest(case=str(reviews)[:50]), self.assertRaises(ValueError):
                    revise(self.model, anchors, reviews)
