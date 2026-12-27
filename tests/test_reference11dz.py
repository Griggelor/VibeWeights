from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import refer11dz as dz


class Reference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = dz.Head.fit(dz.du.material(), margin=dz.du.MARGIN)
        cls.model = dz.Extension.fit(cls.base, dz.lessons())

    def test_roundtrip_rejects_different_base_tamper_and_unknown_mode(self):
        raw = self.model.pack()
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)/'head.dz'
            path.write_bytes(raw)
            self.assertEqual(self.model, dz.Extension.load(path, dz.PINS['linked'], self.base))
            with self.assertRaises(ValueError):
                dz.Extension.load(path, dz.PINS['linked'], dz.du.sequence())
            for altered in (raw+b' ', raw.replace(b'linked', b'other'), raw.replace(b'right', b'first')):
                path.write_bytes(altered)
                with self.assertRaises(ValueError):
                    dz.Extension.load(path, dz.PINS['linked'], self.base)
                with self.assertRaises(ValueError):
                    dz.Extension.load(path, sha256(altered).hexdigest(), self.base)

    def test_incidental_adverb_preserves_original_event(self):
        rows = ['Nina is the person whom Zoe salutes right beside Paul',
                'Right there in view of Zoe it is Nina whom Paul salutes']
        for text in rows:
            frame = dz.du.parse(text, dz.du.NAMES)
            self.assertIsNone(dz.locate(frame, self.model.families))
            self.assertIsNotNone(self.base.predict(frame))
            self.assertEqual(self.base.predict(frame), self.model.predict(frame))

    def test_two_simultaneous_references_and_uncertain_report_abstain(self):
        for text in ['Of Nina and Paul the former salutes the latter near Zoe',
                     'Of Nina and Paul Zoe maybe salutes the latter',
                     'Of Nina and Paul the former salutes Zoe on the right']:
            self.assertIsNone(self.model.predict(dz.du.parse(text, dz.du.NAMES)))

    def test_identical_local_rows_different_targets_and_train_polarity(self):
        pair = [dz.du.parse('Of Nina and Paul Zoe salutes the '+word, dz.du.NAMES)
                for word in ('former', 'latter')]
        self.assertEqual(dz.rows(pair[0]), dz.rows(pair[1]))
        self.assertEqual([self.model.predict(t) for t in pair],
                         [('Zoe', 'salutes', 'Nina'), ('Zoe', 'salutes', 'Paul')])
        self.assertEqual(sum(self.model.predict(f) == (a, f.verb, b)
                             for f, a, b in dz.lessons()), 48)
