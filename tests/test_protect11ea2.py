from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import refer11dz as dz
from vibeweights.attribute11ea import Open


class Protect(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = dz.Head.fit(dz.du.material(), margin=.25)
        cls.prior = dz.Extension.fit(base, dz.lessons())
        cls.before = Open(cls.prior, parallel=True)
        cls.after = Open(cls.prior, parallel=True, strict=True)

    def test_strict_requires_parallel_analysis(self):
        with self.assertRaises(ValueError):
            Open(self.prior, strict=True)

    def test_incidental_adverb_is_not_a_second_property(self):
        for phrase in ('river', 'market', 'theater'):
            t = f'With Zoe by the {phrase} it is Paul whom Nina quietly salutes on the {phrase} bank'
            f = dz.du.parse(t, dz.du.NAMES)
            gold = ('Nina', 'salutes', 'Paul')
            self.assertEqual(self.prior.predict(f), gold)
            self.assertNotEqual(self.before.predict(f), gold)
            self.assertEqual(self.after.infer(f), (gold, 'base'))

    def test_prefer_aligned_properties_to_spurious_third_candidate(self):
        for x, y in (('lino', 'pivo'), ('pivo', 'lino')):
            f = dz.du.parse(f'With Zoe nearby Nina is {x} and Paul is {y} and the lino salutes the pivo',
                            dz.du.NAMES)
            self.assertEqual(Open(self.prior).infer(f), (None, 'ambiguous'))
            a, b = ('Nina', 'Paul') if x == 'lino' else ('Paul', 'Nina')
            self.assertEqual(self.after.infer(f), ((a, 'salutes', b), 'double'))

    def test_same_side_reuses_the_frozen_head(self):
        t = 'With Nina as the xara and Paul as the miri it is the miri whom Zoe salutes'
        f = dz.du.parse(t, dz.du.NAMES)
        self.assertEqual(Open(self.prior).infer(f)[1], 'base')
        self.assertEqual(self.after.infer(f), (('Zoe', 'salutes', 'Paul'), 'single'))
        self.assertIs(self.before.parent.extra, self.after.parent.extra)
