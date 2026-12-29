from contextlib import redirect_stderr
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from scripts import native11fn2 as experiment


class NativeSelection(unittest.TestCase):
    def test_decision_is_signed_before_read(self):
        with self.assertRaises(ValueError):
            experiment.pinned(b'{}',experiment.PLAN)
        with self.assertRaises(ValueError):
            experiment.pinned(b'{}',experiment.LOCAL)
        history = experiment.history()
        self.assertEqual(len(history['bits']),24)
        self.assertEqual(len(history['calls']),24)

    def test_complete_replay_and_isolation(self):
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            out, front = work/'fn',work/'detached'
            experiment.split(out,front)
            for name in experiment.PANELS:
                for k in ('exam','teacher'):
                    (out/name/(k+'.json')).rename(work/(name+k))
            choices = experiment.freeze(out,front)
            experiment.ek.save(out/'choices.json',choices)
            experiment.check(out,True)
            reads = []

            def reader(path, words):
                self.assertEqual(path,front)
                reads.append(words)
                n = len(words)
                matrix = np.random.default_rng(n).normal(size=(n,2048))
                trace = dict(words=sha256('\n'.join(words).encode()).hexdigest(), calls=n,
                    inputs=sha256(matrix.astype('<f8').tobytes()).hexdigest(),
                    revision=experiment.fd.ey.R2, prefix='The', pooling='suffix-mean',
                    pieces=[1]*n, tokens=2*n, rows=n, bytes_read=n*2176,
                    hashed_bytes=2584136912, tokenizer_bytes=4827458, verified_bytes=2588964370)
                return matrix,trace

            leaked = out/experiment.PANELS[-1]/'exam.json'
            leaked.touch()
            with self.assertRaisesRegex(ValueError,'isolation'):
                experiment.extract(out,front,'part',reader)
            self.assertEqual(reads,[])
            leaked.unlink()
            with redirect_stderr(StringIO()):
                for mode in ('part','full'):
                    experiment.extract(out,front,mode,reader)
            self.assertEqual(len(reads),2*sum(v['active'] for v in choices['panels'].values()))
            for name in experiment.PANELS:
                (work/(name+'teacher')).rename(out/name/'teacher.json')
            experiment.train(out,front,True)
            for name in experiment.PANELS:
                for k in ('teacher','public','part','full','forecast','plan'):
                    (out/name/(k+'.json')).unlink(missing_ok=True)
                (work/(name+'exam')).rename(out/name/'exam.json')
            result = experiment.report(out,front,True)
            self.assertEqual(result['choices'],choices)
            self.assertEqual(result['local_sha256'],experiment.LOCAL)
            self.assertEqual(result['panels'].keys(),set(experiment.PANELS))
            for budget,row in result['summary'].items():
                picked = [choices['panels'][p]['budgets'][budget]['decision']['action']
                          for p in experiment.PANELS]
                self.assertEqual(row['queries'],picked.count('subset'))
                self.assertEqual(row['chosen'],sum(result['panels'][p]['budgets'][budget]
                    ['arms'][key]['right'] for p,key in zip(experiment.PANELS,picked,strict=True)))
                self.assertLessEqual(row['chosen'],row['oracle'])

    def test_historical_fd_anchor_counterexample(self):
        """Freeze only the old FD reference. Future challengers may revise these anchors."""
        fd,ek = experiment.fd,experiment.ek
        for panel,word,target in (('atelier','das','fotografie'),('hafen','am','logistik')):
            pool,teacher,exam = fd.ey.lesson11ek.split(Path(experiment.__file__).parent,panel)
            prefix = fd.prefix(pool,lambda i,q:fd.reply(teacher,q))
            self.assertIn((word,target,2),prefix.initial.weights)
            self.assertEqual(teacher['words'][word],'ambiguous')
            public = dict(pool=pool,paid=[r.answer for r in prefix.log])
            raw,row = experiment.fj.continuation(public,'none',{},'bits',lambda q:fd.reply(teacher,q))
            recipient = ek.Council.unpack(raw,row['model'])

            def answer(text):
                return recipient.ask('inquiry',text,ek.CUES[0],ek.TERMS[0],ek.TERMS[1]).expert

            errors = [(s,y) for s,y,_ in exam['reserve'] if answer(s) and answer(s)!=y]
            self.assertEqual(len(errors),4)
            self.assertEqual(sum(y is None for _,y in errors),2)
            for s,_ in errors:
                self.assertEqual(answer(s),target)
                self.assertIsNone(answer(' '.join(t for t in s.split() if t!=word)))
