from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from scripts import sparse11ey as lab


class Selective(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.front = self.root/'detached'
        self.pool = lab.lesson11ek.split(Path(lab.__file__).parent, 'fresh')[0]
        lab.ek.save(self.root/'pool.json', self.pool)
        self.calls = []

    def read(self, front, keys):
        self.calls.append(keys)
        x = np.random.default_rng(133).normal(size=(len(keys),16))
        return x, dict(words=sha256('\n'.join(keys).encode()).hexdigest(), calls=len(keys), bytes_read=len(keys)*16*8)

    def test_strict_subset_and_controls(self):
        seed, offers = self.pool['seed'], self.pool['offers']
        words, full, part, chosen = lab.inventory(seed, offers)
        self.assertEqual(lab.inventory(seed[::-1],offers[::-1]), (words,full,part,chosen))
        a = lab.Inquiry(seed, offers, confirm=True)
        anchors = {w for w, _, n in a.initial.weights if n >= 2}
        self.assertLess(set(part), set(full))
        self.assertEqual(set(part), set(chosen) | anchors)
        self.assertEqual(len(chosen), (len(set(words)-anchors)+3)//4)
        for mode in ('part','full'):
            lab.extract(self.root,self.front,mode,self.read)
        self.assertEqual(self.calls,[part,full])
        lab.combine(self.root,self.front)
        hints = json.loads((self.root/'hint.json').read_bytes())
        self.assertNotEqual(hints['subset'], hints['permuted'])
        self.assertEqual(sorted(hints['subset'].values()),sorted(hints['permuted'].values()))
        self.assertEqual(len({hints['uniform'][w] for w in chosen}),1)
        for policy in lab.EXTRA:
            self.assertTrue(all(hints[policy][w] == 0 for w in set(words)-set(chosen)))

    def test_held_inputs_and_live_weights(self):
        for name in ('teacher','exam'):
            f = self.root/(name+'.json')
            f.touch()
            with self.assertRaises(ValueError):
                lab.extract(self.root, self.front,'part', self.read)
            f.unlink()
        self.assertEqual(self.calls, [])
        self.front.mkdir()
        with self.assertRaises(ValueError):
            lab.combine(self.root,self.front)

    def test_reject_swapped_inventory(self):
        lab.extract(self.root,self.front,'full', self.read)
        (self.root/'full.json').rename(self.root/'part.json')
        with self.assertRaises(ValueError):
            lab.combine(self.root,self.front)

    def test_selective_teaching_and_reload(self):
        from contextlib import redirect_stdout
        from io import StringIO
        for mode in ('part','full'):
            lab.extract(self.root,self.front,mode,self.read)
        lab.combine(self.root,self.front)
        _, teacher, exam = lab.lesson11ek.split(Path(lab.__file__).parent, 'fresh')
        lab.ek.save(self.root/'teacher.json', teacher)
        with redirect_stdout(StringIO()):
            lab.ek.train(self.root, self.front, True, True, extra=lab.EXTRA)
        for k in ('pool','hint','teacher'):
            (self.root/(k+'.json')).unlink()
        lab.ek.save(self.root/'exam.json',exam)
        report = lab.assess(self.root,self.front,None)
        for b in report['budgets'].values():
            self.assertEqual(len(b),14)
            self.assertIsInstance(b['subset']['passes'],bool)
            self.assertEqual(len(b['subset']['runs']),16)
