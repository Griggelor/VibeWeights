import unittest
from collections import Counter
from scripts import tasks11s as t


class PanelsTest(unittest.TestCase):
    def test_world_rules(self):
        x = (10, 7, 9, 1, 3, 10, 14)
        self.assertEqual(t.truth(x, 'double'), (1, 1))
        self.assertEqual(t.truth(x, 'mirror'), (0, 1))
        self.assertEqual(t.truth((1, 2, 14, -1, 3, 10, 14), 'double'), (1, 0))
        self.assertEqual(t.truth((1, 1, 10, -1, 3, 12, 6), 'mirror'), (1, 1))

    def test_panels(self):
        for w in sorted(t.WORLDS):
            kinds = ['positive', 'negative', 'scale']
            if w != 'anchor':
                kinds += ['conflict', 'common']
            if w in ('cap', 'bounce', 'floor', 'mirror'):
                kinds += ['boundary']
            for kind in kinds:
                with self.subTest(w=w, kind=kind):
                    pairs = t.panel(517, w, kind, 16)
                    self.assertEqual(pairs, t.panel(517, w, kind, 16))
                    self.assertEqual(len(pairs), 16)
                    for (x, y), (x2, y2) in pairs:
                        target = 'boundary' if kind == 'boundary' else 'scale' if kind == 'scale' else 'shift'
                        self.assertEqual(t.partition(x), target)
                        self.assertEqual(t.partition(x2), target)
                        self.assertEqual(y, t.truth(x, w))
                        self.assertEqual(y2, t.truth(x2, w))
                        self.assertTrue(all(type(v) is int for v in x + x2 + y + y2))
                        if kind == 'scale':
                            self.assertEqual(x2, tuple(v if i == 3 else v * 2 for i, v in enumerate(x)))
                        elif kind == 'boundary':
                            self.assertEqual(x2, x[:5] + (x[5] + 8,) + x[6:])
                        else:
                            d = -31 if kind == 'negative' else 31
                            self.assertEqual(x2, tuple(v if i in (3, 4) else v + d for i, v in enumerate(x)))
                        if kind in ('conflict', 'common'):
                            for a, label in ((x, y), (x2, y2)):
                                self.assertEqual(label[0] != t.truth(a, 'classic')[0], kind == 'conflict')
                    if kind == 'boundary':
                        self.assertEqual(sum(a[1][0] != b[1][0] for a, b in pairs), 8)
                    elif kind != 'conflict':
                        self.assertEqual(set(Counter(a[1] for a, _ in pairs).values()), {4})

    def test_language(self):
        for render in (t.render0, t.render1, t.render2):
            for verb, sign in [('steigt', 1), ('sinkt', -1)]:
                x = (8, 7, 9, sign, 3, 10, 13)
                text = render(x, verb)
                self.assertNotIn(';', text)
                self.assertEqual(t.parse(text, {verb: sign}), x)
                self.assertIsNone(t.parse(text, {}))
                self.assertIsNone(t.parse(text + ' falsch', {verb: sign}))

    def test_invalid(self):
        for w, kind in [('anchor', 'conflict'), ('double', 'boundary')]:
            with self.assertRaises(ValueError):
                t.panel(1, w, kind)


if __name__ == '__main__':
    unittest.main()
