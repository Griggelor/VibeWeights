from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from scripts import pivot11fd as fd


class Pivot(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.front = self.base/'detached'
        self.calls = []

    def prepare(self, panel):
        root = self.base/panel
        fd.prepare(root, panel, self.front)
        for k in ('exam','teacher'):
            (root/(k+'.json')).rename(self.base/(panel+k))
        self.assertTrue(fd.freeze(root, self.front))
        return root

    def reader(self, front, keys):
        self.calls.append(keys)
        matrix = np.array([np.random.default_rng(int(sha256(k.encode()).hexdigest(),16)).normal(
            size=2048) for k in keys])
        n = len(keys)
        return matrix, dict(words=sha256('\n'.join(keys).encode()).hexdigest(), calls=n,
            inputs=sha256(matrix.astype('<f8').tobytes()).hexdigest(), revision=fd.ey.R2,
            prefix='The', pooling='suffix-mean', pieces=[1]*n, tokens=2*n,
            rows=n, bytes_read=n*2176, hashed_bytes=2584136912,
            tokenizer_bytes=4827458, verified_bytes=2588964370)

    def test_exact_thresholds_against_live_ek_and_exclusions(self):
        for panel in fd.PANELS:
            public, plan = fd.checked(self.prepare(panel))
            actor = fd.prefix(public['pool'], lambda i,q: public['paid'][i])
            self.assertEqual(len(actor.log), 4)
            self.assertFalse(fd.gate(actor, 0)['threshold'])
            failed = {r.question.item for r in actor.log
                      if r.answer in (False, 'unknown', 'ambiguous')}
            self.assertEqual(len(failed), plan['failed'])
            winner = deepcopy(actor).next_question()
            self.assertEqual(winner.kind, 'word')
            self.assertNotIn(winner.item, plan['threshold'])
            affected = set().union(*(actor.bags[s] for s, why in actor.gaps().items()
                                     if why == 'conflict' or actor.bags[s] & failed))
            blank = dict.fromkeys(actor.words, 0)
            for w in actor.words:
                def choose(value):
                    return deepcopy(actor).next_question(hints=blank | {w:value})
                if w in plan['threshold']:
                    limit = plan['threshold'][w]
                    self.assertIn(w, affected)
                    self.assertTrue(1 <= limit <= 100)
                    self.assertEqual(choose(limit-1), winner)
                    self.assertEqual(choose(limit).item, w)
                elif w in affected and w != winner.item:
                    alternate = choose(100)
                    if alternate.kind == winner.kind:
                        self.assertEqual(alternate, winner)
            reversed_pool = {k:v[::-1] for k,v in public['pool'].items()}
            self.assertEqual(fd.inventory(dict(public, pool=reversed_pool))['threshold'], plan['threshold'])

    def test_no_failed_questions_no_read(self):
        root = self.base/'empty'
        root.mkdir()
        pool = dict(seed=[['oak red','a'],['oak green','a'],['ash wet','b'],['ash dry','b']],
                    offers=['word '+w for w in 'alpha beta gamma delta epsilon eta zeta'.split()])
        fd.write(root,'public',dict(pool=pool, paid=['a']*4))
        self.assertFalse(fd.freeze(root,self.front))
        for mode in ('part','full'):
            fd.extract(root, self.front, mode, self.reader)
        self.assertEqual(self.calls, [])

    def test_changed_plan_rejected_before_weights(self):
        root = self.prepare('ek')
        plan = fd.read(root,'plan')
        plan['part'] = plan['full']
        self.replace(root,'plan',plan)
        with self.assertRaisesRegex(ValueError, 'selection'):
            fd.extract(root, self.front, 'part', self.reader)
        self.assertEqual(self.calls, [])

    @staticmethod
    def replace(root, name, data):
        for ext in ('.json','.sha256'):
            (root/(name+ext)).unlink()
        fd.write(root,name,data)

    def test_isolation_and_corruption(self):
        root = self.prepare('next')
        for k in ('exam','teacher'):
            p = root/(k+'.json')
            p.touch()
            with self.assertRaisesRegex(ValueError,'isolation'):
                fd.extract(root, self.front, 'part', self.reader)
            p.unlink()
        self.assertEqual(self.calls, [])
        self.front.mkdir()
        with self.assertRaisesRegex(ValueError,'isolation'):
            fd.train(root,self.front,True)
        self.front.rmdir()
        for mode in ('part','full'):
            fd.extract(root, self.front, mode, self.reader)
        part = fd.read(root, 'part')
        for value in (True, -1, 101):
            part['scores'][next(iter(part['scores']))] = value
            self.replace(root, 'part', part)
            with self.assertRaisesRegex(ValueError,'inconsistent read'):
                fd.train(root,self.front,True)

    @patch.object(fd, 'STARTS', 2)
    def test_real_recipient_two_panels_with_synthetic_donor(self):
        for panel in ('probe','fresh'):
            root = self.prepare(panel)
            public, plan = fd.checked(root)
            for mode in ('part','full'):
                fd.extract(root, self.front, mode, self.reader)
            self.assertEqual(self.calls[-2:], [tuple(plan['part']),tuple(plan['full'])])
            self.assertLess(set(plan['part']), set(plan['full']))
            hints, _ = fd.controls(root,plan,True)
            for name in ('subset','uniform','permuted'):
                self.assertEqual(set(hints[name]),set(plan['threshold']))
            self.assertEqual(len(set(hints['uniform'].values())),1)
            for a,b in (('subset','permuted'),('full','shuffled')):
                self.assertEqual(sorted(hints[a].values()),sorted(hints[b].values()))
                self.assertNotEqual(hints[a],hints[b])
            (self.base/(panel+'teacher')).rename(root/'teacher.json')
            fd.train(root, self.front, True)
            (self.base/(panel+'exam')).rename(root/'exam.json')
            for k in ('public','teacher','plan','part','full'):
                with self.assertRaisesRegex(ValueError,'isolation'):
                    fd.assess(root, self.front)
                (root/(k+'.json')).unlink()
            report = fd.assess(root, self.front)
            self.assertEqual(report,fd.assess(root,self.front))
            for budget, arms in report['budgets'].items():
                self.assertEqual(len(arms),16)
                self.assertEqual(arms['confirmed']['right'],13 if panel=='fresh'
                                 else 6 if budget=='bits' else 7)
                for k in (*fd.PAID,*fd.NATIVE):
                    for key in ('calls','sent','received'):
                        self.assertEqual(arms[k][key],arms['none'][key])
            data = fd.read(root,'receipts')
            data['rows']['bits']['local'][0]['sent'] += 1
            self.replace(root,'receipts',data)
            with self.assertRaisesRegex(ArithmeticError,'unequal'):
                fd.assess(root,self.front)
