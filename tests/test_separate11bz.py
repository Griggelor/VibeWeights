from unittest import TestCase

import numpy as np
import separate11bz as bz
from vibeweights.separate11bz import probe, ranking, remove, restore


class Separation(TestCase):
    def test_conflicts_and_shortcut(self):
        facts, held, seen, groups = bz.world(31806)
        self.assertTrue(np.all(facts != held))
        for label in range(4):
            self.assertEqual(list(np.bincount(groups[facts == label])), [6]*4)
        x, y = bz.examples(facts, seen)
        a, b = bz.examples(facts, held[:, None])
        self.assertEqual(a.shape, (1536, 108))
        self.assertFalse(set(map(bytes, a)) & set(map(bytes, x)))
        # Guard against claiming compositional generalization in this assay.
        table = {row[bz.N:].tobytes(): value for row, value in zip(x, y)}
        self.assertEqual(len(table), 64)
        self.assertEqual([table[row[bz.N:].tobytes()] for row in a], list(b))
        original = bz.examples(facts, np.full((bz.N, 1), -1))[1]
        self.assertTrue(np.all(original != b))
        np.testing.assert_array_equal(original[::16], facts)

    def test_whole_units_removed_and_exactly_restored(self):
        net = bz.Learner(3, 4, 321, 7)
        x = np.eye(3)
        idx = [6, 1, 0]
        body, part = remove(net.w, idx)
        self.assertEqual(body[0].shape, (3, 4))
        h = net.forward(x)[0]
        h[:, idx] = 0
        np.testing.assert_allclose(h @ net.w[2], bz.hidden(body, x) @ body[2], atol=1e-14)
        for expected, actual in zip(net.w, restore(body, part), strict=True):
            self.assertEqual(expected.tobytes(), actual.tobytes())
        for wrong in ([0,0], [1.0], [-1], [7], [True], [], list(range(7))):
            with self.assertRaises(ValueError):
                remove(net.w, wrong)

    def test_preference_and_negative_control(self):
        closed = np.array([[[1.,0.]], [[-1.,0.]]])
        supplied = np.tile([[[[0.,1.],[0.,-1.]]]], (2,1,1,1))
        output = np.array([[1.,1.],[2.,-2.]])
        result = ranking(closed, supplied, output, 0)
        self.assertEqual(result['recall'][0], 0)
        self.assertEqual(result['reverse'][0], 1)
        self.assertEqual(result['weight'][0], 1)
        with self.assertRaises(ValueError):
            ranking(closed, supplied[:1], output, 0)
        labels = np.tile(np.arange(4), 4)
        folds = np.repeat(np.arange(4), 4)
        self.assertEqual(probe(np.eye(4)[labels], labels, folds), 16)
        self.assertEqual(probe(np.zeros((16,4)), labels, folds), 4)
        # One distinct object key per row cannot predict an unseen key.
        self.assertEqual(probe(np.eye(16), labels, folds), 4)
        with self.assertRaises(ValueError):
            probe(np.eye(16), labels, np.zeros(16, int))
