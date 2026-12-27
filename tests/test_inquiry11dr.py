from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import adapt11do as host
import pairs11dr as training
from vibeweights.contrast11dr import Contrasts, Veto
from vibeweights.assurance11do import Guarded
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader
from vibeweights.neighbors11dk import Neighbors


class Learn(unittest.TestCase):
    def setUp(self):
        self.names = ('Alice', 'Bo')
        self.reader = Reader(RoleReader((2, 1, 2), frozenset('s'), frozenset({'is'})),
                             Neighbors({'L #': (2, 0)}))
        self.pool = (('Alice visits Bo by the cars', 'Alice visits someone near Bo by the cars'),
                     ('By the cars Alice sees Bo', 'By the cars Alice sees someone near Bo'))
        self.anchors = [('Otto sees Fran', ('Fran', 'Otto'))]
        self.model = Contrasts(self.reader, self.names, self.pool, self.anchors)
        self.answers = {tuple(sorted(pair)): (pair[0], v)
                        for pair, v in zip(self.pool, ('visits', 'sees'))}

    def test_blind_order_and_retention(self):
        alt = Contrasts(self.reader, self.names[::-1], [t[::-1] for t in reversed(self.pool)],
                        self.anchors)
        for history in ({}, dict(list(self.answers.items())[:1]), self.answers):
            self.assertEqual(self.model.ask(history), alt.ask(history))
        self.assertIsNone(self.model.ask(self.answers))
        head = self.model.fit(self.answers)
        self.assertEqual(training.blobs(head),
                         training.blobs(alt.fit(dict(reversed(self.answers.items())))))
        receiver = head.install(self.reader)
        self.assertIn('the *', head.solo.patterns)
        self.assertEqual(receiver.read('The cups are by Bo beside Alice', self.names).path,
                         'distractor')
        self.assertIsNotNone(receiver.discover('The cups are by Bo who sees Alice', self.names))
        for positive, negative in self.pool:
            self.assertIsNotNone(receiver.discover(positive, self.names))
            self.assertIsNone(receiver.discover(negative, self.names))

    def test_reject_unbound_and_duplicate(self):
        key = self.model.pool[0]
        for answers in ({}, {key: ('bad', 'sees')}, {key: (key[0], 'unknown')},
                        {key[::-1]: (key[0], 'sees')}):
            with self.assertRaises(ValueError):
                self.model.fit(answers)
        with self.assertRaises(ValueError):
            Contrasts(self.reader, self.names, self.pool*2, self.anchors)
        with self.assertRaises(ValueError):
            Contrasts(self.reader, self.names, self.pool, self.anchors, Veto(frozenset({'# *'})))
        with self.assertRaises(ValueError):
            Guarded(self.reader, Veto(), object())

    def test_costs_and_independent_host_targets(self):
        row = host.Report(0, 0, 'event', 'Alice sees Bo', ('Alice', 'sees', 'Bo'))
        self.assertEqual([v for _, v in host.issues([row])], [0, 1, 2, 2])
        result, right, wrong = host.score([0, None, 2, 1, None], [0, 2, None, 0, None])
        self.assertEqual((right, wrong), ({0}, {1, 3}))
        self.assertEqual(result, dict(right=1, false=1, wrong=1, absent=1, cost=10))

    def test_rebuild_after_withdrawal(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            path = Path(tmp)
            host.teach.teaching.fit(path/'curriculum')
            host.dm.dk.run(path, 'fit')
            host.teach.fit(path)
            prior, heads = host.teach.load(path, host.PIN)
            base = Reader(RoleReader.load(path/'curriculum/chosen.vw', host.dm.READER),
                          Neighbors.load(path/'neighbors.vw', host.dm.LOCAL))
            history, policy = training.earlier(base)
            self.assertEqual(prior['queries'], [list(item) for item in history.items()])
            self.assertEqual(policy, heads['chosen'])
            training.fit(path)
            pin = 'd11a33a718deba31085b689d5256f2491f4cd40bae1bcf7a1ed3a97808e3d23e'
            data, children = training.load(path, pin)
            self.assertEqual(len(children), 74)
            self.assertEqual(len(set(data['queries'])), 8)
            (path/'contrasts/drop7.1.vw').write_bytes(b'{}')
            with self.assertRaises(ValueError):
                training.load(path, pin)
