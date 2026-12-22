import unittest
from scripts import tasks11r as r, tasks11s as s, tasks11t as t


class PanelsTest(unittest.TestCase):
    def test_contrasts(self):
        for w in t.WORLDS:
            for split in ('train', 'boundary'):
                pairs = t.guided(103, w, split, 64)
                self.assertEqual(pairs, t.guided(103, w, split, 64))
                self.assertEqual(len({x for p in pairs for x in p}), 128)
                for a, b in pairs:
                    self.assertEqual(a[:5], b[:5])
                    self.assertEqual(a[6], b[6])
                    self.assertEqual({r.partition(a), r.partition(b)}, {split})
                    self.assertEqual({t.truth(a, w)[0], t.truth(b, w)[0]}, {0, 1})
                    competitors = ('classic', 'bounce') if w == 'floor' else ('classic', 'cap')
                    expected = ((0, 1), (1, 1)) if w == 'floor' else ((1, 1), (1, 1))
                    for world, label in zip(competitors, expected):
                        self.assertEqual(r.truth(a, world), label)
                        self.assertEqual(r.truth(b, world), label)

    def test_panels(self):
        for w in t.WORLDS:
            base = t.panel(42, w, 'separate', 24)
            for kind, delta in [('positive', 31), ('negative', -31)]:
                shifted = t.panel(42, w, kind, 24)
                for pair, other in zip(base, shifted):
                    for (x, y), (x2, y2) in zip(pair, other):
                        self.assertEqual(x2, r._translated(x, delta))
                        self.assertEqual(y2, y)
            for kind in t.KINDS:
                rows = t.panel(42, w, kind, 24)
                self.assertEqual(rows, t.panel(42, w, kind, 24))
                for pair in rows:
                    for x, y in pair:
                        self.assertEqual(y, t.truth(x, w))
                        self.assertEqual(r.partition(x), 'probe' if kind in ('ordinary', 'wording') else 'boundary')
            self.assertEqual(t.panel(1, w, 'separate', 0), [])

    def test_wording(self):
        for sign, verb in ((1, 'steigt'), (-1, 'sinkt')):
            x = (7, 5, 6, sign, 2, 8, 9)
            self.assertEqual(s.parse(s.render2(x, verb), {verb: sign}), x)
            self.assertIsNone(s.parse(s.render2(x, 'unbelegt'), {verb: sign}))

    def test_invalid(self):
        for fn, args in [(t.truth, ((1, 1, 1, 1, 1, 1, 1), 'classic')),
                         (t.guided, (1, 'floor', 'probe')),
                         (t.panel, (1, 'floor', 'bad')),
                         (t.panel, (1, 'floor', 'ordinary', True))]:
            with self.assertRaises(ValueError):
                fn(*args)


if __name__ == '__main__':
    unittest.main()
