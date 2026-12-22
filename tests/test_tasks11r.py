import unittest
from collections import Counter
from scripts import tasks11r as t


class TaskTests(unittest.TestCase):
    def test_world_rules(self):
        x = (10, 7, 9, 1, 3, 10, 13)
        self.assertEqual({w: t.truth(x, w) for w in t.WORLDS}, {
            'classic': (0, 1), 'plus': (1, 1), 'bounce': (0, 1),
            'cap': (0, 1), 'anchor': (0, 1), 'reverse': (0, 1), 'floor': (0, 1)})
        self.assertEqual(t.truth((1, 2, 14, 1, 3, 30, 20), 'anchor'), (1, 0))
        self.assertEqual(t.truth((1, 1, 4, 1, 2, 10, 8), 'floor'), (1, 1))
        self.assertEqual(t.truth((1, 1, 4, 1, 2, 10, 8), 'cap'), (0, 1))

    def test_partition_invariants(self):
        x = (10, 7, 9, -1, 3, 10, 13)
        variants = [tuple(v + 31 if i not in (3, 4) else v for i, v in enumerate(x)),
                    tuple(2*v if i != 3 else v for i, v in enumerate(x)),
                    x[:5] + (x[5]+8,) + x[6:], x[:3] + (1,) + x[4:]]
        for variant in variants:
            self.assertEqual(t.partition(x), t.partition(variant))

    def test_pairs_and_disjointness(self):
        for world in t.WORLDS:
            outputs = {k: t.pairs(517, world, k, 24) for k in sorted(t.KINDS)}
            for kind, pairs in outputs.items():
                self.assertEqual(len(pairs), 24)
                self.assertEqual(pairs, t.pairs(517, world, kind, 24))
                for (x, y), (x2, y2) in pairs:
                    self.assertEqual(t.partition(x), kind)
                    self.assertEqual(t.partition(x2), kind)
                    self.assertEqual(y, t.truth(x, world))
                    self.assertEqual(y2, t.truth(x2, world))
                    if kind in ('train', 'probe', 'stream', 'shift'):
                        delta = x2[0]-x[0]
                        self.assertEqual(delta, 31 if kind == 'shift' else delta)
                        if kind != 'shift':
                            self.assertIn(abs(delta), range(2, 7))
                        self.assertEqual(x2, tuple(v if i in (3, 4) else v+delta for i, v in enumerate(x)))
                    elif kind == 'scale':
                        self.assertEqual(x2, tuple(v if i == 3 else v*2 for i, v in enumerate(x)))
                    else:
                        self.assertEqual(x2, x[:5]+(x[5]+8,)+x[6:])
                if kind == 'boundary' and world in ('cap', 'bounce'):
                    self.assertEqual(sum(a[1][0] != b[1][0] for a, b in pairs), 12)
                else:
                    self.assertEqual(set(Counter(a[1] for a, _ in pairs).values()), {6})

    def test_language(self):
        for sign, verb in [(1, 'steigt'), (-1, 'sinkt')]:
            x = (8, 7, 9, sign, 3, 10, 13)
            for style in range(3):
                text = t.render(x, verb, style)
                self.assertNotIn(';', text)
                self.assertEqual(t.parse(text, {verb: sign}), x)
                self.assertIsNone(t.parse(text, {}))
                self.assertIsNone(t.parse(text + ' falsch', {verb: sign}))


if __name__ == '__main__':
    unittest.main()
