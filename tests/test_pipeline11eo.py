"""Integration boundaries without the R2 download or fitted DU checkpoint."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts import ask11ek as ask, lesson11ek as lesson
from scripts import grow11eo as lab
from vibeweights.demand11eo import Workshop
from vibeweights.experts11el import Council
from vibeweights.inquiry11ek import Inquiry
from vibeweights.world11eh import School


HERE = Path(__file__).resolve().parents[1]/'scripts'


class Pipeline(unittest.TestCase):
    def test_isolation_and_two_step_learning(self):
        for panel in ('ek', 'next', 'probe'):
            pool, teacher, exam = lesson.split(HERE, panel)
            self.assertEqual(len(pool['offers']), 36)
            self.assertFalse(set(pool['offers']) & {x[0] for x in exam['reserve']})
            self.assertEqual(set(pool), {'seed', 'offers'})
            questions = []
            def lookup(q):
                questions.append(q)
                label = teacher['words' if q.kind != 'scene' else 'scenes'][q.item]
                return label == q.hypothesis if q.kind == 'counter' else label
            raw, meta = ask.teach(pool['seed'], pool['offers'], lookup, 'confirmed', 'bits', 0)
            self.assertEqual(len(questions), meta['calls'])
            self.assertLessEqual(meta['bits'], 144)
            self.assertEqual(meta['model'], sha256(raw).hexdigest())
            router = Council.unpack(raw, meta['model']).school.router
            # Deliberately give the second stage neither an alias nor a seed table.
            w = Workshop.empty(School('demand', router, ask.TERMS, ask.CUES, ('local', 'review')))
            tasks = [(s, k) for s in pool['offers'] for k in ask.CUES]
            target = lab.meanings(router.labels, 298)
            queries = []
            def teach(world, cue):
                queries.append((world, cue))
                return target[world, cue]
            aided, path = lab.grow(w, tasks, 'need', 298, teach)
            self.assertEqual(len(set(queries)), 4)
            self.assertEqual(len(queries), 4)
            self.assertEqual(aided.council.school.router, router)
            self.assertEqual(len(aided.council.heads), len({row[0] for row in path}))
            for world in router.labels:
                for cue in ask.CUES:
                    row = aided.council.school.matrix(world).row(cue)
                    expected = target[world, cue] if (world, cue) in queries else None
                    self.assertEqual([t for t, n in zip(ask.TERMS, row) if n],
                                     [] if expected is None else [expected])
            self.assertFalse(w.council.heads)

    def test_no_donor_or_exam_at_tuition(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'exam.json').touch()
            with self.assertRaisesRegex(ValueError, 'hold out'):
                ask.train(root, root/'absent', False, True)
            (root/'exam.json').unlink()
            (root/'teacher.json').touch()
            with self.assertRaisesRegex(ValueError, 'remove teaching'):
                ask.evaluate(root, root/'absent')
            with self.assertRaisesRegex(ValueError, 'remove donor'):
                ask.train(root, root, False, True)

    def test_order_and_closed_reply(self):
        seed = [('water wave','bay'), ('water spray','bay'),
                ('soil sand','land'), ('soil clay','land')]
        pool = ['wave wavefront', 'wave bright', 'wave blue', 'breeze sail', 'wild north']
        for reply, gold in ((False, None), (True, 'bay')):
            for order in (pool, reversed(pool)):
                a = Inquiry(seed, order, confirm=True)
                q = a.next_question(hints={w: (2000 if w == 'wave' else 0) for w in a.words})
                self.assertEqual((q.kind, q.hypothesis), ('counter', 'bay'))
                with self.assertRaises(ValueError):
                    a.answer(q, int(reply))
                a.answer(q, reply)
                self.assertEqual(a.router.route('wave shore')[0], gold)
                self.assertEqual(a.log[-1].received, 1)
