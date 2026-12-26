import json
from hashlib import sha256
from pathlib import Path
import tempfile
import shutil
import subprocess
import sys
import unittest

from vibeweights.bridge11bn import canonical
from vibeweights.context11bo import Filter, Adviser
from vibeweights.lesson11bo import Session
from vibeweights.sources11bo import SourceBook
from vibeweights.strategy11bo import History
from study11bo import checked, inherited, EVIDENCE
from filter11bo import train
from transfer11bo import POLICY


class ContextTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = checked(EVIDENCE/'decisions.json')[0]['75']
        cls.model = Filter.load((EVIDENCE/'filter.json').read_bytes().rstrip())
        cls.rule = inherited(EVIDENCE/'rule.json')
        cls.h = History(24, 24, 24, 0)

    def test_learned_filter_roundtrip_and_labels(self):
        actual, size = train()
        self.assertEqual(size, 1080)
        self.assertEqual(actual, self.model)
        self.assertEqual(sha256(actual.encode()).hexdigest(), POLICY)
        for data in [actual.encode()[:-2], b'{}', b'{"weights": [[],[],[]]}']:
            with self.assertRaises(ValueError):
                Filter.load(data)
        with self.assertRaises(ValueError):
            Filter(((float('nan'),)*18,)*3)

    def test_cost_threshold_independent_of_label_order(self):
        # Even odds for direct vs other are not enough to pay for a wrong proposal.
        b = Adviser(self.g, self.rule, self.model).b
        zeros = (0.,)*18
        for offset in (0., 1., 4.):
            f = Filter(((offset,)+zeros[1:], zeros, zeros))
            decision, risk = f.estimate(b, 'frcou')
            self.assertEqual(decision is None, offset < 4)
            self.assertTrue(0 <= risk <= 1)
        self.assertEqual(Adviser(self.g, self.rule, self.model).plan(History(0,0,0,0)), ())

    def test_true_teacher_can_have_wrong_cross_language_edge(self):
        book = SourceBook(self.g)
        a = Adviser(self.g, self.rule, self.model)
        for source in 'AB':
            book.teach('ensheep', source, 'deSchaf', book.revision, quorum=2)
        self.assertEqual(book.read('itagnello')['candidate'], 'deSchaf')
        result = a.read(book, 'itagnello')
        self.assertEqual(result['route'], 'veto')
        self.assertNotEqual(result['candidate'], 'deSchaf')
        self.assertEqual(a.read(book, 'frmouton')['candidate'], 'deSchaf')
        self.assertEqual(a.read(book, 'frmouton')['sources'], ['A','B'])
        book.teach('encop', 'A', 'dePolizist', book.revision)
        self.assertEqual(a.read(book, 'frcou')['route'], 'veto')
        self.assertEqual(a.read(book, 'itcollo')['route'], 'veto')
        book.forget('ensheep', 'A', book.revision)
        self.assertEqual(a.read(book, 'frmouton')['sources'], [])
        other = checked(EVIDENCE/'decisions.json')[0]['50']
        with self.assertRaises(ValueError):
            a.read(SourceBook(other), 'itagnello')

    def test_filtered_session_bound_to_model_and_plan(self):
        s = Session(self.g, self.rule, self.h, model=self.model)
        s.execute(dict(op='teach', key='enkettledrum', source='A', target='dePauke', revision=0))
        data = s.dump()
        self.assertEqual(Session.restore(self.g, self.rule, data, model=self.model).dump(), data)
        with self.assertRaises(ValueError):
            Session.restore(self.g, self.rule, data)
        for field in ('spent', 'plan'):
            state = json.loads(data)['state']
            if field == 'spent':
                state['spent'] = 0
            else:
                state['config']['plan']['unknown'] = 1
            fake = canonical(dict(state=state, checksum=sha256(canonical(state)).hexdigest()))
            with self.assertRaises(ValueError):
                Session.restore(self.g, self.rule, fake, model=self.model)

    def test_disjoint_exam_isolated_cli(self):
        from transfer11bo import successor
        graphs, rule, model = successor()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = Path(__file__).resolve().parents[1]/'src/vibeweights'
            for module in ('bridge11bn', 'lesson11bo', 'strategy11bo', 'context11bo', 'sources11bo'):
                shutil.copyfile(src/(module+'.py'), root/(module+'.py'))
            (root/'table').write_bytes(canonical(dict(graphs=graphs)))
            (root/'rule').write_bytes(rule.encode())
            (root/'filter').write_bytes(model.encode())
            def cli(n, args, data):
                proc = subprocess.run([sys.executable, '-ISB', 'lesson11bo.py', 'table', 'rule',
                                       '--filter', 'filter', '--anchors', n, *args], cwd=root,
                                      input=b''.join(canonical(c)+b'\n' for c in data),
                                      check=True, capture_output=True, timeout=15)
                return [json.loads(line) for line in proc.stdout.splitlines()]
            count = 0
            for n, graph in graphs.items():
                a = Adviser(graph, rule, model)
                queries = [dict(op='read', key=k) for k in sorted(a.local)]
                plan = a.plan(self.h)
                count += len(plan)
                first = cli(n, ['--history','24','24','24','0','--save',n], [dict(op='plan')]+queries)
                self.assertEqual([(t['key'],t['quorum']) for t in first[0]['tasks']], list(plan))
                self.assertEqual(len(first), 201)
                self.assertEqual([x['candidate'] for x in first[1:]], [a.local[q['key']][0] for q in queries])
                self.assertEqual(cli(n, ['--resume',n], queries), first[1:])
            self.assertGreater(count, 0)
