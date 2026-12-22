"""Protocol tests for the sealed PT11AF challenge wrapper."""
import sys
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    from challenges11af import draw, text, _truth
    from challenges11ae import draw as draw_ae
    from teaching11ad import names
    from course11ad import tokens, VERBS, sample


class Toy:
    seed = 937
    def draw(self, task, n, key, study=False):
        rng = np.random.default_rng([self.seed, *key.encode()])
        x = np.column_stack((sample('af-test', 'train', n), rng.normal(size=(n, 3))))
        p = rng.integers(0, 2, size=(n, 4))
        return x, p, (p[:, 0] > 0).astype(int)


@unittest.skipIf(np is None, 'optional NumPy')
class ChallengeTests(unittest.TestCase):
    def test_truths_are_binary_and_nontrivial(self):
        rng = np.random.default_rng(42)
        x = np.column_stack((sample('af-truth', 'train', 4000), rng.normal(size=(4000, 3))))
        for k in range(68, 76):
            y = _truth(x, k)
            self.assertTrue(set(np.unique(y)) <= {0, 1})
            self.assertGreater(y.mean(), .15)
            self.assertLess(y.mean(), .85)

    def test_old_challenge_delegation_and_new_draw(self):
        t = Toy()
        x, old, y = draw(t, 68, 40, 'fixed')
        x2, old2, y2 = draw(t, 68, 40, 'fixed')
        np.testing.assert_array_equal(x, x2)
        np.testing.assert_array_equal(old, old2)
        np.testing.assert_array_equal(y, y2)
        _, _, y68 = draw(t, 68, 40, 'fixed')
        _, _, y72 = draw(t, 72, 40, 'fixed')
        self.assertFalse(np.array_equal(y68, y72))
        _, _, expected = draw_ae(t, 67, 40, 'fixed')
        _, _, delegated = draw(t, 67, 40, 'fixed')
        np.testing.assert_array_equal(expected, delegated)

    def test_new_words_are_disjoint_and_pair_verbs(self):
        t = Toy()
        words = [text(t, k) for k in range(68, 76)]
        self.assertEqual(len({tuple(tokens(w)) for w in words}), 8)
        self.assertEqual(len({tuple(tokens(text(t, k))) for k in range(60, 68)} &
                             {tuple(tokens(w)) for w in words}), 0)
        known = {w for name in names(t.seed).values() for w in tokens(name)[:2]}
        self.assertTrue(all(len(set(tokens(w)[:2])-known) == 1 for w in words))
        for j in range(4):
            self.assertNotEqual(words[j], words[j+4])
            self.assertEqual(next(v for v in VERBS if v in words[j]),
                             next(v for v in VERBS if v in words[j+4]))
        self.assertEqual(words, [text(t, k) for k in range(68, 76)])


if __name__ == '__main__':
    unittest.main()
