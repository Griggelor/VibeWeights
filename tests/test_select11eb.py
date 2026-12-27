from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import route11eb as eb
from vibeweights.select11eb import Gate, Selector, features


class SelectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.small = Gate.fit(eb.training())
        cls.course = eb.training()+eb.rehearsal()
        cls.gate = Gate.fit(cls.course)
        head = eb.dz.Head.fit(eb.du.material(), margin=eb.du.MARGIN)
        cls.expert = eb.ea.Open(eb.dz.Extension.fit(head, eb.dz.lessons()), True)

    def test_masking_and_label_reversal(self):
        a = eb.du.parse('With Nina in blue and Paul in red Zoe thanks the one in red', eb.du.NAMES)
        b = eb.du.parse('With Amy in yellow and Ben in grey Clem greets the one in grey', eb.du.TRAIN)
        self.assertEqual(features(a), features(b))
        self.assertEqual(self.gate.score(a), self.gate.score(b))
        normal = Selector(self.expert, self.gate)
        self.assertEqual(normal.predict(a), ('Zoe', 'thanks', 'Paul'))
        self.assertEqual(normal.predict(b), ('Clem', 'greets', 'Ben'))
        reverse = Gate.fit([(f, not y) for f, y in self.course])
        self.assertAlmostEqual(self.gate.score(a), -reverse.score(a))
        self.assertEqual(Selector(self.expert, reverse).infer(a)[1], 'direct')
        self.assertNotIn(b'Zoe', self.gate.pack())
        self.assertNotIn(b'yellow', self.gate.pack())

    def test_disagreement_and_operator_never_open(self):
        f = eb.du.parse('With Nina in blue and Paul in red Zoe thanks the one in blue', eb.du.NAMES)
        for value in (0., .15, -.15):
            uncertain = Selector(self.expert, Gate((('bias', value),)))
            self.assertIsNone(uncertain.predict(f))
        for mode in ('learned', 'reverse', 'always'):
            blocked = eb.du.parse('While Nina is in red Paul never greets Zoe in red', eb.du.NAMES)
            self.assertEqual(Selector(self.expert, self.gate, mode).infer(blocked), (None, 'operator'))

    def test_old_cases_require_rehearsal(self):
        early = Selector(self.expert, self.small)
        restored = Selector(self.expert, self.gate)
        f = eb.du.parse('With Zoe by the river it is Paul whom Nina quietly salutes on the river bank',
                        eb.du.NAMES)
        self.assertIsNone(early.predict(f))
        self.assertEqual(restored.predict(f), ('Nina', 'salutes', 'Paul'))
        self.assertEqual(restored.infer(f)[1], 'direct')

    def test_pins_and_bad_selection_state(self):
        raw = self.gate.pack()
        self.assertEqual(sha256(raw).hexdigest(), eb.PIN)
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)/'gate'
            path.write_bytes(raw)
            self.assertEqual(Gate.load(path, eb.PIN), self.gate)
            with self.assertRaises(ValueError):
                Gate.load(path, eb.SMALL)
            for bad in (raw+b' ', b'{"weights":[["key",1e999]]}', raw.replace(b'vw-eb-1',b'vw-eb-0')):
                path.write_bytes(bad)
                with self.assertRaises(ValueError):
                    Gate.load(path, sha256(bad).hexdigest())
        with self.assertRaises(ValueError):
            Gate.fit(self.course+self.course[:1])
        with self.assertRaises(ValueError):
            Gate.fit([(f, int(y)) for f, y in self.course])
