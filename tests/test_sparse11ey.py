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
        # Stable 2048-dimensional inputs across both inventories. One shared
        # suffix row and one word-specific row, with the real affine W8 width.
        shared = np.random.default_rng(133).normal(size=2048)
        x = np.array([(shared + np.random.default_rng(int.from_bytes(
            sha256(k.encode()).digest()[:8], 'little')).normal(size=2048))/2 for k in keys])
        n = len(keys)
        return x, dict(words=sha256('\n'.join(keys).encode()).hexdigest(), calls=n,
                       inputs=sha256(x.astype('<f8').tobytes()).hexdigest(), revision=lab.R2,
                       prefix='The', pooling='suffix-mean', pieces=[2]*n, tokens=3*n,
                       rows=n+1, bytes_read=(n+1)*2176, hashed_bytes=2584136912,
                       tokenizer_bytes=4827458, verified_bytes=2588964370)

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

    def test_read_accounting(self):
        def damaged(front, keys):
            matrix, trace = self.read(front, keys)
            trace.update(change)
            return matrix, trace
        for change in ({'bytes_read': -1}, {'rows': True}, {'rows': 1},
                       {'inputs': '0'*64}, {'revision': 'other'}, {'verified_bytes': 0},
                       {'tokens': 0}, {'pieces': []}, {'hashed_bytes': 1}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                lab.extract(self.root, self.front, 'part', damaged)
            self.assertFalse((self.root/'part.json').exists())

    def test_negative_size_even_with_recomputed_digest(self):
        lab.extract(self.root, self.front, 'part', self.read)
        path = self.root/'part.json'
        record = json.loads(path.read_bytes())
        record['trace']['bytes_read'] = -1
        path.write_bytes(lab.ek.packed(record)+b'\n')
        (self.root/'part.sha256').write_text(sha256(path.read_bytes()).hexdigest())
        with self.assertRaisesRegex(ValueError, 'accounting'):
            lab.combine(self.root, self.front)

    def test_changed_hints_never_reach_teacher(self):
        from unittest.mock import patch
        for mode in ('part', 'full'):
            lab.extract(self.root, self.front, mode, self.read)
        lab.combine(self.root, self.front)
        # A corrupt teacher would raise JSONDecodeError if loaded before validation.
        (self.root/'teacher.json').write_bytes(b'!')
        path = self.root/'hint.json'
        raw = path.read_bytes()
        with patch.object(lab.ek, 'teach', side_effect=AssertionError('unexpected lesson')):
            with self.assertRaisesRegex(ValueError, 'incompatible'):
                lab.ek.train(self.root, self.front, True, True, extra=lab.EXTRA)
            for dst, src in [('subset', 'native'), ('subset', 'permuted'),
                             ('uniform', 'subset'), ('permuted', 'subset'),
                             ('native', 'shuffled'), ('shuffled', 'native')]:
                hints = json.loads(raw)
                hints[dst] = hints[src]
                path.write_bytes(lab.ek.packed(hints)+b'\n')
                with self.subTest(dst=dst, src=src), self.assertRaisesRegex(ValueError, 'priorities'):
                    lab.train(self.root, self.front)
            path.write_bytes(raw)
            for mode in ('part', 'full'):
                record = self.root/(mode+'.json')
                saved = record.read_bytes()
                data = json.loads(saved)
                key = next(iter(data['scores']))
                data['scores'][key] = (data['scores'][key]+1) % 2001
                record.write_bytes(lab.ek.packed(data)+b'\n')
                with self.subTest(mode=mode), self.assertRaisesRegex(ValueError, mode+' receipt'):
                    lab.train(self.root, self.front)
                record.write_bytes(saved)
        self.assertFalse((self.root/'receipts.json').exists())

    def test_selective_teaching_and_reload(self):
        from contextlib import redirect_stdout
        from io import StringIO
        for mode in ('part','full'):
            lab.extract(self.root,self.front,mode,self.read)
        lab.combine(self.root,self.front)
        _, teacher, exam = lab.lesson11ek.split(Path(lab.__file__).parent, 'fresh')
        lab.ek.save(self.root/'teacher.json', teacher)
        with redirect_stdout(StringIO()):
            lab.train(self.root, self.front)
        for k in ('part', 'full'):
            self.assertFalse((self.root/(k+'.json')).exists())
        for k in ('pool','hint','teacher'):
            (self.root/(k+'.json')).unlink()
        lab.ek.save(self.root/'exam.json',exam)
        report = lab.assess(self.root,self.front,None)
        for b in report['budgets'].values():
            self.assertEqual(len(b),14)
            self.assertIsInstance(b['subset']['passes'],bool)
            self.assertEqual(len(b['subset']['runs']),16)
        data = json.loads((self.root/'receipts.json').read_bytes())
        data['donor']['part']['bytes_read'] = -1
        (self.root/'receipts.json').write_bytes(lab.ek.packed(data)+b'\n')
        with self.assertRaisesRegex(ValueError, 'trace receipt'):
            lab.assess(self.root, self.front, None)
