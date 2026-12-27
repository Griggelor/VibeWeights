from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import refer11dz as dz
from vibeweights.attribute11ea import Open


class OpenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = dz.Head.fit(dz.du.material(), margin=.25)
        cls.reader = Open(dz.Extension.fit(base, dz.lessons()))

    def test_unknown_attributes_and_no_retention(self):
        raw = self.reader.parent.pack()
        for word, who in [('lino', 'Nina'), ('pivo', 'Paul')]:
            f = dz.du.parse(f'Nina is lino and Paul is pivo and Zoe salutes the {word}', dz.du.NAMES)
            self.assertEqual(self.reader.infer(f), (('Zoe', 'salutes', who), 'single'))
        self.assertEqual(self.reader.parent.pack(), raw)
        self.assertNotIn(b'lino', raw)

    def test_two_unknown_attributes_compose_and_operators_win(self):
        for a, b in [('lino', 'pivo'), ('pivo', 'lino')]:
            text = f'In a tale by Zoe where Nina is {a} and Paul is {b} and the lino salutes the pivo'
            f = dz.du.parse(text, dz.du.NAMES)
            x, y = ('Nina', 'Paul') if a == 'lino' else ('Paul', 'Nina')
            self.assertEqual(self.reader.infer(f), ((x, 'salutes', y), 'double'))
            blocked = dz.du.parse('maybe '+text.replace('In', 'in'), dz.du.NAMES)
            self.assertEqual(self.reader.infer(blocked), (None, 'operator'))

    def test_no_interference_and_incompatible_observer(self):
        for t, route in [('Of Nina and Paul Zoe salutes the former', 'known'),
                         ('While Zoe is away Nina salutes Paul', 'base')]:
            frame = dz.du.parse(t, dz.du.NAMES)
            self.assertEqual(self.reader.infer(frame), (self.reader.parent.predict(frame), route))
        with self.assertRaises(ValueError):
            Open(self.reader.parent.base)
