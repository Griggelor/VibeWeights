from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import product
import json
import unittest

from vibeweights.bridge11bn import Bridge, canonical
from vibeweights.sources11bo import SourceBook


def graph():
    langs = ('en', 'fr', 'it')
    rows = {lang + k: dict(raw='dea', mutual=True, learned=None, margin=.1,
                           peers={p: [p + k, .2] for p in langs if p != lang})
            for lang in langs for k in 'ab'}
    rows['fra']['peers']['en'][0] = 'enb'  # one-way, even through the Italian peer
    return dict(anchors=['dea', 'deb'], nodes=rows, bytes=123)


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.graph = graph()
        self.book = SourceBook(self.graph)

    def test_scoped_null_conflict_correction_and_retraction(self):
        b = self.book
        b.teach('enb', 'X', 'deb', 0)
        before = {k: b.read(k) for k in self.graph['nodes']}
        b.teach('ena', 'X', None, 1, quorum=2)
        b.teach('ena', 'X', None, 2, quorum=2)
        self.assertEqual(b.status('ena'), dict(state='pending', sources=['X'], quorum=2))
        self.assertEqual(before, {k: b.read(k) for k in before})
        b.teach('ena', 'A', None, 3, quorum=2)
        active = dict(action='gap', source='ena', candidate=None, sources=['A', 'X'])
        for key in before:
            self.assertEqual(b.read(key), active if key in ('ena', 'ita') else before[key])
        b.teach('ena', 'Y', 'deb', 4, quorum=2)
        self.assertEqual(b.status('ena')['state'], 'conflict')
        self.assertEqual(before, {k: b.read(k) for k in before})
        b = SourceBook.restore(self.graph, b.snapshot())
        b.teach('ena', 'Y', None, 5, quorum=2)
        self.assertEqual(b.read('ita')['sources'], ['A', 'X', 'Y'])
        b.forget('ena', 'Y', 6)
        self.assertEqual(b.read('ita'), active)
        b.forget('ena', 'X', 7)
        self.assertEqual(before, {k: b.read(k) for k in before})
        b.forget('ena', 'A', 8)
        self.assertEqual(b.status('ena'), dict(state='empty', sources=[], quorum=None))
        self.assertEqual(b.read('frb')['sources'], ['X'])
        b.teach('ena', 'X', 'deb', 9)
        self.assertEqual(b.read('ita')['candidate'], 'deb')
        self.assertEqual(b.read('enmissing')['action'], 'unknown')

    def test_all_three_report_combinations_and_order_independence(self):
        baseline = Bridge(self.graph).read('itb')
        for q, *targets in product((1, 2), *[('dea', 'deb', None, 'absent')] * 3):
            records = [(s, v) for s, v in zip('ABC', targets) if v != 'absent']
            b, other = self.book.fresh(), self.book.fresh()
            for trial, order in ((b, records), (other, reversed(records))):
                for i, (s, v) in enumerate(order):
                    trial.teach('enb', s, v, i, quorum=q)
            self.assertEqual(b.snapshot(), other.snapshot())
            resumed = SourceBook.restore(self.graph, b.snapshot())
            self.assertEqual(resumed.snapshot(), b.snapshot())
            expected = dict(baseline, sources=[])
            if len(records) >= q and all(v == records[0][1] for s, v in records):
                target = records[0][1]
                expected = dict(candidate=target, action='gap' if target is None else 'review',
                                source='enb', sources=[s for s, _ in records])
            for trial in (b, resumed):
                self.assertEqual(trial.read('itb'), expected, (q, records))

    def test_invalid_writes_are_atomic(self):
        b = self.book
        b.teach('ena', 'α', 'deb', 0, quorum=2)
        state = b.snapshot()
        for key, source, target, revision, quorum in [
                ('fra', 'Q', None, 1, 2), ('enbad', 'Q', None, 1, 2),
                ('ena', 'α', 'dea', 1, 1), ('ena', 'Q', [], 1, 2),
                ('ena', 'Q', 'dec', 1, 2), ('ena', 'Q', 'deb', 0, 2),
                ('ena', 'Q', 'deb', True, 2), ('ena', 'Q', 'deb', 1.0, 2),
                *(('enb', 'Q', 'dea', 1, q) for q in (True, 1., None, 0, 3)),
                *(('ena', s, None, 1, 2) for s in ('', ' ', 's' * 129, [], None, '\ud800'))]:
            with self.assertRaises(ValueError):
                b.teach(key, source, target, revision, quorum=quorum)
            self.assertEqual(b.snapshot(), state)
        for source, revision in [('α', 0), ('other', 1)]:
            with self.assertRaises(ValueError):
                b.forget('ena', source, revision)
            self.assertEqual(b.snapshot(), state)
        b.forget('ena', 'α', 1)
        self.assertEqual(SourceBook.restore(self.graph, b.snapshot()).revision, 2)

    def test_snapshot_binding_and_semantic_damage(self):
        b = self.book
        b.teach('ena', 'X', None, 0)
        data = b.snapshot()
        self.graph['nodes']['fra']['peers']['en'][0] = 'ena'
        with self.assertRaises(ValueError):
            SourceBook.restore(self.graph, data)
        self.assertIsNone(b.read('fra')['source'])
        for bad in [data[:-1], data.replace(b'"X"', b'"Y"'), data + b' ',
                    data.replace(b'"X":', b'"X":null,"X":'), b'[]', b'{}', None]:
            with self.assertRaises(ValueError):
                SourceBook.restore(graph(), bad)
        for update in [dict(revision=True), dict(revision=0), dict(extra=1),
                       *(dict(entries=e) for e in ({}, {'fra': [1, {'X': None}]},
                          {'ena': [True, {'X': None}]}, {'ena': [1, {}]},
                          {'ena': [1, {'X': 'dec'}]}, {'ena': [2, {'': None}]},
                          {'ena': [1, {'A': None, 'B': None}]}))]:
            state = dict(json.loads(data)['state'], **update)
            forged = canonical(dict(state=state, checksum=sha256(canonical(state)).hexdigest()))
            with self.assertRaises(ValueError):
                SourceBook.restore(graph(), forged)

    def test_same_revision_has_one_winner_and_fresh_is_independent(self):
        b = self.book

        def write(i):
            try:
                b.teach('ena', str(i), 'deb', 0)
                return True
            except ValueError:
                return False

        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(write, range(16))), 1)
        trial = b.fresh()
        self.assertEqual(trial.snapshot(), SourceBook(self.graph).snapshot())
        trial.teach('ena', 'other', None, 0)
        b.read('ita')['sources'].clear()
        b.status('ena')['sources'].clear()
        self.assertEqual(len(b.read('ita')['sources']), 1)
        self.assertEqual(b.read('ita')['candidate'], 'deb')
        self.assertIsNone(trial.read('ita')['candidate'])
